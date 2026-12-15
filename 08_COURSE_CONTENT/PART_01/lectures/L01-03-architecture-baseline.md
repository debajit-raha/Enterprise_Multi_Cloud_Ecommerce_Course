# L01-03 — Architecture Baseline: Eight Services and Data Ownership

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

Explain eight services, one-writer data ownership and why some capabilities are not separate services in v1.

## Prerequisite check

L01-02. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

Eight specialist shops sit in one mall. Each shop has its own stockroom key. No shop reaches into another shop stockroom; it asks through the front desk or waits for the noticeboard.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 architecture baseline and Part 02 preview. Uses SERVICE_BOUNDARIES.md, DATA_OWNERSHIP.md and diagram 03.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Bounded context
- Aggregate
- One writer
- Store ownership
- Synchronous call
- Eventual consistency

## Architecture explanation

The eight services are catalogue, order, inventory, payment, invoice, audit, notification and analytics. Catalogue owns DynamoDB; the other stores are PostgreSQL. Flink writes analytics projections and analytics-service only reads them. There is no separate cart, pricing, search, shipping, identity or reporting service in v1.

## Exact implementation steps

1. Read SERVICE_BOUNDARIES.md sections 2-3 and list the eight services.
2. Read DATA_OWNERSHIP.md section 2 and match each service to its store.
3. Open 03-service-ownership.mmd or PNG and follow rows 1-8 and shared row 9.
4. Write the rule: one aggregate has one writing service.
5. Explain why Flink writes the analytics read model.

## Full code references

- 02_ARCHITECTURE/SERVICE_BOUNDARIES.md (exists)
- 02_ARCHITECTURE/DATA_OWNERSHIP.md (exists)
- 02_ARCHITECTURE/diagrams/03-service-ownership.mmd (exists)
- 02_ARCHITECTURE/DIAGRAM_GUIDE.md section 3 (exists)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  SERVICE_BOUNDARIES.md
  DATA_OWNERSHIP.md
  diagrams/03-service-ownership.mmd
```

## Complete commands

```bash
sed -n "25,70p" 02_ARCHITECTURE/SERVICE_BOUNDARIES.md
sed -n "20,70p" 02_ARCHITECTURE/DATA_OWNERSHIP.md
grep -n "Flink\|analytics" 02_ARCHITECTURE/DATA_OWNERSHIP.md
```

## Spoken narration

In a real system, splitting code into services is not enough; each service must own its data too. We give each of the eight services a clear responsibility and a stockroom. Catalogue uses DynamoDB, while the transactional services use PostgreSQL. We also keep shared platform components separate from business data owners, so Kafka and Consul do not become hidden databases. Remember that analytics is read-only from the API perspective because Flink writes its projections.

## On-screen action

- Service ownership table.
- Highlight no shared database.
- Highlight Flink writer and analytics reader.

## Terminal action

- Open the two architecture documents.
- Search for Flink.
- Open the ownership diagram.

## Code action

No code written.

## Expected output

Eight service rows and one store per service.

## Pause / checkpoint

Which service owns analytics projections?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Wrong diagram | Use diagrams/03-service-ownership.mmd, not archive-v1. |
| Flink mentioned twice | One Flink job group writes; analytics-service reads. |

## Security and cost implications

No real data or secrets in the diagram.

## Test evidence

NOT_RUN.

## Exercise

Name the database engine for catalogue and for orders.

## Answer key

DynamoDB for catalogue; PostgreSQL for orders.

## Transition

Next: requirements, quality attributes and measurable SLOs.
