# Changelog

## 2.0.0-draft — 2026-12-15
- Replaced legacy-modernization workflow with a fresh-from-zero application workflow.
- Removed old application ZIPs, extracted source snapshots and legacy audit artifacts from the new workspace.
- Consolidated the prompt set into a sequential 12-prompt workflow with a continuation template.
- Added explicit environment lifecycle and residual-cost requirements.
- Added a fresh application repository scaffold, infrastructure ownership rules and course-content template.
- Retained the course blueprint as the course-scope source.
- No application service code, cloud resources or test evidence are claimed as implemented.

## ARCH-01 — 2026-12-15

- Added the ARCH-01 proposal package under `02_ARCHITECTURE/`:
  - system context, actors and journeys;
  - service boundaries and bounded contexts;
  - data ownership and migration ownership;
  - API and event inventory;
  - security, ingress and identity;
  - observability and resilience;
  - infrastructure ownership and multi-cloud mapping;
  - PQC scope and crypto-agility;
  - local-first and disposable cloud demo;
  - decision log (66 decisions: 45 PROPOSED, 19 OPEN, 2 DEFERRED, 0 ACCEPTED);
  - ADR-0001 … ADR-0014;
  - five Mermaid diagrams with rendered SVG/PNG outputs.
- Updated `WORK_PROGRESS.md`, `WORK_PACKAGE_BOARD.csv`, `EVIDENCE_INDEX.md` and
  `ARCHITECTURE_BASELINE_PROPOSAL.md`.
- No application code was written. No build, test, scan, deployment or teardown was run.
- No version or cloud capability claim was verified in this change. All such claims remain
  `VERIFY-IN-COMP-01`.

## ARCH-01 revision 2 — 2026-12-15

- Added platform components: HashiCorp Consul (discovery, KV, intentions, optional mesh),
  Apache Flink (analytics projections), Confluent Cloud (managed Kafka/Schema Registry/connectors),
  ELK (logs), OpenTelemetry tracing/spans and Terraform ownership map in `PLATFORM_COMPONENTS.md`.
- Added ADR-0015 … ADR-0020.
- Added `DECISION_STORIES.md` with plain-English analogies, trade-offs and class questions.
- Rebuilt diagrams as nine focused Mermaid diagrams with titles, numbered flows, high-contrast
  palette and accessibility descriptions. Archived the five v1 diagrams.
- Added `DIAGRAM_GUIDE.md` with numbered reading instructions and omissions for every diagram.
- Added `REAL_DATA_AND_TEST_STRATEGY.md` and ADR-0019: real services, licensed real-world dataset,
  labelled synthetic-identity and sandbox-payment exceptions, staged AWS labs.
- Added Instructables-ready `DESIGN_DECISION_LESSON_TEMPLATE.md` and a worked checkout example.
- Updated service boundaries, data ownership, API/event consumer groups, observability, local
  profiles and infrastructure mapping for Flink, Consul, ELK and tracing.
- Decision log now has 75 decisions: 54 PROPOSED, 19 OPEN, 2 DEFERRED, 0 ACCEPTED.
- No application code, cloud deployment, build or application test was performed. Cloud
  capabilities and dataset licences remain unverified.

## ARCH-01 revision 3 — 2026-12-15

- Reviewed all nine diagrams and recorded per-diagram verdicts in `DIAGRAM_REVIEW.md`; fixed guide
  numbering for AWS deployment and invoice flows and labelled shared-platform row 9.
- Reviewed all 75 decisions; added a review recommendation and reason to every row. All decisions
  remain PROPOSED; human verdicts and approval record are blank.
- Resolved the 19 OPEN items into PROPOSED recommendations in `OPEN_DECISIONS_RESOLUTION.md`
  (local-complete first, AWS account later; Open Food Facts; staged labs; Elastic Cloud; Consul
  mesh advanced; Confluent Basic first; Stripe sandbox; no custom domain initially; GitHub Actions;
  SLOs/retention as proposals; CDK dropped from this run).
- Amended ADR-0006, ADR-0007, ADR-0010, ADR-0018, ADR-0019 and affected architecture documents.
- Added `08_COURSE_CONTENT/PART_01/` with 14 lecture Markdown files, brief, instructor manual,
  resource map and lecture index; added 14 rows to `CONTENT_TRACEABILITY.csv`. Lectures are DRAFT —
  NOT RECORDING-READY.
