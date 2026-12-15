# L03-18 — Part 03 Exit Evidence, Workstation Checklist and Transition to Part 04

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Complete Part 03 workbook checklist, collect evidence for macOS/Windows, verify no secrets, and transition to Part 04 cloud foundations.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 exit tests and required practical deliverable.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Exit test
- Evidence
- Workstation checklist
- Preflight
- Transition

## Architecture explanation

Part 03 exits only when preflight passes on at least one primary OS and a second OS smoke check is recorded, and build/test/Docker build are shown terminal-only after repo exists. In this turn the repo/build proof may remain NOT_READY if later packages have not run; record that honestly rather than claiming completion.

## Exact implementation steps

1. Confirm all 18 lecture checkpoints are marked DONE or documented BLOCKED in your workbook.
2. Collect evidence files:
   - macOS preflight output `preflight-macos-*.txt`
   - Windows preflight output `preflight-windows-*.txt` (or documented not available)
   - JDK21/java/jshell outputs, Docker hello-world, volume/network test
   - Git lab log graph, IDE SDK screenshot, gitleaks redacted output
3. Verify no secrets in evidence with gitleaks/redaction and manual review.
4. Complete workstation checklist:
   - Java 21 PRIMARY, JDK 25 upgrade lab known
   - Git configured, SSH signing if required
   - Docker/Compose/Buildx working
   - Node/Python/AWS CLI/Terraform/Confluent/Azure/gcloud/Vault/Packer/Consul installed/verified (or documented blocked)
   - IDE JDK 21 + terminal
   - preflight script output saved
5. List NOT_READY items: repo build/test/Docker build depend on REPO-01/APP-01; cloud SSO/role depends on AWS account approval; compatibility proof turns pending. Do not hide them.
6. Save summary in course evidence file and update `WORK_PROGRESS` only through approved process; transition to Part 04 cloud foundations and shared responsibility.
7. Clean temporary test repos/volumes/networks; do not delete credentials/state needed later; no cloud resources exist.

## Full code references

- 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
- 03_COMPATIBILITY/README.md
- tools-versions.yaml
- 08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md

No application source code is created in this lecture unless the lecture explicitly provides a complete lab script (preflight scripts are lab scripts, not application code).

## Updated new file tree and file structure

```text
~/ecommerce-course/
08_COURSE_CONTENT/PART_03/lectures/
```

## Complete commands

```bash
ls -la "$HOME/ecommerce-course"
"$HOME/ecommerce-course/tools/preflight.sh"
gitleaks detect --source . --no-banner --redact
git status --short
```

## Spoken narration

Part 03 ends with evidence and honest status, not just installed apps. We check that preflight ran on a primary OS and a second OS smoke check is recorded. We confirm build, unit test and Docker build are terminal-only after the repository exists, or mark them not ready. We verify no secrets are in logs or Git. Then we transition to Part 04, where we learn cloud foundations and shared responsibility. Keep the evidence and licence notes with the course records.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

Part 03 checklist and evidence files exist; preflight output saved for primary OS and second OS smoke; no secrets; NOT_READY items listed honestly.

## Pause / checkpoint

Show the completed checklist, preflight evidence and list of NOT_READY items; then transition to Part 04.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Missing OS smoke | Record BLOCKED with reason; do not fake Windows/macOS result. |
| Missing build proof | Continue after REPO-01/APP-01; Part 03 terminal can record it later. |
| Secret found | Stop and rotate; follow L03-16. |
| Evidence too large | Keep text outputs/checksums; do not commit huge images unnecessarily. |

## Security and cost implications

Redact all account IDs/user paths/secrets; keep licence evidence (Docker, HashiCorp, Elastic/Grafana) with the course records.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Write your Part 03 completion status with DONE/BLOCKED per exit test.

## Answer key

Exit tests: primary preflight (evidence), second OS smoke (evidence), terminal build/test/Docker build (run after repo exists or BLOCKED), no secrets (scan evidence).

## Transition

Part 04 starts cloud foundations, shared responsibility and service selection after COMP-01/REPO gates or as authorized by instructor.
