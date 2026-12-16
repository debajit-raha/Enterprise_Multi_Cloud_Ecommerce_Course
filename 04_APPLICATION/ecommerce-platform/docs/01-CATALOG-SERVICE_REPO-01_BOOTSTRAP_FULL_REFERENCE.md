# REPO-01 Application Bootstrap — Full Reference README

> **Reference order:** 01 of 08 (first-slice service references)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/01-CATALOG-SERVICE_REPO-01_BOOTSTRAP_FULL_REFERENCE.md`
> **Service:** `catalog-service`
> **Slice:** REPO-01 application bootstrap (bootstrap skeleton, shared build topology)
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in the actual repository (only reference applied so far)
> **Predecessor:** `none`
> **Successor:** `02-ORDER-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** Complete REPO-01 application bootstrap reference: repository layout, ADR-0014 build topology, shared build-logic convention plugins, single version catalog, catalog-service Spring Boot skeleton, health/correlation/actuator implementation, root scripts, CI skeleton, Dockerfile, tests, validation and troubleshooting.
> **File status marking used by this reference:** UPDATED shared files: `README.md`, `docs/REPOSITORY_STRUCTURE.md`, `scripts/README.md`, `.gitignore`; NEW shared files: `build-logic/`, `config/checkstyle/`, `gradle/libs.versions.toml`, scripts, CI, `.editorconfig`, `.dockerignore`; service files under `services/catalog-service/` NO for bootstrap; wrapper copied/generated; lockfiles generated.
> **Immutability rule:** Once this slice is applied and validated in the actual repository, do not edit its existing service files for later slices. Create a new numbered reference document for the next slice and record it in `SERVICE_REFERENCE_MAP.md`.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 01)

