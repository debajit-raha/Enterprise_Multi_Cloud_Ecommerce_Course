# L01-14 — Definition of Done, Exercises and Part 02 Transition

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

State definition of done for lecture, code change, infrastructure deployment and capstone; complete exercises and transition.

## Prerequisite check

L01-13. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A pilot does not say the flight is finished when the engine starts. The flight is finished when the checklist is complete, the landing is safe and the logbook is signed.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 scope: definition of done for lecture, code change, infrastructure deployment and capstone; exit tests and evidence; transition to Part 02.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Definition of done
- Exit test
- Traceability
- Evidence ID
- Capstone

## Architecture explanation

A lecture is done when its script, screen actions, commands, expected outputs, checkpoint, troubleshooting and transition exist and linked files exist. A code change is done when tests, security checks and evidence exist. An infrastructure change is done when plan, apply evidence, smoke test, teardown and residual check exist. The capstone is done when the complete local journey passes and AWS lab evidence is recorded.

## Exact implementation steps

1. Open Part 01 exit tests in the blueprint or PART_BRIEF.md.
2. Check that 14 lecture files and LECTURE_INDEX.csv exist.
3. Review the nine diagrams and DIAGRAM_GUIDE checklist.
4. Complete the exercise below and compare with the answer key.
5. Identify Part 02 domain design and microservices decomposition.

## Full code references

- 08_COURSE_CONTENT/PART_01/PART_BRIEF.md (exists)
- 08_COURSE_CONTENT/PART_01/LECTURE_INDEX.csv (exists)
- 08_COURSE_CONTENT/PART_01/lectures/ (exists)
- 02_ARCHITECTURE/ARTIFACT_INDEX.md (exists)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
08_COURSE_CONTENT/PART_01/
  PART_BRIEF.md
  RESOURCE_MAP.md
  INSTRUCTOR_MANUAL.md
  LECTURE_INDEX.csv
  lectures/L01-01...L01-14.md
```

## Complete commands

```bash
find 08_COURSE_CONTENT/PART_01 -type f | sort
wc -l 08_COURSE_CONTENT/PART_01/lectures/*.md | tail -1
git status --short
```

## Spoken narration

Part 01 ends with a simple question: how do we know a piece of work is finished? We need a different definition of done for a lecture, a code change, an infrastructure deployment and the capstone. A lecture is done when its narration, screen actions, commands and checkpoints exist. A code change is done when tests and evidence exist. An infrastructure change is done when the plan, smoke test, teardown and residual check are recorded. If any one of those is missing, we say it is not done yet.

## On-screen action

- Four definitions of done.
- Part 01 file inventory.
- Roadmap to Part 02.

## Terminal action

- Run find on PART_01.
- Count lecture files.
- Check git status.

## Code action

No code. If a lecture is incomplete, add the missing section and update the resource map.

## Expected output

Fourteen lecture files and the index are present.

## Pause / checkpoint

Is Part 01 recording-ready? No; it is DRAFT until human review removes the draft status.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Count is not 14 | List the lecture directory and compare with LECTURE_INDEX.csv. |

## Security and cost implications

No secrets or cloud resources.

## Test evidence

NOT_RUN — documentation inventory only.

## Exercise

What is the next Part after Part 01?

## Answer key

Part 02 — E-commerce domain design and microservices decomposition.

## Transition

Part 02 begins with bounded contexts and the context map.
