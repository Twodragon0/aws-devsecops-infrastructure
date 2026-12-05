#!/usr/bin/env bash
# 글 7절 PSA 비교 실습: 같은 nginx 파드 7종을 privileged / baseline / warn-only / restricted(settlement)
# 네임스페이스에 넣어 허용·경고·거부를 표로 비교하고, 기대 결과와 맞는지 PASS/FAIL로 센다.
#
#   ./psa/run-psa-test.sh                 # 실행 (현재 kubectl 컨텍스트는 바꾸지 않는다)
#   DRY_RUN=1 ./psa/run-psa-test.sh       # 명령만 출력
#
# 환경 변수: CTX(기본 cs9-week6), DRY_RUN(1이면 출력만), OUT_DIR(기본 .state, 실습 폴더 기준)
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LAB="$(dirname "$HERE")"
CTX="${CTX:-cs9-week6}"
DRY_RUN="${DRY_RUN:-0}"
OUT_DIR="${OUT_DIR:-.state}"   # 실습 폴더 기준
LOG="$OUT_DIR/psa-results.log"
NAMESPACES="psa-privileged psa-baseline psa-warn-only settlement"
PASS=0
FAIL=0
cd "$LAB" || exit 1   # 출력하는 경로는 실습 폴더 기준이다

# 명령을 그대로 복사해 쓸 수 있게 출력한다. 공백이 든 인자는 작은따옴표로 감싼다.
show() {
  local a out=""
  for a in "$@"; do
    case "$a" in
      '|') out="$out |" ;;   # 파이프는 그대로 보여 준다
      *\$\(*) out="$out $a" ;;   # 명령 치환은 복사했을 때 펼쳐지도록 그대로
      ''|*[!A-Za-z0-9_./:=@,+%-]*) out="$out '$a'" ;;
      *) out="$out $a" ;;
    esac
  done
  printf '$%s\n' "$out"
}
run() { show "$@"; [ "$DRY_RUN" = 1 ] && return 0; "$@"; }
k() { kubectl --context "$CTX" "$@"; }
check() { # check 설명 기대 실제
  if [ "$DRY_RUN" = 1 ]; then printf '[DRY] %s (기대: %s)\n' "$1" "$2"; return 0; fi
  if [ "$2" = "$3" ]; then PASS=$((PASS + 1)); printf '[PASS] %s: %s\n' "$1" "$3"
  else FAIL=$((FAIL + 1)); printf '[FAIL] %s: 기대=%s 실제=%s\n' "$1" "$2" "$3"; fi
}

# 2026-12-05 minikube(Kubernetes v1.37.0) 실측과 같은 기대값. 열 순서는 NAMESPACES와 같다.
expected() {
  case "$1" in
    nginx-restricted|nginx-net-bind-service) echo "허용 허용 허용 허용" ;;
    nginx-no-securitycontext) echo "허용 허용+경고 허용+경고 거부" ;;
    *) echo "허용 거부 허용+경고 거부" ;; # privileged, NET_ADMIN, hostNetwork, hostPath
  esac
}

printf '== PSA 비교 실습 (context=%s)\n' "$CTX"
[ "$DRY_RUN" = 1 ] || mkdir -p "$OUT_DIR"
[ "$DRY_RUN" = 1 ] || : >"$LOG"

echo
echo "== 1. 네임스페이스 4개"
run kubectl --context "$CTX" apply -f psa/00-namespaces.yaml -f manifests/settlement-namespace.yaml
# shellcheck disable=SC2086 # 네임스페이스 목록을 단어로 나눈다
run kubectl --context "$CTX" get ns $NAMESPACES -L pod-security.kubernetes.io/enforce,pod-security.kubernetes.io/warn

echo
echo "== 2. 이전 실행이 남긴 시험 파드 지우기 (없으면 그냥 지나감)"
for ns in $NAMESPACES; do
  run kubectl --context "$CTX" -n "$ns" delete pod -l app=psa-test --ignore-not-found --wait=true --timeout=90s
done

echo
echo "== 3. 같은 파드를 네 네임스페이스에 적용"
for f in psa/1[0-6]-*.yaml; do
  name="$(awk '/^  name:/{print $2; exit}' "$f")"
  for ns in $NAMESPACES; do show kubectl --context "$CTX" -n "$ns" apply -f "$f"; done
