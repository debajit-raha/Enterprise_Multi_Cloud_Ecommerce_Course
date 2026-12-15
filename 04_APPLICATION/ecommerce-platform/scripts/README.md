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
