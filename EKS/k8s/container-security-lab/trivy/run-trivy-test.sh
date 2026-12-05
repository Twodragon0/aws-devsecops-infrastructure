#!/usr/bin/env bash
# 이미지·설정·클러스터를 Trivy로 점검하고, HIGH/CRITICAL 게이트(--exit-code 1)가 막을 것만 막는지 확인한다.
#
#   1. 기준 이미지(nginx-unprivileged)를 digest로 스캔 → 게이트가 막아야 한다
#   2. .trivyignore.yaml(사유·만료일 있는 예외)을 걸면 무엇이 빠지는지
#   3. Dockerfile(digest 고정 + apk upgrade + USER 101)로 하드닝 이미지 빌드 후 스캔 → 게이트 통과
#   4. CycloneDX SBOM 생성 후 `trivy sbom`으로 다시 스캔 (이미지 없이 SBOM만으로 재평가)
#   5. `trivy config`: Dockerfile과 실습 매니페스트
#   6. `trivy k8s`: settlement 네임스페이스에서 실제로 도는 워크로드
#
#   ./trivy/run-trivy-test.sh                 # 실행 (현재 kubectl 컨텍스트는 바꾸지 않는다)
#   DRY_RUN=1 ./trivy/run-trivy-test.sh       # 명령만 출력
#
# 환경 변수: CTX(기본 cs9-week6), DRY_RUN, OUT_DIR(기본 .state, 실습 폴더 기준),
#   TRIVY_CACHE_DIR(기본 $OUT_DIR/trivy-cache, 수업용 전용 캐시), TRIVY_IGNORE_UNFIXED=1(고칠 버전이 없는 취약점 제외),
#   TRIVY_COMPARE=1(nginx:1.29-alpine, nginx:1.29도 비교 스캔), HARDENED_IMAGE(기본 cs9-week6/nginx-hardened:local),
#   SKIP_K8S=1(trivy k8s 건너뛰기)
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LAB="$(dirname "$HERE")"
CTX="${CTX:-cs9-week6}"
DRY_RUN="${DRY_RUN:-0}"
OUT_DIR="${OUT_DIR:-.state}"   # 실습 폴더 기준
OUT="$OUT_DIR/trivy"
export TRIVY_CACHE_DIR="${TRIVY_CACHE_DIR:-$LAB/$OUT_DIR/trivy-cache}"
export TRIVY_NO_PROGRESS="${TRIVY_NO_PROGRESS:-true}" TRIVY_SKIP_VERSION_CHECK="${TRIVY_SKIP_VERSION_CHECK:-true}"   # 수업 화면용: 진행 막대·새 버전 안내 숨김
HARDENED_IMAGE="${HARDENED_IMAGE:-cs9-week6/nginx-hardened:local}"
PASS=0
FAIL=0
cd "$LAB" || exit 1   # 출력하는 경로는 실습 폴더 기준이다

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
# rc_of 명령...: 출력하고 실행한 뒤 종료 코드를 RC에 남긴다(게이트 결과를 보려고 실패해도 멈추지 않는다).
rc_of() { show "$@"; RC=0; [ "$DRY_RUN" = 1 ] && return 0; "$@" || RC=$?; }
check() { # check 설명 기대 실제
  if [ "$DRY_RUN" = 1 ]; then printf '[DRY] %s (기대: %s)\n' "$1" "$2"; return 0; fi
  if [ "$2" = "$3" ]; then PASS=$((PASS + 1)); printf '[PASS] %s: %s\n' "$1" "$3"
  else FAIL=$((FAIL + 1)); printf '[FAIL] %s: 기대=%s 실제=%s\n' "$1" "$2" "$3"; fi
}
vulns() { jq '[.Results[]?.Vulnerabilities[]? | select(.Severity == "HIGH" or .Severity == "CRITICAL")] | length' "$1" 2>/dev/null; }
sev() { jq "[.Results[]?.Vulnerabilities[]? | select(.Severity == \"$2\")] | length" "$1" 2>/dev/null; }
summary() { # summary 이름 json
  [ "$DRY_RUN" = 1 ] && return 0
  printf '    %s: HIGH/CRITICAL %s (HIGH %s, CRITICAL %s), 고칠 버전 없음 %s, 비밀값 %s, 설정 오류 %s\n' "$1" \
    "$(vulns "$2")" "$(sev "$2" HIGH)" "$(sev "$2" CRITICAL)" \
    "$(jq '[.Results[]?.Vulnerabilities[]? | select((.FixedVersion // "") == "")] | length' "$2")" \
    "$(jq '[.Results[]?.Secrets[]?] | length' "$2")" \
    "$(jq '[.Results[]?.Misconfigurations[]? | select(.Status == "FAIL")] | length' "$2")"
  printf '%s %s\n' "$1" "$(vulns "$2")" >>"$OUT/summary.txt"
}

