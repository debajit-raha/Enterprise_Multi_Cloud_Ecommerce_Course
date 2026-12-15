# L01-09 — Platform Components: Consul, Flink, Confluent, ELK and Tracing

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

Explain the one job of each platform component, its trade-offs and Terraform ownership.

## Prerequisite check

L01-08. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A building has a directory, a calculator, a courier with a strict form, a diary room and a flight recorder. Each does one job and none should do every job.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 architecture baseline and ADR-0015 to ADR-0018. Uses PLATFORM_COMPONENTS.md.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Consul
- Flink
- Confluent
- ELK
- OpenTelemetry
- Terraform module

## Architecture explanation

Consul provides service discovery, health, non-secret KV and intentions. Flink computes stateful analytics projections; analytics-service is read-only. Confluent Cloud provides managed Kafka, Schema Registry, ACLs and connectors; local Kafka stays default. ELK stores and searches logs; OTel traces go to Tempo or X-Ray. Terraform owns all platform resources in this run.

## Exact implementation steps

1. Read PLATFORM_COMPONENTS.md sections 2-8.
2. Make a table: component, one job, one trade-off, Terraform module.
3. Read ADR-0015 to ADR-0018 story analogies.
4. Explain why Confluent is not in the first minimal demo.
5. Explain why ELK is opt-in on a laptop.

## Full code references

- 02_ARCHITECTURE/PLATFORM_COMPONENTS.md (exists)
- 02_ARCHITECTURE/adr/ADR-0015-consul-service-discovery.md (exists)
- 02_ARCHITECTURE/adr/ADR-0016-flink-analytics.md (exists)
- 02_ARCHITECTURE/adr/ADR-0017-confluent-data-streaming.md (exists)
- 02_ARCHITECTURE/adr/ADR-0018-elk-and-tracing.md (exists)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  PLATFORM_COMPONENTS.md
  adr/ADR-0015...ADR-0018
  diagrams/05-event-backbone.mmd
  diagrams/06-observability-tracing.mmd
  diagrams/09-consul-discovery.mmd
```

## Complete commands

```bash
grep -n "^## \|^### " 02_ARCHITECTURE/PLATFORM_COMPONENTS.md
sed -n "1,90p" 02_ARCHITECTURE/PLATFORM_COMPONENTS.md
```

## Spoken narration

The platform uses several specialist products, and each one must have a clear job. Consul is the building directory for healthy services and non-secret configuration. Flink is the conveyor-belt calculator that computes analytics projections, while analytics-service only reads the result. Confluent is the managed noticeboard with schema governance, and ELK is the searchable diary for logs. OpenTelemetry is the flight recorder that ties one request across services. Terraform owns every cloud platform resource in this course run.

## On-screen action

- Component map table.
- Consul, Flink, Confluent, ELK, OTel one-line jobs.
- Terraform module map.

## Terminal action

- Open PLATFORM_COMPONENTS.md.
- Search for component headings.
- Read the Terraform map and deployment order.

## Code action

No code. Build a personal trade-off table in notes.

## Expected output

Each component has a single job and a stated cost.

## Pause / checkpoint

Why is Consul not the front door?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Too much detail | Read section 2 table first, then one component section. |

## Security and cost implications

No cloud resource creation during this lecture.

## Test evidence

NOT_RUN — written table.

## Exercise

Name the Terraform module for ELK and for Flink.

## Answer key

terraform/modules/elk and terraform/modules/flink.

## Transition

Next we tour the repository and evidence rules.
