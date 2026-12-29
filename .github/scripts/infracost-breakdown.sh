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

# CI has no access to the S3 state backends; plan against an empty local one.
override=ci_infracost_backend_override.tf
cleanup() { rm -f "$override" tfplan.binary tfplan.json; }
trap cleanup EXIT
printf 'terraform {\n  backend "local" {}\n}\n' > "$override"

rm -f tfplan.binary tfplan.json
if terraform init -input=false -reconfigure -no-color > /dev/null \
  && terraform plan -input=false -refresh=false -lock=false -no-color -out=tfplan.binary > /dev/null \
  && terraform show -json tfplan.binary > tfplan.json \
  && [ -s tfplan.json ]; then
  echo "Infracost: using Terraform plan for $dir"
  infracost breakdown --path tfplan.json --format json --out-file "$out"
else
  echo "Infracost: Terraform plan unavailable for $dir, using direct HCL analysis"
  infracost breakdown --path . --format json --out-file "$out"
fi
