# L01-10 — Repository Tour, Naming, ADRs and Evidence

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

Navigate the workspace, explain where files live and apply naming and evidence rules.

## Prerequisite check

L01-09. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A library has a catalogue and labelled shelves. If a book is returned to the wrong shelf, nobody can find it. The repository map is our catalogue.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 scope: repository tour, naming conventions, diagram format, ADRs and evidence folder. Uses README_START_HERE.md, PROJECT_RULES.md, DELIVERY_AND_EVIDENCE_STANDARD.md.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Workspace root
- Application repository
- Infrastructure root
- ADR
- Evidence ID
- Traceability

## Architecture explanation

The workspace is the Git repository root. Application code will live in 04_APPLICATION/ecommerce-platform; infrastructure in 05_INFRASTRUCTURE; architecture in 02_ARCHITECTURE; course content in 08_COURSE_CONTENT; evidence in 07_TEST_EVIDENCE. Naming uses environment and owner tags; ADRs are numbered; evidence IDs are referenced in WORK_PROGRESS.

## Initial compatibility checks (COMP-01)

Architecture approval is not version approval. Before application code is created, the compatibility baseline in `03_COMPATIBILITY/` checks selected versions, supported OS/runtime ranges, adjacent compatibility, licensing and real proof commands. The course-readable baseline is `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`.

Two families are researched so far and all versions remain `CANDIDATE`:
- Java 25 LTS, Spring Boot 4.2.0, Gradle 9.9.4, Maven 3.10.3. Proof is `BLOCKED` because Gradle and Maven candidate versions are not installed and the OpenJDK distribution is not chosen.
- Docker Engine 29.10.2, Docker Desktop 4.102.0, Compose v5.8.1, Buildx v0.39.1. Proof is `BLOCKED` because the local Docker stack is older (Desktop 4.45.0, Engine 28.3.3, Compose v2.39.2, Buildx v0.27.0) and no live Compose proof has run.

The remaining families (Terraform/OpenTofu/providers, CDK/Maven, AWS SDK/services, Kafka/Confluent/Flink, data/Testcontainers/Keycloak, observability, HashiCorp, Azure/GCP, Node/CI) are pending. A version becomes `LOCALLY_VERIFIED` only after actual build/run output is saved.

## Exact implementation steps

1. Open README_START_HERE.md and identify the top-level areas.
2. Run find to inspect directories; note application code is only scaffold.
3. Open an ADR and identify its status and decision.
4. Open EVIDENCE_INDEX.md and note the evidence table format.
5. Write where a new ADR and evidence row belong.
6. Open `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` and identify the two researched families and their blockers.
7. Open `tools-versions.yaml` and confirm every listed version says `CANDIDATE`, not verified.

## Full code references

- README_START_HERE.md (exists)
- 00_GOVERNANCE/PROJECT_RULES.md (exists)
- 00_GOVERNANCE/DELIVERY_AND_EVIDENCE_STANDARD.md (exists)
- 07_TEST_EVIDENCE/EVIDENCE_INDEX.md (exists)
- 02_ARCHITECTURE/adr/ADR-0001-service-decomposition.md (exists)
- 08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md (exists)
- 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv (exists)
- tools-versions.yaml (exists)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
00_GOVERNANCE/
01_COURSE_BLUEPRINT/
02_ARCHITECTURE/
03_COMPATIBILITY/
04_APPLICATION/ecommerce-platform/
05_INFRASTRUCTURE/
06_OPERATIONS/
07_TEST_EVIDENCE/
08_COURSE_CONTENT/
09_PROMPTS/
10_RESEARCH/
```

## Complete commands

```bash
find . -maxdepth 2 -type d | sort
git ls-files | wc -l
sed -n "1,40p" 07_TEST_EVIDENCE/EVIDENCE_INDEX.md
cat 08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md
cat 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
cat tools-versions.yaml
```

## Spoken narration

A course workspace is a library, and every file must be easy to find. In this lecture we walk through the top-level folders and explain what belongs in each. Architecture decisions live under two architecture and are recorded as numbered ADRs. Application code will live only in the application repository, and every diagram source sits next to its rendered export. Evidence is not a screenshot pasted into chat; it is a row with an ID, command, environment, result and date. If an architecture decision changes, the decision log, ADR, diagram, guide and lecture must be updated together.

## On-screen action

- Workspace folder tree.
- ADR and evidence folder paths.
- Rule: one decision change touches all linked files.

## Terminal action

- Run find maxdepth 2.
- Open EVIDENCE_INDEX.md.
- Open one ADR.
- Open `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` and `tools-versions.yaml`.

## Code action

No code. If file paths are stale, correct the docs and record it.

## Expected output

The folder map, evidence table, compatibility checklist and candidate versions are visible. Every version is marked `CANDIDATE` or `BLOCKED`, not verified.

## Pause / checkpoint

Where does a new ADR go, and where do initial compatibility checks live?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| find output too long | Pipe through head or grep. |
| Git file count unexpected | Remember binary and generated files may be tracked. |

## Security and cost implications

No secrets, account IDs or PII in repository files.

## Test evidence

NOT_RUN.

## Exercise

Name the folder for diagrams and their guide.

## Answer key

02_ARCHITECTURE/diagrams and 02_ARCHITECTURE/DIAGRAM_GUIDE.md.

## Transition

Next we study decision stories and trade-offs.
