# Compatibility Research — Node/Vite/React/TypeScript Frontend Toolchain and GitHub Actions

- Family: Node/Vite/TypeScript frontend toolchain and GitHub Actions CI
- Research date: 2026-12-15
- Status: CANDIDATE — no frontend build/CI proof yet
- Follows: Prompt 02 (final research family)

## Official sources checked (accessed 2026-12-15)

| Source | URL | What it establishes |
|---|---|---|
| Node.js release index | https://nodejs.org/dist/index.json | Current Node 24.x LTS observed v24.24.0 (Krypton, 2026-12-07), bundled npm 11.21.3 |
| Node.js release schedule | https://nodejs.org/en/about/releases/ | Active LTS policy |
| Vite guide | https://vite.dev/guide/ | Vite requires Node.js 20.19+ or 22.12+; templates may require higher |
| Vite 8 announcement | https://vite.dev/blog/announcing-vite8 | Vite 8 requires Node 20.19+/22.12+ |
| npm registry `vite` | https://registry.npmjs.org/vite/latest | Current 8.4.3; engines `^20.19.0 || >=22.12.0`; MIT |
| npm registry `react` / `react-dom` | https://registry.npmjs.org/react/latest | Current 19.3.1; MIT |
| npm registry `typescript` | https://registry.npmjs.org/typescript/latest | Current 7.0.2; Node >=16.20; Apache-2.0 |
| npm registry `@vitejs/plugin-react` | https://registry.npmjs.org/@vitejs/plugin-react/latest | Current 6.3.1; engines Node ^20.19.0 || >=22.12.0; MIT |
| npm registry `vitest` | https://registry.npmjs.org/vitest/latest | Current 5.1.2; engines `^22.12.0 || ^24.0.0 || >=26.0.0`; MIT |
| GitHub actions/checkout | https://github.com/actions/checkout/releases | Current observed v7.0.1 (2026-07-20); MIT |
| GitHub actions/setup-node | https://github.com/actions/setup-node/releases | Current observed v7.2.0 (2026-12-02); MIT |
| GitHub actions/setup-java | https://github.com/actions/setup-java/releases | Current observed v6.3.0 (2026-11-14); MIT |
| GitHub actions/upload-artifact | https://github.com/actions/upload-artifact/releases | Current observed v7.0.2 (2026-10-07); MIT |
| GitHub-hosted runners | https://docs.github.com/en/actions/reference/runners/github-hosted-runners | Runner images, labels and software; `-latest` is mutable |
| Runner images repository | https://github.com/actions/runner-images | ubuntu-latest announcement: Ubuntu 26.04 from November 2026; pin exact image if reproducibility required |

## Candidate selection and rationale

| Component | Candidate | Why | Status |
|---|---|---|---|
| Node.js | `24.24.0` LTS Krypton | Current Node 24 LTS patch, CDK-supported Node 24.x; Vite/Vitest compatibility (Vitest engines include ^24.0.0) | CANDIDATE |
| npm | `11.21.3` (bundled with Node 24.24.0) | Bundled package manager; avoid unpinned global pnpm/yarn unless separately ADR-approved | CANDIDATE |
| Vite | `8.4.3` | Current npm release; engines `^20.19.0 || >=22.12.0`; MIT | CANDIDATE |
| React / React DOM | `19.3.1` | Current npm release; MIT | CANDIDATE |
| TypeScript | `7.0.2` | Current npm release; Apache-2.0; also recorded in CDK family | CANDIDATE |
| @vitejs/plugin-react | `6.3.1` | Current release; engines match Vite Node requirement; MIT | CANDIDATE |
| Vitest | `5.1.2` | Current test runner; engines include Node 24.x; MIT | CANDIDATE |
| actions/checkout | `v7.0.1` | Current observed release; MIT | CANDIDATE |
| actions/setup-node | `v7.2.0` | Current observed release; MIT | CANDIDATE |
| actions/setup-java | `v6.3.0` | Current observed release; MIT | CANDIDATE |
| actions/upload-artifact | `v7.0.2` | Current observed release; MIT | CANDIDATE |
| GitHub runner label | `ubuntu-24.04` candidate (or exact dated image) | `ubuntu-latest` is mutable and moved to Ubuntu 26.04 from Nov 2026 per runner-images announcement; pin if reproducibility required | CANDIDATE |

