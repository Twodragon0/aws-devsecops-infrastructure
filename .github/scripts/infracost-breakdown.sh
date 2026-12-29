#!/usr/bin/env bash
# Usage: infracost-breakdown.sh <terraform directory> <absolute output JSON path>
#
# Prefer a Terraform plan; fall back to Infracost's direct HCL analysis when
# init, plan or JSON export fails (for example without AWS credentials).
# Decisions use exit codes, not "Error" text in the output.
set -uo pipefail

dir=$1
out=$2

cd "$dir" || { echo "::error::missing directory $dir"; exit 1; }

# Plan files live in a private temp directory so nothing in the repo is touched.
tmp=$(mktemp -d) || { echo "::error::mktemp failed"; exit 1; }
override=ci_infracost_backend_override.tf
created_override=false
cleanup() {
  if [ "$created_override" = true ]; then rm -f "$override"; fi
  rm -f "$tmp/tfplan.binary" "$tmp/tfplan.json"
  rmdir "$tmp" 2> /dev/null || true
}
trap cleanup EXIT

# CI has no access to the S3 state backends; plan against an empty local one.
# Never reuse or overwrite an existing file, and never init without the override.
write_override() {
  [ ! -e "$override" ] || return 1
  (set -o noclobber; printf 'terraform {\n  backend "local" {}\n}\n' > "$override") || return 1
  created_override=true
}

if write_override \
  && terraform init -input=false -reconfigure -no-color > /dev/null \
  && terraform plan -input=false -refresh=false -lock=false -no-color -out="$tmp/tfplan.binary" > /dev/null \
  && terraform show -json "$tmp/tfplan.binary" > "$tmp/tfplan.json" \
  && [ -s "$tmp/tfplan.json" ]; then
  echo "Infracost: using Terraform plan for $dir"
  infracost breakdown --path "$tmp/tfplan.json" --format json --out-file "$out"
else
  echo "Infracost: Terraform plan unavailable for $dir, using direct HCL analysis"
  infracost breakdown --path . --format json --out-file "$out"
fi
