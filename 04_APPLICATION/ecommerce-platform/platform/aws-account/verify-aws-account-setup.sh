#!/usr/bin/env bash
set -euo pipefail

# Reference 44 read-only AWS account/security/billing verification.
# This script NEVER creates, updates, or deletes AWS resources.
# Usage:
#   ./verify-aws-account-setup.sh --profile course-dev --region us-east-1 \
#       [--management-profile course-management] [--expected-account-id 111122223333] \
#       [--billing-profile course-billing] [--include-cost-explorer]
PROFILE=""
REGION="us-east-1"
MGMT_PROFILE=""
EXPECTED_ACCOUNT=""
BILLING_PROFILE=""
INCLUDE_CE="0"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --profile) PROFILE="${2:-}"; shift 2 ;;
    --region) REGION="${2:-}"; shift 2 ;;
    --management-profile) MGMT_PROFILE="${2:-}"; shift 2 ;;
    --expected-account-id) EXPECTED_ACCOUNT="${2:-}"; shift 2 ;;
    --billing-profile) BILLING_PROFILE="${2:-}"; shift 2 ;;
    --include-cost-explorer) INCLUDE_CE="1"; shift ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
[[ -n "$PROFILE" ]] || { echo "Usage: $0 --profile <sso-profile> [--region us-east-1] ..." >&2; exit 2; }

pass() { echo "  PASS  $1"; }
fail() { echo "  FAIL  $1" >&2; exit 1; }
aws_ro() { aws --profile "$PROFILE" --region "$REGION" "$@"; }

echo "== Read-only preflight (no AWS resources are created or modified) =="
command -v aws >/dev/null 2>&1 || fail "AWS CLI not installed"
VERSION="$(aws --version 2>&1)"
echo "$VERSION" | grep -q 'aws-cli/2\.' || fail "AWS CLI v2 is required; found: $VERSION (install AWS CLI v2 and avoid CLI v1/long-lived keys)"
pass "AWS CLI v2 present: $VERSION"

aws --profile "$PROFILE" configure get region >/dev/null 2>&1 || fail "Profile $PROFILE has no region; configure SSO profile with approved region"
CONFIGURED_REGION="$(aws --profile "$PROFILE" configure get region)"
[[ "$CONFIGURED_REGION" == "$REGION" ]] || fail "Profile $PROFILE region $CONFIGURED_REGION != approved $REGION"
pass "Profile $PROFILE uses region $REGION"

IDENTITY="$(aws --profile "$PROFILE" sts get-caller-identity --output json)"
ACCOUNT_ID="$(echo "$IDENTITY" | python3 -c 'import json,sys; print(json.load(sys.stdin)["Account"])')"
ARN="$(echo "$IDENTITY" | python3 -c 'import json,sys; print(json.load(sys.stdin)["Arn"])')"
if echo "$ARN" | grep -q ':root$'; then
  fail "Refusing to proceed with root identity: $ARN (use IAM Identity Center role profile, never root)"
fi
if [[ "$ARN" != *":assumed-role/"* ]]; then
  fail "Expected an assumed SSO role ARN, got: $ARN (do not use long-lived IAM user access keys)"
fi
if [[ -n "$EXPECTED_ACCOUNT" && "$ACCOUNT_ID" != "$EXPECTED_ACCOUNT" ]]; then
  fail "STS account $ACCOUNT_ID does not match --expected-account-id $EXPECTED_ACCOUNT"
fi
pass "STS assumed role identity verified for account $ACCOUNT_ID"

if [[ -z "$MGMT_PROFILE" ]]; then
  MGMT_PROFILE="$PROFILE"
