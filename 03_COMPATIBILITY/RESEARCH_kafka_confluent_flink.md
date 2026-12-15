# Compatibility Research — Kafka/Confluent Clients, Schema Registry, Flink and Connectors

- Family: Kafka/Confluent clients, Schema Registry, Flink and connectors
- Research date: 2026-12-15
- Status: CANDIDATE — no local Kafka/Flink proof yet
- Follows: Prompt 02 (one named technology family at a time)

## Official sources checked (accessed 2026-12-15)

| Source | URL | What it establishes |
|---|---|---|
| Apache Kafka downloads | https://downloads.apache.org/kafka/ | Current release directories include 4.4.0, 4.3.2, 4.2.2, 4.1.2 |
| Kafka 4.4 compatibility docs | https://kafka.apache.org/44/getting-started/compatibility | Kafka 4.x JDK compatibility matrix: clients Java 11/17/23 supported; Connect/server require Java 17 (Java 8 removed in 4.0) |
| Kafka clients Maven metadata | https://repo1.maven.org/maven2/org/apache/kafka/kafka-clients/maven-metadata.xml | Maven release 4.4.0 |
| Spring Kafka Maven metadata | https://repo1.maven.org/maven2/org/springframework/kafka/spring-kafka/maven-metadata.xml | Maven release 4.2.0; POM for 4.2.0 depends on kafka-clients 4.4.0 and Spring Framework 7.1.0 |
| Flink downloads | https://flink.apache.org/downloads/ | Current stable download observed Apache Flink 2.3.1 |
| Flink Java compatibility | https://github.com/apache/flink/blob/master/docs/content/docs/deployment/java_compatibility.md | Java 17 is recommended/default for Flink 2.x; Java 21 is experimental support, with JDK modularization caveats |
| Flink Kafka connector Maven metadata | https://repo1.maven.org/maven2/org/apache/flink/flink-connector-kafka/maven-metadata.xml | Current release `5.1.0-2.3` (artifact for Flink 2.3) |
| Debezium PostgreSQL connector metadata | https://repo1.maven.org/maven2/io/debezium/debezium-connector-postgres/maven-metadata.xml | Stable `3.7.1.Final`; 3.8.0 is CR/beta at access date |
| Debezium 3.7 release notes | https://debezium.io/releases/3.7/release-notes | Built against Kafka Connect 4.3.1 and tested with Kafka brokers 4.3.1 |
| Confluent Platform release notes | https://docs.confluent.io/platform/current/release-notes/index.html | Current Confluent Platform 8.4.x documentation; 8.4.1 released November 2026 |
| Confluent Platform versions/interoperability | https://docs.confluent.io/platform/current/installation/versions-interoperability.html | Per-release Kafka/component compatibility table; verify exact component matrix in proof |
| Schema Registry compatibility | https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html | Schema compatibility modes including BACKWARD_TRANSITIVE; verify JSON Schema support in selected version |
| Confluent Cloud cluster types | https://docs.confluent.io/cloud/current/clusters/cluster-types.html | Basic cluster limitations (no RBAC resource roles); Schema Registry/Stream Governance features |
| Spring Kafka project | https://spring.io/projects/spring-kafka | Spring Boot/Spring Kafka compatibility context; verify Boot 4.2 alignment in build proof |

## Candidate selection and why

| Component | Candidate | Why | Status |
|---|---|---|---|
| Apache Kafka (local broker/tools) | `4.4.0` | Current Apache release directory and clients Maven release at access date; Spring Kafka 4.2.0 POM uses kafka-clients 4.4.0 | CANDIDATE |
| kafka-clients | `4.4.0` | Matches Kafka and Spring Kafka 4.2.0 dependency; Java 21 application runtime must be proven | CANDIDATE |
| Spring Kafka | `4.2.0` | Current Maven release; POM depends on Spring Framework 7.1.0 and kafka-clients 4.4.0, aligned with Spring Boot 4.2.0 family; verify Boot BOM and tests | CANDIDATE |
| Confluent Platform (local comparison/managed lab) | `8.4.1` | Current CP release observed November 2026; includes Schema Registry, Connect, clients; exact bundled Kafka/component versions must be read from interoperability table | CANDIDATE |
| Confluent Cloud | managed service (no fixed version) | Managed Kafka/Schema Registry; Basic cluster candidate for first lab, Standard later; no account/cluster approved | CANDIDATE |
| Schema Registry | bundled with Confluent Platform 8.4.1 / Confluent Cloud | JSON Schema v1 and BACKWARD_TRANSITIVE policy from ADR-0004; verify JSON Schema + compatibility mode support in chosen version | CANDIDATE |
| Apache Flink | `2.3.1` | Current stable Flink download observed 2026-12-05; Java 17 recommended/default | CANDIDATE |
| Flink runtime Java | `17 LTS` | Flink docs recommend Java 17; Java 21 is experimental and has modularization caveats; app services can stay on Java 21, Flink cluster uses Java 17 | CANDIDATE |
| flink-connector-kafka | `5.1.0-2.3` | Current Maven release aligned with Flink 2.3 | CANDIDATE |
| Debezium PostgreSQL connector | `3.7.1.Final` | Latest stable line observed; 3.8.0 is CR/beta; built/tested with Kafka Connect 4.3.1 | CANDIDATE / compatibility risk with Kafka 4.4.0 |
| Confluent connectors (S3 sink, Elasticsearch sink) | managed Confluent connectors | Optional labs; feature availability and connector version verified in Confluent Cloud; not in first local demo | CANDIDATE |