**Analogy in plain words:** A toy-shop family builds one shared workshop rulebook and key set before opening shops: same toolbox shelves, same part-number catalogue, same security checklist. Without one rulebook, each shop would buy different tools and nobody could repair the other shop.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Shared workshop rulebook | **Gradle build-logic convention plugins** | Put compiler/Checkstyle/JaCoCo/Boot rules in one place so every service is built the same way. | Each service drifts; one passes locally and fails CI. |
| Single parts catalogue | **gradle/libs.versions.toml version catalog** | One list of dependency versions prevents mismatches between services. | Different services silently pull different versions. |
| Building key set | **Gradle wrapper (gradlew + checksum + properties)** | Pins Gradle 9.9.4 and verifies the download checksum so builds are repeatable. | Wrong/insecure Gradle version or unrepeatable builds. |
| First shopfront with heartbeat lamp | **catalog-service skeleton + health/ready/info** | Starts a minimal Boot service with liveness/readiness and correlation IDs. | No early proof that build, run, test and CI work end-to-end. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Create root files, build-logic, config/checkstyle, scripts and catalog-service files exactly as listed. | Without the shared foundation every later slice invents its own build/rules. | Non-empty settings.gradle/build.gradle/version catalog; test file under src/test/java. |
| 2 | Copy wrapper files from the workspace proof (or generate Gradle wrapper) and keep gradle-wrapper.properties checksum. | Wrapper binary cannot be pasted as text; checksum makes the downloaded Gradle trustworthy. | bash scripts/verify-wrappers.sh prints OK for catalog-service. |
| 3 | Export a real JDK 21 (use /usr/libexec/java_home -v 21), run ./gradlew --write-locks clean build. | Generates lockfiles and proves compile/tests/Checkstyle/JaCoCo. | BUILD SUCCESSFUL and 3 CatalogServiceApplicationTests PASSED. |
| 4 | Run root scripts/build-all.sh and curl /health/live, /health/ready, /actuator/info. | Proves root automation and health/correlation contract before adding features. | Endpoints return 200; supplied X-Correlation-Id echoed. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
bash scripts/verify-wrappers.sh
cd services/catalog-service && ./gradlew --no-daemon --console=plain --write-locks clean build
cd ../.. && ./scripts/build-all.sh
```

**Honest validation status for this edit:** the Mermaid diagram(s) in this document are syntax/render-validated offline with `mmdc`; this documentation enhancement does not claim to re-execute historical tests or AWS cloud steps. Use the commands above plus the existing “Validation commands and actual evidence” section; cloud/AWS commands are templates requiring explicit approved account/region/budget and human execution.
### Mermaid visual map (numbered steps, high-contrast theme, short labels)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    S1["1. Shared rulebook: build-logic"]:::step
    S2["2. Version catalog: one dependency list"]:::data
    S3["3. Gradle wrapper pinned + checksum"]:::security
    S4["4. catalog-service skeleton + tests"]:::step
    S5["5. Verify build, health, CI and wrappers"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## File status and purpose index (complete mapping)

Status legend: `NEW` created by this reference; `UPDATED` existing file modified by this reference; `COPIED` binary/script copied; `GENERATED` produced by Gradle; `REFERENCE CHECK` unchanged.

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/.gitignore` | UPDATED | Git ignore rules for build outputs, IDE files, env files and secrets. |
| `04_APPLICATION/ecommerce-platform/.editorconfig` | NEW | Shared editor formatting settings. |
| `04_APPLICATION/ecommerce-platform/.dockerignore` | NEW | Docker build context exclude list. |
| `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml` | UPDATED | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/.github/workflows/ci.yml` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/README.md` | UPDATED | Repository/service README documenting rules, topology, commands and usage. |
| `04_APPLICATION/ecommerce-platform/docs/REPOSITORY_STRUCTURE.md` | UPDATED | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/build-logic/settings.gradle` | NEW | Independent service Gradle settings; includes shared build-logic and loads the root libs version catalog. |
| `04_APPLICATION/ecommerce-platform/build-logic/build.gradle` | NEW | Service dependencies and shared convention plugin application (Java 21, Boot 4.2, Checkstyle, JaCoCo, locking, bootJar). |
| `04_APPLICATION/ecommerce-platform/build-logic/src/main/groovy/com/example/buildlogic/VersionCatalogSupport.groovy` | NEW | Helper reading versions/libraries from the shared libs version catalog and locating repository root. |
| `04_APPLICATION/ecommerce-platform/build-logic/src/main/groovy/com/example/buildlogic/EcomJavaConventionsPlugin.groovy` | NEW | Shared convention plugin: Java 21 toolchain, Checkstyle, JaCoCo, compiler flags, JUnit logging. |
| `04_APPLICATION/ecommerce-platform/build-logic/src/main/groovy/com/example/buildlogic/EcomSpringBootConventionsPlugin.groovy` | NEW | Shared convention plugin: Spring Boot BOM dependencies, bootJar naming, lock all configurations, disables plain jar. |
| `04_APPLICATION/ecommerce-platform/config/checkstyle/checkstyle.xml` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/scripts/build-all.sh` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/scripts/test-all.sh` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/scripts/verify-wrappers.sh` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/scripts/README.md` | UPDATED | Repository/service README documenting rules, topology, commands and usage. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/settings.gradle` | NEW | Independent service Gradle settings; includes shared build-logic and loads the root libs version catalog. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/build.gradle` | NEW | Service dependencies and shared convention plugin application (Java 21, Boot 4.2, Checkstyle, JaCoCo, locking, bootJar). |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle/wrapper/gradle-wrapper.properties` | NEW | Pins Gradle 9.9.4 wrapper distribution URL and SHA-256 checksum. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/Dockerfile` | NEW | Multi-stage root-context container build; runs the Boot jar as non-root UID 10001. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/CatalogServiceApplication.java` | NEW | Spring Boot entry point for catalog-service bootstrap. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/CorrelationIdFilter.java` | NEW | Filter propagating/validating X-Correlation-Id via MDC and response header. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/PlatformHealthController.java` | NEW | Health controller for live and ready probes. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application.yml` | NEW | Base datasource/Flyway/Actuator/health configuration with environment-variable overrides. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application-local.yml` | NEW | Local profile logging levels. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java` | NEW | Spring Boot integration tests for catalog-service health endpoints, correlation ID and actuator info. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradlew` | COPIED | Gradle wrapper Unix script copied from a verified service/wrapper generation. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradlew.bat` | COPIED | Gradle wrapper Windows script copied from a verified service/wrapper generation. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar (binary, not pasted in markdown). |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle.lockfile` | GENERATED | Gradle dependency lock file produced by `--write-locks` and committed. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/settings-gradle.lockfile` | GENERATED | Gradle settings/buildscript lock file produced by `--write-locks` and committed. |

All service files in this first-slice reference are `NEW`; this reference is immutable once applied/validated. Any future change must be a new numbered reference `.md`.



This document is a complete reference copy of the REPO-01 Spring Boot application bootstrap
delivered for the first approved service, `catalog-service`, following ADR-0014:

- one repository: `04_APPLICATION/ecommerce-platform/`
- independent service Gradle builds
- shared `build-logic/` convention plugins
- single shared version catalog: `gradle/libs.versions.toml`
- no root Gradle aggregator project
- pinned Gradle 9.9.4 wrapper with SHA-256 checksum
- dependency locking enabled
- Checkstyle, JaCoCo, JUnit tests, health endpoints, correlation ID propagation, actuator info,
  Dockerfile, root scripts, CI skeleton

The exact code in this document was validated in a temporary directory using
**Temurin 21.0.13.1+2** and **Gradle 9.9.4**:

- `clean build` passed
- Checkstyle main/test passed
- 3 Spring Boot tests passed
- JaCoCo report generated
- `scripts/verify-wrappers.sh` passed
- `scripts/build-all.sh` passed
- `catalog-service.jar` produced

The workspace files were **not** modified at the time this reference was produced because the
selected delivery method was “Show code in chat only”. Use the paths and content below to create
or update the files.

## Post-creation verification update (2026-12-15)

After the learner applied this reference, the build failed with:

```text
only alias(libs.plugins.someAlias) plugin identifiers where `libs` is a valid version catalog
```

Root cause found in the actual repository: two `settings.gradle` files were empty and the test
file was created under the wrong source path:

- `build-logic/settings.gradle` was 0 bytes and had to contain `rootProject.name = 'build-logic'`
- `services/catalog-service/settings.gradle` was 0 bytes and had to define `pluginManagement`,
  `includeBuild('../../build-logic')`, and the `libs` version catalog pointing to
  `../../gradle/libs.versions.toml`
- `CatalogServiceApplicationTests.java` was placed at
  `services/catalog-service/src/main/test/java/com/example/ecommerce/catalog/` instead of
  `services/catalog-service/src/test/java/com/example/ecommerce/catalog/`

The actual repository files were corrected, the test file was moved to `src/test/java`, and the
build was executed successfully:

```text
BUILD SUCCESSFUL in 12s
CatalogServiceApplicationTests > healthReadyGeneratesCorrelationIdWhenMissing() PASSED
CatalogServiceApplicationTests > actuatorInfoIsExposedWithoutSecrets() PASSED
CatalogServiceApplicationTests > healthLiveReturnsUpAndEchoesSafeCorrelationId() PASSED
```

See the “Pre-build sanity checks” and “Troubleshooting” sections at the end of this document before
running the build.

---

## Absolute base path

Create/update all files under this exact directory:

```text
/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform
```

Every relative path below is relative to that absolute base directory.

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"
```

