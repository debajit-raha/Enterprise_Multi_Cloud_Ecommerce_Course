# L03-02 — Install JDK 21 LTS; Verify JAVA_HOME, jshell, javac and Multiple JDK Switching; JDK 25 Compatibility Test

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Install Temurin JDK 21 LTS on macOS, Windows and Linux; verify java, javac, jshell and JAVA_HOME; switch between JDK 21 and JDK 25; test JDK 25 compatibility without making it primary.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 unit 2: install JDK 21, verify JAVA_HOME, jshell, javac and multiple JDK switching; test JDK 25 compatibility.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- JDK
- JRE
- JAVA_HOME
- javac
- jshell
- Temurin
- Toolchain
- JDK switching

## Architecture explanation

The application services use Java 21 LTS because Spring Boot 4.2 supports Java 17-27, Gradle 9.9.4 runs on JVM 17-27 and AWS SDK Java v2 declares full support on Java 21. JDK 25 is an upgrade lab only; installing it separately lets us test compatibility without changing the primary JAVA_HOME.

## Exact implementation steps

1. macOS Apple Silicon:
   ```bash
   command -v brew || /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   brew install --cask temurin@21
   brew install --cask temurin@25
   /usr/libexec/java_home -V
   export JAVA_HOME=$(/usr/libexec/java_home -v 21)
   echo 'export JAVA_HOME=$(/usr/libexec/java_home -v 21)' >> ~/.zshrc
   echo 'export PATH="$JAVA_HOME/bin:$PATH"' >> ~/.zshrc
   source ~/.zshrc
   ```
   If a previous JAVA_HOME line exists, replace it instead of adding a duplicate. Expected `java -version` reports 21.x via `brew info --cask temurin@21`.
2. Windows 11: open `https://adoptium.net/temurin/releases/?version=21`, download Windows x64 MSI/JDK, run installer, on Custom Setup enable **Add to PATH** and **Set JAVA_HOME variable**, Install, Finish. Repeat for version 25 if doing compatibility lab. Reopen PowerShell and run `java -version`, `javac -version`, `jshell --version`, `$env:JAVA_HOME`, `where.exe java`.
3. Linux (Debian/Ubuntu example): download the Temurin 21 `.deb` from `https://adoptium.net/temurin/releases/?version=21`, run `sudo apt install ./temurin-21-jdk_*.deb`, then `sudo update-alternatives --config java` and `sudo update-alternatives --config javac`; or install standalone tarball and export JAVA_HOME in `~/.bashrc`/`~/.zshrc`.
4. Verify exactly:
   ```bash
   java -version
   javac -version
   jshell --version
   echo "$JAVA_HOME"       # PowerShell: $env:JAVA_HOME
   ```
   All should report 21.x and JAVA_HOME should point to the JDK 21 folder.
5. JDK 25 compatibility test: set a *temporary* JAVA_HOME/PATH to JDK 25 for one terminal session only, run `java -version`, `javac -version`, and later Gradle/Spring Boot test when repo exists; then restore JDK 21. Do not edit the primary JAVA_HOME to 25 until proof and decision update.
6. If a command still resolves 25/24, run `which -a java` (Windows `where.exe java`), fix PATH/JAVA_HOME order, reopen terminal and retest.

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
# macOS verify
/usr/libexec/java_home -V
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
java -version; javac -version; jshell --version
# Windows PowerShell verify
java -version; javac -version; jshell --version; $env:JAVA_HOME; where.exe java
# Linux verify
java -version; javac -version; jshell --version; echo "$JAVA_HOME"
```

## Spoken narration

We install JDK 21 LTS as the primary runtime and JDK 25 separately for an upgrade experiment. We verify java, javac, jshell and JAVA_HOME. We also show how to switch between JDKs safely without breaking the primary configuration. The application services use Java 21, not 25, because the AWS SDK fully supports Java 21 and Spring Boot 4.2 supports the Java 17 to 27 range. Record the exact version output on your machine.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

java, javac and jshell report 21.x; JAVA_HOME points to Temurin/JDK 21; multiple JDKs listed; JDK 25 can be switched temporarily and restored to 21.

## Pause / checkpoint

Show JAVA_HOME and `java -version`; explain why JDK 25 is only an upgrade lab candidate.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Java 21 not found in /usr/libexec/java_home | Check `brew info --cask temurin@21` and reinstall cask. |
| Windows JAVA_HOME empty | Re-run MSI and enable Set JAVA_HOME variable, or set user env variable and reopen terminal. |
| Wrong Java on Linux | Use `update-alternatives` or export JAVA_HOME for the current shell. |
| jshell missing | Use a JDK, not a JRE; reinstall JDK 21 package. |

## Security and cost implications

Do not paste tokens, passwords, keys or real customer data into terminal or screenshots.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Record the exact output of java, javac, jshell and JAVA_HOME on your OS.

## Answer key

All three commands report 21.x and JAVA_HOME points to JDK 21; switching to JDK 25 is temporary and restored afterwards.

## Transition

L03-03 installs IntelliJ IDEA Community and optional VS Code with plugins, formatter, debugger, test runner and terminal.
