# L03-06 — Install Node.js with a Version Manager; Pin Node 24.x LTS for CDK/Frontend Tooling

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Install Node.js via a version manager on macOS/Linux and Windows; pin Node 24.24.0 LTS candidate; verify node/npm/npx and record version.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 unit 6: install Node.js runtime/package manager only for infrastructure tooling that needs it; pin with a version manager.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Node.js
- npm
- npx
- Version manager
- nvm
- LTS

## Architecture explanation

Node.js is needed for AWS CDK TypeScript tooling and the React/Vite SPA; it is not used as a runtime for the eight Java services. The candidate is Node 24.24.0 LTS (Krypton) because AWS CDK supports Node 24.x and requires Node 22.x+. Pin via a version manager, not an unversioned global install.

## Exact implementation steps

1. macOS/Linux: install nvm from official `https://github.com/nvm-sh/nvm#installing-and-updating` (or use fnm if instructor approves); follow the shell profile lines printed by installer, reopen terminal, run `command -v nvm`.
   ```bash
   curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash
   # reopen terminal or source profile per installer output
   nvm --version
   nvm install 24.24.0
   nvm use 24.24.0
   node --version
   npm --version
   npx --version
   ```
   Do not copy a version manager script blindly if your security policy forbids remote scripts; use the official release download and verify.
2. Windows: install nvm-windows from `https://github.com/coreybutler/nvm-windows/releases` (official release installer), reopen PowerShell, run:
   ```powershell
   nvm version
   nvm install 24.24.0
   nvm use 24.24.0
   node --version
   npm --version
   npx --version
   ```
3. Pin the project: once repository exists, add `.nvmrc` containing `24.24.0` (created in REPO-01, not in this lecture) and run `nvm use`.
4. Verify no global CLI chaos: `command -v node`/`Get-Command node`; `npm config get prefix`; record versions. Do not install `aws-cdk` globally yet; pinned local project install comes in CDK lab.
5. Frontend/tooling candidates recorded in COMP-01 (not installed in this lecture): Vite 8.4.3, React/React DOM 19.3.1, TypeScript 7.0.2, @vitejs/plugin-react 6.3.1, Vitest 5.1.2, npm 11.21.3 bundled with Node 24.24.0. Vite requires Node 20.19+ or 22.12+; Node 24.24.0 satisfies it. Do not run `npm create vite` or `npm install` in COMP-01; frontend scaffold/build proof comes later after approval and repository bootstrap.
6. GitHub Actions CI is tooling documentation only here: actions/checkout v7.0.1, setup-node v7.2.0, setup-java v6.3.0, upload-artifact v7.0.2 candidates; pin exact tags/commits and avoid mutable ubuntu-latest for reproducible labs. No workflow file is created in this lecture.

## Full code references

- 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
- 03_COMPATIBILITY/README.md
- tools-versions.yaml
- 08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md
- 03_COMPATIBILITY/RESEARCH_frontend_ci.md
- 08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md

No application source code is created in this lecture unless the lecture explicitly provides a complete lab script (preflight scripts are lab scripts, not application code).

## Updated new file tree and file structure

```text
~/ecommerce-course/
08_COURSE_CONTENT/PART_03/lectures/
```

## Complete commands

```bash
# macOS/Linux (after nvm install)
nvm --version
nvm install 24.24.0
nvm use 24.24.0
node --version; npm --version; npx --version
# After frontend repo proof exists later (do not run in COMP-01):
# npm ci; npx vite --version; npm run build
# Windows PowerShell (nvm-windows)
nvm version; nvm install 24.24.0; nvm use 24.24.0
node --version; npm --version; npx --version
```

## Spoken narration

Node.js is needed only for infrastructure and frontend tooling, not for our Java services. We install it through a version manager and pin the candidate 24.24.0 LTS. We verify node, npm and npx, and record the version. Do not install AWS CDK globally yet; later we will pin it locally in the project. If the version manager cannot be installed on your OS, record the blocker rather than using an unpinned global Node.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

nvm reports installed; node --version reports v24.24.0 (or the exact pinned candidate), npm/npx resolve; version manager active.

## Pause / checkpoint

Show `node --version` and `nvm current`/`nvm list`; explain why Node is tooling-only here.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| nvm not found after install | Reopen terminal or add shell profile lines exactly as installer printed. |
| Windows nvm use requires admin | Run nvm-windows from an appropriate shell per its docs; verify symlink permissions. |
| Wrong Node version active | Run `nvm use 24.24.0` and reopen terminal; check PATH order. |
| npm registry blocked | Check proxy/cert; record error, do not switch to unpinned latest. |

## Security and cost implications

Do not install unversioned global packages; review npm scripts before running; no secrets in `.npmrc` committed to Git.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Switch Node versions with nvm, then restore 24.24.0 and show node/npm versions.

## Answer key

`nvm use 24.24.0`, then `node --version`, `npm --version`; record exact output.

## Transition

L03-07 installs Python and a virtual environment for utility scripts and tests.
