# L03-12 — Create a Machine-Readable Tool Inventory and Preflight Script

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Create a workstation checklist and complete preflight scripts for bash/zsh and PowerShell that print versions, check Docker, check login state without secrets, and report missing tools.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 unit 12 and required practical deliverable: machine-readable tool inventory and preflight script.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Preflight
- Tool inventory
- Bash
- PowerShell
- Exit code
- Evidence

## Architecture explanation

A preflight script turns "it works on my machine" into a repeatable report. It prints tool versions, reports missing tools, checks Docker availability, and never prints secrets. We provide complete scripts in the lecture; save them under your own course tools folder only when instructed.

## Exact implementation steps

1. Create the course tools folder:
   ```bash
   mkdir -p "$HOME/ecommerce-course/tools"
   # Windows PowerShell: New-Item -ItemType Directory -Force "$HOME\ecommerce-course\tools"
   ```
2. Create `preflight.sh` in `$HOME/ecommerce-course/tools/` with this complete content:
   ```bash
   #!/usr/bin/env bash
   set -u
   pass=0; missing=0
   check_version() {
     local name="$1"; shift
     if command -v "$name" >/dev/null 2>&1; then
       printf "OK   %-12s " "$name"; "$@" 2>&1 | head -n 1 || true; pass=$((pass+1))
     else
       printf "MISS %-12s\n" "$name"; missing=$((missing+1))
     fi
   }
   check_version git git --version
   check_version java java -version
   check_version javac javac -version
   check_version jshell jshell --version
   check_version docker docker --version
   check_version node node --version
   check_version npm npm --version
   check_version python3 python3 --version
   check_version aws aws --version
   check_version terraform terraform version
   check_version vault vault version
   check_version packer packer version
   check_version consul consul version
   check_version az az version
   check_version gcloud gcloud version
   check_version confluent confluent version
   if command -v docker >/dev/null 2>&1; then
     if docker info >/dev/null 2>&1; then echo "OK   docker-daemon running"; else echo "MISS docker-daemon not running"; missing=$((missing+1)); fi
   fi
   if [ -n "${JAVA_HOME:-}" ]; then echo "OK   JAVA_HOME    $JAVA_HOME"; else echo "MISS JAVA_HOME"; missing=$((missing+1)); fi
   echo "SUMMARY pass=$pass missing=$missing"; [ "$missing" -eq 0 ]
   ```
   Make executable: `chmod +x "$HOME/ecommerce-course/tools/preflight.sh"`.
3. Create `preflight.ps1` in `$HOME\ecommerce-course\tools\` with this complete content:
   ```powershell
   $pass = 0; $missing = 0
   function Check-Tool($Name, [scriptblock]$VersionCommand) {
     if (Get-Command $Name -ErrorAction SilentlyContinue) {
       Write-Host ("OK   {0,-12} {1}" -f $Name, ((& $VersionCommand 2>&1 | Select-Object -First 1) -join ' '))
       $script:pass++
     } else { Write-Host ("MISS {0,-12}" -f $Name); $script:missing++ }
   }
   Check-Tool git { git --version }
   Check-Tool java { java -version }
   Check-Tool javac { javac -version }
   Check-Tool jshell { jshell --version }
   Check-Tool docker { docker --version }
   Check-Tool node { node --version }
   Check-Tool npm { npm --version }
   Check-Tool py { py --version }
   Check-Tool aws { aws --version }
   Check-Tool terraform { terraform version }
   Check-Tool vault { vault version }
   Check-Tool packer { packer version }
   Check-Tool consul { consul version }
   Check-Tool az { az version }
   Check-Tool gcloud { gcloud version }
   Check-Tool confluent { confluent version }
   if (Get-Command docker -ErrorAction SilentlyContinue) {
     if (docker info *> $null) { Write-Host "OK   docker-daemon running" } else { Write-Host "MISS docker-daemon not running"; $missing++ }
   }
   if ($env:JAVA_HOME) { Write-Host "OK   JAVA_HOME    $env:JAVA_HOME" } else { Write-Host "MISS JAVA_HOME"; $missing++ }
   Write-Host "SUMMARY pass=$pass missing=$missing"
   if ($missing -gt 0) { exit 1 } else { exit 0 }
   ```
4. Run the script for your OS and inspect output. Do not paste full output containing sensitive paths into public evidence without review.
5. Save a machine-readable inventory by redirecting output to `preflight-<os>-<date>.txt` under your lab evidence folder (not necessarily Git yet). No secrets are printed by these scripts.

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
chmod +x "$HOME/ecommerce-course/tools/preflight.sh"
"$HOME/ecommerce-course/tools/preflight.sh" | tee "$HOME/ecommerce-course/preflight-$(date +%Y%m%d).txt"
# Windows PowerShell
powershell -ExecutionPolicy Bypass -File "$HOME\ecommerce-course\tools\preflight.ps1" | Tee-Object "$HOME\ecommerce-course\preflight-$(Get-Date -Format yyyyMMdd).txt"
```

## Spoken narration

A preflight script is our medical check-up for the workstation. It prints tool versions, checks Docker, reports JAVA_HOME and counts missing tools. We provide complete bash and PowerShell scripts in the lecture, and you save the output as evidence. The script never prints secrets. If a tool is missing, go back to its installation lecture instead of hiding the error.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

Script lists OK/MISS per tool, Docker daemon state, JAVA_HOME state and SUMMARY pass/missing; exit code 0 when all required tools found, non-zero when missing.

## Pause / checkpoint

Run preflight on your OS; explain one OK line, one MISS line if any, and why no secret is printed.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Script permission denied | Run `chmod +x` or invoke with `bash path`. |
| PowerShell execution blocked | Run with `-ExecutionPolicy Bypass -File` for this script only; do not change machine-wide policy. |
| Docker daemon MISS | Start Docker Desktop; retry. |
| A tool MISS | Install from its L03 lecture; do not fake output. |

## Security and cost implications

Scripts print versions and paths only, never tokens/credentials; review output before screenshots; do not commit environment-specific evidence with usernames unless redacted.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Run preflight and save output; list missing tools and their install lectures.

## Answer key

Expected output has OK/MISS lines and SUMMARY; fix missing tools by revisiting their lectures, not by editing script to hide misses.

## Transition

L03-13 runs the fresh-environment preflight on the primary OS (macOS Apple Silicon) and records evidence.
