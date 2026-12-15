# Frontend (Node/Vite/React/TypeScript) and GitHub Actions Compatibility Appendix

- Status: DRAFT — NOT RECORDING-READY
- Source: `03_COMPATIBILITY/RESEARCH_frontend_ci.md`, `COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`

## Purpose

Explain Node 24.24.0 LTS, Vite 8.4.3, React 19.3.1, TypeScript 7.0.2, Vitest 5.1.2 and GitHub Actions versions/constraints; no package install or workflow creation in COMP-01.

## Prerequisite check

L03-06 Node.js installed/pinned; no frontend repo or GitHub Actions workflow exists.

## Story

A shop display window is built from standard glass panels (Vite/React/TypeScript) and the delivery schedule (CI) is checked before opening; we measure the panels first, we do not install them yet.

## Where the analogy is not exact

Frontend packages are npm libraries, not physical panels; GitHub Actions is a hosted CI service, not a local script. Version compatibility must be proven by a real npm ci/build/test, not assumed.

## Technical mapping

Node 24.24.0 LTS (npm 11.21.3 bundled); Vite 8.4.3 engines ^20.19.0 || >=22.12.0; React/React DOM 19.3.1; TypeScript 7.0.2; @vitejs/plugin-react 6.3.1; Vitest 5.1.2 engines ^22.12.0 || ^24.0.0 || >=26.0.0. Actions: checkout v7.0.1, setup-node v7.2.0, setup-java v6.3.0, upload-artifact v7.0.2; runner candidate ubuntu-24.04 (avoid mutable ubuntu-latest).

## Terminology

Vite, React, TypeScript, Vitest, npm lockfile, GitHub Actions, runner image, setup-node, setup-java, OIDC.

## Architecture explanation

The SPA is a static React/Vite/TypeScript client calling Spring Boot APIs; it is not a ninth backend service. Node 24.24.0 satisfies all recorded engine ranges. TypeScript 7.0.2 with Vite/plugin-react must be proven by real build/typecheck/tests; no legacy browser promise. GitHub Actions must pin action tags/commits and runner image, use setup-node 24.24.0 with npm cache only after lockfile exists, setup-java Temurin 21, and no secrets in workflow files. No cloud deployment/workflow is created now.

## Exact implementation steps

1. Run `node --version` and `npm --version`; verify Node 24.24.0 (or actual candidate) and npm 11.21.3 bundled.
2. Read `03_COMPATIBILITY/RESEARCH_frontend_ci.md`; check Vite/React/TypeScript/Vitest engine ranges.
3. Record candidate versions; do not run `npm create`, `npm install`, `npm ci` or start Vite.
4. Review proposed CI actions versions and runner label; do not create `.github/workflows` in COMP-01.
5. Stop before frontend scaffold/workflow; later REPO-01/CI proof runs real commands and saves lockfile/output.

## Full code references

`03_COMPATIBILITY/RESEARCH_frontend_ci.md`, `COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`.

## Updated new file tree and file structure

`03_COMPATIBILITY/RESEARCH_frontend_ci.md`, `03_COMPATIBILITY/evidence/env-frontend-ci-2026-12-15.txt`, `08_COURSE_CONTENT/PART_03/compatibility-appendix/frontend-ci-compatibility.md`.

## Complete commands

```bash
node --version
npm --version
grep -nE "vite|react|typescript|actions-|github-runner" 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
```

## Spoken narration

This appendix checks the frontend and CI toolchain. Node 24.24.0 LTS, npm 11.21.3, Vite 8.4.3, React 19.3.1, TypeScript 7.0.2 and Vitest 5.1.2 are candidates, and their Node engine ranges match our pinned Node. GitHub Actions versions are recorded, with pinned runner image rather than mutable ubuntu-latest. We do not install packages or create a workflow in COMP-01. Real npm ci, build and test proof comes later.

## On-screen action

Show Node engine ranges for Vite/plugin-react/Vitest, candidate package versions, Actions versions and runner pin note.

## Terminal action

Run only `node --version` and `npm --version`; no package install, Vite start or workflow command.

## Code action

No package.json, lockfile, SPA code, workflow YAML or GitHub repository setting is created.

## Expected output

Node 24.24.0/npm 11.21.3 candidate or actual older observed versions; engine ranges visibly satisfied; no package/install/CI action.

## Pause / checkpoint

Explain why `ubuntu-latest` is mutable and why exact action tags/helm lockfiles matter.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Node version older than 24.24.0 | Use nvm use 24.24.0; record actual version. |
| npm install attempted | Stop; no frontend package proof approved in COMP-01. |
| Vite engine mismatch | Verify Node 24.x satisfies ^20.19 || >=22.12; prove with build later. |
| ubuntu-latest changed OS | Pin ubuntu-24.04 or dated image; record runner image. |
| Action tag mutated | Pin exact tag/commit digest and review updates. |

## Security and cost implications

No CI run, no cloud cost. GitHub Actions billing depends on repo visibility/plan; no free-tier promise. Use OIDC/workload identity later; no static cloud keys in workflows.

## Test evidence

NOT_RUN — metadata only; proof blocked.

## Exercise

State Node/Vite engine compatibility and two CI reproducibility rules.

## Answer key

Node 24.24.0 satisfies Vite `^20.19.0 || >=22.12.0`, plugin-react and Vitest `^22.12.0 || ^24.0.0 || >=26.0.0`; pin action tags/commits and runner image, use setup-node with Node 24.24.0 and setup-java Temurin 21, no secrets in workflows.

## Transition

All planned COMP-01 research families are complete; next are proof/unblock turns, then REPO-01 after COMP-01 gate passes.
