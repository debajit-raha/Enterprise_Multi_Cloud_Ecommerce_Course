# HashiCorp Ecosystem: Vault, Packer, Consul, Boundary and Nomad

- Artifact: A-27
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED**
- Related ADR: ADR-0021, ADR-0015
- Blueprint source: Part 09 — HashiCorp ecosystem

## Why this document exists

The blueprint requires the HashiCorp ecosystem: Vault, Packer, Consul, Boundary and Nomad. The
first architecture revision only placed Consul in the platform. This document closes that
alignment gap without forcing every product into the first local demo.

## Component roles and scope

| Product | One job | Course scope | When |
|---|---|---|---|
| Vault | Secret storage, dynamic credentials, leases and audit | Required lab: local dev Vault, policies, KV, database secret engine, lease/rotation; AWS lab uses a verified deployment or managed Vault offering | After core local services use file/env secrets; before AWS secret labs |
| Packer | Reproducible machine image build | Required lab for any EC2-hosted component (for example Consul/ELK/Vault/Boundary servers); not used to build ECS Fargate images | Before EC2-hosted platform labs |
| Consul | Service discovery, health, non-secret KV, intentions, optional mesh | Core discovery and advanced mesh profile | Core local stack |
| Boundary | Privileged access to hosts, databases and internal endpoints | Advanced lab only; not on the application request path | After IAM/Vault/Consul basics |
| Nomad | Workload scheduler comparison | Comparison lab only; ECS Fargate remains primary runtime | Later comparison Part, not first demo |

## Non-negotiable rules

1. Vault is the only secret manager in the Vault profile. Secrets do not move into Consul KV,
   Git, logs, images, Terraform state or course notes.
2. Packer templates are versioned and produce immutable images. ECS Fargate workloads still use
   container images; Packer is for EC2-hosted platform components where an AMI is needed.
3. Consul stays discovery/config/intentions; it does not become a secret store.
4. Boundary is not an application authentication service. It is an operator access tool and must
   not replace OIDC/JWT user authentication.
5. Nomad is a comparison track. Adopting Nomad as the runtime would require a new ADR and a
   rewrite of deployment assumptions.
6. Every cloud resource is Terraform-owned, including Vault/Packer/Boundary/Nomad lab resources.
7. No cloud product claim is verified here. HCP Vault, Vault on ECS/EC2, Boundary on ECS,
   Consul on ECS and Nomad on AWS require official-source verification in COMP-01.

## Local and AWS shape

| Product | Local | AWS proposal |
|---|---|---|
| Vault | Dev server container; file storage; policies and leases reset on recreate | Self-managed Vault on ECS/EC2 or HCP Vault if verified and budget-approved; KMS auto-unseal where supported |
| Packer | `packer build` against a local test image or builder plugin where feasible | Packer builds an AMI from a pinned base with hardening and labels; AMI ID passed to Terraform |
| Consul | Dev server container | Consul servers on ECS/EC2 (verify); 3 servers across AZs |
| Boundary | Local dev controller/worker lab | Boundary controller/worker with Vault-backed credential brokering; advanced and time-boxed |
| Nomad | Local dev agent in optional comparison profile | Optional small comparison cluster; not the primary platform |

## Terraform ownership map

```text
05_INFRASTRUCTURE/terraform/
├── modules/
│   ├── hashicorp-vault/
│   ├── hashicorp-packer/       # image build pipeline inputs and tags; Packer builds the AMI
│   ├── consul/
│   ├── boundary/
│   └── nomad-lab/              # comparison only
```

The workspace path adapts blueprint `infra/hashicorp/` to `05_INFRASTRUCTURE/terraform/modules/`
because this workspace uses `05_INFRASTRUCTURE/` as its infrastructure home.

## Local development impact

- Vault dev server is enough to teach KV, policies and database leases; it is not a production
  vault because storage is in-memory by default.
- Packer requires a builder and may download a base image; pin versions and checksums.
- Boundary local lab needs controllers, workers and a database; keep it behind an `advanced`
  profile.
- Nomad comparison profile is opt-in and must not change the eight-service runtime contract.

## Security and cost implications

- Vault root tokens are never logged or committed; use short-lived child tokens and least privilege.
- Dynamic database credentials reduce standing access but require revocation tests.
- Packer AMIs can become stale; rebuild and scan on a schedule.
- Boundary reduces exposed SSH/DB ports; it adds an access control plane to operate.
- Nomad comparison consumes compute and time; destroy it after the lab.
- All labs are time-boxed, tagged with expiry and followed by a residual check.

## Verification checklist (COMP-01)

| ID | Claim to verify |
|---|---|
| HC-01 | Vault dev server and Kubernetes/ECS deployment options |
| HC-02 | Vault database secret engine with PostgreSQL and lease revocation |
| HC-03 | KMS auto-unseal support and region/quotas |
| HC-04 | Packer builder and plugin versions for the chosen base OS |
| HC-05 | Packer AMI scanning and immutable tag workflow |
| HC-06 | Boundary controller/worker deployment and Vault brokering |
| HC-07 | Consul on ECS/EC2 (already D-067) |
| HC-08 | Nomad comparison environment cost and cleanup |

## Open items

These are proposed resolutions, not verified capabilities:

- Vault local dev first; AWS self-managed on ECS/EC2 unless managed Vault is approved.
- Packer used only where an AMI is required; not for Fargate task images.
- Boundary is an advanced lab, not part of the first local demo.
- Nomad is comparison-only; ECS Fargate remains primary.

All remain PROPOSED until human approval and COMP-01 verification.
