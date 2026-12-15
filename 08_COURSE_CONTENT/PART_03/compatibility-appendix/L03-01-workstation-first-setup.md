# L03-01 — First Workstation Setup on macOS and Windows

- Status: **PILOT — AGENT REVIEWED; RECORDING DRAFT (not yet recorded on clean macOS/Windows)**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Course blueprint allocation: Part 03 (18 planned units), lecture L03-01 of 18
- Prerequisites: L01-01 to L01-14 and L02 completion (or instructor approval to use this as a style pilot)
- Code implemented by this lecture: **NONE** — tool installation only
- Source of truth: this file, `../PART_BRIEF.md`, `../RESOURCE_MAP.md`, `03_COMPATIBILITY/`, `tools-versions.yaml`
- Compatibility status: **CANDIDATE / BLOCKED for proof** — do not say a version is verified unless the instructor runs the commands and saves evidence

## Purpose

By the end of this lecture, a learner can install and verify the first five workstation tools on
macOS Apple Silicon or Windows 11: Git, Eclipse Temurin JDK 21 LTS, IntelliJ IDEA Community, Docker
Desktop and Docker Compose. The learner can show the exact command output for each tool and can
explain why the course installs these tools before writing application code.

## Prerequisite check

1. You have a macOS 13+ Apple Silicon Mac or Windows 11 x86_64 PC with at least 8 GB RAM
   (Windows WSL 2 requires 8 GB; macOS Docker Desktop requires at least 4 GB, 8 GB recommended).
2. You have administrator permission to install software, or your instructor has pre-installed the
   tools.
3. You have read `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` and you can say "CANDIDATE means not
   yet proven on this machine".
4. You have at least 15 GB of free disk space for the JDK, IDE and Docker images.

If a prerequisite is missing, do not skip it; write it in the troubleshooting table and continue
only when the tool is installed or the instructor approves a pre-installed machine.

## Story

A chef does not start cooking before the kitchen has clean water, a working stove and a safe knife.
In this lecture we prepare the kitchen: Git records our work, Java 21 LTS runs our Spring Boot services,
IntelliJ is our workbench, and Docker gives us a private practice kitchen for databases, Kafka and
other real local services. We do not cook the first dish yet. We prove that every tool answers when
we call it.

## Where the analogy is not exact

A kitchen has physical tools; a developer workstation has programs that depend on paths, versions
and licences. Installing IntelliJ does not install Java for you, and installing Docker Desktop does
not prove that Compose files work. We therefore verify each tool separately with a terminal command
and record the exact version output. The analogy also does not replace the compatibility matrix:
Docker Desktop has commercial licence rules, and Java 21 LTS must be a compatible distribution.

## Technical mapping

| Story element | Real component | Why it is first |
|---|---|---|
| Notebook and version history | Git | Records every change and enables safe experiments |
| Kitchen power supply | Eclipse Temurin JDK 21 LTS | Compiles and runs Java; Spring Boot 4.2 supports Java 17-27 |
| Workbench and layout | IntelliJ IDEA Community | Edits, runs, debugs and tests the projects |
| Private practice kitchen | Docker Desktop + Docker Compose | Runs real PostgreSQL, Kafka, Keycloak, MinIO and other local services |
| Recipe card and measurements | `JAVA_HOME`, `PATH`, version commands | Prevents "it works in my IDE only" problems |

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- **Terminal** — the text window where you type commands.
- **PATH** — the list of folders the operating system searches when you type a command.
- **JAVA_HOME** — the environment variable that points to the installed JDK folder.
- **JDK** — Java Development Kit: compiler (`javac`) plus runtime (`java`) and tools.
- **Temurin** — Eclipse Adoptium's free OpenJDK distribution.
- **IDE** — Integrated Development Environment; here IntelliJ IDEA Community.
- **Docker image / container** — a packaged program and a running copy of that package.
- **Compose** — Docker's tool that starts several containers from one YAML file.
- **WSL 2** — Windows Subsystem for Linux version 2, the recommended Docker Desktop backend on Windows.

## Architecture explanation

