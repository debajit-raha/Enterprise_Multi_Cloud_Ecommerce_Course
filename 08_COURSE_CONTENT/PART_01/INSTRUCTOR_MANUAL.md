# Instructor Manual — Part 01

Each lecture file in `lectures/` is self-contained and follows this order:

1. Purpose, prerequisite check and story.
2. Technical mapping, terminology and architecture explanation.
3. Exact implementation steps, full code references, file tree and complete commands.
4. Spoken narration with complete sentences.
5. On-screen action, terminal action, code action and expected output.
6. Pause/checkpoint, troubleshooting, security/cost, test evidence, exercise, answer key and transition.

## Recording rules

- Read the spoken narration as written, or rewrite it in your own voice without losing accuracy.
- Show the exact file or diagram on screen before running a terminal command.
- Run only the commands listed; do not improvise cloud commands in Part 01.
- Mark every result `NOT RUN` until it has actually been executed.
- When a later work package creates code, update the affected lecture files, `RESOURCE_MAP.md` and `LECTURE_INDEX.csv` in the same change.
- If a line of code or file path changes, state exactly what to replace and what to insert.

## Source-of-truth reconciliation

- Architecture decisions: `02_ARCHITECTURE/DECISION_LOG.md` and ADRs.
- Diagrams: `02_ARCHITECTURE/diagrams/` and `DIAGRAM_GUIDE.md`.
- Dataset and test policy: `02_ARCHITECTURE/REAL_DATA_AND_TEST_STRATEGY.md`.
- Course flow: Part 01 → Part 02 domain design → Part 03 workstation → implementation Parts.

## Delivery gate

Part 01 becomes recording-ready only when a human reviewer removes `DRAFT — NOT RECORDING-READY` after checking every lecture against the checklist in `../PART_TEMPLATE/DESIGN_DECISION_LESSON_TEMPLATE.md`.
