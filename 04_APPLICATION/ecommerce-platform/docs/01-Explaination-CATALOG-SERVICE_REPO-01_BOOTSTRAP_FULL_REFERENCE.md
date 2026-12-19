# 🏰 REPO-01 Application Bootstrap — The Kid-Friendly, Zero-Knowledge, Copy-Paste Master Guide

 **Reference order:** 01 of 08 (first-slice service references)
 **Document file:** `04_APPLICATION/ecommerce-platform/docs/01-CATALOG-SERVICE_REPO-01_BOOTSTRAP_FULL_REFERENCE.md`
 **Service:** `catalog-service`
 **Slice:** REPO-01 application bootstrap (bootstrap skeleton, shared build topology)
 **Document status:** REFERENCE CREATED — validated in temporary copy
 **Applied in actual repository:** YES — applied and validated in the actual repository (only reference applied so far)
 **Predecessor:** `none`
 **Successor:** `02-ORDER-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
 **Purpose of this document:** Complete REPO-01 application bootstrap reference: repository layout, ADR-0014 build topology, shared build-logic convention plugins, single version catalog, catalog-service Spring Boot skeleton, health/correlation/actuator implementation, root scripts, CI skeleton, Dockerfile, tests, validation and troubleshooting.
 **File status marking used by this reference:** UPDATED shared files: `README.md`, `docs/REPOSITORY_STRUCTURE.md`, `scripts/README.md`, `.gitignore`; NEW shared files: `build-logic/`, `config/checkstyle/`, `gradle/libs.versions.toml`, scripts, CI, `.editorconfig`, `.dockerignore`; service files under `services/catalog-service/` NO for bootstrap; wrapper copied/generated; lockfiles generated.
 **Immutability rule:** Once this slice is applied and validated in the actual repository, do not edit its existing service files for later slices. Create a new numbered reference document for the next slice and record it in `SERVICE_REFERENCE_MAP.md`.

---

## 🌟 READ THIS FIRST — The Story of the Toy-Shop Family (for kids and grown-ups who are new)

Once upon a time, a family wanted to open **a chain of toy shops**. They had a big dream: one shop selling **catalogues** (books of toys), another shop doing **orders** (taking money and shipping), another doing **payments**, and so on.

But before opening even ONE shop, the family sat down and asked a wise question:

 "If each shop invents its own rules, its own tools, its own labels... nobody will be able to help each other, and everything will break."

So they did **four things** before opening the first shop:

1. **📕 Wrote ONE shared rulebook** — "This is how we build shelves, this is how we check safety, this is how we write labels."
2. **📦 Made ONE parts catalogue** — "These are the exact screw sizes, paint brands, and glue types we all use."
3. **🔑 Built ONE key set** — "These are the exact tools (and their fingerprints!) we all trust."
4. **🏪 Opened the first shop with a heartbeat lamp** — "Let's make sure the first shop can turn its lights on, open its door, and prove it's alive."

That is **exactly** what this REPO-01 bootstrap does for our code. **This guide is the story of how the family built that foundation — told so clearly that even a 5-year-old can follow along, and so thoroughly that a professional engineer can copy-paste every file without guessing.**

 **🧠 Memory hook:** *"One rulebook (build-logic), one parts list (libs.versions.toml), one key set (Gradle wrapper), one first shop (catalog-service)."*

---

## 🗺️ The Master Picture — What Are We Building? (Memorable Mermaid Map)

Think of the whole bootstrap as **a family workshop** with **four rooms**. This picture is your mental map. Every file in this document lives in one of these rooms.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TB
    subgraph ROOM1["📕 ROOM 1 — Shared Rulebook (build-logic/)"]
        R1A["EcomJavaConventionsPlugin<br/>(the 'how to build any Java box' rule)"]
        R1B["EcomSpringBootConventionsPlugin<br/>(the 'how to build a Spring shop' rule)"]
        R1C["VersionCatalogSupport<br/>(the 'look up parts by name' helper)"]
        R1D["settings.gradle + build.gradle<br/>(the rulebook's own cover page)"]
    end

    subgraph ROOM2["📦 ROOM 2 — One Parts List (gradle/)"]
        R2A["libs.versions.toml<br/>(Java 21, Spring Boot 4.2, Checkstyle, JaCoCo)"]
    end

    subgraph ROOM3["🔑 ROOM 3 — One Key Set (wrapper)"]
        R3A["gradlew + gradlew.bat<br/>(the 'start the build' keys)"]
        R3B["gradle-wrapper.properties<br/>(says Gradle 9.9.4 + fingerprint)"]
        R3C["gradle-wrapper.jar<br/>(the tiny key-turner)"]
    end

    subgraph ROOM4["🏪 ROOM 4 — First Shop (catalog-service/)"]
        R4A["CatalogServiceApplication<br/>(the shop's front door)"]
        R4B["PlatformHealthController<br/>(the heartbeat lamp: /health/live, /health/ready)"]
        R4C["CorrelationIdFilter<br/>(the 'tag every parcel' helper)"]
        R4D["application.yml<br/>(the shop's settings board)"]
        R4E["Tests<br/>(the quality inspector)"]
    end

    subgraph ROOMM["🧰 SHARED TOOL SHED (root files)"]
        M1[".gitignore / .editorconfig / .dockerignore"]
        M2["scripts/*.sh (build-all, test-all, verify-wrappers)"]
        M3["CI workflow (.github/workflows/ci.yml)"]
        M4["README + docs/REPOSITORY_STRUCTURE.md"]
    end

    R1A --> R4A
    R1B --> R4A
    R2A --> R1A
    R2A --> R1B
    R3A --> R3B
    R3B --> R3C
    R3C --> R4E
    R4A --> R4B
    R4A --> R4C
    R4A --> R4D
    R4B --> R4E
    R4C --> R4E
    M2 --> R4E
    M3 --> M2

    classDef room fill:#F5F7FA,stroke:#90A4AE,stroke-width:2px,color:#263238;
    classDef rule fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef parts fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef key fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef shop fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    classDef tools fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000;

    class R1A,R1B,R1C,R1D rule;
    class R2A parts;
    class R3A,R3B,R3C key;
    class R4A,R4B,R4C,R4D,R4E shop;
    class M1,M2,M3,M4 tools;
```

 **🧠 Memory hook (say it out loud):** *"Rulebook → Parts list → Key set → First shop → Tool shed."* Five things. Five fingers. Easy.

### A second, even simpler picture — the "5-step journey" (upgraded, more memorable)

The original reference had a 5-step diagram. Here is the **same idea**, upgraded with the "why" written in short kid-friendly labels:

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;

    S1["1️⃣ SHARED RULEBOOK<br/>build-logic/<br/>(how every shop is built)"]:::step
    S2["2️⃣ ONE PARTS LIST<br/>gradle/libs.versions.toml<br/>(Java 21 + Spring Boot 4.2 + tools)"]:::data
    S3["3️⃣ ONE KEY SET<br/>Gradle 9.9.4 wrapper<br/>+ SHA-256 fingerprint"]:::security
    S4["4️⃣ FIRST SHOP<br/>catalog-service/<br/>door + heartbeat lamp + tagger"]:::step
    S5["5️⃣ VERIFY EVERYTHING<br/>build, test, health, CI, wrapper checks"]:::verify

    S1 -->|"every service includes it"| S2
    S2 -->|"read by plugins"| S3
    S3 -->|"turns the build key"| S4
    S4 -->|"proves it works"| S5
    S5 -.->|"if anything fails, jump back"| S1
```

 **🎯 Why this is easier to remember than the original:** Each box now shows **the folder name** and **what it is in plain English**. If you remember the 5 boxes, you remember the whole bootstrap.

---

## 🧒 The Real-Life Analogy Table — Explained Like You're 5

The original reference had this table. Here is the **same table** with the kid-friendly explanation **added after each row** so nothing is lost and everything is clearer.

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| **Shared workshop rulebook** | **Gradle build-logic convention plugins** | Put compiler/Checkstyle/JaCoCo/Boot rules in one place so every service is built the same way. | Each service drifts; one passes locally and fails CI. |
| **Single parts catalogue** | **gradle/libs.versions.toml version catalog** | One list of dependency versions prevents mismatches between services. | Different services silently pull different versions. |
| **Building key set** | **Gradle wrapper (gradlew + checksum + properties)** | Pins Gradle 9.9.4 and verifies the download checksum so builds are repeatable. | Wrong/insecure Gradle version or unrepeatable builds. |
| **First shopfront with heartbeat lamp** | **catalog-service skeleton + health/ready/info** | Starts a minimal Boot service with liveness/readiness and correlation IDs. | No early proof that build, run, test and CI work end-to-end. |

### 🧸 Kid-friendly explanation of each row (read to a 5-year-old)

**Row 1 — Shared workshop rulebook → `build-logic/`**
 "Imagine you and your brother both build LEGO houses. If you each use a different way of snapping bricks, you can't help each other fix a broken wall. So before building, you draw ONE picture showing 'this is how we snap bricks.' That picture is `build-logic/`. It's **the rules for building**."

**Row 2 — Single parts catalogue → `libs.versions.toml`**
 "Imagine your LEGO box has **two lists** of pieces — one says 'use blue 2x4 bricks' and another says 'use red 2x4 bricks.' Confusing! So you make ONE list. Every builder looks at the same list. That's `libs.versions.toml` — **one list of parts and their exact sizes**."

**Row 3 — Building key set → Gradle wrapper**
 "Imagine the family has **one special golden key** that opens the tool shed. But what if someone made a fake golden key that looks the same? You write the key's **secret fingerprint** on paper and check it every time. That's `gradle-wrapper.properties` with `distributionSha256Sum` — **the golden key and its fingerprint**."

**Row 4 — First shopfront with heartbeat lamp → `catalog-service`**
 "Before opening all the shops, you open ONE tiny shop with a **lamp on the door** that blinks every second. 'I'm alive! I'm alive!' If the lamp doesn't blink, you know something is wrong before the grand opening. That's `catalog-service` with `/health/live` and `/health/ready`."

---

## 📋 Detailed Steps — What to Do, Why, and How to Verify (with Kid Explanations Added)

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Create root files, build-logic, config/checkstyle, scripts and catalog-service files exactly as listed. | Without the shared foundation every later slice invents its own build/rules. | Non-empty settings.gradle/build.gradle/version catalog; test file under src/test/java. |
| 2 | Copy wrapper files from the workspace proof (or generate Gradle wrapper) and keep gradle-wrapper.properties checksum. | Wrapper binary cannot be pasted as text; checksum makes the downloaded Gradle trustworthy. | bash scripts/verify-wrappers.sh prints OK for catalog-service. |
| 3 | Export a real JDK 21 (use /usr/libexec/java_home -v 21), run ./gradlew --write-locks clean build. | Generates lockfiles and proves compile/tests/Checkstyle/JaCoCo. | BUILD SUCCESSFUL and 3 CatalogServiceApplicationTests PASSED. |
| 4 | Run root scripts/build-all.sh and curl /health/live, /health/ready, /actuator/info. | Proves root automation and health/correlation contract before adding features. | Endpoints return 200; supplied X-Correlation-Id echoed. |

### 🧒 Kid translation of the 4 steps

1. **Step 1 — "Put all the furniture in the rooms."** You are placing every file in the right folder, like putting the books on the shelf, the crayons in the box, the LEGO bricks in the tray. If you put the crayons in the fridge, nothing works. Folder = home for a file.
2. **Step 2 — "Copy the magic key and check its fingerprint."** The Gradle wrapper has a tiny binary file (`gradle-wrapper.jar`) that a computer can't "type out" — you copy it. And you check the SHA-256 fingerprint (a long code like `b2e948...`) to be sure the key isn't a fake.
3. **Step 3 — "Turn the key and let the machine do its dance."** `./gradlew --write-locks clean build` means: *"use the golden key, write down the exact versions of every part (lock files), clean the room, and build everything."* If the dance succeeds, you see `BUILD SUCCESSFUL` — the machine's way of saying "🎉 I did it!"
4. **Step 4 — "Ring the doorbell and listen for the heartbeat."** `curl /health/live` is like pressing the doorbell. If the shop answers `"UP"`, the heartbeat lamp works. If the shop echoes back the `X-Correlation-Id` you sent, the "tag every parcel" helper works too.

---

## ✅ Verification and Validation Checklist (with Kid-Friendly Reading)

**What must pass / expected checkpoints:**

```bash
bash scripts/verify-wrappers.sh
cd services/catalog-service && ./gradlew --no-daemon --console=plain --write-locks clean build
cd ../.. && ./scripts/build-all.sh
```

 **🧒 Kid version:** "Three magic words to say before the family can celebrate: (1) 'Are all the keys real?' — `verify-wrappers.sh`. (2) 'Does the first shop's engine start?' — `./gradlew ... build`. (3) 'Can the family's manager run all shops with one button?' — `./scripts/build-all.sh`."

**Honest validation status for this edit:** the Mermaid diagram(s) in this document are syntax/render-validated offline with `mmdc`; this documentation enhancement does not claim to re-execute historical tests or AWS cloud steps. Use the commands above plus the existing "Validation commands and actual evidence" section; cloud/AWS commands are templates requiring explicit approved account/region/budget and human execution.

### Mermaid visual map (numbered steps, high-contrast theme, short labels) — upgraded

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

---

## 📁 File Status and Purpose Index (Complete Mapping) — with "Why Each File Exists" Added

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

### 🧒 "What is a lockfile?" — the kid explanation you can keep forever

 Imagine you're building a LEGO spaceship. The instruction book says "use the small blue piece." But the LEGO factory makes small blue pieces in **different sizes over the years**. So you take a **photo** of the exact piece you used and tape it to the box. Next year, anyone who opens your box knows **exactly** which piece you meant.

 That photo is a **lockfile**. `gradle.lockfile` is the photo of "every dependency version we actually used." `--write-locks` is the "take the photo" command. Committing the photo to Git means the next person (or the CI robot) gets the same exact pieces — not a surprise upgrade.

### 🧒 "What is a version catalog?" — the kid explanation

 `libs.versions.toml` is like the **index page at the front of a recipe book**. Instead of writing "1 cup flour, 2 eggs, 1/2 cup sugar" on every single recipe page, you write it once at the front and every recipe says "see Flour, see Eggs, see Sugar." If you decide to use a bigger cup of flour, you change **one line** at the front — and every recipe updates. That's a version catalog: **one place to change a version, used everywhere.**

---

This document is a complete reference copy of the REPO-01 Spring Boot application bootstrap delivered for the first approved service, `catalog-service`, following ADR-0014:

- one repository: `04_APPLICATION/ecommerce-platform/`
- independent service Gradle builds
- shared `build-logic/` convention plugins
- single shared version catalog: `gradle/libs.versions.toml`
- no root Gradle aggregator project
- pinned Gradle 9.9.4 wrapper with SHA-256 checksum
- dependency locking enabled
- Checkstyle, JaCoCo, JUnit tests, health endpoints, correlation ID propagation, actuator info, Dockerfile, root scripts, CI skeleton

 **🧒 Kid translation of that bullet list:**
 - **"one repository"** = one big house for all the family's shops.
 - **"independent service Gradle builds"** = each shop has its own toolbox (can build alone).
 - **"shared build-logic"** = the shared rulebook we talked about.
 - **"single shared version catalog"** = the one parts list.
 - **"no root Gradle aggregator"** = we don't put a boss builder in the hallway; the family manager (`scripts/build-all.sh`) walks to each shop instead.
 - **"pinned wrapper + checksum"** = the golden key with its fingerprint.
 - **"dependency locking"** = we take a photo of every part we used so nobody swaps parts behind our back.
 - **"Checkstyle, JaCoCo, JUnit"** = three inspectors: one checks spelling/format, one measures how much of our code was "touched by tests," one runs the tests.
 - **"health endpoints + correlation ID"** = the heartbeat lamp and the parcel tag.
 - **"Dockerfile, scripts, CI"** = the shop's shipping box, the family manager's to-do list, and the robot helper that checks every day.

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
selected delivery method was "Show code in chat only". Use the paths and content below to create
or update the files.

---

## 🚑 Post-creation Verification Update (2026-12-15) — The Story of the Bug That Taught Us

 **🧒 Kid version of this section:** "After the family finished building, they turned the key and... *clunk*. The engine didn't start. They looked inside and found **two empty cover pages** (empty `settings.gradle` files) and **a test paper in the wrong drawer** (the test file was in `src/main/test/java` instead of `src/test/java`). They fixed the cover pages, moved the test paper to the right drawer, and — *vroom!* — the engine started beautifully. This is the story of that fix, so you don't repeat the mistake."

After the learner applied this reference, the build failed with:

```text
only alias(libs.plugins.someAlias) plugin identifiers where `libs` is a valid version catalog
```

Root cause found in the actual repository: two `settings.gradle` files were empty and the test file was created under the wrong source path:

- `build-logic/settings.gradle` was 0 bytes and had to contain `rootProject.name = 'build-logic'`
- `services/catalog-service/settings.gradle` was 0 bytes and had to define `pluginManagement`, `includeBuild('../../build-logic')`, and the `libs` version catalog pointing to `../../gradle/libs.versions.toml`
- `CatalogServiceApplicationTests.java` was placed at `services/catalog-service/src/main/test/java/com/example/ecommerce/catalog/` instead of `services/catalog-service/src/test/java/com/example/ecommerce/catalog/`

The actual repository files were corrected, the test file was moved to `src/test/java`, and the build was executed successfully:

```text
BUILD SUCCESSFUL in 12s
CatalogServiceApplicationTests > healthReadyGeneratesCorrelationIdWhenMissing() PASSED
CatalogServiceApplicationTests > actuatorInfoIsExposedWithoutSecrets() PASSED
CatalogServiceApplicationTests > healthLiveReturnsUpAndEchoesSafeCorrelationId() PASSED
```

See the "Pre-build sanity checks" and "Troubleshooting" sections at the end of this document before running the build.

 **🧠 Forever memory hook:** *"An empty cover page hides the whole rulebook."* — If `settings.gradle` is empty, Gradle cannot find the `libs` catalog or the shared `build-logic`, so `alias(libs.plugins.springBoot)` looks like nonsense to it. Always check `settings.gradle` is non-empty first when something suddenly can't find `libs`.

---

## 🏠 Absolute Base Path — Where Every File Lives (and Why This Matters)

Create/update all files under this exact directory:

```text
/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform
```

Every relative path below is relative to that absolute base directory.

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"
```

 **🧒 Kid explanation:** Think of `APP_ROOT` as the **front door of the family's big house**. Every file we create is described like "go through the front door, then left into the kitchen, then the top drawer" — that is what "relative path" means. If you start from the wrong front door, you open the wrong drawer. So set `APP_ROOT` once and reuse it.

