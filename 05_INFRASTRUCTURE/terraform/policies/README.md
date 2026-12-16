# Reference 49 Terraform policy suite

- `ecommerce.rego` is an OPA/Conftest policy for Terraform HCL2 inputs. It denies public/encrypted-password
  RDS settings, public S3 buckets/ACL/unencrypted buckets, disabled KMS rotation, DynamoDB non-on-demand
  billing/PITR/encryption regressions, world-open DB/admin SG ingress, inline SG ingress/egress blocks,
  unauthenticated API Gateway routes other than `GET /health`, WAF custom responses not 429, insecure
  CloudFront viewer/origin protocols, and S3 backends without encryption/native lockfile.
- Run from `05_INFRASTRUCTURE/terraform` with pinned Conftest:
  `docker run --rm -v "$PWD:/workspace" -w /workspace openpolicyagent/conftest@sha256:0e77cdf7c1fcde035f3c579e4aaa6664ee2a8be5777eaa9af9f520cdd02280c0 test --parser hcl2 --policy policies --all-namespaces --ignore .terraform .`
- `.tflint.hcl` runs built-in TFLint rules without external plugins for deterministic offline validation;
  AWS plugin can be pinned/cached later by CI (commented template).
- The Python `scripts/verify_terraform_structure.py` covers structural/static properties Conftest HCL
  parsing cannot express (lockfile hashes, README/versions presence, common tags, secret patterns,
  validation blocks, no state/plan/tfvars committed).
