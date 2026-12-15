# Work Progress

- Workspace: 2.0.0-draft
- Application implementation: NOT_STARTED
- Architecture: APPROVED (human approval recorded 2026-12-15; ADR-0001…0021 ACCEPTED)
- Compatibility: IN_PROGRESS (COMP-01 / Prompt 02 started)
- Local build: NOT_RUN
- Automated tests: NOT_RUN
- Cloud deployment: NOT_APPROVED / NOT_RUN
- Teardown: NOT_RUN

## Current work package

`COMP-01` — Compatibility research and proof (Prompt 02).

Status: `IN_PROGRESS`. ARCH-01 was human-approved on 2026-12-15 and all 21 ADRs are `ACCEPTED`;
74 decisions are `ACCEPTED` and 2 are intentionally `DEFERRED`. No cloud deployment is authorized.

## What was completed in this turn (2026-12-15, COMP-01 proof turn 2)

1. Proof turn 2 on verified Temurin 21/Gradle 9.9.4/Docker Phase A path:
   - AWS SDK BOM 2.61.0 classes resolve/compile in minimal Spring Boot 4.2.0 proof; Gradle test passed.
   - Testcontainers core 2.0.5 started a real `postgres:18.7` container; Gradle test passed.
   - Flyway OSS 13.14.0 migrated PostgreSQL 18.7; `flyway_schema_history` success=t and proof table created.
   - Keycloak 26.8.2 started in dev mode; OIDC discovery and JWKS (2 RSA keys) verified; container removed.
   - MinIO legacy image `minio/minio:RELEASE.2025-10-15T17-29-55Z` pull denied/not found; recorded as blocked/source-only AGPLv3 requiring architecture decision.
2. Promoted evidenced rows (aws-sdk-java-v2, testcontainers, flyway, keycloak) to LOCALLY_VERIFIED; kept cloud behavior, module alignment, MinIO and other rows CANDIDATE/PARTIAL/BLOCKED. Evidence saved; no cloud resources; no application service code.

## What was completed in this turn (2026-12-15, COMP-01 proof turn 1)

1. Selected Eclipse Temurin 21.0.13.1+2 LTS aarch64 macOS archive, verified SHA-256 against Adoptium API, ran java/javac and used it for all proofs.
2. Downloaded Gradle 9.9.4 bin.zip (SHA-256 verified) and Maven 3.10.3 (SHA-512 verified); created minimal proof modules under `03_COMPATIBILITY/proofs/` (no application service code).
3. Passed minimal Spring Boot 4.2.0 + Java 21 + Gradle 9.9.4 wrapper context test (BUILD SUCCESSFUL; test XML saved) and Maven 3.10.3 validate on Java 21.
4. Decided to accept older local Docker stack for Phase A (Desktop 4.45.0 / Engine 28.3.3 / Compose v2.39.2 / Buildx v0.27.0); ran real Compose up/health/psql/down with `postgres:18.7` and verified PostgreSQL server 18.7 with empty residual containers/volumes/networks. Candidate Docker pins remain CANDIDATE.
5. Promoted only evidenced rows to LOCALLY_VERIFIED (Java/Temurin 21, Spring Boot 4.2.0, Gradle 9.9.4, Maven 3.10.3, Docker Phase A accepted stack, PostgreSQL 18.7/image); left unproven rows CANDIDATE/PARTIAL/BLOCKED. Updated matrix, tools-versions, evidence, COMPATIBILITY_CHECKS, README, course notes, EVIDENCE_INDEX and CHANGELOG. No cloud resource/deploy or application service code created.

## What was completed in this turn (2026-12-15, Part 03 single-source consolidation)

1. Documented the distinction: `PART_03/lectures/` is the single learner instruction source for the 18 blueprint units; `03_COMPATIBILITY/` is the single research/version/evidence source; `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` is the single course-facing compatibility summary.
2. Removed duplicate `PART_03/compatibility-appendix/` files after verifying their useful details are in the canonical Part 03 lectures (L03-02..09), `COMPATIBILITY_CHECKS.md` and `03_COMPATIBILITY/RESEARCH_*.md`; updated all active references.
3. Added `08_COURSE_CONTENT/PART_03/SINGLE_SOURCE_OF_TRUTH.md` and updated INSTRUCTOR_MANUAL, RESOURCE_MAP/README and COMPATIBILITY_CHECKS links.
4. No lecture IDs changed; 18 blueprint Part 03 lectures remain L03-01..L03-18. No application code, cloud resource or test was created.

## What was completed in this turn (2026-12-15, final frontend/CI research family)

1. Researched Node 24.24.0 LTS (npm 11.21.3), Vite 8.4.3, React/React DOM 19.3.1, TypeScript 7.0.2, @vitejs/plugin-react 6.3.1, Vitest 5.1.2 and GitHub Actions checkout v7.0.1/setup-node v7.2.0/setup-java v6.3.0/upload-artifact v7.0.2 from official sources accessed 2026-12-15; recorded engine/browser/licensing/runner constraints and ubuntu-latest mutability.
2. Added 11 candidate rows to COMPATIBILITY_MATRIX.csv (86 data rows) and `frontend_ci` family to tools-versions.yaml; captured environment/release metadata E-COMP01-11.
3. Updated L03-06 Node.js lecture with pinned Node/npm and Vite/TypeScript verification guidance; added compatibility appendix `PART_03/compatibility-appendix/frontend-ci-compatibility.md`.
4. No npm install, frontend code, workflow file, GitHub Actions run, cloud resource, application code or application test was created. All planned research families are now complete; proof/unblock turns remain.

