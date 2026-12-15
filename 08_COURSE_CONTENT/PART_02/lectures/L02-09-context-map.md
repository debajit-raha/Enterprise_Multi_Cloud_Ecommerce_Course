# L02-09 — Context Map and Upstream/Downstream Relationships

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Read the context map and explain upstream/downstream, customer/supplier and anti-corruption relationships.

## Prerequisite check

L02-08. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A town map shows which roads connect the shops and which shop supplies another. It also shows where a translator is needed because two shops use different words.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: context map and relationships; uses SERVICE_BOUNDARIES.md section 2 and ADR-0001.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Context map
- Upstream
- Downstream
- Customer/supplier
- Conformist
- Anti-corruption layer
- Shared kernel

## Architecture explanation

Ordering is downstream of Catalogue for product snapshots and upstream of Inventory and Payment commands. Payment wraps the external provider with an anti-corruption layer. Audit and Notification are downstream consumers of business events. No context reads another context database.

## Exact implementation steps

1. Open SERVICE_BOUNDARIES.md context map table.
2. Draw arrows for order-inventory-payment and order-to-invoice.
3. Mark which relationships are synchronous or event-driven.
4. Find one anti-corruption boundary.
5. Explain why no shared kernel is used for business logic.

## Full code references

- 02_ARCHITECTURE/SERVICE_BOUNDARIES.md (exists)
- 02_ARCHITECTURE/adr/ADR-0001-service-decomposition.md (exists)

No application source code is created in Part 02. This is a domain design Part; implementation starts after compatibility and repository bootstrap.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  SERVICE_BOUNDARIES.md
  adr/ADR-0001-service-decomposition.md
```

## Complete commands

```bash
sed -n "23,40p" 02_ARCHITECTURE/SERVICE_BOUNDARIES.md
grep -n "anti-corruption\|Upstream\|Downstream" 02_ARCHITECTURE/SERVICE_BOUNDARIES.md
```

## Spoken narration

A context map is a map of relationships, not just boxes. It tells us which context supplies data to another and which one consumes it. It also marks where we need translation, such as the payment provider adapter. Arrows have direction and interaction style. This map is our defence against accidental coupling: no service reads another database, and every cross-service call must be in the map.

## On-screen action

- Context map table redrawn as arrows.
- Mark sync and async edges.
- Mark anti-corruption boundary.

## Terminal action

- Read context map table and draw arrows.

## Code action

No code; draw context map on paper or whiteboard.

## Expected output

You can draw the context map with directions and call types.

## Pause / checkpoint

Why is Ordering downstream of Catalogue yet upstream of Inventory? It consumes product data and sends commands as the checkout process owner.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Arrow direction confusing | Label upstream as supplier and downstream as consumer. |
| Synchronous vs async unclear | Check interaction model in ADR-0003. |

## Security and cost implications

No tenant PII in context map.

## Test evidence

No runtime test.

## Exercise

Which relationship is anti-corruption and why?

## Answer key

Payment to external provider: adapter converts provider model to our payment domain and keeps card data out.

## Transition

Next: service sizing and decomposition trade-offs.
