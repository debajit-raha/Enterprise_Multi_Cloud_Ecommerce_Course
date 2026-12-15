# Compatibility Research — PostgreSQL, Flyway, Testcontainers, MinIO and Keycloak

- Family: PostgreSQL, Flyway, Testcontainers, MinIO and Keycloak
- Research date: 2026-12-15
- Status: CANDIDATE — no local data/identity proof yet
- Follows: Prompt 02 (one named technology family at a time)

## Official sources checked (accessed 2026-12-15)

| Source | URL | What it establishes |
|---|---|---|
| PostgreSQL versioning policy | https://www.postgresql.org/support/versioning/ | Current major 19.0 (released 2026-11-19) and 18.7 supported |
| PostgreSQL downloads/docs | https://www.postgresql.org/docs/ | Supported releases and official documentation |
| Flyway PostgreSQL database docs | https://documentation.red-gate.com/flyway/reference/database-driver-reference/postgresql-database | Verified versions listed as 9.2 and 18; PostgreSQL JDBC driver `org.postgresql:postgresql` |
| Flyway Maven metadata | https://repo1.maven.org/maven2/org/flywaydb/flyway-core/maven-metadata.xml | Current release 13.14.0 (updated 2026-12-10) |
| Flyway PostgreSQL module metadata | https://repo1.maven.org/maven2/org/flywaydb/flyway-database-postgresql/maven-metadata.xml | Current release 13.14.0 |
| Testcontainers Java repo/docs | https://java.testcontainers.org/ | Java library for throwaway real services in Docker containers |
| Testcontainers Maven metadata | https://repo1.maven.org/maven2/org/testcontainers/testcontainers/maven-metadata.xml | Core release 2.0.5; PostgreSQL module metadata shows 1.21.4 — alignment risk to verify |
| MinIO source/license README | https://github.com/minio/minio | Community edition is source-only; AGPLv3; legacy binary releases at `dl.min.io`; presigned URLs and bucket notification docs |
| MinIO bucket notifications | https://docs.min.io/aistor/administration/bucket-notifications/ | Supported S3 event notifications; queue-full/delivery semantics must be verified |
| Keycloak downloads | https://www.keycloak.org/downloads | Current release 26.8.2 |
| Keycloak Docker quickstart | https://www.keycloak.org/getting-started/getting-started-docker | Container command/tag `quay.io/keycloak/keycloak:26.8.2` and `start-dev` |
| Keycloak release notes | https://www.keycloak.org/docs/latest/release_notes/index.html | Container uses OpenJDK 21; Java 25 support added in 26.6+ server, container remains OpenJDK 21 for FIPS |

## Candidate selection and rationale

| Component | Candidate | Why | Status |
|---|---|---|---|
| PostgreSQL | `18.7` | Flyway official verified versions list includes PostgreSQL 18, not 19; 18.7 is supported; PostgreSQL 19.0 is newest but needs Flyway compatibility proof before adoption | CANDIDATE |
| PostgreSQL JDBC driver | `42.7.15` | Current Maven release observed 2026-12-14 | CANDIDATE |
| Flyway | `13.14.0` (`flyway-core` + `flyway-database-postgresql`) | Current Maven releases; verified PostgreSQL 18; Apache-2.0 core | CANDIDATE |
| Testcontainers | `2.0.5` core (PostgreSQL module mismatch 1.21.4 observed) | Current core release; MIT; requires a working Docker daemon; exact module/BOM alignment needs proof | CANDIDATE / version alignment risk |
| MinIO | `RELEASE.2025-10-15T17-29-55Z` legacy image/source | Latest GitHub release observed; community edition now **source-only**; AGPLv3; presigned URLs and bucket notifications documented | CANDIDATE / distribution risk |
| MinIO image | `minio/minio:RELEASE.2025-10-15T17-29-55Z` (legacy tag) or build from source | Verify image availability/tag/digest and AGPLv3 compliance before use; do not assume Docker Hub image remains supported | CANDIDATE / BLOCKED proof |
| Keycloak | `26.8.2` | Current release (2026-11-05); official container `quay.io/keycloak/keycloak:26.8.2`; container runtime OpenJDK 21; Apache-2.0 | CANDIDATE |
| PostgreSQL image | `postgres:18.7` (candidate tag) | Matches PostgreSQL 18.7; verify official image tag and digest on Docker Hub before use | CANDIDATE |

## Java 21 / Spring Boot 4.2 compatibility notes

1. **PostgreSQL 18.7** is compatible with Java via JDBC driver `42.7.15`; PostgreSQL itself is not a Java runtime.
2. **Flyway 13.14.0** is a Java library used by Spring Boot; verify Spring Boot 4.2.0 dependency management/version resolution and run a migration proof against PostgreSQL 18.7. Flyway official PostgreSQL verified list includes 9.2 and 18, not 19 — keep PostgreSQL 18.7 primary.
3. **Testcontainers 2.0.5** is a Java test library; verify Java 21 and Spring Boot 4.2 test integration. Core metadata 2.0.5 vs `org.testcontainers:postgresql` metadata 1.21.4 is a version-alignment risk: do not mix modules blindly; inspect Testcontainers BOM/artifact naming and prove resolution.
4. **Keycloak 26.8.2** server runs in its own container on OpenJDK 21; application services use Spring Security OAuth2 resource server with OIDC/JWT, not Keycloak adapters. Verify issuer/JWKS, client credentials/scopes and token validation against Keycloak 26.8.2.
5. **MinIO** is not Java-sensitive; use S3 SDK Java v2 client and presigned URL support. Java SDK adapter compatibility is already recorded in AWS SDK family.

