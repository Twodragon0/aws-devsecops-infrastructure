#!/usr/bin/env bash
# 하드닝 이미지(../trivy/Dockerfile)를 ECR에 멀티 아키텍처(amd64+arm64)로 올리고, 스캔 결과를 플랫폼별로 읽은 뒤
# digest로 고정해 settlement 네임스페이스에 배포한다. AWS에 쓰기가 일어나는 유일한 실습이라 기본으로 실행되지 않는다.
#
#   AWS_ACCOUNT_ID=123456789012 AWS_REGION=ap-northeast-2 ECR_REPOSITORY=container-security-lab/nginx-hardened \
#     AWS_PROFILE=my-profile ./ecr/push-to-ecr.sh
#   DRY_RUN=1 ./ecr/push-to-ecr.sh            # 명령만 출력 (AWS·Docker·클러스터에 아무것도 하지 않음, 값은 예시로 채움)
#
# 필수(실행 시): AWS_ACCOUNT_ID, AWS_REGION, ECR_REPOSITORY. 기본값이 없어 다른 계정·리전에 잘못 올리는 일을 막는다.
# 선택: AWS_PROFILE(기본값 없음, 비우면 aws CLI 기본 자격 증명 체인), IMAGE_TAG(기본 1.29-alpine-오늘날짜),
#   BUILDX_BUILDER(기본 cs9-week6-builder), CTX(기본 cs9-week6), SKIP_DEPLOY=1(클러스터 배포 생략), OUT_DIR
#
# 저장소 설정: 태그 변경 불가(IMMUTABLE), 푸시할 때 기본 스캔(scanOnPush), AES256 암호화.
# 수명 주기 정책은 만들지 않는다. 특히 "태그 없는 이미지 만료"는 금지: 멀티 아키텍처 이미지의 플랫폼별 매니페스트와
# SBOM·provenance 증명은 모두 태그가 없어서, 그 규칙이 인덱스가 가리키는 실제 이미지를 지워 pull이 깨진다.
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LAB="$(dirname "$HERE")"
CTX="${CTX:-cs9-week6}"
DRY_RUN="${DRY_RUN:-0}"
OUT_DIR="${OUT_DIR:-.state}"   # 실습 폴더 기준
TAG="${IMAGE_TAG:-1.29-alpine-$(date +%Y%m%d)}"
BUILDER="${BUILDX_BUILDER:-cs9-week6-builder}"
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
rc_of() { show "$@"; RC=0; [ "$DRY_RUN" = 1 ] && return 0; "$@" || RC=$?; }
k() { kubectl --context "$CTX" "$@"; }
val() { [ "$DRY_RUN" = 1 ] || "$@" 2>/dev/null; }   # 확인용 조회: dry-run에서는 AWS·클러스터를 건드리지 않는다
die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
check() { # check 설명 기대 실제
  if [ "$DRY_RUN" = 1 ]; then printf '[DRY] %s (기대: %s)\n' "$1" "$2"; return 0; fi
  if [ "$2" = "$3" ]; then PASS=$((PASS + 1)); printf '[PASS] %s: %s\n' "$1" "$3"
  else FAIL=$((FAIL + 1)); printf '[FAIL] %s: 기대=%s 실제=%s\n' "$1" "$2" "$3"; fi
}

if [ "$DRY_RUN" = 1 ]; then
  AWS_ACCOUNT_ID="${AWS_ACCOUNT_ID:-123456789012}"
  AWS_REGION="${AWS_REGION:-ap-northeast-2}"
  ECR_REPOSITORY="${ECR_REPOSITORY:-container-security-lab/nginx-hardened}"
else
  if [ -z "${AWS_ACCOUNT_ID:-}" ] || [ -z "${AWS_REGION:-}" ] || [ -z "${ECR_REPOSITORY:-}" ]; then
    die "AWS_ACCOUNT_ID, AWS_REGION, ECR_REPOSITORY를 모두 지정한다. 예: AWS_ACCOUNT_ID=123456789012 AWS_REGION=ap-northeast-2 ECR_REPOSITORY=container-security-lab/nginx-hardened ./ecr/push-to-ecr.sh"
  fi
  for c in aws docker jq trivy kubectl; do command -v "$c" >/dev/null 2>&1 || die "$c가 없다"; done
fi
REPO="$ECR_REPOSITORY"
REGISTRY="$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com"
REF="$REGISTRY/$REPO:$TAG"
printf '== ECR 실습: %s (profile=%s)\n' "$REF" "${AWS_PROFILE:-미지정, 기본 자격 증명 체인}"