- Sources checked on 2026-12-15: Open Food Facts terms/data pages and Confluent cluster-types page.
- No application code, cloud resource, build or application test was created.

## ARCH-01 revision 4 — 2026-12-15

- Added blueprint alignment audit (`BLUEPRINT_ALIGNMENT_AUDIT.md`).
- Restored isolated AWS CDK v2 track as a later required blueprint Part 10 track; Terraform remains sole owner of platform resources.
- Added HashiCorp ecosystem coverage (Vault, Packer, Consul, Boundary, Nomad comparison-only) via `HASHICORP_ECOSYSTEM.md` and ADR-0021; added D-076.
- Added canonical course artifacts: `COURSE_MANIFEST.md`, 734-row stable lecture catalogue, 304-lesson legacy preservation map, glossary, Part 01 lessons index.yaml.
- Added "Where the analogy is not exact" and glossary links to all 14 Part 01 lectures.
- Decision register: 76 decisions (74 PROPOSED, 0 OPEN, 2 DEFERRED, 0 ACCEPTED); review recommendations 52 ACCEPT, 22 AMEND, 2 DEFER, 0 REJECT.
- No application code, cloud deployment or application test was run. PDFs were not directly readable; DOCX/Markdown equivalents were used.

## ARCH-01 approval / COMP-01 start — 2026-12-15

- Human owner approved all architecture decisions; DECISION_LOG approval record filled.
- 74 decisions ACCEPTED, 2 DEFERRED (D-058, D-061); 21 ADRs ACCEPTED; ARCH-01 APPROVED.
- COMP-01 (Prompt 02 compatibility research) started; Java/Spring Boot/Gradle family researched from official sources.
- No application code, cloud deployment or application test was created.

## COMP-01 Docker/Compose family — 2026-12-15

- Added `03_COMPATIBILITY/RESEARCH_docker_compose.md` with official Docker sources accessed 2026-12-15.
- Added candidates: Docker Engine 29.10.2, Docker Desktop 4.102.0, Docker Compose v5.8.1, Buildx v0.39.1; OS prerequisites and licensing recorded.
- Added 7 candidate rows to `COMPATIBILITY_MATRIX.csv` and family entry to `tools-versions.yaml`.
- Captured local environment evidence (`E-COMP01-02`): Desktop 4.45.0, Engine 28.3.3, Compose v2.39.2-desktop.1, Buildx v0.27.0-desktop.1; older than candidates; proof BLOCKED.
- No application code, cloud resource or application test was created.

## COMP-01 course compatibility checks — 2026-12-15

- Added `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` with initial checks, candidates, blockers, REPO-01 gate and remaining families.
- Linked the course compatibility baseline from Part 01 Lecture L01-10 and READMEs.
- No application code, cloud resource or application test was created.

## COMP-01 Terraform/OpenTofu/providers family — 2026-12-15

- Added `03_COMPATIBILITY/RESEARCH_terraform_providers.md` with official sources accessed 2026-12-15.
- Added candidates: Terraform 1.17.3, OpenTofu v1.13.11 (comparison-only), AWS provider 6.75.0, AzureRM 5.16.0, Google provider 8.12.0; OS/arch targets, BSL-1.1 vs MPL-2.0 licensing and provider constraints recorded.
- Added 8 candidate rows to `COMPATIBILITY_MATRIX.csv` (22 data rows total) and family entry to `tools-versions.yaml`.
- Captured local environment evidence (`E-COMP01-03`): Terraform 1.17.2 darwin_arm64, OpenTofu missing; proof BLOCKED.
- Updated `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`.
- No application code, cloud resource, Terraform apply or application test was created.

## Instructor pilot L03-01 — 2026-12-15

- Added `08_COURSE_CONTENT/PART_03/lectures/L03-01-workstation-first-setup.md`: click-by-click macOS Apple Silicon and Windows 11 setup for Git, Eclipse Temurin JDK 25, IntelliJ IDEA Community, Docker Desktop and Docker Compose, with narration, screen/terminal/code actions, expected outputs, checkpoints, troubleshooting, cost/security and exercise.
- Added Part 03 brief, instructor manual, resource map and 18-row lecture index (L03-01 authored, L03-02..18 reserved).
- Updated lecture catalogue, traceability, lessons index and compatibility baseline links.
- Status PILOT — RECORDING DRAFT; not recording-ready until instructor records actual outputs and reviews.
- No application code, cloud resource or application test was created.

