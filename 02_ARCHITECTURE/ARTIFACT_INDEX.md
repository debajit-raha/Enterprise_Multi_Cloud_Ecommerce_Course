# ARCH-01 Artifact Index and Acceptance Map

- Work package: `ARCH-01` — Fresh project architecture and scope
- Prompt: `09_PROMPTS/01_FRESH_PROJECT_ARCHITECTURE_PROMPT.md`
- Date: 2026-12-15
- Status: **PROPOSED — NOT APPROVED**
- Application code written: **NONE**
- Cloud resources deployed: **NONE**
- Builds, tests, scans, deployments, teardowns executed: **NONE**

This index is the entry point for the ARCH-01 package. Every document below is a proposal.
No decision becomes `ACCEPTED` until the human owner records approval in
`DECISION_LOG.md` and the corresponding ADR.

## 1. Artifact inventory

| ID | Artifact | Purpose | Status |
|---|---|---|---|
| A-01 | `SYSTEM_CONTEXT_AND_JOURNEYS.md` | Actors, capabilities, end-to-end journeys | PROPOSED |
| A-02 | `SERVICE_BOUNDARIES.md` | Bounded contexts, service set, boundary justification | PROPOSED |
| A-03 | `DATA_OWNERSHIP.md` | Aggregate ownership, engines, migrations, retention | PROPOSED |
| A-04 | `API_AND_EVENT_INVENTORY.md` | REST inventory, event catalogue, envelope, topics | PROPOSED |
| A-05 | `SECURITY_AND_INGRESS.md` | Edge, identity, authorization, PCI boundary, threat model | PROPOSED |
| A-06 | `OBSERVABILITY_AND_RESILIENCE.md` | Telemetry, SLOs, failure handling, operations | PROPOSED |
| A-07 | `INFRASTRUCTURE_AND_CLOUD_MAPPING.md` | Terraform/CDK ownership, AWS topology, Azure/GCP mapping | PROPOSED |
| A-08 | `PQC_AND_CRYPTO_AGILITY.md` | PQC scope, inventory, verification gates, evidence labels | PROPOSED |
| A-09 | `LOCAL_FIRST_AND_CLOUD_DEMO.md` | Local profiles, lifecycle, disposable cloud demo | PROPOSED |
| A-10 | `DECISION_LOG.md` | Decision register with status and owners | PROPOSED |
| A-11 | `adr/ADR-0001` … `adr/ADR-0014` | Architecture decision records | PROPOSED |
| A-12 | `diagrams/c4-context.mmd` | C4 system context | RENDERED (SVG/PNG) |
| A-13 | `diagrams/c4-container.mmd` | C4 application container view | RENDERED (SVG/PNG) |
| A-14 | `diagrams/data-container-view.mmd` | Service-to-store ownership view | RENDERED (SVG/PNG) |
| A-15 | `diagrams/event-flows.mmd` | Event production/consumption flows | RENDERED (SVG/PNG) |
| A-16 | `diagrams/deployment-local-aws.mmd` | Local, AWS and CDK deployment topology | RENDERED (SVG/PNG) |

## 2. Coverage of Prompt 01 requirements

| Prompt requirement | Covered by | Depth |
|---|---|---|
| 1. Business capabilities, actors, customer journeys | A-01 | Complete proposal |
| 2. Candidate bounded contexts and justified boundaries | A-02, ADR-0001 | Complete proposal |
| 3. Data ownership, database choices, migration ownership | A-03, ADR-0002 | Complete proposal |
| 4. Synchronous API and asynchronous event flows | A-04, ADR-0003, ADR-0004 | Complete proposal |
| 5. API gateway/ingress, identity, authorization | A-05, ADR-0005, ADR-0006 | Complete proposal; cloud IdP choice open |
| 6. Kafka/Confluent use cases, local vs managed | A-04, A-09, ADR-0007 | Complete proposal; Confluent tier open |
| 7. Invoice/object storage workflow | A-03, A-04, A-05, ADR-0008 | Complete proposal |
| 8. Observability, security, resilience, operations | A-05, A-06, ADR-0009 | Complete proposal; SLO approval open |
| 9. Terraform versus AWS CDK ownership | A-07, ADR-0010 | Complete proposal |
| 10. AWS primary + Azure/GCP mapping | A-07, ADR-0011 | Candidate mapping; all cloud capability claims unverified |
| 11. PQC scope, crypto-agility, capability verification | A-08, ADR-0012 | Scope complete; capability status NOT_VERIFIED |
| 12. Local-first and disposable cloud demo | A-09, ADR-0013 | Complete proposal |

## 3. Verification status (brutally explicit)

| Claim type | Status |
|---|---|
| Workspace files read | Verified by direct file reads on 2026-12-15 |
| Blueprint content | Read from extracted DOCX text; 1,500 lines |
| Version numbers in the blueprint/addendum | **NOT verified** in this turn |
| Cloud service capabilities (API Gateway VPC Link v2, ALB PQC policies, KMS ML-DSA, etc.) | **NOT verified** in this turn; recorded as blueprint claims |
| Mermaid diagram syntax | **Rendered successfully** with Mermaid CLI on 2026-12-15; SVG and PNG saved |
| Local build / tests | **NOT RUN** |
| Cloud deployment | **NOT RUN** and **NOT APPROVED** |

The blueprint and addendum contain a version snapshot dated 14 December 2026. It is a planning
input, not evidence. Examples that must be re-checked against official sources in `COMP-01`
include Spring Boot 4.2.0, Terraform 1.17.3, Vault 2.2.2, AWS CDK 2.279.0/2.1150.0, and the
NIST IR 8547 status. Do not copy any of these into build files before verification.

## 4. Commands actually executed in this turn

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

No command changed cloud state. No command built or tested application code.

## 5. Human approval required

1. Read `DECISION_LOG.md`.
2. For each decision, record `ACCEPT`, `AMEND` or `REJECT` with a reason.
3. Approve or amend the ADRs in `adr/`.
4. Confirm or change the open items listed in section 6 of `DECISION_LOG.md`.
5. Only then change ADR status from `PROPOSED` to `ACCEPTED`.

Until that happens, `ARCH-01` remains `IN_PROGRESS` and `COMP-01` must not start.
