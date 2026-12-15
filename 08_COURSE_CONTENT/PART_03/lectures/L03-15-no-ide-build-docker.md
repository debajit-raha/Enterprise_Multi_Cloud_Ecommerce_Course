# L03-15 — Build, Unit Test and Docker Build Without IDE-Only State

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Explain and prepare terminal-only build/test/Docker build proof after repository bootstrap; identify NOT_READY items honestly.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 exit test: build, unit test and Docker build work without IDE-only state.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Gradle Wrapper
- Unit test
- Docker build
- CI parity
- NOT_READY

## Architecture explanation

IDE-only success is not reproducible. The application repository is not created yet (REPO-01/APP-01 later), so real build/test/Docker commands are NOT_READY in this turn; this lecture defines exact commands and expected evidence to run after the repo exists. We also verify Docker build works with a tiny controlled proof only if instructor approves a learning proof image; do not create app code.

## Exact implementation steps

1. Verify prerequisites: `java -version` is 21.x, `docker --version` works, `git --version` works. If not, return to L03-02/L03-05.
2. After REPO-01 creates the application repo, open a fresh terminal (not IDE terminal) in the repo root and run:
   ```bash
   ./gradlew --version
   ./gradlew clean test
   ```
   Expected: wrapper uses Gradle 9.9.4 candidate and tests pass; evidence saved.
3. Docker build proof when a Dockerfile exists in the approved repo:
   ```bash
   docker build -t ecom-local-proof:dev .
   docker run --rm ecom-local-proof:dev --version
   ```
   Do not invent a Dockerfile in Part 03. If none exists, mark Docker build proof `NOT_READY — repo/image not created`.
4. Optional instructor-approved tiny Dockerfile proof in a temp folder outside the repo only if explicitly approved; record Dockerfile contents and output; never commit it as app code.
5. Compare IDE run vs terminal run: use the same JDK 21, Gradle wrapper and environment; if IDE passes but terminal fails, fix PATH/IDEA SDK before recording.
6. Capture `java -version`, `./gradlew --version`, test report path, `docker images` and build output; mark repo-dependent steps `NOT_READY` until repository exists.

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
git --version
docker --version
# After repository exists:
./gradlew --version
./gradlew clean test
docker build -t ecom-local-proof:dev .
docker images
```

## Spoken narration

An IDE can hide problems that appear in a clean terminal. This lecture defines the terminal-only build, unit-test and Docker-build proof we will run after the repository exists. Right now the repository and Dockerfile are not created, so those steps are honestly marked not ready. We still verify the terminal tool versions and explain the exact commands and evidence. Do not create fake app code just to pass this lecture.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

Terminal tool checks pass; after repo exists, Gradle wrapper/test and Docker build produce real output; before repo exists, explicitly mark NOT_READY.

## Pause / checkpoint

State which proof commands can run now and which are NOT_READY because no repo/Dockerfile exists; show terminal tool versions.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Gradle wrapper missing | Repository not bootstrapped yet; mark NOT_READY. |
| IDE works but terminal fails | Fix shell JAVA_HOME/PATH from L03-01/02. |
| Docker build cannot connect daemon | Start Docker Desktop and verify `docker info`. |
| Trying to create app code | Stop; Part 03 does not create service code. |

## Security and cost implications

Do not run untrusted Dockerfiles; no secrets in build args/images; prefer non-root image later.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Write the exact terminal commands you will run after REPO-01 and what evidence each produces.

## Answer key

`./gradlew --version` records wrapper version; `./gradlew clean test` records test evidence; `docker build`/`docker images` records image build; before repo/image exist mark NOT_READY.

## Transition

L03-16 verifies no secrets are printed in logs or committed to Git.
