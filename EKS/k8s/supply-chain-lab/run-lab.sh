#!/usr/bin/env bash
# 클라우드 시큐리티 9기 7주차 실습 키트: 내 노트북에서 파이프라인 한 바퀴
#
#   ./run-lab.sh preflight      # Docker·minikube·kubectl·trivy·cosign·jq 확인
#   ./run-lab.sh up             # minikube(cs9-week7) + 로컬 레지스트리 localhost:5001
#   ./run-lab.sh build          # 1 빌드: app/Dockerfile → localhost:5001/cs9-web:release
#   ./run-lab.sh gate           # 2 검사·중단: 기준 이미지(멈춤) / 빌드 이미지(통과) / 없는 이미지(멈춤) / --exit-code 없음(통과로 보임)
#   ./run-lab.sh sbom           # 3 SBOM: 레지스트리에 올리고 digest 확정, CycloneDX SBOM을 digest 이름으로 저장
#   ./run-lab.sh deploy         # 4 digest로 배포, 실행 중 imageID가 승인 digest와 같은지 확인
#   ./run-lab.sh drift          # 5 같은 태그에 파이프라인 밖 이미지를 덮어쓰고, 태그로 배포하면 무엇이 도는지 확인
#   ./run-lab.sh restore        # 6 승인 digest로 되돌리기 (같은 게이트를 다시 통과한 digest만)
#   ./run-lab.sh verify-public  # 7 공개 실습 이미지의 keyless 서명·출처 증명 검증 (읽기 전용, 신원 일치/불일치)
#   ./run-lab.sh sbom-query     # 8 침해 공지 가정: 저장한 SBOM에서 패키지·버전으로 영향 digest 찾기
#   ./run-lab.sh verify         # 실행한 단계의 기대 결과를 다시 확인하고 PASS/FAIL 요약
#   ./run-lab.sh down | clean   # minikube 멈춤 | minikube 프로필·레지스트리 컨테이너·실습 산출물 삭제
#
# 여러 단계를 이어 쓸 수 있다: ./run-lab.sh up build gate sbom deploy drift restore verify
# 실행할 명령은 먼저 "$ 명령" 형태로 찍힌다. --dry-run을 앞에 붙이면 찍기만 하고 실행하지 않는다.
# kubectl은 항상 --context cs9-week7로 호출하므로 현재 kubectl 컨텍스트를 바꾸지 않는다(up 제외: minikube start가 바꾼다).

set -u

PROFILE=${PROFILE:-cs9-week7}
REG_NAME=${REG_NAME:-cs9-registry}
REG_PORT=${REG_PORT:-5001}
REPO="localhost:${REG_PORT}/cs9-web"
BASE="nginxinc/nginx-unprivileged:1.29-alpine@sha256:0c79d56aee561a1d81c63f00eee5fb5fe29279560cdc55e91425133104c7fbe6"
PUBLIC_IMAGE="ghcr.io/twodragon0/cs9-supply-chain-lab@sha256:83e469910d59f5746c15e49fb15fcc0244b02d17e3006b9941901a0378d9a972"
PUBLIC_REPO="Twodragon0/cs9-supply-chain-lab"
PUBLIC_IDENTITY="https://github.com/${PUBLIC_REPO}/.github/workflows/release.yml@refs/heads/main"
ATTACKER_IDENTITY="https://github.com/attacker-org/cs9-supply-chain-lab/.github/workflows/release.yml@refs/heads/main"
ISSUER="https://token.actions.githubusercontent.com"
PLATFORM=${PLATFORM:-}

HERE=$(cd "$(dirname "$0")" && pwd)
OUT="$HERE/.out"
DRY=0
K="kubectl --context $PROFILE"

