# Course Content

This is the instructor's home. Each Part has:
- `PART_BRIEF.md`
- `RESOURCE_MAP.md`
- `LECTURE_INDEX.csv`
- `INSTRUCTOR_MANUAL.md`
- `VIDEO_SCRIPTS/` with one recording script per lecture
- `LABS/` with exact practical runbooks or links to canonical labs
- `STUDENT_NOTES.md`
- `QUIZZES/` and `ASSIGNMENTS/`
- `REVIEW_AND_RELEASE.md`

The Part documents link to the actual application, infrastructure and evidence. The spoken script must still include every action needed to teach. Do not mark a script recording-ready when prerequisites or evidence are missing.

## Design-decision lesson template

Use `PART_TEMPLATE/DESIGN_DECISION_LESSON_TEMPLATE.md` for any lecture that teaches an architecture
decision. See `PART_TEMPLATE/EXAMPLE_CHECKOUT_DECISION_LESSON.md` for a worked example. It maps
each lesson to a decision ID, ADR, numbered diagram, real-data demonstration and evidence ID.


## Completed lecture set

- `PART_01/` contains the 14 authored lecture Markdown scripts for Part 01, with `PART_BRIEF.md`, `INSTRUCTOR_MANUAL.md`, `RESOURCE_MAP.md`, `LECTURE_INDEX.csv` and one file per lecture ID under `PART_01/lectures/`.
- Every script separates spoken narration, on-screen action, terminal action, code action, expected output, pause/checkpoint, troubleshooting and transition.
- All Part 01 lectures are `DRAFT — NOT RECORDING-READY` until a human reviews the files and the architecture baseline is approved.

## Compatibility checks

Initial compatibility checks and blockers are explained in `COMPATIBILITY_CHECKS.md`. It is linked from Part 01 Lecture L01-10 and must be updated when each COMP-01 technology family finishes or a version becomes verified.

## Part 03 pilot

- `PART_03/` contains the pilot instructor lesson `L03-01 — First Workstation Setup on macOS and Windows` with exact click paths, commands, expected outputs and checkpoints for both OS tracks. L03-02 to L03-18 are reserved.

## Part 02 lecture set

- `PART_02/` contains 14 authored domain-design lecture scripts (L02-01 to L02-14), brief, instructor manual, resource map and lecture index. Part 02 now sits inside the sequential flow before Part 03.