## COMP-01 CDK/CloudFormation/Maven family + L03-01 review — 2026-12-15

- Reviewed L03-01 pilot and applied clarity fixes for macOS/Windows (Homebrew commands, version-tolerant Git expectations, JDK recovery, IntelliJ note, Docker app version capture, pilot review notes).
- Added `03_COMPATIBILITY/RESEARCH_cdk_cloudformation_maven.md` with official sources accessed 2026-12-15.
- Candidates: Node 24.24.0 LTS, TypeScript 7.0.2, aws-cdk 2.1150.0, aws-cdk-lib 2.279.0, Maven 3.10.3; CloudFormation bootstrap/quota constraints and licensing recorded.
- Added 6 candidate rows to COMPATIBILITY_MATRIX.csv (27 data rows) and family entry to tools-versions.yaml.
- Local evidence E-COMP01-04: Node v24.7.0, npm 11.5.1, Maven 3.9.10, Java 25.0.2, cdk missing; proof BLOCKED.
- Updated course COMPATIBILITY_CHECKS.md.
- No application code, cloud resource, CDK bootstrap/deploy or application test was created.

## Part 02 lecture series authored — 2026-12-15

- Authored 14 Part 02 domain-design lectures (L02-01..L02-14) with full instructor sections and narration/action separation.
- Added Part 02 brief, instructor manual, resource map and lecture index.
- Fixed the sequential gap caused by authoring Part 03 L03-01 before Part 02; catalogue and traceability now show Part 01 -> Part 02 authored -> Part 03 L03-01 pilot.
- No application code, cloud resource or application test was created.

## COMP-01 AWS SDK Java v2/services family — 2026-12-15

- Added `03_COMPATIBILITY/RESEARCH_aws_sdk_services.md` with official sources accessed 2026-12-15.
- Candidates: AWS SDK Java v2 BOM 2.61.0; Java 21 LTS primary (Java 25 upgrade lab); Spring Cloud AWS NOT_SELECTED (stable 4.2.2 targets Boot 4.0.x; 4.3.x for Boot 4.2 is prerelease); DynamoDB/S3/SQS/SNS constraints.
- Added 6 candidate rows to COMPATIBILITY_MATRIX.csv (33 data rows) and family entry to tools-versions.yaml; evidence E-COMP01-05.
- Amended Java primary candidate to 21 LTS across tools/matrix/research/COMPATIBILITY_CHECKS and L03-01 (installs Temurin 21).
- Added detailed lecture `08_COURSE_CONTENT/PART_03/lectures/L03-02-aws-sdk-java-compatibility.md` and updated Part 03 index/resource map/catalogue/traceability/lessons index.
- No application code, cloud call, cloud resource or application test was created.

## COMP-01 Kafka/Confluent/Flink family — 2026-12-15

- Added `03_COMPATIBILITY/RESEARCH_kafka_confluent_flink.md` with official sources accessed 2026-12-15.
- Candidates: Kafka 4.4.0, kafka-clients 4.4.0, Spring Kafka 4.2.0, Confluent Platform 8.4.1/Schema Registry, Flink 2.3.1 on Java 17, flink-connector-kafka 5.1.0-2.3, Debezium 3.7.1.Final.
- Recorded Flink Java 17 vs app Java 21, Debezium 3.7.1/Kafka Connect 4.3.1 vs Kafka 4.4.0 risk, Schema Registry compatibility and Confluent licensing constraints.
- Added 9 candidate rows to COMPATIBILITY_MATRIX.csv (42 data rows) and family entry to tools-versions.yaml; evidence E-COMP01-06.
- Added detailed lecture `08_COURSE_CONTENT/PART_03/lectures/L03-03-kafka-confluent-flink-compatibility.md` and updated Part 03 index/resource map/catalogue/traceability/lessons index/COMPATIBILITY_CHECKS.
- No Kafka/Confluent/Flink run, cloud resource, application code or application test was created.

## COMP-01 data/Testcontainers/Keycloak family — 2026-12-15

