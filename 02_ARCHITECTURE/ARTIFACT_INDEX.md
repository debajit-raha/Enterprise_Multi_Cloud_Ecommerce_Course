# ARCH-01 Artifact Index and Acceptance Map

- Work package: `ARCH-01` — Fresh project architecture and scope
- Prompt: `09_PROMPTS/01_FRESH_PROJECT_ARCHITECTURE_PROMPT.md`
- Date: 2026-12-15
- Status: **APPROVED — human approval recorded 2026-12-15**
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
| A-11 | `adr/ADR-0001` … `adr/ADR-0021` | Architecture decision records | ACCEPTED (human approval 2026-12-15) |
| A-12 | `diagrams/01-system-context.mmd` | System context with numbered flows | RENDERED (SVG/PNG), not human-reviewed |
| A-13 | `diagrams/02-request-path.mmd` | Ingress and request path | RENDERED (SVG/PNG), not human-reviewed |
| A-14 | `diagrams/03-service-ownership.mmd` | Service-to-store ownership | RENDERED (SVG/PNG), not human-reviewed |
| A-15 | `diagrams/04-checkout-sequence.mmd` | Checkout saga sequence | RENDERED (SVG/PNG), not human-reviewed |
| A-16 | `diagrams/05-event-backbone.mmd` | Event production/consumption | RENDERED (SVG/PNG), not human-reviewed |
| A-17 | `PLATFORM_COMPONENTS.md` | Consul, Flink, Confluent, ELK, tracing, Terraform ownership | PROPOSED |
| A-18 | `DECISION_STORIES.md` | Plain-English analogies, pros/cons and trade-offs | PROPOSED |
| A-19 | `DIAGRAM_GUIDE.md` | How to read every diagram, numbered flow walkthrough | PROPOSED |
| A-20 | `REAL_DATA_AND_TEST_STRATEGY.md` | Real dataset, real-service test and AWS lab policy | PROPOSED |
| A-21 | `diagrams/06-observability-tracing.mmd` … `09-consul-discovery.mmd` | Observability, AWS deployment, invoice upload, Consul discovery | RENDERED (SVG/PNG), not human-reviewed |
| A-22 | `08_COURSE_CONTENT/PART_TEMPLATE/DESIGN_DECISION_LESSON_TEMPLATE.md` | Instructables-ready design decision lesson template | DRAFT |
| A-23 | `08_COURSE_CONTENT/PART_TEMPLATE/EXAMPLE_CHECKOUT_DECISION_LESSON.md` | Worked checkout lesson example | DRAFT — not recording-ready |
| A-24 | `OPEN_DECISIONS_RESOLUTION.md` | Proposed answers to all open decisions, with reasons and sources | PROPOSED |
| A-25 | `DIAGRAM_REVIEW.md` | Per-diagram clipping, overlap, contrast and numbering review | REVIEWED by agent; human approval pending |
| A-26 | `08_COURSE_CONTENT/PART_01/` | 14 Part 01 lecture Markdown files, brief, index, manual and resource map | DRAFT — not recording-ready |
| A-27 | `HASHICORP_ECOSYSTEM.md` | Vault, Packer, Consul, Boundary and Nomad jobs, staging and Terraform ownership | PROPOSED |
| A-28 | `adr/ADR-0021-hashicorp-ecosystem.md` | HashiCorp ecosystem scope ADR | PROPOSED |
| A-29 | `BLUEPRINT_ALIGNMENT_AUDIT.md` | Blueprint/README/addendum alignment audit and gap fixes | REVIEWED BY AGENT; human approval pending |
| A-30 | `00_GOVERNANCE/COURSE_MANIFEST.md` | Canonical course manifest and path mapping | PROPOSED |
| A-31 | `08_COURSE_CONTENT/COURSE_LECTURE_CATALOGUE.csv` | 734 stable lecture IDs for 34 Parts | Part 01 authored; rest reserved |
| A-32 | `08_COURSE_CONTENT/LEGACY_304_TRACEABILITY.csv` | 304-lesson preservation map | COMPLETE — human review pending |
| A-33 | `08_COURSE_CONTENT/GLOSSARY.md`, `lessons/index.yaml` | Glossary and Part 01 stable lesson metadata | DRAFT |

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
| 13. Consul, Flink, Confluent data streaming, ELK and tracing with Terraform | A-17, ADR-0015 … ADR-0018 | Component roles proposed; every cloud capability unverified |
| 14. Real dataset and real-service test policy | A-20, ADR-0019 | Policy proposed; dataset licence not selected |
| 15. Plain-English decision stories and diagram teaching guide | A-18, A-19, ADR-0020 | Written; human readability review pending |
| 16. Instructables-ready design decision lesson template | `08_COURSE_CONTENT/PART_TEMPLATE/DESIGN_DECISION_LESSON_TEMPLATE.md` | DRAFT template |

## 3. Verification status (brutally explicit)

| Claim type | Status |
|---|---|
| Workspace files read | Verified by direct file reads on 2026-12-15 |
| Blueprint content | Read from extracted DOCX text; 1,500 lines |
| Version numbers in the blueprint/addendum | **NOT verified** in this turn |
| Cloud service capabilities (API Gateway VPC Link v2, ALB PQC policies, KMS ML-DSA, etc.) | **NOT verified** in this turn; recorded as blueprint claims |
| Mermaid diagram syntax | **Rendered successfully** with Mermaid CLI on 2026-12-15; nine diagrams, SVG and PNG saved |
| Diagram agent readability review | **COMPLETED 2026-12-15** — see `DIAGRAM_REVIEW.md`; 9/9 PASS or PASS WITH NOTE |
| Diagram human approval | **NOT APPROVED** — human sign-off still required |
| Local build / tests | **NOT RUN** |
| Cloud deployment | **NOT RUN** and **NOT APPROVED** |
| Real dataset | **SELECTED AS PROPOSAL** — Open Food Facts (ODbL; images CC BY-SA); licence manifest pending COMP-01 |

The blueprint and addendum contain a version snapshot dated 14 December 2026. It is a planning
input, not evidence. Examples that must be re-checked against official sources in `COMP-01`
include Spring Boot 4.2.0, Terraform 1.17.3, Vault 2.2.2, AWS CDK 2.279.0/2.1150.0, and the
NIST IR 8547 status. Do not copy any of these into build files before verification.

## 4. Commands actually executed (revisions 1 and 2)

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
mmdc -i 02_ARCHITECTURE/diagrams/<diagram>.mmd -o 02_ARCHITECTURE/diagrams/<diagram>.svg -b '#FFFFFF'
mmdc -i 02_ARCHITECTURE/diagrams/<diagram>.mmd -o 02_ARCHITECTURE/diagrams/<diagram>.png -w 2200 -b '#FFFFFF' -s 2
```

The `<diagram>` loop covered all nine `01`-`09` diagram sources in revision 2. The five v1 diagrams
were rendered in revision 1 and then archived.

No command changed cloud state. No command built or tested application code.

## 5. Human approval required

1. Read `DECISION_LOG.md`.
2. For each decision, record `ACCEPT`, `AMEND` or `REJECT` with a reason.
3. Approve or amend the ADRs in `adr/`.
4. Confirm or change the open items listed in section 6 of `DECISION_LOG.md`.
5. Only then change ADR status from `PROPOSED` to `ACCEPTED`.

Until that happens, `ARCH-01` remains `IN_PROGRESS` and `COMP-01` must not start.
