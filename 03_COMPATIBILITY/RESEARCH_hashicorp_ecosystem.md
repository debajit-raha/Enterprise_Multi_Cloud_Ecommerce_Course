# Compatibility Research — HashiCorp Ecosystem: Consul, Vault, Packer, Boundary and Nomad

- Family: HashiCorp Consul, Vault, Packer, Boundary and Nomad
- Research date: 2026-12-15
- Status: CANDIDATE — no local HashiCorp proof yet
- Follows: Prompt 02 (one named technology family at a time)

## Official sources checked (accessed 2026-12-15)

| Source | URL | What it establishes |
|---|---|---|
| Consul releases | https://github.com/hashicorp/consul/releases | Current observed release v2.1.1 (2026-12-01) |
| Vault releases | https://github.com/hashicorp/vault/releases | Current observed release v2.2.2 (2026-11-12) |
| Packer releases | https://github.com/hashicorp/packer/releases | Current observed release v1.16.3 (2026-11-25) |
| Boundary releases | https://github.com/hashicorp/boundary/releases | Current observed release v0.21.3 (2026-04-30) |
| Nomad releases | https://github.com/hashicorp/nomad/releases | Current observed release v2.1.1 (2026-10-29) |
| HashiCorp BSL page | https://www.hashicorp.com/en/bsl | Business Source License 1.1 context for HashiCorp products |
| HashiCorp License FAQ | https://www.hashicorp.com/en/license-faq | BSL interpretation, internal use and provider licensing context (page may rate-limit automated access; verify manually) |
| Consul install | https://developer.hashicorp.com/consul/install | Official OS/package/binary installation |
| Vault install | https://developer.hashicorp.com/vault/install | Official OS/package/binary installation |
| Packer install | https://developer.hashicorp.com/packer/install | Official OS/package/binary installation |
| Boundary install | https://developer.hashicorp.com/boundary/install | Official OS/package/binary installation |
| Nomad install | https://developer.hashicorp.com/nomad/install | Official OS/package/binary installation |
| Consul Docker image | https://hub.docker.com/r/hashicorp/consul | Official container image and dev-mode guidance |
| Vault Docker image | https://hub.docker.com/r/hashicorp/vault | Official container image; dev mode in-memory/not production |
| Packer Docker image | https://hub.docker.com/r/hashicorp/packer | Official Packer container image |
| Boundary Docker image | https://hub.docker.com/r/hashicorp/boundary | Official Boundary container image |
| Nomad Docker image | https://hub.docker.com/r/hashicorp/nomad | Official Nomad container image |

## Candidate selection and rationale

| Component | Candidate | Why | Status |
|---|---|---|---|
| HashiCorp Consul | `2.1.1` | Current official GitHub release observed 2026-12-01 | CANDIDATE |
| HashiCorp Vault | `2.2.2` | Current official GitHub release observed 2026-11-12 | CANDIDATE |
| HashiCorp Packer | `1.16.3` | Current official GitHub release observed 2026-11-25 | CANDIDATE |
| HashiCorp Boundary | `0.21.3` | Current official GitHub release observed 2026-04-30 | CANDIDATE |
| HashiCorp Nomad | `2.1.1` | Current official GitHub release observed 2026-10-29; comparison-only | CANDIDATE |
| Terraform | `1.17.3` (already recorded) | Same BSL-1.1 licensing context; primary IaC | CANDIDATE (existing row) |

Docker tags to verify before pull (not proven):
- `hashicorp/consul:2.1.1`
- `hashicorp/vault:2.2.2`
- `hashicorp/packer:1.16.3`
- `hashicorp/boundary:0.21.3`
- `hashicorp/nomad:2.1.1`

Pinning without the leading `v` in image tags is a candidate convention; verify the exact tag/digest on Docker Hub before use. Do not use `latest`.

## Licensing — BSL 1.1 context

HashiCorp moved future releases of Terraform, Vault, Consul, Nomad, Packer, Boundary and related products to the **Business Source License 1.1** (source-available, not OSI open source). The official BSL page and License FAQ are the source of truth; GitHub license API reports `Other/NOASSERTION` for these repositories because the license is BSL 1.1 with product-specific parameters.

Course rules:
1. Do not describe Terraform, Consul, Vault, Packer, Boundary or Nomad as open source.
2. Review exact BSL terms for each component/version before redistribution or hosted/embedded use; internal course use still requires compliance review.
3. Enterprise features (HashiCorp Enterprise/HCP) have separate commercial terms and are not required for first local demos.
4. Do not copy license conclusions from old workspace notes; record official source/access date and human legal review before publishing.

## OS/architecture and installation requirements

