# L03-14 — Second OS Smoke Check: Windows 11 Preflight and WSL 2 Docker Verification

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Run the PowerShell preflight on Windows 11, verify WSL 2/Docker, record version differences and evidence.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 exit test: second OS smoke check.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Windows 11
- PowerShell
- WSL 2
- Docker Desktop
- Preflight

## Architecture explanation

A macOS result does not prove Windows works. This lecture repeats the preflight on Windows 11, checks WSL 2 for Docker, and documents differences. It can be a smoke check rather than a full clean install if the machine already has tools; record that limitation.

## Exact implementation steps

1. Verify OS and PowerShell:
   ```powershell
   winver
   $PSVersionTable.PSVersion
   ```
   Or `Get-ComputerInfo | Select-Object WindowsProductName, WindowsVersion, OsHardwareAbstractionLayer`.
2. Verify WSL and Docker:
   ```powershell
   wsl --version
   docker --version
   docker compose version
   docker buildx version
   docker info --format '{{.ServerVersion}} {{.OSType}} {{.Architecture}}'
   ```
   If WSL is older than 2.1.5, update using `wsl --update` as administrator and restart.
3. Run preflight script from L03-12:
   ```powershell
   powershell -ExecutionPolicy Bypass -File "$HOME\ecommerce-course\tools\preflight.ps1" | Tee-Object "$HOME\ecommerce-course\preflight-windows-$(Get-Date -Format yyyyMMdd).txt"
   ```
4. Run one real container check if Docker is available: `docker run --rm hello-world`.
5. Record exact versions and differences versus candidates; note whether this is clean install or existing machine. Save evidence.
6. Confirm no secrets/account tokens in output; do not show Windows user profile if considered sensitive.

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
wsl --version
docker --version
docker compose version
docker buildx version
docker info --format '{{.ServerVersion}} {{.OSType}} {{.Architecture}}'
powershell -ExecutionPolicy Bypass -File "$HOME\ecommerce-course\tools\preflight.ps1" | Tee-Object "$HOME\ecommerce-course\preflight-windows-$(Get-Date -Format yyyyMMdd).txt"
docker run --rm hello-world
```

## Spoken narration

A macOS test does not prove Windows works. In this lecture we run the PowerShell preflight on Windows 11, verify WSL 2 and Docker Desktop, run hello-world and save the evidence. We note whether the machine is clean or already has tools. That honesty matters: a smoke check is not the same as a clean install.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

Windows 11/PowerShell/WSL versions print; Docker running; preflight summary; hello-world succeeds; evidence saved; differences documented.

## Pause / checkpoint

Show Windows smoke preflight, WSL/Docker versions and state whether clean-install or existing machine.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| WSL not installed | Run Windows Terminal as admin: `wsl --install`, restart, `wsl --update`. |
| WSL version too old | Update WSL and restart Windows. |
| Docker daemon stopped | Start Docker Desktop; wait Engine running. |
| PowerShell script blocked | Use `-ExecutionPolicy Bypass -File` for this script only. |
| Tool missing | Install using Windows steps from L03-02..09. |

## Security and cost implications

Do not print Windows credentials, tokens or full account identifiers; redact user profile path before public screenshots.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Save Windows preflight output and write two OS differences from macOS.

## Answer key

Windows output has PowerShell/WSL/Docker checks and SUMMARY; differences may include PATH separator, D:\ paths, nvm-windows vs nvm, PowerShell execution policy.

## Transition

L03-15 proves build, unit test and Docker build work without IDE-only state.
