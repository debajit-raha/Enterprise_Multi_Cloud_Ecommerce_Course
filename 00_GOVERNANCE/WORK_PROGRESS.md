# Work Progress

- Workspace: 2.0.0-draft
- Application implementation: NOT_STARTED
- Architecture: PROPOSED / NOT_APPROVED (ARCH-01 proposal package complete; human ratification pending)
- Compatibility: NOT_RESEARCHED_FOR_THIS_FRESH_BUILD
- Local build: NOT_RUN
- Automated tests: NOT_RUN
- Cloud deployment: NOT_APPROVED / NOT_RUN
- Teardown: NOT_RUN

## Current work package

`ARCH-01` — Fresh project architecture and scope.

Status: `IN_PROGRESS`. The proposal deliverables are written. The package cannot be marked
`IMPLEMENTED`, `REVIEWED` or `APPROVED` until a human records verdicts in
`02_ARCHITECTURE/DECISION_LOG.md` and accepts/amends the ADRs.

## What was completed in this turn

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
14. Decision register — `DECISION_LOG.md` (65 decisions: 44 PROPOSED, 19 OPEN, 2 DEFERRED, 0 ACCEPTED).
15. Five Mermaid diagrams rendered to SVG/PNG — `diagrams/` (render check passed; auto-layout is dense).

## Decisions completed (proposed, not approved)

The full recommendation set is in `02_ARCHITECTURE/DECISION_LOG.md`. The major ones:

- Eight services with one writer per aggregate; no cart/pricing/search/shipping/identity service.
- DynamoDB for catalogue; PostgreSQL for transactional services, audit, notification and analytics.
- Synchronous calls only for checkout steps and invoice order-reference validation; events for all
  side effects.
- Orchestrated checkout saga with compensation.
- Transactional outbox, at-least-once delivery, idempotent consumers, DLQ and replay.
- OIDC identity, scoped JWT authorization, no card data and no PCI claim.
- Full and minimal ingress profiles; minimal is allowed only for a cost-constrained demo.
- Local Kafka for development; Confluent Cloud only for time-boxed managed labs.
- Presigned invoice upload with quarantine and validation.
- OpenTelemetry telemetry, explicit resilience patterns and SLO targets (targets not measured).
- Terraform owns shared environments; CDK owns one isolated lab stack.
- Portable contracts, provider-native infrastructure, independent state per cloud.
- PQC scope with per-leg evidence labels and capability verification gates.
- Local-first development with a disposable, budgeted cloud demo.

## Decisions that remain open

These cannot be closed by the agent alone. See `DECISION_LOG.md` section 4 and 5.

1. AWS account(s), region(s) and budget ceiling.
2. Payment provider sandbox selection.
3. Whether Azure and GCP are implemented in this run or comparison-only.
4. Domain name, DNS ownership and certificate approach.
5. CI platform and repository hosting (GitHub Actions assumed).
6. Full vs minimal ingress profile for the first cloud demo.
7. SLO target approval.
8. Data retention approval.
9. Single synthetic tenant vs tenant isolation.
10. Web SPA vs API-only first client.
11. Confluent Cloud tier/cluster type and whether it is used in the first cloud demo.
12. AWS managed OIDC provider choice (Cognito candidate).
13. Local observability stack and local object-storage product.
14. Local PostgreSQL topology (one instance with separate databases vs one per service).
15. Malware scanner in v1 vs documented extension point.
16. Catalogue outbox publication via DynamoDB Streams vs poller.
17. JSON Schema tooling and Schema Registry compatibility support.
18. Build-topology proof (included build/convention plugins).
19. PQC cloud capability verification (all PQC-C1..C12 are NOT_VERIFIED).

## Verification status

| Item | Status |
|---|---|
| Workspace files read | Verified 2026-12-15 |
| Blueprint read | Extracted from DOCX; 1,500 lines read |
| Version snapshot verified | NO — all versions are blueprint claims |
| Cloud capabilities verified | NO — all cloud capability claims are unverified |
| Mermaid diagrams rendered | YES — five diagrams rendered to SVG/PNG on 2026-12-15 |
| Build executed | NO |
| Tests executed | NO |
| Cloud deployed | NO |
| Cloud destroyed | NO |

## Commands actually executed this turn

```text
textutil -convert txt -stdout 01_COURSE_BLUEPRINT/Enterprise_Multi_Cloud_Ecommerce_Course_Master_Blueprint.docx > /tmp/blueprint.txt
wc -l /tmp/blueprint.txt
find . -maxdepth 3 -not -path '*/.git/*' -not -name '.DS_Store' | sort
git status --short
git log --oneline -5
cat <workspace scaffold files>
grep -c '^| D-' 02_ARCHITECTURE/DECISION_LOG.md
grep '^| D-' 02_ARCHITECTURE/DECISION_LOG.md | grep -c '| PROPOSED |'
grep '^| D-' 02_ARCHITECTURE/DECISION_LOG.md | grep -c '| OPEN |'
grep '^| D-' 02_ARCHITECTURE/DECISION_LOG.md | grep -c '| DEFERRED |'
mmdc -i 02_ARCHITECTURE/diagrams/c4-context.mmd -o 02_ARCHITECTURE/diagrams/c4-context.svg
mmdc -i 02_ARCHITECTURE/diagrams/c4-container.mmd -o 02_ARCHITECTURE/diagrams/c4-container.svg
mmdc -i 02_ARCHITECTURE/diagrams/data-container-view.mmd -o 02_ARCHITECTURE/diagrams/data-container-view.svg
mmdc -i 02_ARCHITECTURE/diagrams/event-flows.mmd -o 02_ARCHITECTURE/diagrams/event-flows.svg
mmdc -i 02_ARCHITECTURE/diagrams/deployment-local-aws.mmd -o 02_ARCHITECTURE/diagrams/deployment-local-aws.svg
mmdc -i 02_ARCHITECTURE/diagrams/<name>.mmd -o 02_ARCHITECTURE/diagrams/<name>.png -w <width>
```

Exit codes: all succeeded. The Mermaid CLI render check passed for five diagrams. No build, test,
scan, deploy or teardown command was run. No cloud credential was used. No old application source
was opened.

## Next action

1. Human review of `02_ARCHITECTURE/ARTIFACT_INDEX.md`, `DECISION_LOG.md` and the ADRs.
2. Record `ACCEPT` / `AMEND` / `REJECT` / `DEFER` verdicts.
3. If accepted, change ADR statuses to `ACCEPTED` and mark `ARCH-01` `IMPLEMENTED` (then `REVIEWED`
   only after an independent review).
4. Only then start `COMP-01` via `09_PROMPTS/02_COMPATIBILITY_RESEARCH_PROMPT.md`.

## Turn log

| Date | Work package | Result | Files changed | Evidence | Next package |
|---|---|---|---|---|---|
| 2026-12-15 | Workspace reset | Fresh workspace created; no app code generated | Workspace v2.0 | ZIP manifest | WP-00 |
| 2026-12-15 | ARCH-01 | Proposal package written; five diagrams rendered; no code, no deploy, no app tests | `02_ARCHITECTURE/` (see `ARTIFACT_INDEX.md`); governance updates | `E-ARCH01-01` diagram render | ARCH-01 human ratification |