## Java 21 / Spring Boot 4.2 compatibility notes

1. **Application services:** Java 21 LTS primary (AWS SDK full support); Spring Boot 4.2.0 supports Java 17-27; Spring Kafka 4.2.0 POM uses Spring Framework 7.1.0 and kafka-clients 4.4.0.
2. **Kafka broker/Connect tools:** Kafka 4.x removed Java 8; Connect/server require Java 17+; clients support Java 11/17/23 per official compatibility table. Verify Java 21 with Kafka 4.4.0 in a local proof; do not assume from Java 23 row.
3. **Flink runtime:** Flink 2.x recommends Java 17. Java 21 is experimental per Flink compatibility docs. Use Java 17 for Flink cluster/jobs even if application services use Java 21; record the separate runtime in tools-versions.
4. **Debezium:** Debezium 3.7.1.Final is built/tested against Kafka Connect 4.3.1. If the CDC lab uses Debezium 3.7.1, pin Kafka Connect/Kafka 4.3.x for that lab or prove 4.4.0 compatibility; do not silently mix.
5. **Spring Kafka:** verify Spring Boot 4.2.0 dependency management (Boot BOM) resolves Spring Kafka 4.2.0 / kafka-clients 4.4.0 consistently; commit lockfiles.

## Confluent Cloud vs local Kafka constraints

- **Local default:** Apache Kafka 4.4.0 in KRaft mode with a local Schema Registry; single broker is for development, not durability proof. Docker Desktop local stack is older than candidate pins and no Compose proof yet.
- **Confluent Cloud first managed lab:** Basic cluster (development/testing); ACLs, connectors, Stream Governance, Stream Catalog/Lineage supported; RBAC resource roles not supported on Basic. Standard for later production-like lab; Enterprise/Dedicated for Cluster Linking/private networking labs.
- **Confluent Cloud Schema Registry:** managed; JSON Schema and compatibility mode must be verified; no cluster/account is approved.
- **Connectors:** Confluent managed connectors (PostgreSQL CDC/Debezium-based, S3 sink, Elasticsearch sink) are optional labs; verify connector availability, version, network and cost.
- **Local Confluent Platform 8.4.1:** comparison lab only; licensing is component-specific (Confluent Community License and/or Apache-2.0); verify before redistribution. Do not call all Confluent Platform components Apache-2.0.
- **Ownership:** Kafka is event backbone only; transactional outbox remains mandatory; Schema Registry does not replace contracts in Git.

## Schema Registry constraints

1. Schema format v1 is JSON Schema per ADR-0004; verify JSON Schema support in selected Schema Registry version.
2. Default compatibility `BACKWARD_TRANSITIVE`; breaking changes require a new major topic and dual-publish/consume window.
3. Subject naming `<topic>-<eventType>-value`; schemas are owned and reviewed; Schema Registry is not the source of truth for code — Git contracts are.
4. Local and Confluent Cloud subjects must be tested for drift; no schema is registered in COMP-01 because no cluster runs.

## Licensing summary

| Component | License observed | Course note |
|---|---|---|
| Apache Kafka | Apache-2.0 | Broker, clients, Connect, Streams |
| Apache Flink | Apache-2.0 | Stream processor runtime |
| flink-connector-kafka | Apache-2.0 | Kafka connector for Flink |
| Debezium | Apache-2.0 | CDC connectors |
| Spring Kafka | Apache-2.0 | Spring integration |
| Confluent Platform / Schema Registry | Component-specific (repository API reported Other/NOASSERTION; verify official license per component) | Do not assume Apache-2.0 for all Confluent components; Confluent Cloud is a commercial managed service |

## Verification plan (not yet run)

1. Use Docker Desktop only after its own candidate/Compose proof; run Kafka 4.4.0 KRaft + Schema Registry locally with exact images/tags and save versions.
2. Produce/consume one test event with a JSON Schema subject; verify backward-transitive rejection of a breaking change.
3. Add Spring Kafka 4.2.0 + kafka-clients 4.4.0 to a minimal local proof only after Gradle 9.9.4 wrapper is installed; compile/test and save output.
4. Run Flink 2.3.1 on Java 17 with flink-connector-kafka 5.1.0-2.3; run one windowed job; record checkpoint/restore output.
5. If Debezium lab is approved, run PostgreSQL CDC with Debezium 3.7.1.Final on Kafka Connect 4.3.1 or prove 4.4.0; record connector status.
6. No Confluent Cloud cluster, connector or AWS resource is created in COMP-01.

## Blockers

- No local Kafka, Schema Registry, Confluent CLI or Flink installed; Docker local stack is older than candidate pins and Compose proof is blocked.
- No Spring Kafka/kafka-clients dependency build proof; Gradle 9.9.4 and Maven 3.10.3 missing.
- Flink needs Java 17 runtime separate from Java 21 app runtime; install/proof pending.
- Debezium 3.7.1 is tested with Kafka Connect 4.3.1; compatibility with Kafka 4.4.0 needs proof or lab pin to 4.3.x.
- Confluent Cloud/Platform licensing and exact bundled component versions need official per-component verification; no account/cluster approved.
- All prior blockers remain: Java, Docker, Terraform, CDK/Maven, AWS SDK/account, and lecture draft status.
