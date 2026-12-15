# L03-04 — PostgreSQL, Flyway, Testcontainers, MinIO and Keycloak Compatibility Check

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Course blueprint allocation: Part 03, lecture L03-04 of 18
- Prerequisites: L03-01, L03-02 and L03-03 checkpoints passed
- Code implemented by this lecture: **NONE** — compatibility check only
- Source of truth: `03_COMPATIBILITY/RESEARCH_data_testcontainers_keycloak.md`, `COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`

## Purpose

By the end of this lecture, a learner can explain the candidate versions for PostgreSQL 18.7, PostgreSQL JDBC 42.7.15, Flyway 13.14.0, Testcontainers 2.0.5, MinIO and Keycloak 26.8.2; why PostgreSQL 18 is chosen over 19 for Flyway compatibility; why Testcontainers module versions must be aligned; why MinIO is a licence/distribution risk; and why no database, object store or identity server is started until Docker proof is complete.

## Prerequisite check

1. L03-01 passed: Git, JDK 21, IntelliJ, Docker/Docker Compose checks.
2. L03-02 passed: AWS SDK compatibility and Java 21 primary understood.
3. L03-03 passed: Kafka/Confluent/Flink compatibility understood.
4. Learner can open `03_COMPATIBILITY/RESEARCH_data_testcontainers_keycloak.md` and `tools-versions.yaml`.
5. No running PostgreSQL, Flyway, MinIO or Keycloak is required for this check.

## Story

A restaurant has a stockroom database, a recipe book that changes the stockroom layout safely, a test kitchen that creates and throws away copies, a locked filing cabinet for documents and an ID desk that checks who may enter. Each must match the others before service starts.

## Where the analogy is not exact

PostgreSQL is a database server, Flyway is a Java migration tool, Testcontainers is a JUnit testing library that creates Docker containers, MinIO is an S3-compatible object store, and Keycloak is an OIDC identity server. The story explains roles; exact constraints are in the official sources and matrix.

## Technical mapping

| Concept | Real component | Candidate |
|---|---|---|
| Relational database | PostgreSQL | `18.7` |
| JDBC driver | `org.postgresql:postgresql` | `42.7.15` |
| Schema migrations | Flyway `flyway-core` + `flyway-database-postgresql` | `13.14.0` |
| Real-container integration tests | Testcontainers | `2.0.5` core; PostgreSQL module metadata `1.21.4` (alignment risk) |
| S3-compatible document store | MinIO | legacy/source `RELEASE.2025-10-15T17-29-55Z` |
| Local OIDC identity provider | Keycloak | `26.8.2` (`quay.io/keycloak/keycloak:26.8.2`) |
| Database image | `postgres:18.7` candidate tag | verify official tag/digest |
| Document store licence | MinIO AGPLv3 | must be reviewed before distribution |

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- **PostgreSQL** — open-source relational database.
- **JDBC** — Java database connectivity driver.
- **Flyway** — versioned database migration tool; forward migrations and schema history table.
- **Testcontainers** — Java library that starts real Docker containers for tests.
- **MinIO** — S3-compatible object storage; community edition is source-only and AGPLv3.
- **Keycloak** — OIDC/OAuth2 identity provider.
- **OIDC discovery / JWKS** — endpoint and public keys used to validate JWT tokens.

## Architecture explanation

PostgreSQL is the transactional store for order, inventory, payment, invoice, audit, notification and analytics services. Flyway owns schema migrations per service database; PostgreSQL 18.7 is the primary candidate because Flyway's official PostgreSQL reference lists verified versions 9.2 and 18, while PostgreSQL 19.0 is newer but not yet listed. PostgreSQL JDBC 42.7.15 is the current driver. Testcontainers provides real PostgreSQL containers for integration tests, but Testcontainers core metadata shows 2.0.5 while the PostgreSQL module metadata shows 1.21.4; the exact BOM/module alignment must be proven before use. MinIO is selected for local S3-compatible invoice storage with presigned URLs and bucket notifications, but MinIO community edition is now **source-only**, the latest release is a legacy binary, and the licence is **AGPLv3**; distribution and image/digest availability require explicit licence review and proof. Keycloak 26.8.2 is the local OIDC provider; its official container uses OpenJDK 21, and the app services validate JWTs via Spring Security OAuth2 resource server. No database, container, role, bucket or realm is created in this lecture.

## Exact implementation steps

1. Confirm local JDK 21 and Docker CLI state:

   ```bash
   java -version
   docker --version
   docker compose version
   ```

2. Open `03_COMPATIBILITY/RESEARCH_data_testcontainers_keycloak.md` and read the Java/Spring Boot notes and Docker constraints.
3. Locate the data/identity rows in the matrix:

   ```bash
   grep -nE "postgresql|flyway|testcontainers|minio|keycloak" 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
   ```

4. Read the `data_testcontainers_keycloak` section in `tools-versions.yaml`.
5. Write the Flyway rule in notes: **PostgreSQL 18.7 primary; Flyway 13.14.0; verify official migration proof**.
6. Write the MinIO rule: **source-only community, AGPLv3, legacy image/tag must be verified or build from source**.
7. Stop before starting containers, running Flyway, creating a MinIO bucket or starting Keycloak.

## Full code references

- `03_COMPATIBILITY/RESEARCH_data_testcontainers_keycloak.md` (exists)
- `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv` (exists)
- `tools-versions.yaml` (exists)
- `03_COMPATIBILITY/evidence/env-data-testcontainers-keycloak-2026-12-15.txt` (exists)
- `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` (exists)
- Application code, migrations, compose files and Keycloak realm: `NOT CREATED`