fi
if aws --profile "$MGMT_PROFILE" --region "$REGION" organizations describe-organization >/dev/null 2>&1; then
  pass "Organizations describe-organization accessible with profile $MGMT_PROFILE"
  aws --profile "$MGMT_PROFILE" --region "$REGION" organizations list-roots --output json >/dev/null
  aws --profile "$MGMT_PROFILE" --region "$REGION" organizations list-accounts --output json >/dev/null
  pass "Organizations roots and account listing accessible"
  aws --profile "$MGMT_PROFILE" --region "$REGION" organizations list-policies --filter SERVICE_CONTROL_POLICY --output json >/dev/null
  pass "Organizations SCP listing accessible (review SCPs manually before Terraform apply)"
else
  echo "  WARN  Organizations describe-organization unavailable with $MGMT_PROFILE (may be single-account mode; document approval)"
fi

if aws_ro cloudtrail describe-trails --include-shadow-trails --output json >/dev/null 2>&1; then
  aws_ro cloudtrail describe-trails --include-shadow-trails --output json | \
    python3 -c 'import json,sys; d=json.load(sys.stdin); assert d.get("trailList"), "no CloudTrail trails visible"; print("  PASS  CloudTrail trails visible:", len(d["trailList"]))'
else
  echo "  WARN  CloudTrail describe-trails failed (check IAM permission; baseline must be verified)"
fi

if aws_ro budgets describe-budgets --account-id "$ACCOUNT_ID" --output json >/dev/null 2>&1; then
  aws_ro budgets describe-budgets --account-id "$ACCOUNT_ID" --output json | \
    python3 -c 'import json,sys; d=json.load(sys.stdin); b=d.get("Budgets",[]); assert b, "no budgets configured"; print("  PASS  Budgets configured:", len(b))'
else
  echo "  WARN  Budgets describe-budgets unavailable; verify Budgets/Cost Anomaly Detection in console or use billing profile"
fi
if [[ -n "$BILLING_PROFILE" && "$BILLING_PROFILE" != "$PROFILE" ]]; then
  if aws --profile "$BILLING_PROFILE" --region us-east-1 budgets describe-budgets --account-id "$ACCOUNT_ID" --output json >/dev/null 2>&1; then
    pass "Billing profile can read budgets"
  else
    echo "  WARN  Billing profile could not read budgets"
  fi
fi

if [[ "$INCLUDE_CE" == "1" ]]; then
  # Cost Explorer API is us-east-1/global and may incur a small per-request charge; opt-in only.
  aws --profile "$PROFILE" --region us-east-1 ce get-anomaly-monitors --output json >/dev/null 2>&1 \
    && pass "Cost Anomaly Detection monitors API accessible" \
    || echo "  WARN  Cost Anomaly Detection API unavailable or not permitted (verify console)"
  aws --profile "$PROFILE" --region us-east-1 ce get-cost-and-usage \
    --time-period Start="$(date -u -v-7d +%Y-%m-%d 2>/dev/null || date -u -d '7 days ago' +%Y-%m-%d)",End="$(date -u +%Y-%m-%d)" \
    --granularity MONTHLY --metrics "UnblendedCost" --output json >/dev/null 2>&1 \
    && pass "Cost Explorer get-cost-and-usage accessible" \
    || echo "  WARN  Cost Explorer get-cost-and-usage failed (enabling Cost Explorer can take up to 24h)"
else
  echo "  SKIP  Cost Explorer/Anomaly Detection API calls (pass --include-cost-explorer to opt in)"
fi

if aws_ro cloudwatch describe-alarms --output json >/dev/null 2>&1; then
  pass "CloudWatch alarm listing accessible (verify billing/root-login alarms manually)"
else
  echo "  WARN  CloudWatch describe-alarms failed or not permitted"
fi

if aws_ro guardduty list-detectors --output json >/dev/null 2>&1; then
  echo "  INFO  GuardDuty detector listing accessible (verify enabled detector IDs in console)"
fi
if aws_ro configservice describe-configuration-recorders --output json >/dev/null 2>&1; then
  echo "  INFO  AWS Config recorder listing accessible (verify recording enabled in console)"
fi

echo "== Read-only preflight finished. No resources were created/modified. Attach this output to approval-checklist.md =="
