#!/usr/bin/env bash
# setup.sh로 만든 AWS 리소스를 지운다. 기본은 출력만, APPLY=1이면 실제로 지운다.
#   ./cleanup.sh                 # 지울 목록 출력
#   APPLY=1 ./cleanup.sh         # 역할 3개, ECR 저장소(이미지·서명 포함), OIDC 공급자 삭제
# OIDC 공급자는 다른 저장소의 역할도 쓸 수 있으므로 KEEP_PROVIDER=1이면 남긴다.
set -euo pipefail
APPLY=${APPLY:-0}
REGION=${AWS_REGION:-ap-northeast-2}
ECR_REPO=${ECR_REPO:-week7-cloud-security/supply-chain-lab}
PREFIX=${PREFIX:-cs9-gha}
run() { printf '$ %s\n' "$*"; if [ "$APPLY" = 1 ]; then "$@" || true; fi; }
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
[ "$APPLY" = 1 ] || echo "(APPLY=1이 아니므로 출력만 한다)"
for role in build deploy legacysub; do
  if aws iam get-role --role-name "$PREFIX-$role" >/dev/null 2>&1; then
    for p in $(aws iam list-role-policies --role-name "$PREFIX-$role" --query 'PolicyNames' --output text); do
      run aws iam delete-role-policy --role-name "$PREFIX-$role" --policy-name "$p"
    done
    run aws iam delete-role --role-name "$PREFIX-$role"
  fi
done
run aws ecr delete-repository --region "$REGION" --repository-name "$ECR_REPO" --force
if [ "${KEEP_PROVIDER:-0}" != 1 ]; then
  run aws iam delete-open-id-connect-provider \
    --open-id-connect-provider-arn "arn:aws:iam::$ACCOUNT:oidc-provider/token.actions.githubusercontent.com"
fi