- Added `03_COMPATIBILITY/RESEARCH_data_testcontainers_keycloak.md` with official sources accessed 2026-12-15.
- Candidates: PostgreSQL 18.7 (Flyway verified 18, not 19), PostgreSQL JDBC 42.7.15, Flyway 13.14.0, Testcontainers 2.0.5 (PostgreSQL module 1.21.4 alignment risk), MinIO legacy/source AGPLv3 source-only, Keycloak 26.8.2; Docker image/tag constraints recorded.
- Added 9 candidate rows to COMPATIBILITY_MATRIX.csv (51 data rows) and family entry to tools-versions.yaml; evidence E-COMP01-07.
- Added detailed lecture `08_COURSE_CONTENT/PART_03/lectures/L03-04-data-testcontainers-keycloak-compatibility.md` and updated Part 03 index/resource map/catalogue/traceability/lessons index/COMPATIBILITY_CHECKS.
- No local service run, cloud resource, application code or application test was created.

## COMP-01 observability stack family — 2026-12-15

- Added `03_COMPATIBILITY/RESEARCH_observability_stack.md` with official sources accessed 2026-12-15.
- Candidates: OTel Java agent 2.34.0, OTel BOM 1.69.0, Spring Boot starter 2.34.0, Collector contrib 0.167.0, Prometheus 3.17.0, Grafana 13.4.0, Tempo 3.1.2, Elasticsearch/Kibana/Logstash 9.6.0; Java 21/Boot 4.2 instrumentation rule, OTLP signal map, Docker tags and licensing recorded.
- Added 10 candidate rows to COMPATIBILITY_MATRIX.csv (61 data rows) and family entry to tools-versions.yaml; evidence E-COMP01-08.
- Added detailed lecture `08_COURSE_CONTENT/PART_03/lectures/L03-05-observability-stack-compatibility.md` and updated Part 03 index/resource map/catalogue/traceability/lessons index/COMPATIBILITY_CHECKS.
- No observability service, cloud resource, application code or application test was created.

## Part 03 full 18-lecture rebuild — 2026-12-15

- Extracted PDF text locally and confirmed Part 03 blueprint scope matches DOCX (18 workstation installation/verification units).
- Archived concise compatibility lectures L03-01..05 under `PART_03/compatibility-appendix/`.
- Authored all 18 blueprint-aligned Part 03 lectures: terminal/PATH, JDK 21 + JDK 25 lab, IDE, Git/SSH/rebase, Docker/Buildx/Compose, Node version manager, Python venv, AWS CLI v2/SSO, Terraform/HashiCorp/Azure/GCP/Confluent CLIs, certificates/DNS/proxy/ports, IDE click-through, complete preflight scripts (bash + PowerShell), macOS preflight, Windows smoke, no-IDE build/test/Docker proof, secret scanning, troubleshooting clinic, exit evidence/transition.
- Updated Part 03 brief/manual/resource map/index, catalogue, traceability and lessons index; compatibility links point to appendix.
- No application code, service start, cloud resource or application test created; all lectures remain DRAFT — NOT RECORDING-READY.

## Part 02 blueprint coverage fix — 2026-12-15

- Updated L02-13 with threat model, PII classification, retention, auditability and tenant boundaries.
- Updated L02-11 with command/query separation, API composition limits and eventual consistency.
- Added `08_COURSE_CONTENT/PART_02/DELIVERABLE_CHECKLIST.md` mapping every required Part 02 deliverable to exact architecture files/commands and exit-test evidence.
- Updated L02-14, PART_BRIEF, RESOURCE_MAP, LECTURE_INDEX, COURSE_LECTURE_CATALOGUE and lessons/index.yaml.
- No application code, runtime test or cloud resource was created.

## COMP-01 HashiCorp ecosystem family — 2026-12-15

- Added `03_COMPATIBILITY/RESEARCH_hashicorp_ecosystem.md` with official sources accessed 2026-12-15.
- Candidates: Consul 2.1.1, Vault 2.2.2, Packer 1.16.3, Boundary 0.21.3, Nomad 2.1.1 (comparison-only); BSL-1.1 licensing context, OS/architecture, Docker tags and dev-mode constraints recorded.
- Added 10 candidate rows to COMPATIBILITY_MATRIX.csv (71 data rows) and family entry to tools-versions.yaml; evidence E-COMP01-09.
- Updated blueprint Part 03 L03-09 with HashiCorp CLI installation/verification and added compatibility appendix L03-06-hashicorp-ecosystem-compatibility.md; L03-06 remains the Node.js installation lecture.
- Updated COMPATIBILITY_CHECKS.md.
- No HashiCorp service start, image pull, dev root token, cloud resource, application code or application test was created.

## COMP-01 Azure/GCP tools family — 2026-12-15

