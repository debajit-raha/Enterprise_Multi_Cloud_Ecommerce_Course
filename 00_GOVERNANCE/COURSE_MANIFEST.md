# Course Manifest

- Course ID: ECOM-MC-COURSE-MASTER-001
- Workspace version: 2.0.0-draft
- Blueprint version: 1.0 (baseline 14 December 2026) + Addendum v1.1
- Status: PROPOSED / NOT APPROVED
- Source of truth: this workspace Git repository (`Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0`)

## Global rules

1. Fresh project from zero. Old application source and legacy audit snapshots are excluded by `README_START_HERE.md`.
2. Old source must not be inspected, copied, migrated or referenced; the blueprint is the course-scope source.
3. Do not write application code or deploy cloud resources during ARCH-01.
4. No paid infrastructure until the human approves account, region, services, budget and deployment plan.
5. Status vocabulary: `NOT_STARTED` → `IN_PROGRESS` → `IMPLEMENTED` → `TESTED` → `REVIEWED` → `APPROVED` → `RELEASED`.
6. No decision becomes `ACCEPTED` without the human approval record.
7. Evidence only from commands that actually ran; no fake integration or mock cloud claims.
8. One IaC owner per resource. Terraform owns platform resources; the isolated CDK lab (later track) owns disjoint resources only.
9. Local-complete demo first; AWS account setup is requested only after the local exit gate passes.
10. Blueprint Part 01-34 and 734 planned lecture units are preserved. Stable lecture IDs are `L<part>-<sequence>`.

## Course structure and status

- Parts: 34
- Planned lecture units: 734
- Stable lecture catalogue: `08_COURSE_CONTENT/COURSE_LECTURE_CATALOGUE.csv`
- Human-readable summary: `08_COURSE_CONTENT/COURSE_LECTURE_CATALOGUE.md`
- Legacy 304 lesson preservation map: `08_COURSE_CONTENT/LEGACY_304_TRACEABILITY.csv`
- Part 01 authored scripts: 14, DRAFT — NOT RECORDING-READY
- Part 02-34: PLANNED — titles to be defined in their Part work packages

## Canonical workspace paths (blueprint §9 adapted to this workspace)

| Blueprint canonical path | Workspace path | Status |
|---|---|---|
| `architecture/ADRs/` | `02_ARCHITECTURE/adr/` | 21 ADRs, PROPOSED |
| `architecture/diagrams/` | `02_ARCHITECTURE/diagrams/` | 9 diagrams, rendered/reviewed by agent; human approval pending |
| `lessons/index.yaml` | `08_COURSE_CONTENT/lessons/index.yaml` | Part 01 created; later Parts when authored |
| `infra/terraform/` | `05_INFRASTRUCTURE/terraform/` | Design only; no code |
| `infra/cdk/` | `05_INFRASTRUCTURE/aws-cdk/` | Isolated later track; no code |
| `infra/hashicorp/` | `05_INFRASTRUCTURE/terraform/modules/` (`hashicorp-*`) | Design only |
| `infra/confluent/` | `05_INFRASTRUCTURE/terraform/modules/confluent/` | Design only |
| `services/` | `04_APPLICATION/ecommerce-platform/services/` | NOT CREATED |
| `contracts/openapi/` | `05_CONTRACTS/openapi/` (proposed) | NOT CREATED; ARCH-01 inventory only |
| `contracts/events/` | `05_CONTRACTS/events/` (proposed) | NOT CREATED; ARCH-01 inventory only |
| `tools-versions.yaml` | `tools-versions.yaml` | NOT CREATED — COMP-01 deliverable |
| `compatibility-matrix.csv` | `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv` | Header only; COMP-01 |
| `evidence/` | `07_TEST_EVIDENCE/` | Index only; no tests run |

## Gates

| Gate | Requirement | Current state |
|---|---|---|
| Architecture | Human approves ARCH-01 decisions and ADRs | Pending |
| Compatibility | Exact versions and sources verified | Not started (COMP-01) |
| Repository | Clean local build | Not started (REPO-01) |
| Local exit | J1-J8 pass with real local services and evidence | Not started |
| AWS account | Human approves account, region, budget, plan | Deferred until local exit |
| Recording | Instructor approves pilot teaching style and evidence | Not started |

## Next step

ARCH-01 human ratification, then Prompt 02 compatibility research in `03_COMPATIBILITY/`.
