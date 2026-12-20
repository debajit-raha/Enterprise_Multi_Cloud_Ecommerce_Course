# HashiCorp Certification Hands-On Path — Reference 59

## Scope and decision boundary

This directory is the **local/offline** part of reference `59`, the HashiCorp certification-oriented hands-on path for Vault, Consul, Packer, Boundary and Nomad. It follows reference `43` (Vault secrets lab) and reference `58` (HashiCorp non-Vault ecosystem lab), and it does not modify, replace or claim feature parity with either slice.

**Official exam versions must be verified before study or any lab execution.** Exam names, current versions, domain weights, prerequisites and product versions must be checked against official HashiCorp certification and product documentation. This catalog maps practice domains only: it is not a question dump, does not guarantee an exam outcome and claims no current exam version. Every drill records `VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY`.

**ECS Fargate remains the primary runtime.** Vault remains the only secret manager (reference `43`); Consul KV holds non-secret feature/config data only; Packer builds immutable EC2 AMIs for EC2-hosted components only and is never used for ECS Fargate container images; Boundary is advanced operator access with Vault credential brokering only and never replaces OIDC/JWT application authentication; Nomad is a comparison-only lab and adopting it as primary runtime requires a new ADR.

| Product | Certification practice area | Local configs / drills | Explicit boundary |
|---|---|---|---|
| Vault | Dev/server config, auth methods, least-privilege policies, KV v2 versioning/metadata, database secrets engine dynamic credentials, lease renewal/revocation, token revocation, audit devices, seal/unseal concepts | `vault/policies/`, `vault/database-config-drill.json`, `vault/database-roles.json`, `vault/order-role.sql`, `vault/order-revoke.sql`, `vault/audit-device.json`, `drills/vault.json` | Vault stays the only secret manager; dev mode is in-memory teaching only; cloud Vault remains approval-gated per reference `43` `CLOUD_VAULT_LAB.md`; `modules/hashicorp-vault` is not created; local Vault drill executed 2026-12-20 |
| Consul | Server/agent config, service registration, HTTP health checks, non-secret KV config, ACL bootstrap/default-deny/token scoping, service intentions, optional Connect mesh/mTLS concepts | `consul/consul.hcl`, `consul/agent-service.hcl`, `consul/kv-non-secret.json`, `consul/intentions.hcl`, `drills/consul.json` | Discovery and non-secret config only; never a secret store; UI disabled and local script checks disabled; loopback only |
| Packer | HCL2 template, pinned `amazon` plugin, source AMI/base checksum, pinned archive SHA-256 install, immutable AMI naming, KMS/encrypted boot, IMDSv2, no public IP, tags, manifest, validate/inspect/build/scan contract | `packer/cert-ami.pkr.hcl`, `packer/install-cert-components.sh`, `drills/packer.json` | EC2-hosted Consul/Boundary/Nomad server AMIs only; never Fargate images; no build, plugin download, AMI creation or scan executed |
| Boundary | Controller/worker config, targets, credential libraries, Vault credential brokering via `env://`, bounded session authorization, cancellation, audit and revocation | `boundary/controller.hcl`, `boundary/worker.hcl`, `boundary/targets.json`, `drills/boundary.json` | Advanced operator access only; never application OIDC/JWT authentication and never on the customer request path |
| Nomad | Server/client agents, ACL enablement, job specification, pinned digest probe, allocation inspection, stop/purge and token revocation | `nomad/server.hcl`, `nomad/client.hcl`, `nomad/cert-probe.nomad.hcl`, `drills/nomad.json` | Comparison-only teaching lab; ECS Fargate remains primary; adopting Nomad requires a new ADR |

## Official-source verification (NOT EXECUTED)

Verify current official exam names/versions/domains and product documentation before studying or running any drill:

- <https://developer.hashicorp.com/certifications>
- <https://developer.hashicorp.com/vault/docs>
- <https://developer.hashicorp.com/consul/docs>
- <https://developer.hashicorp.com/packer/docs>
- <https://developer.hashicorp.com/boundary/docs>
- <https://developer.hashicorp.com/nomad/docs>

This slice records `official_source_verification.status: NOT EXECUTED` and `exam_versions_claimed: false`. No official page was fetched during validation and no current exam version is asserted.

## Local/offline artifacts