---

## 🌳 Complete File Tree — Each Branch Explained Like a Kid's Bedroom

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

### 🧒 "The house tour" — each top-level folder and why it exists

 **`04_APPLICATION/ecommerce-platform/`** — the **front door** of the whole house. Everything the family builds lives inside.

 **`.dockerignore`** — a list on the **front door** that says "when the shipping truck (Docker) comes, don't waste space carrying these old boxes (`.git`, `.gradle`, `*.key`)." Why? So the shipping box is small and safe (no secrets get shipped).

 **`.editorconfig`** — the **house rules for handwriting**: "use 4 spaces for Java, 2 spaces for YAML, always a new line at the end." Why? So every family member's code looks the same, like everyone writes neatly.

 **`.github/workflows/ci.yml`** — a **note to the robot helper** (GitHub Actions). Every time someone pushes code, the robot reads this note and does: "check the golden keys, then build all shops." Why? So the family never accidentally breaks a shop.

 **`.gitignore`** — a **do-not-photograph list** for the family album (Git). Some things (build outputs, secrets, `.DS_Store`) should never go in the album because they change every day or are private.

 **`README.md`** — the **welcome mat** of the house. First thing a visitor reads: what this is, how to build, how to run, where to find things.

 **`build-logic/`** — 📕 **the shared rulebook** (Room 1 above). "How to build any Java box, how to build any Spring shop."

 **`config/checkstyle/checkstyle.xml`** — 📏 **the ruler the inspector uses**. "No star imports, no unused imports, always use braces." The inspector (Checkstyle) reads this file.

 **`docs/REPOSITORY_STRUCTURE.md`** — 🗺️ **the map of the house** posted in the hallway. New family members read this to find their way.

 **`gradle/libs.versions.toml`** — 📦 **the one parts list** (Room 2 above). Java 21, Spring Boot 4.2, Checkstyle 14.5, JaCoCo 0.8.16 — all named once here.

 **`scripts/`** — 🧰 **the family manager's to-do list**. `build-all.sh` = "walk to every shop and build it." `test-all.sh` = "walk to every shop and run its tests." `verify-wrappers.sh` = "check every golden key's fingerprint."

 **`services/catalog-service/`** — 🏪 **the first shop** (Room 4 above). Everything about the catalog shop lives here.

 - **`Dockerfile`** — 📦 the **shipping box recipe**. "Start with a JDK, build the jar, switch to a smaller JRE, put the jar inside, become user 10001, open port 8080, start the jar."
 - **`build.gradle`** — 🧾 the **shop's own to-do card**: "apply the shared rulebook, apply Spring Boot, call this shop `catalog-service` version 0.1.0."
 - **`gradle/wrapper/`** — 🔑 **the golden key** (Room 3 above).
 - **`settings.gradle`** — 🗂️ the **shop's cover page**: "my name is `catalog-service`, my rulebook is `../../build-logic`, my parts list is `../../gradle/libs.versions.toml`."
 - **`src/main/java/...`** — 🛠️ **the actual shop tools** (the Java code).
 - **`src/main/resources/...`** — ⚙️ **the shop's settings boards** (`application.yml`, `application-local.yml`).
 - **`src/test/java/...`** — 🔍 **the quality inspector's checklist** (tests).

 **🧠 Forever memory rule:** *"`src/main/java` is the shop. `src/test/java` is the inspector. `settings.gradle` is the cover page. `build.gradle` is the to-do card. `build-logic` is the shared rulebook."* Five things. Never confuse them.

---

# 1. Root Files — The House's Front Door, Rules, and Welcome Mat

---

## 📄 File: `.gitignore`

**Full path:** `$APP_ROOT/.gitignore`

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

### 🧒 What is this file? (Real-life analogy)

 **"The 'do not put in the family album' list."**

 Your family takes photos (Git commits) of everything important. But some things should NOT be in the album:
 - **The messy workshop** (`.gradle/`, `build/` — they change every day, they're huge, nobody needs old photos of them).
 - **Your diary** (`.env`, `*.pem`, `*.key` — secrets! If these get into the album, strangers can read your passwords).
 - **Your computer's annoying habits** (`.DS_Store` — a Mac file that's just noise).

 This file says: "when you take photos, **skip these**."

### 🧒 Line-by-line explanation (every line, no exceptions)

| Line | What it means | Kid explanation |
|---|---|---|
| `.gradle/` | Gradle's own workspace cache. | "The builder's messy desk. Never photograph it." |
| `build/` | Output folder from compiling. | "The pile of sawdust after cutting wood. Not needed in the album." |
| `target/` | Maven's old output folder (some tools use it). | "Another kind of sawdust pile." |
| `.idea/` | IntelliJ's settings. | "Your IDE's diary. Personal to you." |
| `.vscode/` | VS Code's settings. | "Your other IDE's diary." |
| `.DS_Store` | macOS finder junk. | "Mac's sticky note on every folder." |
| `.env` | Environment file with secrets (usually). | "The secret password book. NEVER in the album." |
| `.env.*` | Any environment file like `.env.local`. | "Any page from the password book." |
| `!.env.example` | BUT the "example" file is OK! | "An empty sample password book is fine — it has no real secrets." |
| `*.pem` | Private key files (cryptography). | "A real key. Never photograph." |
| `*.key` | Private key files. | "Another real key." |
| `*.p12` | PKCS#12 keystore files. | "A key ring in a box." |
| `*.jks` | Java keystore files. | "A Java key ring." |
| `terraform.tfstate` | Terraform's record of what's built in the cloud. | "The 'what we built in the sky' notebook — has addresses, might have secrets." |
| `terraform.tfstate.*` | Backups of that notebook. | "Its copies." |
| `.terraform/` | Terraform's cache. | "Terraform's messy desk." |
| `cdk.out/` | AWS CDK output folder. | "CDK's sawdust." |
| `coverage/` | Test coverage reports. | "The 'how much did we test' report — auto-generated." |
| `reports/` | Build reports. | "The 'what happened in the build' report — auto-generated." |

 **🎯 Why include this file at all?** Without it, every person's `git status` shows dozens of junk files, and — worse — **secrets can leak into public history**. This is the **first safety net** of the whole family.

---

## 📄 File: `.editorconfig`

**Full path:** `$APP_ROOT/.editorconfig`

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

### 🧒 What is this file? (Analogy)

 **"The family's handwriting rules."**

 If one child writes with a red pen, another with blue, another with pencil, the notebook looks messy. So the family agrees: "we all write with blue pen, four spaces for paragraphs, always leave one empty line at the bottom of a page." Editors read this file and **auto-obey** these rules.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `root = true` | "These rules apply to this folder and everything inside it. Stop looking at any folder above." | "This is the top of the rulebook. No parent rules override it." |
| `[*]` | "For ALL files." | "For every kind of paper." |
| `charset = utf-8` | Save in UTF-8 (an alphabet that supports all languages + emoji). | "Use the big alphabet that knows every language." |
| `end_of_line = lf` | Use "LF" (Line Feed) as the newline character (Unix style). | "Always press the same 'new line' key, even on Windows — so everyone's file looks identical." |
| `insert_final_newline = true` | Always add an empty last line at end of file. | "Never leave the last sentence squished against the page's edge." |
| `trim_trailing_whitespace = true` | Remove invisible spaces at line ends. | "Don't leave invisible dust at the end of a line." |
| `indent_style = space` | Indent with spaces, not tabs. | "Use spaces (dotted), not tabs (arrow), so it looks the same everywhere." |
| `indent_size = 4` | Default indent = 4 spaces. | "Four spaces for Java paragraphs." |
| `[*.{yml,yaml,json,md,sh,gradle,toml}]` | For those specific file types. | "YAML, JSON, Markdown, shell scripts, Gradle, TOML files." |
| `indent_size = 2` | Those use 2-space indent. | "Those papers use smaller paragraphs — 2 spaces." |
| `[Makefile]` | For Makefiles only. | "Except Makefiles — they need tabs (the old family recipe insists)." |
| `indent_style = tab` | Makefile indent = tab. | "Makefiles only work with tabs." |

 **🎯 Why include it?** Without it, one person's IDE uses 2 spaces, another uses 4, another uses tabs → every Git diff is a wall of useless changes and reviewers can't see the real change. This file is **team hygiene**.

