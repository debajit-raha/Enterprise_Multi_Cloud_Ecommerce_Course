# ADR-0013: Local-First Development and Disposable Cloud Demo

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Infrastructure owner + architecture owner (not assigned)
- Related work packages: ARCH-01, COMP-01, OPS-01

## Context and problem

The course must be reproducible without a cloud bill, yet it must also prove real cloud deployment
and teardown. A cloud-first workflow is expensive and slow; a local-only workflow cannot teach IAM,
managed networking or residual cost. The platform needs a clear split and a hard safety boundary
for cloud use.

## Decision drivers

- Developer productivity and offline work.
- Real components, not fake services.
- Cost safety and explicit approval.
- Deterministic environments.
- Repeatable up/status/test/down.
- Honest residual-cost accounting.

## Options considered

1. **Cloud-first development.** Realistic but costly, slow and risky. Rejected.
2. **Local-only with mocks.** Cheap, but violates the "no fake integrations" rule. Rejected.
3. **Local real components for development and tests; disposable cloud for deployment labs.**
   Chosen.
4. **LocalStack/emulator for everything.** Convenient but hides differences and can give false
   confidence. Rejected as the core path; allowed only for narrow tests with stated limitations.

## Decision

1. The full business journey runs locally with real PostgreSQL, Kafka, object storage, Keycloak
   and observability components.
2. Local compose profiles: `core`, `observability`, `data`, `full`, `confluent-cloud`.
3. `core` requires no cloud account.
4. Cloud is opt-in, disposable, one account/region/environment at a time, synthetic data only.
5. Cloud deploy requires explicit approval of account, region, services and budget ceiling.
6. Every cloud environment has a unique name, tags, an expiry and a teardown plan.
7. `up`/`down` are deterministic and environment-scoped; `down` preserves state backend, source,
   IaC and evidence.
8. A residual check follows every teardown; zero cost is never claimed.
9. No production environment is created.

## Consequences and trade-offs

Positive:

- Development is fast and free.
- Tests use real local components.
- Cloud labs are deliberate and bounded.
- Teardown is a first-class procedure.

Negative:

- Local components consume resources and need maintenance.
- Local fidelity differs from cloud (IAM, managed networking, managed Kafka).
- Two lifecycle paths to implement and test.
- Some features can only be tested in cloud.

Mitigations:

- Keep the application contract identical.
- Document fidelity gaps per lab.
- Time-box cloud labs.
- Automate preflight, plan and residual checks.

## Security and privacy impact

- Local data is synthetic and disposable.
- Cloud uses a dedicated training account; no production credentials.
- No public database, bucket or admin endpoint.
- Secrets stay in ignored local files or a secret manager.
- Teardown evidence is retained without secrets.

## Cost and operational impact

- Local cost is hardware/electricity only.
- Cloud cost is controlled by budgets, tags, TTL and teardown.
- NAT, ALB, databases, Kafka and logs are the main cost drivers.
- Residual resources can bill after destroy; the checklist is mandatory.

## Local development impact

- Docker/Compose (or an equivalent) is required.
- Ports, volumes and project names must avoid collisions.
- Seeds are deterministic.
- Health checks gate readiness.
- Tests clean up after themselves.

## Cloud deployment and teardown impact

- Bootstrap the state backend separately.
- Plan review before apply.
- Deploy images by digest.
- Run smoke tests.
- Destroy with typed confirmation.
- Run residual check and record exceptions.

## Testing and evidence required

- Clean-machine local `up` → smoke test → `down`.
- `up` again from the same commit produces the same result.
- Testcontainers integration tests pass.
- Cloud deploy/teardown evidence with resource inventory.
- Residual check output.
- Cost estimate vs actual (where available).

## Official references

- Workspace: `LOCAL_FIRST_AND_CLOUD_DEMO.md`, `06_OPERATIONS/ENVIRONMENT_LIFECYCLE.md`.
- Blueprint section 12 (cost, security and lab safety), Part 03 (workstation), Part 32 (FinOps).
- Provider pricing and free-tier claims are not asserted here; they must be verified at deployment
  time and recorded in evidence.
