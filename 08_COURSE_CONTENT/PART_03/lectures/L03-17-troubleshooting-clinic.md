# L03-17 — Workstation Troubleshooting Clinic: PATH, JDK, Docker, Proxy, Certificates, Ports and Version Mismatches

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Diagnose and document common workstation failures across macOS/Windows/Linux without making insecure changes.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 troubleshooting and verification clinic.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Symptom
- Root cause
- Diagnostic command
- Remediation
- Evidence

## Architecture explanation

Most workstation failures fall into six groups: wrong PATH/JAVA_HOME, missing admin/installer prerequisites, Docker/WSL not running, network/proxy/TLS, port/resource conflict, or candidate version mismatch. Always diagnose with commands before changing configuration; record symptom, command, expected vs actual and fix.

## Exact implementation steps

1. Wrong Java version: `java -version`, `which -a java`/`where.exe java`, `echo $JAVA_HOME`/`$env:JAVA_HOME`; fix PATH/JAVA_HOME and reopen terminal.
2. Command not found after install: reopen terminal, check profile/PATH, verify installer location; macOS Homebrew Apple Silicon `eval "$(/opt/homebrew/bin/brew shellenv)"`.
3. Docker daemon not running: start Docker Desktop, wait Engine running; Windows check `wsl --version`, update WSL; Linux check `systemctl status docker` and socket permissions per docs.
4. Proxy/TLS failure: run L03-10 DNS/proxy/cert checks; import approved CA where needed; never use `-k` or disable TLS.
5. Port conflict: `lsof -nP -iTCP:<port> -sTCP:LISTEN` or `Get-NetTCPConnection -LocalPort <port>`; stop only your own conflicting process; change app ports in config later.
6. Version mismatch vs candidate: record both versions; do not silently upgrade all layers; unblock one compatibility family at a time.
7. IDE-only issue: run same commands in fresh terminal; fix SDK/Gradle JVM/terminal PATH in IDE.
8. For each failure, record a short incident note: symptom, command, output (redacted), root cause, fix, verification rerun.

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
java -version
which -a java   # Windows: where.exe java
docker info
wsl --version
lsof -nP -iTCP:8080 -sTCP:LISTEN   # Windows: Get-NetTCPConnection -LocalPort 8080
"$HOME/ecommerce-course/tools/preflight.sh"
```

## Spoken narration

When something fails, we do not guess. We run a diagnostic command, identify whether the problem is PATH, Docker, WSL, network/TLS, a port or a version mismatch, and then make one controlled fix. We rerun the preflight to prove it worked. In this clinic we practise that discipline and keep insecure shortcuts such as disabling TLS out of the course.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

Troubleshooting notes with symptom/root cause/fix/verification; preflight rerun shows expected OK or documented blocker.

## Pause / checkpoint

Pick one real or simulated failure from this list, diagnose it with commands and show the rerun proof.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Unknown failure | Start with preflight and read first MISS/wrong version; do not change many settings at once. |
| Repeated failure after fix | Reopen terminal/IDE; check profile/session persistence. |
| Insecure workaround tempting | Never disable TLS/firewall; ask instructor for approved certificate/proxy path. |

## Security and cost implications

Do not paste real credentials in error output; redact proxy URLs, tokens and account IDs.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Create a troubleshooting note for one issue using the four-field format.

## Answer key

Note includes symptom, diagnostic command/output redacted, root cause and fix/verification.

## Transition

L03-18 records Part 03 exit evidence, checks all deliverables and transitions to Part 04.