## What was completed in this turn (2026-12-15, Azure/GCP comparison tools family)

1. Researched Azure CLI 2.94.1 (MIT) and gcloud CLI 595.0.0 plus Terraform AzureRM 5.16.0/Google 8.12.0 comparison context from official sources accessed 2026-12-15; recorded Azure/GCP service mapping differences (comparison-only, no deployment).
2. Added 4 candidate rows to COMPATIBILITY_MATRIX.csv (75 data rows) and `azure_gcp_tools` to tools-versions.yaml; captured environment/release metadata E-COMP01-10.
3. Updated blueprint Part 03 L03-09 with Azure CLI/gcloud install/verify steps and added compatibility appendix `PART_03/compatibility-appendix/azure-gcp-tools-compatibility.md`.
4. No Azure/GCP login, subscription/project, provider init/plan, cloud resource, application code or application test was created. Azure/GCP remain comparison-only in this run; implementation follows after local+AWSS vertical slice with approval and separate Terraform roots/state.

## What was completed in this turn (2026-12-15, HashiCorp ecosystem family)

1. Researched Consul 2.1.1, Vault 2.2.2, Packer 1.16.3, Boundary 0.21.3 and Nomad 2.1.1 from official release/install/Docker/license sources accessed 2026-12-15; recorded BSL-1.1 source-available licensing context (not open source), OS/architecture/Docker tag candidates, deployment/dev-mode constraints and verification commands.
2. Added 10 candidate rows to COMPATIBILITY_MATRIX.csv (71 data rows) and `hashicorp_ecosystem` family to tools-versions.yaml; captured environment/release metadata E-COMP01-09.
3. Updated blueprint Part 03 L03-09 with exact HashiCorp CLI install commands/versions and created a detailed compatibility appendix `PART_03/compatibility-appendix/L03-06-hashicorp-ecosystem-compatibility.md`; L03-06 remains the blueprint Node.js installation lecture.
4. Updated COMPATIBILITY_CHECKS.md; no local HashiCorp service, dev root token, image pull, cloud login/resource, application code or application test was created.

## What was completed in this turn (2026-12-15, Part 02 blueprint coverage fix)

1. Re-verified Part 02 against the DOCX blueprint and Addendum v1.1. Found gaps: threat model/PII classification/retention/auditability/tenant boundaries were not covered in sufficient detail, and required practical deliverable artifacts were not mapped to exact files/commands.
2. Updated L02-13 to cover event contracts plus threat model table, data classification/PII rules, retention, auditability and single-tenant boundary.
3. Updated L02-11 with explicit command/query separation, API composition limits and eventual-consistency read-model explanation.
4. Added `PART_02/DELIVERABLE_CHECKLIST.md` mapping context map, responsibility matrix, event catalogue, API interaction diagram and boundary ADR to exact architecture files and inspection commands; updated L02-14, PART_BRIEF, RESOURCE_MAP, catalogue, traceability/lessons index/title.
5. No application code, runtime test or cloud resource was created.

## What was completed in this turn (2026-12-15, Part 03 full 18-lecture rebuild)

1. Verified the PDF text using a local Python PDF extractor; Part 03 text matches the DOCX and requires 18 lecture units covering workstation installation and verification across macOS/Windows/Linux.
2. Archived prior concise compatibility lectures L03-01..L03-05 as `PART_03/compatibility-appendix/`; they no longer replace blueprint installation units.
3. Authored all 18 Part 03 lecture Markdown files with OS-specific install commands, verification steps, exact file/config changes, complete commands (including complete bash/PowerShell preflight scripts in L03-12), spoken narration, on-screen/terminal/code actions, expected outputs, checkpoints, troubleshooting, security/cost, evidence, exercise, answer and transition.
4. Updated Part 03 brief, instructor manual, resource map, lecture index, catalogue, content traceability, lessons index and COMPATIBILITY_CHECKS links.
5. No application code, local service start, cloud resource or application test was created. All lectures remain DRAFT — NOT RECORDING-READY until real OS output/evidence is recorded.

## What was completed in this turn (2026-12-15, observability stack family)

1. Researched OpenTelemetry Java agent 2.34.0, OTel BOM 1.69.0, Spring Boot starter 2.34.0, Collector contrib 0.167.0, Prometheus 3.17.0, Grafana 13.4.0, Tempo 3.1.2, Elasticsearch/Kibana/Logstash 9.6.0 from official sources accessed 2026-12-15.
2. Recorded Java 21/Spring Boot 4.2 instrumentation rule (agent OR starter, no duplicate spans), OTLP signal map, Docker image tags, OpenTelemetry/Prometheus Apache-2.0, Grafana/Tempo AGPLv3, Elastic component-specific licensing and ELK memory constraints.
3. Added 10 candidate rows to COMPATIBILITY_MATRIX.csv (61 data rows) and `observability_stack` family to tools-versions.yaml; captured environment/release metadata E-COMP01-08.
4. Created detailed course lecture `08_COURSE_CONTENT/PART_03/lectures/L03-05-observability-stack-compatibility.md` and linked Part 03 index/resource map/catalogue/traceability/lessons index/COMPATIBILITY_CHECKS.
5. No observability service, container, cloud backend, application code or application test was created.

## What was completed in this turn (2026-12-15, data/Testcontainers/Keycloak family)

