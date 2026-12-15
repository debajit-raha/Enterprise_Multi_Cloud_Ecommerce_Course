# L02-08 — Analytics and Flink Read-Model Boundary

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Explain why Flink writes analytics read models and analytics-service only serves queries.

## Prerequisite check

L02-07. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A conveyor-belt calculator counts receipts and writes the daily board. The manager reads the board but never edits the calculator.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: analytics/read-model boundary and stream processing; uses SERVICE_BOUNDARIES.md, ADR-0016 and PLATFORM_COMPONENTS.md.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Read model
- Projection
- Flink job
- Materialized view
- Event time
- Watermark
- Replay

## Architecture explanation

analytics-service is a read-only query API. Flink jobs consume events and write projections into the analytics database. This avoids two consumers computing the same number. Projections are rebuildable by replay and are eventually consistent; they are never on checkout critical path.

## Exact implementation steps

1. Read analytics boundary in SERVICE_BOUNDARIES.md.
2. Read ADR-0016 and the Flink jobs table in API inventory.
3. Check data ownership for analytics read model.
4. List one projection and its input events.
5. Explain what happens when Flink is down.

## Full code references

- 02_ARCHITECTURE/SERVICE_BOUNDARIES.md (exists)
- 02_ARCHITECTURE/adr/ADR-0016-flink-analytics.md (exists)
- 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md (exists)
- 02_ARCHITECTURE/PLATFORM_COMPONENTS.md (exists)

No application source code is created in Part 02. This is a domain design Part; implementation starts after compatibility and repository bootstrap.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  SERVICE_BOUNDARIES.md
  adr/ADR-0016-flink-analytics.md
  PLATFORM_COMPONENTS.md
```

## Complete commands

```bash
grep -n -i "analytics\|Flink" 02_ARCHITECTURE/SERVICE_BOUNDARIES.md
sed -n "/### Flink jobs/,/## 6/p" 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md
```

## Spoken narration

Analytics is a different kind of consumer because it needs event-time windows, late events and recovery after failure. Flink is the stream processor that computes those projections, and analytics-service is only the read API. That split prevents two consumers from calculating the same sales number differently. The projection is eventually consistent and can be rebuilt by replay. It is never allowed to block checkout.

## On-screen action

- Flink job table.
- Read-only analytics API.
- Projection rebuild by replay.

## Terminal action

- Search Flink jobs and analytics boundary.

## Code action

No code; list one projection input and output.

## Expected output

You can name one Flink job, its input and output and explain read-only API.

## Pause / checkpoint

Why does analytics-service not consume Kafka in the Flink profile? One writer avoids two competing truths; Flink owns projections.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Flink vs analytics confusion | Re-read ADR-0016 story. |
| Projection not found | Search Flink jobs table. |

## Security and cost implications

Analytics uses pseudonymous aggregate data; no PII needed.

## Test evidence

No runtime test.

## Exercise

Name a projection and its source events.

## Answer key

sales_daily uses orders and payments events.

## Transition

Next: context map and upstream/downstream relationships.