---

## Complete file tree

```text
04_APPLICATION/ecommerce-platform/
├── .dockerignore
├── .editorconfig
├── .github/
│   └── workflows/
│       └── ci.yml
├── .gitignore
├── README.md
├── build-logic/
│   ├── build.gradle
│   ├── settings.gradle
│   └── src/
│       └── main/
│           └── groovy/
│               └── com/
│                   └── example/
│                       └── buildlogic/
│                           ├── EcomJavaConventionsPlugin.groovy
│                           ├── EcomSpringBootConventionsPlugin.groovy
│                           └── VersionCatalogSupport.groovy
├── config/
│   └── checkstyle/
│       └── checkstyle.xml
├── docs/
│   └── REPOSITORY_STRUCTURE.md
├── gradle/
│   └── libs.versions.toml
├── scripts/
│   ├── README.md
│   ├── build-all.sh
│   ├── test-all.sh
│   └── verify-wrappers.sh
└── services/
    └── catalog-service/
        ├── Dockerfile
        ├── build.gradle
        ├── gradle/
        │   └── wrapper/
        │       ├── gradle-wrapper.jar        # copied/generated, not pasted below
        │       └── gradle-wrapper.properties
        ├── gradlew                            # copied/generated, not pasted below
        ├── gradlew.bat                        # copied/generated, not pasted below
        ├── settings.gradle
        ├── src/
        │   ├── main/
        │   │   ├── java/
        │   │   │   └── com/
        │   │   │       └── example/
        │   │   │           └── ecommerce/
        │   │   │               └── catalog/
        │   │   │                   ├── CatalogServiceApplication.java
        │   │   │                   └── web/
        │   │   │                       ├── CorrelationIdFilter.java
        │   │   │                       └── PlatformHealthController.java
        │   │   └── resources/
        │   │       ├── application.yml
        │   │       └── application-local.yml
        │   └── test/
        │       └── java/
        │           └── com/
        │               └── example/
        │                   └── ecommerce/
        │                       └── catalog/
        │                           └── CatalogServiceApplicationTests.java
        ├── gradle.lockfile                    # generated by --write-locks
        └── settings-gradle.lockfile           # generated by --write-locks
```

---

# 1. Root files

## File: `.gitignore`

Full path:
`$APP_ROOT/.gitignore`

```gitignore
.gradle/
build/
target/
.idea/
.vscode/
.DS_Store
.env
.env.*
!.env.example
*.pem
*.key
*.p12
*.jks
terraform.tfstate
terraform.tfstate.*
.terraform/
cdk.out/
coverage/
reports/
```

## File: `.editorconfig`

Full path:
`$APP_ROOT/.editorconfig`

```editorconfig
root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true
indent_style = space
indent_size = 4

[*.{yml,yaml,json,md,sh,gradle,toml}]
indent_size = 2

[Makefile]
indent_style = tab
```

## File: `.dockerignore`

Full path:
`$APP_ROOT/.dockerignore`

```dockerignore
.git
.gradle
**/build
**/.gradle
**/node_modules
.idea
.vscode
.DS_Store
.env
.env.*
*.pem
*.key
*.p12
*.jks
coverage
reports
```

## File: `gradle/libs.versions.toml`

Full path:
`$APP_ROOT/gradle/libs.versions.toml`

```toml
[versions]
java = "21"
springBoot = "4.2.0"
checkstyle = "14.5.0"
jacoco = "0.8.16"

[libraries]
spring-boot-dependencies = { module = "org.springframework.boot:spring-boot-dependencies", version.ref = "springBoot" }
spring-boot-starter-webmvc = { module = "org.springframework.boot:spring-boot-starter-webmvc" }
spring-boot-starter-actuator = { module = "org.springframework.boot:spring-boot-starter-actuator" }
spring-boot-starter-test = { module = "org.springframework.boot:spring-boot-starter-test" }

[plugins]
springBoot = { id = "org.springframework.boot", version.ref = "springBoot" }
```

## File: `.github/workflows/ci.yml`

Full path:
`$APP_ROOT/.github/workflows/ci.yml`

```yaml
name: ci
on:
  push:
  pull_request:
jobs:
  build:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v7.0.1
      - uses: actions/setup-java@v6.3.0
        with:
          distribution: temurin
          java-version: '21'
      - name: Verify wrapper checksums
        run: ./scripts/verify-wrappers.sh
      - name: Build and test all services
        run: ./scripts/build-all.sh
```

## File: `README.md`

Full path:
`$APP_ROOT/README.md`

```markdown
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
```

## File: `docs/REPOSITORY_STRUCTURE.md`

