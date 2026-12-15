# L03-13 — Fresh Environment Preflight on Primary OS: macOS Apple Silicon

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Run the complete preflight on a clean macOS Apple Silicon environment, capture evidence and document every missing/different version.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 exit test: fresh environment passes preflight on at least one primary OS.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Fresh environment
- Preflight
- Apple Silicon
- PATH
- Evidence

## Architecture explanation

This is the primary OS verification clinic. Start from a clean macOS user or reset course tools intentionally; run L03-12 preflight and compare versions to candidates. Do not claim clean-install proof from a machine that has tool history unless the history is documented.

## Exact implementation steps

1. Confirm macOS/architecture and shell:
   ```bash
   sw_vers
   uname -m
   echo "$SHELL"
   ```
2. Check Homebrew and PATH:
   ```bash
   command -v brew || true
   echo "$PATH"
   ```
3. Run preflight script from L03-12:
   ```bash
   "$HOME/ecommerce-course/tools/preflight.sh" | tee "$HOME/ecommerce-course/preflight-macos-$(date +%Y%m%d).txt"
   ```
4. Record each tool version and note candidate differences (for example local Docker/Node/Terraform versions versus candidate pins). Save file in lab evidence; redact home path if needed.
5. If any required tool is missing, return to its specific L03 lecture and install; rerun until all required Phase A tools are OK.
6. Check no secrets appear: inspect output and confirm no token/key/account ID lines. Do not print `~/.aws/credentials` or private keys.
7. Stop before starting local services/Compose; those are later labs after Docker proof.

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
sw_vers
uname -m
echo "$SHELL"
command -v brew || true
echo "$PATH"
"$HOME/ecommerce-course/tools/preflight.sh" | tee "$HOME/ecommerce-course/preflight-macos-$(date +%Y%m%d).txt"
```

## Spoken narration

Now we run the preflight on macOS Apple Silicon as the primary OS. We capture OS, architecture and every tool version, then compare them with our candidate pins. If a tool is older or missing, we record it honestly instead of calling the environment verified. The output is our first exit-test evidence for Part 03.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

macOS version/arm64 recorded; preflight SUMMARY printed; every required tool shows OK or documented MISS; no secrets in output; evidence file saved.

## Pause / checkpoint

Show preflight output and exact version differences; state whether clean-install claim is valid or machine had prior tools.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Homebrew not found | Install Homebrew from brew.sh and add shellenv for Apple Silicon. |
| Docker daemon MISS | Open Docker Desktop and wait. |
| Tool version differs | Record difference; do not edit candidate pin; plan upgrade/proof. |
| Output contains username/path | Redact before sharing publicly. |

## Security and cost implications

Redact home paths, account IDs and any tokens; never save credentials in evidence.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Save a redacted preflight output to evidence and list any missing/older tool.

## Answer key

Output shows SUMMARY and version lines; any MISS/older version is documented with remediation lecture.

## Transition

L03-14 performs the second OS smoke check on Windows 11.
