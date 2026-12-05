#!/usr/bin/env bash
# 컨테이너·Kubernetes 런타임 보안 실습 키트: Docker + minikube로 https://twodragon.tistory.com/717 의 실습을 그대로 실행한다.
#
#   ./run-lab.sh preflight            # Docker·minikube·kubectl과 여유 자원 확인
#   ./run-lab.sh up                   # minikube start -p cs9-week6 --driver=docker (+ 이미지 미리 받기)
#   ./run-lab.sh lab-a                # 실습 A: 파드 띄우고, 들여다보고, 지우기
#   ./run-lab.sh lab-b                # 실습 B: Deployment 자가 복구, 레이블 분리, 오류 파드, PSA dry-run
#   ./run-lab.sh lab-psa              # 같은 nginx 파드 7종을 privileged/baseline/warn-only/restricted에 넣어 비교
#   ./run-lab.sh lab-falco            # helm으로 Falco 설치·업그레이드 후 커스텀 규칙 탐지 시험 T1~T5 (lab-psa 뒤에)
#   ./run-lab.sh lab-trivy            # 이미지 digest 스캔·게이트, 하드닝 빌드, SBOM, trivy config, trivy k8s
#   ./run-lab.sh verify               # 기대 상태를 확인하고 PASS/FAIL 요약 (하나라도 FAIL이면 종료 코드 1)
#   ./run-lab.sh down | clean         # minikube stop / minikube delete (cs9-week6 프로필만)
#
# 옵션: --dry-run(명령만 출력), --no-port-forward
# 하위 명령은 여러 개를 이어 쓸 수 있다: ./run-lab.sh --dry-run lab-psa lab-falco lab-trivy
# 환경 변수: CS9_PROFILE(기본 cs9-week6), CS9_PORT(기본 18080), CS9_CPUS/CS9_MEMORY, CS9_FALCO_CHART(기본 9.2.2)
# lab-psa·lab-falco·lab-trivy는 kubectl --context로만 클러스터를 가리키고 현재 컨텍스트를 바꾸지 않는다.
# ECR 푸시(선택, AWS 쓰기)는 이 실행기에 넣지 않았다. ecr/push-to-ecr.sh를 직접 실행한다.
# macOS·Linux용 bash 스크립트다(macOS 기본 bash 3.2 포함). Windows는 WSL2 안에서 실행한다.
set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$LAB_DIR"

PROFILE="${CS9_PROFILE:-cs9-week6}"
PORT="${CS9_PORT:-18080}"
CPUS="${CS9_CPUS:-}"
MEMORY="${CS9_MEMORY:-}"
PORT_FORWARD=1
DRY=0
STATE_DIR="$LAB_DIR/.state"   # 실행 기록과 스캔 결과. 커밋하지 않는다(.gitignore)
WEB_IMAGE="nginxinc/nginx-unprivileged:1.29-alpine"
BUSYBOX_IMAGE="busybox:1.37"
FALCO_CHART_VERSION="${CS9_FALCO_CHART:-9.2.2}"
FAILS=0
PASSES=0

# ---------- 출력과 실행 도우미 ----------

say() { printf '\n==> %s\n' "$*"; }
note() { printf '    # %s\n' "$*"; }
die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

# run "명령": 복사해서 그대로 쓸 수 있게 명령을 먼저 출력하고 실행한다. 실패하면 set -e로 멈춘다.
run() {
  printf '$ %s\n' "$1"
  [ "$DRY" = 1 ] && return 0
  eval "$1"
}

# try "명령": 실패가 예상되는 명령. 종료 코드를 TRY_RC에, 출력을 TRY_OUT에 남기고 화면에도 보인다.
try() {
  printf '$ %s\n' "$1"
  TRY_OUT=""
  TRY_RC=0
  [ "$DRY" = 1 ] && return 0
  TRY_OUT="$(eval "$1" 2>&1)" || TRY_RC=$?
  [ -n "$TRY_OUT" ] && printf '%s\n' "$TRY_OUT"
  return 0
}

