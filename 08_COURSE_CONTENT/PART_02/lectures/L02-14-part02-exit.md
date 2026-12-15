# L02-14 — Context Map Deliverable, Exit Tests and Part 03 Transition

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Complete the Part 02 context map deliverable, verify exit tests and transition to Part 03.

## Prerequisite check

L02-13. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

Before the builders start construction, the foreman checks the blueprint, the room owners and the emergency exits. If any owner is missing, the building is not ready.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 required practical deliverable and exit tests; uses SERVICE_BOUNDARIES.md, DATA_OWNERSHIP.md and API_AND_EVENT_INVENTORY.md.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Context map
- Responsibility matrix
- Event catalogue
- Exit test
- Traceability

## Architecture explanation

Part 02 deliverable is a context map, service responsibility matrix, event catalogue, API interaction diagram and ADR explaining boundaries. Exit tests: every service has owner, responsibility, API/event contract and data owner; no two services own same aggregate; every cross-service use case has failure/compensation; events are uniquely identified and versioned.

## Exact implementation steps

1. Check the context map table against eight services.
2. Check responsibility matrix for one aggregate per owner.
3. Check failure/compensation for checkout, invoice and notification.
4. Check event catalogue unique names and schema owners.
5. Write your Part 02 exit checklist in notes and transition to Part 03.

## Full code references

- 02_ARCHITECTURE/SERVICE_BOUNDARIES.md (exists)
- 02_ARCHITECTURE/DATA_OWNERSHIP.md (exists)
- 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md (exists)
- 02_ARCHITECTURE/adr/ADR-0001-service-decomposition.md (exists)

No application source code is created in Part 02. This is a domain design Part; implementation starts after compatibility and repository bootstrap.

## Updated new file tree and file structure

```text
08_COURSE_CONTENT/PART_02/
  PART_BRIEF.md
  INSTRUCTOR_MANUAL.md
  RESOURCE_MAP.md
  LECTURE_INDEX.csv
  lectures/L02-01...L02-14.md
```

## Complete commands

```bash
find 08_COURSE_CONTENT/PART_02 -type f | sort
grep -n "### Order lifecycle\|### Reservation lifecycle" 02_ARCHITECTURE/SERVICE_BOUNDARIES.md
grep -n "Payments\|Inventory\|Notification\|Audit" 02_ARCHITECTURE/SERVICE_BOUNDARIES.md | head -20
```

## Spoken narration

Part 02 ends with a design handover check, not with code. We verify that every service has an owner, responsibility, API or event contract and a data owner. We verify that no two services own the same aggregate and that every cross-service journey has a failure and compensation path. We verify that event names and schemas are unique and versioned. These are the blueprint exit tests for Part 02. When they pass, we can move to Part 03, where we prepare the workstation and install our tools.

## On-screen action

- Part 02 deliverable checklist.
- Exit tests four lines.
- Transition to Part 03 and L03-01.

## Terminal action

- List Part 02 files.
- Search order/reservation lifecycle and responsibility table.

## Code action

No code; complete the exit checklist.

## Expected output

You can show Part 02 deliverable and mark each exit test PASS by inspection. No runtime code is required.

## Pause / checkpoint

Part 02 is a design exit; application code and tests come later after compatibility and repository bootstrap.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Owner missing | Assign one role in SERVICE_BOUNDARIES; record open decision. |
| Failure path missing | Check order decline and outbox rules. |
| Event duplicate name | Fix catalogue before proceeding. |

## Security and cost implications

No real data; no cloud resources.

## Test evidence

No application test; inspection checklist only.

## Exercise

List the four exit tests for Part 02.

## Answer key

Owners/responsibilities/contracts/data owners defined; no shared aggregate owner; failure/compensation stories exist; event names/schemas uniquely identified and versioned.

## Transition

Part 03 starts with L03-01 workstation first setup on macOS and Windows.