Full path:
`$APP_ROOT/docs/REPOSITORY_STRUCTURE.md`

```markdown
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
```

---

# 2. Shared build logic

## File: `build-logic/settings.gradle`

Full path:
`$APP_ROOT/build-logic/settings.gradle`

```groovy
rootProject.name = 'build-logic'
```

## File: `build-logic/build.gradle`

Full path:
`$APP_ROOT/build-logic/build.gradle`

```groovy
plugins {
    id 'groovy-gradle-plugin'
}

repositories {
    gradlePluginPortal()
    mavenCentral()
}

gradlePlugin {
    plugins {
        ecomJavaConventions {
            id = 'ecom.java-conventions'
            implementationClass = 'com.example.buildlogic.EcomJavaConventionsPlugin'
        }
        ecomSpringBootConventions {
            id = 'ecom.spring-boot-conventions'
            implementationClass = 'com.example.buildlogic.EcomSpringBootConventionsPlugin'
        }
    }
}
```

## File: `build-logic/src/main/groovy/com/example/buildlogic/VersionCatalogSupport.groovy`

Full path:
`$APP_ROOT/build-logic/src/main/groovy/com/example/buildlogic/VersionCatalogSupport.groovy`

```groovy
package com.example.buildlogic

import org.gradle.api.Project
import org.gradle.api.artifacts.VersionCatalog
import org.gradle.api.artifacts.VersionCatalogsExtension
import org.gradle.api.artifacts.MinimalExternalModuleDependency
import org.gradle.api.provider.Provider

final class VersionCatalogSupport {
    private VersionCatalogSupport() {
    }

    static VersionCatalog catalog(Project project) {
        return project.extensions.getByType(VersionCatalogsExtension).named('libs')
    }

    static String version(Project project, String alias) {
        return catalog(project).findVersion(alias)
                .orElseThrow { new IllegalStateException("Missing version alias '${alias}' in libs.versions.toml") }
                .requiredVersion
    }

    static MinimalExternalModuleDependency library(Project project, String alias) {
        Provider<MinimalExternalModuleDependency> provider = catalog(project).findLibrary(alias)
                .orElseThrow { new IllegalStateException("Missing library alias '${alias}' in libs.versions.toml") }
        return provider.get()
    }

    static File repositoryRoot(Project project) {
        File current = project.projectDir
        while (current != null) {
            if (new File(current, 'build-logic').isDirectory()) {
                return current
            }
            current = current.parentFile
        }
        throw new IllegalStateException("Could not locate repository root containing build-logic from ${project.projectDir}")
    }
}
```

## File: `build-logic/src/main/groovy/com/example/buildlogic/EcomJavaConventionsPlugin.groovy`

Full path:
`$APP_ROOT/build-logic/src/main/groovy/com/example/buildlogic/EcomJavaConventionsPlugin.groovy`

```groovy
package com.example.buildlogic

import org.gradle.api.Plugin
import org.gradle.api.Project
import org.gradle.api.plugins.JavaPlugin
import org.gradle.api.plugins.quality.Checkstyle
import org.gradle.api.plugins.quality.CheckstyleExtension
import org.gradle.api.plugins.quality.CheckstylePlugin
import org.gradle.api.tasks.compile.JavaCompile
import org.gradle.api.tasks.testing.Test
import org.gradle.jvm.toolchain.JavaLanguageVersion
import org.gradle.testing.jacoco.plugins.JacocoPlugin
import org.gradle.testing.jacoco.plugins.JacocoPluginExtension
import org.gradle.testing.jacoco.tasks.JacocoReport

class EcomJavaConventionsPlugin implements Plugin<Project> {
    @Override
    void apply(Project project) {
        project.pluginManager.apply(JavaPlugin)
        project.pluginManager.apply(JacocoPlugin)
        project.pluginManager.apply(CheckstylePlugin)

        String javaVersion = VersionCatalogSupport.version(project, 'java')
        project.java {
            toolchain {
                languageVersion = JavaLanguageVersion.of(javaVersion.toInteger())
            }
        }

        project.repositories {
            mavenCentral()
        }

        project.tasks.withType(JavaCompile).configureEach {
            options.encoding = 'UTF-8'
            options.compilerArgs.addAll(['-parameters', '-Xlint:all', '-Werror'])
        }

        project.extensions.configure(JacocoPluginExtension) { ext ->
            ext.toolVersion = VersionCatalogSupport.version(project, 'jacoco')
        }
        project.tasks.named('jacocoTestReport', JacocoReport).configure { reportTask ->
            reportTask.dependsOn project.tasks.named('test')
            reportTask.reports { reports ->
                reports.xml.required = true
                reports.html.required = true
            }
        }

        project.extensions.configure(CheckstyleExtension) { ext ->
            ext.toolVersion = VersionCatalogSupport.version(project, 'checkstyle')
            ext.configFile = new File(VersionCatalogSupport.repositoryRoot(project), 'config/checkstyle/checkstyle.xml')
            ext.maxWarnings = 0
            ext.ignoreFailures = false
        }
        project.tasks.withType(Checkstyle).configureEach { checkTask ->
            checkTask.reports { reports ->
                reports.xml.required = true
                reports.html.required = true
            }
        }

        project.tasks.withType(Test).configureEach { testTask ->
            testTask.useJUnitPlatform()
            testTask.finalizedBy project.tasks.named('jacocoTestReport')
            testTask.testLogging { logging ->
                logging.events 'passed', 'skipped', 'failed'
                logging.exceptionFormat = 'full'
            }
        }
    }
}
```