say()  { printf '\n\033[1m== %s\033[0m\n' "$*"; }
run()  { printf '$ %s\n' "$*"; [ "$DRY" = 1 ] && return 0; eval "$@"; }
die()  { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
need() { command -v "$1" >/dev/null 2>&1; }
mark() { [ "$DRY" = 1 ] || : > "$OUT/done.$1"; }
set_state() { [ "$DRY" = 1 ] || echo "$1" > "$OUT/deploy.state"; }   # 마지막 배포 방식: digest | tag
done_mark() { [ -f "$OUT/done.$1" ]; }
approved() { if [ "$DRY" = 1 ]; then echo "sha256:<승인 digest>"; else cat "$OUT/approved.digest" 2>/dev/null; fi; }
tag_digest() { docker buildx imagetools inspect "${REPO}:release" --format '{{json .Manifest}}' | jq -r .digest; }

cmd_preflight() {
  say "preflight"
  if [ "$DRY" = 1 ]; then
    echo "(dry-run) Docker 엔진 연결, docker buildx, minikube·kubectl·trivy·cosign·jq 설치, localhost:${REG_PORT} 사용 여부를 확인한다"
    return 0
  fi
  local ok=1
  docker version --format 'Docker Engine {{.Server.Version}}' 2>/dev/null || { echo "Docker 엔진에 연결할 수 없다. Docker Desktop을 먼저 실행한다."; ok=0; }
  for t in minikube kubectl trivy cosign jq; do
    if need "$t"; then printf '%-9s %s\n' "$t" "$(command -v "$t")"; else echo "$t 없음 (macOS: brew install $t, Linux·WSL2: 각 도구의 설치 문서)"; ok=0; fi
  done
  docker buildx version >/dev/null 2>&1 || { echo "docker buildx 없음 (Docker Desktop에는 포함, Linux는 docker-buildx-plugin 설치)"; ok=0; }
  need gh && echo "gh        $(command -v gh) (verify-public의 출처 증명 검증에 사용, 없으면 그 단계만 건너뜀)"
  if need curl && curl -fsS -m 2 "http://localhost:${REG_PORT}/v2/" >/dev/null 2>&1; then
    docker inspect "$REG_NAME" >/dev/null 2>&1 || { echo "localhost:${REG_PORT}를 다른 프로그램이 쓰고 있다. REG_PORT=5002 ./run-lab.sh ... 처럼 바꾼다."; ok=0; }
  fi
  [ "$ok" = 1 ] || die "준비물을 채운 뒤 다시 실행한다."
  echo "preflight OK"
}

cmd_up() {
  say "up: minikube 프로필 ${PROFILE}와 로컬 레지스트리 ${REG_NAME} (localhost:${REG_PORT})"
  [ "$DRY" = 1 ] || mkdir -p "$OUT"
  # 프로필을 지웠다 다시 만들 때 레지스트리가 옛 네트워크의 노드 IP를 쥐고 있으면 'address already in use'로 실패한다
  run "docker network disconnect -f $PROFILE $REG_NAME 2>/dev/null || true"
  run "minikube start -p $PROFILE --driver=docker"
  if ! docker inspect "$REG_NAME" >/dev/null 2>&1; then
    run "docker run -d --restart=always -p 127.0.0.1:${REG_PORT}:5000 --name $REG_NAME registry:3"
  fi
  # 노드(minikube 컨테이너)에서도 같은 이름 localhost:${REG_PORT}로 받도록: 레지스트리를 minikube 네트워크에 붙이고 containerd hosts.toml로 연결
  run "docker network connect $PROFILE $REG_NAME 2>/dev/null || true"
  run "minikube -p $PROFILE ssh -- \"sudo mkdir -p /etc/containerd/certs.d/localhost:${REG_PORT} && printf '[host.\\\"http://${REG_NAME}:5000\\\"]\\n  capabilities = [\\\"pull\\\", \\\"resolve\\\"]\\n' | sudo tee /etc/containerd/certs.d/localhost:${REG_PORT}/hosts.toml >/dev/null\""
  run "$K wait --for=condition=Ready node --all --timeout=180s"
  run "curl -fsS http://localhost:${REG_PORT}/v2/_catalog"
  mark up
}

cmd_build() {
  say "1 빌드: 소스(app/) → 이미지 ${REPO}:release"
  run "docker build -t ${REPO}:release '$HERE/app'"
  echo "취약점 DB를 미리 받아 둔다(수업 당일 동시 다운로드 방지)"
  run "trivy image --download-db-only --quiet"
  mark build
}

cmd_gate() {
  say "2 검사와 중단 조건: HIGH·CRITICAL 1건 이상이면 멈춘다 (trivy --exit-code 1)"
  [ "$DRY" = 1 ] || mkdir -p "$OUT"
  local rc
  echo "[2-1] 기준 이미지(6주차 원본 nginx) — 멈춰야 한다"
  run "trivy image --quiet --platform $PLATFORM --severity HIGH,CRITICAL --exit-code 1 --format json -o '$OUT/gate-base.json' '$BASE'"; rc=$?
  [ "$DRY" = 1 ] || { echo "종료 코드 $rc → $([ $rc -ne 0 ] && echo 중단 || echo 통과)"; jq -r '[.Results[].Vulnerabilities[]?] | group_by(.Severity) | map("\(.[0].Severity) \(length)") | join(", ")' "$OUT/gate-base.json"; echo "base $rc" > "$OUT/gate.txt"; }
  echo "[2-2] 빌드한 이미지(apk upgrade 적용) — 통과해야 한다"
  run "trivy image --quiet --platform $PLATFORM --severity HIGH,CRITICAL --exit-code 1 '${REPO}:release'"; rc=$?
  [ "$DRY" = 1 ] || { echo "종료 코드 $rc → $([ $rc -ne 0 ] && echo 중단 || echo 통과)"; echo "built $rc" >> "$OUT/gate.txt"; }
  echo "[2-3] 검사기 오류(없는 이미지) — 결과가 없으면 통과가 아니라 중단 (fail closed)"
  run "trivy image --quiet --platform $PLATFORM --severity HIGH,CRITICAL --exit-code 1 '${REPO}:no-such-tag' >/dev/null 2>&1"; rc=$?
  [ "$DRY" = 1 ] || { echo "종료 코드 $rc → $([ $rc -ne 0 ] && echo 중단 || echo 통과)"; echo "missing $rc" >> "$OUT/gate.txt"; }
  echo "[2-4] 함정: --exit-code를 빼면 취약점이 있어도 종료 코드 0 (fail open)"
  run "trivy image --quiet --platform $PLATFORM --severity HIGH,CRITICAL '$BASE' >/dev/null"; rc=$?
  [ "$DRY" = 1 ] || { echo "종료 코드 $rc → 파이프라인은 '통과'로 읽는다"; echo "noexit $rc" >> "$OUT/gate.txt"; }
  mark gate
}

cmd_sbom() {
  say "3 레지스트리에 올리고 digest 확정, SBOM을 digest 이름으로 보관"
  [ "$DRY" = 1 ] || mkdir -p "$OUT/sboms"
  run "docker push -q ${REPO}:release"
  local d
  if [ "$DRY" = 1 ]; then d="sha256:<digest>"; else d=$(tag_digest); fi
  echo "승인 후보 digest: $d"
  [ "$DRY" = 1 ] || echo "$d" > "$OUT/approved.digest"
  echo "관찰: BuildKit이 이미지와 함께 올린 빌드 출처 증명(서명 없음)에 기준 이미지 digest가 적혀 있다"
  run "docker buildx imagetools inspect '${REPO}@${d}' --format '{{json .Provenance}}' | jq -r '.SLSA.buildDefinition.resolvedDependencies[]?.uri // empty' | grep . || echo '(출처 증명 없음: Docker 클래식 이미지 저장소는 증명을 붙이지 않는다. Docker Desktop은 containerd 저장소라 붙는다)'"
  run "trivy image --quiet --platform $PLATFORM --format cyclonedx -o '$OUT/sboms/${d#sha256:}.cdx.json' '${REPO}@${d}'"
  [ "$DRY" = 1 ] || jq -r '"SBOM \(.bomFormat) \(.specVersion), 구성 요소 \(.components|length)개"' "$OUT/sboms/${d#sha256:}.cdx.json"
  mark sbom
}

cmd_deploy() {
  say "4 digest로 배포하고, 실행 중인 imageID가 승인 digest와 같은지 확인"
  local d; d=$(approved); [ -n "$d" ] || [ "$DRY" = 1 ] || die "먼저 ./run-lab.sh sbom"
  run "sed 's|\${DIGEST}|$d|' '$HERE/k8s/web-deploy.tmpl.yaml' | $K apply -f -"
  run "$K rollout status deploy/cs9-web --timeout=120s"
  run "$K get pods -l app=cs9-web -o custom-columns=NAME:.metadata.name,IMAGEID:.status.containerStatuses[0].imageID"
  set_state digest
  mark deploy
}

running_ids() { $K get pods -l app=cs9-web -o jsonpath='{range .items[*]}{.status.containerStatuses[0].imageID}{"\n"}{end}' | sed 's/.*@//' | sort -u; }

wait_settled() {
  [ "$DRY" = 1 ] && return 0
  $K rollout status deploy/cs9-web --timeout=120s >/dev/null
  local i=0
  while [ "$($K get pods -l app=cs9-web --no-headers 2>/dev/null | wc -l | tr -d ' ')" != 1 ] && [ $i -lt 60 ]; do sleep 2; i=$((i+1)); done
}

cmd_drift() {
  say "5 파이프라인 밖에서 같은 태그(:release)에 다른 이미지를 덮어쓰면?"
  if [ "$DRY" = 0 ]; then
    mkdir -p "$OUT/rogue"
    printf 'FROM %s\nCOPY index.html /usr/share/nginx/html/index.html\n' "$BASE" > "$OUT/rogue/Dockerfile"
    printf '<p>cs9-week7-web release 1 (rebuilt outside the pipeline)</p>\n' > "$OUT/rogue/index.html"
  fi
  run "docker build -q -t ${REPO}:release '$OUT/rogue' >/dev/null && docker push -q ${REPO}:release"
  if [ "$DRY" = 0 ]; then
    local d2; d2=$(tag_digest); echo "$d2" > "$OUT/rogue.digest"
    echo "승인 digest   $(approved)"; echo ":release 태그 $d2  ← 태그가 옮겨졌다"
  fi
  echo "[5-1] digest로 고정한 배포는 그대로다"
  run "$K get pods -l app=cs9-web -o custom-columns=NAME:.metadata.name,IMAGEID:.status.containerStatuses[0].imageID"
  echo "[5-2] 같은 게이트를 태그에 다시 걸면 멈춘다"
  run "trivy image --quiet --platform $PLATFORM --severity HIGH,CRITICAL --exit-code 1 --format json -o '$OUT/gate-tag.json' '${REPO}:release'"
  [ "$DRY" = 1 ] || jq -r '"HIGH·CRITICAL \([.Results[].Vulnerabilities[]?]|length)건"' "$OUT/gate-tag.json"
  echo "[5-3] 누군가 게이트를 건너뛰고 태그로 배포하면 (6주차 W6-001 상황)"
  run "$K set image deploy/cs9-web web=${REPO}:release"
  set_state tag
  wait_settled
  run "$K get deploy cs9-web -o jsonpath='{.spec.template.spec.containers[0].image}{\"\\n\"}'"
  run "$K get pods -l app=cs9-web -o custom-columns=NAME:.metadata.name,IMAGEID:.status.containerStatuses[0].imageID"
  mark drift
}

cmd_restore() {
  say "6 승인 digest로 되돌리기: 같은 게이트를 지금 다시 통과하는 digest만"
  echo "(실제 파이프라인이라면 서명·출처 검증도 다시 통과해야 한다. 실습 이미지는 서명하지 않았으므로 취약점 게이트만 다시 건다)"
  local d; d=$(approved); [ -n "$d" ] || [ "$DRY" = 1 ] || die "먼저 ./run-lab.sh sbom"
  run "trivy image --quiet --platform $PLATFORM --severity HIGH,CRITICAL --exit-code 1 '${REPO}@${d}' >/dev/null" || die "승인 digest도 지금 게이트를 통과하지 못한다. 롤백 대신 수정 빌드(roll forward)."
  run "sed 's|\${DIGEST}|$d|' '$HERE/k8s/web-deploy.tmpl.yaml' | $K apply -f -"
  wait_settled
  run "$K get pods -l app=cs9-web -o custom-columns=NAME:.metadata.name,IMAGEID:.status.containerStatuses[0].imageID"
  set_state digest
  mark restore
}

cmd_verify_public() {
  say "7 keyless 서명과 출처 증명 검증 (공개 실습 이미지, 읽기 전용)"
  [ "$DRY" = 1 ] || mkdir -p "$OUT"
  echo "[7-1] 기대한 신원(우리 release.yml, main)으로 — 통과해야 한다"
  run "cosign verify '$PUBLIC_IMAGE' --certificate-identity '$PUBLIC_IDENTITY' --certificate-oidc-issuer '$ISSUER' > '$OUT/cosign-ok.json'"
  local rc=$?
  [ "$DRY" = 1 ] || { echo "종료 코드 $rc"; echo "public-ok $rc" > "$OUT/public.txt"; }
  echo "[7-2] 다른 조직의 같은 이름 워크플로를 기대하면 — 거부돼야 한다"
  run "cosign verify '$PUBLIC_IMAGE' --certificate-identity '$ATTACKER_IDENTITY' --certificate-oidc-issuer '$ISSUER' >/dev/null 2>'$OUT/cosign-bad.err'"
  rc=$?
  [ "$DRY" = 1 ] || { echo "종료 코드 $rc"; grep -m1 'no matching CertificateIdentity found' "$OUT/cosign-bad.err" | cut -c1-240; echo "public-bad $rc" >> "$OUT/public.txt"; }
  if [ "$DRY" = 1 ] || { need gh && gh auth status >/dev/null 2>&1; }; then
    echo "[7-3] 출처 증명: 어느 저장소·커밋·워크플로에서 빌드됐나"
    run "gh attestation verify 'oci://$PUBLIC_IMAGE' -R $PUBLIC_REPO --format json > '$OUT/attest.json'"
    [ "$DRY" = 1 ] || jq -r '.[0].verificationResult | "predicateType  \(.statement.predicateType)\n커밋           \(.signature.certificate.sourceRepositoryDigest)\n워크플로       \(.signature.certificate.buildSignerURI)\n실행           \(.signature.certificate.runInvocationURI)"' "$OUT/attest.json"
    echo "[7-4] 다른 저장소의 증명을 기대하면 — 실패해야 한다"
    run "gh attestation verify 'oci://$PUBLIC_IMAGE' -R attacker-org/cs9-supply-chain-lab 2>&1 | tail -1"
  else
    echo "[7-3] gh가 없거나 로그인하지 않아 출처 증명 검증은 건너뛴다 (gh auth login 후 다시)"
  fi
  mark verify-public
}

cmd_sbom_query() {
  say "8 침해 공지 가정: '이 패키지·버전이 우리 어느 digest에 들어 있나?'"
  local pkg=${PKG:-libcrypto3} ver=${VER:-}
  [ "$DRY" = 1 ] && ver=${ver:-<버전>}
  [ -n "$ver" ] || ver=$(jq -r --arg n "$pkg" '.components[]? | select(.name==$n) | .version' "$OUT"/sboms/*.cdx.json 2>/dev/null | head -1)
  echo "찾는 패키지: $pkg $ver (실습에서는 실제로 들어 있는 버전을 골라 '영향 있음'을 본다. PKG·VER로 바꿀 수 있다)"
  run "for f in '$OUT'/sboms/*.cdx.json; do jq -e --arg n '$pkg' --arg v '$ver' '.components[]? | select(.name==\$n and .version==\$v)' \"\$f\" >/dev/null && echo \"affected: sha256:\$(basename \"\$f\" .cdx.json)\"; done"
  mark sbom-query
}

PASS=0; FAIL=0
check() { if [ "$1" = PASS ]; then PASS=$((PASS+1)); else FAIL=$((FAIL+1)); fi; printf '%s  %s\n' "$1" "$2"; }
expect() { local msg=$1; shift; if "$@" >/dev/null 2>&1; then check PASS "$msg"; else check FAIL "$msg"; fi; }

cmd_verify() {
  say "verify: 실행한 단계의 기대 결과"
  PASS=0; FAIL=0
  if [ "$DRY" = 1 ]; then
    echo "(dry-run) .out/의 기록으로 게이트 종료 코드, 승인 digest·SBOM, 실행 중 imageID, 공개 이미지 검증 결과를 확인한다"
    return 0
  fi
  if done_mark gate; then
    expect "기준 이미지는 게이트에서 멈췄다(종료 코드 1)" grep -qx 'base 1' "$OUT/gate.txt"
    expect "빌드한 이미지는 게이트를 통과했다(종료 코드 0)" grep -qx 'built 0' "$OUT/gate.txt"
    expect "없는 이미지(검사기 오류)는 멈췄다" grep -Eq '^missing [1-9]' "$OUT/gate.txt"
    expect "--exit-code 없이는 취약 이미지도 0으로 끝났다(fail open 재현)" grep -qx 'noexit 0' "$OUT/gate.txt"
  fi
  if done_mark sbom; then
    expect "승인 digest와 SBOM 파일이 있다" test -s "$OUT/sboms/$(approved | sed 's/^sha256://').cdx.json"
  fi
  case "$(cat "$OUT/deploy.state" 2>/dev/null)" in
    digest) expect "실행 중인 파드의 imageID가 승인 digest와 같다" test "$(running_ids)" = "$(approved)" ;;
    tag)    expect "태그로 배포하자 승인되지 않은 digest가 실행됐다(드리프트 재현)" test "$(running_ids)" = "$(cat "$OUT/rogue.digest")" ;;
  esac
  if done_mark verify-public; then
    expect "기대 신원으로 cosign verify 통과" grep -qx 'public-ok 0' "$OUT/public.txt"
    expect "다른 신원으로 cosign verify 거부" grep -Eq '^public-bad [1-9]' "$OUT/public.txt"
  fi
  [ $((PASS+FAIL)) -gt 0 ] || check FAIL "아직 실행한 단계가 없다"
  echo "PASS $PASS / FAIL $FAIL"
  [ "$FAIL" = 0 ]
}

cmd_down()  { say "down"; run "minikube stop -p $PROFILE"; }
cmd_clean() {
  say "clean: 프로필 ${PROFILE}, 레지스트리 ${REG_NAME}, 산출물 .out/ 삭제"
  run "minikube delete -p $PROFILE"
  run "docker rm -f $REG_NAME >/dev/null 2>&1 || true"
  run "rm -rf '$OUT'"
}

[ $# -gt 0 ] || { sed -n '2,20p' "$0"; exit 0; }
SUBS=""
for arg in "$@"; do
  [ "$arg" = --dry-run ] && DRY=1
done
for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY=1 ;;
    preflight|up|build|gate|sbom|deploy|drift|restore|verify-public|sbom-query|verify|down|clean) SUBS="$SUBS $arg" ;;
    *) die "알 수 없는 하위 명령: $arg" ;;
  esac
done
[ "$DRY" = 1 ] || mkdir -p "$OUT"
# 레지스트리의 이미지는 인덱스(이미지 + 빌드 출처 증명)라서 trivy가 받을 플랫폼을 이 Docker 엔진의 아키텍처로 지정한다
# (Trivy 0.69.3 실측: 지정하지 않으면 원격 조회에서 'no child with platform linux/amd64 in index'로 실패)
[ -n "$PLATFORM" ] || [ "$DRY" = 1 ] || PLATFORM=$(docker version --format '{{.Server.Os}}/{{.Server.Arch}}' 2>/dev/null || echo linux/amd64)
[ -n "$PLATFORM" ] || PLATFORM="linux/<arch>"
for s in $SUBS; do
  case "$s" in
    preflight) cmd_preflight ;;
    up) cmd_up ;;
    build) cmd_build ;;
    gate) cmd_gate ;;
    sbom) cmd_sbom ;;
    deploy) cmd_deploy ;;
    drift) cmd_drift ;;
    restore) cmd_restore ;;
    verify-public) cmd_verify_public ;;
    sbom-query) cmd_sbom_query ;;
    verify) cmd_verify ;;
    down) cmd_down ;;
    clean) cmd_clean ;;
  esac
done