1. Researched PostgreSQL 18.7, PostgreSQL JDBC 42.7.15, Flyway 13.14.0, Testcontainers 2.0.5 (with PostgreSQL module metadata 1.21.4 alignment risk), MinIO legacy/source (source-only community, AGPLv3), Keycloak 26.8.2 and Docker image constraints from official sources accessed 2026-12-15.
2. Added 9 candidate rows to COMPATIBILITY_MATRIX.csv (51 data rows) and `data_testcontainers_keycloak` family to tools-versions.yaml; captured environment/release metadata E-COMP01-07.
3. Created detailed course lecture `08_COURSE_CONTENT/PART_03/lectures/L03-04-data-testcontainers-keycloak-compatibility.md` and linked Part 03 index/resource map/catalogue/traceability/lessons index/COMPATIBILITY_CHECKS.
4. No local service container, database, migration, MinIO bucket, Keycloak realm, cloud resource, application code or application test was created.

## What was completed in this turn (2026-12-15, Kafka/Confluent/Flink family)

1. Researched Apache Kafka 4.4.0/kafka-clients 4.4.0, Spring Kafka 4.2.0, Confluent Platform 8.4.1/Schema Registry, Flink 2.3.1, flink-connector-kafka 5.1.0-2.3 and Debezium 3.7.1.Final from official sources accessed 2026-12-15.
2. Recorded critical runtime constraints: app services Java 21 vs Flink Java 17 recommended (Java 21 experimental); Debezium 3.7.1 built/tested with Kafka Connect 4.3.1 vs Kafka 4.4.0 risk; Schema Registry JSON Schema/BACKWARD_TRANSITIVE; Confluent component-specific licensing; Confluent Cloud Basic limitations.
3. Added 9 candidate rows to COMPATIBILITY_MATRIX.csv (42 data rows) and `kafka_confluent_flink` to tools-versions.yaml; captured environment/release metadata E-COMP01-06.
4. Created detailed course lecture `08_COURSE_CONTENT/PART_03/lectures/L03-03-kafka-confluent-flink-compatibility.md` and linked Part 03 index/resource map/catalogue/traceability/lessons index/COMPATIBILITY_CHECKS.
5. No local Kafka/Confluent/Flink run, cloud cluster, application code or application test was created.

## What was completed in this turn (2026-12-15, AWS SDK Java v2/services family)

1. Researched AWS SDK for Java v2 BOM 2.61.0 and core AWS service constraints from official sources accessed 2026-12-15; recorded Java 21 LTS as primary runtime because AWS SDK full support lists Java 8/11/17/21; Java 25 remains upgrade lab.
2. Researched Spring Cloud AWS official compatibility table: stable 4.2.2 targets Spring Boot 4.0.x; 4.3.x aligned with Spring Boot 4.2.x is prerelease at access date; decision NOT_SELECTED for v1, direct SDK adapters remain.
3. Added 6 candidate rows to COMPATIBILITY_MATRIX.csv (33 data rows) and `aws_sdk_services` to tools-versions.yaml; captured local environment evidence E-COMP01-05.
4. Updated Java primary candidate from 25 to 21 across tools/matrix/research/COMPATIBILITY_CHECKS and L03-01 workstation pilot (installs Temurin 21); Java 25 is upgrade lab only.
5. Created detailed course lecture `08_COURSE_CONTENT/PART_03/lectures/L03-02-aws-sdk-java-compatibility.md` with full instructor sections and linked it in Part 03 index/resource map/catalogue/traceability/lessons index.
6. No application code, cloud call, cloud resource or application test was created.

## What was completed in this turn (2026-12-15, Part 02 lecture gap fixed)

1. Investigated the missing Part 02: Part 03 L03-01 pilot was authored early while Part 02 IDs remained reserved.
2. Authored 14 Part 02 lecture Markdown files (L02-01 to L02-14) with the same full instructor section standard, spoken narration, on-screen/terminal/code actions, expected outputs, checkpoints, troubleshooting, security/cost, test evidence, exercise, answer key and transition.
3. Added Part 02 brief, instructor manual, resource map and index; updated catalogue, traceability, lessons index and course README.
4. Part 02 status is DRAFT — NOT RECORDING-READY; no application code, cloud resource or application test was created.

## What was completed in this turn (2026-12-15, COMP-01 CDK/CloudFormation/Maven + L03-01 review)

1. Reviewed L03-01 instructor pilot for macOS Apple Silicon and Windows 11; added exact Homebrew
   install/PATH lines, version-tolerant Git expectations, JDK recovery checks, IntelliJ wording
   note, Docker Desktop app version capture and pilot review notes. Still PILOT — AGENT REVIEWED;
   not recorded on clean OS.
2. Researched AWS CDK v2, CloudFormation and Maven from official sources accessed 2026-12-15:
   Node 24.24.0 LTS, TypeScript 7.0.2, aws-cdk 2.1150.0, aws-cdk-lib 2.279.0, Maven 3.10.3;
   CloudFormation bootstrap/quota constraints; licensing and prerequisites recorded.
3. Added 6 candidate rows to COMPATIBILITY_MATRIX.csv (27 data rows total) and appended the
   `cdk_cloudformation_maven` family to tools-versions.yaml.
4. Local environment: Node v24.7.0, npm 11.5.1, Maven 3.9.10, Java 25.0.2, cdk not installed; no
   synth/unit-test/Maven proof. Proof BLOCKED.
5. Updated course-readable COMPATIBILITY_CHECKS.md with the fourth family.
6. No application code, cloud resource, CDK bootstrap/deploy or application test was created.

## What was completed in this turn (2026-12-15, instructor pilot L03-01)

1. Added Part 03 pilot lecture `08_COURSE_CONTENT/PART_03/lectures/L03-01-workstation-first-setup.md`
   with exact macOS Apple Silicon and Windows 11 installation steps, URLs, click paths, commands,
   expected outputs, checkpoints, troubleshooting, security/cost notes, exercise and answer key.
