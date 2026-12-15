# L03-01 — Terminal Navigation, Shells, PATH, Profiles, Quoting and Exit Codes

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L01-14 and L02-14
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Use macOS zsh, Windows PowerShell/WSL and Linux bash safely; inspect and change PATH, environment variables, shell profiles, quoting and exit codes.

## Prerequisite check

L01-14 and L02-14. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A building has corridors (folders), signs (PATH), rules for each room (environment variables) and a door log that says whether the last action succeeded (exit code).

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 unit 1: terminal navigation, shells, PATH, environment variables, shell profiles, quoting and exit codes.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Shell
- Terminal
- PATH
- Environment variable
- Shell profile
- Quoting
- Exit code

## Architecture explanation

A terminal runs a shell. zsh is default on macOS, PowerShell and Windows Terminal on Windows, bash/zsh on Linux. PATH is an ordered list of folders searched for commands. Environment variables configure processes; shell profiles apply exports on new shells. Exit code 0 means success and non-zero usually means failure.

## Exact implementation steps

1. Open the terminal: macOS Command+Space > Terminal; Windows Start > Windows Terminal (or PowerShell); Linux terminal or Ctrl+Alt+T.
2. Run the navigation commands for your OS:
   - macOS/Linux: `pwd`, `ls -la`, `cd "$HOME"`, `cd -`, `mkdir -p "$HOME/ecommerce-course"`, `cd "$HOME/ecommerce-course"`.
   - Windows PowerShell: `Get-Location`, `Get-ChildItem -Force`, `Set-Location $HOME`, `Set-Location -`, `New-Item -ItemType Directory -Force "$HOME\ecommerce-course"`, `Set-Location "$HOME\ecommerce-course"`.
3. Print and inspect PATH:
   - macOS/Linux: `echo "$PATH"` and `which -a java`.
   - Windows PowerShell: `$env:Path -split ';'` and `Get-Command java -All`.
4. Set a temporary variable, print it, then test quoting:
   - macOS/Linux: `export COURSE_MODE=local; echo "$COURSE_MODE"; echo 'single quotes keep $COURSE_MODE literal'; echo "double quotes expand $COURSE_MODE"`.
   - Windows PowerShell: `$env:COURSE_MODE="local"; $env:COURSE_MODE; 'single quotes keep $env:COURSE_MODE literal'; "double quotes expand $env:COURSE_MODE"`.
5. Inspect your shell profile:
   - macOS zsh: `ls -la ~/.zshrc ~/.zprofile`.
   - Linux bash: `ls -la ~/.bashrc ~/.profile`.
   - Windows PowerShell: `$PROFILE` and `Test-Path $PROFILE`.
   Do not add lines yet; do not duplicate exports.
6. Test exit codes:
   - macOS/Linux: `true; echo $?` (0); `false; echo $?` (non-zero); `command_that_does_not_exist; echo $?` (127).
   - Windows PowerShell: `$LASTEXITCODE` after `cmd /c exit 0` and `cmd /c exit 5`; for a missing command observe the error and `$?` as False.
7. Confirm your working folder and shell: `pwd`/`Get-Location` and `echo $SHELL` or `$PSVersionTable.PSVersion`.

## Full code references

- README_START_HERE.md
- 00_GOVERNANCE/PROJECT_RULES.md
- 08_COURSE_CONTENT/GLOSSARY.md

No application source code is created in this lecture unless the lecture explicitly provides a complete lab script (preflight scripts are lab scripts, not application code).

## Updated new file tree and file structure

```text
~/ecommerce-course/ (student working folder)
08_COURSE_CONTENT/PART_03/lectures/L03-01-terminal-shell-path.md
```

## Complete commands

```bash
# macOS / Linux
pwd; ls -la; cd "$HOME"; mkdir -p "$HOME/ecommerce-course"; cd "$HOME/ecommerce-course"
echo "$PATH"; which -a java
export COURSE_MODE=local; echo "$COURSE_MODE"
true; echo $?; false; echo $?
# Windows PowerShell
Get-Location; Get-ChildItem -Force; Set-Location $HOME; New-Item -ItemType Directory -Force "$HOME\ecommerce-course"; Set-Location "$HOME\ecommerce-course"
$env:Path -split ';'; Get-Command java -All
$env:COURSE_MODE="local"; $env:COURSE_MODE
$PROFILE; Test-Path $PROFILE
cmd /c exit 0; $LASTEXITCODE; cmd /c exit 5; $LASTEXITCODE
```

## Spoken narration

In this first Part 03 lecture we learn the terminal itself. We move folders, inspect PATH, set a temporary variable and test quoting on macOS, Windows and Linux. We also locate the shell profile and observe exit codes. These basics matter because almost every later failure, such as java not found or Docker not recognised, is a PATH or environment issue. Do not store secrets in a profile file. At the end you should be able to prove where your shell looks for commands.

## On-screen action

- Show the OS-specific terminal UI and prompt.
- Show PATH output and explain order.
- Show single vs double quote result and exit codes.

## Terminal action

- Open Terminal/PowerShell/Linux terminal.
- Run navigation, PATH, quoting and exit-code commands.
- Locate profile file only; do not edit yet.

## Code action

No code changes in this lecture; do not edit profile files until an install lecture instructs exact lines.

## Expected output

You can move to the course folder, print PATH and COURSE_MODE, explain single vs double quotes, locate your shell profile, and observe exit code 0 for success and non-zero for a failing command.

## Pause / checkpoint

Explain why editing PATH affects which `java` is found, and why you must reopen the terminal after changing a profile.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| `command not found` on macOS | Check PATH and profile; reopen terminal after edits. |
| PowerShell says script execution disabled | Do not change execution policy for this lecture; run profile commands manually or ask instructor. |
| Quoting gives unexpected expansion | Use single quotes for literal strings and double quotes when you want variable expansion. |
| Exit code missing in PowerShell | Use `$LASTEXITCODE` after native commands; `$?` is a boolean success flag. |

## Security and cost implications

Do not put passwords, tokens or AWS keys in profile files; never echo secrets in terminal recordings.

## Test evidence

No executable evidence required in workspace; instructor records terminal output on real Mac/Windows/Linux.

## Exercise

Write the command that prints your PATH and the command that checks whether `java` is executable; explain the difference.

## Answer key

macOS/Linux: `echo "$PATH"` and `command -v java` or `which -a java`; PowerShell: `$env:Path -split ';'` and `Get-Command java -All`. They show search folders and resolved executable location.

## Transition

L03-02 installs JDK 21 LTS and verifies JAVA_HOME, java, javac, jshell and JDK switching.