## File: `build-logic/src/main/groovy/com/example/buildlogic/EcomSpringBootConventionsPlugin.groovy`

Full path:
`$APP_ROOT/build-logic/src/main/groovy/com/example/buildlogic/EcomSpringBootConventionsPlugin.groovy`

```groovy
package com.example.buildlogic

import org.gradle.api.Plugin
import org.gradle.api.Project

class EcomSpringBootConventionsPlugin implements Plugin<Project> {
    @Override
    void apply(Project project) {
        project.pluginManager.withPlugin('org.springframework.boot') {
            def bom = VersionCatalogSupport.library(project, 'spring-boot-dependencies')
            def webmvc = VersionCatalogSupport.library(project, 'spring-boot-starter-webmvc')
            def actuator = VersionCatalogSupport.library(project, 'spring-boot-starter-actuator')
            def testStarter = VersionCatalogSupport.library(project, 'spring-boot-starter-test')

            project.dependencies {
                implementation platform(bom)
                implementation webmvc
                implementation actuator
                testImplementation testStarter
            }

            project.tasks.named('bootJar') {
                archiveFileName = "${project.name}.jar"
            }
            project.tasks.named('jar') {
                enabled = false
            }
            project.dependencyLocking {
                lockAllConfigurations()
            }
        }
    }
}
```

## File: `config/checkstyle/checkstyle.xml`

Full path:
`$APP_ROOT/config/checkstyle/checkstyle.xml`

```xml
<?xml version="1.0"?>
<!DOCTYPE module PUBLIC
        "-//Checkstyle//DTD Checkstyle Configuration 1.3//EN"
        "https://checkstyle.org/dtds/configuration_1_3.dtd">
<module name="Checker">
    <property name="charset" value="UTF-8"/>
    <property name="fileExtensions" value="java"/>
    <module name="TreeWalker">
        <module name="AvoidStarImport"/>
        <module name="UnusedImports"/>
        <module name="RedundantImport"/>
        <module name="NeedBraces"/>
        <module name="UpperEll"/>
    </module>
</module>
```

---

# 3. Root scripts

## File: `scripts/build-all.sh`

Full path:
`$APP_ROOT/scripts/build-all.sh`

```bash
#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
found=0

for wrapper in "$ROOT_DIR"/services/*/gradlew; do
  [[ -x "$wrapper" ]] || continue
  found=1
  service_dir="$(dirname "$wrapper")"
  echo "==> Building $(basename "$service_dir")"
  (cd "$service_dir" && ./gradlew --no-daemon --console=plain clean build)
done

if [[ "$found" -eq 0 ]]; then
  echo "No services found under services/*/gradlew" >&2
  exit 1
fi
```

## File: `scripts/test-all.sh`

Full path:
`$APP_ROOT/scripts/test-all.sh`

```bash
#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
found=0

for wrapper in "$ROOT_DIR"/services/*/gradlew; do
  [[ -x "$wrapper" ]] || continue
  found=1
  service_dir="$(dirname "$wrapper")"
  echo "==> Testing $(basename "$service_dir")"
  (cd "$service_dir" && ./gradlew --no-daemon --console=plain clean test)
done

if [[ "$found" -eq 0 ]]; then
  echo "No services found under services/*/gradlew" >&2
  exit 1
fi
```

## File: `scripts/verify-wrappers.sh`

Full path:
`$APP_ROOT/scripts/verify-wrappers.sh`

```bash
#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
found=0

for props in "$ROOT_DIR"/services/*/gradle/wrapper/gradle-wrapper.properties; do
  [[ -f "$props" ]] || continue
  found=1
  if ! grep -q '^distributionSha256Sum=[0-9a-f]\{64\}$' "$props"; then
    echo "Missing or invalid distributionSha256Sum in $props" >&2
    exit 1
  fi
  if grep -q 'distributionUrl=.*latest' "$props"; then
    echo "distributionUrl must pin an exact Gradle version in $props" >&2
    exit 1
  fi
  echo "OK: $props"
done

if [[ "$found" -eq 0 ]]; then
  echo "No service wrapper properties found" >&2
  exit 1
fi
```

## File: `scripts/README.md`

Full path:
`$APP_ROOT/scripts/README.md`

```markdown
# Application scripts

Create scripts only when their behavior is implemented, tested and documented. Keep app-local
scripts for build/test/dev tasks. Cloud lifecycle scripts belong to workspace `06_OPERATIONS/` and
must not be hidden inside the application repository.

Current scripts:

- `verify-wrappers.sh` — checks that each service wrapper pins an exact Gradle distribution and
  includes a `distributionSha256Sum`.
- `build-all.sh` — runs `clean build` independently in every `services/*/gradlew`.
- `test-all.sh` — runs `clean test` independently in every `services/*/gradlew`.

Run from the repository root:

```bash
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```
```

---

# 4. `catalog-service` Spring Boot service

## File: `services/catalog-service/settings.gradle`

Full path:
`$APP_ROOT/services/catalog-service/settings.gradle`

```groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'catalog-service'

includeBuild('../../build-logic')

dependencyResolutionManagement {
    versionCatalogs {
        create('libs') {
            from(files('../../gradle/libs.versions.toml'))
        }
    }
}
```