The architecture requires Java 21 LTS and Spring Boot 4.2.0 as candidates, with Gradle 9.9.4 as the
build tool later. In this first lecture we install only the base tools: Git, JDK 21 LTS, IntelliJ and
Docker Desktop with Compose. Gradle and Maven are installed later through a pinned wrapper and
distribution when the project skeleton exists; never install an unpinned global Gradle in the
middle of this lesson. Terraform, Node.js, Python, AWS CLI, Confluent CLI, Vault, Packer and Consul
CLI belong to later Part 03 lectures and are not installed here.

The class flow is: install → verify with a command → record the output → stop at a checkpoint. This
is why every step below has an exact click path or a command, an expected output, and a recovery
path if the output is different.

## Exact implementation steps

### Step 0 — Open the correct terminal

**macOS**

1. Press `Command + Space`, type `Terminal`, press `Enter`.
2. Or open **Finder → Applications → Utilities → Terminal**.
3. Run `pwd` and confirm you see your home folder (`/Users/<your-name>`).

**Windows**

1. Click **Start**, type `Windows Terminal`, and open it. If Windows Terminal is not installed,
   open **Start → PowerShell**.
2. Use a normal user terminal for checks; use **Run as administrator** only for the WSL 2 one-time
   installation.
3. Run `Get-Location` and confirm you see your user profile (`C:\Users\<your-name>`).

### Step 1 — Install Git

**macOS**

1. In Terminal run:

   ```bash
   xcode-select --install
   ```

2. In the dialog click **Install**, accept the licence, and wait for completion.
3. Verify:

   ```bash
   git --version
   ```

   Expected shape: `git version 2.x` (Apple Command Line Tools may provide a different 2.x
   version than the standalone Git download; record the exact output).

**Windows**

1. Open `https://git-scm.com/download/win` in a browser.
2. Download the **64-bit Git for Windows Setup** installer.
3. Double-click the `.exe`. On each installer page use these choices:
   - Licence: click **Next**.
   - Select Destination Location: keep default, click **Next**.
   - Select Components: keep defaults, click **Next**.
   - Select Start Menu Folder: keep default, click **Next**.
   - Choosing the default editor: choose **Use Visual Studio Code** if installed, otherwise
     **Use Notepad**, click **Next**.
   - Initial branch name: choose **Let Git decide** (or set `main`), click **Next**.
   - Adjusting your PATH environment: choose **Git from the command line and also from 3rd-party
     software**, click **Next**.
   - HTTPS transport: keep **Use the OpenSSL library**, click **Next**.
   - Line ending conversions: choose **Checkout as-is, commit Unix-style line endings**, click
     **Next**.
   - Terminal emulator: choose **Use MinTTY**, click **Next**.
   - Default `git pull` behaviour: keep default, click **Next**.
   - Credential helper: choose **Git Credential Manager**, click **Next**.
   - Extra options: keep defaults, click **Next**.
   - Click **Install**, then **Finish**.
4. Close and reopen Windows Terminal. Verify:

   ```powershell
   git --version
   ```

   Expected shape: `git version 2.x.windows.1` (wording of installer pages can vary slightly by
   Git release; choose the equivalent options and record the exact version).

### Step 2 — Install Eclipse Temurin JDK 21 LTS

**macOS Apple Silicon**

1. Check whether Homebrew is installed:

   ```bash
   command -v brew || true
   ```

   If no path is printed, install Homebrew using the official command from `https://brew.sh`:

   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

   On Apple Silicon, add Homebrew to zsh if the installer asks you to (these lines may already
   exist; insert only if missing):

   ```bash
   echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
   eval "$(/opt/homebrew/bin/brew shellenv)"
   ```

   Then install the pinned Java 21 cask:

   ```bash
   brew install --cask temurin@21
   ```

   If the cask asks for your password, enter your Mac login password. The cask installs a `.pkg`
   and places the JDK under `/Library/Java/JavaVirtualMachines`.
2. Verify all installed JDKs:

   ```bash
   /usr/libexec/java_home -V
   ```

   Expected: a line containing `temurin-21` (or `Eclipse Temurin 21`). If you see only a different JDK, install the Temurin cask again and check the path.
