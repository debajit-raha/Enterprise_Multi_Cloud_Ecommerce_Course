# Test and Deployment Evidence Index

No application build, test, deployment or teardown has been executed in this fresh workspace.

## ARCH-01 note (2026-12-15)

ARCH-01 produced architecture documents, Mermaid sources and rendered diagrams. No build, test,
scan, deployment or teardown was executed. The only executable checks are local Mermaid render
checks. The diagrams are marked `RENDERED (SVG/PNG), not human-reviewed` in
`02_ARCHITECTURE/ARTIFACT_INDEX.md`.

## Evidence table

| Evidence ID | Work package | Command | Environment | Result | Artifact path | Date |
|---|---|---|---|---|---|---|
| E-COMP01-01 | COMP-01 | `uname -a; sw_vers; java -version; /usr/libexec/java_home -V; mvn -v; curl services.gradle.org/versions/current` | Local macOS 27.2.1 arm64 | PASS — environment captured; versions remain CANDIDATE (no compatibility build) | `03_COMPATIBILITY/evidence/env-java-gradle-maven-2026-12-15.txt` | 2026-12-15 |
| E-COMP01-12 | COMP-01 | Temurin archive SHA-256; `java -version`; Gradle 9.9.4 wrapper SHA-256; `./gradlew --no-daemon --console=plain clean test`; Maven 3.10.3 `-v` and `validate` | Local macOS 27.2.1 aarch64, Temurin 21.0.13.1+2, Gradle 9.9.4, Spring Boot 4.2.0, Maven 3.10.3 | PASS — minimal Spring Boot context test and Maven validate succeeded; no cloud/application service code | `03_COMPATIBILITY/evidence/proof-java-gradle-maven-2026-12-15.txt`; `proof-gradle-test-result-2026-12-15.xml` | 2026-12-15 |
| E-COMP01-14 | COMP-01 | Flyway OSS 13.14.0 migrate via Compose against PostgreSQL 18.7; psql schema history check | Local Docker Phase A + Temurin not needed | PASS — migration applied, flyway_schema_history success=t, proof_items table created, compose down residual empty | `03_COMPATIBILITY/evidence/proof-flyway-postgres-2026-12-15.log` | 2026-12-15 |
| E-COMP01-15 | COMP-01 | `./gradlew clean test` with AWS SDK BOM 2.61.0 + Testcontainers core 2.0.5 + Spring Boot 4.2.0 | Local macOS aarch64, Temurin 21, Docker Phase A | PASS — AWS SDK classes resolved/compiled; Testcontainers started real postgres:18.7 container | `03_COMPATIBILITY/evidence/proof-turn2-2026-12-15.txt`; `proof-testcontainers-test-result-2026-12-15.xml`; `proof-aws-sdk-test-result-2026-12-15.xml` | 2026-12-15 |
| E-COMP01-16 | COMP-01 | `docker run quay.io/keycloak/keycloak:26.8.2 start-dev`; curl OIDC discovery and JWKS | Local Docker Phase A | PASS — discovery 200, issuer/jwks/token endpoints returned, 2 RSA JWKS keys; container removed | `03_COMPATIBILITY/evidence/proof-keycloak-2026-12-15.log` | 2026-12-15 |
| E-COMP01-17 | COMP-01 | `docker run minio/minio:RELEASE.2025-10-15T17-29-55Z` | Local Docker Phase A | BLOCKED — image pull denied/not found; no container; architecture alternative/licence decision needed | `03_COMPATIBILITY/evidence/proof-minio-blocked-2026-12-15.log` | 2026-12-15 |
| E-COMP01-13 | COMP-01 | `docker version`; `docker compose config/up/health/psql/down --volumes` with `postgres:18.7` inside 127.0.0.1 | Local macOS 27.2.1 aarch64, Docker Engine 28.3.3, Compose v2.39.2-desktop.1, Buildx v0.27.0-desktop.1 | PASS — PostgreSQL 18.7 started, psql reported 18.7, down removed container/network; residual empty; candidate Docker pins NOT upgraded | `03_COMPATIBILITY/evidence/proof-docker-compose-2026-12-15.txt` | 2026-12-15 |
| E-COMP01-11 | COMP-01 | `node --version; npm --version; nodejs dist index; npm registry metadata; Actions release/license APIs` | Local macOS 27.2.1 arm64 | PASS — environment/release metadata captured; Node v24.7.0/npm 11.5.1 older; no frontend/CI proof | `03_COMPATIBILITY/evidence/env-frontend-ci-2026-12-15.txt` | 2026-12-15 |
| E-COMP01-10 | COMP-01 | `az version; command -v gcloud; Azure CLI release/license API; gcloud install/release docs; provider/mapping docs` | Local macOS 27.2.1 arm64 | PASS — environment/release metadata captured; az 2.76.0 older, gcloud missing; no Azure/GCP proof | `03_COMPATIBILITY/evidence/env-azure-gcp-2026-12-15.txt` | 2026-12-15 |
| E-COMP01-09 | COMP-01 | `command -v consul/vault/packer/boundary/nomad; docker --version; java -version; GitHub releases/license API; HashiCorp install/Docker docs` | Local macOS 27.2.1 arm64 | PASS — environment/release metadata captured; HashiCorp tools absent; no service/API proof | `03_COMPATIBILITY/evidence/env-hashicorp-2026-12-15.txt` | 2026-12-15 |
| E-COMP01-08 | COMP-01 | `command -v otelcol/prometheus/grafana/tempo/elasticsearch/kibana/logstash; docker --version; java -version; GitHub/Maven release and license metadata` | Local macOS 27.2.1 arm64 | PASS — environment/release metadata captured; observability components absent; no stack proof | `03_COMPATIBILITY/evidence/env-observability-2026-12-15.txt` | 2026-12-15 |
| E-COMP01-07 | COMP-01 | `psql --version; command -v flyway/minio/keycloak; docker --version; java -version; PostgreSQL/Flyway/Testcontainers/Keycloak release metadata and licenses` | Local macOS 27.2.1 arm64 | PASS — environment/release metadata captured; psql 17.10, Flyway/MinIO/Keycloak absent, Docker older; no data/identity proof | `03_COMPATIBILITY/evidence/env-data-testcontainers-keycloak-2026-12-15.txt` | 2026-12-15 |
| E-COMP01-06 | COMP-01 | `command -v kafka-topics/confluent/flink; java -version; Apache downloads; Maven metadata; Confluent/Flink/Debezium docs fetch` | Local macOS 27.2.1 arm64 | PASS — environment/release metadata captured; Kafka/Confluent/Flink not installed; no streaming proof | `03_COMPATIBILITY/evidence/env-kafka-confluent-flink-2026-12-15.txt` | 2026-12-15 |
| E-COMP01-05 | COMP-01 | `node --version; mvn -v; command -v aws; AWS SDK GitHub release; Maven BOM metadata; Spring Cloud AWS releases/licenses` | Local macOS 27.2.1 arm64 | PASS — environment/release metadata captured; AWS CLI missing; no SDK dependency/build/cloud proof | `03_COMPATIBILITY/evidence/env-aws-sdk-2026-12-15.txt` | 2026-12-15 |
| E-COMP01-04 | COMP-01 | `node --version; npm --version; mvn -v; command -v cdk; nodejs.org/dist/index.json; npm registry; GitHub releases; CloudFormation/CDK docs fetch` | Local macOS 27.2.1 arm64 | PASS — environment/release metadata captured; Node v24.7.0, Maven 3.9.10, cdk missing; no CDK/Maven proof | `03_COMPATIBILITY/evidence/env-cdk-maven-2026-12-15.txt` | 2026-12-15 |
| E-COMP01-03 | COMP-01 | `uname -a; sw_vers; terraform version; command -v tofu; curl releases.hashicorp.com/terraform/index.json; GitHub/Registry release metadata` | Local macOS 27.2.1 arm64 | PASS — environment captured; Terraform 1.17.2 (candidate 1.17.3); OpenTofu not installed; no Terraform proof run | `03_COMPATIBILITY/evidence/env-terraform-2026-12-15.txt` | 2026-12-15 |
| E-COMP01-02 | COMP-01 | `docker --version; docker version; docker compose version; docker buildx version; defaults read Docker.app Info.plist; docker info; uname -a; sw_vers` | Local macOS 27.2.1 arm64 | PASS — environment captured; local Docker stack is older than candidate pins; no proof run | `03_COMPATIBILITY/evidence/env-docker-compose-2026-12-15.txt` | 2026-12-15 |
| E-ARCH01-01 | ARCH-01 rev 1 | `mmdc -i <diagram>.mmd -o <diagram>.svg` for five v1 diagrams | Local macOS, Mermaid CLI 11.9.0 | PASS — five SVG/PNG files generated; later archived after review | `02_ARCHITECTURE/diagrams/archive-v1/` | 2026-12-15 |
| E-ARCH01-02 | ARCH-01 rev 2 | `mmdc -i <diagram>.mmd -o <diagram>.png -w 2200 -b '#FFFFFF' -s 2` and `.svg` for nine diagrams | Local macOS, Mermaid CLI 11.9.0 | PASS — nine SVG/PNG pairs generated; human readability review still pending | `02_ARCHITECTURE/diagrams/` | 2026-12-15 |
| E-ARCH01-03 | ARCH-01 rev 3 | Visual review of nine rendered diagrams + source/guide number comparison; re-render diagram 03 | Local macOS, Mermaid CLI 11.9.0 | PASS WITH NOTES — 9/9 reviewed; 03 and 07 tall; guide steps corrected; human approval pending | `02_ARCHITECTURE/DIAGRAM_REVIEW.md` | 2026-12-15 |

## Not run

| Claim | Status |
|---|---|
| Application build | `NOT_RUN` |
| Application tests | `NOT_RUN` |
| Real dataset load | `NOT_RUN` — dataset not selected |
| Cloud terraform plan/apply | `NOT_RUN` |
| Cloud smoke test | `NOT_RUN` |
| Cloud destruction / residual check | `NOT_RUN` |