2. Added `PART_03` brief, instructor manual, resource map and lecture index (L03-01 authored;
   L03-02 to L03-18 reserved).
3. Updated stable lecture catalogue, legacy/content traceability, lessons index and compatibility
   baseline links for L03-01.
4. Marked the lesson **PILOT — RECORDING DRAFT**, not recording-ready: the workspace has not run it
   on a clean macOS or Windows machine; actual version outputs and evidence are required.

## What was completed in this turn (2026-12-15, COMP-01 Terraform/OpenTofu/providers family)

1. Researched Terraform, OpenTofu and AWS/AzureRM/Google providers from official sources accessed
   2026-12-15: Terraform 1.17.3, OpenTofu v1.13.11, AWS provider 6.75.0, AzureRM 5.16.0, Google
   provider 8.12.0; recorded OS/architecture targets, BSL-1.1 vs MPL-2.0 licensing, provider
   constraints and verification commands in `03_COMPATIBILITY/RESEARCH_terraform_providers.md`.
2. Added 8 candidate rows to `COMPATIBILITY_MATRIX.csv` (22 data rows total) and appended the
   `terraform_opentofu_providers` family to `tools-versions.yaml`.
3. Captured local environment: Terraform 1.17.2 darwin_arm64; OpenTofu not installed; no provider
   init/validate/plan proof run. Proof remains BLOCKED.
4. Updated the course-readable `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` with the third family.
5. No application code, cloud resource, Terraform apply or application test was created.

## What was completed in this turn (2026-12-15, compatibility checks in course Markdown)

1. Added `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`: what every family must record, the two
   families researched so far, current candidate versions, blockers, the REPO-01 gate and the
   remaining families.
2. Linked the compatibility baseline from Part 01 Lecture L01-10 (sections, steps, references,
   commands, on-screen/terminal actions and exercise answer) and from the course and compatibility
   READMEs.
3. No application code, cloud resource or application test was created.

## What was completed in this turn (2026-12-15, COMP-01 Docker/Compose family)

1. Researched Docker Engine, Docker Desktop, Docker Compose and Buildx from official Docker
   sources on 2026-12-15; recorded candidates (Engine 29.10.2, Desktop 4.102.0, Compose v5.8.1,
   Buildx v0.39.1), OS prerequisites for macOS/Windows/Linux, licensing and constraints in
   `03_COMPATIBILITY/RESEARCH_docker_compose.md`.
2. Added 7 candidate rows to `COMPATIBILITY_MATRIX.csv` (14 total rows) and appended the
   `docker_container_compose` family to `tools-versions.yaml`.
3. Captured local environment honestly: Docker Desktop 4.45.0, Engine 28.3.3, Compose
   v2.39.2-desktop.1, Buildx v0.27.0-desktop.1 on macOS 27.2.1 arm64; all older than candidate
   pins. No upgrade or proof run; Docker/Compose proof remains BLOCKED.
4. Kept Java proof blockers visible (Gradle 9.9.4, Maven 3.10.3, OpenJDK distribution choice).
5. No application code, cloud resource or application test was created.

## What was completed in this turn (2026-12-15, human approval + COMP-01 start)

1. Recorded human approval in `DECISION_LOG.md` section 6; all previously PROPOSED decisions are
   `ACCEPTED` (74), two remain `DEFERRED` (D-058, D-061); all 21 ADRs are `ACCEPTED`.
2. Updated ARCH-01 status to `APPROVED`; authorized COMP-01 (Prompt 02).
3. Started COMP-01 compatibility research with the first technology family: Java, Spring Boot,
   Gradle and Maven build toolchain. Official sources and access dates recorded in
   `03_COMPATIBILITY/`; versions remain `CANDIDATE` until a local build proof runs.
4. No application code, cloud resource or application test was created in this turn.

## What was completed in revision 4 (2026-12-15, blueprint alignment)

1. Audited the workspace against `README_START_HERE.md`, the blueprint DOCX/Markdown sources and
   Addendum v1.1 (PDFs were not directly readable; equivalent sources used).
2. Restored the isolated AWS CDK track as a later required blueprint track (Part 10 / Prompt 07);
   Terraform still owns all platform resources. ADR-0010 and D-041/D-043/D-072 updated.
3. Added HashiCorp ecosystem coverage: `HASHICORP_ECOSYSTEM.md`, ADR-0021 and D-076 (Vault,
   Packer, Consul, Boundary, Nomad comparison-only; staged and Terraform-owned).
4. Added canonical course artefacts: `00_GOVERNANCE/COURSE_MANIFEST.md`, full 734-row
   `COURSE_LECTURE_CATALOGUE.csv`, `LEGACY_304_TRACEABILITY.csv` (all 304 rows), `GLOSSARY.md`,
   `lessons/index.yaml` for Part 01.
5. Added `BLUEPRINT_ALIGNMENT_AUDIT.md` with gap/fix table, addendum-vs-README conflict resolution,
   teaching-method check and honest remaining limitations.
6. Added "Where the analogy is not exact" and glossary links to all 14 Part 01 lectures.
7. Decision register is 76 decisions: 74 PROPOSED, 0 OPEN, 2 DEFERRED, 0 ACCEPTED; review
   recommendations 52 ACCEPT, 22 AMEND, 2 DEFER, 0 REJECT.

## What was completed in revision 3 (2026-12-15)

