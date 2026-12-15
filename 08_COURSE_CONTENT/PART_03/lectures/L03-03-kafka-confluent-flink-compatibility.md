# L03-03 — Kafka, Confluent, Schema Registry, Flink and Connector Compatibility Check

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Course blueprint allocation: Part 03, lecture L03-03 of 18
- Prerequisites: L03-01 and L03-02 checkpoints passed
- Code implemented by this lecture: **NONE** — compatibility check only
- Source of truth: `03_COMPATIBILITY/RESEARCH_kafka_confluent_flink.md`, `COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`

## Purpose

By the end of this lecture, a learner can explain the candidate Kafka, Confluent, Schema Registry, Flink and connector versions, why application services use Java 21 while Flink runtime uses Java 17, why Spring Kafka 4.2.0 aligns with kafka-clients 4.4.0, why Debezium needs a Kafka Connect compatibility proof, what Schema Registry compatibility means, and why no Kafka or cloud resource is started in COMP-01.

## Prerequisite check

1. L03-01 passed: Git, JDK 21, IntelliJ, Docker and Compose checks.
2. L03-02 passed: Java 21 active and AWS SDK BOM compatibility understood.
3. Learner can open `03_COMPATIBILITY/RESEARCH_kafka_confluent_flink.md` and `tools-versions.yaml`.
4. No Kafka, Confluent account, Flink cluster or AWS account is required for this check.

## Story

A town has a public noticeboard, a strict form inspector, a conveyor-belt calculator and a courier route. They must all agree on the notice format and use compatible equipment. In this lecture we check the equipment list before installing anything.

## Where the analogy is not exact

Kafka is a distributed event log, not a physical board; Schema Registry is a schema service, not a person; Flink is a stream-processing engine, not a calculator; Connectors are plugin processes, not couriers. The analogy helps remember roles, but the compatibility matrix and official documents are the authority.

## Technical mapping

| Concept | Real component | Candidate |
|---|---|---|
| Event log broker | Apache Kafka | `4.4.0` |
| Java client library | `kafka-clients` | `4.4.0` |
| Spring integration | Spring Kafka | `4.2.0` (POM uses Spring Framework 7.1.0 and kafka-clients 4.4.0) |
| Managed platform | Confluent Cloud | Managed; Basic first lab, Standard later |
| Local comparison platform | Confluent Platform | `8.4.1` |
| Schema contract service | Schema Registry | Bundled with CP 8.4.1 / Confluent Cloud |
| Stream processor | Apache Flink | `2.3.1` |
| Flink Java runtime | Java | `17 LTS` (recommended; Java 21 is experimental) |
| Flink Kafka connector | `flink-connector-kafka` | `5.1.0-2.3` |
| PostgreSQL CDC | Debezium PostgreSQL connector | `3.7.1.Final` (built/tested with Kafka Connect 4.3.1) |

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- **Kafka** — distributed commit log for events.
- **KRaft** — Kafka's built-in metadata quorum mode without ZooKeeper.
- **Schema Registry** — service that stores event schemas and enforces compatibility.
- **BACKWARD_TRANSITIVE** — new schema must be readable by consumers using all previous versions.
- **Flink** — stateful stream processor with event time, windows and checkpoints.
- **Connector** — Kafka Connect plugin that moves data between Kafka and another system.
- **Debezium** — change data capture (CDC) connector family.
- **Confluent Cloud** — managed Kafka/Schema Registry/connector service.

## Architecture explanation

The platform uses Kafka-compatible events with JSON Schema v1 and `BACKWARD_TRANSITIVE` compatibility. Local development uses Apache Kafka in KRaft mode with local Schema Registry; Confluent Cloud Basic is the first managed lab and is not part of the first minimal local demo. Spring Boot services use Spring Kafka 4.2.0 and kafka-clients 4.4.0 candidates; the application runtime is Java 21 LTS. Flink 2.3.1 computes analytics projections, but Flink documentation recommends Java 17 and treats Java 21 as experimental, so the Flink cluster/jobs use Java 17 as a separate runtime candidate. Flink's Kafka connector candidate is 5.1.0-2.3. Debezium 3.7.1.Final is a stable CDC candidate but is built/tested with Kafka Connect 4.3.1; if the CDC lab uses it, pin Kafka Connect/Kafka 4.3.x or prove Kafka 4.4.0 compatibility. Confluent Platform 8.4.1 has component-specific licensing, so do not call all Confluent components Apache-2.0. No cluster, topic or schema is created in this lecture.

## Exact implementation steps

1. Confirm Java 21 is active for application tooling:

   ```bash
   java -version
   ```

2. Open `03_COMPATIBILITY/RESEARCH_kafka_confluent_flink.md` and read the Java/Flink compatibility notes and Confluent Cloud constraints.
3. Open the matrix and locate the Kafka/Confluent/Flink rows:

   ```bash
   grep -nE "apache-kafka|kafka-clients|spring-kafka|confluent-|flink-|debezium" 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
   ```

4. Open `tools-versions.yaml` and read the `kafka_confluent_flink` family.
5. Write the two-runtime rule in your notes: **application Java 21; Flink runtime Java 17**.
6. Write the Schema Registry rule: **JSON Schema v1; BACKWARD_TRANSITIVE; breaking change needs new major topic**.
7. Stop before installing Kafka, starting containers or registering a schema; those are later proof/lab steps after Docker and build proof pass.

## Full code references

- `03_COMPATIBILITY/RESEARCH_kafka_confluent_flink.md` (exists)
- `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv` (exists)
- `tools-versions.yaml` (exists)
- `03_COMPATIBILITY/evidence/env-kafka-confluent-flink-2026-12-15.txt` (exists)
- `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` (exists)
- Application code and Kafka/Flink configs: `NOT CREATED`