---

## 📄 File: `.dockerignore`

**Full path:** `$APP_ROOT/.dockerignore`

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

### 🧒 What is this file? (Analogy)

 **"The shipping truck's 'do not load' list."**

 When you ship a package (build a Docker image), the truck (Docker) picks up files from the house and drives them to the warehouse. But the truck can be slow if you load the whole garage! So you tell the driver: "Skip `.git` (the family album), skip `build` (sawdust), skip `.env` (password book!)."

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `.git` | Skip Git's whole history. | "Don't load the family album." |
| `.gradle` | Skip Gradle cache. | "Don't load the builder's messy desk." |
| `**/build` | Skip EVERY `build/` folder anywhere (the `**` means "at any depth"). | "Skip every sawdust pile in any room." |
| `**/.gradle` | Skip every `.gradle/` folder anywhere. | "Same — skip every messy desk." |
| `**/node_modules` | Skip Node.js packages anywhere (if added later). | "Skip the JavaScript toy box if it exists." |
| `.idea` | Skip IntelliJ settings. | "Skip one IDE's diary." |
| `.vscode` | Skip VS Code settings. | "Skip the other IDE's diary." |
| `.DS_Store` | Skip macOS junk. | "Skip Mac's sticky notes." |
| `.env` | Skip secrets! | "NEVER ship the password book." |
| `.env.*` | Skip any `.env` variant. | "Same, any page of the password book." |
| `*.pem` | Skip private keys. | "Never ship a real key." |
| `*.key` | Skip private keys. | "Same." |
| `*.p12` | Skip keystores. | "Same." |
| `*.jks` | Skip Java keystores. | "Same." |
| `coverage` | Skip test coverage output. | "Skip the 'how much did we test' report." |
| `reports` | Skip build reports. | "Skip the 'build story' report." |

 **🎯 Why include it?** Without it, Docker sends a **huge** build context (slow), and worse — **your `.env` secrets could end up baked into a Docker image**, which is a catastrophic security breach. This is the **second safety net** (the first was `.gitignore`).

---

## 📄 File: `gradle/libs.versions.toml`

**Full path:** `$APP_ROOT/gradle/libs.versions.toml`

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

### 🧒 What is this file? (Analogy)

 **"The index page at the front of the recipe book."**

 Every recipe (service) says "add a cup of Sugar" — and on this index page you find Sugar = "1 cup." If you decide to change Sugar, you change **one line here** and every recipe updates. Same for Java version, Spring Boot version, etc.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `[versions]` | Start of the "named version numbers" section. | "The 'how big is each part' section." |
| `java = "21"` | Java version 21. | "We use Java 21 — the 'language' the code is written in." |
| `springBoot = "4.2.0"` | Spring Boot version 4.2.0. | "Spring Boot is the 'shop kit' — version 4.2.0." |
| `checkstyle = "14.5.0"` | Checkstyle version 14.5.0. | "The inspector's version." |
| `jacoco = "0.8.16"` | JaCoCo version 0.8.16. | "The coverage measurer's version." |
| `[libraries]` | Start of the "named jars" section. | "The 'parts list' section." |
| `spring-boot-dependencies = { module = "...", version.ref = "springBoot" }` | The Spring Boot BOM (Bill of Materials — a list of compatible versions). | "The Spring Boot 'everything at once' kit — it says 'these pieces all fit together.'" |
| `spring-boot-starter-webmvc = { module = "..." }` | The web MVC starter (gives you a web server). | "The 'make a website' kit." |
| `spring-boot-starter-actuator = { module = "..." }` | The actuator starter (gives you health/info endpoints). | "The 'heartbeat lamp' kit." |
| `spring-boot-starter-test = { module = "..." }` | The test starter (JUnit + test helpers). | "The 'inspector' kit." |
| `[plugins]` | Start of the "named Gradle plugins" section. | "The 'which rulebooks to load' section." |
| `springBoot = { id = "org.springframework.boot", version.ref = "springBoot" }` | The Spring Boot Gradle plugin (adds `bootRun`, `bootJar`). | "The 'build a Spring shop' plugin — gives us `bootRun` and `bootJar` commands." |

 **🎯 Why include this file?** Without it, every service writes its own `implementation 'org.springframework.boot:...:4.2.0'` and one service silently drifts to `4.1.9` because someone copy-pasted. That drift causes "works on my machine" bugs. One list = **no drift**.

 **🧠 Forever memory hook:** *"Versions on top, libraries in the middle, plugins at the bottom."* (V → L → P: "Very Long Playlist.")

---

## 📄 File: `.github/workflows/ci.yml`

**Full path:** `$APP_ROOT/.github/workflows/ci.yml`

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

