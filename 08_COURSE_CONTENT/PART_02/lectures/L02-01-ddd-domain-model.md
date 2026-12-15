# L02-01 — Domain-Driven Design Vocabulary and E-commerce Domain Model

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Define domain, subdomain, bounded context, aggregate, entity, value object, invariant and domain event using the e-commerce platform.

## Prerequisite check

L01-14. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A shopping mall has different shops with different words for similar things. The stockroom calls it a reservation; the cashier calls it a held item. A boundary keeps each word clear.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: domain model across catalogue, pricing, inventory, order, payment, invoice, audit and notification. Uses SERVICE_BOUNDARIES.md and DATA_OWNERSHIP.md.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Domain
- Subdomain
- Bounded context
- Aggregate
- Entity
- Value object
- Invariant
- Domain event

## Architecture explanation

A domain is the business area we are modelling. A bounded context is a boundary where one vocabulary and one model apply. An aggregate is a cluster of objects changed together with invariants enforced by one owner. Entities have identity; value objects are defined by their values. Domain events state facts that already happened.

## Exact implementation steps

1. Read SERVICE_BOUNDARIES.md sections 1-3.
2. Read DATA_OWNERSHIP.md section 2.
3. List one aggregate and one invariant for order, inventory and payment.
4. Find three domain events in API_AND_EVENT_INVENTORY.md.
5. Write one sentence explaining why pricing is not a v1 bounded context.

## Full code references

- 02_ARCHITECTURE/SERVICE_BOUNDARIES.md (exists)
- 02_ARCHITECTURE/DATA_OWNERSHIP.md (exists)
- 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md (exists)
- 08_COURSE_CONTENT/GLOSSARY.md (exists)

No application source code is created in Part 02. This is a domain design Part; implementation starts after compatibility and repository bootstrap.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  SERVICE_BOUNDARIES.md
  DATA_OWNERSHIP.md
  API_AND_EVENT_INVENTORY.md
  adr/ADR-0001-service-decomposition.md
```

## Complete commands

```bash
grep -n "^## \|^### " 02_ARCHITECTURE/SERVICE_BOUNDARIES.md
grep -n "aggregate\|Aggregate" 02_ARCHITECTURE/DATA_OWNERSHIP.md
```

## Spoken narration

Before we write code, we need a shared vocabulary. In this lecture we define domain, bounded context, aggregate, entity, value object, invariant and domain event in plain English. The key idea is that one service owns each aggregate and protects its invariants. We use the stockroom reservation as our running example. By the end you should be able to point to one aggregate and one invariant without reading Java code.

## On-screen action

- Glossary terms with one-line definitions.
- Order aggregate example.
- Highlight one writer per aggregate.

## Terminal action

- Open SERVICE_BOUNDARIES.md and DATA_OWNERSHIP.md.
- Search for aggregate and event names.

## Code action

No code is created; write domain vocabulary notes only.

## Expected output

You can define the eight terms in simple English and point to one aggregate, one invariant and one event in the architecture documents.

## Pause / checkpoint

Why is an aggregate not just a Java class? Because an aggregate also defines a transaction boundary and invariants owned by one service.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Words seem abstract | Use the stockroom reservation example and write the invariant in one sentence. |
| Cannot find invariant | Read DATA_OWNERSHIP and the lifecycle diagram rows. |
| Event unclear | Look for past-tense names such as order.placed in the event inventory. |

## Security and cost implications

Use synthetic examples; do not put real customer data into domain models or notes.

## Test evidence

No runtime test. Checkpoint is a written domain model check.

## Exercise

Write the Order aggregate, its lines and one invariant.

## Answer key

Order aggregate contains order header and order lines; invariant: total equals sum of line amounts and order state transitions are valid only through order-service.

## Transition

Next we decide why catalogue is a bounded context and why pricing is not a separate v1 service.