- Added `03_COMPATIBILITY/RESEARCH_azure_gcp_tools.md` with official sources accessed 2026-12-15.
- Candidates: Azure CLI 2.94.1 (MIT), gcloud CLI 595.0.0, Terraform AzureRM 5.16.0/Google 8.12.0 context; comparison-only service mapping and licensing recorded.
- Added 4 candidate rows to COMPATIBILITY_MATRIX.csv (75 data rows) and family entry to tools-versions.yaml; evidence E-COMP01-10.
- Updated L03-09 with Azure CLI/gcloud install/verify steps and added `PART_03/compatibility-appendix/azure-gcp-tools-compatibility.md`; updated COMPATIBILITY_CHECKS.
- No Azure/GCP login, project/subscription, cloud resource, application code or application test was created.

## COMP-01 frontend and CI family — 2026-12-15

- Added `03_COMPATIBILITY/RESEARCH_frontend_ci.md` with official sources accessed 2026-12-15.
- Candidates: Node 24.24.0 LTS/npm 11.21.3, Vite 8.4.3, React/React DOM 19.3.1, TypeScript 7.0.2, plugin-react 6.3.1, Vitest 5.1.2, Actions checkout v7.0.1/setup-node v7.2.0/setup-java v6.3.0/upload-artifact v7.0.2, runner ubuntu-24.04 candidate.
- Added 11 candidate rows to COMPATIBILITY_MATRIX.csv (86 data rows) and family entry to tools-versions.yaml; evidence E-COMP01-11.
- Updated L03-06 Node.js lecture and added `PART_03/compatibility-appendix/frontend-ci-compatibility.md`; updated COMPATIBILITY_CHECKS and README.
- No package install, frontend code, workflow file, Actions run, cloud resource, application code or application test was created. All planned research families complete; proof/unblock turns remain.

## Part 03 single-source consolidation — 2026-12-15

- Made `08_COURSE_CONTENT/PART_03/lectures/` the single learner source for 18 blueprint installation/verification lectures.
- Kept `03_COMPATIBILITY/` as the canonical compatibility research/matrix/evidence source and `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` as the course-facing summary.
- Removed duplicate `PART_03/compatibility-appendix/` after redirecting references and preserving unique details in canonical files; added `SINGLE_SOURCE_OF_TRUTH.md`.
- No lecture IDs changed; no application code, cloud resource or test created.

## COMP-01 proof turn 1 — 2026-12-15

- Selected and verified Eclipse Temurin 21.0.13.1+2 LTS (Adoptium aarch64 macOS archive SHA-256), Gradle 9.9.4 (distribution SHA-256), Maven 3.10.3 (archive SHA-512).
- Added minimal proof modules under `03_COMPATIBILITY/proofs/` (no application service code): Spring Boot 4.2.0 + Java 21 + Gradle 9.9.4 context test passed; Maven validate passed.
- Accepted older local Docker stack for Phase A (Desktop 4.45.0/Engine 28.3.3/Compose v2.39.2/Buildx v0.27.0); real Compose up/health/psql/down with `postgres:18.7` passed and PostgreSQL 18.7 verified, residual inventory empty.
- Promoted evidenced rows to LOCALLY_VERIFIED; updated matrix, tools-versions, evidence, COMPATIBILITY_CHECKS, README, course notes, EVIDENCE_INDEX and WORK_PROGRESS. Candidate Docker pins and all other unproven rows remain CANDIDATE/PARTIAL/BLOCKED; no cloud resource or application service code created.

## COMP-01 proof turn 2 — 2026-12-15

- Passed AWS SDK Java v2 BOM 2.61.0 class resolution/compile in Spring Boot 4.2.0 proof; Testcontainers core 2.0.5 started real `postgres:18.7`; Flyway OSS 13.14.0 migrated PostgreSQL 18.7 with schema history success=t; Keycloak 26.8.2 OIDC discovery/JWKS verified.
- MinIO legacy image `minio/minio:RELEASE.2025-10-15T17-29-55Z` pull denied/not found; recorded blocked due source-only AGPLv3/distribution and architecture alternative needed.
- Promoted evidenced rows to LOCALLY_VERIFIED; kept cloud/API behavior, Testcontainers module alignment, MinIO and other rows CANDIDATE/PARTIAL/BLOCKED. Updated matrix, tools-versions, evidence, COMPATIBILITY_CHECKS, README, WORK_PROGRESS, EVIDENCE_INDEX.
- No cloud resources or application service code created.