check() { # check PASS|FAIL "설명"
  if [ "$1" = PASS ]; then PASSES=$((PASSES + 1)); else FAILS=$((FAILS + 1)); fi
  printf '[%s] %s\n' "$1" "$2"
  [ "$DRY" = 1 ] || printf '%s %s\n' "$1" "$2" >>"$STATE_DIR/checks.log"
}
expect() { # expect "설명" 조건명령...
  local desc="$1"; shift
  if [ "$DRY" = 1 ]; then printf '[DRY] %s\n' "$desc"; return 0; fi
  if "$@"; then check PASS "$desc"; else check FAIL "$desc"; fi
}

# poll 초 "조건": 조건이 참이 될 때까지 1초 간격으로 기다린다. 걸린 초를 POLL_SECS에 남긴다.
poll() {
  local limit="$1" cond="$2" i=0
  POLL_SECS=0
  [ "$DRY" = 1 ] && return 0
  while [ "$i" -lt "$limit" ]; do
    if eval "$cond" >/dev/null 2>&1; then POLL_SECS=$i; return 0; fi
    sleep 1
    i=$((i + 1))
  done
  POLL_SECS=$i
  return 1
}

now() { date +%s; }
mark() { [ "$DRY" = 1 ] || : >"$STATE_DIR/$1.done"; }
done_mark() { [ -f "$STATE_DIR/$1.done" ]; }
record_time() { [ "$DRY" = 1 ] || printf '%s %s %ss %s\n' "$(date '+%Y-%m-%dT%H:%M:%S')" "$1" "$2" "${3:-}" >>"$STATE_DIR/timings.log"; }
sleep_if_real() { [ "$DRY" = 1 ] || sleep "$1"; }

port_busy() { (: <"/dev/tcp/127.0.0.1/$1") 2>/dev/null; }

need() { command -v "$1" >/dev/null 2>&1; }

ensure_context() {
  [ "$DRY" = 1 ] && return 0
  local ctx
  ctx="$(kubectl config current-context 2>/dev/null || true)"
  if [ "$ctx" != "$PROFILE" ]; then
    note "kubectl 컨텍스트가 '${ctx:-없음}'이라 실습 프로필로 바꾼다"
    run "kubectl config use-context $PROFILE"
  fi
  kubectl get --raw /readyz >/dev/null 2>&1 || die "클러스터 API에 연결할 수 없다. ./run-lab.sh up 을 먼저 실행한다"
}

lab_summary() {
  echo
  echo "$1: PASS $PASSES, FAIL $FAILS, $(( $(now) - $2 ))초"
  [ "$FAILS" = 0 ]
}

# ---------- preflight ----------

