# L01-04 — Functional and Non-Functional Requirements

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

Distinguish functional and non-functional requirements and state measurable targets without claiming they are achieved.

## Prerequisite check

L01-03. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A restaurant menu tells you which dishes exist. The health certificate, fire exits and service time tell you how safely and quickly the restaurant must operate.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 scope: functional and non-functional requirements for availability, latency, throughput, durability, privacy, cost and recovery. Uses OBSERVABILITY_AND_RESILIENCE.md, SECURITY_AND_INGRESS.md.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Functional requirement
- Non-functional requirement
- SLO
- SLI
- RTO
- RPO
- Idempotency

## Architecture explanation

Functional requirements say what the platform does, such as place an order. Non-functional requirements say how well it does it, such as p95 latency under two seconds excluding provider time. The SLO numbers are initial objectives, not measured results. They become claims only after measurement.

## Exact implementation steps

1. Open OBSERVABILITY_AND_RESILIENCE.md section 4 and list five SLO targets.
2. Open SECURITY_AND_INGRESS.md and list three security requirements.
3. Open DATA_OWNERSHIP.md section 7 and note backup/restore requirements.
4. Write one functional requirement and one measurable NFR for checkout.
5. Mark every unmeasured target as NOT MEASURED.

## Full code references

- 02_ARCHITECTURE/OBSERVABILITY_AND_RESILIENCE.md (exists)
- 02_ARCHITECTURE/SECURITY_AND_INGRESS.md (exists)
- 02_ARCHITECTURE/DATA_OWNERSHIP.md (exists)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  OBSERVABILITY_AND_RESILIENCE.md
  SECURITY_AND_INGRESS.md
  DATA_OWNERSHIP.md
```

## Complete commands

```bash
grep -n "SLO\|SLI\|p95\|99.5" 02_ARCHITECTURE/OBSERVABILITY_AND_RESILIENCE.md
grep -n "RTO\|RPO\|backup\|restore" 02_ARCHITECTURE/DATA_OWNERSHIP.md
```

## Spoken narration

A platform must satisfy both what it does and how well it does it. Functional requirements cover business behaviour, while non-functional requirements cover availability, latency, security, privacy, cost and recovery. In this lecture we read the initial SLO targets and remind ourselves that they are objectives, not achievements. For example, checkout should succeed in at least ninety-nine percent of valid attempts excluding provider declines, and the p95 latency should be at most two seconds excluding provider time. The important discipline is to attach a measurement method and a time window to every target.

## On-screen action

- Functional vs NFR examples.
- SLI/SLO table from OBSERVABILITY_AND_RESILIENCE.md.
- Mark all targets NOT MEASURED.

## Terminal action

- Open OBSERVABILITY_AND_RESILIENCE.md.
- Search for p95 and 99.5.
- Open DATA_OWNERSHIP.md backup section.

## Code action

No code. Write requirements in your notes with metric, threshold and window.

## Expected output

The SLO table is visible and the phrase target or proposal is present.

## Pause / checkpoint

Why is an SLO without a measurement window a wish?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| No p95 found | Search the SLI table in section 4. |
| RTO/RPO absent | Read DATA_OWNERSHIP.md backup section. |

## Security and cost implications

No real PII in examples.

## Test evidence

NOT_RUN — written checkpoint only.

## Exercise

Write one measurable security requirement for invoice downloads.

## Answer key

Only the owning synthetic customer or an authorised finance role may obtain a download URL, and denied object-level requests must return 403 with an audit record.

## Transition

Next we look at trust boundaries, retention and privacy.
