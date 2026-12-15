# Part 02 — Required Practical Deliverable Checklist

- Status: DRAFT — verified by inspection against the approved architecture documents
- Blueprint: Part 02 — E-commerce domain design and microservices decomposition
- No application code or runtime test is required in Part 02.

## Required deliverable mapping

| Blueprint deliverable | Exact artifact | What to verify | Command |
|---|---|---|---|
| Context map | `02_ARCHITECTURE/SERVICE_BOUNDARIES.md` §2 | Eight business contexts; upstream/downstream direction; sync/async edges; anti-corruption boundary | `sed -n "23,40p" 02_ARCHITECTURE/SERVICE_BOUNDARIES.md` |
| Service responsibility matrix | `02_ARCHITECTURE/SERVICE_BOUNDARIES.md` §5 and `DATA_OWNERSHIP.md` §2 | One owner per aggregate; no shared aggregate writer; service-to-store mapping | `sed -n "111,150p" 02_ARCHITECTURE/SERVICE_BOUNDARIES.md`; `sed -n "20,40p" 02_ARCHITECTURE/DATA_OWNERSHIP.md` |
| Domain event catalogue | `02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md` §4-5 | Unique event names/version; producer/consumer matrix; schema owner and PII classification | `grep -n "eventType\\|orders.order\\|invoice\\|payment" 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md` |
| API interaction diagram | `02_ARCHITECTURE/diagrams/04-checkout-sequence.mmd` and `05-event-backbone.mmd` | Synchronous checkout saga vs asynchronous side effects; numbering matches guide | `mmdc -i 02_ARCHITECTURE/diagrams/04-checkout-sequence.mmd -o /tmp/04-check.svg` |
| Boundary ADR | `02_ARCHITECTURE/adr/ADR-0001-service-decomposition.md` | Why each service boundary exists; alternatives; non-services; one writer rule | `sed -n "1,70p" 02_ARCHITECTURE/adr/ADR-0001-service-decomposition.md` |
| Threat model, PII, retention and tenant rules | `02_ARCHITECTURE/SECURITY_AND_INGRESS.md`; `DATA_OWNERSHIP.md` §6; `08_COURSE_CONTENT/PART_02/lectures/L02-13-events-contracts.md` | Trust boundaries, no card data, PII minimization, retention table, single synthetic tenant | `grep -n -i "threat\\|PII\\|retention\\|tenant\\|card" 02_ARCHITECTURE/SECURITY_AND_INGRESS.md 02_ARCHITECTURE/DATA_OWNERSHIP.md | head -30` |

## Blueprint exit tests

| Exit test | Evidence to inspect | Result (inspection) |
|---|---|---|
| No two services own the same aggregate | `SERVICE_BOUNDARIES.md` §5 responsibility matrix and `DATA_OWNERSHIP.md` §2 | PASS by inspection — one writer per aggregate |
| Every cross-service use case has failure and compensation story | ADR-0003, ADR-0004, diagram 04, `SECURITY_AND_INGRESS.md` | PASS by inspection — payment decline/inventory failure/timeout documented; invoice validation and notification failure paths documented |
| Event names and schemas uniquely identified and versioned | `API_AND_EVENT_INVENTORY.md` §4-6, ADR-0004 | PASS by inspection — versioned event types, subjects, compatibility policy |
| Every service has owner, responsibility, API/event contract and data owner | `SERVICE_BOUNDARIES.md` §3/§5, `DATA_OWNERSHIP.md` §2, `API_AND_EVENT_INVENTORY.md` | PASS by inspection |
| Context map, responsibility matrix, event catalogue, API interaction diagram, boundary ADR exist | Artifact mapping table above | PASS by inspection |

## Honest limits

- Inspection is documentation verification only; no runtime test, no code and no cloud resource is produced in Part 02.
- Architecture docs are approved decisions; if a later amendment changes a boundary, update this checklist and the affected lectures in the same change.
- Owner names are role placeholders until a human assigns actual people in the course run.