## Updated new file tree and file structure

```text
03_COMPATIBILITY/
  RESEARCH_data_testcontainers_keycloak.md
  COMPATIBILITY_MATRIX.csv
  evidence/env-data-testcontainers-keycloak-2026-12-15.txt
tools-versions.yaml
08_COURSE_CONTENT/PART_03/lectures/L03-04-data-testcontainers-keycloak-compatibility.md
```

## Complete commands

```bash
java -version
docker --version
docker compose version
grep -nE "postgresql|flyway|testcontainers|minio|keycloak" 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
grep -n -A 75 "data_testcontainers_keycloak:" tools-versions.yaml
cat 03_COMPATIBILITY/RESEARCH_data_testcontainers_keycloak.md
```

## Spoken narration

In this lecture we check the database, migration, test-container and identity pieces before starting any local service. PostgreSQL 18.7 is our primary candidate because Flyway's official reference verifies PostgreSQL 18, while PostgreSQL 19 is newer and not yet verified by Flyway. Flyway 13.14.0 is the migration tool and PostgreSQL JDBC 42.7.15 is the current driver. Testcontainers lets our tests start real PostgreSQL containers, but the core and PostgreSQL module versions currently show a mismatch between 2.0.5 and 1.21.4, so we record that as a proof risk. MinIO is now distributed as source code for the community edition under AGPLv3, so we must verify the legacy image or source build and licence before packaging the course. Keycloak 26.8.2 is our local OIDC provider and its official container uses OpenJDK 21. Nothing starts in this lecture; we only check and record the constraints.

## On-screen action

- Show the PostgreSQL/Flyway verified-version note.
- Show Testcontainers core vs PostgreSQL module mismatch.
- Show MinIO source-only/AGPLv3 warning.
- Show Keycloak 26.8.2 container tag and Java 21 runtime note.

## Terminal action

- Run `java -version`, `docker --version`, `docker compose version` only.
- Run grep on matrix/YAML.
- Do not run `docker run`, `psql` against a new server, `flyway`, `mc` or Keycloak commands.

## Code action

No application code, Flyway migration, Docker Compose file, MinIO bucket policy or Keycloak realm is created. Those belong to later implementation/lab Parts after Docker and build proofs pass.

## Expected output

`java -version` reports 21.x; Docker CLI reports the local stack version (older than candidate pins); matrix rows for PostgreSQL, Flyway, Testcontainers, MinIO and Keycloak show `CANDIDATE`; YAML proof is `BLOCKED`.

## Pause / checkpoint

1. Why is PostgreSQL 18.7 chosen over 19.0?
2. Which two Flyway modules must match version 13.14.0?
3. What Testcontainers version-alignment risk was found?
4. What is the MinIO licensing/distribution risk?
5. What is Keycloak's container Java runtime, and what does OIDC discovery/JWKS prove?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Local `psql` is 17.10 | This is only an older client; do not claim PostgreSQL 18.7 is verified. Use a pinned 18.7 container later after Docker proof. |
| Flyway fails on PostgreSQL 19 | Flyway official verified list includes 18, not 19; stay on 18.7 or wait for official support/proof. |
| Testcontainers modules resolve to different versions | Inspect Testcontainers BOM/coordinates; do not mix core 2.0.5 and postgres module 1.21.4 blindly. |
| MinIO image pull/licence unclear | Community edition is source-only and AGPLv3; verify legacy image/source build and legal obligations; if unavailable, record an ADR alternative. |
| Keycloak admin console exposed on all interfaces | Bind localhost only for dev; use synthetic realm and non-default admin credentials; never expose to public internet. |
| Tempted to run Docker Compose now | Docker/Compose proof is still blocked; record the environment and wait for approval/proof. |

## Security and cost implications

- No local service or cloud resource is started; no cost is incurred in this lecture.
- MinIO AGPLv3 obligations require licence review; do not redistribute binaries without compliance.
- Keycloak development mode (`start-dev`) is not production; bind localhost, synthetic users only, no real PII.
- PostgreSQL/Keycloak credentials are secrets; never commit to Git or show on screen.
- No AWS RDS/S3/Cognito or other cloud resources are created.

## Test evidence

No executable proof was run. `E-COMP01-07` records only environment/release metadata. Proof remains `BLOCKED` until Docker/Compose proof, Gradle build proof, PostgreSQL/Flyway migration, Testcontainers run, MinIO image/licence/presigned test and Keycloak OIDC test are completed and saved.

## Exercise

Write the PostgreSQL/Flyway version decision, the Testcontainers version risk and the MinIO licence/distribution risk in your own words.

## Answer key

PostgreSQL 18.7 is selected because Flyway's official verified version list includes 18, not 19. Flyway 13.14.0 needs matching `flyway-core` and `flyway-database-postgresql`. Testcontainers core is 2.0.5 while PostgreSQL module metadata shows 1.21.4, so BOM/coordinate alignment must be proven. MinIO community edition is source-only under AGPLv3 and legacy binaries are unmaintained; verify image/source build and legal compliance or choose a documented alternative.

## Transition

L03-05 checks OpenTelemetry, Prometheus, Grafana, Tempo and ELK compatibility. Later Part 03 units install and verify the Gradle wrapper, Terraform, Node.js, AWS CLI, Confluent CLI and the preflight script. Do not start PostgreSQL, MinIO or Keycloak containers until the Docker Compose proof and this family proof are approved.
