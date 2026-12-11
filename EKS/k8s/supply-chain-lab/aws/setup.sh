#!/usr/bin/env bash
# 7주차 AWS 시나리오 준비: GitHub OIDC 공급자, 태그 변경 불가 ECR 저장소, 역할 3개, GitHub prod 환경과 시크릿.
#
#   ./setup.sh OWNER/REPO            # 무엇을 만들지 출력만 한다 (기본, 아무것도 바꾸지 않음)
#   APPLY=1 ./setup.sh OWNER/REPO    # 실제로 만든다
#
# 계정 ID는 파일에 적지 않고 실행할 때 `aws sts get-caller-identity`로 읽는다. 저장소의 OIDC sub 접두사는
# `gh api .../actions/oidc/customization/sub`로 읽는다 (2026-07-15 이후 만든 저장소는 repo:OWNER@ID/REPO@ID 형식).
# 필요: aws CLI(대상 계정에 로그인), gh(대상 저장소 관리자), python3. 리소스에는 Purpose=cs9-week7-lab 태그를 단다.
# 환경 변수: AWS_REGION(기본 ap-northeast-2), ECR_REPO(기본 week7-cloud-security/supply-chain-lab), PREFIX(기본 cs9-gha)
set -euo pipefail

REPO=${1:?사용법: ./setup.sh OWNER/REPO}
APPLY=${APPLY:-0}
REGION=${AWS_REGION:-ap-northeast-2}
ECR_REPO=${ECR_REPO:-week7-cloud-security/supply-chain-lab}
PREFIX=${PREFIX:-cs9-gha}
HERE=$(cd "$(dirname "$0")" && pwd)
TAG="Key=Purpose,Value=cs9-week7-lab"

run() { printf '$ %s\n' "$*"; if [ "$APPLY" = 1 ]; then "$@"; fi; }

ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
SUB_PREFIX=$(gh api "repos/$REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix 2>/dev/null || true)
[ -n "$SUB_PREFIX" ] || SUB_PREFIX="repo:$REPO"
echo "계정: (aws sts에서 읽음, 출력하지 않음)  리전: $REGION  저장소: $REPO"
echo "OIDC sub 접두사: $SUB_PREFIX"
[ "$APPLY" = 1 ] || echo "(APPLY=1이 아니므로 아래 명령은 출력만 한다)"

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
# 정책 템플릿의 자리표시자를 채운다. 셸 문자열 대신 python으로 만들어 zsh :r/:e 수식자 같은 함정을 피한다.
python3 - "$HERE/policies" "$WORK" "$ACCOUNT" "$REGION" "$ECR_REPO" "$SUB_PREFIX" "$REPO" <<'PY'
import pathlib, sys
src, dst, account, region, repo, sub, ghrepo = sys.argv[1:]
owner, name = ghrepo.split("/", 1)
for p in pathlib.Path(src).glob("*.json"):
    t = (p.read_text().replace("<ACCOUNT_ID>", account).replace("<REGION>", region)
         .replace("<ECR_REPO>", repo).replace("<SUB_PREFIX>", sub).replace("<OWNER>", owner).replace("<REPO>", name))
    (pathlib.Path(dst) / p.name).write_text(t)
PY

PROVIDER="arn:aws:iam::$ACCOUNT:oidc-provider/token.actions.githubusercontent.com"
if aws iam get-open-id-connect-provider --open-id-connect-provider-arn "$PROVIDER" >/dev/null 2>&1; then
  echo "OIDC 공급자는 이미 있다"
else
  run aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com \
    --client-id-list sts.amazonaws.com --tags "$TAG"
fi

if aws ecr describe-repositories --repository-names "$ECR_REPO" --region "$REGION" >/dev/null 2>&1; then
  echo "ECR 저장소 $ECR_REPO 는 이미 있다"
else
  run aws ecr create-repository --region "$REGION" --repository-name "$ECR_REPO" \
    --image-tag-mutability IMMUTABLE --image-scanning-configuration scanOnPush=true --tags "$TAG"
fi

for role in build deploy legacysub; do
  if aws iam get-role --role-name "$PREFIX-$role" >/dev/null 2>&1; then
    run aws iam update-assume-role-policy --role-name "$PREFIX-$role" --policy-document "file://$WORK/trust-$role.json"
  else
    run aws iam create-role --role-name "$PREFIX-$role" --assume-role-policy-document "file://$WORK/trust-$role.json" \
      --max-session-duration 3600 --tags "$TAG"
  fi
  if [ -f "$WORK/perm-$role.json" ]; then
    run aws iam put-role-policy --role-name "$PREFIX-$role" --policy-name "ecr-$role" --policy-document "file://$WORK/perm-$role.json"
  fi
done

run gh api -X PUT "repos/$REPO/environments/prod" --silent
echo "\$ gh secret set AWS_ACCOUNT_ID -R $REPO   # 값은 표준 입력으로 넘겨 화면·셸 기록에 남기지 않는다"
if [ "$APPLY" = 1 ]; then printf '%s' "$ACCOUNT" | gh secret set AWS_ACCOUNT_ID -R "$REPO"; fi
echo "완료. 워크플로 예시: $HERE/workflows/ecr-oidc.yml 을 대상 저장소의 .github/workflows/ 로 복사한다."
