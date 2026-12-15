# Initial Compatibility Checks — Course Baseline

- Status: **IN PROGRESS — no version VERIFIED yet**
- Work package: COMP-01 / Prompt 02
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `03_COMPATIBILITY/RESEARCH_*.md`
- Course use: linked from `PART_01/lectures/L01-10-repository-tour.md` and Part 03 installation lectures (`L03-06`, `L03-09`); full installation and proof lab belongs to Part 03. Canonical compatibility research lives in `03_COMPATIBILITY/RESEARCH_*.md`; this file is the course-facing summary only.

## Why this page exists

Architecture approval does not mean every tool version is safe to use. Before REPO-01 can create
the application repository, the team must check that the selected tools support each other, support
the learner's operating system, have acceptable licensing, and can actually build and run together.
This page explains those initial compatibility checks in course language.

## What every technology family must record

For each component or family, record:

1. **Selected version** — an exact version, never `latest`, and why it was selected.
2. **Supported runtime and OS range** — Java version, macOS/Windows/Linux support and architecture.
3. **Adjacent compatibility constraints** — for example, Spring Boot ↔ Java ↔ Gradle/Maven, or
   Docker Desktop ↔ Engine ↔ Compose/Buildx.
4. **Official source URL and access date** — vendor documentation, not memory or an old workspace pin.
5. **Licensing and availability** — for example Oracle JDK NFTC/OTN or OpenJDK distribution;
   Docker Desktop subscription terms.
6. **Verification command or proof** — the exact command/build/test to show it works locally.
7. **Status** — `CANDIDATE`, `LOCALLY_VERIFIED`, `CLOUD_VERIFIED` or `BLOCKED`.
8. **Evidence path** — saved output or test report. No proof means no upgrade from `CANDIDATE`.

## Initial checks completed so far (2026-12-15)

| Family | Candidate checks | Current status | Blockers |
|---|---|---|---|
| Java / Spring Boot / Gradle / Maven | Temurin 21.0.13.1+2 LTS verified (SHA-256), Spring Boot 4.2.0, Gradle 9.9.4 wrapper (SHA-256 verified), Maven 3.10.3 | `LOCALLY_VERIFIED` on macOS aarch64 | Gradle/Spring Boot context test and Maven validate passed in `03_COMPATIBILITY/proofs/`; Windows/Linux not tested; Java CDK/Maven project build still pending |
| Docker Engine / Desktop / Compose / Buildx | Phase A accepted local stack: Desktop 4.45.0 / Engine 28.3.3 / Compose v2.39.2-desktop.1 / Buildx v0.27.0-desktop.1; candidate pins remain CANDIDATE | `LOCALLY_VERIFIED` Phase A / `CANDIDATE` pins | Compose config/up/health/psql/down with postgres:18.7 passed; residual empty; upgrading to candidate pins and Compose v5 compatibility still pending |
| Terraform / OpenTofu / cloud providers | Terraform 1.17.3; OpenTofu v1.13.11; AWS provider 6.75.0; AzureRM 5.16.0; Google provider 8.12.0; licensing and OS targets recorded | `CANDIDATE` | Local Terraform 1.17.2 older than candidate; OpenTofu not installed; no init/validate/plan proof; no cloud account authorized |
| AWS CDK v2 / CloudFormation / Maven | Node 24.24.0 LTS; TypeScript 7.0.2; aws-cdk 2.1150.0; aws-cdk-lib 2.279.0; Maven 3.10.3; CloudFormation bootstrap/quota constraints | `CANDIDATE` | Local Node v24.7.0 older; cdk not installed; Maven 3.10.3 not installed; no synth/unit-test/Maven proof; no AWS bootstrap/deploy |
| AWS SDK Java v2 / Spring Cloud AWS / core AWS services | SDK BOM 2.61.0 classes resolve on Java 21; Spring Cloud AWS NOT_SELECTED; service APIs still CANDIDATE | `LOCALLY_VERIFIED` (BOM/resolution) | No cloud/API behavior proof; no AWS account/region; SDK smoke call deferred to cloud lab |
| Kafka / Confluent / Schema Registry / Flink / connectors | Kafka 4.4.0, kafka-clients 4.4.0, Spring Kafka 4.2.0, Confluent Platform 8.4.1, Flink 2.3.1 (Java 17), flink-connector-kafka 5.1.0-2.3, Debezium 3.7.1.Final | `CANDIDATE` | No local Kafka/Schema Registry/Flink; Docker proof blocked; no Gradle/SDK build proof; Debezium Kafka Connect 4.3.1 vs Kafka 4.4.0 risk; no Confluent account |
| PostgreSQL / Flyway / Testcontainers / MinIO / Keycloak | PostgreSQL 18.7, Flyway 13.14.0 migration, Testcontainers core 2.0.5, Keycloak 26.8.2 verified locally; MinIO legacy image blocked/source-only AGPLv3; JDBC 42.7.15 & module alignment still CANDIDATE | `PARTIAL` | Flyway migration + schema history passed; Testcontainers started Postgres 18.7; Keycloak OIDC discovery/JWKS passed; MinIO image pull denied/architecture alternative needed; custom Keycloak realm/login still pending |
| OTel / Prometheus / Grafana / Tempo / ELK | OTel agent 2.34.0, BOM 1.69.0, Collector 0.167.0, Prometheus 3.17.0, Grafana 13.4.0, Tempo 3.1.2, Elastic Stack 9.6.0 | `CANDIDATE` | No observability components installed; Docker proof blocked; no agent/Spring Boot proof; no trace/metric/log correlation proof; Elastic licence/memory and Grafana/Tempo AGPLv3 review pending |
| Consul / Vault / Packer / Boundary / Nomad | Consul 2.1.1, Vault 2.2.2, Packer 1.16.3, Boundary 0.21.3, Nomad 2.1.1; BSL-1.1 licensing; Docker tags candidate | `CANDIDATE` | No CLIs/images installed; Docker proof blocked; BSL legal review pending; no dev-mode/API/plugin/controller proof; no cloud |
| Azure / Google Cloud comparison | Azure CLI 2.94.1, gcloud CLI 595.0.0, Terraform AzureRM 5.16.0 / Google 8.12.0 context; comparison-only mapping | `CANDIDATE` | Local az 2.76.0 older; gcloud missing; no Azure/GCP account/project/budget; no provider proof |
| Node / Vite / React / TypeScript / GitHub Actions | Node 24.24.0 LTS (npm 11.21.3), Vite 8.4.3, React 19.3.1, TypeScript 7.0.2, plugin-react 6.3.1, Vitest 5.1.2, Actions checkout v7.0.1/setup-node v7.2.0/setup-java v6.3.0/upload-artifact v7.0.2, runner ubuntu-24.04 candidate | `CANDIDATE` | Local Node v24.7.0/npm 11.5.1 older; no frontend repo/package lock; no npm ci/build/Vitest proof; no workflow/CI run; runner/billing decision pending |