for c in trivy jq docker; do
  if [ "$DRY_RUN" = 0 ] && ! command -v "$c" >/dev/null 2>&1; then
    echo "ERROR: $c가 없다 (macOS: brew install $c, Docker는 Docker Desktop)" >&2
    exit 1
  fi
done

BASE_REF="$(awk '/^FROM /{print $2; exit}' trivy/Dockerfile)"
# 이미지 스캔 공통 옵션: 취약점·비밀값·설정 오류를 한 번에, HIGH/CRITICAL만.
SCAN=(--scanners "vuln,secret,misconfig" --severity "HIGH,CRITICAL")
if [ "${TRIVY_IGNORE_UNFIXED:-0}" = 1 ]; then SCAN+=(--ignore-unfixed); fi

printf '== Trivy 실습 (TRIVY_CACHE_DIR=%s)\n' "$TRIVY_CACHE_DIR"
[ "$DRY_RUN" = 1 ] || { mkdir -p "$OUT" "$TRIVY_CACHE_DIR"; : >"$OUT/summary.txt"; }
run trivy --version
run trivy image --download-db-only

echo
echo "== 1. 기준 이미지를 태그가 아니라 digest로 스캔 (태그는 움직이지만 digest는 그 바이트 그대로다)"
echo "    # BASE_REF=$BASE_REF  (trivy/Dockerfile의 FROM과 같은 값)"
rc_of trivy image "${SCAN[@]}" --exit-code 1 --format json --output "$OUT_DIR/trivy/base.json" "$BASE_REF"
summary "기준 이미지" "$OUT/base.json"
[ "$DRY_RUN" = 1 ] || jq -r '.Results[]?.Vulnerabilities[]? | select(.Severity == "CRITICAL") | "    CRITICAL \(.VulnerabilityID) \(.PkgName) \(.InstalledVersion) -> \(.FixedVersion // "-")"' "$OUT/base.json"
check "기준 이미지: 게이트(--exit-code 1)가 막음" "1" "$RC"

echo
echo "== 2. 예외 파일(.trivyignore.yaml): 사유와 만료일이 있는 예외만 둔다"
rc_of trivy image --scanners vuln --severity HIGH,CRITICAL --ignorefile trivy/.trivyignore.yaml --format json --output "$OUT_DIR/trivy/base-ignored.json" "$BASE_REF"
[ "$DRY_RUN" = 1 ] || printf '    예외 적용 전 %s건 → 적용 후 %s건 (만료일이 지나면 다시 잡힌다)\n' "$(vulns "$OUT/base.json")" "$(vulns "$OUT/base-ignored.json")"

echo
echo "== 3. 하드닝 이미지 빌드(digest 고정 + apk upgrade + USER 101 + HEALTHCHECK) 후 같은 게이트"
run docker build -t "$HARDENED_IMAGE" trivy
rc_of trivy image "${SCAN[@]}" --exit-code 1 --format json --output "$OUT_DIR/trivy/hardened.json" "$HARDENED_IMAGE"
summary "하드닝 이미지" "$OUT/hardened.json"
check "하드닝 이미지: 게이트 통과" "0" "$RC"
check "하드닝 이미지: HIGH/CRITICAL 0건" "0" "$( [ "$DRY_RUN" = 1 ] || vulns "$OUT/hardened.json")"
check "하드닝 이미지: 실행 사용자 101 (비root)" "101" "$(docker image inspect -f '{{.Config.User}}' "$HARDENED_IMAGE" 2>/dev/null)"