done
echo
printf '%-26s %-15s %-15s %-15s %-15s\n' "파드" "privileged" "baseline" "warn-only" "restricted"
for f in psa/1[0-6]-*.yaml; do
  name="$(awk '/^  name:/{print $2; exit}' "$f")"
  row=""
  for ns in $NAMESPACES; do
    if [ "$DRY_RUN" = 1 ]; then r="?"
    else
      out="$(k -n "$ns" apply -f "$f" 2>&1)"
      if printf '%s' "$out" | grep -q 'Forbidden'; then r="거부"
      elif printf '%s' "$out" | grep -q 'Warning'; then r="허용+경고"
      else r="허용"; fi
      printf '[%s/%s] %s\n' "$ns" "$name" "$out" >>"$LOG"
    fi
    row="$row${row:+ }$r"
  done
  # shellcheck disable=SC2086 # 단어 분리로 열을 나눈다
  printf '%-26s %-15s %-15s %-15s %-15s\n' "$name" $row
  RESULT_ROWS="${RESULT_ROWS:-}$name|$row
"
done
echo
while IFS='|' read -r name row; do
  [ -n "$name" ] || continue
  check "$name" "$(expected "$name")" "$row"
done <<EOF
${RESULT_ROWS:-}
EOF
echo "    # warn-only의 nginx-hostnetwork는 만들어지지만 Pending일 수 있다. 노드가 1대면 psa-privileged의 같은 파드가"
echo "    # hostPort 8080을 먼저 잡기 때문이다(스케줄러 판단, PSA와 무관)."

echo
echo "== 4. 위반 Deployment: 리소스는 만들어지지만 파드는 거부된다 (enforce는 파드에만 적용)"
run kubectl --context "$CTX" -n settlement delete deploy nginx-violating --ignore-not-found --wait=true
run kubectl --context "$CTX" -n settlement apply -f psa/20-deploy-violating.yaml
ev=""
if [ "$DRY_RUN" = 0 ]; then
  i=0
  while [ "$i" -lt 30 ]; do
    ev="$(k -n settlement get events --field-selector reason=FailedCreate -o custom-columns=OBJ:.involvedObject.name,MSG:.message --no-headers 2>/dev/null | grep '^nginx-violating' | head -1)"
    [ -n "$ev" ] && break
    sleep 1; i=$((i + 1))
  done
fi
run kubectl --context "$CTX" -n settlement get deploy nginx-violating
show kubectl --context "$CTX" -n settlement get events --field-selector reason=FailedCreate
[ -n "$ev" ] && printf '  %s\n' "$(printf '%s' "$ev" | cut -c1-220)"
ready="$(k -n settlement get deploy nginx-violating -o jsonpath='{.status.readyReplicas}' 2>/dev/null)"
check "nginx-violating 준비된 파드 수" "0" "${ready:-0}"
check "ReplicaSet FailedCreate에 restricted 위반" "yes" "$(printf '%s' "$ev" | grep -q 'violates PodSecurity "restricted:latest"' && echo yes || echo no)"

echo
echo "== 5. 기준을 지킨 Deployment + Service (Falco 실습이 이 파드를 쓴다)"
run kubectl --context "$CTX" -n settlement apply -f psa/21-deploy-restricted.yaml
run kubectl --context "$CTX" -n settlement rollout status deploy/nginx-restricted --timeout=120s
check "nginx-restricted 사용 가능 파드 수" "2" "$(k -n settlement get deploy nginx-restricted -o jsonpath='{.status.availableReplicas}' 2>/dev/null)"

echo
echo "== 6. 운영 중 네임스페이스에 enforce를 걸기 전 점검 (--dry-run=server, 레이블은 바뀌지 않는다)"
run kubectl --context "$CTX" label --dry-run=server --overwrite ns psa-privileged pod-security.kubernetes.io/enforce=restricted
dry=""
[ "$DRY_RUN" = 1 ] || dry="$(k label --dry-run=server --overwrite ns psa-privileged pod-security.kubernetes.io/enforce=restricted 2>&1)"
[ "$DRY_RUN" = 1 ] || printf '%s\n' "$dry" >>"$LOG"
check "dry-run 경고에 나온 위반 파드 수" "5" "$(printf '%s\n' "$dry" | grep -c '^Warning: nginx-')"
check "psa-privileged의 enforce 레이블은 그대로 없음" "" "$(k get ns psa-privileged -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}' 2>/dev/null)"

echo
if [ "$DRY_RUN" = 1 ]; then echo "lab-psa: dry-run"; exit 0; fi
echo "결과 원문: $LOG"
echo "lab-psa: PASS $PASS, FAIL $FAIL"
[ "$FAIL" = 0 ]