3. Set `JAVA_HOME` for zsh. Check whether the line already exists before appending:

   ```bash
   grep -n 'JAVA_HOME' ~/.zshrc || true
   ```

   If no line exists, insert exactly these two lines:

   ```bash
   echo 'export JAVA_HOME=$(/usr/libexec/java_home -v 21)' >> ~/.zshrc
   echo 'export PATH="$JAVA_HOME/bin:$PATH"' >> ~/.zshrc
   ```

   If an older `JAVA_HOME` line exists, replace that line in `~/.zshrc` with the new line; do not
   keep two conflicting `JAVA_HOME` exports. Then load the file:

   ```bash
   source ~/.zshrc
   ```
4. Verify:

   ```bash
   echo "$JAVA_HOME"
   java -version
   javac -version
   ```

   Expected: `JAVA_HOME` points to a Temurin 21 folder; `java -version` and `javac -version`
   report `21.x`. If the shell still uses an older JDK, close the terminal, reopen it and run
   `source ~/.zshrc` again.

**Windows 11**

1. Open `https://adoptium.net/temurin/releases/?version=21` in a browser.
2. Select **Version 25**, **Operating System Windows**, **Architecture x64**, **Package Type MSI**,
   **JDK**, then download the `.msi` file.
3. Double-click the `.msi`. Click **Next**.
4. On **Custom Setup**, enable these features (click the small icon and choose **Will be installed
   on local hard drive** if needed):
   - **Add to PATH**
   - **Set JAVA_HOME variable**
   - Keep **Associate .jar files** enabled if you want double-click `.jar` support.
   Click **Next**.
5. Click **Install**, wait, click **Finish**.
6. Close and reopen Windows Terminal. Verify in PowerShell:

   ```powershell
   java -version
   javac -version
   $env:JAVA_HOME
   where.exe java
   ```

   Expected: `java` and `javac` report `21.x`; `JAVA_HOME` points to an Eclipse Adoptium JDK 21 LTS
   folder; `where.exe java` shows that same folder first.
7. If `JAVA_HOME` is empty, open **System Properties → Environment Variables**, add a user variable
   named `JAVA_HOME` pointing to the installed JDK folder (find it with
   `Get-ChildItem 'C:\Program Files\Eclipse Adoptium'`), add `%JAVA_HOME%\bin` to `Path`, then
   reopen the terminal. Do not copy a path from another computer.

### Step 3 — Install IntelliJ IDEA Community

**macOS**

1. Open `https://www.jetbrains.com/idea/download/` in a browser.
2. Under **IntelliJ IDEA Community Edition**, choose **macOS Apple Silicon (.dmg)** and download it.
3. Double-click the downloaded `.dmg`.
4. In the window, drag **IntelliJ IDEA CE** into **Applications**.
5. Open **Finder → Applications**, double-click **IntelliJ IDEA CE**.
6. If macOS asks “IntelliJ IDEA CE is an app downloaded from the Internet”, click **Open**.
7. In the first-run dialog choose **Do not import settings**, choose your theme, and click **Continue**. Button wording can vary slightly by IntelliJ version; choose the equivalent option.
8. Do not create a project yet. We only verify the IDE opens. When the project is created in a later lecture, choose **File → Project Structure → Project → SDK** and select Temurin 21.

**Windows**

1. Open `https://www.jetbrains.com/idea/download/`.
2. Under **IntelliJ IDEA Community Edition**, choose **Windows (.exe)** and download it.
3. Double-click the downloaded `.exe`, click **Next**.
4. Keep the default install location, click **Next**.
5. On **Installation Options**, tick **Create Desktop Shortcut**, **Update context menu**, and
   **Add "bin" folder to the PATH** if available; click **Next**.
6. Click **Install**, wait, click **Finish** (leave **Run IntelliJ IDEA** ticked if you want).
7. In the first-run dialog choose **Do not import settings**, choose a theme, click **Continue**. Button wording can vary slightly by IntelliJ version; choose the equivalent option.
8. Do not create a project yet. We only verify the IDE opens. When the project is created in a later lecture, choose **File → Project Structure → Project → SDK** and select Temurin 21.

### Step 4 — Install Docker Desktop and verify Compose

**macOS Apple Silicon**

