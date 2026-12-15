# Project Rules — Fresh Build

## Non-negotiable scope
- Build the e-commerce system from zero. Do not open, search, extract, copy, compare, or modernize old application source.
- The original course blueprint is the curriculum scope reference only.
- Do not invent source files, test results, versions, prices, cloud capabilities or successful deployments.
- Use official vendor documentation for version and service claims. Record URL, access date, applicability and verification status.
- Distinguish proposal, implemented, locally tested, cloud tested and independently reviewed.
- One Git repository for the application; infrastructure and teaching assets remain in the workspace unless a deliberate ADR says otherwise.
- Keep secrets out of Git. Use `.env.example`, secret managers and local secret files ignored by Git.

## Engineering quality
- Define bounded service responsibilities and data ownership before implementation.
- Prefer a modular, understandable implementation over unnecessary microservice proliferation. Split services only where independent ownership/deployment/scaling or a meaningful teaching objective justifies it.
- Use real databases, real service-to-service communication and real asynchronous messaging for the lessons that claim to demonstrate them. No fake API, mocked business flow, static dashboard or pretend test.
- Tests may use controlled test doubles at unit boundaries; integration and end-to-end lessons must exercise real components appropriate to their scope.
- 100% line and branch coverage is a target for defined critical business logic, not a claim of defect-free software. Report exclusions and supplement coverage with integration, contract, security, concurrency and resilience tests.
- Every change records exact paths, rationale, diff, commands, actual outputs, test evidence and rollback.

## Cloud cost and safety
- Default to local development. Cloud deploy is opt-in and requires explicit approval of account, region, environment, estimated cost ceiling and services.
- Use separate disposable environments with unique names/tags. Never target production or an unverified account.
- All infrastructure changes require plan/preview before apply.
- `up` and `down` must be deterministic, environment-scoped and documented.
- Never make `down` silently delete persistent Terraform state, source, artifacts or user data.
- For stateful resources, define whether demo data is disposable, backed up, or intentionally retained. Retention can incur cost.
- After teardown, inspect provider consoles/billing surfaces and resource inventories for leftovers. Record exceptions.
- No destructive command is run automatically by an agent. Show the exact command, target environment and consequences; obtain explicit user confirmation before execution.

## Course teaching standard
- Easy spoken English for beginners, with everyday story followed by precise technical mapping and limits of analogy.
- Define every acronym/jargon before relying on it.
- Provide exact OS-specific install steps where needed, exact working directory, navigation/click path, full commands and flags, complete files, before/after diffs, expected output, troubleshooting, security, cost, cleanup, exercise, answer key and transition.
- Every script distinguishes instructor narration from screen/terminal actions.
- No lecture is READY_TO_RECORD without implemented prerequisites and truthful evidence or an explicitly approved theory-only designation.
