# HashiCorp Packer/Consul/Boundary/Nomad Ecosystem Lab — Reference 58

## Scope and decision boundary

This directory is the **local/offline** part of reference `58`, the HashiCorp non-Vault ecosystem lab for `02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md` and ADR-0021. Vault remains the only secret manager and is covered separately by reference `43`; this lab never moves secrets into Consul KV, Git, logs, images, Terraform state or course notes.

**ECS Fargate remains the primary runtime.** The four products here have separate teaching jobs:

| Product | Job in this lab | Explicit boundary |
|---|---|---|
| Consul | Service discovery, HTTP health checks, non-secret KV/config, service intentions and optional Connect mesh/mTLS flag. | Never a secret store; local UI disabled; ACL default-deny; no local script checks. |
| Packer | Build one immutable, checksum-verified, hardened EC2 AMI for Consul/Boundary/Nomad servers. | EC2-hosted platform components only; **never** used to build ECS Fargate container images. |
| Boundary | Advanced, opt-in operator access controller/worker lab with Vault credential brokering. | Not application authentication; never replaces OIDC/JWT; not on the request path. |
| Nomad | Comparison-only scheduler/server/client/job teaching lab. | Never the primary runtime; adopting Nomad requires a new ADR and deployment rewrite. |

## Local/offline artifacts

- `consul/`: loopback server config (`consul.hcl`), synthetic service/health check (`agent-service.hcl`), non-secret KV fixture (`kv-non-secret.json`) and default-deny intentions (`config-entries/intentions.hcl`).
- `packer/`: HCL2 template (`hashicorp-ecosystem.pkr.hcl`) with pinned `amazon` plugin `= 1.8.4`, pinned source AMI, required base/artifact SHA-256 checksums, encrypted boot/IMDSv2/tags, manifest post-processor, and `install-components.sh` checksum verifier/systemd installer.
- `boundary/`: candidate controller/worker configs referencing Vault through `env://BOUNDARY_VAULT_TOKEN` and `env://BOUNDARY_DATABASE_URL`; no literal token, password or key.
- `nomad/`: comparison-only server/client configs and a small synthetic Docker-digest probe job.
- Terraform modules `05_INFRASTRUCTURE/terraform/modules/{consul,hashicorp-packer,boundary,nomad-lab}` and isolated root `05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem` (pinned AWS provider lockfile `6.75.0`, mock-provider plan tests). The lab root is not called by `environments/aws-dev` and creates nothing unless explicitly applied later after approval.
- `scripts/validate_ecosystem.py`, `scripts/scan_project.py`, `scripts/run-local-validation.sh`, `scripts/verify_reference_58.py` and `tests/test_hashicorp_ecosystem.py`.

## Local validation (executed offline)

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0
bash 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/run-local-validation.sh
```

The runner performs Python/shell syntax checks, Terraform `fmt -check`, offline module validation with a temporary `TF_DATA_DIR`, Terraform mock-provider plan tests, `validate_ecosystem.py`, unit tests, secret/state scans, existing Terraform structure and secret-scan gates, and exact reference document validation. No Docker, HashiCorp product binary, AWS credential, cloud API or paid resource is required or used.

## Documented approved apply path (NOT EXECUTED)

Every cloud/product step below is **NOT EXECUTED** in this slice and requires separate explicit human approval, a disposable AWS account/region, budget, expiry, named owner, time-boxed stop condition and teardown/residual owner:

1. Confirm reference `43` Vault lab prereqs and reference `44`/`45`/`46`/`52` account, network, state and lifecycle prerequisites; confirm ECS Fargate stays primary.
2. Build and scan the immutable AMI in an approved disposable build environment with `packer init`, `packer validate` and `packer build`, passing the pinned base AMI, `base_image_checksum`, official archive SHA-256 checksums and approved KMS key/profile. Verify tags and scan `PASS`; never use Packer for Fargate images.
3. Approve an isolated plan using the Terraform lab root or reviewed root wiring, synthetic inputs, existing private subnets/CIDRs, no public IP, expiry tags and budget. Apply serially with the approved backend/state key; do not share `aws-dev` production state/resources.
4. Verify Consul discovery/health/non-secret KV/intentions and, only if approved, Connect mesh/mTLS; verify Boundary controller/worker session and Vault brokering with real audit evidence; verify Nomad comparison job only. Runtime ACL/gossip/TLS/Vault tokens must come from the approved secret manager, never from this repository.
5. Revoke Vault leases/tokens, run time-boxed teardown with typed confirmation, deregister the AMI, delete snapshots/volumes/security groups/IAM/SSM artifacts and run an independent residual check. Billing can lag; **zero cost is never claimed**.

All cloud/AMI/Consul/Boundary/Nomad/Vault runtime verification is **NOT EXECUTED** locally. The candidate product versions and config syntax must be checked against official HashiCorp sources in an approved lab (COMP-01 HC-01–HC-08) before any capability claim. No feature parity, cross-cloud equivalence, PQC claim or zero-cost claim is made.
