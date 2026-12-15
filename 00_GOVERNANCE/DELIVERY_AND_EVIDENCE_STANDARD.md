# Delivery, Turn Handoff and Evidence Standard

Every work package has an ID, scope, inputs, outputs, acceptance criteria, dependencies and status.

At the end of every AI turn update:
1. `00_GOVERNANCE/WORK_PROGRESS.md`
2. The relevant work-package checklist or artifact index.
3. `07_TEST_EVIDENCE/EVIDENCE_INDEX.md` if any test/build/scan/deployment/teardown ran.
4. `08_COURSE_CONTENT/CONTENT_TRACEABILITY.csv` if course deliverables changed.

Record exact files inspected, created, modified and deleted; commands executed; exit codes; concise real output; evidence file paths; blockers; next work-package ID; and a copy-paste next-turn prompt.

Never say "continue" without naming the next work package. The next turn must re-read the saved progress file and inspect the actual files, not trust chat memory.

Do not mark a package complete because the response was truncated or token budget ended. Mark partial work `IN_PROGRESS`, save a checkpoint and resume at the first incomplete acceptance criterion.