1. Reviewed all nine diagrams for clipping, overlap, contrast and numbered-flow accuracy; fixed
   the shared-platform row label in diagram 03 and two guide numbering mismatches (AWS steps 5-11,
   invoice steps 1-15). See `02_ARCHITECTURE/DIAGRAM_REVIEW.md`.
2. Reviewed all 75 decisions then added D-076 in revision 4; current register is 76 decisions
   with 52 ACCEPT, 22 AMEND, 2 DEFER, 0 REJECT review recommendations. All remain PROPOSED; human
   verdicts and approval record are blank.
3. Resolved the 19 OPEN items into PROPOSED recommendations in `OPEN_DECISIONS_RESOLUTION.md` and
   updated the decision register to 74 PROPOSED, 0 OPEN, 2 DEFERRED, 0 ACCEPTED.
4. Applied the main amendments:
   - local complete demo first; AWS account setup requested only after the local exit gate;
   - Open Food Facts selected (ODbL database; images CC BY-SA with attribution/share-alike);
   - Consul/Flink/Confluent/ELK staged in separate time-boxed labs;
   - ELK local containers + Elastic Cloud in AWS; OpenSearch only if labelled as not ELK;
   - Consul mesh is an advanced lab;
   - Confluent Basic first managed lab, Standard later, Cluster Linking later;
   - Stripe test-mode sandbox, no custom domain initially, GitHub Actions CI, SLOs and retention
     approved as initial proposals;
   - Terraform owns all platform resources; isolated CDK lab restored as a later required blueprint track.
5. Updated ADR-0006, ADR-0007, ADR-0010, ADR-0018, ADR-0019, PLATFORM_COMPONENTS,
   INFRASTRUCTURE_AND_CLOUD_MAPPING, LOCAL_FIRST_AND_CLOUD_DEMO, OBSERVABILITY_AND_RESILIENCE,
   SECURITY_AND_INGRESS, REAL_DATA_AND_TEST_STRATEGY and DECISION_LOG to match the amendments.
6. Created `08_COURSE_CONTENT/PART_01/` with 14 lecture Markdown files, PART_BRIEF, INSTRUCTOR_MANUAL,
   RESOURCE_MAP, LECTURE_INDEX.csv and 14 rows in CONTENT_TRACEABILITY.csv. Every lecture separates
   spoken narration, on-screen action, terminal action, code action, expected output,
   pause/checkpoint, troubleshooting and transition. All are DRAFT — NOT RECORDING-READY.
7. Official sources checked 2026-12-15 for the dataset licence and Confluent Basic tier; cloud
   capabilities remain unverified.

## What was completed in this revision (2026-12-15, revision 2)

The user review rejected the first diagram set (clipped text, overlapping arrows, poor contrast,
no numbered flow, no reading guide), noted missing platform components and asked for plain-English
decision stories, real-data testing, AWS Terraform deployment design and a course lesson template.

1. Added `PLATFORM_COMPONENTS.md` covering HashiCorp Consul, Apache Flink, Confluent Cloud data
   streaming, ELK, OpenTelemetry tracing/spans and the Terraform ownership map.
2. Added ADR-0015 (Consul), ADR-0016 (Flink), ADR-0017 (Confluent), ADR-0018 (ELK + tracing),
   ADR-0019 (real data/evidence) and ADR-0020 (diagram/decision-story standard).
3. Added `DECISION_STORIES.md` with 15 plain-English analogies, the decision, trade-offs and a
   class question per story.
4. Rebuilt the diagram set as nine focused, numbered, high-contrast diagrams with frontmatter
   titles and accessibility descriptions. Archived the five v1 diagrams under
   `diagrams/archive-v1/`.
5. Added `DIAGRAM_GUIDE.md` explaining every diagram step by step, including what each diagram
   omits and the decision it supports.
6. Added `REAL_DATA_AND_TEST_STRATEGY.md`: real services, licensed real-world dataset, synthetic
   identities and provider sandbox payments as labelled safety exceptions, and staged AWS labs.
7. Added `08_COURSE_CONTENT/PART_TEMPLATE/DESIGN_DECISION_LESSON_TEMPLATE.md` and a worked
   checkout example for Instructables-style course content.
8. Updated `SERVICE_BOUNDARIES.md`, `DATA_OWNERSHIP.md`, `API_AND_EVENT_INVENTORY.md`,
   `LOCAL_FIRST_AND_CLOUD_DEMO.md`, `OBSERVABILITY_AND_RESILIENCE.md` and
   `INFRASTRUCTURE_AND_CLOUD_MAPPING.md` so Flink, Consul, ELK and Terraform ownership are
   consistent across documents.
9. Updated `DECISION_LOG.md` to 75 decisions (54 PROPOSED, 19 OPEN, 2 DEFERRED, 0 ACCEPTED).

## Original ARCH-01 package (revision 1)

1. Business capabilities, actors and journeys J1-J10 — `SYSTEM_CONTEXT_AND_JOURNEYS.md`.
2. Bounded contexts and eight justified service boundaries, plus explicit non-services —
   `SERVICE_BOUNDARIES.md`, ADR-0001.
3. Data ownership, engine choices, migration ownership, retention and backup —
   `DATA_OWNERSHIP.md`, ADR-0002.
4. Synchronous API inventory and asynchronous event catalogue with envelope, topics and consumer
   groups — `API_AND_EVENT_INVENTORY.md`, ADR-0003, ADR-0004.
5. Edge ingress, identity, authorization, PCI boundary and threat model —
   `SECURITY_AND_INGRESS.md`, ADR-0005, ADR-0006.
