# L03-11 — IDE Navigation and Console Click-by-Click Setup; Verify Menu Items and Project SDK

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Navigate IntelliJ IDEA/VS Code menus by click path, verify JDK 21 project SDK, terminal, run/debug/test configuration and formatter setup.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 unit 11: IDE navigation and console click-by-click setup; verify each menu item and project SDK.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Project Structure
- SDK
- Run Configuration
- Debug
- Terminal
- Formatter

## Architecture explanation

This lecture demonstrates exact IDE menus. No application project exists yet, so some project-level checks are shown as expected future actions and marked NOT_READY where no code exists. We verify JDK 21 selection and IDE capabilities now.

## Exact implementation steps

1. Open IntelliJ IDEA CE.
2. macOS menu bar vs Windows/Linux menu bar: open **File → Project Structure** (macOS `Cmd+;`, Windows/Linux `Ctrl+Alt+Shift+S` is Settings; use menu exact names; shortcut may vary). Select **Project → SDK → Add SDK → JDK**, choose the Temurin 21 path from L03-02. Select **SDKs** list and confirm JDK 21 appears. Click **Apply**, **OK**.
3. Open **View → Tool Windows → Terminal**; run `java -version`, confirm 21.x. If wrong, fix shell PATH/JAVA_HOME and reopen IDE.
4. Open **File → Settings/Preferences → Build, Execution, Deployment → Build Tools → Gradle**; later when project exists set Gradle JVM to JDK 21 and use wrapper. Record current state as NOT_CREATED.
5. Open **Run → Edit Configurations**; confirm Application/JUnit templates exist. No real run yet.
6. Open **File → Settings/Preferences → Editor → Code Style**; show formatter settings location. Do not claim formatting until a project file is formatted and diff reviewed in a later Part.
7. Optional VS Code click path: **File → Open Folder** (later project), **View → Terminal**, **Run and Debug → create launch.json** later; **Extensions** view. Do not install unrelated extensions.
8. Capture screenshots of menus and JDK 21 entry; ensure no tokens/account IDs are visible.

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
# Verify from IDE terminal after opening View > Tool Windows > Terminal
java -version
javac -version
# Verify project SDK path from shell (macOS example)
/usr/libexec/java_home -V
```

## Spoken narration

In this lecture we click through the IDE menus and verify the project SDK, terminal, run/debug configuration templates and formatter locations. Because the application repository is not created yet, some project-specific steps are marked not ready. We do not pretend a Gradle project or test exists. The goal is that every learner can find the same menu path on macOS, Windows or Linux and show JDK 21 in the IDE.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

Menu paths shown; JDK 21 listed in SDKs and IDE terminal; Run/Debug configurations visible; project-specific Gradle/formatter steps marked NOT_READY until repo exists.

## Pause / checkpoint

Show the SDK 21 selection screen and IDE terminal output; state which items are NOT_READY because no repo exists.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Menu name differs by version | Use Help/Search action (`Cmd/Ctrl+Shift+A`) and search Project Structure/SDK. |
| Terminal shows another JDK | Fix shell PATH/JAVA_HOME; restart IDE. |
| No Application configuration template | Normal before project exists; use Run Configuration later. |
| Gradle JVM option missing | Project/Gradle integration not configured until repo exists. |

## Security and cost implications

Screenshot only menu/JDK path; no credentials, tokens, account IDs or personal paths containing sensitive names.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Write the click path to add a JDK, open terminal and open Run Configurations on your OS.

## Answer key

File → Project Structure → SDKs → Add SDK → JDK; View → Tool Windows → Terminal; Run → Edit Configurations.

## Transition

L03-12 creates the machine-readable tool inventory and preflight script.
