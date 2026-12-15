# Part 03 — Single Source of Truth Map

## Canonical locations

| Purpose | Canonical location | What belongs there | What must NOT be done |
|---|---|---|---|
| Learner instructions and verification | `08_COURSE_CONTENT/PART_03/lectures/` | Exactly 18 lectures `L03-01` … `L03-18` matching blueprint Part 03 units: setup steps, click paths, commands, expected outputs, checkpoints, troubleshooting | Do not add duplicate compatibility appendices or extra lecture IDs here |
| Compatibility research, versions, evidence | `03_COMPATIBILITY/` (`RESEARCH_*.md`, `COMPATIBILITY_MATRIX.csv`, `evidence/`, `tools-versions.yaml` at workspace root) | Official URLs/access dates, candidate versions, constraints, proof commands, evidence, blockers | Do not copy raw research into course lectures as a second source of truth; link to it |
| Course-facing compatibility summary | `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` | Check list, candidate summary, blockers, links to research docs, REPO-01 gate | Do not turn it into a second lecture script |
| Course index/traceability | `PART_03/LECTURE_INDEX.csv`, `RESOURCE_MAP.md`, `PART_BRIEF.md`, `COURSE_LECTURE_CATALOGUE.csv`, `CONTENT_TRACEABILITY.csv`, `lessons/index.yaml` | IDs, paths, status, prerequisites, evidence references | Do not create lecture IDs not in the blueprint allocation |

## Flow

```text
Blueprint Part 03 (DOCX + addendum)
        │
        ▼
Part 03 lectures L03-01..L03-18  ──links──▶ COMPATIBILITY_CHECKS.md
        │                                      │
        │                                      ▼
        │                          03_COMPATIBILITY/RESEARCH_*.md
        │                          COMPATIBILITY_MATRIX.csv
        │                          tools-versions.yaml + evidence
        ▼
Learner runs exact installation + verification; records real output in evidence
```

## Synchronization rule

When a compatibility family changes, update in the same change:

1. `03_COMPATIBILITY/RESEARCH_<family>.md` and `COMPATIBILITY_MATRIX.csv` / `tools-versions.yaml` / evidence.
2. `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` summary and blockers.
3. The affected Part 03 lecture(s) installation/verification commands and version expectations.
4. `COURSE_LECTURE_CATALOGUE.csv`, `CONTENT_TRACEABILITY.csv`, `lessons/index.yaml` when titles/IDs/paths change.

Do not duplicate compatibility appendices. Historical deleted appendix content remains available in Git history.
