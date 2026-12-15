# L03-16 — No Secrets Printed in Logs or Checked Into Git; Install and Run Secret Scanning

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Check Git history and working tree for secrets, configure ignore rules and run a secret scanner without printing secret values.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 exit test: no secrets printed in logs or checked into Git.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Secret
- Git history
- .gitignore
- gitleaks
- Redaction

## Architecture explanation

Secrets include passwords, API keys, tokens, private keys and connection strings. Logs and Git history are permanent risks. We use `.gitignore`, safe env files and a scanner such as gitleaks. Never echo a real secret while testing; use a clearly fake placeholder only in a disposable repo, then delete it.

## Exact implementation steps

1. Confirm `.gitignore` covers `.env`, `.env.*` except `.env.example`, keys, state files and local evidence:
   ```bash
   grep -nE "env|key|tfstate|cdk.out|reports" 04_APPLICATION/ecommerce-platform/.gitignore
   ```
   Application scaffold exists; no app code yet.
2. Install gitleaks from official `https://github.com/gitleaks/gitleaks#installing` for your OS (Homebrew on macOS, release binary on Windows/Linux, or package manager). Verify `gitleaks version`.
3. Scan the workspace Git repository in read-only mode:
   ```bash
   cd <workspace-root>
   gitleaks detect --source . --no-banner --redact
   ```
   Do not print full findings with raw secrets; `--redact` hides values. If findings exist, stop and rotate any real secret; do not commit it.
4. Scan working tree/staged changes later: `gitleaks protect --staged --no-banner --redact`.
5. Create a disposable test repo outside the workspace with a clearly fake string (not a real key) to verify scanner catches it; then delete the test repo. Do not use a real-looking credential.
6. Check logs/evidence output for tokens/account IDs; redact before saving screenshots. No secrets in Git history/commits or profile files.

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
gitleaks version
gitleaks detect --source . --no-banner --redact
gitleaks protect --staged --no-banner --redact
git log --oneline -5
```

## Spoken narration

Secrets in logs or Git are expensive mistakes. In this lecture we check the ignore file and run a secret scanner with redacted output. If a real secret is ever found, we stop, rotate it and follow incident handling; we do not simply delete it and hope Git history forgets. We never paste real credentials into the terminal or course evidence.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

gitleaks runs with redacted output; no real secrets in repo/logs; `.gitignore` covered; finding-free result or clear remediation record.

## Pause / checkpoint

Show `.gitignore` relevant lines and a redacted gitleaks run; explain what to do if a real secret is found.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| gitleaks not found | Install from official releases and verify version. |
| Scanner reports placeholder in docs | Review; fake placeholders may need documentation exclusion, never whitelist real secrets. |
| Real secret found | Stop, rotate/revoke secret, remove from history with provider guidance, record incident. |
| Output shows raw values | Use --redact and avoid saving raw output. |

## Security and cost implications

Never print, paste or commit real secrets; rotate immediately if exposed; redact evidence.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Run gitleaks with redaction and write one sentence on handling a real finding.

## Answer key

Rotate/revoke the secret, remove from repo/history using approved procedure, rerun scan, record incident; do not simply delete the line and assume history is clean.

## Transition

L03-17 runs the troubleshooting clinic for common workstation failures and rechecks.