- `catalog/certification-map.json`: product/domain map, runtime decision, official-source requirement, forbidden claims and Terraform integration points.
- `vault/`: least-privilege order/payment policies, PostgreSQL dynamic credential config, bounded-TTL role JSON and `order-role.sql`/`order-revoke.sql` statements (including `DROP OWNED BY` before `DROP ROLE`), and file audit device with `log_raw=false`.
- `consul/`: loopback server/agent config, synthetic service/HTTP readiness check, non-secret KV fixture and default-deny service intentions.
- `packer/`: HCL2 template with pinned `amazon = 1.8.4` plugin, source AMI/base checksum and three archive SHA-256 inputs, KMS/encrypted boot/IMDSv2/no public IP/tags/manifest, plus checksum-verified installer with disabled-by-default units.
- `boundary/`: controller/worker candidate configs referencing `env://BOUNDARY_DATABASE_URL` and `env://BOUNDARY_VAULT_TOKEN`, and bounded session target/credential-library contract.
- `nomad/`: comparison-only server/client configs and a pinned digest synthetic probe job.
- `drills/`: Vault, Consul, Packer, Boundary and Nomad hands-on plans with local Docker/CLI commands, UI click navigation, negative/failure/revocation drills, time-boxed teardown and residual checks. All are command plans; the Vault plan was executed in a disposable local container lab on 2026-12-20 (evidence in reference `59` doc), while Consul, Packer, Boundary and Nomad plans remain `NOT EXECUTED`.
- `scripts/validate_certification_lab.py`: offline config/catalog/drill validator, mutation self-test and Terraform integration contract check.
- `scripts/scan_project.py`: secret/state/cache/marker/suppression scanner.
- `scripts/plan_drills.py`: read-only planner that prints drill steps and never executes commands.
- `scripts/run-local-validation.sh`: offline validation runner.
- `tests/test_hashicorp_certification.py`: unit and unsafe-mutation tests.
- `scripts/verify_reference_59.py`: exact document-section, Mermaid, evidence and map verifier.

## Terraform module integration points

No new Terraform root or module is created in reference `59`. The certification lab is intentionally static/local and wires to the existing reviewed module contracts as integration points only:

- `05_INFRASTRUCTURE/terraform/modules/hashicorp-vault` — **NOT CREATED** in this slice; cloud Vault remains approval-gated behind reference `43` `platform/vault/CLOUD_VAULT_LAB.md` gates and COMP-01 `HC-01`–`HC-03`.
- `05_INFRASTRUCTURE/terraform/modules/consul` — private Consul discovery/health/non-secret config/optional Connect contract from reference `58`; not applied here.
- `05_INFRASTRUCTURE/terraform/modules/hashicorp-packer` — immutable EC2 AMI builder/scan/tag contract from reference `58`; enforces EC2-only targets, `scan_result == PASS`, source/build AMI difference and no wildcard IAM; not applied here.
- `05_INFRASTRUCTURE/terraform/modules/boundary` — private operator-access controller/worker + Vault broker contract from reference `58`, with `application_auth_replaced=false`; not applied here.
- `05_INFRASTRUCTURE/terraform/modules/nomad-lab` — comparison-only private lab contract from reference `58`, enforcing `primary_runtime=ecs-fargate` and `comparison_only=true`; not applied here.
- The `environments/aws-dev` root never references the certification lab or the four HashiCorp modules; no Terraform state, plan, tfvars or backend file exists in this slice.

## Local validation (offline, executed)

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0
bash 04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/run-local-validation.sh
```

The runner performs Python compilation/shell syntax checks, Terraform format/structure preservation checks, scanner, unit and mutation tests, validator, planner dry-run, existing Terraform structure/secret gates, cache/state residue checks and reference/map verifier. The runner itself needs no Docker daemon; separate from it, the Vault drill was executed locally on 2026-12-20 using pinned `hashicorp/vault` and `postgres` images. No Packer build, AWS/cloud credential, cloud API or paid resource is required or used.

## Documented certification lab procedure

The Vault drill was executed locally on 2026-12-20 against disposable pinned containers on loopback-only published ports (`127.0.0.1:18200`, `127.0.0.1:15436`), then torn down with residual checks; real redacted evidence is recorded in reference `59` doc. That run fixed two plan/config defects found at runtime: `--network none` cannot publish ports, and `DROP ROLE` failed until `DROP OWNED BY "{{name}}"` preceded it in `order-revoke.sql`/`database-roles.json`.

Consul, Packer, Boundary and Nomad runtime steps, Packer build/scan, Terraform apply and cloud actions remain **NOT EXECUTED** because no verified pinned images/binaries for them are present locally and official exam/product version verification remains `NOT EXECUTED`. Future execution requires separate explicit human approval, official exam/product version verification, a disposable local time-box, loopback-only ports, runtime secret references from approved secret storage (never committed), a named owner, budget/expiry/time-box stop condition and teardown/residual owner. Revoke tokens/leases/sessions before teardown, remove containers/temp files, and confirm no residual container, listener, file or cloud resource remains. Any later approved cloud lab can incur billing lag; billing lag is possible, and **zero cost is never claimed**.

No feature parity, cross-cloud equivalence, PQC, managed HCP, exam-version verification or zero-cost claim is made.
