# L01-01 — Course Charter, Prerequisites and Learning Path

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

State the course goal, local-first path, AWS gate, eight services and evidence rule.

## Prerequisite check

None. This is the first lecture of the course. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A student wants to build a real online shop but has never opened a cloud bill. The course gives them a practice kitchen at home first, then takes them to a commercial kitchen only when the local dishes are tested.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 scope: course introduction, prerequisites, learning path, workstation capabilities; delivery decision: complete local stack first, AWS account requested later.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Repository
- Part
- Work package
- Decision log
- Evidence ID
- Local-first

## Architecture explanation

The course runs in controlled work packages. ARCH-01 defines architecture; COMP-01 verifies tools; REPO-01 creates the clean repository; later Parts add code, infrastructure, tests and course content. A rendered diagram or a written plan is not evidence of a working deployment.

## Exact implementation steps

1. Open README_START_HERE.md and identify the workspace map.
2. Read 00_GOVERNANCE/PROJECT_RULES.md and DELIVERY_AND_EVIDENCE_STANDARD.md.
3. Open 00_GOVERNANCE/WORK_PROGRESS.md and confirm ARCH-01 is IN_PROGRESS.
4. Read 02_ARCHITECTURE/OPEN_DECISIONS_RESOLUTION.md section 1 (Phase A, B, C).
5. Write a personal completion checklist in your notebook.

## Full code references

- README_START_HERE.md (exists)
- 00_GOVERNANCE/PROJECT_RULES.md (exists)
- 00_GOVERNANCE/DELIVERY_AND_EVIDENCE_STANDARD.md (exists)
- 00_GOVERNANCE/WORK_PROGRESS.md (exists)
- 04_APPLICATION/ecommerce-platform/ (scaffold only; no service code)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
04_APPLICATION/ecommerce-platform/
  README.md
  docs/REPOSITORY_STRUCTURE.md
  scripts/README.md
02_ARCHITECTURE/
  ARTIFACT_INDEX.md
  DECISION_LOG.md
```

## Complete commands

```bash
pwd
git status --short
git log --oneline -3
find . -maxdepth 2 -type f | sort
```

## Spoken narration

Welcome to the course. In this first lecture we are not installing anything and we are not opening a cloud account. We are orienting ourselves in the workspace and agreeing on how we will prove that our work is real. The course builds a complete e-commerce platform locally first. Once the local application works and its tests are recorded, we will ask you to set up an AWS account for the cloud labs. This order protects your budget and makes failures easier to diagnose. Every lecture ends with a clear checkpoint and the next lecture.

## On-screen action

- Slide 1: course promise and eight-service platform.
- Slide 2: Phase A local, Phase B AWS account gate, Phase C time-boxed labs.
- Slide 3: workspace folder map.
- Highlight: no cloud account is needed for Phase A.

## Terminal action

- Open a terminal in the workspace root.
- Run pwd and confirm the path ends with Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0.
- Run git status --short and git log --oneline -3.
- Open the three governance files.

## Code action

No application code is created in L01-01. If you keep personal notes, keep them outside the application repository and never paste secrets or account IDs into them.

## Expected output

The terminal shows the workspace path, git status with only expected changes, and the governance/architecture files. No application service source code exists yet.

## Pause / checkpoint

Stop and check: can you explain why Phase A needs no AWS account? If not, re-read OPEN_DECISIONS_RESOLUTION.md section 1 before continuing.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Wrong directory | Run pwd and cd to the workspace path printed in README_START_HERE.md. |
| Git status confusing | Run git log --oneline -3 and compare with files you edited. |
| Missing path | Run find . -maxdepth 2 -type d | sort and confirm you are at the workspace root. |

## Security and cost implications

No cloud resources and no secrets are used. Keep account IDs, tokens and credentials out of notes and screenshots.

## Test evidence

No executable test. Record a reading note that no command changed cloud or application state.

## Exercise

Write three sentences explaining the difference between a demo, a reproducible lab and a production-ready workload.

## Answer key

A demo shows a happy path once; a reproducible lab can be rebuilt from documented commands and evidence; a production-ready workload also has security, operations, recovery, cost and ownership controls.

## Transition

In L01-02 you will map the e-commerce use cases and customer journeys into the platform.
