#!/usr/bin/env bash
# Week 3 lab: create a dedicated ECR repository and enable ECR-only Inspector scanning.
set -euo pipefail

PROFILE=""
REGION=""
EXPECTED_ACCOUNT=""
MODE="plan"
REPOSITORY="week3-cloud-security/test"
ANALYZER="week3-cloud-security-external"

usage() {
  cat <<'EOF'
Usage: setup-aws-lab.sh --profile PROFILE --region REGION --expect-account ACCOUNT_ID [--apply]

Default mode is read-only. --apply creates the test ECR repository, configures
SCAN_ON_PUSH enhanced scanning for that repository, enables Inspector ECR only,
and creates an ACCOUNT external-access analyzer only if none exists.

This changes regional AWS services and can incur ECR/Inspector charges. The
ECR scanning configuration is registry-wide; the script stops if it detects
existing enhanced rules or any repository with basic scan-on-push enabled.
EOF
}

while (($#)); do
  case "$1" in
    --profile|--region|--expect-account)
      (($# >= 2)) || { usage >&2; exit 2; }
      case "$1" in
        --profile) PROFILE="$2" ;;
        --region) REGION="$2" ;;
        --expect-account) EXPECTED_ACCOUNT="$2" ;;
      esac
      shift 2 ;;
    --apply) MODE="apply"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
  esac
done

[[ -n "$PROFILE" && -n "$REGION" && "$EXPECTED_ACCOUNT" =~ ^[0-9]{12}$ ]] || {
  usage >&2
  exit 2
}

aws_lab() { aws --profile "$PROFILE" --region "$REGION" "$@"; }
scan_state_from_json() {
  python3 -c '
import json, sys
config = json.load(sys.stdin)["scanningConfiguration"]
rule = {"scanFrequency": "SCAN_ON_PUSH", "repositoryFilters": [{"filter": "week3-cloud-security/test", "filterType": "WILDCARD"}]}
if config["scanType"] == "BASIC" and not config.get("rules"):
    print("fresh")
elif config["scanType"] == "ENHANCED" and config.get("rules") == [rule]:
    print("managed")
else:
    print("conflict")
'
}
account="$(aws_lab sts get-caller-identity --query Account --output text)"
[[ "$account" == "$EXPECTED_ACCOUNT" ]] || {
  echo "Account mismatch; stopped before changes." >&2
  exit 1
}

scan_config="$(aws_lab ecr get-registry-scanning-configuration --output json)"
scan_type="$(python3 -c 'import json,sys; print(json.load(sys.stdin)["scanningConfiguration"]["scanType"])' <<< "$scan_config")"
scan_state="$(scan_state_from_json <<< "$scan_config")"
repositories="$(aws_lab ecr describe-repositories --output json)"
basic_scan_repos="$(python3 -c 'import json,sys; print(" ".join(r["repositoryName"] for r in json.load(sys.stdin)["repositories"] if r.get("imageScanningConfiguration", {}).get("scanOnPush")))' <<< "$repositories")"
repository_exists="$(python3 -c 'import json,sys; print(str(any(r["repositoryName"] == "week3-cloud-security/test" for r in json.load(sys.stdin)["repositories"])).lower())' <<< "$repositories")"
inspector_status="$(aws_lab inspector2 batch-get-account-status --account-ids "$account" --query 'accounts[0].resourceState.ecr.status' --output text)"
existing_analyzer="$(aws_lab accessanalyzer list-analyzers --type ACCOUNT --query 'analyzers[0].name' --output text)"
analyzer_status="$(aws_lab accessanalyzer list-analyzers --type ACCOUNT --query 'analyzers[0].status' --output text)"

echo "Mode: $MODE; account: $account; region: $REGION"
echo "ECR registry scan type: $scan_type; configuration: $scan_state; basic scan-on-push repositories: ${basic_scan_repos:-none}"
echo "Test repository exists: $repository_exists; Inspector ECR: $inspector_status"
echo "ACCOUNT external-access analyzer: ${existing_analyzer/None/none}; status: $analyzer_status"

[[ "$MODE" == "apply" ]] || exit 0

if [[ "$scan_state" == "conflict" || ( "$scan_state" == "fresh" && -n "$basic_scan_repos" ) ]]; then
  echo "Registry scan configuration needs manual review; no changes made." >&2
  exit 1
fi
if [[ "$existing_analyzer" != "None" && "$analyzer_status" != "ACTIVE" ]]; then
  echo "Existing ACCOUNT analyzer is not active; no changes made." >&2
  exit 1
fi

if [[ "$repository_exists" == false ]]; then
  aws_lab ecr create-repository \
    --repository-name "$REPOSITORY" \
    --image-tag-mutability IMMUTABLE \
    --encryption-configuration encryptionType=AES256 \
    --tags Key=Project,Value=week3-cloud-security Key=Environment,Value=lab \
    --query 'repository.repositoryUri' --output text
fi

# Configure only the lab repository. Unmatched repositories are not scanned
# under ENHANCED; the preflight above protects existing basic scan-on-push use.
if [[ "$scan_state" == "fresh" ]]; then
  aws_lab ecr put-registry-scanning-configuration \
    --scan-type ENHANCED \
    --rules '[{"scanFrequency":"SCAN_ON_PUSH","repositoryFilters":[{"filter":"week3-cloud-security/test","filterType":"WILDCARD"}]}]'
fi

inspector_status="$(aws_lab inspector2 batch-get-account-status --account-ids "$account" --query 'accounts[0].resourceState.ecr.status' --output text)"
if [[ "$inspector_status" == "DISABLED" ]]; then
  aws_lab inspector2 enable --resource-types ECR --account-ids "$account" --output json
fi

if [[ -z "$existing_analyzer" || "$existing_analyzer" == "None" ]]; then
  aws_lab accessanalyzer create-analyzer \
    --analyzer-name "$ANALYZER" --type ACCOUNT \
    --tags Project=week3-cloud-security,Environment=lab \
    --query 'arn' --output text
fi

for ((attempt = 1; attempt <= 10; attempt++)); do
  inspector_status="$(aws_lab inspector2 batch-get-account-status --account-ids "$account" --query 'accounts[0].resourceState.ecr.status' --output text)"
  analyzer_status="$(aws_lab accessanalyzer list-analyzers --type ACCOUNT --query 'analyzers[0].status' --output text)"
  [[ "$inspector_status" == "ENABLED" && "$analyzer_status" == "ACTIVE" ]] && break
  sleep 3
done
[[ "$inspector_status" == "ENABLED" ]] || {
  echo "Inspector ECR is $inspector_status; check status again before the lab." >&2
  exit 1
}
[[ "$analyzer_status" == "ACTIVE" ]] || {
  echo "External-access analyzer is $analyzer_status; check status again before the lab." >&2
  exit 1
}
final_scan_config="$(aws_lab ecr get-registry-scanning-configuration --output json)"
[[ "$(scan_state_from_json <<< "$final_scan_config")" == "managed" ]] || {
  echo "ECR scanning rule differs from the lab rule; check registry configuration." >&2
  exit 1
}
aws_lab ecr describe-repositories --repository-names "$REPOSITORY" --query 'repositories[0].repositoryName' --output text >/dev/null
echo "Verified lab repository, scanning rule, Inspector ECR, and external-access analyzer."
