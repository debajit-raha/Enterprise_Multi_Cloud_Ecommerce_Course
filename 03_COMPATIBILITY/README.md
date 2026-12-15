# Compatibility Baseline

No version is pre-approved in this fresh workspace. Research and verify exact versions for the selected technology families.

## Status

- COMP-01 / Prompt 02 is `IN_PROGRESS`.
- Families researched so far: (1) Java / Spring Boot / Gradle / Maven; (2) Docker Engine, Docker Desktop, Compose and Buildx; (3) Terraform, OpenTofu and AWS/Azure/GCP providers; (4) AWS CDK v2, CloudFormation and Maven build proof; (5) AWS SDK Java v2, Spring Cloud AWS (not used) and core AWS services; (6) Kafka/Confluent clients, Schema Registry, Flink and connectors; (7) PostgreSQL, Flyway, Testcontainers, MinIO and Keycloak; (8) OpenTelemetry, Prometheus, Grafana, Tempo and ELK; (9) Consul, Vault, Packer, Boundary and Nomad; (10) Azure CLI/gcloud CLI and Azure/GCP comparison mapping; (11) Node/Vite/React/TypeScript frontend and GitHub Actions. All planned research families are now researched; proof/unblock turns remain. See the `RESEARCH_*.md` files and `COMPATIBILITY_MATRIX.csv`.
- All versions remain `CANDIDATE`; none is `LOCALLY_VERIFIED` until a real build/test runs and evidence is saved.
- Local environment evidence: `evidence/env-java-gradle-maven-2026-12-15.txt`, `evidence/env-docker-compose-2026-12-15.txt`, `evidence/env-terraform-2026-12-15.txt`, `evidence/env-cdk-maven-2026-12-15.txt`, `evidence/env-aws-sdk-2026-12-15.txt` and `evidence/env-kafka-confluent-flink-2026-12-15.txt` and `evidence/env-data-testcontainers-keycloak-2026-12-15.txt` and `evidence/env-observability-2026-12-15.txt` and `evidence/env-hashicorp-2026-12-15.txt` and `evidence/env-azure-gcp-2026-12-15.txt` and `evidence/env-frontend-ci-2026-12-15.txt`.
- Selected candidates recorded in root `tools-versions.yaml` with access dates and status.

## Remaining technology families (one per bounded turn)

No research families remain. Next: proof/unblock turns (Java/Gradle/Docker, Terraform/CDK/data/observability/Kafka/HashiCorp/Azure-GCP/frontend proofs).

For each component record: selected version and why; supported Java/runtime/OS range; adjacent
compatibility constraints; official source URL and access date; proof command/build/test; and
status `CANDIDATE`, `LOCALLY_VERIFIED`, `CLOUD_VERIFIED` or `BLOCKED`.

Do not copy old workspace version assumptions. Do not use `latest` in reproducible build files.

## Course-readable baseline

The course explanation of these checks, candidates and blockers is in
`08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` (linked from Part 01 Lecture L01-10).
