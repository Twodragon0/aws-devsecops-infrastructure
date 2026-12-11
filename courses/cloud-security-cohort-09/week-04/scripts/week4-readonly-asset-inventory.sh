#!/usr/bin/env bash
# Week 4 lab: read-only asset inventory snapshot. Creates, enables or modifies nothing in AWS.
set -euo pipefail

PROFILE=""
REGION=""
EXPECTED_ACCOUNT=""
OUT_DIR="week4-inventory"

usage() {
  cat <<'EOF'
Usage: week4-readonly-asset-inventory.sh --profile PROFILE --region REGION --expect-account ACCOUNT_ID [--out-dir DIR]

Read-only. Saves JSON snapshots for the week-four asset inventory lab:
enabled Regions, Resource Explorer index/default view and an untagged-resource
search, AWS Config recorder status and recorded resource counts, SSM managed
nodes versus EC2 instances, and Inspector coverage. A service that is not set
up, or a call the profile may not make, is reported as SKIP with its error
instead of stopping the script. Nothing is enabled to fill the gap.
EOF
}

while (($#)); do
  case "$1" in
    --profile|--region|--expect-account|--out-dir)
      (($# >= 2)) || { usage >&2; exit 2; }
      case "$1" in
        --profile) PROFILE="$2" ;;
        --region) REGION="$2" ;;
        --expect-account) EXPECTED_ACCOUNT="$2" ;;
        --out-dir) OUT_DIR="$2" ;;
      esac
      shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
  esac
done

[[ -n "$PROFILE" && -n "$REGION" && "$EXPECTED_ACCOUNT" =~ ^[0-9]{12}$ ]] || {
  usage >&2
  exit 2
}

aws_lab() { aws --profile "$PROFILE" --region "$REGION" "$@"; }

account="$(aws_lab sts get-caller-identity --query Account --output text)"
[[ "$account" == "$EXPECTED_ACCOUNT" ]] || {
  echo "Account mismatch; stopped before any inventory call." >&2
  exit 1
}

mkdir -p "$OUT_DIR"
stamp="$(date '+%Y-%m-%d %H:%M:%S %Z')"
echo "Read-only inventory | account: $account | region: $REGION | $stamp"

snap() {
  local name="$1"
  shift
  if aws_lab "$@" --output json > "$OUT_DIR/$name.json" 2> "$OUT_DIR/$name.err"; then
    rm -f "$OUT_DIR/$name.err"
    echo "  [OK]   $name"
  else
    rm -f "$OUT_DIR/$name.json"
    echo "  [SKIP] $name: $(tr '\n' ' ' < "$OUT_DIR/$name.err" | cut -c1-160)"
  fi
}

snap regions account list-regions --region-opt-status-contains ENABLED ENABLED_BY_DEFAULT
snap re_indexes resource-explorer-2 list-indexes
snap re_default_view resource-explorer-2 get-default-view
# tag:none = no user-created tags (AWS-created tags may remain). Needs a view that includes the tags property.
snap re_untagged resource-explorer-2 search --query-string "tag:none" --max-results 100
snap config_recorder_status configservice describe-configuration-recorder-status
snap config_resource_counts configservice select-resource-config --expression "SELECT resourceType, COUNT(*) GROUP BY resourceType"
snap ssm_managed_nodes ssm describe-instance-information
snap ec2_instances ec2 describe-instances
snap inspector_coverage inspector2 list-coverage --max-results 100

python3 - "$OUT_DIR" "$account" "$REGION" "$stamp" <<'PY'
import json, sys
from pathlib import Path

out, account, region, stamp = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]

def load(name):
    path = out / f"{name}.json"
    return json.loads(path.read_text()) if path.exists() else None

lines = [f"# 자산 목록 스냅샷 ({account} / {region})", "", f"- 확인 시각: {stamp}", "- 방식: 읽기 전용 조회. `SKIP`은 미설정·권한 부족·조회 범위 밖을 뜻하며 자원이 없다는 증거가 아닙니다.", ""]

regions = load("regions")
lines.append(f"- 활성 리전 수: {len(regions['Regions']) if regions else 'SKIP'}")

untagged = load("re_untagged")
if untagged:
    count = untagged.get("Count", {})
    total = count.get("TotalResources", len(untagged.get("Resources", [])))
    lines.append(f"- Resource Explorer 사용자 태그 없음: {total}건{' (1,000건 이상 가능)' if not count.get('Complete', True) else ''}")
else:
    lines.append("- Resource Explorer 사용자 태그 없음: SKIP (인덱스·기본 뷰·뷰의 태그 포함 여부 확인)")

status = load("config_recorder_status")
recorders = status.get("ConfigurationRecordersStatus", []) if status else []
for rec in recorders:
    owner = rec.get("servicePrincipal") or "고객 관리"
    lines.append(f"- Config recorder `{rec.get('name')}` ({owner}): {'기록 중' if rec.get('recording') else '중지'} / 마지막 상태 {rec.get('lastStatus', '-')}")
if not recorders:
    lines.append("- Config 기록: SKIP 또는 recorder 없음 (`미설정`)")

counts = load("config_resource_counts")
if counts and counts.get("Results"):
    rows = [json.loads(r) for r in counts["Results"]]
    count_of = lambda r: int(next((v for k, v in r.items() if k.upper().startswith("COUNT")), 0))
    lines += ["", "| Config 기록 리소스 유형 | 개수 |", "| :--- | ---: |"]
    lines += [f"| {r.get('resourceType')} | {count_of(r)} |" for r in sorted(rows, key=count_of, reverse=True)[:15]]

ec2 = load("ec2_instances")
nodes = load("ssm_managed_nodes")
if ec2 is not None and nodes is not None:
    instances = {i["InstanceId"]: i["State"]["Name"] for r in ec2.get("Reservations", []) for i in r.get("Instances", [])}
    managed = {n["InstanceId"] for n in nodes.get("InstanceInformationList", [])}
    running = {i for i, state in instances.items() if state == "running"}
    gap = sorted(running - managed)
    lines += ["", f"- 실행 중 EC2: {len(running)} / SSM 관리 노드: {len(managed & set(instances))}",
              f"- SSM 관리 밖 실행 중 EC2: {len(gap)}건 {', '.join(gap[:10])}"]

coverage = load("inspector_coverage")
lines.append(f"- Inspector 커버리지 조회 자원(최대 100건): {len(coverage.get('coveredResources', [])) if coverage else 'SKIP'}")

(out / "inventory_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Summary -> {out / 'inventory_summary.md'}")
PY
