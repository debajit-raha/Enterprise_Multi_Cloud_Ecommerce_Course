# Diagram Review — Revision 2

- Date: 2026-12-15
- Reviewer: agent review; human approval still required
- Method: visual inspection of each rendered PNG at full width, Mermaid source inspection, and
  numbering comparison with `DIAGRAM_GUIDE.md`

## Verdicts

| Diagram | Clipping | Overlap / routing | Contrast | Numbered flow vs guide | Verdict |
|---|---|---|---|---|---|
| 01 System Context | None seen | Curved arrows converge cleanly; no crossing labels | High contrast | Guide steps 1-8 match source | **REVIEWED — PASS** |
| 02 Request Path | None seen | Consul arrows are dashed control lines, distinct from request path | High contrast | Guide steps 1-8 match source | **REVIEWED — PASS** |
| 03 Service Ownership | None seen | Row layout avoids crossing edges; tall but scrollable | High contrast | Shared platform row relabelled `9.` to match guide; rows 1-8 match | **REVIEWED — PASS WITH NOTE: tall reference diagram** |
| 04 Checkout Sequence | None seen | Autonumbered sequence; lifelines clear | High contrast | Guide steps 1-17 match | **REVIEWED — PASS** |
| 05 Event Backbone | None seen | Converge at one bus node; duplicate `1` labels removed | High contrast | Guide steps 1-5 match | **REVIEWED — PASS** |
| 06 Observability | None seen | Alert/log arrows cross only at Grafana; labels legible | High contrast | Guide steps 1-7 match | **REVIEWED — PASS WITH NOTE: dense on small screens** |
| 07 AWS Deployment | None seen | Vertical stack; no label collisions; tall | High contrast | Guide steps 5-11 corrected to match source (1-11) | **REVIEWED — PASS WITH NOTE: tall; use scroll/zoom** |
| 08 Invoice Upload | None seen | Sequence notes overlap lifelines by design; text readable | High contrast | Guide steps 1-15 corrected to match autonumbering | **REVIEWED — PASS** |
| 09 Consul Discovery | None seen | Control dashed lines separated from call path | High contrast | Guide steps 1-7 match | **REVIEWED — PASS** |

## Defects found and fixed during review

1. `03-service-ownership.mmd`: shared platform row had no number while the guide referred to item 9.
   Fixed by labelling the subgraph `9. Shared platform`.
2. `DIAGRAM_GUIDE.md` §7: AWS deployment guide numbers 5-11 did not match the diagram. Rewritten to
   match the source numbers.
3. `DIAGRAM_GUIDE.md` §8: invoice guide skipped from 13 steps to 15 autonumbered steps. Rewritten
   to match 1-15.
4. `05-event-backbone.mmd`: repeated `1` labels on every producer arrow were noisy. Kept one
   `1. publish` label; all producer arrows still clearly point to the bus.

## Remaining limitations

- 03 Service Ownership and 07 AWS Deployment are tall. They are readable at full width but require
  scrolling on a laptop or projector. Splitting them is an option if a lecturer prefers slides.
- Rendering proves syntax and readable export, not conceptual correctness. Human review of each
  diagram against its decision is still required before `REVIEWED` becomes `APPROVED`.

## Final status

Diagrams are **RENDERED and REVIEWED by the agent**; the course package remains **PROPOSED — NOT
APPROVED** until the human reviewer signs the approval record.