cmd_preflight() {
  local hard=0 os mem_mb cpus avail_gb need_mb=2200
  os="$(uname -s)"
  say "preflight: 운영체제 $os"
  case "$os" in
    MINGW*|MSYS*|CYGWIN*)
      die "Windows 셸에서는 실행하지 않는다. WSL2(Ubuntu)를 설치하고 Docker Desktop의 WSL 통합을 켠 뒤 WSL 터미널에서 실행한다." ;;
  esac
  for c in docker minikube kubectl; do
    if need "$c"; then printf '[OK] %s: %s\n' "$c" "$(command -v "$c")"
    else printf '[FAIL] %s 없음 (설치: README의 준비물)\n' "$c"; hard=1; fi
  done
  for c in helm trivy jq; do
    if need "$c"; then printf '[OK] %s: %s\n' "$c" "$(command -v "$c")"
    else printf '[WARN] %s 없음 (lab-falco·lab-trivy에 필요)\n' "$c"; fi
  done
  need curl || note "curl이 없으면 lab-a의 port-forward 확인을 건너뛴다"
  if [ "$DRY" = 1 ]; then
    [ "$hard" = 0 ] || note "dry-run이라 필수 명령이 없어도 계속한다"
  else
    [ "$hard" = 0 ] || die "필수 명령이 없다"
  fi

  run "docker info --format '{{.ServerVersion}} {{.OperatingSystem}} CPUs={{.NCPU}} Mem={{.MemTotal}}'" \
    || die "Docker 엔진에 연결할 수 없다. Docker Desktop(또는 dockerd)을 먼저 실행한다"
  run "minikube version"
  run "kubectl version --client"
  [ "$DRY" = 1 ] && return 0

  cpus="$(docker info --format '{{.NCPU}}')"
  mem_mb=$(( $(docker info --format '{{.MemTotal}}') / 1024 / 1024 ))
  if [ "$cpus" -ge 2 ]; then echo "[OK] Docker CPU ${cpus}개 (최소 2)"; else echo "[FAIL] Docker CPU ${cpus}개 (최소 2)"; hard=1; fi
  if [ "$mem_mb" -ge "$need_mb" ]; then echo "[OK] Docker 메모리 ${mem_mb}MB (권장 ${need_mb}MB 이상)"
  else echo "[WARN] Docker 메모리 ${mem_mb}MB < 권장 ${need_mb}MB. Docker Desktop > Settings > Resources에서 늘린다"; fi
  avail_gb=$(( $(df -Pk "$HOME" | awk 'NR==2 {print $4}') / 1024 / 1024 ))
  if [ "$avail_gb" -ge 20 ]; then echo "[OK] 디스크 여유 ${avail_gb}GB (최소 20GB)"
  else echo "[WARN] 디스크 여유 ${avail_gb}GB < 20GB"; fi
  if port_busy "$PORT"; then echo "[WARN] 127.0.0.1:$PORT 사용 중. CS9_PORT=18081 처럼 바꾸거나 --no-port-forward"
  else echo "[OK] 127.0.0.1:$PORT 비어 있음"; fi
  if minikube status -p "$PROFILE" >/dev/null 2>&1; then echo "[INFO] 프로필 $PROFILE 실행 중"
  else echo "[INFO] 프로필 $PROFILE 실행 중 아님 (다음: ./run-lab.sh up)"; fi
  [ "$hard" = 0 ] || die "자원이 부족하다"
}

# ---------- up / down / clean ----------

cmd_up() {
  local start_args t0 secs kind="cold"
  start_args="start -p $PROFILE --driver=docker"
  if [ -n "$CPUS" ]; then start_args="$start_args --cpus=$CPUS"; fi
  if [ -n "$MEMORY" ]; then start_args="$start_args --memory=$MEMORY"; fi
  if [ "$DRY" = 0 ] && minikube -p "$PROFILE" node list >/dev/null 2>&1; then
    kind="warm"
    start_args="start -p $PROFILE"   # 이미 있는 프로필은 만들 때의 설정 그대로 다시 시작한다
  fi
  if [ "$DRY" = 0 ] && [ "$kind" = cold ] && docker volume inspect "$PROFILE" >/dev/null 2>&1; then
    die "프로필은 없는데 Docker 볼륨 '$PROFILE'이 남아 있다(이전 클러스터의 잔재). 그대로 시작하면 K8S_APISERVER_MISSING으로 6분 뒤 실패한다. ./run-lab.sh clean 후 다시 up"
  fi
  say "up: minikube 시작 ($kind)"
  t0=$(now)
  run "minikube $start_args"
  run "kubectl config use-context $PROFILE"
  run "kubectl wait --for=condition=Ready node --all --timeout=180s"
  secs=$(( $(now) - t0 ))
  say "실습 이미지 미리 받기 (실습 중 내려받기 대기 줄이기)"
  run "minikube -p $PROFILE image pull $WEB_IMAGE"
  run "minikube -p $PROFILE image pull $BUSYBOX_IMAGE"
  say "클러스터 확인"
  run "kubectl get nodes -o wide"
  run "kubectl get pods -n kube-system"
  run "minikube status -p $PROFILE"
  record_time "up-$kind" "$secs" "start→Ready"
  echo "up: minikube start부터 노드 Ready까지 ${secs}초 ($kind)"
}

cmd_down() {
  say "down: 클러스터 멈추기 (내려받은 이미지는 남는다)"
  run "minikube stop -p $PROFILE"
}

