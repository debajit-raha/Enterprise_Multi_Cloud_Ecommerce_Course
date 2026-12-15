# Repository Structure

```text
ecommerce-platform/
├── build-logic/                      # included Gradle build with shared convention plugins
├── config/
│   └── checkstyle/checkstyle.xml     # shared static-analysis rules
├── gradle/
│   └── libs.versions.toml            # single source of shared dependency versions
├── services/
│   └── catalog-service/              # first approved independently buildable service
│       ├── gradle/wrapper/           # pinned Gradle 9.9.4 wrapper + SHA-256 checksum
│       ├── src/main/java/            # Spring Boot application code
│       ├── src/main/resources/       # application configuration
│       ├── src/test/java/            # automated tests
│       ├── Dockerfile                # build from repository root
│       ├── build.gradle
│       ├── gradlew / gradlew.bat
│       └── settings.gradle
├── contracts/                        # added when API/event contracts are implemented
├── platform/                         # local-dev, messaging, observability helpers later
├── deployment/                       # deployment manifests later
├── scripts/                          # root build/test/wrapper verification scripts
├── docs/
├── .github/workflows/ci.yml          # CI skeleton
├── .editorconfig
├── .dockerignore
└── README.md
```

## Gradle topology decision (ADR-0014)

- Services are independent Gradle builds with their own wrapper.
- `build-logic/` is included by each service via `includeBuild('../../build-logic')`.
- `gradle/libs.versions.toml` defines shared versions once; each service loads it as the `libs`
  version catalog.
- No root `settings.gradle` or root `build.gradle` aggregates services.
- Root scripts iterate over `services/*/gradlew`.

## Adding a service later

1. Create `services/<service-name>/` with its own `settings.gradle`, `build.gradle`, wrapper,
   source tree and tests.
2. Include `../../build-logic` and load `../../gradle/libs.versions.toml`.
3. Do not add shared business domain code to `build-logic`.

## Current scope

Only `catalog-service` is bootstrapped. Product API, DynamoDB persistence, event publishing,
security, readiness dependency checks and integration tests belong to later bounded work packages.
