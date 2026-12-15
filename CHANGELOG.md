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
  - decision log (65 decisions: 44 PROPOSED, 19 OPEN, 2 DEFERRED, 0 ACCEPTED);
  - ADR-0001 … ADR-0014;
  - five Mermaid diagrams with rendered SVG/PNG outputs.
- Updated `WORK_PROGRESS.md`, `WORK_PACKAGE_BOARD.csv`, `EVIDENCE_INDEX.md` and
  `ARCHITECTURE_BASELINE_PROPOSAL.md`.
- No application code was written. No build, test, scan, deployment or teardown was run.
- No version or cloud capability claim was verified in this change. All such claims remain
  `VERIFY-IN-COMP-01`.