## Docker image/tag and local runtime constraints

- **Docker local stack is older (Desktop 4.45.0 / Engine 28.3.3 / Compose v2.39.2)** than candidate pins (Desktop 4.102.0 / Engine 29.10.2 / Compose v5.8.1); no Docker Compose proof has run. All local service image tests are therefore blocked.
- Pin image tags/digests in compose/config; never use `latest` in reproducible files.
- PostgreSQL image candidate `postgres:18.7` — verify official tag/digest exists; run on localhost only.
- Keycloak image candidate `quay.io/keycloak/keycloak:26.8.2` — official quickstart uses `start-dev` for development only; do not expose admin console publicly; use synthetic realm.
- MinIO community distribution is now source-only; latest GitHub release is a legacy binary. Verify whether the legacy `minio/minio:RELEASE.2025-10-15T17-29-55Z` image is available/pullable; if not, build from source or propose a documented alternative with AGPLv3 review. Do not claim MinIO Docker setup is verified.
- MinIO AGPLv3 obligations require validation for any distribution or modified service; educational local use still needs licence review before course packaging.
- Testcontainers requires a working Docker daemon and image pulls; Testcontainers Ryuk/reaper container behaviour must be verified; no testcontainers run in COMP-01.

## Service-specific verification requirements

### PostgreSQL 18.7
- Create synthetic database/user role; verify UTF-8, timezone UTC, connection from localhost.
- Run Flyway migration on PostgreSQL 18.7 and verify schema history table.
- Verify transaction isolation, unique constraints, row locks and backup/restore in later lab.

### Flyway 13.14.0
- Use `flyway-core` + `flyway-database-postgresql` same version 13.14.0.
- Prove forward migration, idempotent baseline, failure rollback/repair policy; no destructive `clean` in shared environments.
- Verify Spring Boot 4.2.0 integration.

### Testcontainers 2.0.5
- Verify core and PostgreSQL module versions resolve cleanly from Gradle; if Testcontainers 2.x module coordinates/config differ, record migration notes.
- Run one real PostgreSQL container test; save logs and image digest.
- No fake database in integration tests.

### MinIO
- Verify presigned PUT/GET expiry, pending/accepted/quarantine buckets, object notification delivery to local queue/Kafka, and lifecycle expiration.
- Verify AGPLv3 compliance and distribution model before publishing course downloads.
- If legacy image unavailable, mark blocked and evaluate an alternative S3-compatible local store with an ADR.

### Keycloak
- Start `quay.io/keycloak/keycloak:26.8.2` in development mode on localhost only; create synthetic realm/client/user.
- Verify OIDC discovery/JWKS, authorization code + client credentials flows as required, scopes/roles, token expiry and clock skew.
- Do not use default admin credentials in any shared or recorded environment.

## Licensing summary

| Component | License observed | Course note |
|---|---|---|
| PostgreSQL | PostgreSQL License (permissive) | Verify official COPYRIGHT/LICENSE for distribution |
| Flyway core/community | Apache-2.0 (GitHub repository) | Some Redgate Flyway editions/plugins are commercial; use community/core only and verify features |
| Testcontainers | MIT | Java test library |
| MinIO | GNU AGPLv3 | Strong copyleft/network-use obligations; validate before distribution; source-only community distribution |
| Keycloak | Apache-2.0 | Identity server |

## Verification plan (not yet run)

1. Unblock Docker/Compose proof first; install candidate versions or document a temporary accepted older stack.
2. Run PostgreSQL 18.7 locally with synthetic role/database; save version output and connection test.
3. Run Flyway 13.14.0 migration proof via Gradle/Java 21; save schema history output.
4. Run one Testcontainers 2.0.5 PostgreSQL test; save container logs/digest.
5. Verify MinIO source/image path, licence approval, presigned upload and bucket notification delivery.
6. Run Keycloak 26.8.2 container from official quickstart on localhost; verify OIDC discovery/JWKS and synthetic realm.
7. Promote rows from `CANDIDATE` only after actual command output is saved.

## Blockers

- No Flyway CLI, MinIO or Keycloak installed locally; local psql is PostgreSQL 17.10 (older than candidate 18.7).
- Docker local stack is older than candidate pins and no Compose proof exists; Testcontainers/MinIO/Keycloak/PostgreSQL image tests are blocked.
- No Gradle 9.9.4/Maven 3.10.3 build proof; Java 21 primary proof pending.
- Flyway/Testcontainers module version alignment risk; verify BOM/coordinates.
- MinIO community source-only/AGPLv3 distribution and legacy image availability risk; explicit decision/ADR needed if a different local object store is chosen.
- No Keycloak realm/OIDC proof; no cloud/account/RDS/ElastiCache or AWS resources created.
- All prior blockers remain: Java, Docker, Terraform, CDK/Maven, AWS SDK/services, Kafka/Confluent/Flink and lecture draft status.