echo
echo "== 0. 자격 증명이 가리키는 계정이 AWS_ACCOUNT_ID와 같은지 (다른 계정에 올리는 사고 방지)"
run aws sts get-caller-identity --query Account --output text
if [ "$DRY_RUN" = 0 ]; then
  [ "$(aws sts get-caller-identity --query Account --output text 2>/dev/null)" = "$AWS_ACCOUNT_ID" ] \
    || die "현재 자격 증명의 계정이 AWS_ACCOUNT_ID와 다르거나 로그인되어 있지 않다 (aws sso login 등)"
fi

echo
echo "== 1. 저장소: 태그 변경 불가, 푸시 스캔, AES256 (이미 있으면 설정만 확인)"
if [ "$DRY_RUN" = 0 ] && aws ecr describe-repositories --region "$AWS_REGION" --repository-names "$REPO" >/dev/null 2>&1; then
  run aws ecr describe-repositories --region "$AWS_REGION" --repository-names "$REPO" \
    --query 'repositories[0].[imageTagMutability,imageScanningConfiguration.scanOnPush,encryptionConfiguration.encryptionType]' --output text
else
  run aws ecr create-repository --region "$AWS_REGION" --repository-name "$REPO" \
    --image-tag-mutability IMMUTABLE --image-scanning-configuration scanOnPush=true \
    --encryption-configuration encryptionType=AES256 --query 'repository.repositoryUri' --output text
fi
check "저장소 태그 변경 불가" "IMMUTABLE" "$(val aws ecr describe-repositories --region "$AWS_REGION" --repository-names "$REPO" --query 'repositories[0].imageTagMutability' --output text)"
echo "    # 수명 주기 정책 확인: 태그 없는 이미지를 지우는 규칙이 있으면 멀티 아키텍처 이미지가 깨진다"
show aws ecr get-lifecycle-policy --region "$AWS_REGION" --repository-name "$REPO"
untagged="no"
if [ "$DRY_RUN" = 0 ] && aws ecr get-lifecycle-policy --region "$AWS_REGION" --repository-name "$REPO" --query lifecyclePolicyText --output text 2>/dev/null | grep -q '"untagged"'; then
  untagged="yes"
  echo "    WARNING: tagStatus=untagged 규칙이 있다. 플랫폼별 매니페스트와 증명이 지워질 수 있으니 규칙을 지우거나 tagged 기준으로 바꾼다"
fi
check "태그 없는 이미지 만료 규칙 없음" "no" "$untagged"

echo
echo "== 2. ECR 로그인 (토큰 12시간)"
show aws ecr get-login-password --region "$AWS_REGION" '|' docker login --username AWS --password-stdin "$REGISTRY"
if [ "$DRY_RUN" = 0 ]; then
  aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$REGISTRY" || die "ECR 로그인 실패"
fi

echo
echo "== 3. buildx로 amd64+arm64 빌드, provenance(mode=max)·SBOM 증명을 붙여 푸시"
show docker buildx inspect "$BUILDER"
if [ "$DRY_RUN" = 1 ] || ! docker buildx inspect "$BUILDER" >/dev/null 2>&1; then
  run docker buildx create --name "$BUILDER" --driver docker-container
fi
if [ "$DRY_RUN" = 0 ] && aws ecr describe-images --region "$AWS_REGION" --repository-name "$REPO" --image-ids imageTag="$TAG" >/dev/null 2>&1; then
  echo "    # 태그 $TAG가 이미 있다. 태그 변경 불가 저장소라 다시 푸시하지 않는다 (새로 올리려면 IMAGE_TAG를 바꾼다)"
else
  run docker buildx build --builder "$BUILDER" --platform linux/amd64,linux/arm64 \
    --provenance=mode=max --sbom=true -t "$REF" --push trivy || die "빌드·푸시 실패"
fi
DIGEST="sha256:<digest>"
if [ "$DRY_RUN" = 0 ]; then
  DIGEST="$(aws ecr describe-images --region "$AWS_REGION" --repository-name "$REPO" --image-ids imageTag="$TAG" --query 'imageDetails[0].imageDigest' --output text)"
fi
run aws ecr describe-images --region "$AWS_REGION" --repository-name "$REPO" --image-ids imageTag="$TAG" --query 'imageDetails[0].imageDigest' --output text
echo "    # 인덱스 digest: $DIGEST (배포는 태그가 아니라 이 값으로 한다)"

echo
echo "== 4. ECR 기본 스캔은 플랫폼별 이미지 매니페스트에 붙는다 (인덱스 태그에는 결과가 없다)"
run docker buildx imagetools inspect "$REGISTRY/$REPO@$DIGEST"
PLATFORMS=""
if [ "$DRY_RUN" = 0 ]; then
  PLATFORMS="$(docker buildx imagetools inspect --raw "$REGISTRY/$REPO@$DIGEST" \
    | jq -r '.manifests[] | select(.platform.os != "unknown") | "\(.platform.os)/\(.platform.architecture)=\(.digest)"')"