1. Download the Apple Silicon installer from the official page:
   `https://desktop.docker.com/mac/main/arm64/Docker.dmg` (or open
   `https://docs.docker.com/desktop/setup/install/mac-install/` and click the Apple silicon button).
2. Double-click `Docker.dmg` and drag **Docker** into **Applications**.
3. Open **Applications → Docker**.
4. Click **Accept** on the Docker Subscription Service Agreement. Docker Desktop starts.
5. Wait until the Docker Desktop status says **Engine running**.
6. Open Terminal and verify:

   ```bash
   docker --version
   docker compose version
   docker run --rm hello-world
   ```

   Expected: a Docker version line, a Compose version line, and a container message containing
   **Hello from Docker!** If `hello-world` downloads an image, that is the real container test.

**Windows 11 (WSL 2 backend)**

1. Open **Start → Windows Terminal** as administrator once, and check WSL:

   ```powershell
   wsl --version
   ```

   If WSL is missing or older than 2.1.5, run:

   ```powershell
   wsl --install
   wsl --update
   ```

   Restart Windows if the installer asks you to.
2. Download the installer:
   `https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe` (or open
   `https://docs.docker.com/desktop/setup/install/windows-install/` and use the Windows x86_64
   download).
3. Double-click `Docker Desktop Installer.exe`.
4. Keep **Use WSL 2 instead of Hyper-V** selected on the Configuration page (or choose **WSL 2**
   from the backend options in newer versions). Use the **per-user** installation option if the
   installer offers it; it does not require administrator privileges for normal use.
5. Click through the wizard, wait for installation, click **Close**.
6. Start **Docker Desktop** from the Start menu.
7. Click **Accept** on the subscription service agreement.
8. Wait until Docker Desktop says **Engine running**.
9. Open **Windows Terminal → PowerShell** and verify:

   ```powershell
   docker --version
   docker compose version
   docker run --rm hello-world
   ```

   Expected: version lines and **Hello from Docker!**.

**Licensing warning for both operating systems:** Docker Desktop is free for personal use,
education, non-commercial open source and small businesses under the stated limits; larger
enterprises and government users need a paid subscription. If you are recording a corporate course,
check your organisation's Docker Desktop licence first. The course can also use a compatible Linux
Docker Engine in CI or a Linux VM as an alternative, but that is a different setup.

### Step 5 — Create a clean working folder and final verification

**macOS**

```bash
mkdir -p "$HOME/ecommerce-course"
cd "$HOME/ecommerce-course"
pwd
git --version
java -version
javac -version
docker --version
docker compose version
```

**Windows PowerShell**

```powershell
New-Item -ItemType Directory -Force "$HOME\ecommerce-course" | Out-Null
Set-Location "$HOME\ecommerce-course"
Get-Location
git --version
java -version
javac -version
docker --version
docker compose version
```

No application code is created. Stop here. Gradle wrapper, Terraform, Node.js, AWS CLI, Confluent CLI, Vault, Packer and Consul CLI are later Part 03 lectures; L03-02 is the AWS SDK Java v2 compatibility check.

## Full code references

- `03_COMPATIBILITY/RESEARCH_java_spring_boot_gradle.md` (exists)
- `03_COMPATIBILITY/RESEARCH_docker_compose.md` (exists)
- `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv` (exists)
- `tools-versions.yaml` (exists)
- `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` (exists)
- `08_COURSE_CONTENT/GLOSSARY.md` (exists)
- Application code: `NOT CREATED` — this lecture installs tools only.

## Updated new file tree and file structure

```text
08_COURSE_CONTENT/
  PART_03/
    PART_BRIEF.md
    INSTRUCTOR_MANUAL.md
    RESOURCE_MAP.md
    LECTURE_INDEX.csv
    lectures/
      L03-01-workstation-first-setup.md   ← this file
08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md
03_COMPATIBILITY/
  RESEARCH_java_spring_boot_gradle.md
  RESEARCH_docker_compose.md
  COMPATIBILITY_MATRIX.csv
tools-versions.yaml
```

## Complete commands