echo
echo "== 4. SBOM(CycloneDX)을 만들어 두고 나중에 SBOM만으로 다시 스캔"
run trivy image --format cyclonedx --output "$OUT_DIR/trivy/base.cdx.json" "$BASE_REF"
run trivy image --format cyclonedx --output "$OUT_DIR/trivy/hardened.cdx.json" "$HARDENED_IMAGE"
rc_of trivy sbom --severity HIGH,CRITICAL --format json --output "$OUT_DIR/trivy/base-sbom.json" "$OUT_DIR/trivy/base.cdx.json"
check "기준 이미지 SBOM 재스캔 건수 = 이미지 스캔 건수" "$( [ "$DRY_RUN" = 1 ] || vulns "$OUT/base.json")" "$( [ "$DRY_RUN" = 1 ] || vulns "$OUT/base-sbom.json")"
rc_of trivy sbom --severity HIGH,CRITICAL --exit-code 1 "$OUT_DIR/trivy/hardened.cdx.json"
check "하드닝 이미지 SBOM 재스캔: 게이트 통과" "0" "$RC"

echo
echo "== 5. trivy config: Dockerfile과 실습 매니페스트"
rc_of trivy config --exit-code 1 trivy/Dockerfile
check "Dockerfile 설정 점검(모든 심각도) 통과" "0" "$RC"
# config_ids 결과.json: 파일마다 실패한 검사 ID를 한 줄로
config_ids() { [ "$DRY_RUN" = 1 ] || jq -r '.Results[]? | "    \(.Target): \([.Misconfigurations[]? | select(.Status == "FAIL") | .ID] | unique | join(",") | if . == "" then "-" else . end)"' "$1"; }
run trivy config --severity HIGH,CRITICAL --format json --output "$OUT_DIR/trivy/config-psa.json" psa
config_ids "$OUT/config-psa.json"
echo "    # KSV-0014(readOnlyRootFilesystem)는 PSA restricted가 요구하지 않지만 Trivy는 HIGH로 본다. 두 기준은 다르다."
ids_of() { [ "$DRY_RUN" = 1 ] || jq -r --arg t "$1" '[.Results[]? | select(.Target == $t) | .Misconfigurations[]? | select(.Status == "FAIL") | .ID] | unique | join(",")' "$OUT/config-psa.json"; }
check "12-nginx-privileged.yaml에 KSV-0017(privileged)" "yes" "$(ids_of 12-nginx-privileged.yaml | grep -q KSV-0017 && echo yes || echo no)"
check "15-nginx-hostnetwork.yaml에 KSV-0009(hostNetwork)" "yes" "$(ids_of 15-nginx-hostnetwork.yaml | grep -q KSV-0009 && echo yes || echo no)"
check "10-nginx-restricted.yaml은 KSV-0014만" "KSV-0014" "$(ids_of 10-nginx-restricted.yaml)"
run trivy config --severity HIGH,CRITICAL --format json --output "$OUT_DIR/trivy/config-ecr.json" ecr
config_ids "$OUT/config-ecr.json"

echo
echo "== 6. trivy k8s: settlement에서 실제로 도는 워크로드 (노드 수집기는 끄고 요약만)"
if [ "${SKIP_K8S:-0}" = 1 ]; then
  echo "    # SKIP_K8S=1이라 건너뛴다"
else
  rc_of trivy k8s "$CTX" --include-namespaces settlement --scanners vuln,misconfig --severity HIGH,CRITICAL --disable-node-collector --report summary
  check "trivy k8s 실행 완료" "0" "$RC"
fi

if [ "${TRIVY_COMPARE:-0}" = 1 ]; then
  echo
  echo "== 7. (선택) 공식 nginx 이미지와 비교: 같은 nginx라도 기준 이미지에 따라 건수가 다르다"
  for img in nginx:1.29-alpine nginx:1.29; do
    f="$OUT_DIR/trivy/compare-$(printf '%s' "$img" | tr ':/' '__').json"
    rc_of trivy image --scanners vuln --severity HIGH,CRITICAL --format json --output "$f" "$img"
    summary "$img" "$f"
  done
fi

echo
if [ "$DRY_RUN" = 1 ]; then echo "lab-trivy: dry-run"; exit 0; fi
echo "결과 파일: $OUT"
echo "lab-trivy: PASS $PASS, FAIL $FAIL"
[ "$FAIL" = 0 ]