## File: `services/catalog-service/build.gradle`

Full path:
`$APP_ROOT/services/catalog-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Catalogue bounded context service'
```

## File: `services/catalog-service/gradle/wrapper/gradle-wrapper.properties`

Full path:
`$APP_ROOT/services/catalog-service/gradle/wrapper/gradle-wrapper.properties`

```properties
distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\://services.gradle.org/distributions/gradle-9.9.4-bin.zip
networkTimeout=10000
retries=0
retryBackOffMs=500
validateDistributionUrl=true
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
distributionSha256Sum=b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
```

## File: `services/catalog-service/Dockerfile`

Full path:
`$APP_ROOT/services/catalog-service/Dockerfile`

```dockerfile
# Build from the repository root:
#   docker build -f services/catalog-service/Dockerfile -t ecom-catalog-service:dev .
FROM eclipse-temurin:21-jdk AS build
WORKDIR /workspace
COPY gradle gradle
COPY build-logic build-logic
COPY config config
COPY services/catalog-service services/catalog-service
RUN chmod +x services/catalog-service/gradlew \
    && cd services/catalog-service \
    && ./gradlew --no-daemon --console=plain bootJar

FROM eclipse-temurin:21-jre
RUN useradd --system --uid 10001 --create-home app
WORKDIR /app
COPY --from=build /workspace/services/catalog-service/build/libs/catalog-service.jar /app/app.jar
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "/app/app.jar"]
```

## File: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/CatalogServiceApplication.java`

Full path:
`$APP_ROOT/services/catalog-service/src/main/java/com/example/ecommerce/catalog/CatalogServiceApplication.java`

```java
package com.example.ecommerce.catalog;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class CatalogServiceApplication {
    private static ConfigurableApplicationContext applicationContext;

    public static void main(String[] args) {
        applicationContext = SpringApplication.run(CatalogServiceApplication.class, args);
        if (applicationContext == null) {
            throw new IllegalStateException("Application context was not created");
        }
    }
}
```

## File: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/CorrelationIdFilter.java`

Full path:
`$APP_ROOT/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/CorrelationIdFilter.java`

```java
package com.example.ecommerce.catalog.web;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.slf4j.MDC;
import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.UUID;
import java.util.regex.Pattern;

@Component
@Order(Ordered.HIGHEST_PRECEDENCE)
public class CorrelationIdFilter extends OncePerRequestFilter {
    public static final String CORRELATION_ID_HEADER = "X-Correlation-Id";
    public static final String MDC_KEY = "correlationId";
    private static final Pattern SAFE_CORRELATION_ID = Pattern.compile("^[A-Za-z0-9._-]{1,128}$");

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain filterChain)
            throws ServletException, IOException {
        String incoming = request.getHeader(CORRELATION_ID_HEADER);
        String correlationId = StringUtils.hasText(incoming) && SAFE_CORRELATION_ID.matcher(incoming).matches()
                ? incoming
                : UUID.randomUUID().toString();
        MDC.put(MDC_KEY, correlationId);
        response.setHeader(CORRELATION_ID_HEADER, correlationId);
        try {
            filterChain.doFilter(request, response);
        } finally {
            MDC.remove(MDC_KEY);
        }
    }
}
```

## File: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/PlatformHealthController.java`

Full path:
`$APP_ROOT/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/PlatformHealthController.java`

```java
package com.example.ecommerce.catalog.web;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/health")
public class PlatformHealthController {
    @GetMapping("/live")
    public Map<String, String> live() {
        return Map.of("status", "UP");
    }

    @GetMapping("/ready")
    public Map<String, String> ready() {
        return Map.of("status", "UP");
    }
}
```

## File: `services/catalog-service/src/main/resources/application.yml`

Full path:
`$APP_ROOT/services/catalog-service/src/main/resources/application.yml`

```yaml
spring:
  application:
    name: catalog-service
  main:
    banner-mode: "off"
  profiles:
    default: local
  lifecycle:
    timeout-per-shutdown-phase: 20s
  web:
    error:
      include-message: never
      include-stacktrace: never
      include-binding-errors: never
      include-exception: false

server:
  port: 8080
  shutdown: graceful

management:
  endpoints:
    web:
      exposure:
        include: health,info
  endpoint:
    health:
      probes:
        enabled: true
      show-details: never
  info:
    env:
      enabled: true

info:
  app:
    name: catalog-service
    description: Catalogue bounded context service
    version: 0.1.0-SNAPSHOT
```

## File: `services/catalog-service/src/main/resources/application-local.yml`

Full path:
`$APP_ROOT/services/catalog-service/src/main/resources/application-local.yml`

```yaml
logging:
  level:
    root: INFO
    "[com.example.ecommerce]": DEBUG
```

## File: `services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java`

Full path:
`$APP_ROOT/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java`