```bash
# macOS only
xcode-select --install
brew install --cask temurin@21
/usr/libexec/java_home -V
grep -n 'JAVA_HOME' ~/.zshrc || true
echo 'export JAVA_HOME=$(/usr/libexec/java_home -v 21)' >> ~/.zshrc
echo 'export PATH="$JAVA_HOME/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
mkdir -p "$HOME/ecommerce-course"
cd "$HOME/ecommerce-course"
git --version
java -version
javac -version
docker --version
docker compose version
docker run --rm hello-world
```

```powershell
# Windows PowerShell only
wsl --version
git --version
java -version
javac -version
$env:JAVA_HOME
where.exe java
New-Item -ItemType Directory -Force "$HOME\ecommerce-course" | Out-Null
Set-Location "$HOME\ecommerce-course"
Get-Location
docker --version
docker compose version
docker run --rm hello-world
```

## Spoken narration

Welcome to Part 03, lecture one. In this lesson we prepare the first version of your developer
workstation on macOS or Windows. We are not writing application code yet; we are installing and
proving five base tools: Git, Eclipse Temurin JDK 21 LTS, IntelliJ IDEA Community, Docker Desktop and
Docker Compose. We install Java 21 LTS because Spring Boot 4.2 supports Java 17 through 27, Gradle 9.9.4 runs on Java 21, and AWS SDK for Java v2 fully supports Java 21
is the current LTS candidate. We install Docker because our local stack must run real services such
as PostgreSQL and Kafka, not fake ones. On macOS use Terminal and on Windows use Windows Terminal
or PowerShell; follow the track for your operating system and do not mix commands from the other
track. At the end, every learner must show the version commands and the Hello from Docker message.
If your output differs, stop at the troubleshooting table before moving to the next lecture. These
versions are candidates until we record real command output on your machine.

## On-screen action

- Slide 1: the five tools and why each one exists.
- Slide 2: expected `java -version`, `git --version`, `docker --version`, `docker compose version` outputs as a checklist (not as proof).
- Slide 3: show `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv` rows for Java and Docker and highlight `CANDIDATE`.
- Slide 4: show the official URLs for Git, Adoptium, JetBrains and Docker Desktop.
- For the live demo, switch between the macOS and Windows track clearly; show the exact installer screen described in the steps.

## Terminal action

- Open Terminal (macOS) or Windows Terminal/PowerShell (Windows).
- Run `pwd` / `Get-Location` before installation.
- Install Git, JDK 21 LTS, IntelliJ and Docker Desktop using the steps above.
- Run the final verification commands and leave the output visible for the camera.
- Record the exact output in your course lab notes; do not paste secrets or account IDs.

## Code action

No application code is created in L03-01. Only two configuration lines may be inserted into
`~/.zshrc` on macOS:

```bash
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
```

If an older `JAVA_HOME` line already exists, replace that line; do not add a conflicting duplicate.
On Windows, if `JAVA_HOME` is missing, add the user environment variable through System Properties.
No application source file, Java class or Dockerfile is created here.

## Expected output

```text
git version 2.50.x

openjdk version "21.x" ...
javac 21.x

Docker version 29.x (or the version you installed)
Docker Compose version v5.x (or the version bundled with Docker Desktop)

Hello from Docker!
This message shows that your installation appears to be working correctly.
```

Exact version numbers may differ; what matters is that each command resolves, Java is 21.x, Docker
is running, Compose answers, and `hello-world` runs. Record the actual versions, not the sample
text above. On macOS, `docker --version` may show the desktop-bundled version; also record
`defaults read /Applications/Docker.app/Contents/Info.plist CFBundleShortVersionString` for the
Docker Desktop app version.

## Pause / checkpoint

Before continuing, show the class these five answers:

1. Which command proves Git is installed?
2. Which command proves Java 21 LTS is the active JDK?
3. Where is `JAVA_HOME` on your OS?
4. Which command proves Docker Compose is installed?
5. What message proves Docker can run a real container?

