# Terraform bootstrap root (state bucket + KMS encryption + S3 native lockfile)

This root is run once per approved AWS account BEFORE `environments/aws-dev` apply. It creates only:
- an S3 bucket for Terraform remote state with versioning, SSE-KMS, block-public-access, TLS-only and KMS-only write policy, noncurrent-version expiration 90 days;
- a KMS key/alias for state encryption; S3 native Terraform state locking (`use_lockfile = true`, Terraform >= 1.10) is used instead of a DynamoDB lock table (verify support with the installed Terraform version before apply; architecture noted this as COMP-01 open item).

No cloud resource was created by reference 45. Run only after reference 44 approval checklist + budget/region approval:
`terraform init`, `terraform fmt -check`, `terraform validate`, `terraform plan` review, then explicit apply approval. Store bootstrap state securely outside Git; do not destroy bucket/KMS while environment state exists. After apply, copy outputs into `environments/aws-dev/backend.hcl` using `backend.hcl.example`.
