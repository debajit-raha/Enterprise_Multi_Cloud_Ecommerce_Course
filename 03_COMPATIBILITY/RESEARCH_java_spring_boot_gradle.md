# Compatibility Research — Java, Spring Boot, Gradle and Maven

- Family: Java / Spring Boot / Gradle / Maven build toolchain
- Research date: 2026-12-15
- Status: CANDIDATE — no build/test proof yet
- Follows: Prompt 02 (one named technology family at a time)

## Official sources checked (accessed 2026-12-15)

| Source | URL | What it establishes |
|---|---|---|
| Spring Boot System Requirements (4.2.0) | https://docs.spring.io/spring-boot/system-requirements.html | Java 17 up to 27; Spring Framework 7.1.0+; Maven 3.6.3+; Gradle 8.14+ or 9.x; Tomcat 11.0.x/Jetty 12.1.x; GraalVM 25 for native |
| Gradle Compatibility Matrix (9.9.4) | https://docs.gradle.org/current/userguide/compatibility.html | Gradle runs on JVM 17-27; supports Java 25 from 9.1.0+; supported platforms include macOS 13+ AArch64, Windows 11 AMD64/AArch64, Ubuntu 22 AMD64/AArch64 |
| Gradle current version service | https://services.gradle.org/versions/current | Current version 9.9.4, build time 2026-12-10, distribution checksum recorded |
| Apache Maven 3.10.3 release notes | https://maven.apache.org/docs/3.10.3/release-notes.html | Maven 3.10.3 requires Java 8+; stricter POM validation and Reproducible Builds defaults |
| Oracle Java downloads | https://www.oracle.com/java/technologies/downloads/ | JDK 21 LTS is the current LTS; release 2025-09-16 |
| Oracle Java 25 release announcement | https://oracle.com/news/announcement/oracle-releases-java-25-2025-09-16 | JDK 21 LTS LTS support/update licence note |

## Candidate selection and why

| Component | Candidate | Why | Status |
|---|---|---|---|
| Java | 25 LTS (locally observed Homebrew OpenJDK 21 LTS.0.2) | Current LTS, within Spring Boot 4.2 supported range (17-27), supported by Gradle 9.9.4 | CANDIDATE |
| Spring Boot | 4.2.0 | Blueprint candidate; official system requirements verified against Java 17-27 and Gradle 9.x | CANDIDATE |
| Gradle | 9.9.4 | Current official release at access date; Java 25 supported since 9.1.0; Spring Boot supports 9.x | CANDIDATE |
| Maven | 3.10.3 | Current 3.10 patch line; used for isolated CDK/Maven project; requires Java 8+ | CANDIDATE |
| Build tool primary | Gradle Wrapper (Groovy DSL) for Spring services | Blueprint architecture uses independent Gradle builds; wrapper pins exact version and checksum | CANDIDATE |

Java 21 LTS remains a conservative fallback candidate if a selected library fails compatibility
testing. Do not mix Java 21 and Java 25 in the same proof without recording the matrix row.

## Compatibility constraints to preserve

1. Spring Boot 4.2.0 requires Java 17-27 and Spring Framework 7.1.0+.
2. Spring Boot 4.2.0 supports Maven 3.6.3+ and Gradle 8.14+ or 9.x; prefer pinned Gradle 9.9.4 wrapper.
3. Gradle 9.9.4 runs on JVM 17-27; Java 25 is supported for running Gradle from 9.1.0+.
4. Gradle-supported platforms include macOS 13+ (AArch64), Windows 11 (AMD64/AArch64), Ubuntu 22 (AMD64/AArch64).
5. Maven 3.10.3 requires Java 8+ and is stricter on duplicate POM entries and invalid versions than 3.9.x.
6. Use exact versions in wrappers and lock files; never use `latest` in reproducible builds.
7. Verify every third-party starter, AWS SDK, Confluent client and test library against Spring Boot 4.2 before declaring the matrix verified.

## OS prerequisites (candidate)

| OS | Architecture | Support basis | Local proof status |
|---|---|---|---|
| macOS 13+ | AArch64 (Apple Silicon) | Gradle supported platform table; local macOS 27.2.1 arm64 observed | Environment captured; build not run |
| Windows 11 | AMD64, AArch64 | Gradle supported platform table | NOT_TESTED |
| Ubuntu 22+ | AMD64, AArch64 | Gradle supported platform table | NOT_TESTED |

Local environment observed: macOS 27.2.1 arm64, Java 25.0.2 available via Homebrew/`mvn`, default
`java` on PATH is 24.0.1, Maven 3.9.10 installed, Gradle not installed. See
`03_COMPATIBILITY/evidence/env-java-gradle-maven-2026-12-15.txt`.

## Proof plan (not yet run)

1. Install/use JDK 21 LTS (Homebrew OpenJDK 21 LTS.0.2) explicitly and record `java -version`.
2. Download Gradle 9.9.4 wrapper distribution with SHA-256 verification; do not rely on system Gradle.
3. Create a minimal proof module under `03_COMPATIBILITY/proofs/java-spring-gradle/` only when
   approved; `build.gradle` uses Java toolchain 25, Spring Boot plugin 4.2.0, Gradle wrapper 9.9.4
   and one test; run `./gradlew test` and record the report.
4. Repeat a minimal Maven 3.10.3 proof only for the isolated CDK/Maven track.
5. Promote status to `LOCALLY_VERIFIED` only after actual build/test output is saved.

## Blockers

- Gradle 9.9.4 is not installed on the local machine.
- Maven 3.10.3 is not installed (local Maven is 3.9.10).
- No build proof project exists yet; none is marked verified.
- OpenJDK distribution choice (Homebrew vs Eclipse Temurin vs Oracle JDK) must be recorded before REPO-01.