If any answer is missing, do not start the next lecture.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| `java -version` shows 17, 21 or 24 instead of 25 | Run `/usr/libexec/java_home -V` on macOS or `where.exe java` on Windows; fix `JAVA_HOME`/`PATH` and reopen the terminal. Do not continue with the wrong JDK. |
| `JAVA_HOME` is empty on Windows | Re-run the Temurin MSI and enable **Set JAVA_HOME variable**, or add the user variable in System Properties and reopen the terminal. |
| `git: command not found` after Mac install | Wait for `xcode-select --install` to finish; reopen Terminal; verify with `xcode-select -p`. |
| Docker Desktop says engine not running | Open Docker Desktop, wait for **Engine running**, sign in only if your installation requires it, then retry `docker --version` and `docker run --rm hello-world`. |
| Windows Docker asks for WSL update | Run `wsl --version`; if older than 2.1.5 run `wsl --install` and `wsl --update` as administrator, then restart Windows. |
| Docker Desktop licence prompt or commercial-use question | Read the subscription terms; education/personal use is free under the official terms, larger enterprises/government need a paid plan. Ask your organisation before recording. |
| `hello-world` fails to pull | Check internet/proxy/DNS; do not use a fake output. Record the error, fix connectivity, or mark the checkpoint `BLOCKED`. |
| IntelliJ opens but no JDK appears | Add the JDK in IntelliJ: **File → Project Structure → SDKs → Add SDK → JDK**, select the Temurin 21 path, then choose it for the project. |

## Security and cost implications

- Do not paste passwords, tokens, AWS keys or personal data into the terminal while recording.
- Use your own learner account; do not use a production or shared admin account.
- Docker images consume disk space; `docker run --rm` removes the container after the test.
- Docker Desktop has licensing rules described in the official docs; verify before corporate use.
- No cloud resource and no cloud bill are created in this lecture.

## Test evidence

The workspace has **not** run this lesson on a clean macOS or Windows machine. The instructor must
record the actual terminal outputs and save them as evidence before marking the lesson
`RECORDING_READY` or `LOCALLY_VERIFIED`.

Current local environment known from COMP-01: macOS 27.2.1 arm64, Homebrew OpenJDK 21.0.13.1 available (local machine also has Java 25.0.2, but the course primary is Java 21 LTS), Docker Desktop 4.45.0 / Engine 28.3.3 / Compose v2.39.2 (older than candidate pins). The
lesson installs the candidate Temurin 21 and current Docker Desktop; record the versions actually
installed.

## Exercise

Explain why this lecture installs Java 21 LTS and Docker, but does not install Gradle or Terraform yet.
Also write the five verification commands you will show at the checkpoint.

## Answer key

Java 21 LTS is the JDK needed to compile and run the Spring Boot services and is fully supported by AWS SDK for Java v2, and Docker is needed to run
real local services. Gradle is installed later through a pinned wrapper when the repository exists,
and Terraform is installed in a later Part 03/Part 06 lesson; installing global unpinned versions
now would bypass the compatibility process. Verification commands: `git --version`,
`java -version`, `javac -version`, `docker --version`, `docker compose version`, plus
`docker run --rm hello-world` and the OS-specific `JAVA_HOME` check.

## Transition

L03-02 checks AWS SDK for Java v2 and Spring Cloud AWS compatibility. Later Part 03 units install the Gradle wrapper, Terraform, Node.js, AWS CLI v2, Confluent CLI and the preflight script. Do not start L03-02 until the L03-01 checkpoint passes on your OS.


## Pilot review notes (agent, 2026-12-15)

Reviewed for macOS Apple Silicon and Windows 11 clarity. Clarifications applied in this revision:

1. Added the exact Homebrew installation command and Apple Silicon shellenv lines instead of saying "install Homebrew".
2. Made Git version expectations version-tolerant because Apple Command Line Tools and Git for Windows versions vary.
3. Added the exact JDK failure recovery: check `/usr/libexec/java_home -V` and `where.exe java`; reopen terminal after PATH changes.
4. Added a note that IntelliJ button wording varies by version and the exact SDK selection path for the next lecture.
5. Added Docker Desktop app-version capture on macOS in addition to `docker --version`.
6. Kept the honest warning that this pilot has not been recorded or verified on a clean Mac or Windows machine.

Remaining before recording-ready: record actual macOS and Windows terminal outputs, confirm Docker
Desktop licensing for the course audience, and verify the installer screens on the recording date.
