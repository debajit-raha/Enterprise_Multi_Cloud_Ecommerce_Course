# ADR-0020: Diagram and Decision-Story Standard for Course Content

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Course content owner + architecture owner (not assigned)
- Related work packages: ARCH-01, CONTENT-01

## Story analogy

A tourist map with every street in one colour is technically complete and practically useless. A
good map has a title, a legend, numbered landmarks and a short "you are here" story. The course
diagrams must work the same way: one question per diagram, numbered flows, readable contrast and a
guide that tells the learner what to look at first.

## Context and problem

The first diagram set rendered without syntax errors but failed as teaching material. The C4
container view stacked eight services in one column, clipped labels, sent arrows through the same
space and used low-contrast colours. There was no legend, no numbered flow and no explanation of
how to read each picture. A diagram that cannot be explained to a student is not finished.

## Decision drivers

- One diagram answers one question.
- Numbered flows match the written walkthrough.
- High contrast and readable font sizes.
- No clipped text or ambiguous arrows.
- A companion guide with a story and a decision.
- Reproducible source and export.
- Accessibility metadata.

## Options considered

1. **One giant C4 diagram for everything.** Complete but unreadable. Rejected.
2. **Mermaid C4 auto-layout only.** Fast, but the layout engine produced clipping and overlaps.
   Rejected as the only format.
3. **Focused Mermaid flowcharts and sequence diagrams, one question each.** Chosen.
4. **Hand-drawn images only.** Attractive but not reproducible or reviewable. Rejected.
5. **Graphviz/D2 custom layout.** Capable, but adds a toolchain the course does not need yet. Kept
   as a future option if Mermaid cannot express a diagram.

## Decision

1. Every diagram has a title that states the question it answers.
2. Every diagram has a numbered flow. The numbers match the companion walkthrough exactly.
3. Every diagram uses a high-contrast palette and a minimum readable font size.
4. Text is short inside nodes; detail belongs in the guide.
5. No diagram tries to show all eight services, all topics and all stores at once. Split it.
6. Sequence diagrams are used for time-ordered flows; flowcharts for structure; tables for
   matrices.
7. Each diagram has a companion section in `DIAGRAM_GUIDE.md` with:
   - a one-sentence story;
   - "what you are looking at";
   - numbered steps;
   - the decision it supports;
   - what it deliberately omits;
   - a teaching question.
8. Source `.mmd`, exported `.svg` and `.png` are versioned together.
9. `accTitle` and `accDescr` are present for accessibility.
10. A diagram is `RENDERED` when the files exist, and `REVIEWED` only after a human confirms
    readability against this checklist.

## Why this decision

- Students need a path through the picture, not a wall of boxes.
- Numbered flows connect the diagram to the lesson script.
- Splitting reduces overlap and clipping.
- Reproducible sources let the course fix errors without redrawing by hand.

## What we give up

- More diagrams and more files.
- Less information in each picture.
- Manual review is still required; rendering is not proof of clarity.

## Consequences and trade-offs

Positive:

- Readable, teachable diagrams.
- Consistent visual language.
- Easier review and correction.
- Clear link from picture to decision and code.

Negative:

- More maintenance when a service changes.
- The guide can drift from the diagram if not updated together.
- Mermaid still has layout limits.

Mitigations:

- Keep a diagram manifest and update both files in one change.
- Review at 100% zoom and on a projector-sized screen.
- Use sequence diagrams when order matters.

## Security and privacy impact

- No real PII, tokens or internal hostnames in diagrams.
- Example IDs are clearly illustrative.
- Cloud account IDs and ARNs are redacted.

## Cost and operational impact

- Diagram rendering is local and cheap.
- Review time is the main cost.
- Large PNGs increase repository size; SVG is the primary artefact.

## Local development impact

- `mmdc` renders the sources.
- A render script checks all diagrams.
- The guide is Markdown and reviewable in a pull request.

## Cloud deployment and teardown impact

- None. Diagrams are documentation and do not create resources.

## Testing and evidence required

- All diagrams render without error.
- No text is clipped at the exported width.
- Numbers in the diagram match the guide.
- Contrast check at normal zoom.
- A human review records `REVIEWED` or lists defects.
- Evidence row in `EVIDENCE_INDEX.md` for the render command.

## Official references

- Workspace: `DIAGRAM_GUIDE.md`, `diagrams/`, `DECISION_STORIES.md`.
- Mermaid documentation for flowchart and sequence syntax must be verified against the installed
  version during COMP-01.
