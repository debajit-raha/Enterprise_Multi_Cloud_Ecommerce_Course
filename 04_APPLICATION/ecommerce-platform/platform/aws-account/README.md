# AWS Account / Organization / Identity / Billing Setup Bundle (Reference 44)

This directory contains the local, non-mutating artifacts for reference 44:
`04_APPLICATION/ecommerce-platform/docs/44-AWS_ACCOUNT_ORGANIZATION_IDENTITY_BILLING_CONSOLE_SETUP_FULL_REFERENCE.md`.

- `cli-profiles.example` — AWS CLI v2 SSO profile template (placeholders only; never commit real tokens).
- `tag-policy.json` — example AWS Organizations tag policy template (not applied).
- `scp-guardrails.template.json` — example service control policy guardrails (not applied; test before use).
- `approval-checklist.md` — mandatory human approval/teardown gate before any Terraform/AWS apply.
- `verify-aws-account-setup.sh` — read-only AWS CLI verification script (never creates/modifies resources).
- `validate_aws_account_bundle.py` — local offline validator for this bundle and the reference doc.

No AWS account, credential, or cloud resource was created or modified by reference 44.