cmd_clean() {
  say "clean: 실습 프로필만 지우기 (다른 프로필과 Docker 이미지는 건드리지 않는다)"
  run "minikube delete -p $PROFILE"
  if [ "$DRY" = 0 ] && docker volume inspect "$PROFILE" >/dev/null 2>&1; then
    note "minikube 레이블이 없는 같은 이름의 노드 볼륨이 남아 있다. 다음 start가 이 볼륨의 옛 설정으로 '재시작'을 시도하다 K8S_APISERVER_MISSING으로 실패하므로 지운다"
    run "docker volume rm $PROFILE"
  fi
  [ "$DRY" = 1 ] || rm -f "$STATE_DIR"/*.done "$STATE_DIR"/*.txt "$STATE_DIR"/checks.log
  note "실행 시간 기록(timings.log)과 Trivy 캐시·결과는 남긴다. 필요 없으면 실습 폴더의 .state 폴더를 직접 지운다"
}

# ---------- lab-a ----------

cmd_lab_a() {
  local t0 exec_out http=""
  ensure_context
  t0=$(now)
  say "lab-a 준비: 이전 실행이 남긴 hello-pod 지우기 (없으면 그냥 지나감)"
  run "kubectl delete pod hello-pod --ignore-not-found"

  say "A-1 파드 띄우기 (manifests/hello-pod.yaml = 717 글 4절 YAML 그대로)"
  run "kubectl apply -f manifests/hello-pod.yaml"
  run "kubectl wait --for=condition=Ready pod/hello-pod --timeout=180s"
  run "kubectl get pods -o wide"

  say "A-2 들여다보기: describe의 Events, logs, exec"
  run "kubectl describe pod hello-pod | sed -n '/^Events:/,\$p'"
  run "kubectl logs hello-pod"
  note "글은 'kubectl exec -it hello-pod -- sh'로 들어가 id, ps, hostname을 친다. 스크립트는 같은 명령을 비대화형으로 실행한다"
  printf '$ %s\n' "kubectl exec hello-pod -- sh -c 'id; hostname; ps'"
  exec_out=""
  if [ "$DRY" = 0 ]; then
    exec_out="$(kubectl exec hello-pod -- sh -c 'id; hostname; ps')"
    printf '%s\n' "$exec_out"
  fi
  expect "exec id가 uid=101(nginx) (비root)" grep -q 'uid=101(nginx)' <<<"$exec_out"
  expect "hostname이 파드 이름 hello-pod (UTS 네임스페이스)" grep -qx 'hello-pod' <<<"$exec_out"
  expect "PID 1이 nginx master (PID 네임스페이스)" grep -Eq '^ +1 nginx .*nginx: master' <<<"$exec_out"

  if [ "$PORT_FORWARD" = 1 ] && need curl; then
    say "A-3 (선택) port-forward $PORT:8080 후 curl -I (최대 15초)"
    if [ "$DRY" = 0 ] && port_busy "$PORT"; then
      note "127.0.0.1:${PORT}가 이미 사용 중이라 건너뛴다. CS9_PORT=18081 ./run-lab.sh lab-a 처럼 바꿔 다시 실행한다"
    else
      printf '$ %s &\n' "kubectl port-forward pod/hello-pod $PORT:8080"
      if [ "$DRY" = 0 ]; then
        kubectl port-forward pod/hello-pod "$PORT:8080" >"$STATE_DIR/port-forward.log" 2>&1 &
        local pf=$!
        poll 15 "curl -s -o /dev/null http://127.0.0.1:$PORT" || true
        printf '$ %s\n' "curl -I http://127.0.0.1:$PORT"
        http="$(curl -sI --max-time 5 "http://127.0.0.1:$PORT" || true)"
        printf '%s\n' "$http" | sed -n '1,2p'
        kill "$pf" 2>/dev/null || true
        wait "$pf" 2>/dev/null || true
        echo "(port-forward 종료)"
      fi
      expect "port-forward 너머 curl -I가 HTTP/1.1 200 OK" grep -q '^HTTP/1.1 200' <<<"$http"
    fi
  else
    note "port-forward 단계 건너뜀 (--no-port-forward 또는 curl 없음)"
  fi

  say "A-4 지우기: 관리하는 컨트롤러가 없으니 다시 생기지 않는다"
  run "kubectl delete pod hello-pod"
  run "kubectl get pods"
  sleep_if_real 3
  expect "삭제 3초 뒤에도 hello-pod가 다시 생기지 않음" bash -c '! kubectl get pod hello-pod >/dev/null 2>&1'
  [ "$DRY" = 1 ] || printf '%s\n' "$exec_out" >"$STATE_DIR/lab-a.exec.txt"
  mark lab-a
  record_time lab-a "$(( $(now) - t0 ))"
  lab_summary lab-a "$t0"
}

# ---------- lab-b ----------

ready_web_count() { kubectl get pods -l app=hello-web --field-selector=status.phase=Running --no-headers 2>/dev/null | grep -c ' 1/1 ' || true; }

cmd_lab_b() {
  local t0 pod new
  ensure_context
  t0=$(now)
  say "lab-b 준비: 이전 실행이 남긴 리소스 지우기"
  run "kubectl delete deployment hello-web --ignore-not-found"
  run "kubectl delete pod -l app=hello-web-debug --ignore-not-found"
  run "kubectl delete pod bad-image crash --ignore-not-found"
  poll 90 "[ -z \"\$(kubectl get pods -l 'app in (hello-web,hello-web-debug)' --no-headers 2>/dev/null)\" ]" || true

  say "B-0 Deployment 띄우기 (manifests/hello-deploy.yaml = 717 글 4절 YAML 그대로)"
  run "kubectl apply -f manifests/hello-deploy.yaml"
  run "kubectl rollout status deploy/hello-web --timeout=180s"
  run "kubectl get deploy,rs"
  run "kubectl get pods --show-labels"

  say "B-1 자가 복구: 파드 하나 지우기"
  pod="<pod>"
  [ "$DRY" = 1 ] || pod="$(kubectl get pods -l app=hello-web -o jsonpath='{.items[0].metadata.name}')"
  run "kubectl delete pod $pod"
  poll 60 "[ \"\$(kubectl get pods -l app=hello-web --no-headers 2>/dev/null | grep -v '^$pod ' | grep -c ' 1/1 *Running')\" -ge 2 ]" || true
  local heal=$POLL_SECS
  run "kubectl get pods -l app=hello-web"
  echo "(delete가 끝난 뒤 대체 파드가 Ready가 되기까지 추가로 ${heal}초)"
  [ "$DRY" = 1 ] || record_time lab-b-selfheal "$heal" "delete→replacement Ready"
  expect "지운 파드 대신 새 파드가 생겨 app=hello-web Running 2개" \
    bash -c "[ \"\$(kubectl get pods -l app=hello-web --no-headers | grep -v '^$pod ' | grep -c ' 1/1 *Running')\" -ge 2 ]"

  say "B-2 레이블 분리: 가장 최근에 생긴(대체된) 파드의 app 레이블 바꾸기"
  new="<대체된 pod>"
  [ "$DRY" = 1 ] || new="$(kubectl get pods -l app=hello-web --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1:].metadata.name}')"
  run "kubectl label pod $new app=hello-web-debug --overwrite"
  poll 60 "[ \"\$(ready_web_count)\" -ge 2 ]" || true
  run "kubectl get pods -L app"
  expect "레이블을 바꾼 ${new}가 지워지지 않고 Running (app=hello-web-debug)" \
    bash -c "kubectl get pod $new -o jsonpath='{.status.phase} {.metadata.labels.app}' | grep -qx 'Running hello-web-debug'"
  expect "ReplicaSet이 새 파드를 만들어 app=hello-web Running 2개 유지" bash -c "[ \"\$(kubectl get pods -l app=hello-web --no-headers | grep -c ' 1/1 *Running')\" -ge 2 ]"

  say "B-3 확장"
  run "kubectl scale deployment hello-web --replicas=3"
  run "kubectl rollout status deploy/hello-web --timeout=120s"
  run "kubectl get deploy hello-web"

  say "B-4 일부러 만드는 오류 두 가지"
  run "kubectl run bad-image --image=nginxinc/nginx-unprivileged:no-such-tag"
  run "kubectl run crash --image=$BUSYBOX_IMAGE -- sh -c 'echo starting; exit 1'"
  note "상태가 바뀔 때까지 최대 120초 기다린다 (ErrImagePull/ImagePullBackOff, RESTARTS 1 이상)"
  poll 120 "kubectl get pod bad-image -o jsonpath='{.status.containerStatuses[0].state.waiting.reason}' | grep -Eq 'ErrImagePull|ImagePullBackOff' && [ \"\$(kubectl get pod crash -o jsonpath='{.status.containerStatuses[0].restartCount}')\" -ge 1 ]" || true
  run "kubectl get pods crash bad-image"
  run "kubectl get pods crash bad-image -o custom-columns=NAME:.metadata.name,PHASE:.status.phase,WAITING:.status.containerStatuses[0].state.waiting.reason,RESTARTS:.status.containerStatuses[0].restartCount"
  run "kubectl describe pod bad-image | sed -n '/^Events:/,\$p'"
  run "kubectl describe pod crash | sed -n '/Last State:/,/Exit Code:/p;/^Events:/,\$p'"
  run "kubectl logs crash"
  note "--previous는 환경에 따라 실패할 수 있다. 결과만 확인한다 (실패해도 계속)"
  try "kubectl logs crash --previous"
  [ "$DRY" = 1 ] || printf 'rc=%s\n%s\n' "$TRY_RC" "$TRY_OUT" >"$STATE_DIR/lab-b.logs-previous.txt"

  say "B-5 이 네임스페이스에 restricted를 걸면? (--dry-run=server라 실제로 바뀌지 않는다)"
  try "kubectl label --dry-run=server --overwrite ns default pod-security.kubernetes.io/enforce=restricted"
  [ "$DRY" = 1 ] || printf '%s\n' "$TRY_OUT" >"$STATE_DIR/lab-b.psa-dryrun.txt"
  expect "PSA dry-run 경고에 bad-image가 나오고 hello-web 파드는 안 나옴" \
    bash -c "grep -q 'bad-image (and 1 other pod)' '$STATE_DIR/lab-b.psa-dryrun.txt' && ! grep -q 'hello-web' '$STATE_DIR/lab-b.psa-dryrun.txt'"
  expect "default 네임스페이스에 enforce 레이블이 실제로는 붙지 않음" \
    bash -c "[ -z \"\$(kubectl get ns default -o jsonpath='{.metadata.labels.pod-security\\.kubernetes\\.io/enforce}')\" ]"

  note "리소스는 verify가 확인하도록 남겨 둔다. 정리 방법은 README의 '정리'를 본다"
  mark lab-b
  record_time lab-b "$(( $(now) - t0 ))"
  lab_summary lab-b "$t0"
}

# ---------- lab-psa / lab-falco / lab-trivy ----------
# 각 실습은 폴더의 스크립트가 맡는다. 스크립트는 kubectl --context $PROFILE만 쓰고, --dry-run이면 명령만 출력한다.

sub_lab() { # sub_lab 이름 스크립트
  local t0 rc=0
  t0=$(now)
  say "$1: $2 (context=$PROFILE)"
  CTX="$PROFILE" DRY_RUN="$DRY" bash "$2" || rc=$?
  if [ "$rc" = 0 ]; then mark "$1"; fi
  record_time "$1" "$(( $(now) - t0 ))"
  return "$rc"
}

cmd_lab_psa() { sub_lab lab-psa psa/run-psa-test.sh; }

cmd_lab_falco() {
  if [ "$DRY" = 0 ] && ! need helm; then die "helm이 없다. macOS: brew install helm, Linux: https://helm.sh/docs/intro/install/"; fi
  say "lab-falco: Falco 설치·업그레이드 (falcosecurity/falco $FALCO_CHART_VERSION, modern_ebpf, rule_matching: all, 실습용 규칙 포함)"
  run "helm repo add falcosecurity https://falcosecurity.github.io/charts --force-update"
  run "helm repo update falcosecurity"
  run "helm upgrade --install falco falcosecurity/falco --version $FALCO_CHART_VERSION --kube-context $PROFILE -n falco --create-namespace -f falco/values.yaml --wait --timeout 5m"
  run "kubectl --context $PROFILE -n falco rollout status ds/falco --timeout=180s"
  note "arm64 노드에서는 Falco 시작 로그에 creat/open TOCTOU 경고가 나온다. 경고대로 탐지는 계속 동작한다"
  note "시작 직후 k8smeta 플러그인의 RPC 오류가 한 번 보일 수 있다. k8s-metacollector가 준비되면 회복된다"
  sub_lab lab-falco falco/run-falco-test.sh
}

cmd_lab_trivy() {
  if [ "$DRY" = 0 ]; then need trivy || die "trivy가 없다. macOS: brew install trivy"; need jq || die "jq가 없다. macOS: brew install jq"; fi
  sub_lab lab-trivy trivy/run-trivy-test.sh
}

# ---------- verify ----------

cmd_verify() {
  local t0 any=0
  t0=$(now)
  ensure_context
  say "verify: 클러스터"
  run "kubectl get nodes"
  expect "모든 노드 Ready" bash -c "! kubectl get nodes --no-headers | awk '{print \$2}' | grep -Evq '^Ready(,SchedulingDisabled)?\$'"
  expect "kube-system 파드가 모두 Running" bash -c "! kubectl get pods -n kube-system --no-headers | awk '{print \$3}' | grep -vqx Running"

  if done_mark lab-a || [ "$DRY" = 1 ]; then
    any=1
    say "verify: lab-a"
    expect "lab-a exec 기록에 uid=101(nginx)" grep -q 'uid=101(nginx)' "$STATE_DIR/lab-a.exec.txt"
    expect "hello-pod는 지워진 채 다시 생기지 않음" bash -c '! kubectl get pod hello-pod >/dev/null 2>&1'
  fi

  if done_mark lab-b || [ "$DRY" = 1 ]; then
    any=1
    say "verify: lab-b"
    run "kubectl get deploy hello-web"
    run "kubectl get pods -L app"
    expect "hello-web 3/3 Available" bash -c "[ \"\$(kubectl get deploy hello-web -o jsonpath='{.status.availableReplicas}')\" = 3 ]"
    expect "app=hello-web-debug 파드 1개가 Running으로 남아 있음" \
      bash -c "[ \"\$(kubectl get pods -l app=hello-web-debug --field-selector=status.phase=Running --no-headers | wc -l | tr -d ' ')\" = 1 ]"
    expect "bad-image: 단계 Pending, ErrImagePull 또는 ImagePullBackOff" \
      bash -c "kubectl get pod bad-image -o jsonpath='{.status.phase} {.status.containerStatuses[0].state.waiting.reason}' | grep -Eqx 'Pending (ErrImagePull|ImagePullBackOff)'"
    expect "crash: 단계 Running, 재시작 1회 이상, 마지막 종료 코드 1" \
      bash -c "set -- \$(kubectl get pod crash -o jsonpath='{.status.phase} {.status.containerStatuses[0].restartCount} {.status.containerStatuses[0].lastState.terminated.exitCode}'); [ \"\$1\" = Running ] && [ \"\$2\" -ge 1 ] && [ \"\$3\" = 1 ]"
    expect "kubectl logs crash가 starting 출력" bash -c "kubectl logs crash 2>/dev/null | grep -qx starting"
    expect "PSA dry-run(지금 다시): bad-image 외 1개만 restricted 위반" \
      bash -c "kubectl label --dry-run=server --overwrite ns default pod-security.kubernetes.io/enforce=restricted 2>&1 | grep -q 'bad-image (and 1 other pod)'"
  fi

  if done_mark lab-psa || [ "$DRY" = 1 ]; then
    any=1
    say "verify: lab-psa"
    expect "settlement 네임스페이스 enforce=restricted" \
      bash -c "[ \"\$(kubectl get ns settlement -o jsonpath='{.metadata.labels.pod-security\\.kubernetes\\.io/enforce}')\" = restricted ]"
    expect "settlement의 nginx-restricted 2개 Available" bash -c "[ \"\$(kubectl -n settlement get deploy nginx-restricted -o jsonpath='{.status.availableReplicas}')\" = 2 ]"
    expect "nginx-violating은 Deployment만 있고 파드 0개" \
      bash -c "kubectl -n settlement get deploy nginx-violating >/dev/null && [ -z \"\$(kubectl -n settlement get pods -l app=nginx-violating --no-headers 2>/dev/null)\" ]"
    try "kubectl -n psa-baseline apply --dry-run=server -f psa/12-nginx-privileged.yaml"
    expect "privileged 파드가 psa-baseline에서 거부(서버 dry-run으로 다시 확인)" bash -c "[ $TRY_RC != 0 ] && grep -q 'baseline:latest' <<<\"\$1\"" _ "$TRY_OUT"
  fi

  if done_mark lab-falco || [ "$DRY" = 1 ]; then
    any=1
    say "verify: lab-falco"
    expect "Falco DaemonSet 파드가 모두 Ready" \
      bash -c "set -- \$(kubectl -n falco get ds falco -o jsonpath='{.status.desiredNumberScheduled} {.status.numberReady}'); [ -n \"\${1:-}\" ] && [ \"\$1\" = \"\${2:-}\" ]"
    expect "실습용 규칙 파일이 로드 위치에 있음" kubectl -n falco exec ds/falco -c falco -- test -s /etc/falco/rules.d/course-week6.yaml
  fi

  if done_mark lab-trivy || [ "$DRY" = 1 ]; then
    any=1
    say "verify: lab-trivy"
    expect "기준 이미지 HIGH/CRITICAL 1건 이상(게이트가 막을 대상)" grep -Eq '^기준 이미지 [1-9]' "$STATE_DIR/trivy/summary.txt"
    expect "하드닝 이미지 HIGH/CRITICAL 0건" grep -qx '하드닝 이미지 0' "$STATE_DIR/trivy/summary.txt"
  fi

  [ "$any" = 1 ] || check FAIL "아직 실행한 실습이 없다 (lab-a, lab-b, lab-psa, lab-falco, lab-trivy 중 하나를 먼저)"
  echo
  echo "verify 요약: PASS $PASSES, FAIL $FAILS ($(( $(now) - t0 ))초)"
  [ "$FAILS" = 0 ]
}

usage() { sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; }

# ---------- 인자 ----------

SUBS=""
for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY=1 ;;
    --no-port-forward) PORT_FORWARD=0 ;;
    -h|--help|help) usage; exit 0 ;;
    -*) die "알 수 없는 옵션: $arg" ;;
    preflight|up|lab-a|lab-b|lab-psa|lab-falco|lab-trivy|verify|down|clean) SUBS="$SUBS $arg" ;;
    *) usage; die "알 수 없는 하위 명령: $arg" ;;
  esac
done
[ -n "$SUBS" ] || { usage; exit 1; }
[ "$DRY" = 1 ] && echo "(dry-run: 명령만 출력하고 실행하지 않는다. 클러스터에서 읽어야 하는 값은 <...>로 표시)"
[ "$DRY" = 1 ] || mkdir -p "$STATE_DIR"

# 여러 하위 명령은 적힌 순서대로 실행하고, 하나라도 실패하면 거기서 멈춘다(set -e).
for SUB in $SUBS; do
  PASSES=0
  FAILS=0
  case "$SUB" in
    preflight) cmd_preflight ;;
    up) cmd_up ;;
    lab-a) cmd_lab_a ;;
    lab-b) cmd_lab_b ;;
    lab-psa) cmd_lab_psa ;;
    lab-falco) cmd_lab_falco ;;
    lab-trivy) cmd_lab_trivy ;;
    verify) cmd_verify ;;
    down) cmd_down ;;
    clean) cmd_clean ;;
  esac
done