fi
[ "$DRY_RUN" = 1 ] && PLATFORMS="linux/amd64=sha256:<amd64-digest> linux/arm64=sha256:<arm64-digest>"
for p in $PLATFORMS; do
  plat="${p%%=*}"; d="${p#*=}"
  run aws ecr wait image-scan-complete --region "$AWS_REGION" --repository-name "$REPO" --image-id imageDigest="$d"
  run aws ecr describe-image-scan-findings --region "$AWS_REGION" --repository-name "$REPO" --image-id imageDigest="$d" \
    --query '{status: imageScanStatus.status, counts: imageScanFindings.findingSeverityCounts}' --output json
  check "ECR 기본 스캔 $plat 발견 0건" "0" "$(val aws ecr describe-image-scan-findings --region "$AWS_REGION" --repository-name "$REPO" --image-id imageDigest="$d" --query 'length(imageScanFindings.findings)' --output text)"
done
echo "    # 비교: 인덱스(태그)로 조회한 결과. 실측에서 기본 스캔 COMPLETE·0건은 플랫폼별 매니페스트에서만 나왔다"
rc_of aws ecr describe-image-scan-findings --region "$AWS_REGION" --repository-name "$REPO" --image-id imageTag="$TAG" --query imageScanStatus --output json

echo
echo "== 5. 푸시한 digest를 Trivy로 다시 스캔 (레지스트리 자격 증명은 위 docker login을 쓴다)"
rc_of trivy image --severity HIGH,CRITICAL --exit-code 1 "$REGISTRY/$REPO@$DIGEST"
check "푸시한 digest의 Trivy 게이트 통과" "0" "$RC"

if [ "${SKIP_DEPLOY:-0}" = 1 ]; then
  echo; echo "SKIP_DEPLOY=1이라 클러스터 배포를 건너뛴다"
else
  echo
  echo "== 6. digest로 고정해 settlement에 배포 (imagePullSecret ecr-pull, 토큰 12시간)"
  echo "    # 토큰은 화면에 찍지 않는다. 같은 명령을 다시 실행하면 secret이 갱신된다"
  # shellcheck disable=SC2016 # 토큰 명령을 펼치지 않고 글자 그대로 보여 준다
  show kubectl --context "$CTX" -n settlement create secret docker-registry ecr-pull --docker-server="$REGISTRY" \
    --docker-username=AWS '--docker-password="$(aws ecr get-login-password --region '"$AWS_REGION"')"' --dry-run=client -o yaml '|' kubectl --context "$CTX" apply -f -
  if [ "$DRY_RUN" = 0 ]; then
    k -n settlement create secret docker-registry ecr-pull --docker-server="$REGISTRY" --docker-username=AWS \
      --docker-password="$(aws ecr get-login-password --region "$AWS_REGION")" --dry-run=client -o yaml | k apply -f - || die "secret 생성 실패"
    mkdir -p "$OUT_DIR"
    sed "s#^\(        image: \).*nginx-hardened@sha256:.*#\1$REGISTRY/$REPO@$DIGEST#" ecr/nginx-hardened-deploy.yaml >"$OUT_DIR/nginx-hardened-deploy.yaml"
  fi
  echo "    # ecr/nginx-hardened-deploy.yaml의 예시 image를 $REGISTRY/$REPO@$DIGEST로 바꾼 사본을 적용한다"
  run kubectl --context "$CTX" apply -f "$OUT_DIR/nginx-hardened-deploy.yaml"
  run kubectl --context "$CTX" -n settlement rollout status deploy/nginx-hardened --timeout=180s
  check "nginx-hardened 사용 가능 파드 수" "2" "$(val k -n settlement get deploy nginx-hardened -o jsonpath='{.status.availableReplicas}')"
  run kubectl --context "$CTX" -n settlement exec deploy/nginx-hardened -- wget -S -q -O /dev/null http://nginx-hardened
  check "Service nginx-hardened HTTP 200" "yes" "$( [ "$DRY_RUN" = 1 ] || { k -n settlement exec deploy/nginx-hardened -- wget -S -q -O /dev/null http://nginx-hardened 2>&1 | grep -q 'HTTP/1.1 200' && echo yes || echo no; })"
fi

echo
if [ "$DRY_RUN" = 1 ]; then echo "lab-ecr: dry-run"; exit 0; fi
echo "lab-ecr: PASS $PASS, FAIL $FAIL"
[ "$FAIL" = 0 ]