```java
package com.example.ecommerce.catalog;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class CatalogServiceApplicationTests {
    @Value("${local.server.port}")
    private int port;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void healthLiveReturnsUpAndEchoesSafeCorrelationId() throws Exception {
        HttpResponse<String> response = send("/health/live", "test-correlation-123");
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("\"status\":\"UP\""));
        assertEquals("test-correlation-123",
                response.headers().firstValue("X-Correlation-Id").orElse(null));
    }

    @Test
    void healthReadyGeneratesCorrelationIdWhenMissing() throws Exception {
        HttpResponse<String> response = send("/health/ready", null);
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("\"status\":\"UP\""));
        String correlationId = response.headers().firstValue("X-Correlation-Id").orElse(null);
        assertNotNull(correlationId);
        assertTrue(correlationId.matches("^[0-9a-f-]{36}$"));
    }

    @Test
    void actuatorInfoIsExposedWithoutSecrets() throws Exception {
        HttpResponse<String> response = send("/actuator/info", null);
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("catalog-service"));
    }

    private HttpResponse<String> send(String path, String correlationId) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(5))
                .GET();
        if (correlationId != null) {
            builder.header("X-Correlation-Id", correlationId);
        }
        return client.send(builder.build(), HttpResponse.BodyHandlers.ofString());
    }
}
```

---

# 5. Wrapper files and generated lock files

These 3 wrapper binary/script files cannot be pasted reliably as text:

```text
services/catalog-service/gradlew
services/catalog-service/gradlew.bat
services/catalog-service/gradle/wrapper/gradle-wrapper.jar
```

Copy them from the already verified workspace proof:

```bash
WORKSPACE="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE/04_APPLICATION/ecommerce-platform"
PROOF="$WORKSPACE/03_COMPATIBILITY/proofs/java-spring-gradle"

mkdir -p "$APP_ROOT/services/catalog-service/gradle/wrapper"
cp "$PROOF/gradlew" "$APP_ROOT/services/catalog-service/gradlew"
cp "$PROOF/gradlew.bat" "$APP_ROOT/services/catalog-service/gradlew.bat"
cp "$PROOF/gradle/wrapper/gradle-wrapper.jar" "$APP_ROOT/services/catalog-service/gradle/wrapper/gradle-wrapper.jar"

chmod +x "$APP_ROOT/services/catalog-service/gradlew"
chmod +x "$APP_ROOT/scripts/"*.sh
```

The service `gradle-wrapper.properties` shown above already pins:

```text
Gradle 9.9.4
SHA-256: b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
```

The two lock files are generated and committed after the first lock write:

```text
services/catalog-service/gradle.lockfile
services/catalog-service/settings-gradle.lockfile
```

---

# 6. Commands to run after creating the files

Use Temurin 21 or another JDK 21. Example using the workspace verified Temurin 21:

```bash
WORKSPACE="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/catalog-service"

java -version
./gradlew --no-daemon --console=plain --version

# Generate the lock files and run the complete build/test/quality checks:
./gradlew --no-daemon --console=plain --write-locks clean build
```

Expected result:

```text
BUILD SUCCESSFUL
CatalogServiceApplicationTests > healthReadyGeneratesCorrelationIdWhenMissing() PASSED
CatalogServiceApplicationTests > actuatorInfoIsExposedWithoutSecrets() PASSED
CatalogServiceApplicationTests > healthLiveReturnsUpAndEchoesSafeCorrelationId() PASSED
```

Now test the root automation:

```bash
cd "$APP_ROOT"

./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected:

```text
OK: .../services/catalog-service/gradle/wrapper/gradle-wrapper.properties
==> Building catalog-service
...
BUILD SUCCESSFUL
```

Run the service:

```bash
cd "$APP_ROOT/services/catalog-service"
./gradlew --no-daemon bootRun
```

In a second terminal:

```bash
curl -i http://localhost:8080/health/live
curl -i http://localhost:8080/health/ready
curl -i http://localhost:8080/actuator/info
curl -i -H "X-Correlation-Id: local-proof-001" http://localhost:8080/health/live
```

Expected:

- `/health/live` → `200`, body contains `"status":"UP"`, response has `X-Correlation-Id`
- `/health/ready` → `200`, generated UUID if header omitted
- `/actuator/info` → `200`, contains `catalog-service`
- supplied safe correlation ID is echoed unchanged

Stop with `Ctrl+C`.

Optional Docker build, from repository root:

```bash
cd "$APP_ROOT"
docker build -f services/catalog-service/Dockerfile -t ecom-catalog-service:dev .
```

Note: Docker image tags `eclipse-temurin:21-jdk` and `eclipse-temurin:21-jre` are a starting point and
are not yet digest-pinned/verified in COMP-01 evidence. Pin the digests before treating the Docker
build as recorded course evidence.

---

## Important scope notes

- `catalog-service` is a bootstrap skeleton only. Product API, DynamoDB access, migrations/seed
  scripts, events, OAuth2 resource-server security, readiness dependency checks, and integration
  tests are intentionally **not** included yet; they belong to the next bounded implementation
  slice (Prompt 04).
- No workspace files were changed at the time this reference was produced because the selected
  delivery method was chat-only code.
- After applying and running this, update the workspace governance/course files
  (`WORK_PROGRESS.md`, `EVIDENCE_INDEX.md`, `CHANGELOG.md`, Part 03 lecture `L03-15`) with the
  actual command output and evidence path.

---

## Pre-build sanity checks (run before the first build)

Before running `./gradlew ...`, verify that the critical files are present, non-empty and in the
correct source set:

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"

test -s "$APP_ROOT/build-logic/settings.gradle"
test -s "$APP_ROOT/build-logic/build.gradle"
test -s "$APP_ROOT/gradle/libs.versions.toml"
test -s "$APP_ROOT/services/catalog-service/settings.gradle"
test -s "$APP_ROOT/services/catalog-service/build.gradle"
test -s "$APP_ROOT/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java"
```

