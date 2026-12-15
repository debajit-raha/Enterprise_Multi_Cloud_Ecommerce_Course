# L03-07 — Install Python and Virtual Environments for Utility Scripts and Testing

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Install Python 3, create an isolated virtual environment, install a utility dependency inside it, and verify scripts do not rely on system packages.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 unit 7: install Python and virtual environments for utility scripts and testing.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Python
- pip
- venv
- Virtual environment
- requirements.txt

## Architecture explanation

Python is used for small utility scripts and testing helpers, not as a service runtime. Always use a virtual environment so course scripts do not pollute system Python. Pin package versions in a requirements file when scripts are added.

## Exact implementation steps

1. Check if Python already exists: macOS/Linux `python3 --version`; Windows `py --version` or `python --version`.
2. Install if missing:
   - macOS: `brew install python@3.13` or official `https://www.python.org/downloads/macos/`.
   - Windows: `https://www.python.org/downloads/windows/` installer; tick **Add python.exe to PATH**; verify `py --version`.
   - Linux Debian/Ubuntu: `sudo apt update && sudo apt install python3 python3-venv python3-pip`; verify `python3 --version`.
3. Create a project virtual environment and activate it:
   ```bash
   mkdir -p "$HOME/ecommerce-course/python-lab" && cd "$HOME/ecommerce-course/python-lab"
   python3 -m venv .venv
   # macOS/Linux:
   source .venv/bin/activate
   # Windows PowerShell:
   # .venv\Scripts\Activate.ps1
   python --version
   pip --version
   ```
4. Install one controlled package inside the venv and verify:
   ```bash
   python -m pip install --upgrade pip
   python -m pip install requests==2.32.5
   python -c "import requests; print(requests.__version__)"
   ```
   If the exact package version is unavailable, record the installed version; do not use unpinned tooling in course scripts.
5. Create `requirements.txt` containing the pinned package and verify `pip freeze` matches; deactivate with `deactivate`.
6. Do not install Python packages globally. No application code is created.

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
python3 --version   # Windows: py --version
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
python --version; pip --version
python -m pip install requests==2.32.5
python -c "import requests; print(requests.__version__)"
pip freeze > requirements.txt
deactivate
```

## Spoken narration

Python is used only for utility scripts and testing helpers. We install Python 3 if needed, create an isolated virtual environment, install one pinned package inside it and verify the import. We never install random packages globally. The exact Python patch version and package versions must be recorded. At the checkpoint you should show the venv prompt and the package version.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

Python 3 version prints; venv created; prompt shows (.venv); pip belongs to venv; requests imports with reported version; requirements.txt contains pinned package.

## Pause / checkpoint

Show `which python`/`Get-Command python` inside venv and `pip freeze`; explain why system Python is not used.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| python command not found | Use python3 on macOS/Linux or py on Windows; install Python official package. |
| venv activation blocked on Windows | Use `Set-ExecutionPolicy -Scope Process Bypass` only for current session if allowed, or run via `py -m venv` and activate per docs. |
| pip points to system Python | Activate venv and check prompt/sys.executable. |
| Package install blocked | Check proxy/index; record blocker; do not bypass TLS. |

## Security and cost implications

Do not install untrusted packages globally; review scripts; never put API tokens in Python source or requirements files.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Create a venv, install one pinned package, print its version, deactivate and reactivate.

## Answer key

Activation prompt changes; `python -c "import requests; print(requests.__version__)"` prints 2.32.5; `deactivate` restores system shell.

## Transition

L03-08 installs AWS CLI v2 and configures credential profiles and IAM Identity Center SSO login.
