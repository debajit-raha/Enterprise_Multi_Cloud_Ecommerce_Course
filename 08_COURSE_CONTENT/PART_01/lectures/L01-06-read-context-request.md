# L01-06 — Reading the System Context and Request Path

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

Read diagrams 01 and 02 with numbered flows and explain what each diagram omits.

## Prerequisite check

L01-05. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A visitor enters the mall through the main door, passes security, walks down a private corridor and enters the right shop. The building directory tells the guard which shops are open.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 scope: architecture diagram reading, deployment boundaries and data flow. Uses DIAGRAM_GUIDE.md sections 1-2 and diagrams 01-02.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- System context
- Container
- North-south traffic
- East-west traffic
- Control plane
- VPC Link

## Architecture explanation

Diagram 01 shows people, the platform and external dependencies. Diagram 02 shows one request through CloudFront/WAF, API Gateway, VPC Link, internal ALB and a service to its database. Consul supplies discovery information and does not carry the request in the core profile.

## Exact implementation steps

1. Open diagram 01 and follow numbered steps 1-8.
2. Open diagram 02 and follow steps 1-8.
3. Compare with DIAGRAM_GUIDE.md sections 1 and 2.
4. Explain why Consul arrows are dashed control lines.
5. List one thing each diagram deliberately omits.

## Full code references

- 02_ARCHITECTURE/diagrams/01-system-context.mmd (exists)
- 02_ARCHITECTURE/diagrams/02-request-path.mmd (exists)
- 02_ARCHITECTURE/DIAGRAM_GUIDE.md (exists)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/diagrams/
  01-system-context.mmd/.png/.svg
  02-request-path.mmd/.png/.svg
```

## Complete commands

```bash
mmdc -i 02_ARCHITECTURE/diagrams/01-system-context.mmd -o /tmp/01-check.svg -b "#FFFFFF"
mmdc -i 02_ARCHITECTURE/diagrams/02-request-path.mmd -o /tmp/02-check.svg -b "#FFFFFF"
grep -n -- "-->" 02_ARCHITECTURE/diagrams/02-request-path.mmd
```

## Spoken narration

Architecture diagrams are maps, and every map has a purpose. The first diagram shows who uses the platform and which external services it depends on. The second diagram follows one request from the browser through the edge and private network to a single service and its database. Notice that Consul appears as a dashed control line because it tells the load balancer which services are healthy; it does not carry the shopper request in the core profile. When you teach these diagrams, read one numbered arrow at a time and tell the class what the diagram leaves out.

## On-screen action

- System context diagram with steps 1-8.
- Request path diagram with steps 1-8.
- Highlight dashed Consul control lines.

## Terminal action

- Run the mmdc checks.
- Open the two diagrams.
- Compare numbers with the guide.

## Code action

No code. If a guide number is wrong, fix the guide and diagram in the same change.

## Expected output

Both render commands complete and the numbered flows match the guide.

## Pause / checkpoint

What does Consul do in the core profile?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Render fails | Check that the .mmd file starts with frontmatter and valid Mermaid. |

## Security and cost implications

Diagrams contain no secrets.

## Test evidence

Render check is local syntax evidence only.

## Exercise

List two things diagram 02 omits.

## Answer key

The other seven services and internal retry timing/security group rules; it is a focused view.

## Transition

Next we read ownership and checkout saga diagrams.
