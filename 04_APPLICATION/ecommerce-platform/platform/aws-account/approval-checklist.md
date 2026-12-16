# AWS Account/Safety Approval and Teardown Checklist (Reference 44)

No Terraform or AWS resource creation may begin until every gate below is explicitly approved or
marked N/A with an owner/reason. This slice itself creates no AWS resources.

| Gate | Value / evidence (fill after human approval) | Status |
|---|---|---|
| Dedicated AWS account ID + management account ID approved | `REPLACE` | PENDING |
| Primary region approved (candidate `us-east-1`) | `REPLACE` | PENDING |
| Monthly budget cap + alert thresholds approved (e.g. 50/80/100% + forecasted 100%) | `REPLACE` | PENDING |
| Cost Anomaly Detection monitor + notification email/SNS approved | `REPLACE` | PENDING |
| Root MFA enabled and root access keys absent; break-glass procedure recorded | `REPLACE` | PENDING |
| Organizations/OU/account separation confirmed (`aws-dev`, isolated `aws-cdk-lab`; production not created) | `REPLACE` | PENDING |
| IAM Identity Center / least-privilege roles and CLI SSO profiles verified | `REPLACE` | PENDING |
| CloudTrail org trail, log bucket protection, CloudWatch alarms, Config, GuardDuty baseline enabled | `REPLACE` | PENDING |
| Tag policy + required tags + cost allocation tags activated | `REPLACE` | PENDING |
| SCP guardrails tested/reviewed; approved exclusions documented | `REPLACE` | PENDING |
| Teardown owner, expiry tag/date, destroy plan, residual check, billing-lag acknowledgement | `REPLACE` | PENDING |
| Synthetic data only; no real customer/payment data; secrets not in Git/state/logs | `REPLACE` | PENDING |
| Reference 44 read-only preflight script run with approved profiles (`verify-aws-account-setup.sh`) | command output attached | PENDING |
| Human sign-off before reference 45/46 Terraform plan/apply | name/date | PENDING |
