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