6. Kafka/Confluent local-vs-managed strategy — ADR-0007.
7. Invoice and object-storage workflow — ADR-0008.
8. Observability, resilience and operations — `OBSERVABILITY_AND_RESILIENCE.md`, ADR-0009.
9. Terraform vs CDK ownership — `INFRASTRUCTURE_AND_CLOUD_MAPPING.md`, ADR-0010.
10. AWS primary track and Azure/GCP candidate mapping — `INFRASTRUCTURE_AND_CLOUD_MAPPING.md`,
    ADR-0011.
11. PQC scope, crypto-agility and capability verification checklist —
    `PQC_AND_CRYPTO_AGILITY.md`, ADR-0012.
12. Local-first and disposable cloud demo — `LOCAL_FIRST_AND_CLOUD_DEMO.md`, ADR-0013.
13. Build/repository topology — ADR-0014.
14. Decision register — `DECISION_LOG.md`.
15. Five v1 Mermaid diagrams — archived after review rejection.

## Decisions completed (proposed, not approved)

The full recommendation set is in `02_ARCHITECTURE/DECISION_LOG.md`. The major ones:

- Eight services with one writer per aggregate; no cart/pricing/search/shipping/identity service.
- DynamoDB for catalogue; PostgreSQL for transactional services, audit, notification and
  analytics read models.
- Synchronous calls only for checkout steps and invoice order-reference validation; events for all
  side effects.
- Orchestrated checkout saga with compensation.
- Transactional outbox, at-least-once delivery, idempotent consumers, DLQ and replay.
- OIDC identity, scoped JWT authorization, no card data and no PCI claim.
- Full and minimal ingress profiles; minimal is allowed only for a cost-constrained demo.
- Local Kafka for development; Confluent Cloud for time-boxed managed labs.
- Consul for discovery, health, non-secret config and intentions; ALB remains north-south.
- Flink writes analytics read models; `analytics-service` is read-only.
- ELK for logs; OTel traces to Tempo/Jaeger or X-Ray; metrics to Prometheus/CloudWatch.
- Presigned invoice upload with quarantine and validation.
- OpenTelemetry telemetry, explicit resilience patterns and SLO targets (targets not measured).
- Terraform owns every platform cloud resource; isolated CDK lab is a later required blueprint track.
- Portable contracts, provider-native infrastructure, independent state per cloud.
- PQC scope with per-leg evidence labels and capability verification gates.
- Local-first development with a disposable, budgeted cloud demo.
- Real services and a licensed real-world dataset for integration/E2E/cloud evidence.
- Numbered, high-contrast diagrams with a companion reading guide and decision stories.

## Decisions resolved as proposals (awaiting human approval)

All 19 previously OPEN items now have proposed resolutions in
`02_ARCHITECTURE/OPEN_DECISIONS_RESOLUTION.md`; 73 decisions are PROPOSED and 2 remain DEFERRED.

1. Delivery: complete local demo first; AWS account setup requested only after local exit gate.
2. AWS when reached: dedicated training account, proposed `us-east-1`, USD 150/month cap with
   50/80/100% alerts and expiry tags.
3. Dataset: Open Food Facts (ODbL database; images CC BY-SA with attribution and share-alike).
4. Labs: Consul, Flink, Confluent and ELK run in separate time-boxed labs; local full profile
   includes them.
5. ELK: local containers and Elastic Cloud in AWS; OpenSearch only if labelled as not ELK.
6. Consul mesh: advanced lab; discovery, KV and intentions are core.
7. Confluent: Basic cluster for first managed lab; Standard later; Cluster Linking later; not in
   first minimal demo.
8. Payment: Stripe test-mode sandbox with hosted card entry.
9. Domain: no custom domain initially; generated AWS DNS; Route 53/ACM later.
10. CI: GitHub Actions with manual environment approval.
11. SLOs and retention: approved as initial proposals; measure before claiming achieved.
12. Client: minimal React + Vite + TypeScript SPA as static client.
13. Identity: Cognito for AWS; Keycloak local.
14. Azure/GCP: comparison-only in this run.
15. Local stack: Traefik, MinIO, one PostgreSQL container with eight databases/roles, ELK opt-in.
16. Malware scanner: extension point only in v1.
17. Catalogue outbox: DynamoDB Streams with idempotent consumer.
18. CDK lab: isolated later required blueprint track; Terraform owns all platform resources.
19. PQC cloud capabilities remain NOT_VERIFIED until COMP-01 evidence.
20. Dataset licence, image attribution and Manifest are recorded in the resolution document and
    must be verified with a checksum in COMP-01.

These remain PROPOSED until the human verdict and approval record are filled.

## Verification status

| Item | Status |
|---|---|
| Workspace files read | Verified 2026-12-15 |
| Blueprint read | Extracted from DOCX; 1,500 lines read |
| Version snapshot verified | NO — all versions are blueprint claims |
| Cloud capabilities verified | NO — all cloud capability claims are unverified |
| Mermaid diagrams rendered | YES — nine diagrams rendered to SVG/PNG on 2026-12-15 |
| Diagram agent readability review | YES — `DIAGRAM_REVIEW.md`; human approval still pending |
| Part 01 lecture Markdown files | YES — 14 files, DRAFT — NOT RECORDING-READY |
| Diagram/template human approval | NO |
| Build executed | NO |
| Tests executed | NO |
| Real dataset selected | PROPOSED — Open Food Facts; licence sources checked 2026-12-15; manifest pending COMP-01 |
| Cloud deployed | NO |
| Cloud destroyed | NO |

## Commands actually executed

Revision 2:

```text
mmdc -i 02_ARCHITECTURE/diagrams/<diagram>.mmd -o 02_ARCHITECTURE/diagrams/<diagram>.png -w 2200 -b '#FFFFFF' -s 2
mmdc -i 02_ARCHITECTURE/diagrams/<diagram>.mmd -o 02_ARCHITECTURE/diagrams/<diagram>.svg -b '#FFFFFF'
python3 <inline script>  # inspect/edit Mermaid source for layout corrections
git status --short
git log --oneline -3
find 02_ARCHITECTURE -maxdepth 2 -type f | sort
```

Revision 1:

```text
textutil -convert txt -stdout 01_COURSE_BLUEPRINT/Enterprise_Multi_Cloud_Ecommerce_Course_Master_Blueprint.docx > /tmp/blueprint.txt
wc -l /tmp/blueprint.txt
find . -maxdepth 3 -not -path '*/.git/*' -not -name '.DS_Store' | sort
git status --short
git log --oneline -5
cat <workspace scaffold files>
grep -c '^| D-' 02_ARCHITECTURE/DECISION_LOG.md
```

No build, test, scan, deploy or teardown command was run. No cloud credential was used. No old
application source was opened. No application code was written.

## Next action

1. **COMP-01 is still NOT complete.** Next proof turn 3: resolve MinIO local object-store architecture decision (legacy image unavailable/source-only AGPLv3), Keycloak custom realm/token flow, observability stack local proof, Terraform/OpenTofu/providers, CDK/Node/Actions, Kafka/Confluent/Flink, HashiCorp dev/CLI, Azure/GCP comparison, frontend npm/CI, and AWS service behavior only when account/region approved. No new research families; no cloud calls/resources without explicit approval.
2. Before REPO-01, unblock the Java build proof: choose the OpenJDK distribution, install/use Gradle
   9.9.4 wrapper with checksum, and run a minimal Spring Boot 4.2.0 / Java 25 proof build; promote
   those rows from `CANDIDATE` only after real output is saved.
3. Do not start REPO-01 or application code until COMP-01 compatibility gates pass; no cloud
   deployment is authorized. AWS account setup remains deferred until the local exit gate.
4. Follow `09_PROMPTS/PROMPT_INDEX.md` sequentially after COMP-01: Prompt 03 repository bootstrap,
   then Prompts 04-12. Part 02 lecture scripts may be authored in a separate bounded turn using
   reserved IDs `L02-01…L02-14`.

## Turn log

