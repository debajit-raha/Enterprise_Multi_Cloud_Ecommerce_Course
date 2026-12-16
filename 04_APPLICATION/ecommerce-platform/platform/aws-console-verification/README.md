# AWS Console/CLI verification bundle (reference 47)

This bundle supports the read-only verification guide in
`docs/47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md`.
It never creates, changes or deletes AWS resources. No AWS call was executed while creating this
bundle; every AWS command is a human-run template that requires an approved account/region/profile and
a deployed stack from references 44, 45 and 46.

## Files

- `readonly-stack-checks.sh` — optional read-only CLI walkthrough with an account guard. It uses only
  `describe-*`, `list-*`, `get-*`, `head-bucket` and `filter/tail` style reads. It never prints secret
  values. It is not a replacement for the Console clickthrough; it produces evidence for the template.
- `evidence-template.md` — copy this to an ignored/secure evidence location before filling observed
  results. Never paste secret values, tokens, full ARNs containing sensitive IDs if policy forbids it,
  or customer/PII data.
- `validate_console_bundle.py` — offline validator: checks this doc and bundle, required topics,
  Mermaid starter blocks, read-only script static assertions and `bash -n`, and exact full-file
  sections in doc 47. It does not call AWS.

## Run offline validation

```bash
cd 04_APPLICATION/ecommerce-platform
python3 platform/aws-console-verification/validate_console_bundle.py
bash -n platform/aws-console-verification/readonly-stack-checks.sh
```

## Run read-only AWS checks (only after approved deployment)

```bash
cd 04_APPLICATION/ecommerce-platform
AWS_PROFILE=course-dev AWS_REGION=us-east-1 EXPECTED_ACCOUNT_ID=111122223333 \
  ./platform/aws-console-verification/readonly-stack-checks.sh | tee /tmp/aws-console-verification-evidence.txt
```

Before running: complete reference 44 approval, deploy references 45/46 (or explicitly expect missing
optional resources such as public ALB/edge/CloudFront), confirm the caller account matches
`EXPECTED_ACCOUNT_ID`, and record the date/operator/budget/teardown owner in `evidence-template.md`.
The script prints warnings for optional/missing resources and exits non-zero only when the account
guard fails or the AWS CLI invocation is invalid. It does **not** run Terraform, image pushes, SQL,
teardown or any write operation. Do not claim live verification until you actually run it and attach
redacted output.
