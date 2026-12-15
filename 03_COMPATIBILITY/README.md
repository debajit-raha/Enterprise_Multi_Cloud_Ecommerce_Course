# Compatibility Baseline

No version is pre-approved in this fresh workspace. Research and verify exact versions for the selected technology families.

## Status

- COMP-01 / Prompt 02 is `IN_PROGRESS`.
- First family researched: Java / Spring Boot / Gradle / Maven. See `RESEARCH_java_spring_boot_gradle.md` and `COMPATIBILITY_MATRIX.csv`.
- All versions remain `CANDIDATE`; none is `LOCALLY_VERIFIED` until a real build/test runs and evidence is saved.
- Local environment evidence: `evidence/env-java-gradle-maven-2026-12-15.txt`.
- Selected candidates recorded in root `tools-versions.yaml` with access dates and status.

## Remaining technology families (one per bounded turn)

1. Docker/container runtime and local Compose stack.
2. Terraform, OpenTofu comparison and AWS/Azure/GCP providers.
3. AWS CDK v2 / CloudFormation and Maven build proof.
4. AWS SDK Java v2, Spring Cloud AWS (if used), and AWS services.
5. Kafka/Confluent clients, Schema Registry, Flink and connectors.
6. PostgreSQL, Flyway, Testcontainers, MinIO and Keycloak.
7. OpenTelemetry, Prometheus, Grafana, Tempo and ELK.
8. Consul, Vault, Packer, Boundary and Nomad.
9. Azure and Google Cloud tools/services for comparison labs.
10. Node/Vite/TypeScript frontend toolchain and GitHub Actions.

For each component record: selected version and why; supported Java/runtime/OS range; adjacent
compatibility constraints; official source URL and access date; proof command/build/test; and
status `CANDIDATE`, `LOCALLY_VERIFIED`, `CLOUD_VERIFIED` or `BLOCKED`.

Do not copy old workspace version assumptions. Do not use `latest` in reproducible build files.
