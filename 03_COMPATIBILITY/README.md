# Compatibility Baseline

No version is pre-approved in this fresh workspace. Research and verify exact versions for the selected technology families.

## Status

- COMP-01 / Prompt 02 is `IN_PROGRESS`.
- Families researched so far: (1) Java / Spring Boot / Gradle / Maven; (2) Docker Engine, Docker Desktop, Compose and Buildx; (3) Terraform, OpenTofu and AWS/Azure/GCP providers; (4) AWS CDK v2, CloudFormation and Maven build proof; (5) AWS SDK Java v2, Spring Cloud AWS (not used) and core AWS services; (6) Kafka/Confluent clients, Schema Registry, Flink and connectors; (7) PostgreSQL, Flyway, Testcontainers, MinIO and Keycloak; (8) OpenTelemetry, Prometheus, Grafana, Tempo and ELK; (9) Consul, Vault, Packer, Boundary and Nomad; (10) Azure CLI/gcloud CLI and Azure/GCP comparison mapping; (11) Node/Vite/React/TypeScript frontend and GitHub Actions. All planned research families are now researched; proof/unblock turns remain. See the `RESEARCH_*.md` files and `COMPATIBILITY_MATRIX.csv`.
- All versions remain `CANDIDATE`; none is `LOCALLY_VERIFIED` until a real build/test runs and evidence is saved.
- Local environment evidence: `evidence/env-java-gradle-maven-2026-12-15.txt`, `evidence/env-docker-compose-2026-12-15.txt`, `evidence/env-terraform-2026-12-15.txt`, `evidence/env-cdk-maven-2026-12-15.txt`, `evidence/env-aws-sdk-2026-12-15.txt` and `evidence/env-kafka-confluent-flink-2026-12-15.txt` and `evidence/env-data-testcontainers-keycloak-2026-12-15.txt` and `evidence/env-observability-2026-12-15.txt` and `evidence/env-hashicorp-2026-12-15.txt` and `evidence/env-azure-gcp-2026-12-15.txt` and `evidence/env-frontend-ci-2026-12-15.txt`.
- Selected candidates recorded in root `tools-versions.yaml` with access dates and status.

## Proof progress

Proof turn 1 completed locally on macOS 27.2.1 aarch64:

- **LOCALLY_VERIFIED:** Temurin 21.0.13.1+2 LTS (archive SHA-256 verified), Spring Boot 4.2.0, Gradle 9.9.4 wrapper (SHA-256 verified), Maven 3.10.3 (`mvn validate` on Java 21).
- **LOCALLY_VERIFIED Phase A:** Docker Desktop 4.45.0 / Engine 28.3.3 / Compose v2.39.2-desktop.1 / Buildx v0.27.0-desktop.1; real Compose up/health/psql/down with `postgres:18.7` passed and residual inventory was empty. Candidate Docker pins remain `CANDIDATE`.
- **LOCALLY_VERIFIED:** PostgreSQL 18.7 via `postgres:18.7` Compose proof.
- **Evidence:** `evidence/proof-java-gradle-maven-2026-12-15.txt`, `evidence/proof-docker-compose-2026-12-15.txt`, proof modules under `proofs/`.
- **Still pending/blocked:** Java CDK/Maven project build, Windows/Linux Java proofs, Docker candidate upgrade/Compose v5, Flyway/Testcontainers/MinIO/Keycloak, observability, Kafka/Confluent/Flink, Terraform/OpenTofu/providers, CDK/Node/Actions, AWS SDK/services, HashiCorp, Azure/GCP, frontend npm build/CI. No cloud-verified rows.

## Proof progress — turn 2

- **LOCALLY_VERIFIED:** Flyway OSS 13.14.0 migrated PostgreSQL 18.7 and schema history succeeded; Testcontainers core 2.0.5 started real `postgres:18.7` container; AWS SDK Java v2 BOM 2.61.0 classes resolved/compiled with Spring Boot 4.2.0 on Java 21; Keycloak 26.8.2 started in dev mode with OIDC discovery and JWKS (2 RSA keys).
- **BLOCKED:** MinIO legacy Docker image `minio/minio:RELEASE.2025-10-15T17-29-55Z` is unavailable/pull denied; community is source-only AGPLv3. Architecture decision needed for local object storage alternative.
- **Still pending:** Keycloak custom realm/login/resource-server token flow, Testcontainers PostgreSQL module 1.21.4 alignment, JDBC/Flyway Spring integration, observability stack, Terraform/CDK/AWS cloud behavior/Kafka/Flink/HashiCorp/Azure-GCP/frontend npm/CI.

## Remaining technology families (one per bounded turn)

No research families remain. Proof turn 1 done (Java/Gradle/Maven, Docker Phase A/PostgreSQL). Next: proof turn 2 for Flyway/Testcontainers/MinIO/Keycloak and/or observability local stacks using the verified Docker/Compose path.

For each component record: selected version and why; supported Java/runtime/OS range; adjacent
compatibility constraints; official source URL and access date; proof command/build/test; and
status `CANDIDATE`, `LOCALLY_VERIFIED`, `CLOUD_VERIFIED` or `BLOCKED`.

Do not copy old workspace version assumptions. Do not use `latest` in reproducible build files.

## Course-readable baseline

The course explanation of these checks, candidates and blockers is in
`08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` (linked from Part 01 Lecture L01-10).