| Date | Work package | Result | Files changed | Evidence | Next package |
|---|---|---|---|---|---|
| 2026-12-15 | Workspace reset | Fresh workspace created; no app code generated | Workspace v2.0 | ZIP manifest | WP-00 |
| 2026-12-15 | ARCH-01 rev 1 | Proposal package written; no code, no deploy, no app tests | `02_ARCHITECTURE/` | `E-ARCH01-01` diagram render | User review |
| 2026-12-15 | ARCH-01 rev 2 | Platform components, stories, guide, real-data policy, lesson template, nine rebuilt diagrams; no code, no deploy, no app tests | `02_ARCHITECTURE/`, `08_COURSE_CONTENT/PART_TEMPLATE/`, governance | `E-ARCH01-02` diagram render | User review |
| 2026-12-15 | ARCH-01 rev 3 | Decision review, open resolutions, diagram review, Part 01 14 lecture scripts; no code, no deploy, no app tests | `02_ARCHITECTURE/`, `00_GOVERNANCE/`, `08_COURSE_CONTENT/PART_01/`, `07_TEST_EVIDENCE/` | `E-ARCH01-03` diagram review | Blueprint alignment audit |
| 2026-12-15 | ARCH-01 rev 4 | Blueprint alignment: CDK restored, HashiCorp ecosystem, 734 lecture catalogue, 304 legacy map, glossary, canonical manifest; no code, no deploy, no app tests | `02_ARCHITECTURE/`, `00_GOVERNANCE/`, `08_COURSE_CONTENT/` | None executable (document audit) | Human approval |
| 2026-12-15 | ARCH-01 approved / COMP-01 start | Human approval recorded; ADRs ACCEPTED; compatibility research started with Java/Spring Boot/Gradle | `02_ARCHITECTURE/`, `00_GOVERNANCE/`, `03_COMPATIBILITY/`, `tools-versions.yaml` | `E-COMP01-01` environment capture (not version verification) | Docker/Compose family |
| 2026-12-15 | COMP-01 Docker/Compose | Official Docker research; 7 candidate rows; local env capture; proof BLOCKED | `03_COMPATIBILITY/`, `tools-versions.yaml`, `00_GOVERNANCE/`, `07_TEST_EVIDENCE/` | `E-COMP01-02` environment capture (not version verification) | Compatibility checks in course Markdown |
| 2026-12-15 | COMP-01 course compatibility page | Added `COMPATIBILITY_CHECKS.md` and linked it from Part 01 L01-10 | `08_COURSE_CONTENT/`, `03_COMPATIBILITY/README.md` | None executable (documentation) | Terraform/providers family |
| 2026-12-15 | COMP-01 Terraform/providers | Official Terraform/OpenTofu/provider research; 8 candidate rows; local Terraform 1.17.2, tofu missing; proof BLOCKED | `03_COMPATIBILITY/`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, `00_GOVERNANCE/`, `07_TEST_EVIDENCE/` | `E-COMP01-03` environment capture (not version verification) | Instructor pilot L03-01 |
| 2026-12-15 | Instructor pilot L03-01 | Authored first click-by-click Mac/Windows workstation setup lesson and Part 03 scaffold; no code, no cloud | `08_COURSE_CONTENT/PART_03/`, `COURSE_LECTURE_CATALOGUE.csv`, `CONTENT_TRACEABILITY.csv`, `lessons/index.yaml` | None executable (pilot draft) | Pilot review / COMP-01 CDK family |
| 2026-12-15 | COMP-01 CDK/CloudFormation/Maven | Official CDK/Node/TypeScript/CloudFormation/Maven research; 6 candidate rows; L03-01 pilot clarity fixes; proof BLOCKED | `03_COMPATIBILITY/`, `tools-versions.yaml`, `08_COURSE_CONTENT/PART_03/lectures/L03-01...`, `00_GOVERNANCE/`, `07_TEST_EVIDENCE/` | `E-COMP01-04` environment capture (not version verification) | Part 02 lecture gap fix |
| 2026-12-15 | Part 02 lecture gap fix | Authored L02-01..L02-14 domain-design lectures and Part 02 scaffold; sequential flow now Part 01 -> Part 02 -> Part 03 L03-01; no code/cloud | `08_COURSE_CONTENT/PART_02/`, catalogue, traceability, lessons index, README | None executable (draft scripts) | AWS SDK/services family |
| 2026-12-15 | COMP-01 AWS SDK/services | Official SDK BOM/Spring Cloud AWS/service research; 6 rows; Java primary amended to 21; L03-02 lecture authored; proof BLOCKED | `03_COMPATIBILITY/`, `tools-versions.yaml`, `08_COURSE_CONTENT/PART_03/lectures/L03-02...`, `L03-01...`, `00_GOVERNANCE/`, `07_TEST_EVIDENCE/` | `E-COMP01-05` environment/release capture (not verification) | Kafka/Confluent/Flink family |
| 2026-12-15 | COMP-01 Kafka/Confluent/Flink | Official Kafka/Spring Kafka/Confluent/Flink/Debezium research; 9 rows; L03-03 lecture authored; proof BLOCKED | `03_COMPATIBILITY/`, `tools-versions.yaml`, `08_COURSE_CONTENT/PART_03/lectures/L03-03...`, `00_GOVERNANCE/`, `07_TEST_EVIDENCE/` | `E-COMP01-06` environment/release capture (not verification) | Data/Testcontainers/Keycloak family |
| 2026-12-15 | COMP-01 data/Testcontainers/Keycloak | Official PostgreSQL/JDBC/Flyway/Testcontainers/MinIO/Keycloak research; 9 rows; L03-04 lecture authored; proof BLOCKED | `03_COMPATIBILITY/`, `tools-versions.yaml`, `08_COURSE_CONTENT/PART_03/lectures/L03-04...`, `00_GOVERNANCE/`, `07_TEST_EVIDENCE/` | `E-COMP01-07` environment/release capture (not verification) | Observability family |
| 2026-12-15 | COMP-01 observability stack | Official OTel/Prometheus/Grafana/Tempo/ELK research; 10 rows; L03-05 lecture authored; proof BLOCKED | `03_COMPATIBILITY/`, `tools-versions.yaml`, `08_COURSE_CONTENT/PART_03/lectures/L03-05...`, `00_GOVERNANCE/`, `07_TEST_EVIDENCE/` | `E-COMP01-08` environment/release capture (not verification) | HashiCorp family |
| 2026-12-15 | COMP-01 HashiCorp ecosystem | Official Consul/Vault/Packer/Boundary/Nomad research; 10 rows; L03-09 + appendix authored; proof BLOCKED | `03_COMPATIBILITY/`, `tools-versions.yaml`, `08_COURSE_CONTENT/PART_03/`, `00_GOVERNANCE/`, `07_TEST_EVIDENCE/` | `E-COMP01-09` environment/release capture (not verification) | Azure/GCP family |
| 2026-12-15 | COMP-01 Azure/GCP tools | Official Azure CLI/gcloud/Terraform provider mapping research; 4 rows; L03-09 + appendix; comparison-only proof BLOCKED | `03_COMPATIBILITY/`, `tools-versions.yaml`, `08_COURSE_CONTENT/PART_03/`, `00_GOVERNANCE/`, `07_TEST_EVIDENCE/` | `E-COMP01-10` environment/release capture (not verification) | Frontend/CI family |
| 2026-12-15 | COMP-01 frontend/CI | Official Node/Vite/React/TS/Vitest/GitHub Actions research; 11 rows; L03-06 + appendix; proof BLOCKED | `03_COMPATIBILITY/`, `tools-versions.yaml`, `08_COURSE_CONTENT/PART_03/`, `00_GOVERNANCE/`, `07_TEST_EVIDENCE/` | `E-COMP01-11` environment/release capture (not verification) | Proof/unblock turns |
| 2026-12-15 | COMP-01 proof turn 1 | Temurin 21/Gradle 9.9.4/Spring Boot 4.2.0/Maven 3.10.3 proof passed; Docker Phase A accepted + Compose postgres:18.7 proof passed; cloud not used | `03_COMPATIBILITY/proofs/`, `03_COMPATIBILITY/evidence/`, matrix/tools, course notes, governance | `E-COMP01-12`, `E-COMP01-13` real local proofs | Proof turn 2 |
| 2026-12-15 | COMP-01 proof turn 2 | Flyway/Postgres, Testcontainers core, AWS SDK resolution, Keycloak OIDC/JWKS proofs passed; MinIO image blocked; no cloud | `03_COMPATIBILITY/proofs/`, `03_COMPATIBILITY/evidence/`, matrix/tools, COMPATIBILITY_CHECKS, governance | `E-COMP01-14`..`E-COMP01-17` | Proof turn 3 |