| Tool | Official OS/arch support | Local Docker/lab notes |
|---|---|---|
| Consul 2.1.1 | macOS/Windows/Linux binaries and packages per install page; verify architecture | Consul dev container/server; ports 8300/8301/8302/8500/8600 (verify); `consul agent -dev`; ACLs/intentions core, mesh advanced |
| Vault 2.2.2 | macOS/Windows/Linux binaries per install page | `vault server -dev` is in-memory and not production; port 8200; root token printed by dev server must not be recorded; KMS auto-unseal and HCP Vault verification deferred |
| Packer 1.16.3 | macOS/Windows/Linux binaries per install page | No daemon; builds AMIs/images from templates; `packer init`, `packer build`; do not use for ECS Fargate task images |
| Boundary 0.21.3 | macOS/Windows/Linux binaries per install page | Controller/worker + PostgreSQL backend; `boundary dev` lab only; advanced, time-boxed; not application auth |
| Nomad 2.1.1 | macOS/Windows/Linux binaries per install page | Comparison lab only; `nomad agent -dev`; ECS Fargate remains primary runtime |

All binaries are independent of Java; Consul/Vault APIs are HTTP/JSON/DNS and may be called from Java 21/Spring Boot 4.2 via REST or approved client adapters. No Spring Cloud Consul/Vault adapter is selected for v1; adding one requires compatibility proof. No cloud/Kubernetes resources are created in COMP-01.

## Docker/dev-mode constraints

1. Docker local stack is older (Desktop 4.45.0 / Engine 28.3.3 / Compose v2.39.2) than candidate pins and Compose proof is blocked; no HashiCorp image pull/run has happened.
2. Dev modes (`consul agent -dev`, `vault server -dev`, `boundary dev`, `nomad agent -dev`) are for local teaching only, not production; they must bind localhost only.
3. `vault server -dev` prints a root token and uses in-memory storage; never save that token in logs/screenshots or use dev mode for real secrets.
4. Consul KV stores non-secret config only; secrets belong in Vault; never store root tokens in Consul, Git or Terraform state.
5. Boundary requires its own database and controller/worker setup; do not expose it publicly.
6. Packer builds may need a builder plugin/network access; pin plugin versions and verify checksums.
7. All lab containers/buckets/volumes must be destroyed and residual-checked after later approved labs.

## Java 21 / Spring Boot 4.2 integration notes

- These tools run as separate processes/containers, not as Java libraries in the service JVM.
- Service-to-Consul: DNS/HTTP discovery and health; verify API version/client compatibility if a Java client is introduced.
- Service-to-Vault: HTTP API or a reviewed client; no secret values in application logs/traces; use workload identity/AppRole or equivalent in cloud later.
- Packer/Boundary/Nomad have no Java dependency.
- Do not add Spring Cloud Consul/Vault or Nomad client libraries to build files until COMP-01/REPO-01 proof approves them.

## Verification commands (not yet run)

```bash
consul version
vault version
packer version
boundary version
nomad version
# Later, after Docker proof and approval only:
# docker run --rm hashicorp/consul:2.1.1 consul version
# docker run --rm hashicorp/vault:2.2.2 vault version
# docker run --rm hashicorp/packer:1.16.3 packer version
# docker run --rm hashicorp/boundary:0.21.3 boundary version
# docker run --rm hashicorp/nomad:2.1.1 nomad version
```

No service start, no dev root token, no cloud login, no packer build, no Nomad/Boundary lab is run in COMP-01.

## Proof plan (not yet run)

1. Install CLIs on one primary OS using official packages/binaries; save exact version outputs/checksums.
2. Unblock Docker/Compose proof; then pull pinned tags/digests and run only dev/version checks on localhost.
3. Prove Vault dev/KV policy flow with a fake secret and revocation/delete; never record root token.
4. Prove Consul dev service registration/health/intention/KV read; verify DNS/HTTP API from a Java 21 test later.
5. Prove Packer version/plugin init only (no cloud build); Boundary/Nomad dev comparison later if instructor approves.
6. Promote rows from `CANDIDATE` only after actual command output is saved.

## Blockers

- No local Consul, Vault, Packer, Boundary or Nomad installed; no Docker image pull/run.
- Docker local stack older than candidate pins; Compose proof blocked.
- BSL 1.1 terms and exact component/version licenses need human/legal review before distribution or hosted use.
- No Java 21/Spring Boot 4.2 Consul/Vault API proof.
- Boundary requires database/controller/worker setup; Nomad is comparison-only; Packer build proof needs plugin/network and no cloud is approved.
- All prior blockers remain: Java/Gradle/Maven, Docker, Terraform/OpenTofu, CDK/Maven, AWS SDK/services, Kafka/Confluent/Flink, data/Testcontainers/MinIO/Keycloak, observability stack, and lecture draft status.
