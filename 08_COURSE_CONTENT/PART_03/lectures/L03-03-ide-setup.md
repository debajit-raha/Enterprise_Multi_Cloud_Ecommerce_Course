# L03-03 — Install IntelliJ IDEA Community / VS Code, Plugins, Formatter, Debugger, Test Runner and Terminal Integration

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Install IntelliJ IDEA Community and optional VS Code on macOS, Windows and Linux; configure JDK 21, formatter, debugger, test runner and terminal integration; verify menu paths.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 unit 3: install IDE, plugins, formatters, debugger, test runner and terminal integration.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- IDE
- IntelliJ IDEA
- VS Code
- SDK
- Formatter
- Debugger
- Test runner

## Architecture explanation

IntelliJ IDEA Community is the primary Java IDE. VS Code is optional for CDK TypeScript/React and YAML. IDE configuration must point to JDK 21 and use terminal/build commands so nothing depends on IDE-only state. We do not create an application project yet.

## Exact implementation steps

1. Download IntelliJ IDEA Community from `https://www.jetbrains.com/idea/download/`:
   - macOS Apple Silicon: download `.dmg`, open, drag IntelliJ IDEA CE to Applications, open it, choose **Do not import settings**.
   - Windows: download `.exe`, run, tick **Create Desktop Shortcut** and **Add "bin" folder to the PATH** if offered, Install, Finish, launch.
   - Linux: download `.tar.gz` from the same page, extract to `~/opt/` or use `sudo snap install intellij-idea-community --classic` if Snap is available, launch from bin script/menu.
2. Optional VS Code: install from `https://code.visualstudio.com/` (macOS `.zip`/brew cask `visual-studio-code`, Windows installer, Linux `.deb`/`.rpm`). Do not install unrelated extensions.
3. In IntelliJ, open **Settings/Preferences → Plugins**, verify Marketplace works, and install only the formatter/language plugins you actually use (for example Checkstyle or SonarLint if chosen later). Do not install random plugins.
4. Configure JDK 21 when a project exists: **File → Project Structure → Project → SDK → Add SDK → JDK**, select the Temurin 21 path. For the current empty workspace, verify the JDK is listed under **File → Project Structure → SDKs**.
5. Verify terminal integration: open **View → Tool Windows → Terminal** (macOS `Option+F12`; Windows/Linux `Alt+F12`), run `java -version` in the IDE terminal and confirm 21.x.
6. Verify debugger/test runner UI exists: **Run → Edit Configurations** shows JUnit/Application templates; **Run → Debug** and **Run → Run** menu items are present. Real tests run later in L03-15.
7. Verify formatter: install/select the project formatter in a later project; for now record that no formatter config exists yet. Do not claim formatting works until a project file is formatted and diff checked.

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
# macOS optional CLI install
brew install --cask intellij-idea-ce || true
# Verify JDK visible to shell and IDE
java -version
# Inside IntelliJ Terminal (View > Tool Windows > Terminal)
java -version
# Optional VS Code
code --version  # only if VS Code CLI is installed
```

## Spoken narration

In this lecture we install the IDE and configure it to see JDK 21. We verify terminal integration, debugger and test runner menus, and optional VS Code for TypeScript and YAML work. We do not create an application project yet. The important rule is that the IDE is a convenience, not the source of truth: the terminal must still build and test later. Record the exact IDE version and JDK path on your machine.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

IntelliJ launches; JDK 21 visible in SDKs/terminal; Plugins and terminal windows open; optional VS Code launches. No project/test yet.

## Pause / checkpoint

Show IntelliJ SDKs list/terminal reporting 21.x and the Run/Debug configuration menu. Explain why no project code exists yet.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| IntelliJ cannot find JDK 21 | Add SDK manually from Temurin 21 path; do not use bundled JBR as project SDK. |
| IDE terminal shows wrong Java | Fix shell PATH/JAVA_HOME from L03-02, reopen IDE. |
| VS Code `code` command missing | Open VS Code Command Palette → Shell Command: Install 'code' command (macOS/Linux) or use the full UI. |
| Plugin marketplace blocked | Do not bypass proxy/TLS; record network/proxy issue for L03-10. |

## Security and cost implications

Install IDE plugins only from official marketplace; never store credentials or tokens in project files.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

List your IDE version, JDK path and three menu paths you verified.

## Answer key

Record Help → About version, Project Structure → SDK path to Temurin 21, and Terminal/Run/Debug menu paths.

## Transition

L03-04 installs Git and configures identity, SSH authentication/signing, branches, remotes, tags, rebase and conflict recovery.