## Checks required before writing application code (REPO-01 gate)

1. Choose and record the OpenJDK distribution (for example Homebrew OpenJDK 21 LTS, Eclipse Temurin 21,
   or Oracle JDK 21 LTS) and its licence.
2. Install/use Gradle 9.9.4 through a pinned wrapper with SHA-256 checksum, and Maven 3.10.3 if the
   isolated CDK/Maven track is in scope.
3. Run a minimal Spring Boot 4.2.0 + Java 25 + Gradle 9.9.4 build and test; save actual output.
4. Decide whether to pin the Docker candidates or accept the documented older local Docker stack
   for Phase A; run `docker version`, `docker compose version`, `docker buildx version` and a real
   Compose up/down smoke test.
5. Record OS-specific checks for macOS Apple Silicon, Windows and Linux; do not claim Windows/Linux
   proof from a macOS run.
6. Record Docker Desktop licensing/commercial-use approval for the course audience.
7. Keep every row `CANDIDATE` or `BLOCKED` until evidence exists. Promote only after actual evidence.

## What is not checked yet

- Terraform/OpenTofu/provider versions and licensing.
- CDK v2/CloudFormation/Maven build proof.
- Kafka/Confluent/Schema Registry/Flink client compatibility.
- Data-store and test-container versions.
- Observability stack versions.
- HashiCorp ecosystem versions.
- Azure/GCP comparison tools.
- Node/Vite/TypeScript and CI tool versions.
- All cloud capability claims remain `VERIFY-IN-COMP-01`; no cloud deployment is approved.

## Course commands to inspect the current baseline

```bash
cat 03_COMPATIBILITY/README.md
cat 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
cat tools-versions.yaml
cat 03_COMPATIBILITY/RESEARCH_java_spring_boot_gradle.md
cat 03_COMPATIBILITY/RESEARCH_docker_compose.md
cat 03_COMPATIBILITY/RESEARCH_terraform_providers.md
cat 03_COMPATIBILITY/RESEARCH_cdk_cloudformation_maven.md
cat 03_COMPATIBILITY/RESEARCH_aws_sdk_services.md
cat 03_COMPATIBILITY/RESEARCH_kafka_confluent_flink.md
cat 03_COMPATIBILITY/RESEARCH_data_testcontainers_keycloak.md
cat 03_COMPATIBILITY/RESEARCH_observability_stack.md
cat 03_COMPATIBILITY/RESEARCH_hashicorp_ecosystem.md
cat 03_COMPATIBILITY/RESEARCH_azure_gcp_tools.md
cat 03_COMPATIBILITY/RESEARCH_frontend_ci.md
cat 03_COMPATIBILITY/evidence/env-java-gradle-maven-2026-12-15.txt
cat 03_COMPATIBILITY/evidence/env-docker-compose-2026-12-15.txt
cat 03_COMPATIBILITY/evidence/env-terraform-2026-12-15.txt
cat 03_COMPATIBILITY/evidence/env-cdk-maven-2026-12-15.txt
cat 03_COMPATIBILITY/evidence/env-aws-sdk-2026-12-15.txt
cat 03_COMPATIBILITY/evidence/env-kafka-confluent-flink-2026-12-15.txt
cat 03_COMPATIBILITY/evidence/env-data-testcontainers-keycloak-2026-12-15.txt
cat 03_COMPATIBILITY/evidence/env-observability-2026-12-15.txt
cat 03_COMPATIBILITY/evidence/env-hashicorp-2026-12-15.txt
cat 03_COMPATIBILITY/evidence/env-azure-gcp-2026-12-15.txt
cat 03_COMPATIBILITY/evidence/env-frontend-ci-2026-12-15.txt
```

## Rule for learners

A version is not "approved" because it appears in a spreadsheet. It becomes verified only when the
actual build or run is executed on the stated OS/runtime and the output is saved as evidence. Until
then, use the word `CANDIDATE` in the lecture and do not say "this works".