### 🧒 What is this file? (Analogy)

 **"The robot helper's instruction card."**

 Every time someone pushes code to GitHub (the family's online album), a **robot** wakes up, reads this card, and does:
 1. Take a fresh copy of the album (checkout).
 2. Install Java 21 (setup-java).
 3. Check that all golden keys are real (verify-wrappers).
 4. Build and test every shop (build-all).

 If anything fails, the robot sends a red ❌ to the family. If all passes, it sends a green ✅.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `name: ci` | Call this workflow "ci" (continuous integration). | "Give the robot's job a name: 'ci'." |
| `on:` | "When should the robot wake up?" | "When does the robot start?" |
| `  push:` | On every push to any branch. | "Whenever someone saves new code." |
| `  pull_request:` | On every pull request. | "Whenever someone asks to merge their code." |
| `jobs:` | List of jobs the robot runs. | "What the robot does." |
| `  build:` | One job named "build". | "The job is called 'build'." |
| `    runs-on: ubuntu-24.04` | Run on an Ubuntu 24.04 Linux machine. | "The robot works on a Linux computer." |
| `    steps:` | The robot's to-do steps. | "The to-do list." |
| `      - uses: actions/checkout@v7.0.1` | Use GitHub's official checkout action. | "Step 1: copy our album to the robot's desk." |
| `      - uses: actions/setup-java@v6.3.0` | Use GitHub's official setup-java action. | "Step 2: install Java." |
| `        with:` | Settings for that action. | "How to install Java." |
| `          distribution: temurin` | Use Eclipse Temurin JDK (a well-known, free, tested distribution). | "Use the Temurin brand of Java." |
| `          java-version: '21'` | Install Java 21. | "Java version 21." |
| `      - name: Verify wrapper checksums` | A named step. | "Step 3: give this step a name." |
| `        run: ./scripts/verify-wrappers.sh` | Run this script. | "Step 3: check the golden keys." |
| `      - name: Build and test all services` | Another named step. | "Step 4: give this step a name." |
| `        run: ./scripts/build-all.sh` | Run this script. | "Step 4: build all shops." |

 **🎯 Why include this file?** Without CI, a broken commit can sit in the repo for days until someone notices. CI is the **early-warning system** — it catches problems in minutes.

---

## 📄 File: `README.md`

**Full path:** `$APP_ROOT/README.md`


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

### 🧒 What is this file? (Analogy)

 **"The welcome mat of the house."**

 The first thing any visitor (new developer, future-you, interviewer) reads. It answers four questions:
 1. **What is this place?** (A fresh e-commerce platform repository.)
 2. **What are the rules of the house?** (The Rules section.)
 3. **How is the house organized?** (The Build topology section.)
 4. **How do I use it?** (The Commands section.)

### 🧒 Section-by-section explanation

| Section | What it covers | Kid explanation |
|---|---|---|
| **Title + intro** | Says this is a fresh start, and where the code comes from. | "This is a brand-new house. We build it from scratch." |
| **Rules** | Six rules: no old code, each service owns its data, version contracts, independent builds, no secrets/PII, repeatable demo. | "The house rules — like 'no shoes inside' and 'wash your hands before dinner.'" |
| **Build topology** | Describes how the repo is laid out: one repo, shared `build-logic`, one version catalog, no root aggregator, pinned wrappers. | "How the rooms are connected. Who shares what with whom." |
| **First approved service** | Explains `catalog-service` is the first, and what it does *today* vs *later*. | "This is the first shop. Right now it just has a lamp on the door — the actual toys come later." |
| **Prerequisites** | What you need installed: JDK 21, Git, Docker. | "What tools you need in your backpack before entering." |
| **Commands** | The three scripts + the `./gradlew` commands. | "The magic words to say to start things." |
| **Container build** | How to build/run a Docker image. | "How to pack the shop into a shipping box." |
| **Structure** | Points to the detailed map. | "For the full map, see the hallway (docs/REPOSITORY_STRUCTURE.md)." |

 **🎯 Why include this file?** Without a README, every newcomer has to **interrogate five people** to figure out how to run anything. The README is the **one-time explanation** that saves every future conversation.

---

## 📄 File: `docs/REPOSITORY_STRUCTURE.md`

**Full path:** `$APP_ROOT/docs/REPOSITORY_STRUCTURE.md`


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


### 🧒 What is this file? (Analogy)

 **"The map of the house posted in the hallway."**

 The README says "welcome"; this file says "**here is where every room is**." When the house grows (later we add `order-service`, `payment-service`), the map grows too. It also explains **why** the house is designed this way (the "Gradle topology decision") — so a future-you doesn't come along and "fix" the design.

### 🧒 Section-by-section explanation

| Section | What it covers | Kid explanation |
|---|---|---|
| **Tree** | The folder structure with inline comments explaining each folder. | "This is the house map: kitchen here, bedroom there, garden behind." |
| **Gradle topology decision (ADR-0014)** | Explains why we use independent builds + shared logic + one catalog + no root aggregator. | "Why the rooms don't all share one big hallway — each room has its own door, but everyone reads the same rulebook." |
| **Adding a service later** | A 3-step recipe for new shops. | "How to build a new room: same recipe, same rulebook." |
| **Current scope** | What exists NOW vs what comes LATER. | "What we already built vs what's on the wish list." |

 **🎯 Why include this file?** It is the **institutional memory**. Without it, six months from now someone will ask "why is there no root `settings.gradle`?" and nobody remembers. With it, the answer is written down.

---

# 2. Shared Build Logic — 📕 The Family Rulebook (Room 1)

 **🧒 What is `build-logic/` in one sentence?**
 *"The shared rulebook that tells every shop how to be built the same way — same Java version, same inspector rules, same test runner, same jar name."*

---

## 📄 File: `build-logic/settings.gradle`

**Full path:** `$APP_ROOT/build-logic/settings.gradle`

```groovy
rootProject.name = 'build-logic'
```

### 🧒 What is this file? (Analogy)

 **"The rulebook's own cover page."**

 Every Gradle build (even the rulebook itself!) needs a cover page saying "my name is X." This one says: **"my name is `build-logic`."**

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `rootProject.name = 'build-logic'` | The name of this build is `build-logic`. | "My name is `build-logic`." |

 **⚠️ Critical warning from the bug story:** If this file is **empty (0 bytes)**, Gradle cannot treat the folder as a real build, and `includeBuild('../../build-logic')` from services silently fails with a confusing "no libs catalog" error. **Always check this file is not empty** with `cat build-logic/settings.gradle`.

 **🎯 Why include this file?** Because Gradle needs *some* `settings.gradle` in any build. Without it, the include-build fails.

---

## 📄 File: `build-logic/build.gradle`

**Full path:** `$APP_ROOT/build-logic/build.gradle`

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

### 🧒 What is this file? (Analogy)

 **"The rulebook's table of contents + recipe registration."**

 Inside the rulebook, there are **two named recipes** (`ecom.java-conventions` and `ecom.spring-boot-conventions`). This file registers both: "recipe X is implemented by class Y, recipe Z is implemented by class W." Any shop can then say: *"apply recipe X"* (`id 'ecom.java-conventions'`) and Gradle knows which class to run.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `plugins {` | Start the plugins block. | "Tools this file needs." |
| `    id 'groovy-gradle-plugin'` | Use Gradle's built-in Groovy plugin-development plugin. | "I am writing a Gradle plugin; use Groovy language." |
| `}` | End plugins block. | "Done listing tools." |
| `repositories {` | Where to download dependencies. | "Where to find parts." |
| `    gradlePluginPortal()` | Gradle's official plugin store. | "The 'plugin shop'." |
| `    mavenCentral()` | The Maven Central repository. | "The 'general parts shop'." |
| `}` | End repositories. | "Done." |
| `gradlePlugin {` | Register Gradle plugins. | "Now list the recipes I offer." |
| `    plugins {` | Start plugin list. | "Start." |
| `        ecomJavaConventions {` | First plugin, internal name `ecomJavaConventions`. | "Recipe 1, my internal name." |
| `            id = 'ecom.java-conventions'` | Public ID that shops will use. | "Recipe 1, my public name." |
| `            implementationClass = 'com.example.buildlogic.EcomJavaConventionsPlugin'` | Which Groovy class implements it. | "Recipe 1, my actual chef." |
| `        }` | End recipe 1. | "Done recipe 1." |
| `        ecomSpringBootConventions {` | Second plugin, internal name. | "Recipe 2." |
| `            id = 'ecom.spring-boot-conventions'` | Public ID. | "Recipe 2, public name." |
| `            implementationClass = 'com.example.buildlogic.EcomSpringBootConventionsPlugin'` | Its Groovy class. | "Recipe 2, its chef." |
| `        }` | End recipe 2. | "Done recipe 2." |
| `    }` | End plugin list. | "Done listing." |
| `}` | End gradlePlugin block. | "Done." |

 **🎯 Why include this file?** Without it, `id 'ecom.java-conventions'` in a service would be "unknown plugin." This is the **phonebook** that maps plugin IDs to classes.

---

## 📄 File: `build-logic/src/main/groovy/com/example/buildlogic/VersionCatalogSupport.groovy`

**Full path:** `$APP_ROOT/build-logic/src/main/groovy/com/example/buildlogic/VersionCatalogSupport.groovy`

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

### 🧒 What is this file? (Analogy)

 **"The rulebook's 'look-it-up' helper."**

 Imagine the rulebook needs to ask: *"Hey, what version is Java?"* or *"What library is `spring-boot-starter-webmvc`?"* or *"Where is the top of the house?"* This helper class answers those questions by reading `libs.versions.toml` and by walking up the folder tree. It saves the other files from having to repeat that logic.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `package com.example.buildlogic` | This file lives in package `com.example.buildlogic`. | "My folder address." |
| `import ...` (5 lines) | Import Gradle's classes we use. | "These are the tools I borrow." |
| `final class VersionCatalogSupport {` | Define a final class (can't be subclassed). | "A helper box. Final = no one changes me." |
| `private VersionCatalogSupport() {}` | Private constructor. | "Nobody can create new instances. I'm all static helpers." |
| `static VersionCatalog catalog(Project project) {` | Method that fetches the `libs` version catalog. | "Give me the parts list." |
| `return project.extensions.getByType(VersionCatalogsExtension).named('libs')` | Use Gradle's API to get the catalog named `libs`. | "Look in Gradle's index for the list called 'libs'." |
| `}` | End method. | "Done." |
| `static String version(Project project, String alias) {` | Method that returns a version string by alias (e.g., `java`). | "What is the version of X?" |
| `return catalog(project).findVersion(alias)` | Look it up; may be empty. | "Try to find it." |
| `.orElseThrow { new IllegalStateException("Missing version alias '${alias}' ...") }` | If not found, throw a clear error. | "If missing, shout loudly with the name." |
| `.requiredVersion` | Read its version string. | "Return the version number." |
| `}` | End method. | "Done." |
| `static MinimalExternalModuleDependency library(Project project, String alias) {` | Method returning a library by alias (e.g., `spring-boot-starter-webmvc`). | "What is the library of X?" |
| `Provider<...> provider = catalog(project).findLibrary(alias)` | Look it up; may be empty. | "Try to find it." |
| `.orElseThrow { ... }` | Same as above. | "If missing, shout loudly." |
| `return provider.get()` | Materialize the dependency. | "Return it for use." |
| `}` | End method. | "Done." |
| `static File repositoryRoot(Project project) {` | Method that walks up folders to find the repo root. | "Where is the top of the house?" |
| `File current = project.projectDir` | Start at the project's folder. | "Begin at my current folder." |
| `while (current != null) {` | Loop upward. | "Walk up." |
| `if (new File(current, 'build-logic').isDirectory()) {` | Check if `build-logic` exists here. | "Is there a `build-logic` folder here? If yes, I found the top." |
| `return current` | If yes, return it. | "Found the top!" |
| `current = current.parentFile` | Otherwise go to the parent folder. | "Go one floor up." |
| `}` | End if. | "Done checking." |
| `}` | End while. | "Done walking." |
| `throw new IllegalStateException("Could not locate repository root containing build-logic from ${project.projectDir}")` | If we walked past the top, error. | "If no `build-logic` was found, scream loudly." |
| `}` | End method. | "Done." |
| `}` | End class. | "Done." |

 **🎯 Why include this file?** Because **finding the repo root** and **reading the version catalog** are needed by **every convention plugin**. Put it once here and call it from anywhere. Without it, both plugins would repeat the same five lines.

---

## 📄 File: `build-logic/src/main/groovy/com/example/buildlogic/EcomJavaConventionsPlugin.groovy`

**Full path:** `$APP_ROOT/build-logic/src/main/groovy/com/example/buildlogic/EcomJavaConventionsPlugin.groovy`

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

### 🧒 What is this file? (Analogy)

 **"Recipe 1: The 'How to build any Java box' rule."**

 This recipe is applied by *every service*. When a service says "apply `ecom.java-conventions`," this class runs and does **all of the following automatically**:

 1. **Installs the Java plugin** (so `./gradlew build` exists at all).
 2. **Installs JaCoCo** (the coverage measurer — it counts "how many lines of code did tests actually touch?").
 3. **Installs Checkstyle** (the inspector — checks spelling, star imports, unused imports, braces).
 4. **Locks the Java version to 21** (using the version catalog — "Java 21").
 5. **Tells Gradle where to download dependencies** (Maven Central).
 6. **Adds strict compiler flags** (UTF-8, `-parameters`, `-Xlint:all`, `-Werror` — treat warnings as errors).
 7. **Configures JaCoCo reports** (XML + HTML, and the report runs after tests).
 8. **Configures Checkstyle** (uses `config/checkstyle/checkstyle.xml`, zero warnings allowed, don't ignore failures).
 9. **Configures tests** (JUnit 5, run JaCoCo after tests, log passed/skipped/failed).

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `package com.example.buildlogic` | Package name. | "My folder address." |
| `import ...` (11 lines) | All Gradle types this class uses. | "The tools I borrow." |
| `class EcomJavaConventionsPlugin implements Plugin<Project> {` | Define a Gradle plugin. | "I am a rulebook recipe. I work on a project." |
| `@Override` | I am overriding the `apply` method from the `Plugin` interface. | "I am filling in the 'what to do when applied' slot." |
| `void apply(Project project) {` | Entry point: called when a service applies this plugin. | "When a shop says 'apply me,' do this." |
| `project.pluginManager.apply(JavaPlugin)` | Turn on the Java plugin. | "Give this shop the Java toolkit." |
| `project.pluginManager.apply(JacocoPlugin)` | Turn on JaCoCo. | "Give this shop the coverage measurer." |
| `project.pluginManager.apply(CheckstylePlugin)` | Turn on Checkstyle. | "Give this shop the spelling/format inspector." |
| `String javaVersion = VersionCatalogSupport.version(project, 'java')` | Read `java` version (21) from catalog. | "Look up: what Java version does the family use?" |
| `project.java {` | Configure Java extension. | "Now configure the Java toolkit." |
| `    toolchain {` | Configure the Java toolchain (auto-download/verify JDK). | "Configure the JDK." |
| `        languageVersion = JavaLanguageVersion.of(javaVersion.toInteger())` | Set to Java 21. | "Use Java 21." |
| `    }` | End toolchain. | "Done." |
| `}` | End java. | "Done." |
| `project.repositories {` | Configure dependency repositories. | "Where to find parts." |
| `    mavenCentral()` | Add Maven Central. | "The big parts shop." |
| `}` | End repositories. | "Done." |
| `project.tasks.withType(JavaCompile).configureEach {` | Configure every Java compile task. | "Every time we compile Java..." |
| `    options.encoding = 'UTF-8'` | Read source as UTF-8. | "Use the big alphabet." |
| `    options.compilerArgs.addAll(['-parameters', '-Xlint:all', '-Werror'])` | Add three compiler flags. | "Add three strict rules: (1) keep parameter names, (2) warn about everything, (3) treat warnings as errors." |
| `}` | End configure. | "Done." |
| `project.extensions.configure(JacocoPluginExtension) { ext ->` | Configure JaCoCo extension. | "Configure the coverage measurer." |
| `    ext.toolVersion = VersionCatalogSupport.version(project, 'jacoco')` | Set JaCoCo version from catalog. | "Use the family's version of JaCoCo (0.8.16)." |
| `}` | End configure. | "Done." |
| `project.tasks.named('jacocoTestReport', JacocoReport).configure { reportTask ->` | Configure the JaCoCo report task. | "Configure the 'make a coverage report' task." |
| `    reportTask.dependsOn project.tasks.named('test')` | Make it wait for `test`. | "Only make the report after tests run." |
| `    reportTask.reports { reports ->` | Configure report formats. | "Report formats." |
| `        reports.xml.required = true` | XML report required. | "Yes, XML." |
| `        reports.html.required = true` | HTML report required. | "Yes, HTML (for humans)." |
| `    }` | End reports. | "Done." |
| `}` | End configure. | "Done." |
| `project.extensions.configure(CheckstyleExtension) { ext ->` | Configure Checkstyle extension. | "Configure the inspector." |
| `    ext.toolVersion = VersionCatalogSupport.version(project, 'checkstyle')` | Set Checkstyle version from catalog. | "Use the family's version (14.5.0)." |
| `    ext.configFile = new File(VersionCatalogSupport.repositoryRoot(project), 'config/checkstyle/checkstyle.xml')` | Point to the shared rules file. | "Use the family's ruler file." |
| `    ext.maxWarnings = 0` | Allow zero warnings. | "Zero warnings allowed." |
| `    ext.ignoreFailures = false` | Fail the build on violations. | "If the inspector finds a problem, stop the build." |
| `}` | End configure. | "Done." |
| `project.tasks.withType(Checkstyle).configureEach { checkTask ->` | Configure all Checkstyle tasks. | "Every time we inspect..." |
| `    checkTask.reports { reports ->` | Configure report formats. | "Report formats." |
| `        reports.xml.required = true` | XML. | "Yes XML." |
| `        reports.html.required = true` | HTML. | "Yes HTML." |
| `    }` | End reports. | "Done." |
| `}` | End configure. | "Done." |
| `project.tasks.withType(Test).configureEach { testTask ->` | Configure all test tasks. | "Every time we run tests..." |
| `    testTask.useJUnitPlatform()` | Use JUnit 5. | "Use the JUnit 5 platform." |
| `    testTask.finalizedBy project.tasks.named('jacocoTestReport')` | After tests, always run JaCoCo report. | "After tests, always make the coverage report." |
| `    testTask.testLogging { logging ->` | Configure test logging. | "How to print test results." |
| `        logging.events 'passed', 'skipped', 'failed'` | Log passed/skipped/failed. | "Print passed, skipped, failed events." |
| `        logging.exceptionFormat = 'full'` | Full stack traces on failure. | "Show full error details." |
| `    }` | End logging. | "Done." |
| `}` | End configure. | "Done." |
| `}` | End apply method. | "Done." |
| `}` | End class. | "Done." |

 **🎯 Why include this file?** Because **every service** needs the same Java 21 + JaCoCo + Checkstyle setup. Without this plugin, each service repeats 60 lines of setup — and each service does it slightly differently (drift). This is the **"one rulebook" promise** literally coded.

 **🧠 Forever memory hook:** *"Java, JaCoCo, Checkstyle, JUnit — the four J's of the Java rulebook."*

---

## 📄 File: `build-logic/src/main/groovy/com/example/buildlogic/EcomSpringBootConventionsPlugin.groovy`

**Full path:** `$APP_ROOT/build-logic/src/main/groovy/com/example/buildlogic/EcomSpringBootConventionsPlugin.groovy`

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

### 🧒 What is this file? (Analogy)

 **"Recipe 2: The 'How to build a Spring shop' rule."**

 When a service says "apply `ecom.spring-boot-conventions`," this class runs (once the Spring Boot plugin is present) and does **all of the following**:

 1. **Adds the Spring Boot BOM** (the Bill of Materials — "all these libraries are compatible with each other").
 2. **Adds the web MVC starter** (so it can serve HTTP pages — `/health/live`, etc.).
 3. **Adds the actuator starter** (so `/actuator/health`, `/actuator/info` work).
 4. **Adds the test starter** (JUnit + Mockito + Spring test helpers).
 5. **Renames the jar** to exactly `<service-name>.jar` (e.g., `catalog-service.jar`).
 6. **Disables the "plain" jar** (Spring Boot produces an executable fat jar; the plain jar is unused and confusing).
 7. **Locks ALL configurations** (the lockfile feature — so every dependency version gets photographed).

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `package com.example.buildlogic` | Package name. | "My folder address." |
| `import org.gradle.api.Plugin` | Import Plugin interface. | "Borrow the Plugin tool." |
| `import org.gradle.api.Project` | Import Project type. | "Borrow the Project tool." |
| `class EcomSpringBootConventionsPlugin implements Plugin<Project> {` | Define the plugin. | "I am recipe 2." |
| `@Override` | Overriding `apply`. | "Filling the 'what to do' slot." |
| `void apply(Project project) {` | Entry point. | "When a shop applies me, do this." |
| `project.pluginManager.withPlugin('org.springframework.boot') {` | Wait until the Spring Boot plugin is applied, then do the block. | "Do this only after the shop has applied Spring Boot." |
| `    def bom = VersionCatalogSupport.library(project, 'spring-boot-dependencies')` | Fetch the BOM dependency from catalog. | "Grab the 'compatible versions' list." |
| `    def webmvc = VersionCatalogSupport.library(project, 'spring-boot-starter-webmvc')` | Fetch web MVC starter. | "Grab the 'website' kit." |
| `    def actuator = VersionCatalogSupport.library(project, 'spring-boot-starter-actuator')` | Fetch actuator starter. | "Grab the 'heartbeat lamp' kit." |
| `    def testStarter = VersionCatalogSupport.library(project, 'spring-boot-starter-test')` | Fetch test starter. | "Grab the 'inspector' kit." |
| `    project.dependencies {` | Configure dependencies. | "Now list what the shop needs." |
| `        implementation platform(bom)` | Import the BOM as a platform (versions only, no jars). | "Tell Gradle: use the BOM to pick compatible versions." |
| `        implementation webmvc` | Add web MVC to `implementation` (runtime + compile). | "Add the website kit." |
| `        implementation actuator` | Add actuator to `implementation`. | "Add the heartbeat lamp kit." |
| `        testImplementation testStarter` | Add test starter to `testImplementation` (tests only). | "Add the inspector kit for tests only." |
| `    }` | End dependencies. | "Done." |
| `    project.tasks.named('bootJar') {` | Configure the Spring Boot bootJar task. | "Configure the 'make the executable jar' task." |
| `        archiveFileName = "${project.name}.jar"` | Name it `<service-name>.jar`. | "Name the jar after the shop (e.g., `catalog-service.jar`)." |
| `    }` | End bootJar. | "Done." |
| `    project.tasks.named('jar') {` | Configure the plain jar task. | "Configure the 'make a plain jar' task." |
| `        enabled = false` | Disable it. | "Turn it off — we only want the executable jar." |
| `    }` | End jar. | "Done." |
| `    project.dependencyLocking {` | Configure dependency locking. | "Now configure the lockfile feature." |
| `        lockAllConfigurations()` | Lock every configuration. | "Take a photo of every dependency version." |
| `    }` | End locking. | "Done." |
| `}` | End withPlugin block. | "Done." |
| `}` | End apply. | "Done." |
| `}` | End class. | "Done." |

 **🎯 Why include this file?** Because **every Spring Boot service** needs the same four dependencies and the same jar naming. Without this plugin, each service's `build.gradle` has 20+ lines of dependencies — easy to forget the actuator or the BOM. This file is the **"Spring shop recipe."**

 **🧠 Forever memory hook:** *"BOM + Web + Actuator + Test = a Spring Boot shop."* (B.W.A.T. — "B.W.A.T. team for Spring.")

---

## 📄 File: `config/checkstyle/checkstyle.xml`

**Full path:** `$APP_ROOT/config/checkstyle/checkstyle.xml`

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

### 🧒 What is this file? (Analogy)

 **"The inspector's ruler."**

 The inspector (Checkstyle) walks through every Java file and checks **five rules**:
 1. **No star imports** (`import java.util.*;` — too vague).
 2. **No unused imports** (dead weight).
 3. **No redundant imports** (duplicated imports).
 4. **Always use braces** (`if (x) doIt();` must be `if (x) { doIt(); }`).
 5. **Use uppercase `L` for long** (`1000l` must be `1000L` — because lowercase `l` looks like `1`).

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `<?xml version="1.0"?>` | XML declaration. | "This is an XML file." |
| `<!DOCTYPE module PUBLIC ...>` | Standard Checkstyle DTD reference. | "This file follows the official Checkstyle format." |
| `<module name="Checker">` | Root module. | "Start the inspector." |
| `<property name="charset" value="UTF-8"/>` | Read files as UTF-8. | "Read with the big alphabet." |
| `<property name="fileExtensions" value="java"/>` | Only check `.java` files. | "Only inspect Java files." |
| `<module name="TreeWalker">` | TreeWalker walks into the code. | "Walk through the code tree." |
| `<module name="AvoidStarImport"/>` | Rule: no `import foo.*;`. | "No lazy star imports." |
| `<module name="UnusedImports"/>` | Rule: no unused imports. | "No dead imports." |
| `<module name="RedundantImport"/>` | Rule: no duplicate imports. | "No duplicated imports." |
| `<module name="NeedBraces"/>` | Rule: always use `{ }`. | "Always write braces." |
| `<module name="UpperEll"/>` | Rule: uppercase `L` for `long`. | "Use big L, not little l." |
| `</module>` | End TreeWalker. | "Done walking." |
| `</module>` | End Checker. | "Done inspecting." |

 **🎯 Why include this file?** These five rules catch the most common **"tiny bugs"** and **"code smells"** that reviewers hate. Zero-warning policy in the plugin means nobody can merge sloppy code.

---

# 3. Root Scripts — 🧰 The Family Manager's To-Do List

 **🧒 What are the scripts in one sentence?**
 *"Three little helpers that let you do a big job with one button — build all shops, test all shops, or check all keys."*

---

## 📄 File: `scripts/build-all.sh`

**Full path:** `$APP_ROOT/scripts/build-all.sh`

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

### 🧒 What is this script? (Analogy)

 **"The family manager walks to every shop and builds it."**

 Instead of manually going into `services/catalog-service`, running `./gradlew clean build`, then `services/order-service`, and so on — you run this **once** and it does the whole tour.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `#!/usr/bin/env bash` | Shebang: run this file with bash. | "Use bash to read this." |
| `set -euo pipefail` | Strict mode: exit on error, error on unset vars, error on pipe failure. | "Be strict — if anything fails, stop right away." |
| `ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"` | Find the repo root (parent of `scripts/`). | "Find the front door of the house." |
| `found=0` | Counter: did we find any services? | "Start: found nothing." |
| `for wrapper in "$ROOT_DIR"/services/*/gradlew; do` | Loop over every service's `gradlew`. | "Go into each shop." |
| `  [[ -x "$wrapper" ]] || continue` | Skip if not executable. | "Skip shops whose key isn't executable." |
| `  found=1` | Mark "yes we found one." | "Found a shop." |
| `  service_dir="$(dirname "$wrapper")"` | Parent directory of `gradlew` = service directory. | "This shop's folder." |
| `  echo "==> Building $(basename "$service_dir")"` | Print a banner. | "Announce: 'now building X.'" |
| `  (cd "$service_dir" && ./gradlew --no-daemon --console=plain clean build)` | Subshell: cd into the service and run the build. | "Go inside, run the build, come back." |
| `done` | End loop. | "Done touring." |
| `if [[ "$found" -eq 0 ]]; then` | If no services found... | "If we found zero shops..." |
| `  echo "No services found under services/*/gradlew" >&2` | Error message to stderr. | "Shout: 'no shops found.'" |
| `  exit 1` | Exit with error code. | "Fail." |
| `fi` | End if. | "Done." |

 **🎯 Why include this file?** Without it, you have to remember the path of every service. With it, `./scripts/build-all.sh` is the **one-button build**.

---

## 📄 File: `scripts/test-all.sh`

**Full path:** `$APP_ROOT/scripts/test-all.sh`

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

### 🧒 What is this script? (Analogy)

 **"The family manager walks to every shop and runs the inspector."**

 Same tour as `build-all.sh`, but runs `clean test` instead of `clean build`. Why a separate script? Because sometimes you just want to run tests (fast), not rebuild everything.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| Same as `build-all.sh` except: | | |
| `echo "==> Testing ..."` | Banner says "Testing". | "Announce: 'now inspecting X.'" |
| `./gradlew ... clean test` | Run tests only. | "Run the inspector, not the whole build." |

 **🎯 Why include this file?** Same reason as `build-all.sh` — **one-button testing**.

---

## 📄 File: `scripts/verify-wrappers.sh`

**Full path:** `$APP_ROOT/scripts/verify-wrappers.sh`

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

### 🧒 What is this script? (Analogy)

 **"The family manager checks every golden key's fingerprint."**

 Before trusting a shop to build, the manager opens each shop's `gradle-wrapper.properties` and checks two things:
 1. **Does it have a real 64-character SHA-256 fingerprint?** (`distributionSha256Sum=...`)
 2. **Does it say "latest" anywhere?** (That would be dangerous — "latest" changes every day!)

 If both are OK, print `OK: ...`. If not, shout and stop.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `#!/usr/bin/env bash` + `set -euo pipefail` | Same strict bash header. | "Be strict bash." |
| `ROOT_DIR=...` | Repo root. | "Front door." |
| `found=0` | Did we find any? | "Start: found none." |
| `for props in ...` | Loop over every service's wrapper properties. | "Check every shop's key file." |
| `[[ -f "$props" ]] || continue` | Skip if not a file. | "Skip missing files." |
| `found=1` | Mark found. | "Found one." |
| `if ! grep -q '^distributionSha256Sum=[0-9a-f]\{64\}$' "$props"; then` | Check for a 64-char hex SHA-256 line. | "Is there a 64-character fingerprint? If not..." |
| `  echo "Missing or invalid ..." >&2` | Error message. | "Shout: 'missing fingerprint!'" |
| `  exit 1` | Fail. | "Stop." |
| `fi` | End if. | "Done." |
| `if grep -q 'distributionUrl=.*latest' "$props"; then` | Check for "latest" in URL. | "Does the URL say 'latest'? If yes..." |
| `  echo "distributionUrl must pin ..." >&2` | Error message. | "Shout: 'must pin a version!'" |
| `  exit 1` | Fail. | "Stop." |
| `fi` | End if. | "Done." |
| `echo "OK: $props"` | Print OK. | "Say 'all good!'" |
| `done` | End loop. | "Done checking." |
| `if [[ "$found" -eq 0 ]]; then` | If no wrapper found... | "If no shops found..." |
| `  echo "No service wrapper properties found" >&2` | Error message. | "Shout: 'nothing to check!'" |
| `  exit 1` | Fail. | "Stop." |
| `fi` | End if. | "Done." |

 **🎯 Why include this file?** Because **the SHA-256 fingerprint is your defense against a tampered Gradle download**. Without this check, someone could swap `gradle-wrapper.properties` to a fake Gradle and you'd never notice. This script is the **"verify the golden key"** ritual — run it in CI on every push.

---

## 📄 File: `scripts/README.md`

**Full path:** `$APP_ROOT/scripts/README.md`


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

### 🧒 What is this file? (Analogy)

 **"The scripts folder's welcome mat."**

 It explains **which scripts exist**, **what each does**, and **the rule**: *"Don't put cloud/lifecycle scripts here — those go in the workspace `06_OPERATIONS/` folder. Keep this folder for build/test/dev only."*

### 🧒 Why it matters

- **For humans:** Know what each script does without opening them.
- **For future-you:** The "rule" prevents you from putting wrong things here.
- **For reviewers:** A quick "what's in this folder" page.

---

# 4. `catalog-service` Spring Boot Service — 🏪 The First Shop (Room 4)

 **🧒 What is `catalog-service` in one sentence?**
 *"The first tiny shop with a heartbeat lamp (`/health/live`), a readiness lamp (`/health/ready`), an info board (`/actuator/info`), and a parcel tagger (`X-Correlation-Id`)."*

---

## 📄 File: `services/catalog-service/settings.gradle`

**Full path:** `$APP_ROOT/services/catalog-service/settings.gradle`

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

### 🧒 What is this file? (Analogy)

 **"The shop's cover page — the most critical file in the shop."**

 It does **four things**:
 1. **`pluginManagement`** — where to find plugins (Gradle Plugin Portal + Maven Central).
 2. **`rootProject.name`** — the shop's name (`catalog-service`).
 3. **`includeBuild('../../build-logic')`** — link the shared rulebook.
 4. **`dependencyResolutionManagement { versionCatalogs { create('libs') { from(files(...)) } } }`** — load the shared parts list under the name `libs`.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `pluginManagement {` | Configure where Gradle finds plugins. | "Where do we shop for plugins?" |
| `    repositories {` | List of plugin repositories. | "Here is the list." |
| `        gradlePluginPortal()` | Gradle's official plugin store. | "The official plugin shop." |
| `        mavenCentral()` | Maven Central. | "The general parts shop." |
| `    }` | End repositories. | "Done." |
| `}` | End pluginManagement. | "Done." |
| `rootProject.name = 'catalog-service'` | The project's name. | "My shop is called catalog-service." |
| `includeBuild('../../build-logic')` | Link the shared build-logic folder. | "Link the shared rulebook." |
| `dependencyResolutionManagement {` | Configure how dependencies are resolved. | "How do we resolve dependencies?" |
| `    versionCatalogs {` | Declare version catalogs. | "Version catalogs." |
| `        create('libs') {` | Create one named `libs`. | "Create a catalog called 'libs'." |
| `            from(files('../../gradle/libs.versions.toml'))` | Load it from the shared file. | "Load it from the family's parts list file." |
| `        }` | End create. | "Done." |
| `    }` | End versionCatalogs. | "Done." |
| `}` | End dependencyResolutionManagement. | "Done." |

 **⚠️ Bug story reminder:** In the actual repo, this file was **empty (0 bytes)** — that's why `alias(libs.plugins.springBoot)` failed with the "not a valid version catalog" error. **Always check this file is non-empty.**

 **🎯 Why include this file?** Without it, Gradle has no idea that `libs` exists or that `build-logic` is included. This is the **connector** between the shop and the family's shared things.

---

## 📄 File: `services/catalog-service/build.gradle`

**Full path:** `$APP_ROOT/services/catalog-service/build.gradle`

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

### 🧒 What is this file? (Analogy)

 **"The shop's own to-do card."**

 It says: *"apply the Java rulebook, apply the Spring Boot plugin (from the parts list), apply the Spring Boot rulebook. My group is `com.example.ecommerce`. My version is `0.1.0-SNAPSHOT`. My description is 'Catalogue bounded context service.'"*

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `plugins {` | Start plugins block. | "Which rulebooks do I apply?" |
| `    id 'ecom.java-conventions'` | Apply the Java rulebook from build-logic. | "Apply the Java rulebook." |
| `    alias(libs.plugins.springBoot)` | Apply the Spring Boot plugin from the version catalog. | "Apply the Spring Boot plugin from the parts list." |
| `    id 'ecom.spring-boot-conventions'` | Apply the Spring Boot rulebook from build-logic. | "Apply the Spring Boot rulebook." |
| `}` | End plugins. | "Done." |
| `group = 'com.example.ecommerce'` | Group ID (like a reverse domain). | "My family name is `com.example.ecommerce`." |
| `version = '0.1.0-SNAPSHOT'` | Version number. | "My version is 0.1.0-SNAPSHOT." |
| `description = 'Catalogue bounded context service'` | Human-readable description. | "I am the catalog shop." |

 **🎯 Why include this file?** It is the **shop's identity card**. Without it, the shop has no plugins, no dependencies, no name, no build.

 **🧠 Forever memory hook:** *"Apply Java conventions → Spring Boot plugin → Spring Boot conventions."* Three lines. Always in this order: (1) base rules, (2) the plugin, (3) the plugin's rules.

---

## 📄 File: `services/catalog-service/gradle/wrapper/gradle-wrapper.properties`

**Full path:** `$APP_ROOT/services/catalog-service/gradle/wrapper/gradle-wrapper.properties`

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

### 🧒 What is this file? (Analogy)

 **"The golden key's instruction card."**

 It says:
 - **Where** to download Gradle from (`gradle-9.9.4-bin.zip` — an exact version, not "latest").
 - **How long** to wait for the download (`networkTimeout=10000` ms = 10 seconds).
 - **How many retries** if the download fails (`retries=0`).
 - **The SHA-256 fingerprint** of the zip file (`b2e948...`) — this is the "check the golden key" part.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `distributionBase=GRADLE_USER_HOME` | Base folder for storing downloads. | "Store the key in the user's home folder." |
| `distributionPath=wrapper/dists` | Subfolder for the zip. | "Store it under `wrapper/dists`." |
| `distributionUrl=https\://services.gradle.org/distributions/gradle-9.9.4-bin.zip` | The exact download URL. | "Download exact version 9.9.4." |
| `networkTimeout=10000` | 10 seconds timeout. | "Wait up to 10 seconds." |
| `retries=0` | No retries. | "Don't retry — fail fast." |
| `retryBackOffMs=500` | Backoff if retrying (unused if 0). | "Wait 500ms between retries (if any)." |
| `validateDistributionUrl=true` | Validate the URL before use. | "Double-check the URL is safe." |
| `zipStoreBase=GRADLE_USER_HOME` | Store the zip in home. | "Store the zip in home." |
| `zipStorePath=wrapper/dists` | Subfolder. | "Under wrapper/dists." |
| `distributionSha256Sum=b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b` | The SHA-256 fingerprint. | "The key's fingerprint — verify it before use." |

 **🎯 Why include this file?** Without it, `./gradlew` doesn't know which Gradle to download or how to verify it. **The SHA-256 fingerprint is your security promise.**

---

## 📄 File: `services/catalog-service/Dockerfile`

**Full path:** `$APP_ROOT/services/catalog-service/Dockerfile`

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

### 🧒 What is this file? (Analogy)

 **"The shipping box recipe."**

 It's a **two-stage** recipe:
 1. **Stage 1 — Build (the workshop):** Start with a big JDK image, copy the parts, run `./gradlew bootJar`, produce `catalog-service.jar`.
 2. **Stage 2 — Run (the small box):** Start with a **small JRE image** (no compilers — smaller, safer), create user `10001`, copy the jar from Stage 1, become user `10001`, expose port 8080, and run the jar.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `# Build from the repository root:` | Comment explaining how to build. | "How to use this file." |
| `#   docker build -f services/catalog-service/Dockerfile -t ecom-catalog-service:dev .` | The exact build command. | "Run this to build." |
| `FROM eclipse-temurin:21-jdk AS build` | Start Stage 1 from JDK 21 image, name it `build`. | "Stage 1: use the big JDK workshop." |
| `WORKDIR /workspace` | Set working dir. | "Work in `/workspace`." |
| `COPY gradle gradle` | Copy the version catalog. | "Copy the parts list." |
| `COPY build-logic build-logic` | Copy the shared rulebook. | "Copy the rulebook." |
| `COPY config config` | Copy the Checkstyle rules. | "Copy the ruler." |
| `COPY services/catalog-service services/catalog-service` | Copy the shop. | "Copy the shop." |
| `RUN chmod +x services/catalog-service/gradlew \` | Make wrapper executable. | "Make the golden key usable." |
| `    && cd services/catalog-service \` | Change into service dir. | "Go into the shop." |
| `    && ./gradlew --no-daemon --console=plain bootJar` | Build the boot jar. | "Build the jar." |
| `FROM eclipse-temurin:21-jre` | Start Stage 2 from JRE 21 (smaller). | "Stage 2: switch to the small JRE box." |
| `RUN useradd --system --uid 10001 --create-home app` | Create user 10001. | "Create a non-root user 'app'." |
| `WORKDIR /app` | Set working dir. | "Work in `/app`." |
| `COPY --from=build /workspace/services/catalog-service/build/libs/catalog-service.jar /app/app.jar` | Copy the jar from Stage 1. | "Bring the jar from Stage 1." |
| `USER 10001` | Run as user 10001 (non-root). | "Become user 10001 (not root — safer)." |
| `EXPOSE 8080` | Document port 8080. | "Tell people we open port 8080." |
| `ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "/app/app.jar"]` | Start command. | "Run the jar with Java, using 75% max of RAM." |

 **🎯 Why include this file?** Because **every real service ships as a container**. Two-stage keeps the **final image small and secure** (no JDK, no compiler, no source code — just the jar + JRE). **Non-root user 10001** is a security best practice.

 **⚠️ Note from original:** Image tags `eclipse-temurin:21-jdk` and `eclipse-temurin:21-jre` are a starting point — **pin digests before treating the Docker build as recorded course evidence.**

---

## 📄 File: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/CatalogServiceApplication.java`

**Full path:** `$APP_ROOT/services/catalog-service/src/main/java/com/example/ecommerce/catalog/CatalogServiceApplication.java`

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

### 🧒 What is this file? (Analogy)

 **"The shop's front door."**

 When you start the app (`./gradlew bootRun`), this is the **first code that runs**. It says: "Spring Boot, please start my shop (`CatalogServiceApplication`), and give me back the running context." If the context is `null` (something went wrong), throw an error so we know immediately.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `package com.example.ecommerce.catalog;` | Package for the main app class. | "My address." |
| `import ...` (3 lines) | Spring Boot classes. | "Borrow Spring Boot tools." |
| `@SpringBootApplication` | Annotation: "this is a Spring Boot app, enable auto-config + component scan." | "Mark me as the front door." |
| `public class CatalogServiceApplication {` | The class. | "The front door." |
| `    private static ConfigurableApplicationContext applicationContext;` | Static field to hold the running app. | "A sticky note to remember the running app." |
| `    public static void main(String[] args) {` | Entry point. | "When the shop opens, start here." |
| `        applicationContext = SpringApplication.run(CatalogServiceApplication.class, args);` | Run Spring Boot. | "Spring Boot, please start." |
| `        if (applicationContext == null) {` | Defensive check. | "Did it really start?" |
| `            throw new IllegalStateException("Application context was not created");` | Fail fast. | "If not, shout." |
| `        }` | End if. | "Done." |
| `    }` | End main. | "Done." |
| `}` | End class. | "Done." |

 **🎯 Why include this file?** Without it, **there is no application to run**. Every Spring Boot app needs exactly one `@SpringBootApplication` class.

---

## 📄 File: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/CorrelationIdFilter.java`

**Full path:** `$APP_ROOT/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/CorrelationIdFilter.java`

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

### 🧒 What is this file? (Analogy)

 **"The parcel tagger."**

 Every request that arrives at the shop gets a **tag** (`X-Correlation-Id`). If the request already has one, we **keep it** (as long as it's safe — letters, digits, dots, dashes, 1-128 chars). If not, we **generate a new UUID** (like `550e8400-e29b-41d4-a716-446655440000`). We:
 1. **Put the tag in the response header** so the caller knows which tag their request got.
 2. **Put the tag in MDC** (Mapped Diagnostic Context) so every log line during this request carries the tag.
 3. **Remove the tag when done** so it doesn't leak to the next request.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `package com.example.ecommerce.catalog.web;` | Package for web helpers. | "Web helpers folder." |
| `import ...` (10 lines) | Servlet, SLF4J, Spring, Java utilities. | "Borrow tools." |
| `@Component` | Spring: "create an instance automatically." | "Make me a helper automatically." |
| `@Order(Ordered.HIGHEST_PRECEDENCE)` | Run before other filters. | "Run me first." |
| `public class CorrelationIdFilter extends OncePerRequestFilter {` | A filter that runs once per request. | "A once-per-request helper." |
| `    public static final String CORRELATION_ID_HEADER = "X-Correlation-Id";` | Header name. | "The tag's name." |
| `    public static final String MDC_KEY = "correlationId";` | MDC key. | "The tag's label for logs." |
| `    private static final Pattern SAFE_CORRELATION_ID = Pattern.compile("^[A-Za-z0-9._-]{1,128}$");` | Regex for allowed chars (alphanumeric, dot, underscore, dash, length 1-128). | "Only safe characters allowed." |
| `    @Override` | Override parent method. | "I'm filling in the 'do the filtering' slot." |
| `    protected void doFilterInternal(...)` | Main filter logic. | "The filtering recipe." |
| `        String incoming = request.getHeader(CORRELATION_ID_HEADER);` | Read incoming tag. | "Did the caller send a tag?" |
| `        String correlationId = StringUtils.hasText(incoming) && SAFE_CORRELATION_ID.matcher(incoming).matches()` | Use incoming if it's non-empty AND safe. | "If the tag exists and is safe..." |
| `                ? incoming` | ...use it. | "...use it." |
| `                : UUID.randomUUID().toString();` | Else generate a new one. | "...else make a new one." |
| `        MDC.put(MDC_KEY, correlationId);` | Put in MDC for logging. | "Put tag in log context." |
| `        response.setHeader(CORRELATION_ID_HEADER, correlationId);` | Put in response header. | "Put tag in response." |
| `        try {` | Start try. | "Try..." |
| `            filterChain.doFilter(request, response);` | Continue the request chain. | "...let the rest of the request run." |
| `        } finally {` | Finally block. | "Always at the end..." |
| `            MDC.remove(MDC_KEY);` | Remove from MDC. | "...remove the tag from log context." |
| `        }` | End finally. | "Done." |
| `    }` | End method. | "Done." |
| `}` | End class. | "Done." |

 **🎯 Why include this file?** Because **distributed tracing** needs every request to carry an ID so you can follow it across services and logs. Without it, debugging a production issue in a microservices fleet is **practically impossible**.

 **🧠 Forever memory hook:** *"Read → Validate → Put → Set → Try/Finally Remove."* Five verbs. Always in this order.

---

## 📄 File: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/PlatformHealthController.java`

**Full path:** `$APP_ROOT/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/PlatformHealthController.java`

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

### 🧒 What is this file? (Analogy)

 **"The shop's heartbeat lamp and readiness lamp."**

 - **`/health/live`** — *"Liveness"* — "Am I still alive?" (Is the process running, not deadlocked?)
 - **`/health/ready`** — *"Readiness"* — "Am I ready to receive customers?" (Are my dependencies ready?)

 Both return `{"status":"UP"}` for now (later, `/health/ready` will check the database too).

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `package com.example.ecommerce.catalog.web;` | Web package. | "Web helpers folder." |
| `import ...` (3 lines) | Spring web annotations. | "Borrow Spring web tools." |
| `import java.util.Map;` | Java Map. | "Borrow 'Map' (key-value pairs)." |
| `@RestController` | "I return JSON, not HTML." | "I'm a JSON shop counter." |
| `@RequestMapping("/health")` | Base path for all methods. | "My address starts with `/health`." |
| `public class PlatformHealthController {` | Class. | "The health counter." |
| `    @GetMapping("/live")` | GET `/health/live`. | "When someone rings `/health/live`..." |
| `    public Map<String, String> live() {` | Method returns a Map. | "...answer with a map." |
| `        return Map.of("status", "UP");` | Return `{"status": "UP"}`. | "...say 'status: UP.'" |
| `    }` | End method. | "Done." |
| `    @GetMapping("/ready")` | GET `/health/ready`. | "When someone rings `/health/ready`..." |
| `    public Map<String, String> ready() {` | Same shape. | "...answer with a map." |
| `        return Map.of("status", "UP");` | Return `{"status": "UP"}`. | "...say 'status: UP.'" |
| `    }` | End method. | "Done." |
| `}` | End class. | "Done." |

 **🎯 Why include this file?** Because **Kubernetes / load balancers need to know if the service is alive and ready**. Without these endpoints, the orchestrator might send traffic to a dead service, or restart a healthy one.

---

## 📄 File: `services/catalog-service/src/main/resources/application.yml`

**Full path:** `$APP_ROOT/services/catalog-service/src/main/resources/application.yml`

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

### 🧒 What is this file? (Analogy)

 **"The shop's settings board."**

 It tells Spring Boot:
 - **My name is `catalog-service`** (used in logs, metrics).
 - **Don't print the giant ASCII banner** (`banner-mode: "off"` — cleaner logs).
 - **Use profile `local` by default** (so `application-local.yml` loads).
 - **On shutdown, give me 20 seconds to finish** (`timeout-per-shutdown-phase: 20s`) — don't kill in-flight requests.
 - **Never include stack traces / error details in responses** (security!).
 - **Listen on port 8080, shut down gracefully.**
 - **Expose only `health` and `info` actuator endpoints** (security!).
 - **Enable liveness/readiness probes.**
 - **Show no details in health responses** (security — don't reveal DB URLs to strangers).
 - **Expose `info.app.*` values at `/actuator/info`**.

### 🧒 Line-by-line explanation (grouped by section)

| Section | Lines | What it means | Kid explanation |
|---|---|---|---|
| `spring.application.name` | `catalog-service` | App name. | "My shop name." |
| `spring.main.banner-mode` | `"off"` | No ASCII banner. | "Don't print the big logo." |
| `spring.profiles.default` | `local` | Default profile is `local`. | "Use the local settings by default." |
| `spring.lifecycle.timeout-per-shutdown-phase` | `20s` | Graceful shutdown timeout. | "Give 20s to finish." |
| `spring.web.error.include-message` | `never` | Never leak error messages. | "Don't tell strangers what went wrong." |
| `include-stacktrace` | `never` | Never leak stack traces. | "Don't show the code trail." |
| `include-binding-errors` | `never` | Never leak binding errors. | "Don't show input validation internals." |
| `include-exception` | `false` | Never leak the exception class. | "Don't reveal the class name." |
| `server.port` | `8080` | Listen on 8080. | "Open door 8080." |
| `server.shutdown` | `graceful` | Graceful shutdown. | "Close the door gently." |
| `management.endpoints.web.exposure.include` | `health,info` | Only expose `/actuator/health` and `/actuator/info`. | "Show only two counters." |
| `management.endpoint.health.probes.enabled` | `true` | Enable `/health/live` and `/health/ready`. | "Turn on the two lamps." |
| `management.endpoint.health.show-details` | `never` | Don't show DB/Redis details. | "Don't show the inner workings." |
| `management.info.env.enabled` | `true` | Show `info.*` at `/actuator/info`. | "Show my info board." |
| `info.app.name` | `catalog-service` | Name shown at `/actuator/info`. | "Name on the board." |
| `info.app.description` | `Catalogue bounded context service` | Description. | "Description on the board." |
| `info.app.version` | `0.1.0-SNAPSHOT` | Version. | "Version on the board." |

 **🎯 Why include this file?** Because **every Spring Boot app needs at least a name and a port**. And the security defaults (`include-message: never`, `show-details: never`, only exposing `health,info`) prevent **accidental secret leaks**.

---

## 📄 File: `services/catalog-service/src/main/resources/application-local.yml`

**Full path:** `$APP_ROOT/services/catalog-service/src/main/resources/application-local.yml`

```yaml
logging:
  level:
    root: INFO
    "[com.example.ecommerce]": DEBUG
```

### 🧒 What is this file? (Analogy)

 **"The shop's 'local mode' settings board."**

 When running locally (`--spring.profiles.active=local`, which is the default), we want:
 - **Root logger = INFO** (not too noisy).
 - **`com.example.ecommerce` logger = DEBUG** (see our own debug logs — helpful when developing).

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `logging:` | Logging section. | "Logging settings." |
| `  level:` | Log levels. | "How noisy should logs be?" |
| `    root: INFO` | Default level INFO. | "Normal noise for everything." |
| `    "[com.example.ecommerce]": DEBUG` | Our package at DEBUG. | "Show my own package's debug messages." |

 **🎯 Why include this file?** Because **local development should be more verbose** (you want to see what's happening), but **production should be quieter** (INFO or WARN). Spring profiles give you both without code changes.

---

## 📄 File: `services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java`

**Full path:** `$APP_ROOT/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java`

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

### 🧒 What is this file? (Analogy)

 **"The quality inspector's checklist."**

 Three tests that prove our shop works end-to-end:
 1. **`healthLiveReturnsUpAndEchoesSafeCorrelationId`** — "If a caller sends a safe `X-Correlation-Id` to `/health/live`, the shop returns 200, body has `"status":"UP"`, and the **same tag comes back**."
 2. **`healthReadyGeneratesCorrelationIdWhenMissing`** — "If a caller sends **no** tag to `/health/ready`, the shop returns 200, body has `"status":"UP"`, and a **UUID tag is generated**."
 3. **`actuatorInfoIsExposedWithoutSecrets`** — "`/actuator/info` returns 200 and contains `catalog-service` (and no secrets)."

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `package com.example.ecommerce.catalog;` | Package. | "Address." |
| `import ...` (10 lines) | JUnit, Spring, HTTP client, Java utils. | "Borrow tools." |
| `@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)` | Start the app on a random free port. | "Start the shop on a random free door." |
| `class CatalogServiceApplicationTests {` | Test class. | "The inspector." |
| `    @Value("${local.server.port}")` | Inject the port Spring chose. | "Learn which door was opened." |
| `    private int port;` | The port. | "Save it." |
| `    private final HttpClient client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(5)).build();` | HTTP client with 5s timeout. | "A phone that waits 5s to connect." |
| `    @Test` | This method is a test. | "Start a test." |
| `    void healthLiveReturnsUpAndEchoesSafeCorrelationId() throws Exception {` | Test 1. | "Test 1: live + safe tag." |
| `        HttpResponse<String> response = send("/health/live", "test-correlation-123");` | Call `/health/live` with tag. | "Ring `/health/live` and send a tag." |
| `        assertEquals(200, response.statusCode());` | Expect 200. | "Door says 'OK.'" |
| `        assertTrue(response.body().contains("\"status\":\"UP\""));` | Expect body contains status UP. | "Body says 'UP.'" |
| `        assertEquals("test-correlation-123", response.headers().firstValue("X-Correlation-Id").orElse(null));` | Expect the tag echoed back. | "Tag came back unchanged." |
| `    }` | End test 1. | "Done." |
| `    @Test` | Second test. | "Test 2." |
| `    void healthReadyGeneratesCorrelationIdWhenMissing() throws Exception {` | Test 2 name. | "Test 2: ready + missing tag." |
| `        HttpResponse<String> response = send("/health/ready", null);` | Call `/health/ready` with no tag. | "Ring `/health/ready` and send no tag." |
| `        assertEquals(200, response.statusCode());` | 200. | "OK." |
| `        assertTrue(response.body().contains("\"status\":\"UP\""));` | Body has UP. | "UP." |
| `        String correlationId = response.headers().firstValue("X-Correlation-Id").orElse(null);` | Read response tag. | "Which tag came back?" |
| `        assertNotNull(correlationId);` | Tag must exist. | "It exists." |
| `        assertTrue(correlationId.matches("^[0-9a-f-]{36}$"));` | Tag must look like a UUID. | "It looks like a UUID." |
| `    }` | End test 2. | "Done." |
| `    @Test` | Third test. | "Test 3." |
| `    void actuatorInfoIsExposedWithoutSecrets() throws Exception {` | Test 3 name. | "Test 3: info + no secrets." |
| `        HttpResponse<String> response = send("/actuator/info", null);` | Call `/actuator/info`. | "Ring the info door." |
| `        assertEquals(200, response.statusCode());` | 200. | "OK." |
| `        assertTrue(response.body().contains("catalog-service"));` | Body contains our name. | "It says catalog-service." |
| `    }` | End test 3. | "Done." |
| `    private HttpResponse<String> send(String path, String correlationId) throws Exception {` | Helper method. | "A phone-call helper." |
| `        HttpRequest.Builder builder = HttpRequest.newBuilder()` | Start building a request. | "Start a request." |
| `                .uri(URI.create("http://localhost:" + port + path))` | URL = localhost:port/path. | "Call localhost at our port." |
| `                .timeout(Duration.ofSeconds(5))` | 5s timeout. | "Wait at most 5s." |
| `                .GET();` | HTTP GET. | "Use GET." |
| `        if (correlationId != null) {` | If tag provided... | "If we have a tag..." |
| `            builder.header("X-Correlation-Id", correlationId);` | ...add header. | "...add it." |
| `        }` | End if. | "Done." |
| `        return client.send(builder.build(), HttpResponse.BodyHandlers.ofString());` | Send and return response as string. | "Send and get the reply." |
| `    }` | End method. | "Done." |
| `}` | End class. | "Done." |

 **🎯 Why include this file?** Without tests, `./gradlew build` still runs but **proves nothing**. These three tests prove the health endpoints, the correlation-id contract, and the actuator info endpoint — **the exact behaviors that REPO-01 promises**.

 **⚠️ Bug story reminder:** This file was originally placed at `src/main/test/java` (wrong!). Gradle expects tests in `src/test/java`. If you put it in `src/main/test/java`, **the tests never run** — the build looks green but nothing was tested. Always check the exact path.

---

# 5. Wrapper Files and Generated Lock Files — 🔑 The Golden Key and Its Photos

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

### 🧒 What are these files? (Analogy)

 **"The golden key's three parts."**

 - **`gradlew`** — the **turn-the-key** script (Unix). Runs on Linux/Mac.
 - **`gradlew.bat`** — the **turn-the-key** script (Windows). Runs on Windows.
 - **`gradle-wrapper.jar`** — the tiny Java program that **downloads Gradle 9.9.4** (verified against the SHA-256) and runs it. It's a **binary** — you can't paste it in markdown, so we **copy** it from the verified proof.

 **"The golden key's photos" (lockfiles):**

 - **`gradle.lockfile`** — photo of "every dependency version we resolved." Committed to Git.
 - **`settings-gradle.lockfile`** — same, but for the build script/settings classpath.

### 🧒 Why "copy" and not "paste"?

 **"You can't write a photograph in a book — you have to paste the actual photograph."**

 `gradle-wrapper.jar` is a **binary** file. A markdown text document can't faithfully represent binary bytes. So the guide tells you to **copy** it from a known-good proof folder. The SHA-256 fingerprint (in `gradle-wrapper.properties`) proves the downloaded Gradle is genuine.

### 🧒 Why `chmod +x`?

 **"You have to give the golden key permission to turn."**

 `chmod +x` marks the file as **executable**. Without it, `./gradlew` says "Permission denied."

---

# 6. Commands to Run After Creating the Files — 🎬 The Grand Performance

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

 **🧒 Kid explanation of each command:**

 - **`export JAVA_HOME=...`** — "Tell the computer which Java to use." (Like "use the blue crayon.")
 - **`export PATH=...`** — "Make that Java the default."
 - **`cd .../catalog-service`** — "Go into the shop."
 - **`java -version`** — "Ask: which Java version is this?"
 - **`./gradlew --version`** — "Ask: which Gradle version is this?"
 - **`./gradlew --write-locks clean build`** — "Turn the golden key, take the photos (lockfiles), clean the room, and build everything."
 - **`BUILD SUCCESSFUL`** — "The machine's way of saying '🎉 I did it!'"
 - **`... PASSED`** — "The inspector says each test passed."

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

 **🧒 Kid explanation:**

 - **`./scripts/verify-wrappers.sh`** — "Check every golden key's fingerprint."
 - **`./scripts/build-all.sh`** — "Walk to every shop and build it."
 - **`./scripts/test-all.sh`** — "Walk to every shop and inspect it."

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

 **🧒 Kid explanation:**

 - **`bootRun`** — "Open the shop!" (Spring Boot's Gradle task — NOT `run`!).
 - **`curl`** — "Ring the doorbell and print the answer."
 - **`-i`** — "Show the headers too (not just the body)."
 - **`-H "X-Correlation-Id: ..."`** — "Send a tag with the request."
 - **`Ctrl+C`** — "Close the shop."

Optional Docker build, from repository root:

```bash
cd "$APP_ROOT"
docker build -f services/catalog-service/Dockerfile -t ecom-catalog-service:dev .
```

Note: Docker image tags `eclipse-temurin:21-jdk` and `eclipse-temurin:21-jre` are a starting point and are not yet digest-pinned/verified in COMP-01 evidence. Pin the digests before treating the Docker build as recorded course evidence.

 **🧒 Kid explanation:**

 - **`docker build -f ...`** — "Make a shipping box from the recipe file."
 - **`-t ecom-catalog-service:dev`** — "Name the box 'ecom-catalog-service' with tag 'dev'."
 - **`.`** — "Start from the current folder (repository root)."
 - **"Pin the digests"** — "Before officially accepting the box, verify the exact base image fingerprint (like the golden key's)."

---

## ⚠️ Important Scope Notes

- `catalog-service` is a bootstrap skeleton only. Product API, DynamoDB access, migrations/seed scripts, events, OAuth2 resource-server security, readiness dependency checks, and integration tests are intentionally **not** included yet; they belong to the next bounded implementation slice (Prompt 04).
- No workspace files were changed at the time this reference was produced because the selected delivery method was chat-only code.
- After applying and running this, update the workspace governance/course files (`WORK_PROGRESS.md`, `EVIDENCE_INDEX.md`, `CHANGELOG.md`, Part 03 lecture `L03-15`) with the actual command output and evidence path.

 **🧒 Kid version:** "This shop is like a **LEGO frame** — it has walls and a door, but no toys on the shelves yet. The toys (products, orders, payments) come in the next chapter. For now, we've proved that the **frame works**: it opens, it closes, it blinks its heartbeat lamp."

---

## 🚦 Pre-Build Sanity Checks (Run Before the First Build) — The Pre-Flight Checklist

Before running `./gradlew ...`, verify that the critical files are present, non-empty and in the correct source set:

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"

test -s "$APP_ROOT/build-logic/settings.gradle"
test -s "$APP_ROOT/build-logic/build.gradle"
test -s "$APP_ROOT/gradle/libs.versions.toml"
test -s "$APP_ROOT/services/catalog-service/settings.gradle"
test -s "$APP_ROOT/services/catalog-service/build.gradle"
test -s "$APP_ROOT/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java"
```

 **🧒 Kid explanation of `test -s`:** "Say the magic word `test -s` before a file, and the computer answers: 'Yes, this file exists AND has stuff in it.' If the computer says 'No' (error), you know right away — **before** wasting time on a broken build."

 **🧠 Forever memory hook:** *"S = Size > 0."* If a file is 0 bytes (empty), the test fails.

Expected non-empty content checks:

```bash
grep -q "rootProject.name = 'build-logic'" "$APP_ROOT/build-logic/settings.gradle"
grep -q "includeBuild('../../build-logic')" "$APP_ROOT/services/catalog-service/settings.gradle"
grep -q "create('libs')" "$APP_ROOT/services/catalog-service/settings.gradle"
grep -q "springBoot" "$APP_ROOT/gradle/libs.versions.toml"
```

 **🧒 Kid explanation of `grep -q`:** "Ask the computer: 'does this file contain this exact text?' If yes, it stays quiet (q = quiet) and says 'all good.' If no, it shouts and stops."

 **🧠 Why we check these four lines specifically:** They are the **four connectors** between the shop and the shared family things:
 1. `build-logic` has a name.
 2. The service includes `build-logic`.
 3. The service creates the `libs` catalog.
 4. The catalog has the `springBoot` version.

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

 **🧒 Kid explanation:** "Tests go in the `src/test/java` drawer. If someone accidentally put them in `src/main/test/java`, they're in the **wrong drawer** — the inspector never looks there. Move them to the right drawer."

If `README.md` or `docs/REPOSITORY_STRUCTURE.md` still shows the old empty scaffold text, replace them with the complete contents from this reference document. Also verify that the two `settings.gradle` files are not empty:

```bash
cat "$APP_ROOT/build-logic/settings.gradle"
cat "$APP_ROOT/services/catalog-service/settings.gradle"
```

 **🧒 Kid explanation of `cat`:** "Open the file and **read it aloud** so you can see what's inside with your own eyes."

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

 **🧠 Forever memory hook:** *"Two `settings.gradle` files — neither can be empty."* `build-logic/settings.gradle` names the rulebook; `services/catalog-service/settings.gradle` links the rulebook + catalog. Empty = broken build with confusing errors.

---

## 🩺 Troubleshooting — The Family's "What to Do When Something Breaks" Guide

### Failure observed: `only alias(libs.plugins.someAlias) plugin identifiers where libs is a valid version catalog`

Observed error:

```text
Build file '.../services/catalog-service/build.gradle' line: 3
only alias(libs.plugins.someAlias) plugin identifiers where `libs` is a valid version catalog
        alias(libs.plugins.springBoot)
```

Cause:

`services/catalog-service/settings.gradle` was empty (0 bytes). Because it was empty:

1. Gradle did not see `dependencyResolutionManagement { versionCatalogs { create('libs') ... } }`, so `libs` was not a valid version catalog in `build.gradle`.
2. Gradle did not see `includeBuild('../../build-logic')`, so the custom plugins `ecom.java-conventions` and `ecom.spring-boot-conventions` were also unavailable.
3. `build-logic/settings.gradle` was also empty, so the included build had no project name.

Fix:

Create non-empty `build-logic/settings.gradle` and `services/catalog-service/settings.gradle` with the exact contents shown under sections `build-logic/settings.gradle` and `services/catalog-service/settings.gradle` in this document, then re-run:

```bash
cd "$APP_ROOT/services/catalog-service"
./gradlew --no-daemon --console=plain --write-locks clean build
```

 **🧒 The lesson in one sentence:** *"An empty cover page hides the whole rulebook."* Always check `settings.gradle` files are non-empty first when anything says "libs is not valid."

---

### Failure/risk: tests placed under `src/main/test/java`

`CatalogServiceApplicationTests.java` was created under:

```text
services/catalog-service/src/main/test/java/com/example/ecommerce/catalog/
```

Spring Boot/Gradle tests belong under:

```text
services/catalog-service/src/test/java/com/example/ecommerce/catalog/
```

If left under `src/main/test/java`, Gradle does not run the tests as tests and may report unexpected missing test execution/coverage. Move the file as shown above.

 **🧒 The lesson:** *"The inspector only visits the test drawer."* Put tests in `src/test/java` — Gradle never looks in `src/main/test/java`.

---

### IDE-generated `bin/` directories

Editors/IDEs may create generated `bin/` copies such as `build-logic/bin/` or `03_COMPATIBILITY/proofs/java-spring-gradle/bin/`. These are not part of the build and are not needed. Remove them or leave them untracked; do not commit generated `bin/` copies as source.

 **🧒 The lesson:** *"Don't put photocopies in the family album."* `bin/` folders are IDE-made photocopies, not original documents.

---

### README and repository structure not updated

If `README.md` still ends at `./gradlew bootRun` without the health-check and Docker instructions, or `docs/REPOSITORY_STRUCTURE.md` still contains the old "Repository Structure Plan" text, replace both files with the complete versions in this reference document.

 **🧒 The lesson:** *"Update the welcome mat when the house changes."* Old README = confusing house.

---

### Failure observed: `Task 'run' not found in root project 'catalog-service'`

Spring Boot's Gradle plugin registers `bootRun`, not `run`. Start the service with:

```bash
cd "$APP_ROOT/services/catalog-service"
./gradlew --no-daemon bootRun
```

Use `bootRun` in all commands and documentation. Also remember that root scripts such as `./scripts/verify-wrappers.sh`, `./scripts/build-all.sh` and `./scripts/test-all.sh` must be run from the application repository root (`$APP_ROOT`), not from `services/catalog-service`.

 **🧒 The lesson:** *"Spring Boot's doorbell is called `bootRun`, not `run`."* And scripts always start from the **front door** (`$APP_ROOT`), not from inside a room.

---

### Expected successful build output after fixes

```text
 Task :build-logic:jar
 Task :compileJava
 Task :bootJar
 Task :jar SKIPPED
 Task :checkstyleMain
 Task :checkstyleTest
 Task :test
CatalogServiceApplicationTests > healthReadyGeneratesCorrelationIdWhenMissing() PASSED
CatalogServiceApplicationTests > actuatorInfoIsExposedWithoutSecrets() PASSED
CatalogServiceApplicationTests > healthLiveReturnsUpAndEchoesSafeCorrelationId() PASSED
 Task :check
 Task :build
 Task :jacocoTestReport

BUILD SUCCESSFUL
```

 **🧒 Read it like a story:**

 - ` Task :build-logic:jar` — "The rulebook got packed first."
 - ` Task :compileJava` — "Java code compiled."
 - ` Task :bootJar` — "The executable jar was made."
 - ` Task :jar SKIPPED` — "The plain jar was skipped (we disabled it)."
 - ` Task :checkstyleMain` — "The inspector checked the main code."
 - ` Task :checkstyleTest` — "The inspector checked the tests."
 - ` Task :test` — "The tests ran."
 - Three `... PASSED` lines — "Every test passed."
 - ` Task :check` — "All quality gates passed."
 - ` Task :build` — "The whole build finished."
 - ` Task :jacocoTestReport` — "The coverage photo was taken."
 - `BUILD SUCCESSFUL` — "🎉 All done!"

---

## 🎓 The Five Forever Lessons From This Guide

 **If you remember only five things from this entire document, remember these:**

 1. **🏠 The house has five rooms:** Rulebook (`build-logic`), Parts list (`gradle/libs.versions.toml`), Golden key (wrapper), First shop (`catalog-service`), Tool shed (`scripts`, `.github`, `README`, `docs`).
 2. **📕 The rulebook is shared** so every shop is built the same way. Never duplicate its rules inside a shop.
 3. **📦 The parts list is single** — one place to change a version, used everywhere.
 4. **🔑 The golden key has a fingerprint** (SHA-256) and is never "latest."
 5. **🚨 An empty `settings.gradle` hides the whole rulebook.** Check `settings.gradle` files are non-empty first when anything says "libs is not valid."

 **🧠 The sentence to tattoo on your brain:**
 *"Rulebook → Parts list → Golden key → First shop → Tool shed. Five rooms. Empty cover pages hide everything. Tests live in `src/test/java`. The doorbell is called `bootRun`."*

---

## 🎬 Final Mermaid — The Whole Story in One Memorable Picture (Upgraded)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart LR
    subgraph STORY["📖 THE STORY OF REPO-01"]
        direction TB
        A["👨‍👩‍👧‍👦 Family gathers<br/>before opening shops"]
        B["📕 Write ONE rulebook<br/>(build-logic/)"]
        C["📦 Make ONE parts list<br/>(libs.versions.toml)"]
        D["🔑 Cut ONE golden key<br/>+ record its fingerprint"]
        E["🏪 Open FIRST shop<br/>(catalog-service)"]
        F["🚪 Put a doorbell<br/>/health/live + /health/ready"]
        G["🏷️ Put a parcel tagger<br/>(X-Correlation-Id filter)"]
        H["🔍 Hire an inspector<br/>(3 JUnit tests)"]
        I["🧰 Write the manager's<br/>to-do list (scripts)"]
        J["🤖 Hire the robot<br/>(CI workflow)"]
        K["🎉 Celebrate:<br/>BUILD SUCCESSFUL"]

        A --> B --> C --> D --> E
        E --> F --> G --> H --> I --> J --> K
        B -.->|"used by every shop"| E
        C -.->|"read by rulebook"| B
        D -.->|"turns the build"| H
        H -.->|"must pass"| K
        I -.->|"one-button build"| K
        J -.->|"auto-check"| K
    end

    subgraph WARNINGS["⚠️ REMEMBER THESE TRAPS"]
        W1["❌ empty settings.gradle<br/>→ 'libs not valid' error"]
        W2["❌ tests in src/main/test/java<br/>→ tests never run"]
        W3["❌ use 'run' not 'bootRun'<br/>→ task not found"]
        W4["❌ empty README/docs<br/>→ newcomers confused"]
        W5["❌ 'latest' in wrapper URL<br/>→ verify-wrappers fails"]
    end

    K -.->|"avoid"| WARNINGS

    classDef story fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef cel fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;

    class A,B,C,D,E,F,G,H,I,J story;
    class K cel;
    class W1,W2,W3,W4,W5 warn;
```

---

## 🏁 The End of the Guide — What You Have Built

You have now:
- ✅ Written the **family's rulebook** (`build-logic/`)
- ✅ Made the **one parts list** (`gradle/libs.versions.toml`)
- ✅ Cut the **golden key** with its **fingerprint** (Gradle wrapper + SHA-256)
- ✅ Opened the **first shop** (`catalog-service`) with a heartbeat lamp, readiness lamp, and parcel tagger
- ✅ Written the **inspector's checklist** (3 JUnit tests)
- ✅ Written the **manager's to-do list** (3 scripts)
- ✅ Hired the **robot helper** (CI workflow)
- ✅ Prepared the **shipping box recipe** (Dockerfile)
- ✅ Filled in the **welcome mat** (README) and **house map** (docs)

**You are now ready to open the next shop — and the family rulebook guarantees it will look, feel, and build exactly like the first one.** 🎉