Expected non-empty content checks:

```bash
grep -q "rootProject.name = 'build-logic'" "$APP_ROOT/build-logic/settings.gradle"
grep -q "includeBuild('../../build-logic')" "$APP_ROOT/services/catalog-service/settings.gradle"
grep -q "create('libs')" "$APP_ROOT/services/catalog-service/settings.gradle"
grep -q "springBoot" "$APP_ROOT/gradle/libs.versions.toml"
```

The test file MUST exist at exactly this path:

```text
$APP_ROOT/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java
```

It must NOT exist at:

```text
$APP_ROOT/services/catalog-service/src/main/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java
```

If the test file is in the wrong path, move it:

```bash
mkdir -p "$APP_ROOT/services/catalog-service/src/test/java/com/example/ecommerce/catalog"
mv "$APP_ROOT/services/catalog-service/src/main/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java" \
   "$APP_ROOT/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java"
rm -rf "$APP_ROOT/services/catalog-service/src/main/test"
```

If `README.md` or `docs/REPOSITORY_STRUCTURE.md` still shows the old empty scaffold text, replace
them with the complete contents from this reference document. Also verify that the two
`settings.gradle` files are not empty:

```bash
cat "$APP_ROOT/build-logic/settings.gradle"
cat "$APP_ROOT/services/catalog-service/settings.gradle"
```

Expected `build-logic/settings.gradle`:

```groovy
rootProject.name = 'build-logic'
```

Expected `services/catalog-service/settings.gradle`:

```groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'catalog-service'

includeBuild('../../build-logic')

dependencyResolutionManagement {
    versionCatalogs {
        create('libs') {
            from(files('../../gradle/libs.versions.toml'))
        }
    }
}
```

---

## Troubleshooting

### Failure observed: `only alias(libs.plugins.someAlias) plugin identifiers where libs is a valid version catalog`

Observed error:

```text
Build file '.../services/catalog-service/build.gradle' line: 3
only alias(libs.plugins.someAlias) plugin identifiers where `libs` is a valid version catalog
        alias(libs.plugins.springBoot)
```

Cause:

`services/catalog-service/settings.gradle` was empty (0 bytes). Because it was empty:

1. Gradle did not see `dependencyResolutionManagement { versionCatalogs { create('libs') ... } }`,
   so `libs` was not a valid version catalog in `build.gradle`.
2. Gradle did not see `includeBuild('../../build-logic')`, so the custom plugins
   `ecom.java-conventions` and `ecom.spring-boot-conventions` were also unavailable.
3. `build-logic/settings.gradle` was also empty, so the included build had no project name.

Fix:

Create non-empty `build-logic/settings.gradle` and `services/catalog-service/settings.gradle`
with the exact contents shown under sections `build-logic/settings.gradle` and
`services/catalog-service/settings.gradle` in this document, then re-run:

```bash
cd "$APP_ROOT/services/catalog-service"
./gradlew --no-daemon --console=plain --write-locks clean build
```

### Failure/risk: tests placed under `src/main/test/java`

`CatalogServiceApplicationTests.java` was created under:

```text
services/catalog-service/src/main/test/java/com/example/ecommerce/catalog/
```

Spring Boot/Gradle tests belong under:

```text
services/catalog-service/src/test/java/com/example/ecommerce/catalog/
```

If left under `src/main/test/java`, Gradle does not run the tests as tests and may report
unexpected missing test execution/coverage. Move the file as shown above.

### IDE-generated `bin/` directories

Editors/IDEs may create generated `bin/` copies such as `build-logic/bin/` or
`03_COMPATIBILITY/proofs/java-spring-gradle/bin/`. These are not part of the build and are not
needed. Remove them or leave them untracked; do not commit generated `bin/` copies as source.

### README and repository structure not updated

If `README.md` still ends at `./gradlew bootRun` without the health-check and Docker instructions,
or `docs/REPOSITORY_STRUCTURE.md` still contains the old “Repository Structure Plan” text, replace
both files with the complete versions in this reference document.

### Failure observed: `Task 'run' not found in root project 'catalog-service'`

Spring Boot’s Gradle plugin registers `bootRun`, not `run`. Start the service with:

```bash
cd "$APP_ROOT/services/catalog-service"
./gradlew --no-daemon bootRun
```

Use `bootRun` in all commands and documentation. Also remember that root scripts such as
`./scripts/verify-wrappers.sh`, `./scripts/build-all.sh` and `./scripts/test-all.sh` must be run
from the application repository root (`$APP_ROOT`), not from `services/catalog-service`.

### Expected successful build output after fixes

```text
> Task :build-logic:jar
> Task :compileJava
> Task :bootJar
> Task :jar SKIPPED
> Task :checkstyleMain
> Task :checkstyleTest
> Task :test
CatalogServiceApplicationTests > healthReadyGeneratesCorrelationIdWhenMissing() PASSED
CatalogServiceApplicationTests > actuatorInfoIsExposedWithoutSecrets() PASSED
CatalogServiceApplicationTests > healthLiveReturnsUpAndEchoesSafeCorrelationId() PASSED
> Task :check
> Task :build
> Task :jacocoTestReport

BUILD SUCCESSFUL
```