## Java 21 / Spring Boot 4.2 and frontend integration notes

- The frontend is a static React/Vite/TypeScript SPA built with Node 24.24.0 LTS; it calls the Spring Boot 4.2/Java 21 APIs over HTTPS/JSON. It is not a ninth backend service.
- Node 24.24.0 satisfies Vite (`^20.19.0 || >=22.12.0`), plugin-react and Vitest engine ranges. Local Node v24.7.0 is older than the candidate patch but within engine range; no build proof exists.
- TypeScript 7.0.2 compatibility with Vite/React plugin and tsconfig must be proven by a real `npm ci`, `tsc --noEmit`, `npm run build` and Vitest in a later approved proof/REPO-01 turn; do not assume.
- Pin exact versions in `package.json`/lockfile; do not use `latest`, caret ranges as reproducibility evidence, or uncommitted lock files.
- Browser support: Vite targets modern browsers by default; verify `build.target`/browserslist requirements in the frontend lab; no legacy browser promise is made.
- Frontend tests must use real local APIs/contracts for integration; unit tests can mock fetch boundaries only at unit level and must be labelled.

## GitHub Actions CI constraints

1. Pin actions to exact tags/commits (checkout v7.0.1, setup-node v7.2.0, setup-java v6.3.0, upload-artifact v7.0.2); review action permissions and pin Dependabot updates deliberately.
2. Pin runner image (`ubuntu-24.04` or dated image) for reproducible labs; `ubuntu-latest` is mutable and may change OS.
3. Use `actions/setup-node` with `node-version: 24.24.0` and `cache: npm`; verify lockfile present before enabling cache.
4. Use `actions/setup-java` with Temurin 21 and Gradle cache later; no secrets in workflow files; use GitHub OIDC/workload identity for cloud later, never long-lived AWS keys.
5. CI jobs must run real build/tests: backend Gradle tests, frontend `npm ci`/lint/typecheck/test/build, Docker build (no cloud deploy), Terraform fmt/validate/plan only where safe.
6. `pull_request` from forks must not receive repository secrets; deployment jobs require manual environment approval and branch protection.
7. CI service is governed by GitHub terms; public repos/limits vs private minutes are billing/plan-dependent; no free-tier promise. No workflow file or CI run is created in COMP-01.

## Licensing summary

| Component | License observed | Note |
|---|---|---|
| Vite, React, React DOM, plugin-react, Vitest | MIT | npm registry metadata |
| TypeScript | Apache-2.0 | npm metadata |
| GitHub Actions checkout/setup-node/setup-java/upload-artifact | MIT | GitHub repository license API |
| GitHub Actions hosted service | GitHub terms/plan | Service usage/billing depends on repo visibility and plan |

## Verification commands (not yet run)

```bash
node --version
npm --version
# After approved proof directory/repo exists:
# npm ci
# npm run typecheck
# npm run test
# npm run build
# npx vite --version
```

No `npm install`, frontend app, workflow file, GitHub Actions run or cloud deployment is performed in COMP-01.

## Blockers

- Local Node v24.7.0 older than candidate 24.24.0; npm 11.5.1 older than bundled 11.21.3; no frontend package install/build proof.
- No frontend repo/package.json/lockfile exists yet; no Vite/React/TypeScript build or Vitest run.
- GitHub Actions workflow and runner proof not created; no repository hosting/CI approval recorded.
- `ubuntu-latest` mutability and runner image change must be handled by pinning; billing/private-repo policy needs course decision.
- All prior blockers remain: Java/Gradle/Maven, Docker/Compose, Terraform/OpenTofu, CDK/Maven, AWS SDK/services, Kafka/Confluent/Flink, data/Testcontainers/MinIO/Keycloak, observability stack, HashiCorp ecosystem, Azure/GCP comparison and lecture draft status.
