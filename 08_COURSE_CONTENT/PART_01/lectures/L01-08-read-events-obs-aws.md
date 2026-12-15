# L01-08 — Reading Events, Observability, AWS and Invoice Diagrams

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

Read diagrams 05-09 with numbered steps and connect each picture to its decision.

## Prerequisite check

L01-07. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

The town noticeboard tells everyone what happened. The meter, camera and diary explain why something went wrong. The secure building shows where each shop lives. The locked dropbox shows how a large invoice enters private storage.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 diagram reading; covers event backbone, observability/tracing, AWS deployment, invoice workflow and Consul discovery. Uses DIAGRAM_GUIDE.md sections 5-9.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Event backbone
- Span
- Trace ID
- ELK
- Object key
- Presigned URL
- Quarantine

## Architecture explanation

The event backbone separates producers from independent consumers. Observability uses three signals: traces, metrics and logs. The AWS deployment diagram shows Terraform-built resources; the isolated CDK lab is a later blueprint track and is not in that diagram. Invoice upload uses a private bucket, short-lived presigned URL, queue, validation and quarantine. Consul provides discovery, health, KV and intentions.

## Exact implementation steps

1. Open diagram 05 and follow steps 1-5.
2. Open diagram 06 and follow steps 1-7.
3. Open diagram 07 and follow steps 1-11.
4. Open diagram 08 and follow numbers 1-15.
5. Open diagram 09 and follow steps 1-7.

## Full code references

- 02_ARCHITECTURE/diagrams/05-event-backbone.mmd (exists)
- 02_ARCHITECTURE/diagrams/06-observability-tracing.mmd (exists)
- 02_ARCHITECTURE/diagrams/07-aws-deployment.mmd (exists)
- 02_ARCHITECTURE/diagrams/08-invoice-upload.mmd (exists)
- 02_ARCHITECTURE/diagrams/09-consul-discovery.mmd (exists)
- 02_ARCHITECTURE/DIAGRAM_GUIDE.md sections 5-9 (exists)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/diagrams/
  05-event-backbone.mmd
  06-observability-tracing.mmd
  07-aws-deployment.mmd
  08-invoice-upload.mmd
  09-consul-discovery.mmd
```

## Complete commands

```bash
for f in 05-event-backbone 06-observability-tracing 07-aws-deployment 08-invoice-upload 09-consul-discovery; do mmdc -i "02_ARCHITECTURE/diagrams/$f.mmd" -o "/tmp/$f.svg" -b "#FFFFFF"; done
```

## Spoken narration

In this lecture we read the five diagrams that cover events, observability, AWS deployment, invoice upload and service discovery. The event backbone shows how shops pin notices to one board instead of calling each other directly. The observability diagram shows three different cameras for traces, metrics and logs, tied together by one trace ID. The AWS diagram shows Terraform-built resources and does not include the isolated later CDK lab; the invoice diagram shows a locked dropbox and a quarantine room. Finally, Consul acts as the building directory for healthy services.

## On-screen action

- Event backbone steps 1-5.
- Observability steps 1-7.
- AWS deployment steps 1-11.
- Invoice steps 1-15.
- Consul steps 1-7.

## Terminal action

- Run the render loop.
- Open each diagram PNG or SVG.
- Open DIAGRAM_GUIDE sections 5-9.

## Code action

No code. Keep diagram numbers and guide numbers in sync when editing.

## Expected output

All five diagrams render and match their guide sections.

## Pause / checkpoint

Which diagram shows the CDK lab?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| One render fails | Isolate the file and run mmdc directly to see the syntax error. |

## Security and cost implications

No secrets or real invoice data in diagrams.

## Test evidence

Render check only.

## Exercise

Explain the difference between logs and traces in one sentence.

## Answer key

Logs record discrete events for searching; traces record the timed path and spans of one request across services.

## Transition

Next we cover the platform components and their trade-offs.
