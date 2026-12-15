# L02-10 — Service Sizing and Decomposition Trade-offs

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Explain why eight services, when to merge or split, and avoid nano-service sprawl.

## Prerequisite check

L02-09. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A shopping street works when each shop is big enough to have a clear job. A street with a separate doorbell-shop and door-shop is annoying and expensive.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: microservice sizing, avoiding monolith sprawl and nano-services; uses SERVICE_BOUNDARIES.md sections 3, 7 and ADR-0001.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Nano-service
- Deployment unit
- Ownership
- Split trigger
- Merge trigger
- Modular monolith

## Architecture explanation

A service is justified by an independent invariant, data ownership, scaling or deployment cadence. More services add network calls, observability and failure modes. The eight-service set is deliberate; cart, pricing, search, shipping, identity and reporting are not separate services in v1. Split when ownership, load or compliance requires it; merge when two services always deploy together and share one invariant.

## Exact implementation steps

1. Read SERVICE_BOUNDARIES.md sections 3, 7 and 8.
2. List the deliberately not-services table.
3. Write one split trigger and one merge trigger.
4. Explain why Flink is platform not a ninth business service.
5. Challenge one service boundary constructively.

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
sed -n "40,70p" 02_ARCHITECTURE/SERVICE_BOUNDARIES.md
sed -n "160,195p" 02_ARCHITECTURE/SERVICE_BOUNDARIES.md
```

## Spoken narration

Microservices are a trade-off, not a badge of honour. Every new service creates a network boundary, an operational dashboard and a consistency problem. We keep eight business services because each owns a clear invariant and data store. Cart, pricing, search, shipping, identity and reporting stay out of v1. We also review split and merge triggers so architecture can evolve when the team or load changes. The goal is clear ownership, not the maximum number of boxes.

## On-screen action

- Eight service table.
- Deliberately not services table.
- Split and merge triggers.

## Terminal action

- Read service set and split/merge sections.

## Code action

No code; write one split and one merge argument.

## Expected output

You can justify each service boundary and name a boundary you would merge if team size shrank.

## Pause / checkpoint

Why is a separate search service not in v1? Catalogue queries are sufficient; OpenSearch is optional later.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Too many services | Check deliberate non-services table. |
| Unsure if Flink is service | It is platform, not business service. |

## Security and cost implications

No microservice sprawl to insecure surfaces.

## Test evidence

No runtime test.

## Exercise

Which two services might merge for a three-person team and why?

## Answer key

Possible catalogue/inventory or audit/notification depending on invariants; justify with team/deploy cadence, not convenience.

## Transition

Next: synchronous vs asynchronous and saga choice.
