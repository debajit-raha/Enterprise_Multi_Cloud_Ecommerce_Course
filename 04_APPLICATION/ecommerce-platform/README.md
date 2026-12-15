# E-commerce Platform — Fresh Repository

This repository starts from a clean implementation. Application code is generated only after
architecture and compatibility approval, from the workspace `04_APPLICATION/ecommerce-platform/`.

## Rules
- Do not import old source code.
- Each service owns its data and migrations.
- API and event contracts are versioned.
- Every service builds and tests independently and through the root scripts.
- No real payment credentials or personal data.
- The local demo must be repeatable and disposable.

## Build topology
- One repository with independently buildable services under `services/<service-name>/`.
- Shared build conventions live in `build-logic/` as an included Gradle build.
- Shared dependency versions live once in `gradle/libs.versions.toml`.
- There is no root Gradle aggregator project; root scripts orchestrate per-service builds.
- Wrappers, distribution checksums and dependency locks are pinned and committed.

## First approved service
`catalog-service` is the first bootstrapped service. It currently provides the Spring Boot process
skeleton, platform health endpoints, correlation-id propagation and actuator info. Product API,
DynamoDB persistence, events, security and Docker image integration are implemented in later
bounded work packages.

## Prerequisites
- JDK 21 (Eclipse Temurin 21 verified in COMP-01)
- Git
- Docker Desktop or Docker Engine for container builds/integration tests later

## Commands
```bash
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh

cd services/catalog-service
./gradlew --version
./gradlew clean build
./gradlew bootRun
```

Run the service locally and verify:
```bash
curl -i http://localhost:8080/health/live
curl -i http://localhost:8080/health/ready
curl -i http://localhost:8080/actuator/info
```

Stop the process with Ctrl+C. No cloud account is required.

## Container build (after local build is verified)
```bash
docker build -f services/catalog-service/Dockerfile -t ecom-catalog-service:dev .
docker run --rm -p 127.0.0.1:8080:8080 ecom-catalog-service:dev
```
The initial image uses `eclipse-temurin:21-jdk` and `eclipse-temurin:21-jre`; pin/verify image
digests before recording or promoting the Docker build step.

## Structure
See `docs/REPOSITORY_STRUCTURE.md`.
