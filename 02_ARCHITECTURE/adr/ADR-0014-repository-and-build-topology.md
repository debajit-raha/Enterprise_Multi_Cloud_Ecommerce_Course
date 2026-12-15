# ADR-0014: Repository and Build Topology

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Application owner + architecture owner (not assigned)
- Related work packages: ARCH-01, COMP-01, REPO-01

## Context and problem

Eight services in one repository need consistent dependency versions and build conventions, but
they must also build, test and deploy independently. A single root multi-project build is simple
but couples every service to one build graph. Fully independent builds are honest but duplicate
build logic and versions. The workspace scaffold explicitly leaves this decision open.

## Decision drivers

- Independent build/test/deploy per service.
- Consistent dependency and plugin versions.
- Reproducible builds with pinned wrappers.
- Fast CI that can build only affected services.
- A course-friendly structure that is easy to explain.
- No shared business logic between services.

## Options considered

1. **One root multi-project Gradle build.** Easy shared configuration and one `./gradlew test`.
   But one build graph couples services, and a dependency change can affect all.
2. **Independent Gradle builds with duplicated build files.** Maximum independence, but version
   drift and duplicated logic.
3. **Independent Gradle builds with a shared `build-logic` included build (convention plugins) and
   a shared dependency version source.** Chosen.
4. **Maven per service.** Rejected; the blueprint and course use Gradle for Spring services.
5. **One repository per service.** Maximum independence, but the workspace rule says one
   application repository, and cross-service contract changes become harder to review.

## Decision

1. One Git repository: `04_APPLICATION/ecommerce-platform/`.
2. Each service lives in `services/<service-name>/` and has its own Gradle wrapper.
3. A `build-logic/` included build provides convention plugins for Java, Spring Boot, testing,
   formatting, static analysis and container image tasks.
4. Shared dependency versions are defined once and consumed by convention plugins. The exact
   mechanism (version catalog in the included build vs a generated constants file) is verified in
   REPO-01.
5. There is no root Gradle project that aggregates all services. Root scripts orchestrate
   per-service builds.
6. CI builds and tests only the services affected by a change, plus shared contract tests.
7. Each service produces its own immutable image and deployment manifest.
8. Shared code is limited to contracts, observability helpers and test utilities. No shared
   business domain logic.
9. Wrappers, distribution checksums and dependency locks are pinned and committed.

## Consequences and trade-offs

Positive:

- Services are genuinely independently buildable.
- Dependency/plugin versions stay consistent.
- CI can be incremental.
- The structure teaches real service ownership.

Negative:

- Composite/included build configuration is more complex than a root project.
- Each service has a wrapper to update.
- IDE import of included builds can be confusing.
- Shared convention plugins become a critical dependency.

Mitigations:

- Document the build topology in the application repository.
- Provide a single script to update wrappers and verify checksums.
- Test the convention plugins themselves.
- Keep the plugin surface small.

## Security and privacy impact

- Pinned dependencies and verification metadata reduce supply-chain risk.
- No credentials in build files.
- Build logic does not embed secrets.
- Container builds run as non-root.

## Cost and operational impact

- Incremental CI reduces build minutes.
- More wrappers mean more maintenance.
- Independent images mean more registry entries and lifecycle rules.
- Build cache must be scoped to avoid stale artifacts.

## Local development impact

- A developer can build one service without building all.
- A root script can build/test all for a release check.
- IDE setup must import the included build.
- A clean clone must build with only the documented prerequisites.

## Cloud deployment and teardown impact

- Each service image is deployed independently.
- Terraform/CDK reference image digests, not source builds.
- Teardown is unaffected by build topology, but image lifecycle policies matter.

## Testing and evidence required

- Clean-clone build of one service.
- Clean-clone build of all services via the root script.
- Convention plugin tests.
- Dependency lock verification.
- CI incremental build proof.
- A deliberately broken service does not fail unrelated service builds.

## Official references

- Workspace: `04_APPLICATION/ecommerce-platform/docs/REPOSITORY_STRUCTURE.md`,
  `04_APPLICATION/ecommerce-platform/README.md`.
- Blueprint Part 03 (tooling), Part 14 (Spring Boot services), addendum section 4 (build tools).
- Gradle composite/included build behavior and version catalog mechanics must be verified against
  official Gradle documentation in COMP-01. No external URL is asserted here.