No producer, consumer, Flink job or connector config is created in this lecture.

## Updated new file tree and file structure

```text
03_COMPATIBILITY/
  RESEARCH_kafka_confluent_flink.md
  COMPATIBILITY_MATRIX.csv
  evidence/env-kafka-confluent-flink-2026-12-15.txt
tools-versions.yaml
08_COURSE_CONTENT/
  COMPATIBILITY_CHECKS.md
  PART_03/lectures/L03-03-kafka-confluent-flink-compatibility.md   ← this file
```

## Complete commands

```bash
java -version
grep -nE "apache-kafka|kafka-clients|spring-kafka|confluent-|flink-|debezium" 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
grep -n -A 70 "kafka_confluent_flink:" tools-versions.yaml
cat 03_COMPATIBILITY/RESEARCH_kafka_confluent_flink.md
```

## Spoken narration

In this lecture we check the event streaming family before installing Docker images or writing producers and consumers. Apache Kafka 4.4.0 and kafka-clients 4.4.0 are our candidates, and Spring Kafka 4.2.0 declares kafka-clients 4.4.0 as its dependency, which aligns nicely with Spring Boot 4.2. But we still need a real build proof. We keep application services on Java 21 LTS, while Flink runtime stays on Java 17 because Flink documentation recommends Java 17 and marks Java 21 experimental. Schema Registry enforces our JSON Schema contract with backward-transitive compatibility. Confluent Cloud is the managed lab later, and Confluent Platform 8.4.1 is a local comparison platform with component-specific licenses. Debezium 3.7.1 is built against Kafka Connect 4.3.1, so we record that compatibility risk instead of pretending Kafka 4.4 is proven with it. No Kafka cluster starts in this lecture.

## On-screen action

- Show the Kafka/Confluent/Flink rows in `COMPATIBILITY_MATRIX.csv`.
- Show the two-runtime table: services Java 21, Flink Java 17.
- Show the Schema Registry compatibility rule.
- Show the Confluent Platform license warning and Debezium/Kafka Connect risk.

## Terminal action

- Run `java -version` and confirm 21.x.
- Run the grep commands to display the matrix and YAML family.
- Do not run `docker compose up`, `kafka-topics`, `confluent`, `flink` or any cloud CLI.

## Code action

No application code, producer, consumer, Flink job, connector configuration or schema file is created. Real dependency setup comes after Gradle wrapper proof and repository bootstrap; real Kafka/Flink labs come after Docker Compose proof and approval.

## Expected output

`java -version` reports 21.x. The matrix shows the Kafka, Spring Kafka, Confluent, Schema Registry, Flink and Debezium candidate rows. `tools-versions.yaml` shows `kafka_confluent_flink` with `status: CANDIDATE` and proof `BLOCKED`.

## Pause / checkpoint

Answer these before continuing:

1. Which Kafka and kafka-clients version is pinned as candidate?
2. Which Java runtime is recommended for Flink 2.3.1?
3. What compatibility mode does Schema Registry use for our JSON Schema contracts?
4. Why is Debezium 3.7.1.Final a compatibility risk with Kafka 4.4.0?
5. Which Confluent Cloud cluster type is first, and which feature is missing on Basic?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| You think Kafka 4.4.0 is verified | It is only `CANDIDATE`; no Kafka installation or proof exists yet. Do not say verified. |
| You plan to run Flink on Java 21 | Flink docs recommend Java 17; Java 21 is experimental. Keep Flink runtime Java 17 separate from app Java 21. |
| Debezium 3.7.1 with Kafka 4.4.0 fails | Debezium 3.7 notes state built/tested with Kafka Connect 4.3.1; pin Kafka Connect/Kafka 4.3.x for the CDC lab or prove 4.4.0. |
| Spring Kafka dependency conflict | Use Spring Boot 4.2 BOM + Spring Kafka 4.2.0 + kafka-clients 4.4.0 consistently; lock dependencies and test. |
| Confluent component license unclear | Confluent Platform/Schema Registry licensing is component-specific; verify official license before distribution. |
| Schema Registry rejects a change | That is expected for a breaking change; create a new major topic and dual-publish/consume, do not bypass compatibility. |

## Security and cost implications

- No Confluent Cloud account, Kafka cluster, connector or Flink cluster is created; no cost is incurred.
- Never use real customer data or secrets in test events.
- Schema Registry and Kafka local ports must not be exposed publicly; no default plaintext credentials in shared environments.
- Confluent Cloud is a paid managed service; Basic lab requires explicit approval and teardown.

## Test evidence

No executable proof was run. `E-COMP01-06` records only environment/release metadata. The family proof is `BLOCKED` until Docker/Compose proof, Gradle build proof, local Kafka/Schema Registry/Flink run and schema compatibility test are executed and saved.

## Exercise

Write the two-runtime plan and the Debezium compatibility warning in your own words.

## Answer key

Application services run Java 21 LTS; Flink cluster/jobs run Java 17 LTS because Flink recommends Java 17 and treats Java 21 as experimental. Debezium 3.7.1.Final is built/tested with Kafka Connect 4.3.1; either pin Kafka Connect/Kafka 4.3.x for the CDC lab or prove compatibility with Kafka 4.4.0 before using it.

## Transition

L03-04 checks PostgreSQL, Flyway, Testcontainers, MinIO and Keycloak compatibility. Later Part 03 units install the Gradle wrapper, Terraform, Node.js, AWS CLI, Confluent CLI and the preflight script. Do not start local Kafka/Flink containers until the Docker Compose proof and this family proof are approved.
