# Cloud Vault Lab — Terraform-Owned, Not Applied in Reference 43

Reference 43 implements the **local** HashiCorp Vault 2.2.2 dev-server lab only. It does **not**
create any cloud resources, does not use AWS/Azure/GCP credentials, and does not claim that
Vault 2.2.2 / HCP Vault / Vault on ECS or EC2 has been deployed or verified in cloud.

## Ownership and future path

All cloud Vault resources remain Terraform-owned under `05_INFRASTRUCTURE/terraform/`, following
ADR-0021 and `02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md`:

```text
05_INFRASTRUCTURE/terraform/
├── modules/hashicorp-vault/        # future approved module: Vault on ECS/EC2 or HCP Vault
└── env/<env>/vault/                # future environment root/state, tags, expiry, teardown
```

Current workspace has only `05_INFRASTRUCTURE/terraform/README.md`; no cloud Vault root/module
is created by this slice because AWS account/region/budget approval is scheduled at reference 44
and Terraform foundation at references 45/46.

## Required gates before any cloud Vault apply

1. Human approval for account, region, budget/expiry and data classification.
2. Official-source verification of Vault version, BSL 1.1 licensing use, KMS auto-unseal support,
   HCP Vault or self-managed ECS/EC2 deployment shape and quotas (COMP-01 HC-01..HC-03).
3. Terraform plan evidence, remote/encrypted state design, least-privilege IAM/task role,
   private networking, TLS certificate/trust, audit device and log redaction, and no secrets in
   Terraform state/plan/output (Vault credentials via workload identity/AppRole, not static env).
4. Database secrets engine pointing at approved PostgreSQL with short TTLs, rotation/revocation
   runbook and lease cleanup before destroy.
5. Teardown/residual check: active leases revoked, secrets deleted, KMS keys/snapshots/volumes
   checked, tags expiry applied, no running tasks/containers/load balancers left.

Until those gates pass, use the local lab (`scripts/verify-vault.sh`) only, and keep cloud Vault
unclaimed as `NOT_VERIFIED` / `NOT_ASSESSED`.
