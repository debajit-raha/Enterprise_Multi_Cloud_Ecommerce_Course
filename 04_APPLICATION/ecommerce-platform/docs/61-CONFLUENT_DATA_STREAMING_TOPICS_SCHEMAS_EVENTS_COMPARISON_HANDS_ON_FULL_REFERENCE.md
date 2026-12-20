# 61 — Confluent Data Streaming: Topics, Schemas, Events and Platform Comparison Hands-On Full Reference

| Field | Value |
|---|---|
| Reference | `61` |
| Status | Local/offline deterministic streaming lab, static repository audit and documentation validated; separate real local loopback Docker drill (Apache Kafka `4.4.0` + Schema Registry `8.4.1`) executed and torn down 2026-12-20; all cloud/Confluent Cloud/CLI/Console actions **NOT EXECUTED** |
| Sequencing | Follows reference `60`; mandatory local preparation before paid Confluent Cloud lab reference `62`; certification drills are reference `63` |
| Primary runtime boundary | ECS Fargate remains primary; Vault reference `43` remains the only secret manager; Consul non-secret only; Boundary operator access only; Nomad comparison-only; Packer builds EC2 AMIs only |
| Local reference config | `contracts/compose.yaml` pins Apache Kafka `4.4.0` and Confluent Schema Registry `8.4.1` on loopback `127.0.0.1`; inspected statically by this package and separately started/torn down in the 2026-12-20 local loopback drill; image `schema-registry` healthcheck fails on missing `curl` (recorded gap) |
| Local toolchain | Python `3.12.12`, Terraform `1.17.2`; Docker `28.3.3` / Compose `v2.39.2-desktop.1` for the separate local loopback drill only |
| Cloud actions | `NOT EXECUTED` (Confluent Cloud, CLI/Console, topic/ACL creation, paid lab, teardown/cost all approval-gated) |

## Clear classification

This reference is a **local/offline deterministic streaming lab plus static repository contract/service audit**. During the 2026-12-20 follow-up drill the operator separately started the pinned local loopback Apache Kafka `4.4.0` + Schema Registry `8.4.1` compose stack, executed contract/CLI checks, recorded redacted results and tore it down; the package itself still starts nothing. It is not a Confluent Cloud environment, managed-service benchmark or vendor benchmark. It provides:

- A machine-readable topic catalog derived from repository `contracts/asyncapi/ecom-events.asyncapi.yaml`, `contracts/subjects.json`, event schemas and service defaults: 8 event topics plus 3 DLQ topics, each with partitions, retention, `cleanup.policy=delete`, key choice, local RF1/minISR1 and production RF3/minISR2 proposals, plus compaction rationale.
- An offline JSON Schema subset validator that validates 21 reconstructed sample events against the real repository schemas and checks for forbidden PII and document-byte fields.
- An offline `BACKWARD_TRANSITIVE` compatibility evaluator and in-memory subject registry exercising 3 compatible and 5 breaking evolution cases without calling a real Schema Registry.
- A deterministic simulator for Murmur2-compatible key partitioning, per-key ordering, range-assignor consumer rebalances (2/3/4 consumers on 12 partitions), offsets/lag/replay over 600 events, outbox relay retries and crash-after-ack duplicates, DLQ seek/replay headers, and compaction/tombstone behavior on synthetic `lab.compacted.v1`.
- A 52-check static repository audit over the actual contracts, compose pins, 6 outbox producers/configs, outbox DDL/defaults, notification/audit/storage consumers, DLQ producers, analytics parser, observability alerts and Terraform text, recording 10 honest gaps without editing product code.
- A plan-only CLI/Console guide generator: 11 local topic create and 21 subject register templates, 3 consumer-group describe/dry-run plans, 2 ACL templates with explicit `REPLACE_WITH_*` tokens, cloud CLI templates marked `NOT EXECUTED`, and an 8-stage Console navigation path.
- A qualitative 9-platform comparison with pros/cons/impact and non-equivalence warnings for Confluent Cloud, Apache Kafka `4.4.0` self-managed, Amazon MSK, Amazon EventBridge, Amazon SQS + SNS, Amazon Kinesis Data Streams, Azure Event Hubs, Azure Service Bus and Google Cloud Pub/Sub. Scores are teaching judgements, **not vendor benchmarks** or price quotes.
- A separately executed real local loopback drill (`contracts/compose.yaml`, Docker): Schema Registry `8.4.1` registered all 21 JSON Schemas, accepted an additive change and rejected a breaking change HTTP `409`; all 11 catalog topics were created/described with catalog partitions/retention/`delete`/minISR values (local RF1 only); 21 sample events were produced with keys/headers on the 8 event topics and consumed with ordering checked; a synthetic DLQ poison record was produced/consumed; consumer-group offsets/`LAG 0` and `--reset-offsets --dry-run` were observed; the probe group/topics were deleted and compose was torn down with `down -v --remove-orphans`. The compose Schema Registry healthcheck was unhealthy only because `curl` is absent from the image (`GAP-COMPOSE-HEALTHCHECK`).
- A 16-item checklist (`S61-01`–`S61-16`) across 10 areas pairing local evidence with required cloud proof that remains `NOT EXECUTED`.

The local loopback Docker/broker/registry probe described above was executed and torn down on 2026-12-20. Every Confluent Cloud/CLI/Console, cloud topic/ACL/subject mutation, AWS/Azure/GCP action, paid lab, cloud teardown and cost action remains **NOT EXECUTED**. No cloud credentials, state/plan/tfvars/backend files, secrets, caches, logs or suppressions are stored. No production throughput, vendor benchmark, price, SLA, cross-cloud feature parity, compatibility guarantee or exam-pass guarantee is claimed.

## Start here

### Real-life analogy mapped to technical concepts

| Real-life analogy | Technical concept in reference 61 | What the local lab actually proves |
|---|---|---|
| Library shelves organized by subject and day | Topics, partitions, retention and cleanup policy | 11 catalog topics (8 event + 3 DLQ) with explicit partition, retention and `delete` choices; no broker exists locally |
| Sealed envelope with sender, ID, subject and body | Event envelope, key and headers (`eventId`, `eventType`, `traceparent`) | 21 sample events validate against the real JSON Schemas with envelope/header/topic/subject alignment |
| Printed form editions with compatibility rules | Schema subjects, `BACKWARD_TRANSITIVE` and additive evolution | 3 compatible and 5 breaking evolution cases behave as declared; in-memory registry rejects breaking versions |
| Same customer always served by the same clerk | Key-based partitioning with Murmur2-compatible hashing | Same key maps to the same partition and per-key order is preserved across synthetic records |
| Shifting clerks between counters without losing tickets | Consumer groups, range assignor and rebalance | 2/3/4 consumers on 12 partitions receive even assignments of 6/4/3 partitions and drain 48 records to lag 0 |
| Bookmark in a long ledger | Consumer offsets, lag and replay | 600 events with partial progress, duplicates and poison records reach lag 0 after replay with 600 unique events |
| Mailroom retry tray and tamper-evident duplicate check | Outbox relay retries, crash-after-ack duplicates and `eventId` dedupe | 12 rows produce 11 unique events plus 2 duplicate records deduped; 1 permanent failure dead-letters at attempt 10 |
| Shredding old flyers while keeping latest catalog card | Compaction and tombstones | Synthetic `lab.compacted.v1` keeps 5 latest values and removes 1 tombstoned key; repository event topics stay `delete` |
| Signed delivery instructions and stamped notebook | ACLs, service accounts, CLI/Console plan and non-equivalence matrix | Plan-only templates with `REPLACE_WITH_*` tokens and 9-platform qualitative comparison with warnings; nothing executed |

### Detailed baby-step path — what to do, why, and how to verify

| Step | What to do | Why | How to verify locally | Cloud status |
|---:|---|---|---|---|
| 1 | Read `config/topic-catalog.json`, `config/schema-evolution.json` and `contracts/subjects.json` | Confirm 11 topics, 21 subjects, `BACKWARD_TRANSITIVE` by context, `delete` cleanup and local vs production replication proposals before any command | JSON parse plus catalog integrity checks | `NOT EXECUTED` for broker |
| 2 | Run `scripts/scan_project.py` and unit tests | Catch forbidden markers/secrets/residue and regressions in schema, partition, outbox, DLQ and comparison logic | `python3 scripts/scan_project.py`; `python3 -m unittest discover -s tests -p 'test_*.py' -v` | Local only |
| 3 | Run `scripts/run_local_lab.py --output <temp>/evidence.json` | Observe deterministic 10-scenario evidence: catalog, samples, evolution, partitions, rebalance, lag/replay, outbox, compaction, DLQ and CLI plan | 10/10 scenarios and 108/108 checks; statuses `NOT EXECUTED` | In-process simulator only |
| 4 | Run `scripts/validate_streaming_contracts.py --output <temp>/audit.json` | Audit the actual repository contracts/compose/services and record 10 honest gaps without editing product code | 72/72 checks (20 catalog + 52 audit); 21/21 samples valid; 10 gaps | Static review only; no Docker/broker |
| 5 | Run `scripts/compare_platforms.py --output <temp>/comparison.json` | Understand situation-based platform trade-offs and non-equivalence warnings before considering paid labs | 9 platforms, weights sum 1.0, 6 warnings, no benchmark/price claim | Teaching judgement only |
| 6 | Review `config/checklist.json` and the CLI/Console navigation path | Separate local/static evidence from required approved cloud proof; practice dry-run-only operations | 16 items across 10 areas; every `cloudEvidence` says `NOT EXECUTED` | Cloud proof `NOT EXECUTED` |
| 7 | Follow the approval-gated cloud procedure only after written approval | Run the real Kafka/Schema Registry/Confluent Cloud lab reference `62` with budget, time-box, owner, stop conditions and teardown | Procedure below; no command here executes | Every cloud step `NOT EXECUTED` |
| 8 | Continue to reference `62` paid Confluent Cloud lab and reference `63` certification drills only after real evidence | Mandatory sequencing: local contracts first, paid cloud lab second, certification drills third | Reference `62` approval and evidence bundle; reference `63` drills | `NOT EXECUTED` |

### Verification and validation checklist (executed locally/offline for reference 61)

| Checklist ID | Area | Local evidence status | Cloud proof status |
|---|---|---|---|
| `S61-01` | `Topic catalog` | `VERIFIED_LOCAL_CATALOG_AND_LOOPBACK`: 11 topics derived from AsyncAPI/subjects/services; 20 checks pass; local loopback broker describe showed all 11 topics with catalog partitions/retention/`delete`/minISR values (RF1) | `NOT EXECUTED`: approved cloud broker topic describe output |
| `S61-02` | `Topic catalog` | `VERIFIED_LOCAL_SIMULATION_AND_DESCRIBE`: all event topics `delete`; synthetic `lab.compacted.v1` compaction only; loopback topic describe confirmed `cleanup.policy=delete` | `NOT EXECUTED`: approved cluster cleanup policy verification |
| `S61-03` | `Schema Registry and evolution` | `VERIFIED_OFFLINE_SCHEMA_AND_LOOPBACK`: 21 subjects/samples validate offline; local loopback Schema Registry `8.4.1` registered 21 JSON Schemas (21 `/subjects`) | `NOT EXECUTED`: approved cloud Schema Registry subject/version listing |
| `S61-04` | `Schema Registry and evolution` | `VERIFIED_OFFLINE_AND_LOCAL_LOOPBACK`: 3 compatible and 5 breaking cases offline; local loopback Schema Registry accepted additive change and rejected breaking change HTTP `409` | `NOT EXECUTED`: approved cloud Registry compatibility/rejection evidence |
| `S61-05` | `Events and envelopes` | `VERIFIED_OFFLINE_FIXTURE_AND_LOOPBACK`: 21 reconstructed sample events validate with headers/envelope; loopback broker received all 21 with keys/headers | `NOT EXECUTED`: captured cloud broker messages with headers |
| `S61-06` | `Events and envelopes` | `VERIFIED_STATIC_SCHEMA`: forbidden PII/document-byte keys absent from required schemas and samples | `NOT EXECUTED`: redacted message inspection |
| `S61-07` | `Partitions, keys and ordering` | `VERIFIED_LOCAL_SIMULATION_AND_LOOPBACK`: same-key same-partition and per-key order on `ecom.orders.v1`; loopback consumer observed `ord_3001` partition 5 offsets 0 then 1 | `NOT EXECUTED`: cloud broker key/partition/offset inspection |
| `S61-08` | `Partitions, keys and ordering` | `VERIFIED_LOCAL_SIMULATION`: range rebalance for 2/3/4 consumers on 12 partitions | `NOT EXECUTED`: approved load/lag observation |
| `S61-09` | `Consumer groups, offsets, lag and replay` | `VERIFIED_STATIC_SOURCE_REVIEW`: notification/audit/storage consumer source and dedupe reviewed | `NOT EXECUTED`: approved consumer-group describe and replay drill |
| `S61-10` | `Consumer groups, offsets, lag and replay` | `VERIFIED_LOCAL_SIMULATION_AND_LOOPBACK`: 600 events, duplicates, poison and replay to lag 0; loopback group `streaming-lab-61-verify` showed committed offsets/`LAG 0` and `--reset-offsets --dry-run` planned `NEW-OFFSET 0` only | `NOT EXECUTED`: approved cloud `kafka-consumer-groups` lag/reset evidence |
| `S61-11` | `Consumer groups, offsets, lag and replay` | `VERIFIED_LOCAL_SIMULATION_SOURCE_AND_LOOPBACK`: DLQ replay headers; analytics DLQ gap recorded; loopback synthetic poison record produced/consumed on `ecom.notification.dlq.v1` with `dlq-*` headers | `NOT EXECUTED`: approved cloud DLQ produce/inspect/replay evidence |
| `S61-12` | `Outbox relay and delivery semantics` | `VERIFIED_LOCAL_SIMULATION_AND_SOURCE`: retry/crash-after-ack duplicates deduped by `eventId` | `NOT EXECUTED`: approved broker acknowledgement and duplicate injection |
| `S61-13` | `ACLs, identities and security` | `VERIFIED_PLAN_ONLY`: ACL templates with `REPLACE_WITH_*` tokens; no credentials stored | `NOT EXECUTED`: approved service-account/ACL listing and Vault-managed secret evidence |
| `S61-14` | `CLI and Console operations` | `VERIFIED_PLAN_ONLY_AND_LOCAL_LOOPBACK`: plans and Console path emitted; loopback local Kafka CLI commands executed via `kafka:29092`, corrected from host-localhost plan bug; Console not exercised | `NOT EXECUTED`: redacted cloud CLI/Console output |
| `S61-15` | `Comparison and migration` | `VERIFIED_QUALITATIVE`: 9 platforms scored, 6 non-equivalence warnings, decision guide | `NOT EXECUTED`: official pricing/limits/SLA verification before paid decision |
| `S61-16` | `Teardown and honesty` | `VERIFIED_SCAN_VERIFIER_AND_LOCAL_TEARDOWN`: no cloud action; loopback containers/network/volumes removed by `down -v`, ports closed; no state/secrets/caches | `NOT EXECUTED`: approved cloud teardown/residual/cost review with billing lag |

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 61.1 — Reference 61 scope and preserved runtime boundaries

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    B1["1. ECS Fargate remains primary runtime<br/>Nomad comparison-only Packer EC2 AMIs only"]:::security
    B2["2. Vault reference 43 only secret manager<br/>Consul non-secret only Boundary operator access only"]:::security
    B3["3. Apache Kafka 4.4.0 and Schema Registry 8.4.1 pinned in contracts compose<br/>separate local loopback drill executed 2026-12-20 and torn down"]:::step
    B4["4. Local in-process simulator and static repository audit<br/>no Docker broker registry or cloud API called by package"]:::data
    B5["5. Confluent Cloud CLI and Console actions<br/>NOT EXECUTED and approval-gated"]:::warn
    B6["6. Reference 62 paid Confluent Cloud lab follows only after approval<br/>reference 63 certification drills follow after real evidence"]:::verify
    B7["7. ECS Fargate primary Vault 43 secret manager preserved<br/>no feature parity price or exam guarantee"]:::warn
    B1 --> B2 --> B3 --> B4 --> B5 --> B6
    B7 --> B1
```

### Diagram 61.2 — Local streaming lab components and data flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TB
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    L1["1. Repository contracts AsyncAPI subjects schemas compose"]:::security
    L2["2. config topic catalog evolution scenarios checklist comparison"]:::data
    L3["3. fixtures 21 sample events with headers and envelopes"]:::data
    L4["4. streaming_lab schema_tools partitions pipeline catalog"]:::step
    L5["5. scenarios 10 deterministic in-process scenarios 108 checks"]:::step
    L6["6. repo_audit 52 static checks and 10 honest gaps"]:::data
    L7["7. scripts local lab contract audit comparison scanner runner verifier"]:::verify
    L8["8. Broker Schema Registry Confluent Cloud Docker CLI Console<br/>NOT EXECUTED"]:::warn
    L1 --> L2 --> L4
    L3 --> L4 --> L5
    L1 --> L6 --> L7
    L5 --> L7
    L7 --> L8
```

### Diagram 61.3 — Topic catalog: event topics, DLQ topics and retention choices

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    T1["1. ecom.catalog.v1 6 partitions 7 days delete"]:::data
    T2["2. ecom.inventory.v1 6 partitions 7 days delete"]:::data
    T3["3. ecom.orders.v1 12 partitions 14 days delete"]:::step
    T4["4. ecom.payments.v1 12 partitions 14 days delete"]:::step
    T5["5. ecom.invoices.v1 6 partitions 30 days delete"]:::data
    T6["6. ecom.invoices.storage.v1 3 partitions 30 days delete"]:::data
    T7["7. ecom.notifications.v1 6 partitions 7 days delete"]:::data
    T8["8. ecom.analytics.v1 6 partitions 30 days delete"]:::data
    T9["9. DLQ topics 3 partitions each notification 7d audit 14d storage 30d delete"]:::warn
    T10["10. All topics local RF1 minISR1 production proposal RF3 minISR2<br/>synthetic lab.compacted.v1 demonstrates compaction only in simulator"]:::verify
    T1 --> T10
    T2 --> T10
    T3 --> T10
    T4 --> T10
    T5 --> T10
    T6 --> T9
    T7 --> T9
    T8 --> T10
    T9 --> T10
```

### Diagram 61.4 — Event envelope, headers and outbox relay flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TB
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    E1["1. Service transaction writes outbox row with event_id unique"]:::data
    E2["2. Outbox relay polls batch default 50 attempts max 10 send timeout 10000 ms"]:::step
    E3["3. Producer acks all idempotence true max in flight 5 delivery timeout 120000 ms"]:::security
    E4["4. Kafka record key aggregateId value envelope headers eventId eventType traceparent"]:::data
    E5["5. Envelope fields eventId eventType eventVersion occurredAt producer aggregateType aggregateId payload"]:::data
    E6["6. Crash after broker ack causes duplicate eventId on retry<br/>consumer dedupe by eventId keeps at least once design"]:::warn
    E7["7. 21 sample events validate against real schemas<br/>headers and envelope aligned topic and subject"]:::verify
    E1 --> E2 --> E3 --> E4 --> E5
    E3 --> E6
    E5 --> E7
    E6 --> E7
```

### Diagram 61.5 — Schema Registry subjects and BACKWARD_TRANSITIVE evolution

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    S1["1. Subject naming topic-eventType-value<br/>21 subjects from contracts subjects.json"]:::security
    S2["2. Compatibility BACKWARD_TRANSITIVE on root and every subject"]:::step
    S3["3. Compatible additive optional field or widen string to string or null"]:::data
    S4["4. Compatible keep removed required field optional with additionalProperties true"]:::data
    S5["5. Breaking add required field narrow type change const remove enum forbid additionalProperties"]:::warn
    S6["6. In-memory registry accepts compatible versions and rejects breaking 409 style"]:::verify
    S7["7. Breaking change requires new major topic or version plus dual publish and consume window"]:::warn
    S8["8. Real Schema Registry 8.4.1 API compatibility call NOT EXECUTED"]:::warn
    S1 --> S2 --> S3 --> S6
    S2 --> S4 --> S6
    S2 --> S5 --> S6
    S5 --> S7
    S6 --> S8
```

### Diagram 61.6 — Key partitioning with Murmur2 and per-partition ordering

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    P1["1. Record key aggregateId orderId ord-1001"]:::step
    P2["2. Murmur2 compatible hash and modulo 12 partitions"]:::step
    P3["3. Same key maps to same partition deterministically"]:::data
    P4["4. Per-key offsets increase preserving order for that key"]:::data
    P5["5. Different keys may share partition and interleave"]:::warn
    P6["6. No global ordering claim only per key and partition ordering"]:::warn
    P7["7. 3 keys 5 events each on ecom.orders.v1 12 partitions<br/>15 records offsets contiguous"]:::verify
    P1 --> P2 --> P3 --> P4 --> P7
    P2 --> P5 --> P6
```

### Diagram 61.7 — Consumer group rebalance with range assignor

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TB
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    G1["1. ecom.orders.v1 has 12 partitions and 48 records"]:::step
    G2["2. 2 consumers range assign 6 partitions each"]:::data
    G3["3. 3 consumers range assign 4 partitions each"]:::data
    G4["4. 4 consumers range assign 3 partitions each"]:::data
    G5["5. Assignment covers all partitions with no overlap and balanced sizes"]:::verify
    G6["6. Every configuration consumes 48 records and lag returns 0"]:::verify
    G7["7. Repository groups notification-service-ingest audit-service-ingest invoice-service-storage-consumer"]:::security
    G8["8. Real broker rebalance and consumer group describe NOT EXECUTED"]:::warn
    G1 --> G2 --> G5
    G1 --> G3 --> G5
    G1 --> G4 --> G5
    G5 --> G6 --> G7 --> G8
```

### Diagram 61.8 — Offsets, lag, replay, duplicates and DLQ path

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    O1["1. Produce 600 events across 6 partitions"]:::step
    O2["2. Consume 8 cycles of 25 attempts 200 delivered records"]:::step
    O3["3. Duplicate deliveries 3 ignored by eventId 195 ingested"]:::data
    O4["4. Poison records 2 dead-lettered with dlq headers"]:::warn
    O5["5. Commit offsets synchronously 197 committed lag 403 remaining"]:::data
    O6["6. Replay from earliest yields 405 new and 195 duplicates ignored total 600 unique"]:::verify
    O7["7. Cycle 1 DLQ 2 records seek to offset 6 ingests 4 fixed records<br/>replay after fix appends 1 and leaves 1 remaining DLQ"]:::warn
    O8["8. Manual commitSync per partition and seek on error in repository consumers<br/>real broker offset lag evidence NOT EXECUTED"]:::security
    O1 --> O2 --> O3 --> O4 --> O5 --> O6
    O4 --> O7
    O7 --> O8
    O6 --> O8
```

### Diagram 61.9 — Compaction and tombstone semantics on synthetic lab.compacted.v1

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    K1["1. Synthetic topic lab.compacted.v1 not in repository catalog"]:::step
    K2["2. 6 keys with 3 records each gives 18 records plus 1 tombstone record"]:::data
    K3["3. Compaction keeps latest value per key"]:::data
    K4["4. Tombstone removes key-0 from compacted snapshot"]:::warn
    K5["5. Result 5 keys key-1 to key-5 with latest value value-2"]:::verify
    K6["6. Raw log still has 19 records; compaction is a log cleaner view"]:::security
    K7["7. All repository ecom event topics use cleanup.policy delete not compact<br/>audit and replay need immutable event history"]:::warn
    K1 --> K2 --> K3 --> K4 --> K5
    K2 --> K6
    K3 --> K7
```

### Diagram 61.10 — ACL, service account and CLI/Console operation model (plan only)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TB
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    A1["1. Local compose plan 11 topic creates 21 subject registers 3 group dry-run plans"]:::step
    A2["2. ACL templates producer Write and consumer Read plus group<br/>REPLACE_WITH_SERVICE_PRINCIPAL and REPLACE_WITH_SERVICE_ACCOUNT_ID"]:::security
    A3["3. Cloud CLI templates marked plan only NOT EXECUTED<br/>no cluster id or secret generated"]:::warn
    A4["4. Service accounts least privilege and Vault 43 secret handling are approval-gated"]:::security
    A5["5. Console path Environments to Cluster Topics Messages Schema Consumers ACLs Connectors"]:::verify
    A6["6. No CLI command or Console mutation executed by this package"]:::warn
    A7["7. Recorded gap GAP-ACL-IAC no ACL infrastructure exists in repo"]:::warn
    A1 --> A2 --> A3 --> A4 --> A5 --> A6
    A7 --> A3
```

### Diagram 61.11 — Situation-based comparison across nine streaming platforms

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    M1["1. Confluent Cloud 4.85 teaching score<br/>managed Kafka Schema Registry ACL connectors"]:::step
    M2["2. Amazon MSK 4.40 managed Kafka on AWS<br/>schema and connectors separate"]:::data
    M3["3. Apache Kafka 4.4.0 self-managed 4.25<br/>full control operator owns HA"]:::data
    M4["4. Azure Event Hubs 3.70 Kafka-compatible subset<br/>GCP Pub/Sub 3.50 Kinesis 3.40"]:::data
    M5["5. Azure Service Bus 2.95 EventBridge 2.85 SQS SNS 2.55<br/>queue or bus semantics not partitioned log"]:::warn
    M6["6. Non-equivalence warnings 6 and decision guide 6 scenarios"]:::security
    M7["7. Scores are qualitative not vendor benchmarks or price quotes<br/>verify official docs limits prices and SLA before paid lab"]:::verify
    M1 --> M6
    M2 --> M6
    M3 --> M6
    M4 --> M6
    M5 --> M6
    M6 --> M7
```

### Diagram 61.12 — Local validation evidence and approval-gated cloud path

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TB
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    V1["1. Stage 1 compile Python parse JSON bash syntax terraform fmt check"]:::step
    V2["2. Stage 2 scanner and Stage 3 29 offline tests"]:::data
    V3["3. Stage 4 10 local scenarios 108 checks"]:::verify
    V4["4. Stage 5 72 static contract audit checks 21 samples 10 gaps"]:::data
    V5["5. Stage 6 9-platform qualitative comparison"]:::data
    V6["6. Stage 7 existing secret scan and Terraform structure gates"]:::security
    V7["7. Stage 8 reference verifier 24 exact files 12 diagrams map row 61 pointer 62"]:::verify
    V8["8. Separate local loopback Kafka 4.4.0 Schema Registry 8.4.1 drill executed and torn down<br/>Confluent Cloud lab 62 NOT EXECUTED until written approval budget time-box and teardown owner"]:::warn
    V1 --> V2 --> V3 --> V4 --> V5 --> V6 --> V7 --> V8
```

## Component-by-component comparison

| Component | Baseline repository capability | What reference 61 adds locally/offline | What remains NOT EXECUTED / next proof |
|---|---|---|---|
| Local Kafka/Schema Registry config | `contracts/compose.yaml` pins Kafka `4.4.0` and Schema Registry `8.4.1` on `127.0.0.1:19092`/`18085`, single-node KRaft RF1/minISR1, local auto-create true | Static audit checks 26 compose assertions; separate 2026-12-20 local loopback drill started the stack, verified Kafka healthy/`4.4.0`, Schema Registry HTTP/8.4.1 and tore it down; healthcheck reported unhealthy because `curl` is absent (`GAP-COMPOSE-HEALTHCHECK`, not fixed) | Cloud broker/registry health, cloud topic/ACL mutations and cloud registry calls remain NOT EXECUTED |
| Topic catalog | 8 AsyncAPI event topics and 21 subjects in contracts; no topic IaC | 11-topic catalog (8 event + 3 DLQ) with partitions, retention, `delete` cleanup, key rationale, replication proposals and compaction rationale; 20 catalog checks; separate loopback drill created/described all 11 with catalog configs (RF1/minISR1) and deleted them | Approved cloud broker topic `describe` output remains NOT EXECUTED; `GAP-TOPIC-IAC`/`GAP-RETENTION`/`GAP-REPLICATION` |
| Event schemas and samples | 21 JSON Schemas under `contracts/schemas/events`, `subjects.json` `BACKWARD_TRANSITIVE`, subject naming `<topic>-<eventType>-value` | Offline subset validator validates 21 reconstructed sample events against real schemas, checks envelope/headers/key alignment and forbidden PII/document-byte keys | Captured broker messages with headers, redacted payload inspection and real registry listing |
| Schema evolution | `scripts/verify-contracts.sh --with-schema-registry` CI path exists; local registry probe now executed in separate loopback drill | Offline compatibility evaluator plus in-memory registry for 3 compatible/5 breaking cases; loopback Schema Registry `8.4.1` accepted additive and rejected breaking HTTP `409` and cleanup completed | Approved cloud Schema Registry compatibility/version evidence remains NOT EXECUTED; `GAP-COMPOSE-HEALTHCHECK` tracks healthcheck |
| Partitions/keys/ordering | Producers key records by `aggregateId`; no broker run by this package | Murmur2-compatible partitioner proves same-key same-partition and per-key order for 15 records on 12 partitions; separate loopback consumer observed `ord_3001` partition 5 offsets 0 then 1 | Cloud broker key/partition/offset inspection remains NOT EXECUTED; no global ordering claim |
| Consumer groups | Notification `notification-service-ingest`, audit `audit-service-ingest`, storage `invoice-service-storage-consumer` with manual `commitSync` and `seek` | Range-assignor simulation for 2/3/4 consumers on 12 partitions (6/4/3 each, lag 0) and source audit; separate loopback group describe showed committed offsets/`LAG 0` and `--reset-offsets --dry-run` only, then deleted | Approved cloud consumer-group describe/rebalance/lag remains NOT EXECUTED |
| Offsets/lag/replay/DLQ | Manual commit, `seek`, DLQ headers `dlq-error`/`dlq-source-topic`/`dlq-source-offset`; analytics parser skips malformed JSON | 600-event lag/replay simulation with duplicates/poison; DLQ produce/seek/replay simulation; 10 gaps recorded including `GAP-ANALYTICS-DLQ`/`GAP-DLQ-SCHEMA`/`GAP-DLQ-NAMING` | Approved lag/reset dry-run, DLQ inspect/replay and operator approval |
| Outbox relay | 6 `KafkaOutboxMessagingConfig`/`OutboxEventPublisher` files, acks all/idempotence/max in-flight 5, timeouts, 5 SQL outbox tables and catalog DynamoDB outbox with conditional publish | Retry/crash-after-ack simulation (12 rows, 11 unique + 2 duplicates deduped, 1 dead-letter at attempt 10) plus 52-check static source audit | Broker acknowledgement and duplicate injection evidence; `GAP-EXACTLY-ONCE` at-least-once design |
| Compaction/tombstones | All repository event topics are immutable event logs; no compaction in current catalog | Synthetic `lab.compacted.v1` simulator demonstrates latest-value and tombstone removal; catalog asserts all event topics use `delete` | Real topic cleanup policy verification on approved cluster |
| ACLs/service accounts/CLI/Console | No ACL IaC; observability alerts exist; Vault `43` secret manager boundary | Plan-only CLI templates, 3 consumer-group dry-run plans, 2 ACL templates with `REPLACE_WITH_*` tokens, `executed=false`, Console 8-stage path; separate loopback drill ran local Kafka CLI equivalents with `kafka:29092`, group/topics deleted | Approved cloud service-account/ACL listing, Vault-managed secret handling and redacted cloud CLI/Console output remain NOT EXECUTED; `GAP-ACL-IAC` |
| Platform comparison | AWS/Azure/GCP portability slices and Terraform/Kafka config exist; no streaming platform decision matrix | Qualitative 9-platform weighted matrix, pros/cons/impact, 6 non-equivalence warnings, 6-situation decision guide; `benchmark_claim=false`, `price_claim=false` | Official pricing/limits/SLA verification before paid lab or procurement; not vendor benchmarks |
| Cloud lab sequencing | Reference `60` complete; reference `62`/`63` planned | Mandatory local prep for reference `62` paid Confluent Cloud lab; certification drills reserved for reference `63` | Written approval/budget/time-box/owner/teardown, paid lab execution, residual/cost check with billing lag; zero cost never claimed |

## Complete file contents

### Complete file tree with status markers

```text
04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/
├── .gitignore                                          NEW
├── README.md                                           NEW
├── config/
│   ├── checklist.json                                  NEW
│   ├── lab-scenarios.json                              NEW
│   ├── platform-comparison.json                        NEW
│   ├── schema-evolution.json                           NEW
│   └── topic-catalog.json                              NEW
├── fixtures/
│   └── sample_events.json                              NEW
├── scripts/
│   ├── compare_platforms.py                            NEW
│   ├── run-local-validation.sh                         NEW
│   ├── run_local_lab.py                                NEW
│   ├── scan_project.py                                 NEW
│   ├── validate_streaming_contracts.py                 NEW
│   └── verify_reference_61.py                          NEW
├── src/
│   └── streaming_lab/
│       ├── __init__.py                                 NEW
│       ├── catalog.py                                  NEW
│       ├── cli_plan.py                                 NEW
│       ├── comparison.py                               NEW
│       ├── partitions.py                               NEW
│       ├── pipeline.py                                 NEW
│       ├── repo_audit.py                               NEW
│       ├── scenarios.py                                NEW
│       └── schema_tools.py                             NEW
└── tests/
    └── test_streaming_lab.py                           NEW
```

### Complete file-purpose table

| # | File (relative to `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/`) | Purpose |
|---:|---|---|
| 1 | `.gitignore` | Ignores Python bytecode caches and disposable local evidence artifacts. |
| 2 | `README.md` | Package scope, local-vs-cloud boundaries, component map, local evidence, gaps and cloud procedure. |
| 3 | `config/topic-catalog.json` | Catalog of 8 event topics and 3 DLQ topics with partitions, retention, cleanup policy, key choice, local/production replication proposal and compaction rationale. |
| 4 | `config/schema-evolution.json` | `BACKWARD_TRANSITIVE` policy plus 8 additive-compatible and breaking evolution cases. |
| 5 | `config/lab-scenarios.json` | Bounded deterministic inputs for the 10 in-process streaming scenarios. |
| 6 | `config/platform-comparison.json` | Qualitative 9-platform scoring matrix, weights, pros/cons/impact, non-equivalence warnings and decision guide. |
| 7 | `config/checklist.json` | 16 checklist items (`S61-01`–`S61-16`) across 10 areas pairing local evidence with `NOT EXECUTED` cloud proof. |
| 8 | `fixtures/sample_events.json` | 21 reconstructed sample events with matching topic, subject, key, headers, envelope and payload. |
| 9 | `src/streaming_lab/__init__.py` | Package docstring and version metadata. |
| 10 | `src/streaming_lab/schema_tools.py` | Focused JSON Schema subset validator, backward-compatibility checker and in-memory Schema Registry. |
| 11 | `src/streaming_lab/partitions.py` | Murmur2-compatible partitioner, range assignor and assignment verification helper. |
| 12 | `src/streaming_lab/catalog.py` | Catalog/subject/scenario loaders, 20 catalog checks and sample-event validation against repository schemas. |
| 13 | `src/streaming_lab/pipeline.py` | In-memory event log, outbox row/relay simulation with retries and duplicates, lag helpers and compaction snapshot. |
| 14 | `src/streaming_lab/comparison.py` | Qualitative weighted comparison scoring and non-equivalence validation. |
| 15 | `src/streaming_lab/cli_plan.py` | Plan-only local/cloud CLI commands, consumer-group dry-run plans, ACL templates and Console navigation path. |
| 16 | `src/streaming_lab/repo_audit.py` | 52 static repository checks over contracts, compose, outbox producers, consumers, DLQ handling and Terraform text plus 10 recorded gaps. |
| 17 | `src/streaming_lab/scenarios.py` | 10 deterministic in-process scenarios with 108 checks covering catalog, samples, schema evolution, partitions, rebalance, lag/replay, outbox, compaction, DLQ and CLI plan. |
| 18 | `scripts/scan_project.py` | Package text scanner for secrets, state/DB/cache/log residue, task markers and suppressions. |
| 19 | `scripts/run_local_lab.py` | Runs the 10 local scenarios and writes structured temporary evidence. |
| 20 | `scripts/validate_streaming_contracts.py` | Runs 20 catalog checks plus 52 static audit checks, sample-event summary and recorded gaps. |
| 21 | `scripts/compare_platforms.py` | Emits the qualitative platform comparison report. |
| 22 | `scripts/run-local-validation.sh` | Eight-stage offline/local validation runner; writes temporary evidence only and cleans it up. |
| 23 | `scripts/verify_reference_61.py` | Verifies documentation exact sections, diagrams, disclosures, package hygiene, configs, scenarios, audit, comparison, CLI plan and map invariants. |
| 24 | `tests/test_streaming_lab.py` | 29 offline unit and scenario-semantics tests. |

### Exact full-file sections

### File 1 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/.gitignore` — NEW (file 1 of 24 for reference 61)

ignores Python bytecode caches and disposable local evidence artifacts.

````text
__pycache__/
*.pyc
*.pyo
.pytest_cache/
.mypy_cache/
*.log
*.db
*.sqlite
*.tfstate
*.tfplan
*.tfvars
backend.hcl
````

### File 2 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/README.md` — NEW (file 2 of 24 for reference 61)

package scope, local-vs-cloud boundaries, component map, local evidence, gaps and cloud procedure.

````text
# Confluent Data Streaming Lab — Reference 61

## Scope and decision boundary

Reference `61` is a hands-on streaming teaching lab for topics, events, JSON
Schema subjects and evolution, partitioning/ordering, consumer groups, offsets,
lag, replay, DLQ handling, outbox relay delivery semantics and a qualitative
situation-based platform comparison. It runs local/offline against a
deterministic in-process simulator and static repository contracts, and it
prepares explicit CLI/Console plans for a future approved Confluent Cloud lab
(reference `62`, certification drills are reference `63`). Separately, on
2026-12-20 the operator executed the real local loopback compose drill with
Docker (Apache Kafka `4.4.0` + Schema Registry `8.4.1`), recorded results below
and tore it down; the package itself still starts no Docker/broker/registry and
no cloud action was executed.

Preserved boundaries:

- **Primary runtime:** ECS Fargate remains the application runtime; this lab
  does not change it. Nomad is comparison-only.
- **Secret manager:** Vault reference `43` only; this package stores no secret
  values, service-account secrets or Confluent API keys.
- **Discovery/config:** Consul remains non-secret only.
- **Operator access:** advanced access follows Boundary references `58`/`59`
  only; there is no public broker/admin ingress.
- **Packer:** builds EC2 AMIs only, never Fargate images; no image is built here.
- **Local reference configs:** `contracts/compose.yaml` pins Apache Kafka
  `4.4.0` and Confluent Schema Registry `8.4.1` on loopback
  `127.0.0.1:19092` / `127.0.0.1:18085`; they are inspected statically and
  never started by this package. A separate operator local loopback drill
  started and tore them down on 2026-12-20; see the real local drill section.
- **Local loopback drill:** on 2026-12-20 (Docker `28.3.3`, Compose
  `v2.39.2-desktop.1`) the operator separately executed `docker compose -f
  contracts/compose.yaml up -d`, `contracts/scripts/verify_schema_registry.py`,
  the 11-topic catalog create/describe drill, sample-event produce/consume with
  headers, a consumer-group describe plus `--reset-offsets --dry-run`, and
  `down -v` teardown. Results are below; the package code itself remains
  simulator/static and executes no Docker/broker/registry command.
- **Cloud actions:** every Confluent Cloud/CLI, Confluent Console, cloud
  credential, cloud topic/subject/ACL creation, paid lab, and cloud
  teardown/cost action is **NOT EXECUTED** and requires separate explicit
  approval, budget/owner/time-box and teardown plan.

This package is teaching evidence and static review only. It makes no claim of
broker throughput, Schema Registry enforcement, Confluent Cloud behavior,
vendor benchmark, price quote, SLA, cross-cloud feature parity or exam-pass
guarantee.

## What runs locally versus what is approval-gated

| Area | Local/offline evidence in this package plus separate local loopback drill | Approval-gated cloud proof (NOT EXECUTED) |
|---|---|---|
| Topic catalog | `topic-catalog.json` derived from AsyncAPI, `subjects.json` and service defaults; 20 catalog checks; separate local loopback drill created and described all 11 topics with matching partitions, retention, `delete` and minISR 1 | Approved cloud broker `describe` output for partitions, retention, cleanup, RF/minISR (local compose verified RF1/minISR1 only) |
| Events and envelopes | 21 reconstructed sample events validated against the repository JSON Schemas; PII/document-byte key audit; separate local loopback drill produced all 21 records with keys/headers and consumed `ecom.orders.v1` and a synthetic DLQ poison record with `dlq-*` headers | Captured cloud broker messages with headers and redacted payload inspection |
| Schema Registry | Offline JSON Schema subset validator, `BACKWARD_TRANSITIVE` evolution cases and in-memory registry rejection; separate local loopback registry drill registered 21 subjects, accepted additive change and rejected breaking change HTTP 409 | Cloud Schema Registry subject/version listing and compatibility rejection evidence |
| Partitions/ordering | Murmur2-compatible partitioner; same-key same-partition and per-key order simulation on `ecom.orders.v1`; separate local loopback drill consumed 4 records and observed `ord_3001` at partition 5 offsets 0 then 1 in order | Cloud broker key/partition/offset inspection |
| Consumer groups | Range assignor rebalance simulation for 2/3/4 consumers on 12 partitions; source review of notification/audit/storage consumers; separate local loopback drill consumed `ecom.orders.v1` in group `streaming-lab-61-verify` and observed committed offsets with LAG 0, then `--reset-offsets --dry-run` only and deleted the group | Approved cloud `kafka-consumer-groups` describe and lag/rebalance observation |
| Offset/lag/replay | 600-event simulation with poison records, duplicate deliveries, partial progress and replay to lag 0 | Real consumer-group lag, `--reset-offsets --dry-run` review and approved replay |
| Outbox relay | Retry/crash-after-ack simulation deduped by `eventId`; static review of six outbox producers/configs | Broker acknowledgement and duplicate-injection evidence |
| DLQ | DLQ produce/inspect/seek/replay simulation and repository DLQ source review | Approved DLQ inspection/replay and operator approval |
| Compaction | Synthetic `lab.compacted.v1` simulator showing latest-value and tombstone behavior; repository event topics stay `delete` | Real topic cleanup/compaction verification on approved cluster |
| ACLs/CLI/Console | Command plan templates emitted with `REPLACE_WITH_*` placeholders and `--dry-run` only; separate local loopback drill ran equivalent topic/produce/consume/group commands using `kafka:29092` and deleted its consumer group/topics before teardown; Console not exercised | Approved service-account/ACL listing and redacted cloud CLI/Console evidence |
| Platform comparison | Qualitative 9-platform weighted matrix with non-equivalence warnings and decision guide | Official pricing/limits/SLA verification before any paid decision |
| Cloud lifecycle/cost | None | Approval, budget, time-box, teardown, residual check and cost review |

## Lab components

| Path | Purpose |
|---|---|
| `config/topic-catalog.json` | 11 topics (8 event + 3 DLQ), partitions, retention, cleanup, key rationale, local/production replication proposal and compaction choice |
| `config/schema-evolution.json` | `BACKWARD_TRANSITIVE` policy plus 8 compatible/breaking evolution cases |
| `config/lab-scenarios.json` | Bounded deterministic inputs for the 10 local scenarios |
| `config/platform-comparison.json` | Qualitative 9-platform scores, weights, pros/cons/impact, non-equivalence warnings and decision guide |
| `config/checklist.json` | 16 checklist items (`S61-01`–`S61-16`) across 10 areas pairing local evidence with `NOT EXECUTED` cloud proof |
| `fixtures/sample_events.json` | 21 reconstructed sample events with topic, subject, key, headers and envelope/payload |
| `src/streaming_lab/schema_tools.py` | Focused JSON Schema subset validator, backward-compatibility checker and in-memory registry |
| `src/streaming_lab/partitions.py` | Murmur2-compatible partitioner, range assignor and assignment verification |
| `src/streaming_lab/catalog.py` | Catalog/subject/scenario loaders, 20 catalog checks and sample-event validation |
| `src/streaming_lab/pipeline.py` | In-memory event log, outbox row/relay simulation, lag helpers and compaction snapshot |
| `src/streaming_lab/comparison.py` | Qualitative weighted scoring and non-equivalence validation |
| `src/streaming_lab/cli_plan.py` | Generates local/cloud CLI command plans (in-container local commands use `kafka:29092`), consumer-group dry-run plans, ACL templates and Console navigation path |
| `src/streaming_lab/repo_audit.py` | 52 static repository checks over contracts, compose, outbox producers, consumers, DLQ and Terraform text, plus 10 recorded gaps |
| `src/streaming_lab/scenarios.py` | 10 deterministic in-process scenarios with 108 checks (`catalog_integrity` through `cli_plan`) |
| `scripts/run_local_lab.py` | Runs the 10 local scenarios and emits structured temporary evidence |
| `scripts/validate_streaming_contracts.py` | Runs 20 catalog + 52 static audit checks, sample-event summary and recorded gaps |
| `scripts/compare_platforms.py` | Emits the qualitative platform comparison report |
| `scripts/scan_project.py` | Package text scanner for secrets, state/DB/cache residue, task markers and suppressions |
| `scripts/run-local-validation.sh` | Eight-stage local validation runner; uses temporary evidence only |
| `scripts/verify_reference_61.py` | Verifies exact doc file sections, required disclosures, 12 diagrams, package hygiene and service-map invariants |
| `tests/test_streaming_lab.py` | 29 offline unit and scenario tests |

## Local validation (executed locally/offline plus separate local loopback drill)

Python `3.12.12` and Terraform `1.17.2` were used. No cloud credential or cloud
API was read or called. The eight-stage package runner below executes only
in-process simulations, static checks and documentation checks; separately the
operator ran the real local loopback Docker/Compose drill recorded after the
table.

| Command | What it proves | Scope limit |
|---|---|---|
| `bash scripts/run-local-validation.sh` | Full eight-stage local validation gate | Local/offline only |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v` | 29 offline unit and scenario tests pass | Simulator and static checks only |
| `PYTHONDONTWRITEBYTECODE=1 python3 scripts/run_local_lab.py --output <temp>/evidence.json` | 10/10 scenarios pass with 108 checks; `cloud_actions=NOT EXECUTED`; `kafka_broker_executed=NOT EXECUTED`; `schema_registry_executed=NOT EXECUTED` | Deterministic in-process simulator only |
| `PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_streaming_contracts.py --output <temp>/contract-audit.json` | 72/72 checks pass (catalog 20/20, static audit 52/52); 21/21 sample events valid; 10 honest gaps recorded | Static text/schema review; no Docker/broker/registry/Terraform plan |
| `PYTHONDONTWRITEBYTECODE=1 python3 scripts/compare_platforms.py --output <temp>/comparison.json` | 9 platforms scored qualitatively with weights summing to 1.0; 6 non-equivalence warnings; no benchmark/price claim | Teaching judgement only |
| `PYTHONDONTWRITEBYTECODE=1 python3 scripts/scan_project.py` | Package scan is clean | Teaching guardrail, not a full secret scanner |
| `bash contracts/scripts/verify-schema-registry.sh` equivalent run with already-started local compose (`python3 contracts/scripts/verify_schema_registry.py`) | Real Schema Registry `8.4.1` registered 21 JSON Schemas, accepted additive change and rejected breaking change HTTP `409`, cleanup probe deleted | Local loopback single-node registry only; not Confluent Cloud; compose torn down after run |
| Local `kafka-topics.sh`/`kafka-console-producer.sh`/`kafka-console-consumer.sh`/`kafka-consumer-groups.sh` inside pinned `apache/kafka:4.4.0` container (`--bootstrap-server kafka:29092`) | All 11 catalog topics created/described; 21 sample events + 1 DLQ poison produced/consumed with headers; consumer-group offsets/`LAG 0` and `--reset-offsets --dry-run` observed; group/topics deleted then `docker compose down -v` | Local loopback RF1/minISR1 only; auto-create enabled; no cloud call; no residual containers/network/ports |

Recorded deterministic lab evidence:

- Catalog: 11 topics (`8` event + `3` DLQ), `21` subjects, `21` sample events
  validated with `0` schema failures and `0` forbidden PII/document-byte keys;
  all repository event topics use `cleanup.policy=delete`.
- Schema evolution: `3` compatible and `5` breaking cases behave as declared;
  in-memory `BACKWARD_TRANSITIVE` registry rejects a breaking version without
  advancing the subject version.
- Partitioning/ordering: `15` records across `3` keys on 12 partitions, same
  key always maps to the same partition and per-key order is preserved.
- Consumer rebalance: `48` records consumed across `2`/`3`/`4` consumers on 12
  partitions with even assignment sizes `6`/`4`/`3` and lag after rebalance `0`.
- Offset/lag/replay: `600` events, `200` attempts, `197` committed after 8
  cycles with lag `403`; `195` ingested, `3` duplicate deliveries ignored, `2`
  poison records dead-lettered; replay reaches lag `0` and `600` unique events.
- Outbox relay: `12` rows, `11` published, `1` dead-lettered at max attempts
  `10`; `2` crash-after-ack duplicate records deduped by `eventId` (`13` broker
  records, `11` unique events, `29` total attempts).
- Compaction: `19` raw records compact to `5` latest values for `5` surviving
  keys with `1` tombstone removed (`key-0`) on synthetic `lab.compacted.v1`;
  this synthetic topic is not in the repository catalog.
- DLQ replay: cycle 1 commits `6`, leaves lag `2` and DLQs `2`; operator `seek`
  to offset `6` replays to lag `0`, ingests `1` fixed record and leaves `1`
  remaining DLQ record with `dlq-error`/`dlq-source-*` headers.
- CLI plan: `11` topic create commands, `21` subject register commands, `3`
  consumer-group describe/dry-run plans, `2` ACL templates, Console path
  `Environments → Cluster → Topics → Messages → Schema → Consumers → ACLs →
  Connectors`; `executed=false`, `localBrokerExecuted=false`,
  `cloudActions=NOT EXECUTED`.

### Real local loopback drill (executed 2026-12-20, torn down)

After Docker became available, the operator ran the pinned local stack
(`apache/kafka:4.4.0@sha256:833b...` and `confluentinc/cp-schema-registry:8.4.1@sha256:fbc6...`)
on loopback ports `127.0.0.1:19092` and `127.0.0.1:18085` and removed it with
`docker compose -f contracts/compose.yaml down -v --remove-orphans`.

- `docker compose -f contracts/compose.yaml up -d` started Kafka healthy
  (`kafka-topics.sh --version` reported `4.4.0`). The Schema Registry HTTP
  endpoint returned `200 []` from `/subjects` and logs reported Schema Registry
  `8.4.1`, but the compose `schema-registry` healthcheck reported **unhealthy**
  because the image does not contain `curl` (`/bin/sh: line 1: curl: command
  not found`). `docker compose up --wait` therefore fails on health despite a
  working registry; this is recorded as `GAP-COMPOSE-HEALTHCHECK` and
  `contracts/compose.yaml` was not edited.
- `PYTHONDONTWRITEBYTECODE=1 python3 contracts/scripts/verify_schema_registry.py`
  printed: `OK: registered 21 JSON Schemas; compatible additive change accepted;
  breaking change rejected HTTP 409; cleanup complete`. `/subjects` returned
  all `21` subjects and `/config` returned `BACKWARD_TRANSITIVE`.
- In the Kafka container, `--bootstrap-server kafka:29092` (the in-container
  internal listener) works; `--bootstrap-server localhost:9092` as emitted by
  the earlier plan template fails from inside the container because the
  advertised host listener is `localhost:19092`. `cli_plan.py` was corrected to
  generate `kafka:29092` for commands run through `docker compose exec kafka`;
  this was a real plan-template bug found by execution, not hidden.
- All 11 catalog topics created with the catalog partition counts/retention/
  `cleanup.policy=delete`/`min.insync.replicas=1` and were verified with
  `--describe` (RF1 local only). All 8 event topics received the 21 sample
  events with keys/headers (offset sum `21`); `ecom.orders.v1` consumed 4
  records with headers, keys and `ord_3001` at partition 5 offsets 0 then 1 in
  order. A synthetic poison record with `dlq-error`/`dlq-source-topic` headers
  was produced and consumed on `ecom.notification.dlq.v1`.
- Consumer group `streaming-lab-61-verify` consumed 4 `ecom.orders.v1` records;
  `--describe` showed committed offsets with `LAG 0`; `--reset-offsets
  --to-earliest --all-topics --dry-run` printed planned `NEW-OFFSET 0` without
  executing; the group was then deleted. All 11 lab topics were deleted; only
  broker-internal `__consumer_offsets` and `_schemas` remained before teardown.
  `down -v` removed containers, network and volumes; no `ecom-contracts`
  containers/network remained and ports `19092`/`18085` were closed.
- Docker daemon, local Kafka tools and local Schema Registry were used for this
  loopback drill only. No Confluent Cloud/CLI/Console, AWS/Azure/GCP service,
  cloud credential, paid lab or Terraform plan/apply/destroy action was
  executed; cloud proof remains **NOT EXECUTED**.

Qualitative comparison ranking (teaching weights, not vendor benchmarks):
Confluent Cloud `4.85`, Amazon MSK `4.40`, Apache Kafka self-managed `4.25`,
Azure Event Hubs `3.70`, Google Cloud Pub/Sub `3.50`, Amazon Kinesis `3.40`,
Azure Service Bus `2.95`, Amazon EventBridge `2.85`, AWS SQS + SNS `2.55`.

## Repository baseline and honest gaps

| Gap | Finding | Status |
|---|---|---|
| `GAP-TOPIC-IAC` | No Terraform resources create/configure Kafka/Confluent topics, partitions, retention or cleanup policy. | Recorded, not fixed |
| `GAP-ACL-IAC` | No repository config defines service accounts or least-privilege Kafka ACLs. | Recorded, not fixed |
| `GAP-REPLICATION` | Local compose uses single-node KRaft RF1/minISR1; production RF3/minISR2 is only a proposal. | Recorded, not fixed |
| `GAP-AUTO-CREATE` | Local compose enables auto topic creation; cloud disablement is not enforced in repo infrastructure. | Recorded, not fixed |
| `GAP-RETENTION` | Retention/cleanup policies are not codified outside this lab catalog; no replay-window automation. | Recorded, not fixed |
| `GAP-ANALYTICS-DLQ` | Analytics `ProjectionEventParser` skips malformed JSON without a DLQ side output. | Recorded, not fixed |
| `GAP-DLQ-SCHEMA` | DLQ topics carry raw poison bytes plus `dlq-*` headers and are absent from `subjects.json`/AsyncAPI. | Recorded, not fixed |
| `GAP-DLQ-NAMING` | `ecom.notification.dlq.v1` is singular vs source `ecom.notifications.v1`; `ecom.audit.dlq.v1` has no `ecom.audit.v1` source. | Recorded, not fixed |
| `GAP-EXACTLY-ONCE` | Outbox relay/consumers are at-least-once with idempotent ingestion; no Kafka transactions/exactly-once processing. | Recorded, not fixed |
| `GAP-COMPOSE-HEALTHCHECK` | `contracts/compose.yaml` `schema-registry` healthcheck invokes `curl`, absent in the pinned `confluentinc/cp-schema-registry:8.4.1` image, so `up --wait` reports unhealthy while HTTP `/subjects` works; local loopback drill ran with `up -d` and was torn down. Cloud registry proof is still `NOT EXECUTED`. | Recorded, not fixed |

No product service, contract or Terraform module was edited to hide these gaps.
The repository baseline is audited as found; topic and ACL cloud proposals belong
to the approval-gated reference `62` execution only. The real local loopback
Kafka/Schema Registry drill was executed and torn down on 2026-12-20 with the
results above; cloud broker/Confluent Cloud proof remains **NOT EXECUTED**.

## Approval-gated cloud lab procedure (NOT EXECUTED)

Every runtime/cloud step below requires explicit approval, budget/time-box/
owner, approved Confluent Cloud environment/cluster and teardown plan; see the
reference `61` document for the step-by-step runbook and evidence table:

1. Obtain written approval with budget, expiry, owner, stop conditions and
   teardown/residual owner; never paste credentials or cluster ids into docs.
2. In an approved environment only, apply the topic/ACL/consumer-group plan
   from this lab catalog; disable auto topic creation and verify RF3/minISR2.
3. Register the 21 subjects with `BACKWARD_TRANSITIVE` compatibility, then
   prove compatible and breaking rejection evidence.
4. Produce/consume redacted sample events, confirm headers/envelopes, key
   partitioning/order, consumer groups, lag, replay dry-run and DLQ/replay.
5. Capture redacted CLI/Console navigation evidence and verify official
   pricing/limits/SLA before any paid decision; keep platform non-equivalence
   warnings visible.
6. Update docs/map only with real redacted evidence, then tear down approved
   resources and check residual/billing lag; zero cost is never claimed.

## Guardrails

- No cloud credentials, state files, plans, tfvars, backend files, caches,
  databases, logs, suppressions, placeholder task markers or secret values are
  stored in this package.
- The scanner and verifier treat `NOT EXECUTED`, static review results and
  simulator outputs as first-class evidence limits.
- No feature parity, cross-cloud equivalence, production throughput/SLO,
  compatibility guarantee, price guarantee or exam pass guarantee is claimed.
````

### File 3 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/config/topic-catalog.json` — NEW (file 3 of 24 for reference 61)

catalog of 8 event topics and 3 DLQ topics with partitions, retention, cleanup policy, key choice, local/production replication proposal and compaction rationale.

````text
{
  "catalogVersion": 1,
  "scope": "Reference 61 local streaming lab contract derived from repository contracts and services. Production partition/replication values are proposals for an approval-gated Confluent Cloud lab (reference 62); they are not applied to any broker.",
  "cloudActions": "NOT EXECUTED",
  "localBroker": {
    "engine": "Apache Kafka 4.4.0 KRaft single node",
    "image": "apache/kafka:4.4.0@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f",
    "bootstrap": "127.0.0.1:19092",
    "schemaRegistry": "http://127.0.0.1:18085",
    "schemaRegistryImage": "confluentinc/cp-schema-registry:8.4.1@sha256:fbc6b579ae0df2a978871653f868f6a6c398ebb305e53745a7b36dd13b8adc87",
    "replicationFactor": 1,
    "minInsyncReplicas": 1,
    "autoCreateTopics": true,
    "autoCreateNote": "Local developer convenience only; approved cloud clusters must disable auto topic creation and create every topic from an approved catalog."
  },
  "schemaPolicy": {
    "compatibility": "BACKWARD_TRANSITIVE",
    "subjectNaming": "<topic>-<eventType>-value",
    "schemaFormat": "JSON Schema draft 2020-12",
    "sourceOfTruth": "contracts/subjects.json and contracts/schemas/events/*.json"
  },
  "productionGuardrails": {
    "autoCreateTopicsEnabled": false,
    "replicationFactor": 3,
    "minInsyncReplicas": 2,
    "producerAcks": "all",
    "producerIdempotence": true,
    "uncleanLeaderElection": false,
    "deleteRecordsRequiresApproval": true,
    "retentionChangesRequireApproval": true,
    "cloudActions": "NOT EXECUTED"
  },
  "compactionChoice": {
    "defaultPolicy": "delete",
    "eventTopicsRationale": "Every ecom.*.v1 topic is an immutable event log replayed by consumers and audit. Compaction would drop intermediate events needed for audit/replay and is therefore not used for these topics. A compacted topic is appropriate only for latest-state snapshots or changelog tables, which this repository does not publish.",
    "syntheticCompactionTopic": "lab.compacted.v1",
    "syntheticCompactionNote": "Local simulator topic only; never created on a broker by this package."
  },
  "topics": [
    {
      "name": "ecom.catalog.v1",
      "kind": "event",
      "purpose": "Product lifecycle events from catalog-service.",
      "key": "aggregateId = productId",
      "partitions": 6,
      "local": {
        "replicationFactor": 1,
        "minInsyncReplicas": 1
      },
      "productionProposal": {
        "replicationFactor": 3,
        "minInsyncReplicas": 2
      },
      "retentionMs": 604800000,
      "retentionHuman": "7d",
      "cleanupPolicy": "delete",
      "producers": [
        "catalog-service"
      ],
      "consumers": [
        "audit-service"
      ],
      "schemaSubjects": [
        "ecom.catalog.v1-catalog.product.created.v1-value",
        "ecom.catalog.v1-catalog.product.updated.v1-value",
        "ecom.catalog.v1-catalog.product.archived.v1-value"
      ],
      "dlqTopic": null
    },
    {
      "name": "ecom.inventory.v1",
      "kind": "event",
      "purpose": "Stock reservation, release and adjustment events from inventory-service.",
      "key": "aggregateId = reservationId for reserved/released, sku for adjusted",
      "partitions": 6,
      "local": {
        "replicationFactor": 1,
        "minInsyncReplicas": 1
      },
      "productionProposal": {
        "replicationFactor": 3,
        "minInsyncReplicas": 2
      },
      "retentionMs": 604800000,
      "retentionHuman": "7d",
      "cleanupPolicy": "delete",
      "producers": [
        "inventory-service"
      ],
      "consumers": [
        "audit-service"
      ],
      "schemaSubjects": [
        "ecom.inventory.v1-inventory.stock.reserved.v1-value",
        "ecom.inventory.v1-inventory.stock.released.v1-value",
        "ecom.inventory.v1-inventory.stock.adjusted.v1-value"
      ],
      "dlqTopic": null
    },
    {
      "name": "ecom.orders.v1",
      "kind": "event",
      "purpose": "Order placed, confirmed, cancelled and failed events from order-service.",
      "key": "aggregateId = orderId",
      "partitions": 12,
      "local": {
        "replicationFactor": 1,
        "minInsyncReplicas": 1
      },
      "productionProposal": {
        "replicationFactor": 3,
        "minInsyncReplicas": 2
      },
      "retentionMs": 1209600000,
      "retentionHuman": "14d",
      "cleanupPolicy": "delete",
      "producers": [
        "order-service"
      ],
      "consumers": [
        "audit-service",
        "notification-service",
        "analytics-service"
      ],
      "schemaSubjects": [
        "ecom.orders.v1-orders.order.placed.v1-value",
        "ecom.orders.v1-orders.order.confirmed.v1-value",
        "ecom.orders.v1-orders.order.cancelled.v1-value",
        "ecom.orders.v1-orders.order.failed.v1-value"
      ],
      "dlqTopic": null
    },
    {
      "name": "ecom.payments.v1",
      "kind": "event",
      "purpose": "Payment authorization, capture, failure and refund events from payment-service.",
      "key": "aggregateId = paymentId",
      "partitions": 12,
      "local": {
        "replicationFactor": 1,
        "minInsyncReplicas": 1
      },
      "productionProposal": {
        "replicationFactor": 3,
        "minInsyncReplicas": 2
      },
      "retentionMs": 1209600000,
      "retentionHuman": "14d",
      "cleanupPolicy": "delete",
      "producers": [
        "payment-service"
      ],
      "consumers": [
        "audit-service",
        "notification-service",
        "analytics-service"
      ],
      "schemaSubjects": [
        "ecom.payments.v1-payments.payment.authorized.v1-value",
        "ecom.payments.v1-payments.payment.captured.v1-value",
        "ecom.payments.v1-payments.payment.failed.v1-value",
        "ecom.payments.v1-payments.payment.refunded.v1-value"
      ],
      "dlqTopic": null
    },
    {
      "name": "ecom.invoices.v1",
      "kind": "event",
      "purpose": "Invoice upload request, processing and failure events from invoice-service.",
      "key": "aggregateId = invoiceId",
      "partitions": 6,
      "local": {
        "replicationFactor": 1,
        "minInsyncReplicas": 1
      },
      "productionProposal": {
        "replicationFactor": 3,
        "minInsyncReplicas": 2
      },
      "retentionMs": 2592000000,
      "retentionHuman": "30d",
      "cleanupPolicy": "delete",
      "producers": [
        "invoice-service"
      ],
      "consumers": [
        "audit-service",
        "notification-service",
        "analytics-service"
      ],
      "schemaSubjects": [
        "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value",
        "ecom.invoices.v1-invoices.invoice.processed.v1-value",
        "ecom.invoices.v1-invoices.invoice.failed.v1-value"
      ],
      "dlqTopic": null
    },
    {
      "name": "ecom.invoices.storage.v1",
      "kind": "event",
      "purpose": "Authoritative invoice document completion notification from object storage; no document bytes and no PII.",
      "key": "aggregateId = invoiceId",
      "partitions": 3,
      "local": {
        "replicationFactor": 1,
        "minInsyncReplicas": 1
      },
      "productionProposal": {
        "replicationFactor": 3,
        "minInsyncReplicas": 2
      },
      "retentionMs": 2592000000,
      "retentionHuman": "30d",
      "cleanupPolicy": "delete",
      "producers": [
        "invoice-storage"
      ],
      "consumers": [
        "invoice-service"
      ],
      "schemaSubjects": [
        "ecom.invoices.storage.v1-invoices.storage.object_uploaded.v1-value"
      ],
      "dlqTopic": "ecom.invoices.storage.dlq.v1"
    },
    {
      "name": "ecom.notifications.v1",
      "kind": "event",
      "purpose": "Notification sent and failed outcome events from notification-service.",
      "key": "aggregateId = notificationId",
      "partitions": 6,
      "local": {
        "replicationFactor": 1,
        "minInsyncReplicas": 1
      },
      "productionProposal": {
        "replicationFactor": 3,
        "minInsyncReplicas": 2
      },
      "retentionMs": 604800000,
      "retentionHuman": "7d",
      "cleanupPolicy": "delete",
      "producers": [
        "notification-service"
      ],
      "consumers": [
        "audit-service"
      ],
      "schemaSubjects": [
        "ecom.notifications.v1-notifications.notification.sent.v1-value",
        "ecom.notifications.v1-notifications.notification.failed.v1-value"
      ],
      "dlqTopic": "ecom.notification.dlq.v1"
    },
    {
      "name": "ecom.analytics.v1",
      "kind": "event",
      "purpose": "Aggregated sales projection events owned by analytics-service.",
      "key": "aggregateId = projection key (currency/window)",
      "partitions": 6,
      "local": {
        "replicationFactor": 1,
        "minInsyncReplicas": 1
      },
      "productionProposal": {
        "replicationFactor": 3,
        "minInsyncReplicas": 2
      },
      "retentionMs": 2592000000,
      "retentionHuman": "30d",
      "cleanupPolicy": "delete",
      "producers": [
        "analytics-service"
      ],
      "consumers": [
        "audit-service"
      ],
      "schemaSubjects": [
        "ecom.analytics.v1-analytics.sales.aggregated.v1-value"
      ],
      "dlqTopic": null
    },
    {
      "name": "ecom.notification.dlq.v1",
      "kind": "dlq",
      "purpose": "Poison records from notification-service consumer; raw bytes plus dlq-* headers for operator replay.",
      "key": "original record key",
      "partitions": 3,
      "local": {
        "replicationFactor": 1,
        "minInsyncReplicas": 1
      },
      "productionProposal": {
        "replicationFactor": 3,
        "minInsyncReplicas": 2
      },
      "retentionMs": 604800000,
      "retentionHuman": "7d",
      "cleanupPolicy": "delete",
      "producers": [
        "notification-service"
      ],
      "consumers": [
        "operator-replay"
      ],
      "schemaSubjects": [],
      "dlqTopic": null
    },
    {
      "name": "ecom.audit.dlq.v1",
      "kind": "dlq",
      "purpose": "Poison records from audit-service consumer; raw bytes plus dlq-* headers for operator replay.",
      "key": "original record key",
      "partitions": 3,
      "local": {
        "replicationFactor": 1,
        "minInsyncReplicas": 1
      },
      "productionProposal": {
        "replicationFactor": 3,
        "minInsyncReplicas": 2
      },
      "retentionMs": 1209600000,
      "retentionHuman": "14d",
      "cleanupPolicy": "delete",
      "producers": [
        "audit-service"
      ],
      "consumers": [
        "operator-replay"
      ],
      "schemaSubjects": [],
      "dlqTopic": null
    },
    {
      "name": "ecom.invoices.storage.dlq.v1",
      "kind": "dlq",
      "purpose": "Poison records from invoice storage event consumer; raw bytes plus dlq-* headers for operator replay.",
      "key": "original record key",
      "partitions": 3,
      "local": {
        "replicationFactor": 1,
        "minInsyncReplicas": 1
      },
      "productionProposal": {
        "replicationFactor": 3,
        "minInsyncReplicas": 2
      },
      "retentionMs": 2592000000,
      "retentionHuman": "30d",
      "cleanupPolicy": "delete",
      "producers": [
        "invoice-service"
      ],
      "consumers": [
        "operator-replay"
      ],
      "schemaSubjects": [],
      "dlqTopic": null
    }
  ]
}
````

### File 4 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/config/schema-evolution.json` — NEW (file 4 of 24 for reference 61)

`BACKWARD_TRANSITIVE` policy plus 8 additive-compatible and breaking evolution cases.

````text
{
  "evolutionPolicy": {
    "compatibility": "BACKWARD_TRANSITIVE",
    "ruleSummary": "A new schema version must accept every payload accepted by all previous versions of the same subject. Additive optional fields are compatible; new required fields, removed required fields, narrowed types, changed constants, removed enum values and changed formats are breaking. Breaking changes require a new major topic/version and a dual-publish/consume window.",
    "notExecutedNote": "Evaluated offline against the JSON Schema subset used by this repository; no real Schema Registry call is made by the local lab."
  },
  "cases": [
    {
      "name": "additive_optional_field",
      "description": "Add an optional field without changing required fields or existing property constraints.",
      "expected": "COMPATIBLE"
    },
    {
      "name": "widen_string_to_string_or_null",
      "description": "Allow null in addition to string for an existing optional field.",
      "expected": "COMPATIBLE"
    },
    {
      "name": "add_required_field",
      "description": "Add a new required field so old payloads no longer validate.",
      "expected": "BREAKING"
    },
    {
      "name": "remove_required_field",
      "description": "Remove a previously required field from required list while old data still contains it; with additionalProperties true the old payload validates, so this is only compatible when the field remains optional.",
      "expected": "COMPATIBLE"
    },
    {
      "name": "narrow_type_to_integer",
      "description": "Change a number field to integer while existing data contains fractional values.",
      "expected": "BREAKING"
    },
    {
      "name": "change_const",
      "description": "Change a const value such as producer or eventVersion.",
      "expected": "BREAKING"
    },
    {
      "name": "remove_enum_value",
      "description": "Remove an existing enum value so old payloads become invalid.",
      "expected": "BREAKING"
    },
    {
      "name": "forbid_additional_properties",
      "description": "Switch additionalProperties from true to false while old payloads contain extra fields.",
      "expected": "BREAKING"
    }
  ]
}
````

### File 5 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/config/lab-scenarios.json` — NEW (file 5 of 24 for reference 61)

bounded deterministic inputs for the 10 in-process streaming scenarios.

````text
{
  "scope": "Deterministic local streaming lab scenarios. They run in-process against an in-memory event log and never contact Kafka, Schema Registry or Confluent Cloud.",
  "cloudActions": "NOT EXECUTED",
  "localOnly": true,
  "scenarios": {
    "catalog_integrity": {
      "expectedEventTopics": 8,
      "expectedDlqTopics": 3,
      "expectedSubjects": 21
    },
    "sample_event_validation": {
      "expectedEvents": 21,
      "expectedSchemaFailures": 0
    },
    "schema_evolution": {
      "expectedCompatible": 3,
      "expectedBreaking": 5
    },
    "partition_ordering": {
      "topic": "ecom.orders.v1",
      "partitions": 12,
      "keys": ["ord-1001", "ord-1002", "ord-1003"],
      "eventsPerKey": 5
    },
    "consumer_rebalance": {
      "topic": "ecom.orders.v1",
      "partitions": 12,
      "consumerCounts": [2, 3, 4],
      "recordsPerPartition": 4
    },
    "offset_lag_replay": {
      "partitions": 6,
      "eventsProduced": 600,
      "consumeBatch": 25,
      "consumeCycles": 8,
      "poisonRecords": 2,
      "duplicateDeliveries": 3
    },
    "outbox_relay_retry": {
      "rows": 12,
      "batchSize": 50,
      "maxAttempts": 10,
      "transientFailureRows": 3,
      "crashAfterAckRows": 2,
      "permanentFailureRows": 1
    },
    "compaction_tombstone": {
      "keys": 6,
      "updatesPerKey": 3,
      "tombstoneKeys": 1
    },
    "dlq_replay": {
      "records": 8,
      "poisonIndexes": [2, 5],
      "transientIndexes": [6],
      "replayAfterFix": true
    },
    "cli_plan": {
      "expectedTopicCommands": 11,
      "expectedSubjectCommands": 21
    }
  }
}
````

### File 6 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/config/platform-comparison.json` — NEW (file 6 of 24 for reference 61)

qualitative 9-platform scoring matrix, weights, pros/cons/impact, non-equivalence warnings and decision guide.

````text
{
  "scope": "Qualitative situation-based comparison matrix for reference 61. Scores are teaching judgements on a 1-5 scale for this ecommerce event platform, not vendor benchmarks or price quotes. Verify official documentation and current prices before any paid lab or procurement decision; cloud actions are NOT EXECUTED.",
  "weights": {
    "ordering": 0.20,
    "replay": 0.20,
    "ops": 0.15,
    "delivery": 0.15,
    "portability": 0.15,
    "schema": 0.15
  },
  "platforms": [
    {
      "id": "confluent-cloud",
      "name": "Confluent Cloud",
      "category": "managed-kafka",
      "kafkaApiCompatible": true,
      "scores": {
        "ordering": 5,
        "replay": 5,
        "ops": 5,
        "delivery": 5,
        "portability": 4,
        "schema": 5
      },
      "pros": [
        "Managed Kafka API with partitions, consumer groups, offsets and replay",
        "Integrated Schema Registry, connectors, Flink and ACL/service-account model",
        "Closest managed path to the repository's Apache Kafka contracts"
      ],
      "cons": [
        "Paid managed service; cost scales with cluster type, throughput, storage, networking and connectors",
        "Requires budget, environment approval, credential handling and teardown discipline",
        "Provider-specific features can increase lock-in if used heavily"
      ],
      "impact": "Recommended target for the approval-gated cloud lab 62; local Kafka remains the zero-cloud teaching path.",
      "nonEquivalenceWarning": "Managed tiers differ in feature availability, limits and private networking support; verify the chosen tier before use."
    },
    {
      "id": "apache-kafka",
      "name": "Apache Kafka 4.4.0 (self-managed)",
      "category": "self-managed-kafka",
      "kafkaApiCompatible": true,
      "scores": {
        "ordering": 5,
        "replay": 5,
        "ops": 2,
        "delivery": 5,
        "portability": 5,
        "schema": 3
      },
      "pros": [
        "Exact engine used by the repository local compose (KRaft mode)",
        "No vendor lock-in; full control over topics, replication, retention and ACLs",
        "Partition ordering and long retention replay are first-class"
      ],
      "cons": [
        "Operator owns brokers, controllers, storage, upgrades, monitoring and incident response",
        "Schema Registry, connectors and ACL tooling are separate components",
        "Single-node local compose is not a production replication or HA story"
      ],
      "impact": "Primary local lab engine; production operations would need dedicated SRE capacity or a managed service.",
      "nonEquivalenceWarning": "Local RF=1/min.insync.replicas=1 proves API behavior only, never durability or HA."
    },
    {
      "id": "amazon-msk",
      "name": "Amazon MSK",
      "category": "managed-kafka-aws",
      "kafkaApiCompatible": true,
      "scores": {
        "ordering": 5,
        "replay": 5,
        "ops": 4,
        "delivery": 5,
        "portability": 4,
        "schema": 3
      },
      "pros": [
        "Managed Kafka-compatible API inside AWS with VPC/private connectivity",
        "Works with existing Kafka clients and partition/consumer-group model",
        "IAM/SASL authentication options; broker operations handled by AWS"
      ],
      "cons": [
        "MSK is not Confluent Cloud: Schema Registry, connectors and Flink are separate services",
        "Broker sizing, storage, replication and cost decisions remain significant",
        "AWS-centric identity and networking increase migration friction"
      ],
      "impact": "Viable AWS-native managed Kafka alternative if Confluent Cloud approval is not available, with extra schema/connector integration.",
      "nonEquivalenceWarning": "Do not assume Confluent-specific features, schema registry semantics or CLI commands exist on MSK."
    },
    {
      "id": "amazon-eventbridge",
      "name": "Amazon EventBridge",
      "category": "serverless-event-bus",
      "kafkaApiCompatible": false,
      "scores": {
        "ordering": 1,
        "replay": 2,
        "ops": 5,
        "delivery": 4,
        "portability": 2,
        "schema": 4
      },
      "pros": [
        "Serverless event bus with content-based rules and many AWS targets",
        "Schema discovery/registry features and low operational overhead",
        "Good fit for reactive AWS integration and fan-out to Lambda/SQS"
      ],
      "cons": [
        "No Kafka partition/key ordering contract; ordering is best effort",
        "No Kafka consumer groups, offsets or long consumer-driven replay",
        "Payload/event pattern semantics and AWS lock-in differ from Kafka"
      ],
      "impact": "Use for AWS-native glue or supplementary notifications only; not a drop-in replacement for ecom event topics.",
      "nonEquivalenceWarning": "EventBridge archives/replay exist but are not Kafka offset replay; do not promise the same audit guarantees."
    },
    {
      "id": "aws-sqs-sns",
      "name": "Amazon SQS + SNS",
      "category": "queue-topic",
      "kafkaApiCompatible": false,
      "scores": {
        "ordering": 2,
        "replay": 1,
        "ops": 5,
        "delivery": 4,
        "portability": 2,
        "schema": 2
      },
      "pros": [
        "Simple fully managed queues and pub/sub fan-out",
        "FIFO variants provide ordering and deduplication within limits",
        "Mature dead-letter queue and visibility-timeout patterns"
      ],
      "cons": [
        "No partitioned log or consumer-group offset replay like Kafka",
        "Retention is short compared with Kafka topic retention and audit replay",
        "SNS/SQS subscription fan-out is not a Kafka topic contract"
      ],
      "impact": "Good for work queues and simple fan-out; unsuitable for the repository's Kafka event log and replay model.",
      "nonEquivalenceWarning": "FIFO ordering is per message group and throughput-limited; standard queues provide at-least-once without ordering."
    },
    {
      "id": "amazon-kinesis",
      "name": "Amazon Kinesis Data Streams",
      "category": "managed-stream",
      "kafkaApiCompatible": false,
      "scores": {
        "ordering": 4,
        "replay": 4,
        "ops": 4,
        "delivery": 4,
        "portability": 2,
        "schema": 2
      },
      "pros": [
        "Managed shard-based streams with per-shard ordering and replay by sequence number",
        "Configurable retention up to extended limits and on-demand/provisioned modes",
        "Integrates with AWS analytics and Lambda consumers"
      ],
      "cons": [
        "Shards and KCL differ from Kafka partitions and consumer groups",
        "No Kafka protocol, no Schema Registry; AWS lock-in is high",
        "Resharding and throughput planning differ from Kafka topic operations"
      ],
      "impact": "Reasonable AWS-only streaming alternative, but clients, contracts and schema workflow would need redesign.",
      "nonEquivalenceWarning": "Kinesis shards are not Kafka partitions; sequence numbers and checkpoints are not Kafka offsets."
    },
    {
      "id": "azure-event-hubs",
      "name": "Azure Event Hubs",
      "category": "managed-stream",
      "kafkaApiCompatible": true,
      "scores": {
        "ordering": 4,
        "replay": 4,
        "ops": 4,
        "delivery": 4,
        "portability": 3,
        "schema": 3
      },
      "pros": [
        "Managed partitioned event stream with a Kafka-compatible surface",
        "Partitions, consumer groups, checkpoints and capture",
        "Broad Azure integration and Kafka client compatibility for many workloads"
      ],
      "cons": [
        "Kafka compatibility is a subset; some Kafka configs, ACLs and features differ",
        "Schema Registry is not the same as Confluent Schema Registry",
        "Azure-centric identity, networking and pricing"
      ],
      "impact": "Portable option for Azure deployments, but protocol-compatible is not feature-equivalent.",
      "nonEquivalenceWarning": "Validate client version, Kafka config support, ACL model, payload limits and retention against official docs."
    },
    {
      "id": "azure-service-bus",
      "name": "Azure Service Bus",
      "category": "broker",
      "kafkaApiCompatible": false,
      "scores": {
        "ordering": 3,
        "replay": 2,
        "ops": 4,
        "delivery": 5,
        "portability": 2,
        "schema": 2
      },
      "pros": [
        "Rich enterprise messaging: queues/topics/subscriptions, sessions, transactions, deduplication",
        "Dead-lettering and scheduled messages are built in",
        "Strong fit for command/work-queue messaging"
      ],
      "cons": [
        "Not a partitioned Kafka log; no Kafka consumer-group offsets or broad replay",
        "Ordering requires sessions and is per session/queue semantics",
        "Azure lock-in and message-size/throughput model differ"
      ],
      "impact": "Good for transactional work queues and commands; not a substitute for Kafka event topics with replay.",
      "nonEquivalenceWarning": "Session ordering and DLQ semantics are not Kafka partition/offset semantics."
    },
    {
      "id": "gcp-pubsub",
      "name": "Google Cloud Pub/Sub",
      "category": "managed-messaging",
      "kafkaApiCompatible": false,
      "scores": {
        "ordering": 3,
        "replay": 4,
        "ops": 5,
        "delivery": 4,
        "portability": 2,
        "schema": 3
      },
      "pros": [
        "Global serverless pub/sub with subscriptions, ack deadlines and seek/replay",
        "Optional ordering keys and exactly-once delivery in pull subscriptions",
        "Managed operations and schema support"
      ],
      "cons": [
        "No Kafka partitions/consumer groups/offsets; concepts map imperfectly",
        "Subscription backlog and retention are not Kafka retention semantics",
        "GCP identity, networking and lock-in"
      ],
      "impact": "Strong GCP-native option; event contracts and consumer code would need adaptation rather than a broker swap.",
      "nonEquivalenceWarning": "Pub/Sub subscriptions, ack deadlines and seek are not Kafka consumer-group offsets or topic retention."
    }
  ],
  "nonEquivalenceWarnings": [
    "No platform is feature-equivalent to another; migration requires contract review, dual-publish/consume windows and consumer testing.",
    "Kafka-compatible APIs (Event Hubs, managed Kafka) still differ in ACLs, limits, tier features and operational controls; verify officially.",
    "Ordering is per key/partition/session/group depending on platform; do not claim global ordering.",
    "Delivery is at-least-once in this repository's design; consumers must stay idempotent by eventId regardless of platform.",
    "Schema Registry compatibility policy and subject naming are Confluent concepts and do not port automatically.",
    "No price, SLA, throughput or exam-pass guarantee is made; verify official documentation, prices and exam guides."
  ],
  "decisionGuide": [
    {
      "situation": "Teaching and local contract validation",
      "choice": "Apache Kafka 4.4.0 local compose plus offline compatibility lab",
      "why": "Matches repository engine and contracts without cloud cost or credentials."
    },
    {
      "situation": "Approved managed Kafka lab on AWS/GCP/Azure with full Confluent feature set",
      "choice": "Confluent Cloud (reference 62 after approval)",
      "why": "Closest managed match to Kafka API, Schema Registry, ACLs and connector/Flink ecosystem."
    },
    {
      "situation": "AWS-only managed Kafka required without Confluent Cloud",
      "choice": "Amazon MSK plus separate schema/connector tooling",
      "why": "Kafka API inside AWS VPC; accept additional integration and operational decisions."
    },
    {
      "situation": "AWS-native notification fan-out or glue",
      "choice": "EventBridge or SNS/SQS",
      "why": "Low-ops AWS integration; do not claim Kafka offset replay or partitioned log semantics."
    },
    {
      "situation": "Work queue or command messaging with rich broker features",
      "choice": "Azure Service Bus or SQS",
      "why": "Queue/session/DLQ strengths; not a partitioned event log for audit replay."
    },
    {
      "situation": "GCP-native event ingestion and fan-out",
      "choice": "Google Cloud Pub/Sub",
      "why": "Serverless global messaging; adapt consumers to subscriptions/ack semantics."
    }
  ]
}
````

### File 7 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/config/checklist.json` — NEW (file 7 of 24 for reference 61)

16 checklist items (`S61-01`–`S61-16`) across 10 areas pairing local evidence with `NOT EXECUTED` cloud proof.

````text
{
  "scope": "Reference 61 hands-on streaming checklist. Local simulator/static items are executed by this package; the real local loopback Docker Kafka 4.4.0 + Schema Registry 8.4.1 drill was executed separately on 2026-12-20 and torn down; cloud broker/Confluent items are NOT EXECUTED.",
  "cloudActions": "NOT EXECUTED",
  "areas": [
    {
      "area": "Topic catalog",
      "items": [
        {
          "id": "S61-01",
          "check": "Every ecom.* topic and DLQ is cataloged with partitions, retention, cleanup policy, key and owners",
          "localEvidence": "topic-catalog.json derived from AsyncAPI channels, subjects.json and service defaults; catalog integrity scenario",
          "cloudEvidence": "Approved broker topic describe output (NOT EXECUTED)"
        },
        {
          "id": "S61-02",
          "check": "Compaction decision is explicit per topic",
          "localEvidence": "All event topics use delete; synthetic lab.compacted.v1 demonstrates compaction/tombstones only in simulator",
          "cloudEvidence": "Approved cluster cleanup.policy verification (NOT EXECUTED)"
        }
      ]
    },
    {
      "area": "Schema Registry and evolution",
      "items": [
        {
          "id": "S61-03",
          "check": "Every event type has a JSON Schema subject with BACKWARD_TRANSITIVE compatibility",
          "localEvidence": "21 subjects validated offline; sample events validate against repo schemas; separate local loopback Schema Registry 8.4.1 drill registered all 21 subjects with BACKWARD_TRANSITIVE (2026-12-20, torn down)",
          "cloudEvidence": "Real Schema Registry subject/version listing (NOT EXECUTED)"
        },
        {
          "id": "S61-04",
          "check": "Breaking schema changes are rejected and require a new major topic/version",
          "localEvidence": "schema_evolution scenario: additive compatible, required/type/const/enum/additionalProperties breaking; local loopback registry probe accepted additive change and rejected breaking change HTTP 409 (torn down)",
          "cloudEvidence": "Registry 409/422 compatibility rejection evidence (NOT EXECUTED)"
        }
      ]
    },
    {
      "area": "Events and envelopes",
      "items": [
        {
          "id": "S61-05",
          "check": "Envelope carries eventId, eventType, eventVersion, occurredAt, producer, aggregateId, correlationId and schemaSubject",
          "localEvidence": "21 reconstructed sample events from service factories validated against schemas",
          "cloudEvidence": "Captured broker messages with headers (NOT EXECUTED)"
        },
        {
          "id": "S61-06",
          "check": "No raw email, phone, card data or document bytes in event payloads",
          "localEvidence": "Schema audit forbids those required fields; storage topic carries metadata only",
          "cloudEvidence": "Redacted message inspection in approved lab (NOT EXECUTED)"
        }
      ]
    },
    {
      "area": "Partitions, keys and ordering",
      "items": [
        {
          "id": "S61-07",
          "check": "Records are keyed by aggregateId and ordered only per partition key",
          "localEvidence": "murmur2-compatible partition simulation proves same-key same-partition and per-key order; separate local loopback drill produced/consumed ecom.orders.v1 with headers and observed same-key ordering (torn down)",
          "cloudEvidence": "Broker key/partition/offset inspection (NOT EXECUTED)"
        },
        {
          "id": "S61-08",
          "check": "Partition count and consumer count are planned with headroom",
          "localEvidence": "Topic catalog proposal plus consumer group rebalance simulation for 2/3/4 consumers on 12 partitions",
          "cloudEvidence": "Approved load/lag observation (NOT EXECUTED)"
        }
      ]
    },
    {
      "area": "Consumer groups, offsets, lag and replay",
      "items": [
        {
          "id": "S61-09",
          "check": "Consumers use manual commit, seek on transient failure and idempotent ingestion by eventId",
          "localEvidence": "Repository source review of notification/audit consumers and ingestion dedupe",
          "cloudEvidence": "Approved consumer-group describe and replay drill (NOT EXECUTED)"
        },
        {
          "id": "S61-10",
          "check": "Offsets/lag/replay calculations match consumer batch size",
          "localEvidence": "600-event simulator plus separate local loopback consumer-group describe showing committed offsets/lag 0 and --reset-offsets --dry-run only (group deleted, torn down)",
          "cloudEvidence": "Real kafka-consumer-groups lag/reset evidence (NOT EXECUTED)"
        },
        {
          "id": "S61-11",
          "check": "DLQ handoff copies headers and records dlq-error/source metadata; replay is operator-gated",
          "localEvidence": "DLQ simulation and repository source review; analytics parser DLQ gap recorded",
          "cloudEvidence": "Approved DLQ produce/inspect/replay evidence (NOT EXECUTED)"
        }
      ]
    },
    {
      "area": "Outbox relay and delivery semantics",
      "items": [
        {
          "id": "S61-12",
          "check": "Transactional outbox, synchronous ack-gated publish and at-least-once duplicate handling",
          "localEvidence": "Outbox relay retry/crash-after-ack simulation plus relay source review; duplicates deduped by eventId",
          "cloudEvidence": "Approved broker acknowledgement and duplicate injection (NOT EXECUTED)"
        }
      ]
    },
    {
      "area": "ACLs, identities and security",
      "items": [
        {
          "id": "S61-13",
          "check": "Per-service least-privilege topic/group ACLs and secret handling are planned",
          "localEvidence": "CLI plan includes ACL command templates with principal placeholders only; no credentials stored",
          "cloudEvidence": "Approved service-account/ACL listing and secret-manager evidence (NOT EXECUTED)"
        }
      ]
    },
    {
      "area": "CLI and Console operations",
      "items": [
        {
          "id": "S61-14",
          "check": "Topic/schema/produce/consume/group/ACL commands and Console navigation are documented",
          "localEvidence": "CLI plan generator and README navigation; no cloud command executed; local loopback topic/produce/consume/group commands executed with kafka:29092 bootstrap and torn down; Console not exercised",
          "cloudEvidence": "Redacted terminal/Console output (NOT EXECUTED)"
        }
      ]
    },
    {
      "area": "Comparison and migration",
      "items": [
        {
          "id": "S61-15",
          "check": "Situation-based comparison with pros/cons/impact and non-equivalence warnings",
          "localEvidence": "platform-comparison.json scored qualitatively; nine platforms with warnings and decision guide",
          "cloudEvidence": "Official pricing/limit verification before paid decision (NOT EXECUTED)"
        }
      ]
    },
    {
      "area": "Teardown and honesty",
      "items": [
        {
          "id": "S61-16",
          "check": "Local processes/containers and any approved cloud resources are torn down; claims are evidence-backed",
          "localEvidence": "VERIFIED_SCAN_AND_VERIFIER: no cloud action; local loopback compose torn down with no container/network/port residue; no state/secrets/caches",
          "cloudEvidence": "Approved teardown/residual/cost review (NOT EXECUTED)"
        }
      ]
    }
  ]
}
````

### File 8 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/fixtures/sample_events.json` — NEW (file 8 of 24 for reference 61)

21 reconstructed sample events with matching topic, subject, key, headers, envelope and payload.

````text
{
  "scope": "Reconstructed deterministic sample events matching the repository service outbox factories and the committed JSON Schema contracts. These are not captured runtime records and no broker or Schema Registry was contacted.",
  "generatedFor": "reference-61-local-streaming-lab",
  "events": [
    {
      "eventType": "catalog.product.created.v1",
      "topic": "ecom.catalog.v1",
      "subject": "ecom.catalog.v1-catalog.product.created.v1-value",
      "key": "prod_1001",
      "headers": {
        "eventId": "11111111-1111-4111-8111-111111111101",
        "eventType": "catalog.product.created.v1",
        "correlationId": "corr-catalog-1001",
        "schemaSubject": "ecom.catalog.v1-catalog.product.created.v1-value",
        "traceparent": "00-11111111111111111111111111111101-1111111111111101-01"
      },
      "envelope": {
        "eventId": "11111111-1111-4111-8111-111111111101",
        "eventType": "catalog.product.created.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:00:01Z",
        "producer": "catalog-service",
        "aggregateType": "Product",
        "aggregateId": "prod_1001",
        "correlationId": "corr-catalog-1001",
        "causationId": null,
        "traceparent": "00-11111111111111111111111111111101-1111111111111101-01",
        "schemaSubject": "ecom.catalog.v1-catalog.product.created.v1-value",
        "payload": {
          "productId": "prod_1001",
          "sku": "SKU-KEYBOARD-01",
          "title": "Mechanical Keyboard",
          "price": {
            "amountMinor": 12999,
            "currency": "USD"
          },
          "currency": "USD",
          "category": "peripherals",
          "status": "ACTIVE",
          "version": 1
        }
      }
    },
    {
      "eventType": "catalog.product.updated.v1",
      "topic": "ecom.catalog.v1",
      "subject": "ecom.catalog.v1-catalog.product.updated.v1-value",
      "key": "prod_1001",
      "headers": {
        "eventId": "11111111-1111-4111-8111-111111111102",
        "eventType": "catalog.product.updated.v1",
        "correlationId": "corr-catalog-1002",
        "schemaSubject": "ecom.catalog.v1-catalog.product.updated.v1-value",
        "traceparent": "00-11111111111111111111111111111102-1111111111111102-01"
      },
      "envelope": {
        "eventId": "11111111-1111-4111-8111-111111111102",
        "eventType": "catalog.product.updated.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:00:02Z",
        "producer": "catalog-service",
        "aggregateType": "Product",
        "aggregateId": "prod_1001",
        "correlationId": "corr-catalog-1002",
        "causationId": null,
        "traceparent": "00-11111111111111111111111111111102-1111111111111102-01",
        "schemaSubject": "ecom.catalog.v1-catalog.product.updated.v1-value",
        "payload": {
          "productId": "prod_1001",
          "changedFields": ["title", "price"],
          "version": 2,
          "status": "ACTIVE"
        }
      }
    },
    {
      "eventType": "catalog.product.archived.v1",
      "topic": "ecom.catalog.v1",
      "subject": "ecom.catalog.v1-catalog.product.archived.v1-value",
      "key": "prod_1002",
      "headers": {
        "eventId": "11111111-1111-4111-8111-111111111103",
        "eventType": "catalog.product.archived.v1",
        "correlationId": "corr-catalog-1003",
        "schemaSubject": "ecom.catalog.v1-catalog.product.archived.v1-value",
        "traceparent": "00-11111111111111111111111111111103-1111111111111103-01"
      },
      "envelope": {
        "eventId": "11111111-1111-4111-8111-111111111103",
        "eventType": "catalog.product.archived.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:00:03Z",
        "producer": "catalog-service",
        "aggregateType": "Product",
        "aggregateId": "prod_1002",
        "correlationId": "corr-catalog-1003",
        "causationId": null,
        "traceparent": "00-11111111111111111111111111111103-1111111111111103-01",
        "schemaSubject": "ecom.catalog.v1-catalog.product.archived.v1-value",
        "payload": {
          "productId": "prod_1002",
          "reason": "DISCONTINUED",
          "version": 3
        }
      }
    },
    {
      "eventType": "inventory.stock.reserved.v1",
      "topic": "ecom.inventory.v1",
      "subject": "ecom.inventory.v1-inventory.stock.reserved.v1-value",
      "key": "resv_2001",
      "headers": {
        "eventId": "22222222-2222-4222-8222-222222222201",
        "eventType": "inventory.stock.reserved.v1",
        "correlationId": "corr-inventory-2001",
        "schemaSubject": "ecom.inventory.v1-inventory.stock.reserved.v1-value",
        "traceparent": "00-22222222222222222222222222222201-2222222222222201-01"
      },
      "envelope": {
        "eventId": "22222222-2222-4222-8222-222222222201",
        "eventType": "inventory.stock.reserved.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:01:01Z",
        "producer": "inventory-service",
        "aggregateType": "Inventory",
        "aggregateId": "resv_2001",
        "correlationId": "corr-inventory-2001",
        "causationId": null,
        "traceparent": "00-22222222222222222222222222222201-2222222222222201-01",
        "schemaSubject": "ecom.inventory.v1-inventory.stock.reserved.v1-value",
        "payload": {
          "reservationId": "resv_2001",
          "orderId": "ord_3001",
          "sku": "SKU-KEYBOARD-01",
          "quantity": 2,
          "status": "RESERVED"
        }
      }
    },
    {
      "eventType": "inventory.stock.released.v1",
      "topic": "ecom.inventory.v1",
      "subject": "ecom.inventory.v1-inventory.stock.released.v1-value",
      "key": "resv_2002",
      "headers": {
        "eventId": "22222222-2222-4222-8222-222222222202",
        "eventType": "inventory.stock.released.v1",
        "correlationId": "corr-inventory-2002",
        "schemaSubject": "ecom.inventory.v1-inventory.stock.released.v1-value",
        "traceparent": "00-22222222222222222222222222222202-2222222222222202-01"
      },
      "envelope": {
        "eventId": "22222222-2222-4222-8222-222222222202",
        "eventType": "inventory.stock.released.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:01:02Z",
        "producer": "inventory-service",
        "aggregateType": "Inventory",
        "aggregateId": "resv_2002",
        "correlationId": "corr-inventory-2002",
        "causationId": null,
        "traceparent": "00-22222222222222222222222222222202-2222222222222202-01",
        "schemaSubject": "ecom.inventory.v1-inventory.stock.released.v1-value",
        "payload": {
          "reservationId": "resv_2002",
          "orderId": "ord_3002",
          "sku": "SKU-MOUSE-02",
          "quantity": 1,
          "reason": "PAYMENT_FAILED"
        }
      }
    },
    {
      "eventType": "inventory.stock.adjusted.v1",
      "topic": "ecom.inventory.v1",
      "subject": "ecom.inventory.v1-inventory.stock.adjusted.v1-value",
      "key": "SKU-KEYBOARD-01",
      "headers": {
        "eventId": "22222222-2222-4222-8222-222222222203",
        "eventType": "inventory.stock.adjusted.v1",
        "correlationId": "corr-inventory-2003",
        "schemaSubject": "ecom.inventory.v1-inventory.stock.adjusted.v1-value",
        "traceparent": "00-22222222222222222222222222222203-2222222222222203-01"
      },
      "envelope": {
        "eventId": "22222222-2222-4222-8222-222222222203",
        "eventType": "inventory.stock.adjusted.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:01:03Z",
        "producer": "inventory-service",
        "aggregateType": "Inventory",
        "aggregateId": "SKU-KEYBOARD-01",
        "correlationId": "corr-inventory-2003",
        "causationId": null,
        "traceparent": "00-22222222222222222222222222222203-2222222222222203-01",
        "schemaSubject": "ecom.inventory.v1-inventory.stock.adjusted.v1-value",
        "payload": {
          "sku": "SKU-KEYBOARD-01",
          "delta": 25,
          "reason": "RESTOCK",
          "actorRef": "operator_42",
          "onHandQuantity": 125,
          "reservedQuantity": 2,
          "availableQuantity": 123
        }
      }
    },
    {
      "eventType": "orders.order.placed.v1",
      "topic": "ecom.orders.v1",
      "subject": "ecom.orders.v1-orders.order.placed.v1-value",
      "key": "ord_3001",
      "headers": {
        "eventId": "33333333-3333-4333-8333-333333333301",
        "eventType": "orders.order.placed.v1",
        "correlationId": "corr-order-3001",
        "schemaSubject": "ecom.orders.v1-orders.order.placed.v1-value",
        "traceparent": "00-33333333333333333333333333333301-3333333333333301-01"
      },
      "envelope": {
        "eventId": "33333333-3333-4333-8333-333333333301",
        "eventType": "orders.order.placed.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:02:01Z",
        "producer": "order-service",
        "aggregateType": "Order",
        "aggregateId": "ord_3001",
        "correlationId": "corr-order-3001",
        "causationId": null,
        "traceparent": "00-33333333333333333333333333333301-3333333333333301-01",
        "schemaSubject": "ecom.orders.v1-orders.order.placed.v1-value",
        "payload": {
          "orderId": "ord_3001",
          "customerRef": "cust_9001",
          "status": "PLACED",
          "lines": [
            {
              "sku": "SKU-KEYBOARD-01",
              "quantity": 2,
              "unitPriceMinor": 12999,
              "lineTotalMinor": 25998
            }
          ],
          "total": {
            "amountMinor": 25998,
            "currency": "USD"
          },
          "currency": "USD",
          "placedAt": "2026-12-20T10:02:01Z"
        }
      }
    },
    {
      "eventType": "orders.order.confirmed.v1",
      "topic": "ecom.orders.v1",
      "subject": "ecom.orders.v1-orders.order.confirmed.v1-value",
      "key": "ord_3001",
      "headers": {
        "eventId": "33333333-3333-4333-8333-333333333302",
        "eventType": "orders.order.confirmed.v1",
        "correlationId": "corr-order-3001",
        "schemaSubject": "ecom.orders.v1-orders.order.confirmed.v1-value",
        "traceparent": "00-33333333333333333333333333333302-3333333333333302-01"
      },
      "envelope": {
        "eventId": "33333333-3333-4333-8333-333333333302",
        "eventType": "orders.order.confirmed.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:02:02Z",
        "producer": "order-service",
        "aggregateType": "Order",
        "aggregateId": "ord_3001",
        "correlationId": "corr-order-3001",
        "causationId": null,
        "traceparent": "00-33333333333333333333333333333302-3333333333333302-01",
        "schemaSubject": "ecom.orders.v1-orders.order.confirmed.v1-value",
        "payload": {
          "orderId": "ord_3001",
          "paymentId": "pay_4001",
          "customerRef": "cust_9001",
          "status": "CONFIRMED",
          "confirmedAt": "2026-12-20T10:02:02Z"
        }
      }
    },
    {
      "eventType": "orders.order.cancelled.v1",
      "topic": "ecom.orders.v1",
      "subject": "ecom.orders.v1-orders.order.cancelled.v1-value",
      "key": "ord_3002",
      "headers": {
        "eventId": "33333333-3333-4333-8333-333333333303",
        "eventType": "orders.order.cancelled.v1",
        "correlationId": "corr-order-3002",
        "schemaSubject": "ecom.orders.v1-orders.order.cancelled.v1-value",
        "traceparent": "00-33333333333333333333333333333303-3333333333333303-01"
      },
      "envelope": {
        "eventId": "33333333-3333-4333-8333-333333333303",
        "eventType": "orders.order.cancelled.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:02:03Z",
        "producer": "order-service",
        "aggregateType": "Order",
        "aggregateId": "ord_3002",
        "correlationId": "corr-order-3002",
        "causationId": null,
        "traceparent": "00-33333333333333333333333333333303-3333333333333303-01",
        "schemaSubject": "ecom.orders.v1-orders.order.cancelled.v1-value",
        "payload": {
          "orderId": "ord_3002",
          "customerRef": "cust_9002",
          "status": "CANCELLED",
          "reason": "CUSTOMER_REQUEST",
          "cancelledAt": "2026-12-20T10:02:03Z"
        }
      }
    },
    {
      "eventType": "orders.order.failed.v1",
      "topic": "ecom.orders.v1",
      "subject": "ecom.orders.v1-orders.order.failed.v1-value",
      "key": "ord_3003",
      "headers": {
        "eventId": "33333333-3333-4333-8333-333333333304",
        "eventType": "orders.order.failed.v1",
        "correlationId": "corr-order-3003",
        "schemaSubject": "ecom.orders.v1-orders.order.failed.v1-value",
        "traceparent": "00-33333333333333333333333333333304-3333333333333304-01"
      },
      "envelope": {
        "eventId": "33333333-3333-4333-8333-333333333304",
        "eventType": "orders.order.failed.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:02:04Z",
        "producer": "order-service",
        "aggregateType": "Order",
        "aggregateId": "ord_3003",
        "correlationId": "corr-order-3003",
        "causationId": null,
        "traceparent": "00-33333333333333333333333333333304-3333333333333304-01",
        "schemaSubject": "ecom.orders.v1-orders.order.failed.v1-value",
        "payload": {
          "orderId": "ord_3003",
          "customerRef": "cust_9003",
          "status": "FAILED",
          "reasonCode": "INSUFFICIENT_STOCK",
          "failedStep": "INVENTORY_RESERVE",
          "failedAt": "2026-12-20T10:02:04Z"
        }
      }
    },
    {
      "eventType": "payments.payment.authorized.v1",
      "topic": "ecom.payments.v1",
      "subject": "ecom.payments.v1-payments.payment.authorized.v1-value",
      "key": "pay_4001",
      "headers": {
        "eventId": "44444444-4444-4444-8444-444444444401",
        "eventType": "payments.payment.authorized.v1",
        "correlationId": "corr-pay-4001",
        "schemaSubject": "ecom.payments.v1-payments.payment.authorized.v1-value",
        "traceparent": "00-44444444444444444444444444444401-4444444444444401-01"
      },
      "envelope": {
        "eventId": "44444444-4444-4444-8444-444444444401",
        "eventType": "payments.payment.authorized.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:03:01Z",
        "producer": "payment-service",
        "aggregateType": "Payment",
        "aggregateId": "pay_4001",
        "correlationId": "corr-pay-4001",
        "causationId": null,
        "traceparent": "00-44444444444444444444444444444401-4444444444444401-01",
        "schemaSubject": "ecom.payments.v1-payments.payment.authorized.v1-value",
        "payload": {
          "paymentId": "pay_4001",
          "orderId": "ord_3001",
          "status": "AUTHORIZED",
          "amount": {
            "amountMinor": 25998,
            "currency": "USD"
          },
          "currency": "USD",
          "provider": "SYNTHETIC_PAY",
          "providerReference": "prov_ref_4001",
          "authorizedAt": "2026-12-20T10:03:01Z"
        }
      }
    },
    {
      "eventType": "payments.payment.captured.v1",
      "topic": "ecom.payments.v1",
      "subject": "ecom.payments.v1-payments.payment.captured.v1-value",
      "key": "pay_4001",
      "headers": {
        "eventId": "44444444-4444-4444-8444-444444444402",
        "eventType": "payments.payment.captured.v1",
        "correlationId": "corr-pay-4001",
        "schemaSubject": "ecom.payments.v1-payments.payment.captured.v1-value",
        "traceparent": "00-44444444444444444444444444444402-4444444444444402-01"
      },
      "envelope": {
        "eventId": "44444444-4444-4444-8444-444444444402",
        "eventType": "payments.payment.captured.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:03:02Z",
        "producer": "payment-service",
        "aggregateType": "Payment",
        "aggregateId": "pay_4001",
        "correlationId": "corr-pay-4001",
        "causationId": null,
        "traceparent": "00-44444444444444444444444444444402-4444444444444402-01",
        "schemaSubject": "ecom.payments.v1-payments.payment.captured.v1-value",
        "payload": {
          "paymentId": "pay_4001",
          "orderId": "ord_3001",
          "status": "CAPTURED",
          "amount": {
            "amountMinor": 25998,
            "currency": "USD"
          },
          "currency": "USD",
          "provider": "SYNTHETIC_PAY",
          "providerReference": "prov_ref_4001",
          "capturedAt": "2026-12-20T10:03:02Z"
        }
      }
    },
    {
      "eventType": "payments.payment.failed.v1",
      "topic": "ecom.payments.v1",
      "subject": "ecom.payments.v1-payments.payment.failed.v1-value",
      "key": "pay_4002",
      "headers": {
        "eventId": "44444444-4444-4444-8444-444444444403",
        "eventType": "payments.payment.failed.v1",
        "correlationId": "corr-pay-4002",
        "schemaSubject": "ecom.payments.v1-payments.payment.failed.v1-value",
        "traceparent": "00-44444444444444444444444444444403-4444444444444403-01"
      },
      "envelope": {
        "eventId": "44444444-4444-4444-8444-444444444403",
        "eventType": "payments.payment.failed.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:03:03Z",
        "producer": "payment-service",
        "aggregateType": "Payment",
        "aggregateId": "pay_4002",
        "correlationId": "corr-pay-4002",
        "causationId": null,
        "traceparent": "00-44444444444444444444444444444403-4444444444444403-01",
        "schemaSubject": "ecom.payments.v1-payments.payment.failed.v1-value",
        "payload": {
          "paymentId": "pay_4002",
          "orderId": "ord_3002",
          "status": "FAILED",
          "amount": {
            "amountMinor": 4999,
            "currency": "USD"
          },
          "currency": "USD",
          "provider": "SYNTHETIC_PAY",
          "reasonCode": "PROVIDER_DECLINED",
          "failedAt": "2026-12-20T10:03:03Z"
        }
      }
    },
    {
      "eventType": "payments.payment.refunded.v1",
      "topic": "ecom.payments.v1",
      "subject": "ecom.payments.v1-payments.payment.refunded.v1-value",
      "key": "pay_4001",
      "headers": {
        "eventId": "44444444-4444-4444-8444-444444444404",
        "eventType": "payments.payment.refunded.v1",
        "correlationId": "corr-pay-4001",
        "schemaSubject": "ecom.payments.v1-payments.payment.refunded.v1-value",
        "traceparent": "00-44444444444444444444444444444404-4444444444444404-01"
      },
      "envelope": {
        "eventId": "44444444-4444-4444-8444-444444444404",
        "eventType": "payments.payment.refunded.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:03:04Z",
        "producer": "payment-service",
        "aggregateType": "Payment",
        "aggregateId": "pay_4001",
        "correlationId": "corr-pay-4001",
        "causationId": null,
        "traceparent": "00-44444444444444444444444444444404-4444444444444404-01",
        "schemaSubject": "ecom.payments.v1-payments.payment.refunded.v1-value",
        "payload": {
          "paymentId": "pay_4001",
          "orderId": "ord_3001",
          "status": "REFUNDED",
          "amount": {
            "amountMinor": 25998,
            "currency": "USD"
          },
          "currency": "USD",
          "provider": "SYNTHETIC_PAY",
          "refundId": "ref_4001",
          "refundAmountMinor": 25998,
          "reason": "RETURNED_ITEM",
          "refundedAt": "2026-12-20T10:03:04Z"
        }
      }
    },
    {
      "eventType": "invoices.invoice.upload_requested.v1",
      "topic": "ecom.invoices.v1",
      "subject": "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value",
      "key": "inv_5001",
      "headers": {
        "eventId": "55555555-5555-4555-8555-555555555501",
        "eventType": "invoices.invoice.upload_requested.v1",
        "correlationId": "corr-invoice-5001",
        "schemaSubject": "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value",
        "traceparent": "00-55555555555555555555555555555501-5555555555555501-01"
      },
      "envelope": {
        "eventId": "55555555-5555-4555-8555-555555555501",
        "eventType": "invoices.invoice.upload_requested.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:04:01Z",
        "producer": "invoice-service",
        "aggregateType": "Invoice",
        "aggregateId": "inv_5001",
        "correlationId": "corr-invoice-5001",
        "causationId": null,
        "traceparent": "00-55555555555555555555555555555501-5555555555555501-01",
        "schemaSubject": "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value",
        "payload": {
          "invoiceId": "inv_5001",
          "orderId": "ord_3001",
          "objectKey": "invoices/inv_5001/upload.pdf",
          "expiresAt": "2026-12-20T10:14:01Z",
          "contentType": "application/pdf",
          "sizeBytes": 48213
        }
      }
    },
    {
      "eventType": "invoices.invoice.processed.v1",
      "topic": "ecom.invoices.v1",
      "subject": "ecom.invoices.v1-invoices.invoice.processed.v1-value",
      "key": "inv_5001",
      "headers": {
        "eventId": "55555555-5555-4555-8555-555555555502",
        "eventType": "invoices.invoice.processed.v1",
        "correlationId": "corr-invoice-5001",
        "schemaSubject": "ecom.invoices.v1-invoices.invoice.processed.v1-value",
        "traceparent": "00-55555555555555555555555555555502-5555555555555502-01"
      },
      "envelope": {
        "eventId": "55555555-5555-4555-8555-555555555502",
        "eventType": "invoices.invoice.processed.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:04:02Z",
        "producer": "invoice-service",
        "aggregateType": "Invoice",
        "aggregateId": "inv_5001",
        "correlationId": "corr-invoice-5001",
        "causationId": null,
        "traceparent": "00-55555555555555555555555555555502-5555555555555502-01",
        "schemaSubject": "ecom.invoices.v1-invoices.invoice.processed.v1-value",
        "payload": {
          "invoiceId": "inv_5001",
          "orderId": "ord_3001",
          "documentId": "doc_5001",
          "objectKey": "invoices/inv_5001/upload.pdf",
          "status": "PROCESSED",
          "contentType": "application/pdf",
          "sizeBytes": 48213,
          "processedAt": "2026-12-20T10:04:02Z"
        }
      }
    },
    {
      "eventType": "invoices.invoice.failed.v1",
      "topic": "ecom.invoices.v1",
      "subject": "ecom.invoices.v1-invoices.invoice.failed.v1-value",
      "key": "inv_5002",
      "headers": {
        "eventId": "55555555-5555-4555-8555-555555555503",
        "eventType": "invoices.invoice.failed.v1",
        "correlationId": "corr-invoice-5002",
        "schemaSubject": "ecom.invoices.v1-invoices.invoice.failed.v1-value",
        "traceparent": "00-55555555555555555555555555555503-5555555555555503-01"
      },
      "envelope": {
        "eventId": "55555555-5555-4555-8555-555555555503",
        "eventType": "invoices.invoice.failed.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:04:03Z",
        "producer": "invoice-service",
        "aggregateType": "Invoice",
        "aggregateId": "inv_5002",
        "correlationId": "corr-invoice-5002",
        "causationId": null,
        "traceparent": "00-55555555555555555555555555555503-5555555555555503-01",
        "schemaSubject": "ecom.invoices.v1-invoices.invoice.failed.v1-value",
        "payload": {
          "invoiceId": "inv_5002",
          "orderId": "ord_3002",
          "reasonCode": "TEMPLATE_RENDER_ERROR",
          "quarantineReference": "quarantine/inv_5002/upload.pdf",
          "failedAt": "2026-12-20T10:04:03Z"
        }
      }
    },
    {
      "eventType": "invoices.storage.object_uploaded.v1",
      "topic": "ecom.invoices.storage.v1",
      "subject": "ecom.invoices.storage.v1-invoices.storage.object_uploaded.v1-value",
      "key": "inv_5001",
      "headers": {
        "eventId": "56565656-5656-4656-8656-565656565601",
        "eventType": "invoices.storage.object_uploaded.v1",
        "correlationId": "corr-invoice-storage-5001",
        "schemaSubject": "ecom.invoices.storage.v1-invoices.storage.object_uploaded.v1-value",
        "traceparent": "00-56565656565656565656565656565601-5656565656565601-01"
      },
      "envelope": {
        "eventId": "56565656-5656-4656-8656-565656565601",
        "eventType": "invoices.storage.object_uploaded.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:04:04Z",
        "producer": "invoice-storage",
        "aggregateType": "Invoice",
        "aggregateId": "inv_5001",
        "correlationId": "corr-invoice-storage-5001",
        "causationId": null,
        "traceparent": "00-56565656565656565656565656565601-5656565656565601-01",
        "schemaSubject": "ecom.invoices.storage.v1-invoices.storage.object_uploaded.v1-value",
        "payload": {
          "invoiceId": "inv_5001",
          "objectKey": "invoices/inv_5001/upload.pdf",
          "bucket": "ecom-invoices-local",
          "etag": "5d41402abc4b2a76b9719d911017c592",
          "sizeBytes": 48213,
          "contentType": "application/pdf"
        }
      }
    },
    {
      "eventType": "notifications.notification.sent.v1",
      "topic": "ecom.notifications.v1",
      "subject": "ecom.notifications.v1-notifications.notification.sent.v1-value",
      "key": "ntf_6001",
      "headers": {
        "eventId": "66666666-6666-4666-8666-666666666601",
        "eventType": "notifications.notification.sent.v1",
        "correlationId": "corr-notify-6001",
        "schemaSubject": "ecom.notifications.v1-notifications.notification.sent.v1-value",
        "traceparent": "00-66666666666666666666666666666601-6666666666666601-01"
      },
      "envelope": {
        "eventId": "66666666-6666-4666-8666-666666666601",
        "eventType": "notifications.notification.sent.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:05:01Z",
        "producer": "notification-service",
        "aggregateType": "Notification",
        "aggregateId": "ntf_6001",
        "correlationId": "corr-notify-6001",
        "causationId": null,
        "traceparent": "00-66666666666666666666666666666601-6666666666666601-01",
        "schemaSubject": "ecom.notifications.v1-notifications.notification.sent.v1-value",
        "payload": {
          "notificationId": "ntf_6001",
          "channel": "EMAIL",
          "templateRef": "order-confirmed-v1",
          "targetRef": "cust_9001",
          "attempts": 1,
          "status": "SENT"
        }
      }
    },
    {
      "eventType": "notifications.notification.failed.v1",
      "topic": "ecom.notifications.v1",
      "subject": "ecom.notifications.v1-notifications.notification.failed.v1-value",
      "key": "ntf_6002",
      "headers": {
        "eventId": "66666666-6666-4666-8666-666666666602",
        "eventType": "notifications.notification.failed.v1",
        "correlationId": "corr-notify-6002",
        "schemaSubject": "ecom.notifications.v1-notifications.notification.failed.v1-value",
        "traceparent": "00-66666666666666666666666666666602-6666666666666602-01"
      },
      "envelope": {
        "eventId": "66666666-6666-4666-8666-666666666602",
        "eventType": "notifications.notification.failed.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:05:02Z",
        "producer": "notification-service",
        "aggregateType": "Notification",
        "aggregateId": "ntf_6002",
        "correlationId": "corr-notify-6002",
        "causationId": null,
        "traceparent": "00-66666666666666666666666666666602-6666666666666602-01",
        "schemaSubject": "ecom.notifications.v1-notifications.notification.failed.v1-value",
        "payload": {
          "notificationId": "ntf_6002",
          "channel": "EMAIL",
          "templateRef": "order-failed-v1",
          "targetRef": "cust_9002",
          "attempts": 3,
          "status": "FAILED",
          "reasonCode": "PROVIDER_TIMEOUT"
        }
      }
    },
    {
      "eventType": "analytics.sales.aggregated.v1",
      "topic": "ecom.analytics.v1",
      "subject": "ecom.analytics.v1-analytics.sales.aggregated.v1-value",
      "key": "USD-2026-12-20",
      "headers": {
        "eventId": "77777777-7777-4777-8777-777777777701",
        "eventType": "analytics.sales.aggregated.v1",
        "correlationId": "corr-analytics-7001",
        "schemaSubject": "ecom.analytics.v1-analytics.sales.aggregated.v1-value",
        "traceparent": "00-77777777777777777777777777777701-7777777777777701-01"
      },
      "envelope": {
        "eventId": "77777777-7777-4777-8777-777777777701",
        "eventType": "analytics.sales.aggregated.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-20T10:06:01Z",
        "producer": "analytics-service",
        "aggregateType": "SalesProjection",
        "aggregateId": "USD-2026-12-20",
        "correlationId": "corr-analytics-7001",
        "causationId": null,
        "traceparent": "00-77777777777777777777777777777701-7777777777777701-01",
        "schemaSubject": "ecom.analytics.v1-analytics.sales.aggregated.v1-value",
        "payload": {
          "windowStart": "2026-12-20T00:00:00Z",
          "windowEnd": "2026-12-21T00:00:00Z",
          "currency": "USD",
          "orderCount": 42,
          "grossMinor": 1091916
        }
      }
    }
  ]
}
````

### File 9 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/src/streaming_lab/__init__.py` — NEW (file 9 of 24 for reference 61)

package docstring and version metadata.

````text
"""Reference 61 local Confluent/Kafka streaming lab.

Local/offline teaching package only. It validates repository event contracts,
simulates partition/consumer/outbox/DLQ/compaction behavior in process and
never contacts Kafka, Schema Registry, Confluent Cloud or AWS.
"""

__all__ = ["__version__"]
__version__ = "1.0.0"
````

### File 10 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/src/streaming_lab/schema_tools.py` — NEW (file 10 of 24 for reference 61)

focused JSON Schema subset validator, backward-compatibility checker and in-memory Schema Registry.

````text
"""Focused JSON Schema validation and backward-compatibility checks.

The repository event schemas use a compact JSON Schema draft 2020-12 subset:
type, required, properties, additionalProperties, const, enum, items,
minLength, minimum, format uuid/date-time. This module implements that subset
plus a structural BACKWARD_TRANSITIVE compatibility check. It does not call a
real Schema Registry and does not claim full JSON Schema specification support.
"""

from __future__ import annotations

import copy
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Any

UUID_PATTERN = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
DATE_TIME_PATTERN = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$"
)


@dataclass(frozen=True)
class CompatibilityResult:
    """Result of checking a candidate schema against a previous schema."""

    compatible: bool
    reasons: tuple[str, ...]


class IncompatibleSchemaError(ValueError):
    """Raised by the in-memory registry when compatibility is violated."""

    def __init__(self, subject: str, version: int, reasons: tuple[str, ...]) -> None:
        self.subject = subject
        self.version = version
        self.reasons = reasons
        joined = "; ".join(reasons)
        super().__init__(
            f"subject {subject} rejected against version {version}: {joined}"
        )


def _json_type(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return "unknown"


def _matches_type(value: Any, expected: str) -> bool:
    actual = _json_type(value)
    if expected == "number":
        return actual in {"integer", "number"}
    if expected == "integer":
        return actual == "integer"
    return actual == expected


def _schema_types(schema: dict[str, Any]) -> list[str]:
    declared = schema.get("type")
    if declared is None:
        return []
    if isinstance(declared, str):
        return [declared]
    if isinstance(declared, list):
        return [item for item in declared if isinstance(item, str)]
    return []


def validate_instance(
    instance: Any, schema: dict[str, Any], path: str = "$"
) -> list[str]:
    """Return a list of validation errors for the supported JSON Schema subset."""

    errors: list[str] = []
    if not isinstance(schema, dict):
        return errors

    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: value {instance!r} not in enum {schema['enum']!r}")

    allowed_types = _schema_types(schema)
    if allowed_types and not any(_matches_type(instance, item) for item in allowed_types):
        errors.append(
            f"{path}: expected type {allowed_types}, got {_json_type(instance)}"
        )
        return errors

    if isinstance(instance, dict):
        for required in schema.get("required", []):
            if required not in instance:
                errors.append(f"{path}: missing required property {required}")
        properties = schema.get("properties", {})
        additional = schema.get("additionalProperties", True)
        for key, value in instance.items():
            if key in properties:
                errors.extend(validate_instance(value, properties[key], f"{path}.{key}"))
            elif additional is False:
                errors.append(f"{path}: unexpected additional property {key}")
            elif isinstance(additional, dict):
                errors.extend(validate_instance(value, additional, f"{path}.{key}"))

    if isinstance(instance, list):
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(instance):
                errors.extend(validate_instance(item, item_schema, f"{path}[{index}]"))
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: expected at least {schema['minItems']} items")

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: length below minLength {schema['minLength']}")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"{path}: length above maxLength {schema['maxLength']}")
        declared_format = schema.get("format")
        if declared_format == "uuid" and not UUID_PATTERN.match(instance):
            errors.append(f"{path}: invalid uuid format")
        elif declared_format == "date-time":
            if not DATE_TIME_PATTERN.match(instance):
                errors.append(f"{path}: invalid date-time format")
            else:
                try:
                    datetime.fromisoformat(instance.replace("Z", "+00:00"))
                except ValueError:
                    errors.append(f"{path}: invalid date-time value")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: value below minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: value above maximum {schema['maximum']}")

    return errors


def _value_valid_for_schema(value: Any, schema: dict[str, Any]) -> bool:
    return not validate_instance(value, schema)


def _check_compatible(
    previous: dict[str, Any], candidate: dict[str, Any], path: str
) -> list[str]:
    reasons: list[str] = []

    previous_const = previous.get("const", _MISSING)
    candidate_const = candidate.get("const", _MISSING)
    if previous_const is not _MISSING:
        if candidate_const is not _MISSING:
            if candidate_const != previous_const:
                reasons.append(
                    f"{path}: const changed from {previous_const!r} to {candidate_const!r}"
                )
        elif not _value_valid_for_schema(previous_const, candidate):
            reasons.append(
                f"{path}: candidate no longer accepts previous const {previous_const!r}"
            )
    elif candidate_const is not _MISSING:
        reasons.append(f"{path}: candidate adds const {candidate_const!r} narrowing values")

    previous_enum = previous.get("enum")
    candidate_enum = candidate.get("enum")
    if isinstance(previous_enum, list):
        if isinstance(candidate_enum, list):
            removed = [item for item in previous_enum if item not in candidate_enum]
            if removed:
                reasons.append(f"{path}: candidate removes enum values {removed!r}")
        else:
            for item in previous_enum:
                if not _value_valid_for_schema(item, candidate):
                    reasons.append(
                        f"{path}: candidate rejects previous enum value {item!r}"
                    )
    elif isinstance(candidate_enum, list):
        reasons.append(f"{path}: candidate adds enum narrowing accepted values")

    previous_types = _schema_types(previous)
    candidate_types = _schema_types(candidate)
    if previous_types and candidate_types:
        missing_types = [item for item in previous_types if item not in candidate_types]
        if missing_types:
            reasons.append(
                f"{path}: candidate removes accepted types {missing_types!r}"
            )
    elif not previous_types and candidate_types:
        reasons.append(f"{path}: candidate adds type restriction {candidate_types!r}")

    if isinstance(previous.get("properties"), dict) or isinstance(
        candidate.get("properties"), dict
    ):
        previous_required = set(previous.get("required", []))
        candidate_required = set(candidate.get("required", []))
        new_required = sorted(candidate_required - previous_required)
        if new_required:
            reasons.append(f"{path}: candidate adds required properties {new_required}")
        previous_props = previous.get("properties", {})
        candidate_props = candidate.get("properties", {})
        for key, previous_prop in previous_props.items():
            if key in candidate_props:
                reasons.extend(
                    _check_compatible(
                        previous_prop, candidate_props[key], f"{path}.{key}"
                    )
                )
            elif candidate.get("additionalProperties", True) is False:
                reasons.append(
                    f"{path}: candidate forbids additional properties and drops {key}"
                )
        previous_additional = previous.get("additionalProperties", True)
        candidate_additional = candidate.get("additionalProperties", True)
        if candidate_additional is False and previous_additional is not False:
            reasons.append(
                f"{path}: candidate changes additionalProperties to false"
            )
        elif isinstance(candidate_additional, dict) and previous_additional is True:
            reasons.append(
                f"{path}: candidate restricts additionalProperties to a schema"
            )
        elif isinstance(candidate_additional, dict) and isinstance(
            previous_additional, dict
        ):
            reasons.extend(
                _check_compatible(
                    previous_additional, candidate_additional, f"{path}.*"
                )
            )

    if "items" in previous or "items" in candidate:
        previous_items = previous.get("items")
        candidate_items = candidate.get("items")
        if isinstance(previous_items, dict) and isinstance(candidate_items, dict):
            reasons.extend(_check_compatible(previous_items, candidate_items, f"{path}[]"))
        elif previous_items is None and isinstance(candidate_items, dict):
            reasons.append(f"{path}: candidate adds array item schema restriction")

    if isinstance(previous.get("minLength"), int):
        if candidate.get("minLength") is None:
            pass
        elif candidate["minLength"] > previous["minLength"]:
            reasons.append(f"{path}: candidate increases minLength")
    elif isinstance(candidate.get("minLength"), int):
        reasons.append(f"{path}: candidate adds minLength restriction")

    if isinstance(previous.get("maxLength"), int):
        if candidate.get("maxLength") is None:
            pass
        elif candidate["maxLength"] < previous["maxLength"]:
            reasons.append(f"{path}: candidate decreases maxLength")
    elif isinstance(candidate.get("maxLength"), int):
        reasons.append(f"{path}: candidate adds maxLength restriction")

    if isinstance(previous.get("minimum"), (int, float)):
        if candidate.get("minimum") is None:
            pass
        elif candidate["minimum"] > previous["minimum"]:
            reasons.append(f"{path}: candidate increases minimum")
    elif isinstance(candidate.get("minimum"), (int, float)):
        reasons.append(f"{path}: candidate adds minimum restriction")

    if isinstance(previous.get("maximum"), (int, float)):
        if candidate.get("maximum") is None:
            pass
        elif candidate["maximum"] < previous["maximum"]:
            reasons.append(f"{path}: candidate decreases maximum")
    elif isinstance(candidate.get("maximum"), (int, float)):
        reasons.append(f"{path}: candidate adds maximum restriction")

    previous_format = previous.get("format")
    candidate_format = candidate.get("format")
    if previous_format is None and candidate_format is not None:
        reasons.append(f"{path}: candidate adds format restriction {candidate_format}")
    elif previous_format is not None and candidate_format is not None:
        if previous_format != candidate_format:
            reasons.append(
                f"{path}: format changed from {previous_format} to {candidate_format}"
            )
    return reasons


_MISSING = object()


def check_backward_compatibility(
    previous: dict[str, Any], candidate: dict[str, Any]
) -> CompatibilityResult:
    """Check that candidate accepts every value accepted by previous."""

    reasons = tuple(_check_compatible(previous, candidate, "$"))
    return CompatibilityResult(compatible=not reasons, reasons=reasons)


class InMemorySchemaRegistry:
    """Subject/version registry enforcing a compatibility policy offline."""

    def __init__(self, compatibility: str = "BACKWARD_TRANSITIVE") -> None:
        if compatibility not in {"BACKWARD", "BACKWARD_TRANSITIVE"}:
            raise ValueError(f"unsupported compatibility policy: {compatibility}")
        self.compatibility = compatibility
        self._versions: dict[str, list[dict[str, Any]]] = {}

    def versions(self, subject: str) -> int:
        return len(self._versions.get(subject, []))

    def history(self, subject: str) -> list[dict[str, Any]]:
        return copy.deepcopy(self._versions.get(subject, []))

    def register(self, subject: str, schema: dict[str, Any]) -> int:
        existing = self._versions.get(subject, [])
        if self.compatibility == "BACKWARD_TRANSITIVE":
            for version_number, previous in enumerate(existing, start=1):
                result = check_backward_compatibility(previous, schema)
                if not result.compatible:
                    raise IncompatibleSchemaError(
                        subject, version_number, result.reasons
                    )
        elif existing:
            result = check_backward_compatibility(existing[-1], schema)
            if not result.compatible:
                raise IncompatibleSchemaError(
                    subject, len(existing), result.reasons
                )
        updated = existing + [copy.deepcopy(schema)]
        self._versions[subject] = updated
        return len(updated)
````

### File 11 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/src/streaming_lab/partitions.py` — NEW (file 11 of 24 for reference 61)

murmur2-compatible partitioner, range assignor and assignment verification helper.

````text
"""Deterministic Kafka-style partitioning and consumer group assignment.

The partitioner implements the murmur2 hash used by the Java Kafka client's
default partitioner so the local simulator is stable across Python runs. It is
not broker-verified and makes no claim of matching every custom partitioner.
"""

from __future__ import annotations

from typing import Iterable, Sequence


def murmur2(data: bytes) -> int:
    """Return the signed 32-bit Kafka murmur2 hash for a byte string."""

    length = len(data)
    seed = 0x9747B28C
    m = 0x5BD1E995
    r = 24
    h = (seed ^ length) & 0xFFFFFFFF
    length4 = length // 4
    for index in range(length4):
        offset = index * 4
        k = (
            data[offset]
            | (data[offset + 1] << 8)
            | (data[offset + 2] << 16)
            | (data[offset + 3] << 24)
        )
        k = (k * m) & 0xFFFFFFFF
        k ^= k >> r
        k = (k * m) & 0xFFFFFFFF
        h = (h * m) & 0xFFFFFFFF
        h ^= k
    remainder = length % 4
    if remainder >= 3:
        h ^= data[length4 * 4 + 2] << 16
    if remainder >= 2:
        h ^= data[length4 * 4 + 1] << 8
    if remainder >= 1:
        h ^= data[length4 * 4]
        h = (h * m) & 0xFFFFFFFF
    h ^= h >> 13
    h = (h * m) & 0xFFFFFFFF
    h ^= h >> 15
    return h if h < 0x80000000 else h - 0x100000000


def partition_for(key: str, partitions: int) -> int:
    """Return a deterministic partition in [0, partitions) for a string key."""

    if partitions <= 0:
        raise ValueError("partitions must be positive")
    if key is None:
        raise ValueError("key must not be None for keyed repository records")
    hashed = murmur2(key.encode("utf-8"))
    return (hashed & 0x7FFFFFFF) % partitions


def assign_range(
    partitions: Iterable[int], members: Sequence[str]
) -> dict[str, list[int]]:
    """Kafka RangeAssignor-style deterministic assignment."""

    if not members:
        return {}
    ordered_partitions = sorted(partitions)
    ordered_members = sorted(members)
    assignment: dict[str, list[int]] = {member: [] for member in ordered_members}
    member_count = len(ordered_members)
    base = len(ordered_partitions) // member_count
    extra = len(ordered_partitions) % member_count
    cursor = 0
    for index, member in enumerate(ordered_members):
        count = base + (1 if index < extra else 0)
        assignment[member] = ordered_partitions[cursor:cursor + count]
        cursor += count
    return assignment


def assignment_summary(assignment: dict[str, list[int]]) -> dict[str, int]:
    return {member: len(parts) for member, parts in assignment.items()}


def verify_assignment(
    assignment: dict[str, list[int]], expected_partition_count: int
) -> list[str]:
    errors: list[str] = []
    seen: list[int] = []
    for member, parts in assignment.items():
        for part in parts:
            if part < 0 or part >= expected_partition_count:
                errors.append(f"{member}: partition {part} out of range")
            seen.append(part)
    if sorted(seen) != list(range(expected_partition_count)):
        errors.append(
            f"assignment does not cover all partitions exactly once: {sorted(seen)}"
        )
    sizes = [len(parts) for parts in assignment.values()]
    if sizes and max(sizes) - min(sizes) > 1:
        errors.append(f"assignment imbalanced: sizes={sizes}")
    return errors
````

### File 12 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/src/streaming_lab/catalog.py` — NEW (file 12 of 24 for reference 61)

catalog/subject/scenario loaders, 20 catalog checks and sample-event validation against repository schemas.

````text
"""Loads the reference 61 catalog, repository contracts and sample fixtures.

All paths are resolved relative to this package and the repository; nothing
here mutates product files, contacts a broker or reads credentials.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .schema_tools import validate_instance

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
PLATFORM_ROOT = Path(__file__).resolve().parents[4]
WORKSPACE_ROOT = Path(__file__).resolve().parents[6]
CONTRACTS_ROOT = PLATFORM_ROOT / "contracts"
ENVELOPE_REQUIRED = [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload",
]
FORBIDDEN_PII_KEYS = {
    "email",
    "emailAddress",
    "phone",
    "phoneNumber",
    "cardNumber",
    "pan",
    "cvv",
    "trackData",
}
FORBIDDEN_DOCUMENT_BYTES_KEYS = {
    "bytes",
    "documentBytes",
    "fileContent",
    "contentBase64",
    "rawDocument",
}
SUBJECT_PATTERN = re.compile(r"^(?P<topic>ecom\.[a-z0-9.]+\.v1)-(?P<event>[a-z0-9_.]+\.v1)-value$")
TOPIC_PATTERN = re.compile(r"^ecom(?:\.[a-z0-9_]+)+\.v1$")


@dataclass(frozen=True)
class Check:
    check_id: str
    passed: bool
    detail: str
    area: str = "catalog"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_catalog(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    return load_json(package_root / "config" / "topic-catalog.json")


def load_subjects(contracts_root: Path = CONTRACTS_ROOT) -> dict[str, Any]:
    return load_json(contracts_root / "subjects.json")


def load_sample_events(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    return load_json(package_root / "fixtures" / "sample_events.json")


def load_evolution_cases(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    return load_json(package_root / "config" / "schema-evolution.json")


def load_scenarios(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    return load_json(package_root / "config" / "lab-scenarios.json")


def load_comparison(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    return load_json(package_root / "config" / "platform-comparison.json")


def load_checklist(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    return load_json(package_root / "config" / "checklist.json")


def topic_map(catalog: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {topic["name"]: topic for topic in catalog["topics"]}


def event_topics(catalog: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        topic["name"]: topic
        for topic in catalog["topics"]
        if topic["kind"] == "event"
    }


def dlq_topics(catalog: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        topic["name"]: topic
        for topic in catalog["topics"]
        if topic["kind"] == "dlq"
    }


def subject_entries(subjects: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {entry["subject"]: entry for entry in subjects["subjects"]}


def asyncapi_channel_names(contracts_root: Path = CONTRACTS_ROOT) -> list[str]:
    text = (contracts_root / "asyncapi" / "ecom-events.asyncapi.yaml").read_text(
        encoding="utf-8"
    )
    in_channels = False
    channels: list[str] = []
    for line in text.splitlines():
        if line.startswith("channels:"):
            in_channels = True
            continue
        if in_channels and line and not line.startswith(" "):
            break
        if in_channels:
            match = re.match(r"^  (ecom\.[a-z0-9.]+\.v1):\s*$", line)
            if match:
                channels.append(match.group(1))
    return channels


def schema_path(contracts_root: Path, entry: dict[str, Any]) -> Path:
    return contracts_root / entry["schemaFile"]


def _walk_keys(value: Any) -> list[str]:
    keys: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            keys.append(key)
            keys.extend(_walk_keys(child))
    elif isinstance(value, list):
        for child in value:
            keys.extend(_walk_keys(child))
    return keys


def validate_sample_events(
    package_root: Path = PACKAGE_ROOT,
    contracts_root: Path = CONTRACTS_ROOT,
) -> dict[str, Any]:
    subjects = subject_entries(load_subjects(contracts_root))
    samples = load_sample_events(package_root)["events"]
    catalog_topics = topic_map(load_catalog(package_root))
    errors: list[str] = []
    validated = 0
    pii_hits: list[str] = []
    for event in samples:
        event_type = event["eventType"]
        subject = event["subject"]
        envelope = event["envelope"]
        entry = subjects.get(subject)
        if entry is None:
            errors.append(f"{event_type}: subject {subject} missing from subjects.json")
            continue
        if envelope.get("eventType") != event_type:
            errors.append(f"{event_type}: envelope eventType mismatch")
        if envelope.get("schemaSubject") != subject:
            errors.append(f"{event_type}: envelope schemaSubject mismatch")
        path = schema_path(contracts_root, entry)
        if not path.is_file():
            errors.append(f"{event_type}: schema file missing {path}")
            continue
        schema = load_json(path)
        instance_errors = validate_instance(envelope, schema)
        if instance_errors:
            errors.append(f"{event_type}: " + "; ".join(instance_errors))
        else:
            validated += 1
        if event["topic"] != entry["topic"]:
            errors.append(f"{event_type}: fixture topic does not match subject topic")
        topic = catalog_topics.get(event["topic"])
        if topic is None:
            errors.append(f"{event_type}: topic missing from catalog")
        elif subject not in topic["schemaSubjects"]:
            errors.append(f"{event_type}: subject not listed on catalog topic")
        if event["key"] != envelope.get("aggregateId"):
            errors.append(f"{event_type}: key does not equal aggregateId")
        headers = event["headers"]
        if headers.get("eventId") != envelope.get("eventId"):
            errors.append(f"{event_type}: header eventId mismatch")
        if headers.get("eventType") != envelope.get("eventType"):
            errors.append(f"{event_type}: header eventType mismatch")
        if headers.get("correlationId") != envelope.get("correlationId"):
            errors.append(f"{event_type}: header correlationId mismatch")
        if headers.get("schemaSubject") != envelope.get("schemaSubject"):
            errors.append(f"{event_type}: header schemaSubject mismatch")
        for key in _walk_keys(envelope):
            if key in FORBIDDEN_PII_KEYS or key in FORBIDDEN_DOCUMENT_BYTES_KEYS:
                pii_hits.append(f"{event_type}:{key}")
    if len(samples) != len(subjects):
        errors.append(
            f"sample count {len(samples)} does not match subject count {len(subjects)}"
        )
    if len({event["eventType"] for event in samples}) != len(samples):
        errors.append("duplicate eventType in fixture")
    if len({event["envelope"]["eventId"] for event in samples}) != len(samples):
        errors.append("duplicate eventId in fixture")
    return {
        "events": len(samples),
        "validated": validated,
        "subjects": len(subjects),
        "errors": errors,
        "pii_hits": pii_hits,
    }


def catalog_checks(
    package_root: Path = PACKAGE_ROOT,
    contracts_root: Path = CONTRACTS_ROOT,
) -> list[Check]:
    catalog = load_catalog(package_root)
    subjects_doc = load_subjects(contracts_root)
    subjects = subject_entries(subjects_doc)
    topics = topic_map(catalog)
    event_map = event_topics(catalog)
    dlq_map = dlq_topics(catalog)
    checks: list[Check] = []

    checks.append(
        Check(
            "C01",
            len(topics) == len(catalog["topics"]),
            f"{len(topics)} unique topics of {len(catalog['topics'])} entries",
        )
    )
    checks.append(
        Check("C02", len(event_map) == 8, f"event topics={len(event_map)}")
    )
    checks.append(Check("C03", len(dlq_map) == 3, f"dlq topics={len(dlq_map)}"))
    local_ok = all(
        topic["local"]["replicationFactor"] == 1
        and topic["local"]["minInsyncReplicas"] == 1
        for topic in catalog["topics"]
    )
    checks.append(
        Check("C04", local_ok, "local RF=1/min.insync.replicas=1 on all topics")
    )
    prod_ok = all(
        topic["productionProposal"]["replicationFactor"] == 3
        and topic["productionProposal"]["minInsyncReplicas"] == 2
        and topic["productionProposal"]["minInsyncReplicas"]
        <= topic["productionProposal"]["replicationFactor"]
        for topic in catalog["topics"]
    )
    checks.append(
        Check("C05", prod_ok, "production proposal RF=3/minISR=2 on all topics")
    )
    delete_ok = all(
        topic["cleanupPolicy"] == "delete" for topic in catalog["topics"]
    )
    checks.append(Check("C06", delete_ok, "all catalog topics use delete cleanup"))
    retention_ok = all(
        isinstance(topic["retentionMs"], int) and topic["retentionMs"] > 0
        for topic in catalog["topics"]
    )
    checks.append(Check("C07", retention_ok, "all topic retention values positive"))
    partition_ok = all(
        isinstance(topic["partitions"], int) and topic["partitions"] > 0
        for topic in catalog["topics"]
    )
    checks.append(Check("C08", partition_ok, "all topic partition counts positive"))
    event_subjects_ok = all(
        topic["schemaSubjects"] for topic in event_map.values()
    )
    checks.append(
        Check("C09", event_subjects_ok, "every event topic lists schema subjects")
    )
    unknown_subjects = sorted(
        subject
        for topic in catalog["topics"]
        for subject in topic["schemaSubjects"]
        if subject not in subjects
    )
    checks.append(
        Check(
            "C10",
            not unknown_subjects,
            f"catalog subjects missing from subjects.json: {unknown_subjects}",
        )
    )
    unknown_topics = sorted(
        subject
        for subject, entry in subjects.items()
        if entry["topic"] not in event_map
    )
    checks.append(
        Check(
            "C11",
            not unknown_topics,
            f"subject topics missing from event catalog: {unknown_topics}",
        )
    )
    naming_errors = []
    for subject, entry in subjects.items():
        match = SUBJECT_PATTERN.match(subject)
        if not match or match.group("topic") != entry["topic"] or match.group("event") != entry["eventType"]:
            naming_errors.append(subject)
        if subject != f"{entry['topic']}-{entry['eventType']}-value":
            naming_errors.append(subject)
    checks.append(
        Check("C12", not naming_errors, f"subject naming issues: {naming_errors}")
    )
    compat_ok = (
        subjects_doc.get("compatibility") == "BACKWARD_TRANSITIVE"
        and all(
            entry.get("compatibility") == "BACKWARD_TRANSITIVE"
            for entry in subjects_doc["subjects"]
        )
    )
    checks.append(
        Check("C13", compat_ok, "all subjects use BACKWARD_TRANSITIVE compatibility")
    )
    channels = asyncapi_channel_names(contracts_root)
    checks.append(
        Check(
            "C14",
            set(channels) == set(event_map) and len(channels) == 8,
            f"asyncapi channels={sorted(channels)}",
        )
    )
    topic_name_ok = all(TOPIC_PATTERN.match(name) for name in topics)
    checks.append(
        Check("C15", topic_name_ok, "all topic names follow ecom.*.v1 naming")
    )
    dlq_not_subjects = all(name not in subjects for name in dlq_map)
    checks.append(
        Check(
            "C16",
            dlq_not_subjects,
            "DLQ topics intentionally carry raw poison bytes and are not in subjects.json",
        )
    )
    sample_report = validate_sample_events(package_root, contracts_root)
    checks.append(
        Check(
            "C17",
            sample_report["events"] == 21 and sample_report["validated"] == 21,
            f"sample events validated={sample_report['validated']}/{sample_report['events']}",
        )
    )
    checks.append(
        Check(
            "C18",
            not sample_report["errors"],
            f"sample errors={sample_report['errors'][:3]}",
        )
    )
    checks.append(
        Check(
            "C19",
            not sample_report["pii_hits"],
            f"forbidden PII/document-bytes keys={sample_report['pii_hits']}",
        )
    )
    guardrails = catalog.get("productionGuardrails", {})
    checks.append(
        Check(
            "C20",
            guardrails.get("autoCreateTopicsEnabled") is False
            and catalog.get("localBroker", {}).get("autoCreateTopics") is True,
            "local auto-create true is documented as local-only; production guardrail disables it",
        )
    )
    return checks
````

### File 13 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/src/streaming_lab/pipeline.py` — NEW (file 13 of 24 for reference 61)

in-memory event log, outbox row/relay simulation with retries and duplicates, lag helpers and compaction snapshot.

````text
"""In-memory event log and deterministic streaming pipeline simulations.

These classes model the semantics exercised by the repository (partitioned
append-only log, key-based ordering, consumer offsets, outbox relay retry and
log compaction). They are teaching simulations: no Kafka broker, Schema
Registry or network socket is contacted.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .partitions import partition_for


@dataclass(frozen=True)
class StoredRecord:
    topic: str
    partition: int
    offset: int
    key: str
    value: str
    headers: dict[str, str] = field(default_factory=dict)
    tombstone: bool = False


class EventLog:
    """Partitioned append-only in-memory log with per-partition offsets."""

    def __init__(self) -> None:
        self._topics: dict[str, list[list[StoredRecord]]] = {}

    def ensure_topic(self, topic: str, partitions: int) -> None:
        if partitions <= 0:
            raise ValueError("partitions must be positive")
        if topic not in self._topics:
            self._topics[topic] = [[] for _ in range(partitions)]
        elif len(self._topics[topic]) != partitions:
            raise ValueError(
                f"topic {topic} already has {len(self._topics[topic])} partitions"
            )

    def partitions(self, topic: str) -> int:
        return len(self._topics[topic])

    def topics(self) -> list[str]:
        return sorted(self._topics)

    def append(
        self,
        topic: str,
        key: str,
        value: str,
        headers: dict[str, str] | None = None,
        partition: int | None = None,
        tombstone: bool = False,
        partitions: int = 1,
    ) -> StoredRecord:
        if topic not in self._topics:
            self.ensure_topic(topic, partitions)
        partition_count = len(self._topics[topic])
        selected = (
            partition_for(key, partition_count)
            if partition is None
            else partition
        )
        if selected < 0 or selected >= partition_count:
            raise ValueError(f"partition {selected} out of range for {topic}")
        bucket = self._topics[topic][selected]
        record = StoredRecord(
            topic=topic,
            partition=selected,
            offset=len(bucket),
            key=key,
            value=value,
            headers=dict(headers or {}),
            tombstone=tombstone,
        )
        bucket.append(record)
        return record

    def records(self, topic: str) -> list[StoredRecord]:
        out: list[StoredRecord] = []
        for partition in range(self.partitions(topic)):
            out.extend(self._topics[topic][partition])
        return out

    def partition_records(self, topic: str, partition: int) -> list[StoredRecord]:
        return list(self._topics[topic][partition])

    def fetch(
        self, topic: str, partition: int, offset: int, limit: int
    ) -> list[StoredRecord]:
        return self._topics[topic][partition][offset:offset + limit]

    def end_offset(self, topic: str, partition: int) -> int:
        return len(self._topics[topic][partition])

    def end_offsets(self, topic: str) -> dict[int, int]:
        return {
            partition: len(self._topics[topic][partition])
            for partition in range(self.partitions(topic))
        }

    def total_records(self, topic: str) -> int:
        return sum(self.end_offsets(topic).values())


@dataclass
class OutboxRow:
    row_id: int
    event_id: str
    topic: str
    key: str
    value: str
    attempts: int = 0
    published: bool = False
    last_error: str | None = None


def simulate_outbox_relay(
    log: EventLog,
    rows: list[OutboxRow],
    *,
    transient_failures: dict[int, int] | None = None,
    crash_after_ack_rows: set[int] | None = None,
    permanent_fail_rows: set[int] | None = None,
    batch_size: int = 50,
    max_attempts: int = 10,
    max_cycles: int = 60,
    topic_partitions: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Simulate synchronous ack-gated outbox relay with retry and duplicates."""

    transient_remaining = dict(transient_failures or {})
    crash_rows = set(crash_after_ack_rows or set())
    permanent_rows = set(permanent_fail_rows or set())
    crashed_once: set[int] = set()
    partitions_by_topic = dict(topic_partitions or {})
    cycles = 0
    while cycles < max_cycles:
        due = [
            row
            for row in rows
            if not row.published and row.attempts < max_attempts
        ][:batch_size]
        if not due:
            break
        cycles += 1
        for row in due:
            row.attempts += 1
            try:
                if row.row_id in permanent_rows:
                    raise RuntimeError("simulated broker rejection")
                remaining = transient_remaining.get(row.row_id, 0)
                if remaining > 0:
                    transient_remaining[row.row_id] = remaining - 1
                    raise RuntimeError("simulated transient broker timeout")
                log.append(
                    row.topic,
                    row.key,
                    row.value,
                    headers={"eventId": row.event_id, "rowId": str(row.row_id)},
                    partitions=partitions_by_topic.get(row.topic, 1),
                )
                if row.row_id in crash_rows and row.row_id not in crashed_once:
                    crashed_once.add(row.row_id)
                    raise RuntimeError("simulated crash after broker ack before outbox mark")
                row.published = True
                row.last_error = None
            except RuntimeError as exc:
                row.last_error = str(exc)

    broker_records = sum(log.total_records(topic) for topic in log.topics())
    event_counts: dict[str, int] = {}
    for topic in log.topics():
        for record in log.records(topic):
            event_id = record.headers.get("eventId", "")
            event_counts[event_id] = event_counts.get(event_id, 0) + 1
    duplicate_events = sum(count - 1 for count in event_counts.values() if count > 1)
    dead_letter_rows = [
        row for row in rows if not row.published and row.attempts >= max_attempts
    ]
    pending_rows = [row for row in rows if not row.published]
    return {
        "rows_total": len(rows),
        "cycles": cycles,
        "published_rows": sum(1 for row in rows if row.published),
        "pending_rows": len(pending_rows),
        "dead_letter_rows": len(dead_letter_rows),
        "dead_letter_row_ids": [row.row_id for row in dead_letter_rows],
        "duplicate_events": duplicate_events,
        "broker_records": broker_records,
        "unique_published_events": len(event_counts),
        "total_attempts": sum(row.attempts for row in rows),
        "max_observed_attempts": max(row.attempts for row in rows) if rows else 0,
        "row_attempts": {row.row_id: row.attempts for row in rows},
        "row_published": {row.row_id: row.published for row in rows},
        "row_last_error": {
            row.row_id: row.last_error for row in rows if row.last_error
        },
    }


def total_lag(
    end_offsets: dict[int, int], committed: dict[int, int]
) -> int:
    return sum(
        end_offsets[partition] - committed.get(partition, 0)
        for partition in end_offsets
    )


def compact_snapshot(
    records: list[StoredRecord],
) -> dict[str, Any]:
    """Return latest-record-per-key view plus tombstone removal."""

    latest: dict[str, StoredRecord] = {}
    for record in sorted(records, key=lambda item: (item.partition, item.offset)):
        latest[record.key] = record
    compacted = [
        record
        for record in latest.values()
        if not record.tombstone
    ]
    compacted.sort(key=lambda item: (item.partition, item.offset))
    tombstones = sorted(
        key for key, record in latest.items() if record.tombstone
    )
    return {
        "compacted": compacted,
        "tombstones": tombstones,
        "latest_by_key": {
            key: record for key, record in latest.items() if not record.tombstone
        },
    }
````

### File 14 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/src/streaming_lab/comparison.py` — NEW (file 14 of 24 for reference 61)

qualitative weighted comparison scoring and non-equivalence validation.

````text
"""Qualitative streaming platform comparison scoring.

Scores come from config/platform-comparison.json and are teaching judgements
for this ecommerce event platform. They are not vendor benchmarks, SLAs or
price quotes, and no cloud API is called.
"""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

from .catalog import PACKAGE_ROOT, load_comparison


def evaluate_comparison(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_comparison(package_root)
    weights: dict[str, float] = config["weights"]
    errors: list[str] = []
    if abs(sum(weights.values()) - 1.0) > 1e-9:
        errors.append(f"weights must sum to 1.0, got {sum(weights.values())}")
    for dimension, weight in weights.items():
        if weight < 0:
            errors.append(f"weight {dimension} must be non-negative")
    results: list[dict[str, Any]] = []
    for platform in config["platforms"]:
        scores = platform.get("scores", {})
        missing = sorted(set(weights) - set(scores))
        if missing:
            errors.append(f"{platform['id']}: missing scores {missing}")
            continue
        invalid = {
            key: value
            for key, value in scores.items()
            if not isinstance(value, int) or value < 1 or value > 5
        }
        if invalid:
            errors.append(f"{platform['id']}: scores outside 1-5: {invalid}")
        weighted = sum(scores[dimension] * weights[dimension] for dimension in weights)
        item = copy.deepcopy(platform)
        item["weighted_score"] = round(weighted, 2)
        results.append(item)
    if len({item["id"] for item in results}) != len(results):
        errors.append("duplicate platform id")
    ranked = sorted(results, key=lambda item: (-item["weighted_score"], item["name"]))
    for rank, item in enumerate(ranked, start=1):
        item["rank"] = rank
    warnings = config.get("nonEquivalenceWarnings", [])
    if len(warnings) < 5:
        errors.append("expected at least five non-equivalence warnings")
    if not config.get("decisionGuide"):
        errors.append("decision guide missing")
    kafka_compatible = [item["id"] for item in ranked if item["kafkaApiCompatible"]]
    if "apache-kafka" not in kafka_compatible or "confluent-cloud" not in kafka_compatible:
        errors.append("Kafka-compatible set must include apache-kafka and confluent-cloud")
    return {
        "scope": "qualitative-teaching-comparison",
        "cloud_actions": "NOT EXECUTED",
        "benchmark_claim": False,
        "price_claim": False,
        "platform_count": len(ranked),
        "dimensions": sorted(weights),
        "weights": weights,
        "ranked": ranked,
        "non_equivalence_warnings": warnings,
        "decision_guide": config["decisionGuide"],
        "kafka_api_compatible_platforms": kafka_compatible,
        "errors": errors,
        "passed": not errors,
    }
````

### File 15 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/src/streaming_lab/cli_plan.py` — NEW (file 15 of 24 for reference 61)

plan-only local/cloud CLI commands, consumer-group dry-run plans, ACL templates and Console navigation path.

````text
"""Generates local and approval-gated Confluent/Kafka command plans.

No command in the generated plan is executed by this module. Local commands
use `docker compose exec kafka` against the in-container listener
`kafka:29092` (the advertised host listener `localhost:19092` is not reachable
from inside the broker container; verified during the 2026-12-20 local
loopback drill). Cloud commands are templates with explicit REPLACE_WITH_
tokens and require a separate approved lab (reference 62). Secret values,
cluster ids and credentials are never generated.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .catalog import (
    CONTRACTS_ROOT,
    PACKAGE_ROOT,
    load_catalog,
    load_subjects,
    subject_entries,
)

SECRET_PATTERNS = [
    re.compile(r"lkc-[a-z0-9]{4,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    re.compile(r"(?i)\b(password|secret|token)\s*[:=]\s*['\"]?[A-Za-z0-9/+_-]{12,}"),
]
LOCAL_EXEC_BOOTSTRAP = "kafka:29092"
CONSOLE_NAVIGATION = [
    "Environments",
    "Cluster",
    "Topics",
    "Messages",
    "Schema",
    "Consumers",
    "ACLs",
    "Connectors",
]
CONSUMER_GROUPS = {
    "audit-service-ingest": [
        "ecom.catalog.v1",
        "ecom.orders.v1",
        "ecom.inventory.v1",
        "ecom.payments.v1",
        "ecom.invoices.v1",
        "ecom.notifications.v1",
        "ecom.analytics.v1",
    ],
    "notification-service-ingest": [
        "ecom.orders.v1",
        "ecom.payments.v1",
        "ecom.invoices.v1",
    ],
    "invoice-service-storage-consumer": ["ecom.invoices.storage.v1"],
}


def build_cli_plan(
    package_root: Path = PACKAGE_ROOT,
    contracts_root: Path = CONTRACTS_ROOT,
) -> dict[str, Any]:
    catalog = load_catalog(package_root)
    subjects = subject_entries(load_subjects(contracts_root))
    compose = "docker compose -f contracts/compose.yaml"
    kafka_exec = f"{compose} exec kafka /opt/kafka/bin"
    local_setup = [
        f"{compose} up -d",
        "curl -fsS http://127.0.0.1:18085/subjects",
        "python3 contracts/scripts/validate_contracts.py",
        "python3 contracts/scripts/verify_schema_registry.py",
    ]
    topic_commands: list[dict[str, Any]] = []
    describe_commands: list[str] = []
    for topic in catalog["topics"]:
        name = topic["name"]
        partitions = topic["partitions"]
        retention = topic["retentionMs"]
        local_command = (
            f"{kafka_exec}/kafka-topics.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
            f"--create --if-not-exists --topic {name} --partitions {partitions} "
            f"--replication-factor 1 --config cleanup.policy=delete "
            f"--config retention.ms={retention} --config min.insync.replicas=1"
        )
        cloud_command = (
            f"confluent kafka topic create {name} --partitions {partitions} "
            f"--config cleanup.policy=delete --config retention.ms={retention} "
            f"--config min.insync.replicas=2"
        )
        topic_commands.append(
            {
                "topic": name,
                "kind": topic["kind"],
                "planOnly": True,
                "localCommand": local_command,
                "cloudCommandPlanOnly": cloud_command,
            }
        )
        describe_commands.append(
            f"{kafka_exec}/kafka-topics.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
            f"--describe --topic {name}"
        )
    subject_commands: list[dict[str, Any]] = []
    for subject in sorted(subjects):
        entry = subjects[subject]
        schema_file = entry["schemaFile"]
        local_command = (
            "curl -fsS -X POST -H 'Content-Type: application/vnd.schemaregistry.v1+json' "
            f"--data \"{{\\\"schemaType\\\":\\\"JSON\\\",\\\"schema\\\":$(jq -Rs . < contracts/{schema_file})}}\" "
            f"http://127.0.0.1:18085/subjects/{subject}/versions"
        )
        cloud_command = (
            f"confluent schema-registry schema create --subject {subject} "
            f"--schema @contracts/{schema_file} --type json"
        )
        subject_commands.append(
            {
                "subject": subject,
                "topic": entry["topic"],
                "eventType": entry["eventType"],
                "planOnly": True,
                "localCommand": local_command,
                "cloudCommandPlanOnly": cloud_command,
            }
        )
    group_commands: list[dict[str, Any]] = []
    for group, topics in sorted(CONSUMER_GROUPS.items()):
        group_commands.append(
            {
                "group": group,
                "topics": topics,
                "describe": (
                    f"{kafka_exec}/kafka-consumer-groups.sh "
                    f"--bootstrap-server {LOCAL_EXEC_BOOTSTRAP} --group {group} --describe"
                ),
                "resetDryRun": (
                    f"{kafka_exec}/kafka-consumer-groups.sh "
                    f"--bootstrap-server {LOCAL_EXEC_BOOTSTRAP} --group {group} "
                    f"--reset-offsets --to-earliest --all-topics --dry-run"
                ),
                "operatorNote": "Offset reset requires explicit operator approval; plan shows --dry-run only.",
            }
        )
    local_consume = [
        {
            "topic": "ecom.orders.v1",
            "command": (
                f"{kafka_exec}/kafka-console-consumer.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
                "--topic ecom.orders.v1 --from-beginning --property print.key=true "
                "--property print.headers=true --property key.separator=:"
            ),
        },
        {
            "topic": "ecom.notification.dlq.v1",
            "command": (
                f"{kafka_exec}/kafka-console-consumer.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
                "--topic ecom.notification.dlq.v1 --from-beginning --property print.headers=true"
            ),
        },
    ]
    produce = {
        "topic": "ecom.orders.v1",
        "command": (
            f"{kafka_exec}/kafka-console-producer.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
            "--topic ecom.orders.v1 --property parse.key=true --property key.separator=:"
        ),
        "note": "Use a schema-valid line such as ord_3001:{\"eventType\":\"orders.order.placed.v1\"} only with a full envelope.",
    }
    acl_templates = [
        {
            "principal": "User:REPLACE_WITH_SERVICE_PRINCIPAL",
            "purpose": "producer write on a catalog topic",
            "localCommand": (
                f"{kafka_exec}/kafka-acls.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
                "--add --allow-principal User:REPLACE_WITH_SERVICE_PRINCIPAL "
                "--operation Write --topic ecom.orders.v1"
            ),
            "cloudCommandPlanOnly": (
                "confluent kafka acl create --allow --service-account "
                "REPLACE_WITH_SERVICE_ACCOUNT_ID --operation WRITE --topic ecom.orders.v1"
            ),
        },
        {
            "principal": "User:REPLACE_WITH_CONSUMER_PRINCIPAL",
            "purpose": "consumer read plus group",
            "localCommand": (
                f"{kafka_exec}/kafka-acls.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
                "--add --allow-principal User:REPLACE_WITH_CONSUMER_PRINCIPAL "
                "--operation Read --topic ecom.orders.v1 --group notification-service-ingest"
            ),
            "cloudCommandPlanOnly": (
                "confluent kafka acl create --allow --service-account "
                "REPLACE_WITH_SERVICE_ACCOUNT_ID --operation READ --topic ecom.orders.v1"
            ),
        },
    ]
    cloud_prerequisites = [
        "confluent environment list",
        "confluent environment use REPLACE_WITH_APPROVED_ENV_ID",
        "confluent kafka cluster list",
        "confluent kafka cluster use REPLACE_WITH_APPROVED_CLUSTER_ID",
        "confluent iam service-account list",
    ]
    cloud_topic_commands = [item["cloudCommandPlanOnly"] for item in topic_commands]
    cloud_subject_commands = [
        item["cloudCommandPlanOnly"] for item in subject_commands
    ]
    cloud_acl_commands = [
        item["cloudCommandPlanOnly"] for item in acl_templates
    ]
    return {
        "reference": "61",
        "executed": False,
        "localBrokerExecuted": False,
        "cloudActions": "NOT EXECUTED",
        "warning": (
            "Command plan only. Every broker, Schema Registry and Confluent Cloud "
            "command requires an approved isolated environment; cloud commands "
            "must be updated with approved identifiers before any later lab."
        ),
        "localSetup": local_setup,
        "topicCreatePlan": topic_commands,
        "topicDescribePlan": describe_commands,
        "schemaCompatibilityPlan": [
            "curl -fsS -X PUT -H 'Content-Type: application/vnd.schemaregistry.v1+json' "
            "--data '{\"compatibility\":\"BACKWARD_TRANSITIVE\"}' "
            "http://127.0.0.1:18085/config",
            "confluent schema-registry subject update --compatibility BACKWARD_TRANSITIVE "
            "--subject REPLACE_WITH_APPROVED_SUBJECT",
        ],
        "subjectRegisterPlan": subject_commands,
        "consumerGroupPlan": group_commands,
        "producePlan": produce,
        "consumePlan": local_consume,
        "aclPlan": acl_templates,
        "cloudPrerequisitesPlanOnly": cloud_prerequisites,
        "cloudTopicCommandsPlanOnly": cloud_topic_commands,
        "cloudSubjectCommandsPlanOnly": cloud_subject_commands,
        "cloudAclCommandsPlanOnly": cloud_acl_commands,
        "consoleNavigation": CONSOLE_NAVIGATION,
        "consoleNavigationPath": " → ".join(CONSOLE_NAVIGATION),
        "counts": {
            "topicsCreated": len(topic_commands),
            "subjectsRegistered": len(subject_commands),
            "consumerGroupsDescribed": len(group_commands),
            "aclTemplates": len(acl_templates),
        },
    }


def validate_cli_plan(
    plan: dict[str, Any],
    package_root: Path = PACKAGE_ROOT,
    contracts_root: Path = CONTRACTS_ROOT,
) -> list[str]:
    errors: list[str] = []
    catalog = load_catalog(package_root)
    subjects = subject_entries(load_subjects(contracts_root))
    catalog_names = {topic["name"] for topic in catalog["topics"]}
    if plan.get("executed") is not False:
        errors.append("plan must declare executed=false")
    if plan.get("cloudActions") != "NOT EXECUTED":
        errors.append("cloudActions must be NOT EXECUTED")
    if plan.get("localBrokerExecuted") is not False:
        errors.append("localBrokerExecuted must be false")
    create_topics = {item["topic"] for item in plan["topicCreatePlan"]}
    if create_topics != catalog_names:
        errors.append(
            f"topic create plan mismatch: {sorted(create_topics ^ catalog_names)}"
        )
    if len(plan["topicCreatePlan"]) != len(catalog_names):
        errors.append("topic create plan count mismatch")
    registered_subjects = {item["subject"] for item in plan["subjectRegisterPlan"]}
    if registered_subjects != set(subjects):
        errors.append("subject register plan does not match subjects.json")
    if len(plan["subjectRegisterPlan"]) != len(subjects):
        errors.append("subject register plan count mismatch")
    if len(plan["topicCreatePlan"]) != 11:
        errors.append("expected 11 topic create entries")
    if len(plan["subjectRegisterPlan"]) != 21:
        errors.append("expected 21 subject register entries")
    if plan["consoleNavigation"] != CONSOLE_NAVIGATION:
        errors.append("console navigation stages incomplete")
    for item in plan["topicCreatePlan"]:
        if "127.0.0.1" in item["localCommand"] or "0.0.0.0" in item["localCommand"]:
            errors.append(f"local topic command uses host bind address: {item['topic']}")
        if LOCAL_EXEC_BOOTSTRAP not in item["localCommand"]:
            errors.append(f"local topic command missing in-container bootstrap: {item['topic']}")
        if "localhost:9092" in item["localCommand"] or "localhost:19092" in item["localCommand"]:
            errors.append(f"local topic command uses container-unreachable host bootstrap: {item['topic']}")
        if item.get("planOnly") is not True:
            errors.append(f"topic command must be planOnly: {item['topic']}")
    for item in plan["subjectRegisterPlan"]:
        if "127.0.0.1:18085" not in item["localCommand"]:
            errors.append(f"local schema command not loopback: {item['subject']}")
        if item.get("planOnly") is not True:
            errors.append(f"schema command must be planOnly: {item['subject']}")
    all_text = repr(plan)
    for pattern in SECRET_PATTERNS:
        if pattern.search(all_text):
            errors.append(f"plan matches forbidden secret pattern: {pattern.pattern}")
    for group in plan["consumerGroupPlan"]:
        if "--dry-run" not in group["resetDryRun"]:
            errors.append(f"offset reset must be dry-run only: {group['group']}")
        if "--execute" in group["resetDryRun"]:
            errors.append(f"offset reset must not execute: {group['group']}")
    if any("--execute" in command for command in plan["cloudTopicCommandsPlanOnly"]):
        errors.append("cloud topic command must not execute")
    if "Environments" not in plan["consoleNavigation"] or "Connectors" not in plan["consoleNavigation"]:
        errors.append("console navigation missing required stages")
    return errors
````

### File 16 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/src/streaming_lab/repo_audit.py` — NEW (file 16 of 24 for reference 61)

52 static repository checks over contracts, compose, outbox producers, consumers, DLQ handling and Terraform text plus 10 recorded gaps.

````text
"""Static repository audit for reference 61 streaming contracts and services.

Reads repository files only. It does not start Docker, Kafka, Schema Registry
or any cloud client, and it records honest source/configuration gaps instead
of editing product code.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .catalog import (
    CONTRACTS_ROOT,
    FORBIDDEN_DOCUMENT_BYTES_KEYS,
    FORBIDDEN_PII_KEYS,
    PACKAGE_ROOT,
    PLATFORM_ROOT,
    WORKSPACE_ROOT,
    asyncapi_channel_names,
    subject_entries,
)

TERRAFORM_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
SERVICE_NAMES = [
    "catalog-service",
    "inventory-service",
    "invoice-service",
    "notification-service",
    "order-service",
    "payment-service",
]
CONSUMER_GROUP_EXPECTATIONS = {
    "notification-service": {
        "group": "notification-service-ingest",
        "topics": [
            "ecom.orders.v1",
            "ecom.payments.v1",
            "ecom.invoices.v1",
        ],
        "dlq": "ecom.notification.dlq.v1",
    },
    "audit-service": {
        "group": "audit-service-ingest",
        "topics": [
            "ecom.catalog.v1",
            "ecom.orders.v1",
            "ecom.inventory.v1",
            "ecom.payments.v1",
            "ecom.invoices.v1",
            "ecom.notifications.v1",
            "ecom.analytics.v1",
        ],
        "dlq": "ecom.audit.dlq.v1",
    },
}
INVOICE_STORAGE_GROUP = "invoice-service-storage-consumer"
INVOICE_STORAGE_TOPIC = "ecom.invoices.storage.v1"
INVOICE_STORAGE_DLQ = "ecom.invoices.storage.dlq.v1"

RECORDED_GAPS = [
    {
        "id": "GAP-TOPIC-IAC",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "No Terraform resources create or configure Kafka/Confluent topics, "
            "partitions, retention or cleanup policy; topic values live only in "
            "local compose defaults and this lab catalog."
        ),
        "impact": (
            "A broker could auto-create topics with unintended defaults; "
            "reference 62 must create topics from the approved catalog."
        ),
    },
    {
        "id": "GAP-ACL-IAC",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "No Terraform or repository config defines per-service service accounts, "
            "Kafka ACLs or least-privilege topic/group permissions."
        ),
        "impact": "Cloud authentication/authorization must be designed and proved in reference 62.",
    },
    {
        "id": "GAP-REPLICATION",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "Local compose uses single-node KRaft with replication factor 1 and "
            "min.insync.replicas 1; production RF/minISR exists only as a proposal."
        ),
        "impact": "Local durability/HA behavior is never claimed; cloud broker config must be verified.",
    },
    {
        "id": "GAP-AUTO-CREATE",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "contracts/compose.yaml enables KAFKA_AUTO_CREATE_TOPICS_ENABLE=true "
            "for local convenience; cloud guardrail disabling it is not enforced in repo infrastructure."
        ),
        "impact": "Approved cloud clusters must disable auto topic creation before workloads run.",
    },
    {
        "id": "GAP-RETENTION",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "Event topic retention and cleanup policies are not codified outside "
            "this lab catalog; no delete-records/replay window automation exists."
        ),
        "impact": "Replay/audit retention must be sized and approved per environment.",
    },
    {
        "id": "GAP-ANALYTICS-DLQ",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "Analytics service ProjectionEventParser skips malformed JSON records "
            "without a DLQ side output, as documented in its source comment."
        ),
        "impact": "A poison record cannot stop a partition, but it is silently dropped from analytics.",
    },
    {
        "id": "GAP-DLQ-SCHEMA",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "DLQ topics are not listed in subjects.json or AsyncAPI because they "
            "carry raw poison bytes plus dlq-* headers, not schema-valid envelopes."
        ),
        "impact": "Operators need a separate replay/quarantine procedure and validation before replay.",
    },
    {
        "id": "GAP-DLQ-NAMING",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "DLQ names are inconsistent with topic naming: ecom.notification.dlq.v1 "
            "is singular while the source topic is ecom.notifications.v1; "
            "ecom.audit.dlq.v1 has no ecom.audit.v1 source topic."
        ),
        "impact": "Operational tooling must not infer DLQ source topic from the name alone.",
    },
    {
        "id": "GAP-EXACTLY-ONCE",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "Outbox relay and consumers are at-least-once with idempotent ingestion; "
            "there are no Kafka transactions or exactly-once stream processing guarantees."
        ),
        "impact": "Duplicates are expected on crash/retry; consumers must dedupe by eventId.",
    },
    {
        "id": "GAP-COMPOSE-HEALTHCHECK",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "contracts/compose.yaml schema-registry healthcheck invokes curl, but the "
            "pinned confluentinc/cp-schema-registry:8.4.1 image does not include curl; "
            "docker compose up --wait reports the registry unhealthy even though its "
            "HTTP /subjects endpoint on 127.0.0.1:18085 returned 200. The real local "
            "loopback Kafka 4.4.0 + Schema Registry 8.4.1 drill was executed with "
            "up -d, direct HTTP readiness checks and down -v teardown; cloud registry "
            "proof remains NOT EXECUTED."
        ),
        "impact": (
            "Compose health gating is misleading until the healthcheck uses a probe "
            "present in the image; cloud Schema Registry compatibility evidence still "
            "requires approved reference 62."
        ),
    },
]


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def _service_files(platform_root: Path, filename: str) -> list[Path]:
    files = []
    for path in (platform_root / "services").rglob(filename):
        parts = path.parts
        if "src" in parts and "main" in parts and "java" in parts:
            files.append(path)
    return sorted(files)


def _schema_required_keywords(schema: dict[str, Any], keys: set[str]) -> None:
    if isinstance(schema, dict):
        if isinstance(schema.get("required"), list):
            keys.update(item for item in schema["required"] if isinstance(item, str))
        for value in schema.values():
            _schema_required_keywords(value, keys)
    elif isinstance(schema, list):
        for item in schema:
            _schema_required_keywords(item, keys)


def run_audit(
    package_root: Path = PACKAGE_ROOT,
    platform_root: Path = PLATFORM_ROOT,
    contracts_root: Path = CONTRACTS_ROOT,
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    def add(check_id: str, area: str, passed: bool, detail: str) -> None:
        checks.append(
            {
                "check_id": check_id,
                "area": area,
                "passed": bool(passed),
                "detail": detail,
            }
        )

    subjects_doc = json.loads(_read(contracts_root / "subjects.json") or "{}")
    subjects = subject_entries(subjects_doc)
    schema_dir = contracts_root / "schemas" / "events"
    schema_files = sorted(schema_dir.glob("*.json"))
    schemas = {
        path.name: json.loads(_read(path)) for path in schema_files
    }
    schema_texts = {path.name: _read(path) for path in schema_files}
    asyncapi_text = _read(contracts_root / "asyncapi" / "ecom-events.asyncapi.yaml")
    compose_text = _read(contracts_root / "compose.yaml")

    add("A01", "contracts", bool(subjects), "subjects.json parses with subjects list")
    add(
        "A02",
        "contracts",
        len(subjects) == 21,
        f"subjects count={len(subjects)}",
    )
    add(
        "A03",
        "contracts",
        subjects_doc.get("compatibility") == "BACKWARD_TRANSITIVE",
        f"root compatibility={subjects_doc.get('compatibility')}",
    )
    add(
        "A04",
        "contracts",
        bool(subjects)
        and all(
            entry.get("compatibility") == "BACKWARD_TRANSITIVE"
            for entry in subjects.values()
        ),
        "all subjects set BACKWARD_TRANSITIVE",
    )
    naming_ok = bool(subjects) and all(
        subject == f"{entry['topic']}-{entry['eventType']}-value"
        for subject, entry in subjects.items()
    )
    add("A05", "contracts", naming_ok, "subject naming is <topic>-<eventType>-value")
    add(
        "A06",
        "contracts",
        len(schema_files) == 21,
        f"schema files={len(schema_files)}",
    )
    missing_files = [
        entry["schemaFile"]
        for entry in subjects.values()
        if not (contracts_root / entry["schemaFile"]).is_file()
    ]
    add(
        "A07",
        "contracts",
        not missing_files,
        f"missing subject schema files={missing_files}",
    )
    subject_const_ok = all(
        entry["schemaFile"].split("/")[-1] in schemas
        and schemas[entry["schemaFile"].split("/")[-1]]["properties"][
            "schemaSubject"
        ].get("const")
        == subject
        for subject, entry in subjects.items()
    ) and bool(subjects)
    add(
        "A08",
        "contracts",
        subject_const_ok,
        "schemaSubject const matches subjects.json key",
    )
    event_type_ok = True
    producer_ok = True
    for subject, entry in subjects.items():
        schema = schemas.get(entry["schemaFile"].split("/")[-1])
        if not schema:
            event_type_ok = False
            producer_ok = False
            continue
        props = schema.get("properties", {})
        if props.get("eventType", {}).get("const") != entry["eventType"]:
            event_type_ok = False
        if props.get("producer", {}).get("const") != entry["producer"]:
            producer_ok = False
    add("A09", "contracts", event_type_ok, "eventType const matches subject entry")
    add("A10", "contracts", producer_ok, "producer const matches subject entry")
    distinct_topics = sorted({entry["topic"] for entry in subjects.values()})
    add(
        "A11",
        "contracts",
        len(distinct_topics) == 8,
        f"event topics in subjects={len(distinct_topics)}",
    )
    topic_pattern_ok = all(
        re.match(r"^ecom(?:\.[a-z0-9_]+)+\.v1$", topic)
        for topic in distinct_topics
    )
    add("A12", "contracts", topic_pattern_ok, "event topic names match ecom.*.v1")

    required_keys: set[str] = set()
    extra_props_ok = True
    for schema in schemas.values():
        _schema_required_keywords(schema, required_keys)
        if schema.get("additionalProperties") is not True:
            extra_props_ok = False
        payload = schema.get("properties", {}).get("payload", {})
        if payload.get("additionalProperties") is not True:
            extra_props_ok = False
    pii_required = sorted(required_keys & FORBIDDEN_PII_KEYS)
    bytes_required = sorted(required_keys & FORBIDDEN_DOCUMENT_BYTES_KEYS)
    add(
        "A13",
        "schema-safety",
        not pii_required,
        f"forbidden PII required fields={pii_required}",
    )
    add(
        "A14",
        "schema-safety",
        not bytes_required,
        f"forbidden document-bytes required fields={bytes_required}",
    )
    add(
        "A15",
        "schema-safety",
        extra_props_ok,
        "top-level and payload additionalProperties=true on all schemas",
    )

    channels = asyncapi_channel_names(contracts_root)
    add(
        "A16",
        "asyncapi",
        asyncapi_text.lstrip().startswith("asyncapi: 2.6.0"),
        "AsyncAPI version 2.6.0",
    )
    add("A17", "asyncapi", len(channels) == 8, f"channels={len(channels)}")
    add(
        "A18",
        "asyncapi",
        set(channels) == set(distinct_topics),
        "AsyncAPI channels match subject event topics",
    )
    add(
        "A19",
        "asyncapi",
        "localhost:19092" in asyncapi_text
        and "defaultContentType: application/json" in asyncapi_text,
        "AsyncAPI local server and JSON content type",
    )

    add(
        "A20",
        "compose",
        "apache/kafka:4.4.0@sha256:" in compose_text,
        "Apache Kafka 4.4.0 pinned by digest",
    )
    add(
        "A21",
        "compose",
        "confluentinc/cp-schema-registry:8.4.1@sha256:" in compose_text,
        "Confluent Schema Registry 8.4.1 pinned by digest",
    )
    add(
        "A22",
        "compose",
        "127.0.0.1:19092:9092" in compose_text
        and "127.0.0.1:18085:8081" in compose_text,
        "Kafka and Schema Registry bound to 127.0.0.1",
    )
    add(
        "A23",
        "compose",
        "KAFKA_PROCESS_ROLES: broker,controller" in compose_text,
        "single-node KRaft combined role",
    )
    add(
        "A24",
        "compose",
        'KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: "1"' in compose_text
        and 'KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR: "1"' in compose_text,
        "local internal topics replication factor 1",
    )
    add(
        "A25",
        "compose",
        'KAFKA_AUTO_CREATE_TOPICS_ENABLE: "true"' in compose_text,
        "local auto-create enabled for developer convenience; recorded as GAP-AUTO-CREATE",
    )
    add(
        "A26",
        "compose",
        compose_text.count("healthcheck:") >= 2,
        "Kafka and Schema Registry healthchecks present",
    )

    outbox_configs = _service_files(platform_root, "KafkaOutboxMessagingConfig.java")
    outbox_publishers = _service_files(platform_root, "OutboxEventPublisher.java")
    add(
        "A27",
        "producers",
        len(outbox_configs) == 6,
        f"KafkaOutboxMessagingConfig files={len(outbox_configs)}",
    )
    config_texts = [_read(path) for path in outbox_configs]
    add(
        "A28",
        "producers",
        len(config_texts) == 6
        and all('ProducerConfig.ACKS_CONFIG, "all"' in text for text in config_texts),
        "all six outbox producers use acks=all",
    )
    add(
        "A29",
        "producers",
        len(config_texts) == 6
        and all(
            'ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, "true"' in text
            for text in config_texts
        ),
        "all six outbox producers enable idempotence",
    )
    add(
        "A30",
        "producers",
        len(config_texts) == 6
        and all(
            'ProducerConfig.MAX_IN_FLIGHT_REQUESTS_PER_CONNECTION, "5"' in text
            for text in config_texts
        ),
        "all six producers keep max in-flight requests at 5",
    )
    add(
        "A31",
        "producers",
        len(config_texts) == 6
        and all(
            'ProducerConfig.DELIVERY_TIMEOUT_MS_CONFIG, "120000"' in text
            and 'ProducerConfig.REQUEST_TIMEOUT_MS_CONFIG, "30000"' in text
            for text in config_texts
        ),
        "all six producers use delivery timeout 120000 ms and request timeout 30000 ms",
    )
    outbox_yml_ok = True
    for config_path in outbox_configs:
        service = config_path.relative_to(platform_root / "services").parts[0]
        yml = _read(
            platform_root
            / "services"
            / service
            / "src"
            / "main"
            / "resources"
            / "application.yml"
        )
        if not (
            "OUTBOX_MAX_ATTEMPTS:10" in yml
            and "OUTBOX_BATCH_SIZE:50" in yml
            and "OUTBOX_SEND_TIMEOUT_MS:10000" in yml
        ):
            outbox_yml_ok = False
    add(
        "A32",
        "producers",
        outbox_yml_ok,
        "six services default outbox max attempts 10, batch 50, send timeout 10000 ms",
    )
    ddl_ok = True
    for service in [
        "inventory-service",
        "invoice-service",
        "notification-service",
        "order-service",
        "payment-service",
    ]:
        migration_dir = (
            platform_root
            / "services"
            / service
            / "src"
            / "main"
            / "resources"
            / "db"
            / "migration"
        )
        sql = _read(next(iter(sorted(migration_dir.glob("V1__*.sql"))), Path("/nonexistent")))
        required_sql = [
            "CREATE TABLE outbox",
            "event_id UUID NOT NULL UNIQUE",
            "attempts INTEGER NOT NULL DEFAULT 0",
            "last_error TEXT NULL",
            "WHERE published_at IS NULL",
        ]
        if not all(fragment in sql for fragment in required_sql):
            ddl_ok = False
    add(
        "A33",
        "producers",
        ddl_ok,
        "five SQL outbox tables have unique event_id, attempts, last_error and pending index",
    )
    catalog_repo = _read(
        platform_root
        / "services"
        / "catalog-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "catalog"
        / "outbox"
        / "CatalogOutboxRepository.java"
    )
    add(
        "A34",
        "producers",
        'conditionExpression("attribute_exists(PK) AND attribute_not_exists(PUBLISHED_AT)")'
        in catalog_repo
        and "OUTBOX#" in catalog_repo,
        "catalog DynamoDB outbox markPublished is conditional/idempotent",
    )
    publisher_texts = [_read(path) for path in outbox_publishers]
    add(
        "A35",
        "producers",
        len(publisher_texts) == 6
        and all(
            ".get(properties.getSendTimeoutMs(), TimeUnit.MILLISECONDS)" in text
            for text in publisher_texts
        ),
        "all six publishers publish synchronously with send timeout",
    )
    add(
        "A36",
        "producers",
        len(publisher_texts) == 6
        and all(
            "new ProducerRecord<>(" in text
            and "topic, message.aggregateId(), message.payloadJson()"
            in text.replace("\n", " ").replace("                ", "")
            for text in publisher_texts
        ),
        "all six publishers key records by aggregateId",
    )
    add(
        "A37",
        "producers",
        len(publisher_texts) == 6
        and all(
            'headers().add("eventId"' in text
            and 'headers().add("eventType"' in text
            and 'headers().add("traceparent"' in text
            for text in publisher_texts
        ),
        "all six publishers add eventId, eventType and traceparent headers",
    )

    consumer_expectations_ok = True
    consumer_details: dict[str, bool] = {}
    for service, expectation in CONSUMER_GROUP_EXPECTATIONS.items():
        yml = _read(
            platform_root
            / "services"
            / service
            / "src"
            / "main"
            / "resources"
            / "application.yml"
        )
        topics_line = ",".join(expectation["topics"])
        ok = (
            f"group-id: ${{KAFKA_CONSUMER_GROUP_ID:{expectation['group']}}}" in yml
            and topics_line in yml
            and expectation["dlq"] in yml
        )
        consumer_details[service] = ok
        consumer_expectations_ok = consumer_expectations_ok and ok
    add(
        "A38",
        "consumers",
        consumer_details.get("notification-service", False),
        "notification consumer defaults: group notification-service-ingest, orders/payments/invoices, DLQ",
    )
    add(
        "A39",
        "consumers",
        consumer_details.get("audit-service", False),
        "audit consumer defaults: group audit-service-ingest, seven topics, DLQ",
    )
    invoice_props = _read(
        platform_root
        / "services"
        / "invoice-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "invoice"
        / "config"
        / "InvoiceStorageEventProperties.java"
    )
    add(
        "A40",
        "consumers",
        f'groupId = "{INVOICE_STORAGE_GROUP}"' in invoice_props
        and f'topic = "{INVOICE_STORAGE_TOPIC}"' in invoice_props
        and f'dlqTopic = "{INVOICE_STORAGE_DLQ}"' in invoice_props,
        "invoice storage consumer defaults: group, topic and DLQ",
    )
    consumer_files = [
        platform_root
        / "services"
        / "notification-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "notification"
        / "consumer"
        / "NotificationEventConsumer.java",
        platform_root
        / "services"
        / "audit-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "audit"
        / "consumer"
        / "AuditEventConsumer.java",
        platform_root
        / "services"
        / "invoice-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "invoice"
        / "service"
        / "InvoiceStorageEventConsumer.java",
    ]
    consumer_texts = [_read(path) for path in consumer_files]
    add(
        "A41",
        "consumers",
        all("commitSync(Map.of(partition, nextOffset))" in text for text in consumer_texts),
        "notification, audit and invoice storage consumers manually commit offsets",
    )
    add(
        "A42",
        "consumers",
        all("consumer.seek(partition, record.offset())" in text for text in consumer_texts),
        "transient failures seek back and do not commit",
    )
    add(
        "A43",
        "consumers",
        all(
            "catch (IllegalArgumentException ex)" in text
            and "sendToDlq(record, ex)" in text
            for text in consumer_texts
        ),
        "poison IllegalArgumentException records go to DLQ",
    )
    add(
        "A44",
        "consumers",
        all(
            'dlq-error' in text
            and 'dlq-source-topic' in text
            and 'dlq-source-offset' in text
            and "record.headers().forEach(header -> dlqRecord.headers().add(header))"
            in text
            for text in consumer_texts
        ),
        "DLQ copies original headers and adds dlq-error/source metadata",
    )
    notification_service = _read(
        platform_root
        / "services"
        / "notification-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "notification"
        / "service"
        / "NotificationService.java"
    )
    audit_service = _read(
        platform_root
        / "services"
        / "audit-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "audit"
        / "service"
        / "AuditService.java"
    )
    audit_repo = _read(
        platform_root
        / "services"
        / "audit-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "audit"
        / "repository"
        / "JdbcAuditRepository.java"
    )
    add(
        "A45",
        "consumers",
        "findByEventId" in notification_service
        and "findRecordIdByEventId" in audit_service
        and "ON CONFLICT (event_id) DO NOTHING" in audit_repo,
        "notification and audit ingestion dedupe by eventId",
    )

    alerts = _read(platform_root / "platform" / "observability" / "prometheus" / "alerts.yml")
    add(
        "A46",
        "operations",
        "KafkaConsumerLagHigh" in alerts
        and "KafkaDlqMessageDetected" in alerts
        and "kafka_consumergroup_lag" in alerts,
        "Prometheus alerts cover Kafka consumer lag and DLQ messages",
    )
    tf_texts = []
    if TERRAFORM_ROOT.is_dir():
        tf_texts = [
            _read(path) for path in sorted(TERRAFORM_ROOT.rglob("*.tf"))
        ]
    terraform_all = "\n".join(tf_texts)
    add(
        "A47",
        "terraform",
        'variable "kafka_bootstrap_servers"' in terraform_all
        and 'var.kafka_bootstrap_servers != ""' in terraform_all,
        "runtime Terraform requires kafka_bootstrap_servers",
    )
    add(
        "A48",
        "terraform",
        "no localhost placeholder in ECS" in terraform_all,
        "runtime validation rejects localhost placeholder",
    )
    add(
        "A49",
        "terraform",
        not re.search(r'resource\s+"(?:confluent_|kafka_|aws_msk_)', terraform_all),
        "no Terraform-managed Kafka/Confluent topic or cluster resources exist (GAP-TOPIC-IAC)",
    )
    add(
        "A50",
        "terraform",
        not re.search(r'resource\s+"[a-z0-9_]*(?:kafka|confluent)[a-z0-9_]*_acl"', terraform_all),
        "no Terraform-managed Kafka ACL resources exist (GAP-ACL-IAC)",
    )
    ci_text = _read(platform_root / ".github" / "workflows" / "ci.yml")
    add(
        "A51",
        "ci",
        "verify-contracts.sh --with-schema-registry" in ci_text,
        "CI workflow runs contract validation with Schema Registry",
    )
    analytics_parser = _read(
        platform_root
        / "services"
        / "analytics-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "analytics"
        / "flink"
        / "ProjectionEventParser.java"
    )
    add(
        "A52",
        "source-gap",
        "Skipping malformed analytics event JSON" in analytics_parser
        and "DLQ side" in analytics_parser
        and "sendToDlq" not in analytics_parser,
        "analytics parser skips malformed records without a DLQ side output (GAP-ANALYTICS-DLQ)",
    )

    passed = sum(1 for check in checks if check["passed"])
    return {
        "reference": "61",
        "local_only": True,
        "cloud_actions": "NOT EXECUTED",
        "kafka_broker_executed": "NOT EXECUTED",
        "schema_registry_executed": "NOT EXECUTED",
        "docker_executed": "NOT EXECUTED",
        "terraform_plan_apply_destroy_executed": "NOT EXECUTED",
        "operator_local_loopback_drill": (
            "EXECUTED 2026-12-20 with Docker Compose and torn down; separate from this static audit"
        ),
        "checks_total": len(checks),
        "checks_passed": passed,
        "passed": passed == len(checks),
        "checks": checks,
        "recorded_gaps": RECORDED_GAPS,
    }
````

### File 17 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/src/streaming_lab/scenarios.py` — NEW (file 17 of 24 for reference 61)

10 deterministic in-process scenarios with 108 checks covering catalog, samples, schema evolution, partitions, rebalance, lag/replay, outbox, compaction, DLQ and CLI plan.

````text
"""Deterministic local streaming lab scenarios for reference 61.

Every scenario runs in process over an in-memory log, catalog fixtures and
rules. No Docker container, Kafka broker, Schema Registry, Confluent Cloud or
AWS API is started or contacted.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

from .catalog import (
    PACKAGE_ROOT,
    catalog_checks,
    event_topics,
    load_catalog,
    load_evolution_cases,
    load_scenarios,
    topic_map,
    validate_sample_events,
)
from .cli_plan import build_cli_plan, validate_cli_plan
from .partitions import (
    assign_range,
    assignment_summary,
    partition_for,
    verify_assignment,
)
from .pipeline import (
    EventLog,
    OutboxRow,
    compact_snapshot,
    simulate_outbox_relay,
    total_lag,
)
from .schema_tools import (
    IncompatibleSchemaError,
    check_backward_compatibility,
    validate_instance,
)


def _check(name: str, passed: bool, detail: str) -> dict[str, Any]:
    return {"name": name, "passed": bool(passed), "detail": detail}


def _result(name: str, checks: list[dict[str, Any]], details: dict[str, Any]) -> dict[str, Any]:
    return {
        "scenario": name,
        "passed": all(item["passed"] for item in checks),
        "checks": checks,
        "details": details,
    }


def _evolution_base() -> dict[str, Any]:
    return {
        "type": "object",
        "additionalProperties": True,
        "required": ["eventId", "amount", "status", "producer"],
        "properties": {
            "eventId": {"type": "string", "format": "uuid"},
            "amount": {"type": "number"},
            "status": {"type": "string", "enum": ["NEW", "PAID"]},
            "producer": {"type": "string", "const": "order-service"},
            "note": {"type": "string"},
        },
    }


def _evolution_candidate(name: str, base: dict[str, Any]) -> dict[str, Any]:
    candidate = copy.deepcopy(base)
    if name == "additive_optional_field":
        candidate["properties"]["optionalNote"] = {"type": "string"}
    elif name == "widen_string_to_string_or_null":
        candidate["properties"]["note"]["type"] = ["string", "null"]
    elif name == "add_required_field":
        candidate["properties"]["newRequired"] = {"type": "string"}
        candidate["required"].append("newRequired")
    elif name == "remove_required_field":
        candidate["required"] = [item for item in candidate["required"] if item != "status"]
    elif name == "narrow_type_to_integer":
        candidate["properties"]["amount"]["type"] = "integer"
    elif name == "change_const":
        candidate["properties"]["producer"]["const"] = "payment-service"
    elif name == "remove_enum_value":
        candidate["properties"]["status"]["enum"] = ["NEW"]
    elif name == "forbid_additional_properties":
        candidate["additionalProperties"] = False
    else:
        raise ValueError(f"unknown evolution case: {name}")
    return candidate


def scenario_catalog_integrity(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    catalog = load_catalog(package_root)
    checks = [
        _check(item.check_id, item.passed, item.detail)
        for item in catalog_checks(package_root)
    ]
    event_count = len(event_topics(catalog))
    dlq_count = len(catalog["topics"]) - event_count
    sample_count = len(
        json.loads(
            (package_root / "fixtures" / "sample_events.json").read_text(encoding="utf-8")
        )["events"]
    )
    subject_count = len(load_subjects_count(package_root))
    checks.append(_check("event_topics", event_count == 8, f"event topics={event_count}"))
    checks.append(_check("dlq_topics", dlq_count == 3, f"dlq topics={dlq_count}"))
    checks.append(
        _check("subjects", subject_count == 21, f"subjects={subject_count}")
    )
    checks.append(
        _check("sample_events", sample_count == 21, f"sample events={sample_count}")
    )
    return _result(
        "catalog_integrity",
        checks,
        {
            "event_topics": event_count,
            "dlq_topics": dlq_count,
            "subjects": subject_count,
            "sample_events": sample_count,
            "catalog_checks": 20,
        },
    )


def load_subjects_count(package_root: Path = PACKAGE_ROOT) -> list[str]:
    from .catalog import load_subjects

    return sorted(
        item["subject"] for item in load_subjects()["subjects"]
    )


def scenario_sample_event_validation(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    report = validate_sample_events(package_root)
    checks = [
        _check("events", report["events"] == 21, f"events={report['events']}"),
        _check(
            "validated",
            report["validated"] == 21,
            f"validated={report['validated']}",
        ),
        _check(
            "schema_failures",
            len(report["errors"]) == 0,
            f"schema failures={len(report['errors'])}: {report['errors'][:3]}",
        ),
        _check(
            "pii_document_keys",
            len(report["pii_hits"]) == 0,
            f"forbidden keys={report['pii_hits'][:5]}",
        ),
    ]
    return _result(
        "sample_event_validation",
        checks,
        {
            "events": report["events"],
            "validated": report["validated"],
            "schema_failures": len(report["errors"]),
            "pii_document_keys": len(report["pii_hits"]),
            "subjects": report["subjects"],
        },
    )


def scenario_schema_evolution(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_evolution_cases(package_root)
    base = _evolution_base()
    old_instance = {
        "eventId": "88888888-8888-4888-8888-888888888801",
        "amount": 12.5,
        "status": "PAID",
        "producer": "order-service",
        "note": "kept",
        "extra": "kept",
    }
    base_errors = validate_instance(old_instance, base)
    checks: list[dict[str, Any]] = []
    case_details: list[dict[str, Any]] = []
    compatible_count = 0
    breaking_count = 0
    for case in config["cases"]:
        name = case["name"]
        expected = case["expected"]
        candidate = _evolution_candidate(name, base)
        compatibility = check_backward_compatibility(base, candidate)
        actual = "COMPATIBLE" if compatibility.compatible else "BREAKING"
        old_valid = not validate_instance(old_instance, candidate)
        registry = InMemoryRegistryProbe()
        registry.register("lab.evolution-probe-value", base)
        registry_accepted = True
        registry_reasons: tuple[str, ...] = ()
        try:
            registry.register("lab.evolution-probe-value", candidate)
        except IncompatibleSchemaError as exc:
            registry_accepted = False
            registry_reasons = exc.reasons
        registry_versions = registry.versions("lab.evolution-probe-value")
        expected_old_valid = expected == "COMPATIBLE"
        expected_versions = 2 if expected == "COMPATIBLE" else 1
        passed = (
            actual == expected
            and old_valid == expected_old_valid
            and registry_accepted == (expected == "COMPATIBLE")
            and registry_versions == expected_versions
        )
        if actual == "COMPATIBLE":
            compatible_count += 1
        else:
            breaking_count += 1
        detail = (
            f"actual={actual} old_instance_valid={old_valid} "
            f"registry_versions={registry_versions}"
        )
        checks.append(_check(name, passed, detail))
        case_details.append(
            {
                "name": name,
                "expected": expected,
                "actual": actual,
                "old_instance_valid_under_candidate": old_valid,
                "reasons": list(compatibility.reasons),
                "registry_accepted": registry_accepted,
                "registry_reasons": list(registry_reasons),
                "registry_versions_after": registry_versions,
            }
        )
    checks.append(
        _check(
            "counts",
            compatible_count == 3 and breaking_count == 5,
            f"compatible={compatible_count} breaking={breaking_count}",
        )
    )
    return _result(
        "schema_evolution",
        checks,
        {
            "base_instance_valid": not base_errors,
            "cases": case_details,
            "compatible": compatible_count,
            "breaking": breaking_count,
            "registry_versions_after_compatible": 2,
            "registry_versions_after_breaking": 1,
        },
    )


class InMemoryRegistryProbe:
    """Small local alias to keep scenario code readable."""

    def __init__(self) -> None:
        from .schema_tools import InMemorySchemaRegistry

        self._registry = InMemorySchemaRegistry("BACKWARD_TRANSITIVE")

    def register(self, subject: str, schema: dict[str, Any]) -> int:
        return self._registry.register(subject, schema)

    def versions(self, subject: str) -> int:
        return self._registry.versions(subject)


def scenario_partition_ordering(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["partition_ordering"]
    topic = config["topic"]
    partitions = config["partitions"]
    keys = config["keys"]
    events_per_key = config["eventsPerKey"]
    log = EventLog()
    log.ensure_topic(topic, partitions)
    for key in keys:
        for sequence in range(events_per_key):
            log.append(
                topic,
                key,
                json.dumps({"key": key, "sequence": sequence}),
                partitions=partitions,
            )
    records = log.records(topic)
    partitions_by_key: dict[str, int] = {}
    sequences_by_key: dict[str, list[int]] = {}
    offsets_by_partition: dict[int, list[int]] = {}
    partition_function_matches = True
    for record in records:
        partitions_by_key.setdefault(record.key, record.partition)
        sequences_by_key.setdefault(record.key, []).append(
            json.loads(record.value)["sequence"]
        )
        offsets_by_partition.setdefault(record.partition, []).append(record.offset)
        expected_partition = partition_for(record.key, partitions)
        partition_function_matches = (
            partition_function_matches and expected_partition == record.partition
        )
    same_key_same_partition = all(
        len({record.partition for record in records if record.key == key}) == 1
        for key in keys
    )
    per_key_order = all(
        sequences_by_key.get(key) == list(range(events_per_key)) for key in keys
    )
    offsets_contiguous = all(
        offsets == list(range(len(offsets)))
        for offsets in offsets_by_partition.values()
    )
    checks = [
        _check("total_records", len(records) == 15, f"records={len(records)}"),
        _check(
            "same_key_same_partition",
            same_key_same_partition,
            f"partitions_by_key={partitions_by_key}",
        ),
        _check("per_key_order", per_key_order, f"sequences={sequences_by_key}"),
        _check(
            "offsets_contiguous",
            offsets_contiguous,
            f"offset_ranges={ {p: [min(v), max(v)] for p, v in offsets_by_partition.items()} }",
        ),
        _check(
            "key_count",
            len(keys) == 3 and len(set(keys)) == 3,
            f"keys={keys}",
        ),
        _check(
            "partition_function_matches",
            partition_function_matches,
            "murmur2 partition matches stored partition for every record",
        ),
    ]
    return _result(
        "partition_ordering",
        checks,
        {
            "topic": topic,
            "partitions": partitions,
            "records": len(records),
            "key_count": len(keys),
            "partitions_by_key": partitions_by_key,
            "offsets_contiguous": offsets_contiguous,
            "same_key_same_partition": same_key_same_partition,
            "per_key_order_preserved": per_key_order,
        },
    )


def scenario_consumer_rebalance(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["consumer_rebalance"]
    topic = config["topic"]
    partitions = config["partitions"]
    counts = config["consumerCounts"]
    per_partition = config["recordsPerPartition"]
    log = EventLog()
    log.ensure_topic(topic, partitions)
    for index in range(partitions * per_partition):
        log.append(
            topic,
            f"key-{index}",
            json.dumps({"index": index}),
            partition=index % partitions,
            partitions=partitions,
        )
    checks: list[dict[str, Any]] = []
    plan_details: dict[str, Any] = {}
    for count in counts:
        members = [f"consumer-{index}" for index in range(count)]
        assignment = assign_range(range(partitions), members)
        errors = verify_assignment(assignment, partitions)
        sizes = assignment_summary(assignment)
        expected_size = partitions // count
        consumed = sum(
            len(log.partition_records(topic, partition))
            for parts in assignment.values()
            for partition in parts
        )
        balanced = max(sizes.values()) - min(sizes.values()) <= 1
        checks.append(
            _check(
                f"coverage_{count}",
                not errors,
                f"consumers={count} assignment_errors={errors}",
            )
        )
        checks.append(
            _check(
                f"balance_{count}",
                balanced and all(size == expected_size for size in sizes.values()),
                f"consumers={count} sizes={sizes} expected_each={expected_size}",
            )
        )
        checks.append(
            _check(
                f"consumed_{count}",
                consumed == partitions * per_partition,
                f"consumers={count} consumed={consumed}",
            )
        )
        plan_details[f"consumers_{count}"] = {
            "assignment": assignment,
            "sizes": sizes,
            "consumed": consumed,
            "errors": errors,
        }
    rebalance_assignment = assign_range(range(partitions), [f"consumer-{i}" for i in range(3)])
    rebalance_errors = verify_assignment(rebalance_assignment, partitions)
    committed = {partition: per_partition for partition in range(partitions)}
    end_offsets = log.end_offsets(topic)
    lag_after_rebalance = total_lag(end_offsets, committed)
    checks.append(
        _check(
            "rebalance_partition_offsets_preserved",
            not rebalance_errors and lag_after_rebalance == 0,
            f"assignment_errors={rebalance_errors} lag={lag_after_rebalance}",
        )
    )
    checks.append(
        _check(
            "partition_records",
            all(
                log.end_offset(topic, partition) == per_partition
                for partition in range(partitions)
            ),
            f"per_partition_records={per_partition}",
        )
    )
    return _result(
        "consumer_rebalance",
        checks,
        {
            "topic": topic,
            "partitions": partitions,
            "records": partitions * per_partition,
            "configurations": plan_details,
            "rebalance_assignment_3": rebalance_assignment,
            "lag_after_rebalance": lag_after_rebalance,
            "expected_sizes": {"2": 6, "3": 4, "4": 3},
        },
    )


def _round_robin_records(log: EventLog, topic: str, limit: int) -> list[Any]:
    cursors = {partition: 0 for partition in range(log.partitions(topic))}
    delivered: list[Any] = []
    while len(delivered) < limit:
        progressed = False
        for partition in range(log.partitions(topic)):
            if len(delivered) >= limit:
                break
            if cursors[partition] < log.end_offset(topic, partition):
                record = log.fetch(topic, partition, cursors[partition], 1)[0]
                cursors[partition] += 1
                delivered.append(record)
                progressed = True
        if not progressed:
            break
    return delivered


def scenario_offset_lag_replay(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["offset_lag_replay"]
    topic = "ecom.orders.v1"
    partitions = config["partitions"]
    produced = config["eventsProduced"]
    attempts_target = config["consumeBatch"] * config["consumeCycles"]
    poison_indexes = {40, 120}
    log = EventLog()
    log.ensure_topic(topic, partitions)
    for index in range(produced):
        event_id = f"evt-{index:04d}"
        log.append(
            topic,
            f"ord-{index % 120:03d}",
            json.dumps({"eventId": event_id, "sequence": index}),
            headers={"eventId": event_id, "eventType": "orders.order.placed.v1"},
            partitions=partitions,
        )
    end_offsets = log.end_offsets(topic)
    unique_needed = attempts_target - config["duplicateDeliveries"]
    unique_records = _round_robin_records(log, topic, unique_needed)
    attempts: list[tuple[str, Any]] = []
    for index, record in enumerate(unique_records):
        if index in {50, 100, 150}:
            attempts.append(("duplicate", unique_records[index - 15]))
        attempts.append(("unique", record))
    committed = {partition: 0 for partition in range(partitions)}
    seen_event_ids: set[str] = set()
    ingested = 0
    duplicates_ignored = 0
    poison_dead_lettered = 0
    for kind, record in attempts:
        if kind == "duplicate":
            event_id = record.headers["eventId"]
            if event_id in seen_event_ids:
                duplicates_ignored += 1
            continue
        unique_index = json.loads(record.value)["sequence"]
        if unique_index in poison_indexes:
            poison_dead_lettered += 1
            committed[record.partition] = max(
                committed[record.partition], record.offset + 1
            )
            continue
        event_id = record.headers["eventId"]
        if event_id not in seen_event_ids:
            seen_event_ids.add(event_id)
            ingested += 1
        committed[record.partition] = max(
            committed[record.partition], record.offset + 1
        )
    lag = total_lag(end_offsets, committed)
    committed_after_cycles = sum(committed.values())
    # Replay from offset zero with the existing idempotent sink.
    replay_committed = {partition: 0 for partition in range(partitions)}
    replay_ingested_new = 0
    replay_duplicates_ignored = 0
    for partition in range(partitions):
        for record in log.partition_records(topic, partition):
            event_id = record.headers["eventId"]
            if event_id in seen_event_ids:
                replay_duplicates_ignored += 1
            else:
                seen_event_ids.add(event_id)
                replay_ingested_new += 1
            replay_committed[partition] = record.offset + 1
    replay_lag = total_lag(end_offsets, replay_committed)
    checks = [
        _check("produced", log.total_records(topic) == produced, f"records={log.total_records(topic)}"),
        _check(
            "unique_delivered",
            len(unique_records) == unique_needed,
            f"unique={len(unique_records)} needed={unique_needed}",
        ),
        _check(
            "attempts_with_duplicates",
            len(attempts) == attempts_target,
            f"attempts={len(attempts)} target={attempts_target}",
        ),
        _check(
            "committed_after_cycles",
            committed_after_cycles == unique_needed,
            f"committed={committed_after_cycles}",
        ),
        _check(
            "lag_after_cycles",
            lag == produced - unique_needed,
            f"lag={lag} expected={produced - unique_needed}",
        ),
        _check("ingested", ingested == 195, f"ingested={ingested}"),
        _check(
            "duplicates_ignored",
            duplicates_ignored == 3,
            f"duplicates_ignored={duplicates_ignored}",
        ),
        _check(
            "poison_dead_lettered",
            poison_dead_lettered == 2,
            f"poison_dead_lettered={poison_dead_lettered}",
        ),
        _check(
            "poison_offsets_committed",
            poison_dead_lettered == 2 and committed_after_cycles == unique_needed,
            "poison records were counted in committed offsets",
        ),
        _check("replay_lag", replay_lag == 0, f"replay_lag={replay_lag}"),
        _check(
            "replay_ingested_new",
            replay_ingested_new == produced - ingested,
            f"replay_ingested_new={replay_ingested_new}",
        ),
        _check(
            "replay_duplicates_ignored",
            replay_duplicates_ignored == ingested,
            f"replay_duplicates_ignored={replay_duplicates_ignored}",
        ),
        _check(
            "replay_total_unique",
            len(seen_event_ids) == produced,
            f"unique_ingested_total={len(seen_event_ids)}",
        ),
    ]
    return _result(
        "offset_lag_replay",
        checks,
        {
            "produced": produced,
            "attempts": len(attempts),
            "unique_delivered": len(unique_records),
            "committed_after_eight_cycles": committed_after_cycles,
            "lag_after_eight_cycles": lag,
            "ingested": ingested,
            "duplicates_ignored": duplicates_ignored,
            "poison_dead_lettered": poison_dead_lettered,
            "replay_lag": replay_lag,
            "replay_ingested_new": replay_ingested_new,
            "replay_duplicates_ignored": replay_duplicates_ignored,
            "replay_total_unique": len(seen_event_ids),
        },
    )


def scenario_outbox_relay_retry(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["outbox_relay_retry"]
    row_count = config["rows"]
    batch_size = config["batchSize"]
    max_attempts = config["maxAttempts"]
    transient_rows = config["transientFailureRows"]
    crash_rows = config["crashAfterAckRows"]
    permanent_rows = config["permanentFailureRows"]
    log = EventLog()
    rows: list[OutboxRow] = []
    topics = ["ecom.orders.v1", "ecom.payments.v1"]
    for row_id in range(1, row_count + 1):
        topic = topics[(row_id - 1) % 2]
        rows.append(
            OutboxRow(
                row_id=row_id,
                event_id=f"evt-row-{row_id:02d}",
                topic=topic,
                key=f"order-{row_id % 4}",
                value=json.dumps({"rowId": row_id, "eventId": f"evt-row-{row_id:02d}"}),
            )
        )
    metrics = simulate_outbox_relay(
        log,
        rows,
        transient_failures={row_id: 2 for row_id in range(1, transient_rows + 1)},
        crash_after_ack_rows=set(range(4, 4 + crash_rows)),
        permanent_fail_rows=set(range(6, 6 + permanent_rows)),
        batch_size=batch_size,
        max_attempts=max_attempts,
        topic_partitions={"ecom.orders.v1": 12, "ecom.payments.v1": 12},
    )
    duplicate_events = [
        record.headers["eventId"]
        for topic in log.topics()
        for record in log.records(topic)
    ]
    counts: dict[str, int] = {}
    for event_id in duplicate_events:
        counts[event_id] = counts.get(event_id, 0) + 1
    duplicated_ids = sorted(key for key, count in counts.items() if count > 1)
    checks = [
        _check("rows_total", metrics["rows_total"] == 12, f"rows={metrics['rows_total']}"),
        _check(
            "published_rows",
            metrics["published_rows"] == 11,
            f"published={metrics['published_rows']}",
        ),
        _check(
            "dead_letter_rows",
            metrics["dead_letter_rows"] == 1
            and metrics["dead_letter_row_ids"] == [6],
            f"dead_letter_rows={metrics['dead_letter_row_ids']}",
        ),
        _check(
            "duplicate_events",
            metrics["duplicate_events"] == 2 and duplicated_ids == ["evt-row-04", "evt-row-05"],
            f"duplicate_event_ids={duplicated_ids}",
        ),
        _check(
            "broker_records",
            metrics["broker_records"] == 13,
            f"broker_records={metrics['broker_records']}",
        ),
        _check("cycles", metrics["cycles"] == 10, f"cycles={metrics['cycles']}"),
        _check(
            "total_attempts",
            metrics["total_attempts"] == 29,
            f"total_attempts={metrics['total_attempts']}",
        ),
        _check(
            "transient_row_attempts",
            all(metrics["row_attempts"][row] == 3 for row in (1, 2, 3)),
            f"row_attempts={metrics['row_attempts']}",
        ),
        _check(
            "crash_row_attempts",
            all(metrics["row_attempts"][row] == 2 for row in (4, 5)),
            f"row_attempts={metrics['row_attempts']}",
        ),
        _check(
            "permanent_row_state",
            metrics["row_attempts"][6] == 10
            and metrics["row_published"][6] is False
            and "broker rejection" in metrics["row_last_error"][6],
            f"row6_attempts={metrics['row_attempts'][6]} last_error={metrics['row_last_error'][6]}",
        ),
        _check(
            "published_rows_clean",
            all(
                metrics["row_published"][row] is True
                and row not in metrics["row_last_error"]
                for row in range(1, 13)
                if row != 6
            ),
            "published rows have no lingering last_error",
        ),
        _check(
            "duplicates_same_event_id",
            metrics["unique_published_events"] == 11
            and metrics["broker_records"] - metrics["unique_published_events"] == 2,
            f"unique_events={metrics['unique_published_events']} records={metrics['broker_records']}",
        ),
    ]
    return _result(
        "outbox_relay_retry",
        checks,
        {
            "rows_total": metrics["rows_total"],
            "published_rows": metrics["published_rows"],
            "dead_letter_rows": metrics["dead_letter_rows"],
            "dead_letter_row_ids": metrics["dead_letter_row_ids"],
            "duplicate_events": metrics["duplicate_events"],
            "duplicate_event_ids": duplicated_ids,
            "broker_records": metrics["broker_records"],
            "unique_published_events": metrics["unique_published_events"],
            "cycles": metrics["cycles"],
            "total_attempts": metrics["total_attempts"],
            "max_observed_attempts": metrics["max_observed_attempts"],
        },
    )


def scenario_compaction_tombstone(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["compaction_tombstone"]
    key_count = config["keys"]
    updates = config["updatesPerKey"]
    tombstones_requested = config["tombstoneKeys"]
    topic = "lab.compacted.v1"
    partitions = 3
    log = EventLog()
    log.ensure_topic(topic, partitions)
    for key_index in range(key_count):
        key = f"key-{key_index}"
        for sequence in range(updates):
            log.append(
                topic,
                key,
                f"value-{sequence}",
                partition=partition_for(key, partitions),
                partitions=partitions,
            )
    for index in range(tombstones_requested):
        key = f"key-{index}"
        log.append(
            topic,
            key,
            "",
            partition=partition_for(key, partitions),
            partitions=partitions,
            tombstone=True,
        )
    raw_records = log.records(topic)
    snapshot = compact_snapshot(raw_records)
    compacted_keys = sorted(record.key for record in snapshot["compacted"])
    latest_values = {
        key: record.value for key, record in snapshot["latest_by_key"].items()
    }
    catalog = load_catalog(package_root)
    catalog_topics = topic_map(catalog)
    all_delete = all(
        topic_entry["cleanupPolicy"] == "delete"
        for topic_entry in catalog["topics"]
    )
    checks = [
        _check(
            "raw_records",
            len(raw_records) == 19,
            f"raw_records={len(raw_records)}",
        ),
        _check(
            "compacted_records",
            len(snapshot["compacted"]) == 5,
            f"compacted_records={len(snapshot['compacted'])}",
        ),
        _check(
            "tombstone_removed",
            snapshot["tombstones"] == ["key-0"]
            and "key-0" not in compacted_keys,
            f"tombstones={snapshot['tombstones']} keys={compacted_keys}",
        ),
        _check(
            "latest_values",
            all(value == f"value-{updates - 1}" for value in latest_values.values())
            and len(latest_values) == 5,
            f"latest_values={latest_values}",
        ),
        _check(
            "log_not_mutated",
            log.total_records(topic) == 19,
            f"log_records_after_view={log.total_records(topic)}",
        ),
        _check(
            "catalog_uses_delete",
            all_delete,
            "all catalog topics use delete cleanup policy",
        ),
        _check(
            "synthetic_topic_not_cataloged",
            topic not in catalog_topics,
            f"{topic} is simulator-only and not an ecom catalog topic",
        ),
    ]
    return _result(
        "compaction_tombstone",
        checks,
        {
            "raw_records": len(raw_records),
            "compacted_records": len(snapshot["compacted"]),
            "compacted_keys": compacted_keys,
            "tombstone_keys": snapshot["tombstones"],
            "latest_values": latest_values,
            "catalog_event_topics_use_delete": all_delete,
            "synthetic_topic_cataloged": topic in catalog_topics,
        },
    )


def scenario_dlq_replay(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["dlq_replay"]
    record_count = config["records"]
    poison_indexes = set(config["poisonIndexes"])
    transient_indexes = set(config["transientIndexes"])
    topic = "ecom.orders.v1"
    dlq_topic = "ecom.notification.dlq.v1"
    records: list[dict[str, Any]] = []
    for index in range(record_count):
        headers = {
            "eventId": f"evt-dlq-{index:02d}",
            "eventType": "orders.order.placed.v1",
            "correlationId": f"corr-dlq-{index:02d}",
        }
        if index == 2:
            value = "{not-json"
        elif index == 5:
            value = json.dumps({"eventId": f"evt-dlq-{index:02d}", "eventType": "orders.order.placed.v1"})
        else:
            value = json.dumps(
                {
                    "eventId": f"evt-dlq-{index:02d}",
                    "eventType": "orders.order.placed.v1",
                    "payload": {"index": index},
                }
            )
        records.append(
            {
                "index": index,
                "key": f"order-{index % 3}",
                "value": value,
                "headers": headers,
            }
        )
    dlq_messages: list[dict[str, Any]] = []
    seen_event_ids: set[str] = set()
    committed = 0
    ingested = 0
    dead_lettered = 0
    seek_offset: int | None = None
    transient_failed_once = False
    while committed < len(records):
        record = records[committed]
        index = record["index"]
        if index in transient_indexes and not transient_failed_once:
            transient_failed_once = True
            seek_offset = committed
            break
        if index in poison_indexes:
            error = (
                "IllegalArgumentException: malformed JSON"
                if index == 2
                else "IllegalArgumentException: missing payload"
            )
            dlq_headers = dict(record["headers"])
            dlq_headers["dlq-error"] = error
            dlq_headers["dlq-source-topic"] = topic
            dlq_headers["dlq-source-offset"] = str(committed)
            dlq_messages.append(
                {
                    "key": record["key"],
                    "value": record["value"],
                    "headers": dlq_headers,
                    "replayable": index == 5,
                }
            )
            dead_lettered += 1
            committed += 1
            continue
        event_id = record["headers"]["eventId"]
        if event_id not in seen_event_ids:
            seen_event_ids.add(event_id)
            ingested += 1
        committed += 1
    cycle1_committed = committed
    cycle1_ingested = ingested
    cycle1_dlq = dead_lettered
    cycle1_lag = record_count - committed
    # Second poll cycle resumes after the transient seek.
    while committed < len(records):
        record = records[committed]
        event_id = record["headers"]["eventId"]
        if event_id not in seen_event_ids:
            seen_event_ids.add(event_id)
            ingested += 1
        committed += 1
    cycle2_committed = committed
    cycle2_ingested = ingested
    cycle2_lag = record_count - committed
    # Replay one fixed DLQ record into the source topic.
    replay_appended = 0
    remaining_dlq = len(dlq_messages)
    for message in dlq_messages:
        if not message["replayable"]:
            continue
        replayed = {
            "index": len(records),
            "key": message["key"],
            "value": json.dumps(
                {
                    "eventId": message["headers"]["eventId"],
                    "eventType": "orders.order.placed.v1",
                    "payload": {"index": 5, "replayed": True},
                }
            ),
            "headers": {
                "eventId": message["headers"]["eventId"],
                "eventType": message["headers"]["eventType"],
                "correlationId": message["headers"]["correlationId"],
            },
        }
        records.append(replayed)
        replay_appended += 1
        remaining_dlq -= 1
    while committed < len(records):
        record = records[committed]
        event_id = record["headers"]["eventId"]
        if event_id not in seen_event_ids:
            seen_event_ids.add(event_id)
            ingested += 1
        committed += 1
    final_lag = len(records) - committed
    header_ok = all(
        "dlq-error" in message["headers"]
        and message["headers"]["dlq-source-topic"] == topic
        and "dlq-source-offset" in message["headers"]
        and "eventId" in message["headers"]
        and "eventType" in message["headers"]
        and "correlationId" in message["headers"]
        for message in dlq_messages
    )
    checks = [
        _check(
            "cycle1_committed",
            cycle1_committed == 6,
            f"committed={cycle1_committed}",
        ),
        _check("cycle1_lag", cycle1_lag == 2, f"lag={cycle1_lag}"),
        _check("cycle1_dlq", cycle1_dlq == 2, f"dlq={cycle1_dlq}"),
        _check(
            "cycle1_ingested",
            cycle1_ingested == 4,
            f"ingested={cycle1_ingested}",
        ),
        _check(
            "transient_seek",
            seek_offset == 6 and transient_failed_once,
            f"seek_offset={seek_offset}",
        ),
        _check(
            "dlq_headers_complete",
            header_ok,
            f"dlq_headers={[sorted(message['headers']) for message in dlq_messages]}",
        ),
        _check(
            "dlq_original_headers_copied",
            all(
                message["headers"].get("correlationId")
                == f"corr-dlq-{int(message['headers']['dlq-source-offset']):02d}"
                for message in dlq_messages
            ),
            "correlationId copied from source record",
        ),
        _check(
            "cycle2_committed_lag",
            cycle2_committed == 8 and cycle2_lag == 0,
            f"committed={cycle2_committed} lag={cycle2_lag}",
        ),
        _check(
            "cycle2_ingested",
            cycle2_ingested == 6,
            f"ingested={cycle2_ingested}",
        ),
        _check(
            "replay_appended",
            replay_appended == 1,
            f"replay_appended={replay_appended}",
        ),
        _check(
            "replay_ingested",
            ingested == 7 and final_lag == 0,
            f"ingested={ingested} final_lag={final_lag}",
        ),
        _check(
            "dlq_remaining",
            remaining_dlq == 1,
            f"remaining_dlq={remaining_dlq} (malformed JSON quarantined)",
        ),
    ]
    return _result(
        "dlq_replay",
        checks,
        {
            "records": record_count,
            "cycle1_committed": cycle1_committed,
            "cycle1_lag": cycle1_lag,
            "cycle1_ingested": cycle1_ingested,
            "cycle1_dlq": cycle1_dlq,
            "seek_offset": seek_offset,
            "cycle2_committed": cycle2_committed,
            "cycle2_lag": cycle2_lag,
            "cycle2_ingested": cycle2_ingested,
            "replay_appended": replay_appended,
            "final_committed": committed,
            "final_lag": final_lag,
            "final_ingested": ingested,
            "remaining_dlq": remaining_dlq,
            "dlq_topic_plan": dlq_topic,
            "dlq_headers_sample": sorted(dlq_messages[0]["headers"]) if dlq_messages else [],
        },
    )


def scenario_cli_plan(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["cli_plan"]
    plan = build_cli_plan(package_root)
    errors = validate_cli_plan(plan, package_root)
    counts = plan["counts"]
    checks = [
        _check(
            "topic_commands",
            counts["topicsCreated"] == config["expectedTopicCommands"] == 11,
            f"topics={counts['topicsCreated']}",
        ),
        _check(
            "subject_commands",
            counts["subjectsRegistered"] == config["expectedSubjectCommands"] == 21,
            f"subjects={counts['subjectsRegistered']}",
        ),
        _check(
            "consumer_groups",
            counts["consumerGroupsDescribed"] == 3,
            f"groups={counts['consumerGroupsDescribed']}",
        ),
        _check(
            "acl_templates",
            counts["aclTemplates"] == 2,
            f"acl_templates={counts['aclTemplates']}",
        ),
        _check("not_executed", plan["executed"] is False and plan["localBrokerExecuted"] is False, "plan only"),
        _check(
            "cloud_not_executed",
            plan["cloudActions"] == "NOT EXECUTED",
            f"cloudActions={plan['cloudActions']}",
        ),
        _check(
            "console_navigation",
            plan["consoleNavigationPath"]
            == "Environments → Cluster → Topics → Messages → Schema → Consumers → ACLs → Connectors",
            plan["consoleNavigationPath"],
        ),
        _check(
            "local_loopback_only",
            all(
                ("kafka:29092" in item["localCommand"])
                or ("localhost" in item["localCommand"])
                or ("127.0.0.1" in item["localCommand"])
                for item in plan["topicCreatePlan"]
            )
            and all(
                "127.0.0.1:18085" in item["localCommand"]
                for item in plan["subjectRegisterPlan"]
            ),
            "local plan targets in-container compose broker (kafka:29092) or loopback broker/registry only",
        ),
        _check(
            "cloud_commands_plan_only",
            all(
                "REPLACE_WITH_" in item
                for item in plan["cloudPrerequisitesPlanOnly"]
                if " use " in item
            )
            and all(
                "REPLACE_WITH_" in item for item in plan["cloudAclCommandsPlanOnly"]
            )
            and len(plan["cloudTopicCommandsPlanOnly"]) == 11
            and len(plan["cloudSubjectCommandsPlanOnly"]) == 21,
            "approval-gated cloud commands are plan-only templates with placeholders",
        ),
        _check(
            "plan_validation",
            not errors,
            f"validation_errors={errors}",
        ),
    ]
    return _result(
        "cli_plan",
        checks,
        {
            "counts": counts,
            "executed": plan["executed"],
            "localBrokerExecuted": plan["localBrokerExecuted"],
            "cloud_actions": plan["cloudActions"],
            "console_navigation": plan["consoleNavigationPath"],
            "validation_errors": errors,
            "cloud_topic_commands": len(plan["cloudTopicCommandsPlanOnly"]),
            "cloud_subject_commands": len(plan["cloudSubjectCommandsPlanOnly"]),
        },
    )


SCENARIOS = [
    ("catalog_integrity", scenario_catalog_integrity),
    ("sample_event_validation", scenario_sample_event_validation),
    ("schema_evolution", scenario_schema_evolution),
    ("partition_ordering", scenario_partition_ordering),
    ("consumer_rebalance", scenario_consumer_rebalance),
    ("offset_lag_replay", scenario_offset_lag_replay),
    ("outbox_relay_retry", scenario_outbox_relay_retry),
    ("compaction_tombstone", scenario_compaction_tombstone),
    ("dlq_replay", scenario_dlq_replay),
    ("cli_plan", scenario_cli_plan),
]


def run_all_scenarios(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    results = []
    for name, function in SCENARIOS:
        results.append(function(package_root))
    passed = sum(1 for item in results if item["passed"])
    return {
        "reference": "61",
        "local_only": True,
        "cloud_actions": "NOT EXECUTED",
        "kafka_broker_executed": "NOT EXECUTED",
        "schema_registry_executed": "NOT EXECUTED",
        "confluent_cloud_executed": "NOT EXECUTED",
        "docker_executed": "NOT EXECUTED",
        "scenario_count": len(results),
        "scenarios_passed": passed,
        "checks_total": sum(len(item["checks"]) for item in results),
        "checks_passed": sum(
            1 for item in results for check in item["checks"] if check["passed"]
        ),
        "overall_passed": passed == len(results),
        "scenarios": results,
    }
````

### File 18 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/scripts/scan_project.py` — NEW (file 18 of 24 for reference 61)

package text scanner for secrets, state/DB/cache/log residue, task markers and suppressions.

````text
#!/usr/bin/env python3
"""Offline secret/marker/residue scan for the reference 61 streaming lab.

Teaching guardrail only, not a full secret scanner. Scans the package by
default, skips cache directories, forbids state/plan/tfvars/backend/DB/cache
residue and never calls a broker, Schema Registry, Confluent Cloud or AWS.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
DEFAULT_ROOTS = [PROJECT_ROOT]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".terraform"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".txt", ".yml", ".yaml", ".toml", ".cfg",
    ".ini", ".gitignore", ".tf", "",
}
FORBIDDEN_NAMES = {
    "terraform.tfstate",
    "terraform.tfplan",
    "backend.hcl",
    "terraform.tfvars",
}
FORBIDDEN_SUFFIXES = {
    ".sqlite", ".sqlite3", ".db", ".db-wal", ".db-shm", ".sqlite-wal",
    ".sqlite-shm", ".tfstate", ".tfplan", ".pyc", ".pyo", ".log", ".pem",
    ".key", ".p12", ".jks",
}
MAX_FILE_BYTES = 1_000_000

# Fragments prevent the scanner from matching its own patterns.
FORBIDDEN_PATTERNS = [
    ("task marker", re.compile("TO" + "DO|FIX" + "ME|HA" + "CK")),
    (
        "lint/type suppression",
        re.compile(
            "#\\s*no" + "qa\\b|#\\s*type:\\s*" + "ignore\\b|@Suppress" + "Warnings"
        ),
    ),
    ("AWS access key id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GCP API key", re.compile(r"\b" + "AI" + r"za[0-9A-Za-z_-]{35}\b")),
    ("GCP OAuth access token", re.compile(r"\b" + "ya" + r"29\.[0-9A-Za-z_-]{20,}\b")),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
    (
        "Confluent cluster id",
        re.compile(r"\blkc-[a-z0-9]{4,}\b"),
    ),
    (
        "hardcoded secret assignment",
        re.compile(
            r"(?i)\b(password|passwd|secret|client_secret|api_key|sasl_password|"
            r"bootstrap\.servers)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"
        ),
    ),
]


def main() -> int:
    roots = (
        [Path(arg).resolve() for arg in sys.argv[1:]]
        if len(sys.argv) > 1
        else [path.resolve() for path in DEFAULT_ROOTS]
    )
    missing = [str(root) for root in roots if not root.is_dir()]
    if missing:
        print(f"scan root not found: {missing}", file=sys.stderr)
        return 2
    findings: list[str] = []
    scanned = 0
    self_path = Path(__file__).resolve()
    for project_root in roots:
        for path in sorted(project_root.rglob("*")):
            relative_parts = path.relative_to(project_root).parts
            if any(part in SKIP_DIRS for part in relative_parts):
                continue
            if path.resolve() == self_path:
                continue
            if path.name in FORBIDDEN_NAMES or any(
                path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES
            ):
                findings.append(
                    f"{path.relative_to(WORKSPACE_ROOT)}: forbidden DB/state/cache/secret file"
                )
                continue
            if not path.is_file():
                continue
            if path.name != ".gitignore" and path.suffix not in TEXT_SUFFIXES:
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            scanned += 1
            relative = path.relative_to(WORKSPACE_ROOT)
            for line_number, line in enumerate(text.splitlines(), start=1):
                for label, pattern in FORBIDDEN_PATTERNS:
                    if pattern.search(line):
                        findings.append(f"{relative}:{line_number}: {label}")
    if findings:
        print(f"STREAMING LAB SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"STREAMING LAB SCAN PASSED: scanned {scanned} text files; no hardcoded secrets, "
        "DB/state/plan/tfvars/backend/cache/log residue, task markers or suppressions found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 19 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/scripts/run_local_lab.py` — NEW (file 19 of 24 for reference 61)

runs the 10 local scenarios and writes structured temporary evidence.

````text
#!/usr/bin/env python3
"""Run reference 61 in-process streaming lab scenarios and emit evidence.

Every scenario is deterministic and in memory: no Docker container, Kafka
broker, Schema Registry, Confluent Cloud or AWS API is started or contacted.
Exits non-zero if any scenario check fails.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from streaming_lab.scenarios import run_all_scenarios


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    evidence = run_all_scenarios(PROJECT_ROOT)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(evidence, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    print(
        f"Reference 61 local streaming lab: {evidence['scenarios_passed']}/"
        f"{evidence['scenario_count']} scenarios passed; checks="
        f"{evidence['checks_passed']}/{evidence['checks_total']}; "
        f"cloud_actions={evidence['cloud_actions']}; "
        f"kafka_broker_executed={evidence['kafka_broker_executed']}; "
        f"schema_registry_executed={evidence['schema_registry_executed']}"
    )
    for item in evidence["scenarios"]:
        failed = [check["name"] for check in item["checks"] if not check["passed"]]
        print(
            f"  {item['scenario']}: passed={item['passed']} "
            f"checks={sum(1 for check in item['checks'] if check['passed'])}/"
            f"{len(item['checks'])} failed={failed}"
        )
    return 0 if evidence["overall_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 20 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/scripts/validate_streaming_contracts.py` — NEW (file 20 of 24 for reference 61)

runs 20 catalog checks plus 52 static audit checks, sample-event summary and recorded gaps.

````text
#!/usr/bin/env python3
"""Offline static audit of repository streaming contracts and services.

Reads existing contracts, service outbox/consumer sources and Terraform text;
records honest gaps without editing product code. Never starts a container,
broker, Schema Registry, registries or cloud CLI.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from streaming_lab.catalog import (
    catalog_checks,
    load_checklist,
    validate_sample_events,
)
from streaming_lab.repo_audit import run_audit


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    catalog_results = catalog_checks(PROJECT_ROOT)
    audit = run_audit(PROJECT_ROOT)
    samples = validate_sample_events(PROJECT_ROOT)
    checklist = load_checklist(PROJECT_ROOT)
    areas = checklist.get("areas", [])
    items = [item for area in areas for item in area.get("items", [])]
    checklist_ok = (
        len(items) == 16
        and len(areas) == 10
        and all("NOT EXECUTED" in item.get("cloudEvidence", "") for item in items)
    )
    catalog_passed = sum(1 for item in catalog_results if item.passed)
    combined_total = len(catalog_results) + audit["checks_total"]
    combined_passed = catalog_passed + audit["checks_passed"]
    report = {
        "reference": "61",
        "local_only": True,
        "cloud_actions": "NOT EXECUTED",
        "kafka_broker_executed": "NOT EXECUTED",
        "schema_registry_executed": "NOT EXECUTED",
        "confluent_cloud_executed": "NOT EXECUTED",
        "docker_executed": "NOT EXECUTED",
        "terraform_plan_apply_destroy_executed": "NOT EXECUTED",
        "catalog_checks_total": len(catalog_results),
        "catalog_checks_passed": catalog_passed,
        "audit_checks_total": audit["checks_total"],
        "audit_checks_passed": audit["checks_passed"],
        "checks_total": combined_total,
        "checks_passed": combined_passed,
        "passed": combined_passed == combined_total and checklist_ok,
        "checklist": {
            "areas": len(areas),
            "items": len(items),
            "all_cloud_evidence_not_executed": all(
                "NOT EXECUTED" in item.get("cloudEvidence", "") for item in items
            ),
            "ids": [item.get("id") for item in items],
        },
        "catalog_checks": [
            {
                "check_id": item.check_id,
                "passed": item.passed,
                "detail": item.detail,
            }
            for item in catalog_results
        ],
        "audit_checks": audit["checks"],
        "recorded_gaps": audit["recorded_gaps"],
        "sample_events": {
            "events": samples["events"],
            "validated": samples["validated"],
            "subjects": samples["subjects"],
            "errors": samples["errors"],
            "pii_hits": samples["pii_hits"],
        },
        "statuses": {
            "kafka_broker_executed": "NOT EXECUTED",
            "schema_registry_executed": "NOT EXECUTED",
            "confluent_cloud_executed": "NOT EXECUTED",
            "docker_executed": "NOT EXECUTED",
            "cli_commands_executed": "NOT EXECUTED",
            "terraform_plan_apply_destroy": "NOT EXECUTED",
        },
    }
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    print(
        f"Reference 61 static streaming contract audit: passed={report['passed']}; "
        f"checks={combined_passed}/{combined_total} "
        f"(catalog {catalog_passed}/{len(catalog_results)}, audit "
        f"{audit['checks_passed']}/{audit['checks_total']}); "
        f"checklist={len(items)} items/{len(areas)} areas; "
        f"sample events={samples['validated']}/{samples['events']}; "
        f"recorded_gaps={len(audit['recorded_gaps'])}; cloud_actions=NOT EXECUTED"
    )
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 21 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/scripts/compare_platforms.py` — NEW (file 21 of 24 for reference 61)

emits the qualitative platform comparison report.

````text
#!/usr/bin/env python3
"""Emit the reference 61 qualitative streaming platform comparison.

Scores are teaching judgements from config/platform-comparison.json. They are
not vendor benchmarks, SLAs or prices; no cloud API is called.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from streaming_lab.comparison import evaluate_comparison


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    result = evaluate_comparison(PROJECT_ROOT)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(result, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    print(
        f"Reference 61 qualitative comparison: platforms={result['platform_count']}; "
        f"passed={result['passed']}; weights_sum={sum(result['weights'].values()):.2f}; "
        f"cloud_actions={result['cloud_actions']}; benchmark_claim={result['benchmark_claim']}; "
        f"price_claim={result['price_claim']}"
    )
    for item in result["ranked"]:
        print(
            f"  {item['rank']}. {item['name']}: weighted_score={item['weighted_score']} "
            f"kafka_api_compatible={item['kafkaApiCompatible']}"
        )
    if result["errors"]:
        for error in result["errors"]:
            print(f"  ERROR: {error}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 22 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/scripts/run-local-validation.sh` — NEW (file 22 of 24 for reference 61)

eight-stage offline/local validation runner; writes temporary evidence only and cleans it up.

````text
#!/usr/bin/env bash
# Offline/local-only validation for the reference 61 Confluent/Kafka streaming lab.
# Runs only in-process deterministic simulations plus static contract/source
# review and existing offline secret/Terraform structure gates. It never starts
# Docker, Kafka 4.4.0, Schema Registry 8.4.1, Confluent Cloud, AWS or any
# broker/cloud CLI, and never runs Terraform plan/apply/destroy.
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$PACKAGE_DIR/../../../.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/streaming-61-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python sources, checking shell syntax, parsing JSON configs and checking Terraform formatting..."
python3 - "$PACKAGE_DIR" <<'PY'
from pathlib import Path
import json
import sys

package = Path(sys.argv[1])
files = sorted(path for path in package.rglob("*.py") if "__pycache__" not in path.parts)
if not files:
    raise SystemExit("no Python files found for syntax check")
for path in files:
    compile(path.read_text(encoding="utf-8"), str(path), "exec")
json_paths = sorted((package / "config").glob("*.json")) + sorted((package / "fixtures").glob("*.json"))
for json_path in json_paths:
    json.loads(json_path.read_text(encoding="utf-8"))
print(
    f"Python syntax compiled without bytecode writes for {len(files)} files; "
    f"{len(json_paths)} JSON configs/fixtures parsed."
)
PY
bash -n "$PACKAGE_DIR/scripts/run-local-validation.sh"
terraform -chdir="$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform" fmt -check -recursive

echo "[2/8] Scanning package for secrets, DB/state residue, markers and suppressions..."
python3 "$PACKAGE_DIR/scripts/scan_project.py"

echo "[3/8] Running offline unit and streaming-semantics tests..."
cd "$PACKAGE_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Running deterministic in-process streaming lab scenarios..."
python3 "$PACKAGE_DIR/scripts/run_local_lab.py" --output "$TMP_ROOT/local-lab-evidence.json"
python3 - "$TMP_ROOT/local-lab-evidence.json" <<'PY'
from pathlib import Path
import json
import sys

evidence = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert evidence["reference"] == "61"
assert evidence["local_only"] is True
assert evidence["cloud_actions"] == "NOT EXECUTED"
assert evidence["kafka_broker_executed"] == "NOT EXECUTED"
assert evidence["schema_registry_executed"] == "NOT EXECUTED"
assert evidence["confluent_cloud_executed"] == "NOT EXECUTED"
assert evidence["docker_executed"] == "NOT EXECUTED"
assert evidence["overall_passed"] is True
assert evidence["scenario_count"] == 10
assert evidence["scenarios_passed"] == 10
assert evidence["checks_total"] == 108, evidence["checks_total"]
assert evidence["checks_passed"] == 108, evidence["checks_passed"]
by_name = {item["scenario"]: item for item in evidence["scenarios"]}
for name, item in by_name.items():
    assert item["passed"] is True, name
    assert item["checks"], name
catalog = by_name["catalog_integrity"]["details"]
assert catalog["event_topics"] == 8 and catalog["dlq_topics"] == 3
assert catalog["subjects"] == 21 and catalog["sample_events"] == 21
samples = by_name["sample_event_validation"]["details"]
assert samples["validated"] == 21 and samples["schema_failures"] == 0
assert samples["pii_document_keys"] == 0
evolution = by_name["schema_evolution"]["details"]
assert evolution["compatible"] == 3 and evolution["breaking"] == 5
partitions = by_name["partition_ordering"]["details"]
assert partitions["partitions"] == 12 and partitions["records"] == 15
assert partitions["same_key_same_partition"] is True
assert partitions["per_key_order_preserved"] is True
assert partitions["offsets_contiguous"] is True
rebalance = by_name["consumer_rebalance"]["details"]
assert rebalance["records"] == 48 and rebalance["lag_after_rebalance"] == 0
assert rebalance["expected_sizes"] == {"2": 6, "3": 4, "4": 3}
offset = by_name["offset_lag_replay"]["details"]
assert offset["produced"] == 600 and offset["attempts"] == 200
assert offset["committed_after_eight_cycles"] == 197
assert offset["lag_after_eight_cycles"] == 403
assert offset["ingested"] == 195 and offset["duplicates_ignored"] == 3
assert offset["poison_dead_lettered"] == 2
assert offset["replay_lag"] == 0 and offset["replay_total_unique"] == 600
outbox = by_name["outbox_relay_retry"]["details"]
assert outbox["rows_total"] == 12 and outbox["published_rows"] == 11
assert outbox["dead_letter_row_ids"] == [6]
assert outbox["duplicate_events"] == 2
assert outbox["duplicate_event_ids"] == ["evt-row-04", "evt-row-05"]
assert outbox["broker_records"] == 13 and outbox["total_attempts"] == 29
compaction = by_name["compaction_tombstone"]["details"]
assert compaction["raw_records"] == 19 and compaction["compacted_records"] == 5
assert compaction["tombstone_keys"] == ["key-0"]
assert compaction["synthetic_topic_cataloged"] is False
dlq = by_name["dlq_replay"]["details"]
assert dlq["cycle1_committed"] == 6 and dlq["cycle1_lag"] == 2
assert dlq["cycle1_dlq"] == 2 and dlq["seek_offset"] == 6
assert dlq["cycle2_lag"] == 0 and dlq["replay_appended"] == 1
assert dlq["remaining_dlq"] == 1 and dlq["final_ingested"] == 7
cli = by_name["cli_plan"]["details"]
assert cli["executed"] is False and cli["localBrokerExecuted"] is False
assert cli["cloud_actions"] == "NOT EXECUTED"
assert cli["counts"]["topicsCreated"] == 11
assert cli["counts"]["subjectsRegistered"] == 21
assert cli["counts"]["consumerGroupsDescribed"] == 3
assert cli["counts"]["aclTemplates"] == 2
print("In-process streaming scenarios passed:")
print(
    "  catalog/sample/schema: "
    f"topics=11 (8 event + 3 DLQ), subjects=21, events=21 validated, "
    f"evolution compatible={evolution['compatible']} breaking={evolution['breaking']}"
)
print(
    "  partition_ordering: "
    f"topic={partitions['topic']} partitions={partitions['partitions']} "
    f"records={partitions['records']} partitions_by_key={partitions['partitions_by_key']}"
)
print(
    "  consumer_rebalance: "
    f"records={rebalance['records']} sizes={rebalance['expected_sizes']} "
    f"lag_after_rebalance={rebalance['lag_after_rebalance']}"
)
print(
    "  offset_lag_replay: "
    f"produced={offset['produced']} attempts={offset['attempts']} "
    f"committed={offset['committed_after_eight_cycles']} lag={offset['lag_after_eight_cycles']} "
    f"ingested={offset['ingested']} duplicates_ignored={offset['duplicates_ignored']} "
    f"poison_dlq={offset['poison_dead_lettered']} replay_lag={offset['replay_lag']}"
)
print(
    "  outbox_relay_retry: "
    f"rows={outbox['rows_total']} published={outbox['published_rows']} "
    f"duplicates={outbox['duplicate_events']} {outbox['duplicate_event_ids']} "
    f"broker_records={outbox['broker_records']} dead_letter={outbox['dead_letter_row_ids']}"
)
print(
    "  compaction_tombstone: "
    f"raw={compaction['raw_records']} compacted={compaction['compacted_records']} "
    f"tombstones={compaction['tombstone_keys']} "
    f"catalog_event_topics_use_delete={compaction['catalog_event_topics_use_delete']}"
)
print(
    "  dlq_replay: "
    f"cycle1 committed={dlq['cycle1_committed']} lag={dlq['cycle1_lag']} "
    f"dlq={dlq['cycle1_dlq']} seek={dlq['seek_offset']} cycle2 lag={dlq['cycle2_lag']} "
    f"replayed={dlq['replay_appended']} remaining_dlq={dlq['remaining_dlq']}"
)
PY

echo "[5/8] Running static repository streaming contract and service-source audit..."
python3 "$PACKAGE_DIR/scripts/validate_streaming_contracts.py" --output "$TMP_ROOT/contract-audit.json"
python3 - "$TMP_ROOT/contract-audit.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["reference"] == "61"
assert report["local_only"] is True
assert report["cloud_actions"] == "NOT EXECUTED"
assert report["kafka_broker_executed"] == "NOT EXECUTED"
assert report["schema_registry_executed"] == "NOT EXECUTED"
assert report["confluent_cloud_executed"] == "NOT EXECUTED"
assert report["docker_executed"] == "NOT EXECUTED"
assert report["terraform_plan_apply_destroy_executed"] == "NOT EXECUTED"
assert report["passed"] is True, [c for c in report["audit_checks"] if not c["passed"]]
assert report["catalog_checks_total"] == 20
assert report["catalog_checks_passed"] == 20
assert report["audit_checks_total"] == 52
assert report["audit_checks_passed"] == 52
assert report["checks_total"] == 72
assert report["checks_passed"] == 72
assert report["sample_events"]["events"] == 21
assert report["sample_events"]["validated"] == 21
assert report["sample_events"]["errors"] == []
assert report["sample_events"]["pii_hits"] == []
checklist = report["checklist"]
assert checklist["areas"] == 10 and checklist["items"] == 16
assert checklist["all_cloud_evidence_not_executed"] is True
assert checklist["ids"][0] == "S61-01" and checklist["ids"][-1] == "S61-16"
gap_ids = {gap["id"] for gap in report["recorded_gaps"]}
expected_gaps = {
    "GAP-TOPIC-IAC",
    "GAP-ACL-IAC",
    "GAP-REPLICATION",
    "GAP-AUTO-CREATE",
    "GAP-RETENTION",
    "GAP-ANALYTICS-DLQ",
    "GAP-DLQ-SCHEMA",
    "GAP-DLQ-NAMING",
    "GAP-EXACTLY-ONCE",
    "GAP-COMPOSE-HEALTHCHECK",
}
assert gap_ids == expected_gaps, gap_ids
print(
    f"Static streaming contract audit passed: {report['checks_passed']}/{report['checks_total']} checks "
    f"(catalog {report['catalog_checks_passed']}/20, audit {report['audit_checks_passed']}/52); "
    f"{len(report['recorded_gaps'])} honest gaps recorded; cloud_actions={report['cloud_actions']}"
)
for gap in report["recorded_gaps"]:
    print(f"  {gap['id']} [{gap['status']}]: {gap['finding']}")
PY

echo "[6/8] Evaluating qualitative streaming platform comparison..."
python3 "$PACKAGE_DIR/scripts/compare_platforms.py" --output "$TMP_ROOT/comparison.json"
python3 - "$TMP_ROOT/comparison.json" <<'PY'
from pathlib import Path
import json
import sys

result = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert result["scope"] == "qualitative-teaching-comparison"
assert result["cloud_actions"] == "NOT EXECUTED"
assert result["benchmark_claim"] is False
assert result["price_claim"] is False
assert result["passed"] is True, result["errors"]
assert result["platform_count"] == 9
assert abs(sum(result["weights"].values()) - 1.0) < 1e-9
assert len(result["non_equivalence_warnings"]) >= 5
assert result["kafka_api_compatible_platforms"] == [
    "confluent-cloud",
    "amazon-msk",
    "apache-kafka",
    "azure-event-hubs",
], result["kafka_api_compatible_platforms"]
assert result["ranked"][0]["id"] == "confluent-cloud"
assert result["ranked"][-1]["id"] == "aws-sqs-sns"
print(
    f"Qualitative comparison passed: {result['platform_count']} platforms, "
    f"{len(result['non_equivalence_warnings'])} non-equivalence warnings, "
    "no benchmark/price claim; cloud_actions=NOT EXECUTED"
)
for item in result["ranked"]:
    print(
        f"  {item['rank']}. {item['name']}: weighted_score={item['weighted_score']} "
        f"kafka_api_compatible={item['kafkaApiCompatible']}"
    )
PY

echo "[7/8] Running existing offline contract, secret-scan and Terraform structure gates..."
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/contracts/scripts/validate_contracts.py"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$PACKAGE_DIR"
python3 "$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform/scripts/verify_terraform_structure.py"

echo "[8/8] Validating reference 61 exact file sections, diagrams, evidence/docs and service map..."
python3 "$PACKAGE_DIR/scripts/verify_reference_61.py"

echo "LOCAL VALIDATION PASSED: deterministic in-process streaming/schema/partition/consumer/outbox/DLQ/compaction simulations, static repository streaming contract/service audit, qualitative platform comparison, existing offline contract/secret/Terraform gates and reference 61 documentation/map validation succeeded. This runner executes no Docker/broker/registry/Confluent CLI/Console or cloud action; a separate operator local loopback Kafka 4.4.0/Schema Registry 8.4.1 Docker drill was executed and torn down 2026-12-20 as documented in README/doc 61; all cloud/Confluent CLI/Console actions remain NOT EXECUTED."
````

### File 23 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/scripts/verify_reference_61.py` — NEW (file 23 of 24 for reference 61)

verifies documentation exact sections, diagrams, disclosures, package hygiene, configs, scenarios, audit, comparison, CLI plan and map invariants.

````text
#!/usr/bin/env python3
"""Offline validator for reference 61 Confluent/data-streaming lab documentation.

Checks exact full-file doc sections against package files, required headings
and honest disclosures, 12 numbered high-contrast Mermaid diagrams, package
hygiene, config/fixture honesty, deterministic scenario evidence, static audit
and gaps, CLI plan, qualitative comparison, map row 61 and pointer 62
invariants. Never calls a cloud API, starts Docker or a broker, or reads
secrets.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PACKAGE_ROOT.parents[3]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "61-CONFLUENT_DATA_STREAMING_TOPICS_SCHEMAS_EVENTS_COMPARISON_HANDS_ON_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
PACKAGE_RELATIVE = "04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab"

PACKAGE_FILES = [
    f"{PACKAGE_RELATIVE}/.gitignore",
    f"{PACKAGE_RELATIVE}/README.md",
    f"{PACKAGE_RELATIVE}/config/topic-catalog.json",
    f"{PACKAGE_RELATIVE}/config/schema-evolution.json",
    f"{PACKAGE_RELATIVE}/config/lab-scenarios.json",
    f"{PACKAGE_RELATIVE}/config/platform-comparison.json",
    f"{PACKAGE_RELATIVE}/config/checklist.json",
    f"{PACKAGE_RELATIVE}/fixtures/sample_events.json",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/__init__.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/schema_tools.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/partitions.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/catalog.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/pipeline.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/comparison.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/cli_plan.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/repo_audit.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/scenarios.py",
    f"{PACKAGE_RELATIVE}/scripts/scan_project.py",
    f"{PACKAGE_RELATIVE}/scripts/run_local_lab.py",
    f"{PACKAGE_RELATIVE}/scripts/validate_streaming_contracts.py",
    f"{PACKAGE_RELATIVE}/scripts/compare_platforms.py",
    f"{PACKAGE_RELATIVE}/scripts/run-local-validation.sh",
    f"{PACKAGE_RELATIVE}/scripts/verify_reference_61.py",
    f"{PACKAGE_RELATIVE}/tests/test_streaming_lab.py",
]
EXPECTED_FILES = PACKAGE_FILES

REQUIRED_HEADINGS = [
    "# 61 — Confluent Data Streaming: Topics, Schemas, Events and Platform Comparison Hands-On Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Cloud-only lab procedure (documented only, NOT EXECUTED)",
    "## Turn record / chat transcript",
]
FILE_SECTION_PATTERN = re.compile(
    r"^### File \d+ — `(?P<path>[^`]+)`[^\n]*\n\n"
    r".*?\n\n"
    r"````[A-Za-z0-9_-]*\n"
    r"(?P<content>.*?)\n"
    r"````\n",
    re.M | re.S,
)
REQUIRED_DISCLOSURES = [
    "NOT EXECUTED",
    "local/offline",
    "Python `3.12.12`",
    "Terraform `1.17.2`",
    "127.0.0.1",
    "ECS Fargate",
    "Vault",
    "Consul",
    "Boundary",
    "Nomad",
    "Packer",
    "Apache Kafka `4.4.0`",
    "Schema Registry `8.4.1`",
    "Confluent Cloud",
    "Amazon MSK",
    "Amazon EventBridge",
    "Amazon SQS",
    "Amazon SNS",
    "Amazon Kinesis",
    "Azure Event Hubs",
    "Azure Service Bus",
    "Google Cloud Pub/Sub",
    "BACKWARD_TRANSITIVE",
    "subject",
    "outbox",
    "DLQ",
    "consumer group",
    "offset",
    "lag",
    "replay",
    "compaction",
    "tombstone",
    "ACL",
    "service account",
    "CLI",
    "Console",
    "reference `62`",
    "reference `63`",
    "approval",
    "budget",
    "zero cost",
    "not vendor benchmarks",
    "price",
]
REQUIRED_MERMAID_COUNT = 12


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 61 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
    for index, error in enumerate(errors, start=1):
        print(f"  {index:02d}. {error}", file=sys.stderr)
    return 1


def table_width_errors(text: str, label: str) -> list[str]:
    errors: list[str] = []
    in_fence = False
    in_table = False
    expected = 0
    start_line = 0
    for line_number, line in enumerate(text.splitlines(), start=1):
        if line.startswith("```"):
            in_fence = not in_fence
            in_table = False
            expected = 0
            continue
        if in_fence:
            continue
        if line.startswith("|"):
            count = line.count("|")
            if not in_table:
                in_table = True
                expected = count
                start_line = line_number
            elif count != expected:
                errors.append(
                    f"{label}:{line_number}: table starting line {start_line} has {count} "
                    f"pipe characters, expected {expected}"
                )
        else:
            in_table = False
            expected = 0
    return errors


def validate_doc() -> tuple[list[str], int, int]:
    errors: list[str] = []
    if not DOC_PATH.is_file():
        return [f"reference doc missing: {DOC_PATH}"], 0, 0
    doc = DOC_PATH.read_text(encoding="utf-8")

    for heading in REQUIRED_HEADINGS:
        if heading not in doc:
            errors.append(f"missing required heading: {heading}")

    last_turn_record = doc.rfind("## Turn record / chat transcript")
    if last_turn_record < 0:
        errors.append("turn record heading missing")
    elif doc[last_turn_record + 2:].find("\n## ") >= 0:
        errors.append("turn record must be the final H2 section of the document")

    sections = list(FILE_SECTION_PATTERN.finditer(doc))
    documented_paths = [match.group("path") for match in sections]
    if documented_paths != EXPECTED_FILES:
        errors.append(
            "full-file section list/order mismatch: "
            f"documented={documented_paths} expected={EXPECTED_FILES}"
        )
    for match in sections:
        relative = match.group("path")
        actual_path = WORKSPACE_ROOT / relative
        if not actual_path.is_file():
            errors.append(f"documented file does not exist: {relative}")
            continue
        actual = actual_path.read_text(encoding="utf-8")
        captured = match.group("content")
        if not actual.endswith("\n"):
            errors.append(f"actual file must end with newline for exact section comparison: {relative}")
            continue
        if captured + "\n" != actual:
            errors.append(f"full-file section differs from actual file: {relative}")

    if len(sections) != len(EXPECTED_FILES):
        errors.append(
            f"expected {len(EXPECTED_FILES)} exact file sections, found {len(sections)}"
        )

    mermaid_blocks = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    diagram_headings = re.findall(r"^### Diagram 61\.(\d+) — ", doc, re.M)
    if len(mermaid_blocks) != len(diagram_headings):
        errors.append(
            f"Mermaid block/heading count mismatch: {len(mermaid_blocks)} blocks, "
            f"{len(diagram_headings)} headings"
        )
    if len(mermaid_blocks) != REQUIRED_MERMAID_COUNT:
        errors.append(
            f"expected {REQUIRED_MERMAID_COUNT} Mermaid diagrams, found {len(mermaid_blocks)}"
        )
    numbered = [int(number) for number in diagram_headings]
    if numbered != list(range(1, len(mermaid_blocks) + 1)):
        errors.append(f"Mermaid diagram headings must be numbered sequentially from 1: {numbered}")
    for index, block in enumerate(mermaid_blocks, start=1):
        if "classDef" not in block:
            errors.append(f"Mermaid diagram {index} is missing high-contrast classDef styling")
        if "%%{init:" not in block:
            errors.append(f"Mermaid diagram {index} is missing the high-contrast init theme")
        flow_decl = re.search(r"^\s*(flowchart|graph)\s", block, re.M)
        class_decl = block.find("classDef")
        if not flow_decl:
            errors.append(f"Mermaid diagram {index} has no flowchart declaration")
        elif class_decl >= 0 and flow_decl.start() > class_decl:
            errors.append(f"Mermaid diagram {index} must declare flowchart before classDef")
        if not re.search(r"\b[A-Z]{1,3}\d+\b", block):
            errors.append(f"Mermaid diagram {index} has no numbered nodes")

    for phrase in REQUIRED_DISCLOSURES:
        if phrase not in doc:
            errors.append(f"missing required honest disclosure/topic: {phrase}")

    placeholder_marker = "PLACE" + "HOLDER"
    if placeholder_marker in doc:
        errors.append(f"document still contains a {placeholder_marker} marker")

    for marker in ("TO" + "DO", "FIX" + "ME", "HA" + "CK"):
        if marker in doc:
            errors.append(f"document contains forbidden task marker: {marker}")
    for suppression in ("# no" + "qa", "# type: " + "ignore", "@Suppress" + "Warnings"):
        if suppression in doc:
            errors.append(f"document contains forbidden suppression: {suppression}")

    errors.extend(table_width_errors(doc, "doc 61"))
    return errors, len(sections), len(mermaid_blocks)


def validate_package_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    if not PACKAGE_ROOT.is_dir():
        return [f"confluent-streaming-lab package missing: {PACKAGE_ROOT}"]
    expected = {Path(path).relative_to(PACKAGE_RELATIVE).as_posix() for path in PACKAGE_FILES}
    actual: set[str] = set()
    for path in PACKAGE_ROOT.rglob("*"):
        relative_parts = path.relative_to(PACKAGE_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache"} for part in relative_parts):
            errors.append(f"cache residue in streaming package: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(PACKAGE_ROOT).as_posix()
        actual.add(relative)
        if path.suffix in {".sqlite", ".sqlite3", ".db", ".log"} or path.name.endswith(
            (".db-wal", ".db-shm", ".sqlite-wal", ".sqlite-shm")
        ):
            errors.append(f"database/log residue in package: {relative}")
        if path.suffix in {".pyc", ".pyo"} or path.name in {
            "terraform.tfstate",
            "terraform.tfplan",
            "backend.hcl",
            "terraform.tfvars",
        }:
            errors.append(f"cache/state residue in package: {relative}")
    extra = sorted(actual - expected)
    missing = sorted(expected - actual)
    if missing:
        errors.append(f"missing confluent-streaming-lab files: {missing}")
    if extra:
        errors.append(f"unexpected files in confluent-streaming-lab package: {extra}")
    return errors


def validate_configs_and_lab() -> list[str]:
    errors: list[str] = []
    paths = {
        "catalog": PACKAGE_ROOT / "config" / "topic-catalog.json",
        "evolution": PACKAGE_ROOT / "config" / "schema-evolution.json",
        "scenarios": PACKAGE_ROOT / "config" / "lab-scenarios.json",
        "comparison": PACKAGE_ROOT / "config" / "platform-comparison.json",
        "checklist": PACKAGE_ROOT / "config" / "checklist.json",
        "samples": PACKAGE_ROOT / "fixtures" / "sample_events.json",
    }
    loaded: dict[str, dict] = {}
    for label, path in paths.items():
        if not path.is_file():
            errors.append(f"{label} JSON missing: {path}")
            continue
        try:
            loaded[label] = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"{label} JSON cannot be parsed: {error}")
    if len(loaded) != len(paths):
        return errors

    catalog = loaded["catalog"]
    if catalog.get("catalogVersion") != 1 or catalog.get("cloudActions") != "NOT EXECUTED":
        errors.append("topic catalog must declare catalogVersion 1 and cloudActions NOT EXECUTED")
    local_broker = catalog.get("localBroker", {})
    if "apache/kafka:4.4.0@sha256:" not in str(local_broker.get("image", "")):
        errors.append("topic catalog must pin Apache Kafka 4.4.0 by digest")
    if "confluentinc/cp-schema-registry:8.4.1@sha256:" not in str(
        local_broker.get("schemaRegistryImage", "")
    ):
        errors.append("topic catalog must pin Schema Registry 8.4.1 by digest")
    if local_broker.get("bootstrap") != "127.0.0.1:19092":
        errors.append("topic catalog local bootstrap must stay 127.0.0.1:19092")
    if local_broker.get("schemaRegistry") != "http://127.0.0.1:18085":
        errors.append("topic catalog local Schema Registry must stay loopback 18085")
    if catalog.get("schemaPolicy", {}).get("compatibility") != "BACKWARD_TRANSITIVE":
        errors.append("topic catalog schema policy must be BACKWARD_TRANSITIVE")
    if catalog.get("productionGuardrails", {}).get("autoCreateTopicsEnabled") is not False:
        errors.append("production guardrails must disable auto topic creation")
    if catalog.get("productionGuardrails", {}).get("replicationFactor") != 3:
        errors.append("production proposal must use replication factor 3")
    if catalog.get("productionGuardrails", {}).get("minInsyncReplicas") != 2:
        errors.append("production proposal must use min.insync.replicas 2")
    topics = catalog.get("topics", [])
    if len(topics) != 11:
        errors.append(f"catalog must define 11 topics, got {len(topics)}")
    event_topics = [topic for topic in topics if topic.get("kind") == "event"]
    dlq_topics = [topic for topic in topics if topic.get("kind") == "dlq"]
    if len(event_topics) != 8 or len(dlq_topics) != 3:
        errors.append("catalog must define 8 event topics and 3 DLQ topics")
    for topic in topics:
        if topic.get("cleanupPolicy") != "delete":
            errors.append(f"catalog topic {topic.get('name')} must use cleanup.policy=delete")
        if topic.get("local", {}).get("replicationFactor") != 1:
            errors.append(f"catalog topic {topic.get('name')} local RF must be 1")
        if topic.get("local", {}).get("minInsyncReplicas") != 1:
            errors.append(f"catalog topic {topic.get('name')} local minISR must be 1")
        if topic.get("productionProposal", {}).get("replicationFactor") != 3:
            errors.append(f"catalog topic {topic.get('name')} production RF proposal must be 3")
        if topic.get("productionProposal", {}).get("minInsyncReplicas") != 2:
            errors.append(f"catalog topic {topic.get('name')} production minISR proposal must be 2")
        if not topic.get("key"):
            errors.append(f"catalog topic {topic.get('name')} must document a key choice")
        if topic.get("kind") == "event":
            if not isinstance(topic.get("partitions"), int) or topic["partitions"] <= 0:
                errors.append(f"event topic {topic.get('name')} must have positive partitions")
            if not isinstance(topic.get("retentionMs"), int) or topic["retentionMs"] <= 0:
                errors.append(f"event topic {topic.get('name')} must have positive retentionMs")

    evolution = loaded["evolution"]
    if evolution.get("evolutionPolicy", {}).get("compatibility") != "BACKWARD_TRANSITIVE":
        errors.append("schema evolution config must declare BACKWARD_TRANSITIVE")
    cases = evolution.get("cases", [])
    compatible = [case for case in cases if case.get("expected") == "COMPATIBLE"]
    breaking = [case for case in cases if case.get("expected") == "BREAKING"]
    if len(cases) != 8 or len(compatible) != 3 or len(breaking) != 5:
        errors.append("schema evolution config must define 8 cases: 3 compatible and 5 breaking")

    scenario_config = loaded["scenarios"]
    if scenario_config.get("cloudActions") != "NOT EXECUTED" or scenario_config.get("localOnly") is not True:
        errors.append("lab scenarios must be localOnly true with cloudActions NOT EXECUTED")
    expected_scenarios = {
        "catalog_integrity",
        "sample_event_validation",
        "schema_evolution",
        "partition_ordering",
        "consumer_rebalance",
        "offset_lag_replay",
        "outbox_relay_retry",
        "compaction_tombstone",
        "dlq_replay",
        "cli_plan",
    }
    if set(scenario_config.get("scenarios", {})) != expected_scenarios:
        errors.append("lab scenarios must define exactly the ten local scenarios")

    comparison = loaded["comparison"]
    if len(comparison.get("platforms", [])) != 9:
        errors.append("platform comparison must define 9 platforms")
    weights = comparison.get("weights", {})
    if abs(sum(float(value) for value in weights.values()) - 1.0) > 1e-9:
        errors.append("platform comparison weights must sum to 1.0")
    if len(comparison.get("nonEquivalenceWarnings", [])) < 5:
        errors.append("platform comparison must list at least 5 non-equivalence warnings")
    if len(comparison.get("decisionGuide", [])) < 4:
        errors.append("platform comparison must include a decision guide")
    if "not vendor benchmarks" not in str(comparison.get("scope", "")).lower():
        errors.append("platform comparison scope must disclaim vendor benchmarks and price quotes")
    for platform in comparison.get("platforms", []):
        for key in ("pros", "cons", "impact"):
            if not platform.get(key):
                errors.append(f"platform {platform.get('id')} missing {key}")

    checklist = loaded["checklist"]
    areas = checklist.get("areas", [])
    items = [item for area in areas for item in area.get("items", [])]
    if checklist.get("cloudActions") != "NOT EXECUTED":
        errors.append("checklist must declare cloudActions NOT EXECUTED")
    if len(areas) != 10 or len(items) != 16:
        errors.append(f"checklist must have 16 items across 10 areas, got {len(items)}/{len(areas)}")
    if [item.get("id") for item in items] != [f"S61-{number:02d}" for number in range(1, 17)]:
        errors.append("checklist items must be ordered S61-01 through S61-16")
    if not all("NOT EXECUTED" in str(item.get("cloudEvidence", "")) for item in items):
        errors.append("every checklist cloudEvidence must include NOT EXECUTED")
    if not all(item.get("localEvidence") for item in items):
        errors.append("every checklist item must record local evidence")

    samples = loaded["samples"]
    if len(samples.get("events", [])) != 21:
        errors.append("sample fixture must define 21 events")

    sys.path.insert(0, str(PACKAGE_ROOT / "src"))
    try:
        from streaming_lab.catalog import catalog_checks, validate_sample_events
        from streaming_lab.cli_plan import build_cli_plan, validate_cli_plan
        from streaming_lab.comparison import evaluate_comparison
        from streaming_lab.repo_audit import run_audit
        from streaming_lab.scenarios import run_all_scenarios
    except Exception as error:
        errors.append(f"streaming_lab modules cannot be imported: {error}")
        return errors

    catalog_results = catalog_checks(PACKAGE_ROOT)
    failed_catalog = [item for item in catalog_results if not item.passed]
    if len(catalog_results) != 20 or failed_catalog:
        errors.append(f"catalog checks did not all pass: {len(catalog_results)} total, {failed_catalog}")

    sample_report = validate_sample_events(PACKAGE_ROOT)
    if (
        sample_report.get("events") != 21
        or sample_report.get("validated") != 21
        or sample_report.get("subjects") != 21
        or sample_report.get("errors")
        or sample_report.get("pii_hits")
    ):
        errors.append(f"sample events did not validate 21/21 cleanly: {sample_report}")

    audit = run_audit(PACKAGE_ROOT)
    if (
        audit.get("checks_total") != 52
        or audit.get("checks_passed") != 52
        or audit.get("cloud_actions") != "NOT EXECUTED"
        or audit.get("kafka_broker_executed") != "NOT EXECUTED"
        or audit.get("schema_registry_executed") != "NOT EXECUTED"
        or audit.get("docker_executed") != "NOT EXECUTED"
    ):
        errors.append(
            f"static audit must pass 52/52 with NOT EXECUTED statuses, got "
            f"{audit.get('checks_passed')}/{audit.get('checks_total')}"
        )
    gap_ids = {gap.get("id") for gap in audit.get("recorded_gaps", [])}
    expected_gap_ids = {
        "GAP-TOPIC-IAC",
        "GAP-ACL-IAC",
        "GAP-REPLICATION",
        "GAP-AUTO-CREATE",
        "GAP-RETENTION",
        "GAP-ANALYTICS-DLQ",
        "GAP-DLQ-SCHEMA",
        "GAP-DLQ-NAMING",
        "GAP-EXACTLY-ONCE",
        "GAP-COMPOSE-HEALTHCHECK",
    }
    if gap_ids != expected_gap_ids:
        errors.append(f"recorded gap IDs differ from expected set: {sorted(gap_ids)}")
    if not all(
        gap.get("status") in {"RECORDED - NOT FIXED", "NOT EXECUTED"}
        for gap in audit.get("recorded_gaps", [])
    ):
        errors.append("recorded gaps must keep honest recorded/NOT EXECUTED statuses")

    evidence = run_all_scenarios(PACKAGE_ROOT)
    if (
        evidence.get("overall_passed") is not True
        or evidence.get("scenario_count") != 10
        or evidence.get("scenarios_passed") != 10
        or evidence.get("checks_total") != 108
        or evidence.get("checks_passed") != 108
        or evidence.get("cloud_actions") != "NOT EXECUTED"
        or evidence.get("kafka_broker_executed") != "NOT EXECUTED"
        or evidence.get("schema_registry_executed") != "NOT EXECUTED"
    ):
        errors.append(
            "streaming scenarios must pass 10/10 and 108/108 checks with NOT EXECUTED statuses"
        )

    comparison_result = evaluate_comparison(PACKAGE_ROOT)
    if (
        comparison_result.get("passed") is not True
        or comparison_result.get("platform_count") != 9
        or comparison_result.get("cloud_actions") != "NOT EXECUTED"
        or comparison_result.get("benchmark_claim") is not False
        or comparison_result.get("price_claim") is not False
        or comparison_result.get("ranked", [{}])[0].get("id") != "confluent-cloud"
    ):
        errors.append(f"qualitative comparison did not pass: {comparison_result.get('errors')}")

    plan = build_cli_plan(PACKAGE_ROOT)
    plan_errors = validate_cli_plan(plan)
    counts = plan.get("counts", {})
    if (
        plan_errors
        or plan.get("executed") is not False
        or plan.get("localBrokerExecuted") is not False
        or plan.get("cloudActions") != "NOT EXECUTED"
        or counts.get("topicsCreated") != 11
        or counts.get("subjectsRegistered") != 21
        or counts.get("consumerGroupsDescribed") != 3
        or counts.get("aclTemplates") != 2
    ):
        errors.append(f"CLI plan validation failed or counts changed: {plan_errors} {counts}")
    if plan.get("consoleNavigationPath") != (
        "Environments → Cluster → Topics → Messages → Schema → Consumers → ACLs → Connectors"
    ):
        errors.append("CLI/Console plan navigation path changed")
    return errors


def validate_lab_static_guardrails() -> list[str]:
    errors: list[str] = []

    def text(name: str) -> str:
        path = PACKAGE_ROOT / name
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    scenarios = text("src/streaming_lab/scenarios.py")
    for token in (
        "run_all_scenarios",
        "NOT EXECUTED",
        "local_only",
        "catalog_integrity",
        "sample_event_validation",
        "schema_evolution",
        "partition_ordering",
        "consumer_rebalance",
        "offset_lag_replay",
        "outbox_relay_retry",
        "compaction_tombstone",
        "dlq_replay",
        "cli_plan",
    ):
        if token not in scenarios:
            errors.append(f"scenarios.py missing lab contract: {token}")

    audit = text("src/streaming_lab/repo_audit.py")
    for token in (
        "RECORDED_GAPS",
        "GAP-TOPIC-IAC",
        "GAP-ACL-IAC",
        "GAP-ANALYTICS-DLQ",
        "GAP-COMPOSE-HEALTHCHECK",
        "NOT EXECUTED",
    ):
        if token not in audit:
            errors.append(f"repo_audit.py missing gap/status contract: {token}")

    cli_plan = text("src/streaming_lab/cli_plan.py")
    for token in (
        "REPLACE_WITH_",
        "--dry-run",
        "localBrokerExecuted",
        "cloudActions",
        "NOT EXECUTED",
        "Environments",
        "Connectors",
        "kafka:29092",
    ):
        if token not in cli_plan:
            errors.append(f"cli_plan.py missing plan-only contract: {token}")

    schema_tools = text("src/streaming_lab/schema_tools.py")
    for token in (
        "validate_instance",
        "check_backward_compatibility",
        "IncompatibleSchemaError",
        "BACKWARD_TRANSITIVE",
        "not call a",
    ):
        if token not in schema_tools:
            errors.append(f"schema_tools.py missing offline validation contract: {token}")

    runner = text("scripts/run-local-validation.sh")
    for token in (
        "PYTHONDONTWRITEBYTECODE=1",
        "run_local_lab.py",
        "validate_streaming_contracts.py",
        "compare_platforms.py",
        "verify_secrets_scan.py",
        "verify_terraform_structure.py",
        "verify_reference_61.py",
        "NOT EXECUTED",
    ):
        if token not in runner:
            errors.append(f"run-local-validation.sh missing stage contract: {token}")

    scanner = text("scripts/scan_project.py")
    for token in (
        "FORBIDDEN_NAMES",
        "FORBIDDEN_SUFFIXES",
        "FORBIDDEN_PATTERNS",
        "STREAMING LAB SCAN PASSED",
    ):
        if token not in scanner:
            errors.append(f"scan_project.py missing scanner contract: {token}")

    for name, tokens in (
        ("scripts/run_local_lab.py", ("run_all_scenarios", "cloud_actions")),
        (
            "scripts/validate_streaming_contracts.py",
            ("validate_sample_events", "run_audit", "recorded_gaps"),
        ),
        ("scripts/compare_platforms.py", ("evaluate_comparison", "benchmark_claim")),
    ):
        body = text(name)
        for token in tokens:
            if token not in body:
                errors.append(f"{name} missing expected wiring: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_61 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 61 |")
            and "61-CONFLUENT_DATA_STREAMING_TOPICS_SCHEMAS_EVENTS_COMPARISON_HANDS_ON_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_61:
        errors.append("service map row 61 registry entry is missing")
    else:
        if "PLANNED" in row_61 or "NOT CREATED" in row_61:
            errors.append("service map row 61 still marks reference 61 as planned/not created")
        if "NOT EXECUTED" not in row_61:
            errors.append("service map row 61 must preserve honest NOT EXECUTED cloud status")
        if "LOCAL" not in row_61.upper():
            errors.append("service map row 61 must record local validation evidence")
    for row_number, filename in (
        ("60", "60-SYSTEM_DESIGN_PUBLIC_PRIVATE_RATE_LIMITING_AUTOSCALING_RESILIENCE_LAB_FULL_REFERENCE.md"),
        ("59", "59-HASHICORP_CERTIFICATION_HANDSON_PATH_VAULT_CONSUL_PACKER_BOUNDARY_NOMAD_FULL_REFERENCE.md"),
        ("58", "58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md"),
        ("57", "57-REDHAT-OPENSHIFT_ISOLATED_LAB_AND_RUNTIME_DECISION_FULL_REFERENCE.md"),
        ("56", "56-RELEASE_DEPLOYMENT_REPORT_GATE_AND_FINAL_AUDIT_FULL_REFERENCE.md"),
        ("55", "55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md"),
        ("54", "54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("53", "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("52", "52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md"),
        ("51", "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md"),
        ("51A", "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md"),
    ):
        if f"| {row_number} |" not in map_text or filename not in map_text:
            errors.append(f"service map row {row_number} was modified or removed")
    if "reference **`62`**" not in map_text and "reference `62`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 62")
    map_width_errors = table_width_errors(map_text, "SERVICE_REFERENCE_MAP.md")
    if map_width_errors:
        errors.extend(map_width_errors[:10])
    else:
        print("Service map table-width check: 0 errors.")
    return errors


def main() -> int:
    errors: list[str] = []
    doc_errors, section_count, diagram_count = validate_doc()
    errors.extend(doc_errors)
    errors.extend(validate_package_files_and_hygiene())
    errors.extend(validate_configs_and_lab())
    errors.extend(validate_lab_static_guardrails())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 61 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, streaming lab guardrails, "
        "topic/schema/event/audit/scenario/CLI-plan/comparison honesty, "
        "no cache/DB/log residue, turn record at end, map row 61/rows 60-51A preserved and pointer 62."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 24 — `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/tests/test_streaming_lab.py` — NEW (file 24 of 24 for reference 61)

29 offline unit and scenario-semantics tests.

````text
#!/usr/bin/env python3
"""Offline unit and scenario tests for the reference 61 streaming lab."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE_ROOT / "src"))

from streaming_lab.catalog import (
    PACKAGE_ROOT as CATALOG_PACKAGE_ROOT,
    asyncapi_channel_names,
    catalog_checks,
    dlq_topics,
    event_topics,
    load_catalog,
    load_checklist,
    load_comparison,
    load_evolution_cases,
    load_scenarios,
    load_subjects,
    subject_entries,
    topic_map,
    validate_sample_events,
)
from streaming_lab.cli_plan import build_cli_plan, validate_cli_plan
from streaming_lab.comparison import evaluate_comparison
from streaming_lab.partitions import (
    assign_range,
    assignment_summary,
    murmur2,
    partition_for,
    verify_assignment,
)
from streaming_lab.pipeline import (
    EventLog,
    OutboxRow,
    compact_snapshot,
    simulate_outbox_relay,
    total_lag,
)
from streaming_lab.repo_audit import RECORDED_GAPS, run_audit
from streaming_lab.scenarios import (
    SCENARIOS,
    _evolution_base,
    _evolution_candidate,
    run_all_scenarios,
    scenario_dlq_replay,
    scenario_offset_lag_replay,
    scenario_outbox_relay_retry,
)
from streaming_lab.schema_tools import (
    InMemorySchemaRegistry,
    IncompatibleSchemaError,
    check_backward_compatibility,
    validate_instance,
)


class SchemaValidationTests(unittest.TestCase):
    def test_valid_instance_passes(self) -> None:
        schema = {
            "type": "object",
            "additionalProperties": False,
            "required": ["id", "amount", "status", "createdAt"],
            "properties": {
                "id": {"type": "string", "format": "uuid"},
                "amount": {"type": "number", "minimum": 0},
                "status": {"type": "string", "enum": ["NEW", "PAID"]},
                "createdAt": {"type": "string", "format": "date-time"},
                "note": {"type": ["string", "null"]},
            },
        }
        instance = {
            "id": "11111111-1111-4111-8111-111111111111",
            "amount": 10.5,
            "status": "NEW",
            "createdAt": "2026-12-20T10:00:00Z",
            "note": None,
        }
        self.assertEqual(validate_instance(instance, schema), [])

    def test_missing_required_and_bad_formats_fail(self) -> None:
        schema = {
            "type": "object",
            "required": ["id", "createdAt"],
            "properties": {
                "id": {"type": "string", "format": "uuid"},
                "createdAt": {"type": "string", "format": "date-time"},
            },
        }
        errors = validate_instance({"id": "not-a-uuid", "createdAt": "2026-12-20"}, schema)
        self.assertTrue(any("uuid" in error for error in errors))
        self.assertTrue(any("date-time" in error for error in errors))
        errors = validate_instance({}, schema)
        self.assertEqual(len([error for error in errors if "missing" in error]), 2)

    def test_additional_properties_false_rejects_extra(self) -> None:
        schema = {
            "type": "object",
            "additionalProperties": False,
            "properties": {"id": {"type": "string"}},
        }
        errors = validate_instance({"id": "x", "extra": 1}, schema)
        self.assertTrue(any("unexpected additional property extra" in error for error in errors))

    def test_nested_array_and_const_validation(self) -> None:
        schema = {
            "type": "object",
            "required": ["kind", "lines"],
            "properties": {
                "kind": {"const": "Order"},
                "lines": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "object",
                        "required": ["quantity"],
                        "properties": {"quantity": {"type": "integer", "minimum": 1}},
                    },
                },
            },
        }
        self.assertEqual(
            validate_instance({"kind": "Order", "lines": [{"quantity": 2}]}, schema), []
        )
        errors = validate_instance({"kind": "Other", "lines": []}, schema)
        self.assertTrue(any("const" in error for error in errors))
        self.assertTrue(any("expected at least 1 items" in error for error in errors))


class SchemaCompatibilityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = _evolution_base()
        self.cases = load_evolution_cases()

    def test_declared_compatible_cases_are_compatible(self) -> None:
        for case in self.cases["cases"]:
            if case["expected"] != "COMPATIBLE":
                continue
            candidate = _evolution_candidate(case["name"], self.base)
            result = check_backward_compatibility(self.base, candidate)
            self.assertTrue(result.compatible, (case["name"], result.reasons))

    def test_declared_breaking_cases_are_rejected(self) -> None:
        for case in self.cases["cases"]:
            if case["expected"] != "BREAKING":
                continue
            candidate = _evolution_candidate(case["name"], self.base)
            result = check_backward_compatibility(self.base, candidate)
            self.assertFalse(result.compatible, case["name"])
            self.assertTrue(result.reasons, case["name"])

    def test_registry_enforces_backward_transitive(self) -> None:
        registry = InMemorySchemaRegistry("BACKWARD_TRANSITIVE")
        additive = _evolution_candidate("additive_optional_field", self.base)
        self.assertEqual(registry.register("s-value", self.base), 1)
        self.assertEqual(registry.register("s-value", additive), 2)
        breaking = _evolution_candidate("add_required_field", additive)
        with self.assertRaises(IncompatibleSchemaError) as context:
            registry.register("s-value", breaking)
        self.assertEqual(registry.versions("s-value"), 2)
        self.assertTrue(any("adds required" in reason for reason in context.exception.reasons))

    def test_unsupported_compatibility_policy_rejected(self) -> None:
        with self.assertRaises(ValueError):
            InMemorySchemaRegistry("FORWARD")


class PartitionAndLogTests(unittest.TestCase):
    def test_murmur2_is_deterministic_signed_int(self) -> None:
        first = murmur2(b"ord-1001")
        second = murmur2(b"ord-1001")
        self.assertEqual(first, second)
        self.assertGreaterEqual(first, -(2**31))
        self.assertLess(first, 2**31)
        self.assertNotEqual(murmur2(b""), murmur2(b"a"))

    def test_partition_for_is_stable_and_bounded(self) -> None:
        keys = [f"ord-{index}" for index in range(120)] + ["SKU-KEYBOARD-01", "resv_2001"]
        for key in keys:
            for partitions in (1, 3, 6, 12, 24):
                partition = partition_for(key, partitions)
                self.assertGreaterEqual(partition, 0)
                self.assertLess(partition, partitions)
                self.assertEqual(partition, partition_for(key, partitions))

    def test_range_assignor_balances_and_covers(self) -> None:
        for members in (2, 3, 4, 6):
            names = [f"consumer-{index}" for index in range(members)]
            assignment = assign_range(range(12), names)
            self.assertEqual(verify_assignment(assignment, 12), [])
            self.assertEqual(set(assignment_summary(assignment).values()), {12 // members})
            flat = sorted(part for parts in assignment.values() for part in parts)
            self.assertEqual(flat, list(range(12)))

    def test_verify_assignment_detects_gap_and_imbalance(self) -> None:
        errors = verify_assignment({"a": [0, 1, 2], "b": [3]}, 5)
        self.assertTrue(any("does not cover" in error for error in errors))
        self.assertTrue(any("imbalanced" in error for error in errors))

    def test_event_log_offsets_fetch_and_lag(self) -> None:
        log = EventLog()
        log.ensure_topic("ecom.orders.v1", 4)
        records = [
            log.append("ecom.orders.v1", "ord-1", json.dumps({"n": index}))
            for index in range(3)
        ]
        self.assertEqual([record.offset for record in records], [0, 1, 2])
        self.assertEqual(len({record.partition for record in records}), 1)
        fetched = log.fetch("ecom.orders.v1", records[0].partition, 0, 2)
        self.assertEqual([record.offset for record in fetched], [0, 1])
        self.assertEqual(log.total_records("ecom.orders.v1"), 3)
        end_offsets = log.end_offsets("ecom.orders.v1")
        self.assertEqual(total_lag(end_offsets, {}), 3)
        self.assertEqual(total_lag(end_offsets, end_offsets), 0)


class OutboxAndCompactionTests(unittest.TestCase):
    def test_outbox_relay_retries_and_dedupes(self) -> None:
        log = EventLog()
        rows = [
            OutboxRow(
                row_id=index,
                event_id=f"evt-{index}",
                topic="ecom.orders.v1",
                key=f"ord-{index}",
                value=json.dumps({"row": index}),
            )
            for index in range(1, 5)
        ]
        metrics = simulate_outbox_relay(
            log,
            rows,
            transient_failures={1: 2},
            crash_after_ack_rows={2},
            permanent_fail_rows={4},
            batch_size=50,
            max_attempts=10,
            topic_partitions={"ecom.orders.v1": 12},
        )
        self.assertEqual(metrics["published_rows"], 3)
        self.assertEqual(metrics["dead_letter_rows"], 1)
        self.assertEqual(metrics["dead_letter_row_ids"], [4])
        self.assertEqual(metrics["duplicate_events"], 1)
        self.assertEqual(metrics["row_attempts"][1], 3)
        self.assertEqual(metrics["row_attempts"][2], 2)
        self.assertEqual(metrics["row_attempts"][4], 10)
        self.assertEqual(metrics["broker_records"], 4)
        self.assertEqual(metrics["unique_published_events"], 3)
        self.assertIsNone(metrics["row_last_error"].get(1))
        self.assertNotIn(3, metrics["row_last_error"])
        self.assertEqual(rows[0].published, True)
        self.assertEqual(rows[3].published, False)

    def test_compaction_keeps_latest_and_removes_tombstone(self) -> None:
        log = EventLog()
        log.ensure_topic("lab.compacted.v1", 2)
        log.append("lab.compacted.v1", "k1", "v1")
        log.append("lab.compacted.v1", "k1", "v2")
        log.append("lab.compacted.v1", "k2", "a1")
        log.append("lab.compacted.v1", "k2", "", tombstone=True)
        log.append("lab.compacted.v1", "k3", "z1")
        snapshot = compact_snapshot(log.records("lab.compacted.v1"))
        self.assertEqual(snapshot["tombstones"], ["k2"])
        self.assertEqual(snapshot["latest_by_key"]["k1"].value, "v2")
        self.assertEqual(
            sorted(record.key for record in snapshot["compacted"]), ["k1", "k3"]
        )
        self.assertEqual(log.total_records("lab.compacted.v1"), 5)


class CatalogAndScenarioTests(unittest.TestCase):
    def test_catalog_integrity_checks_all_pass(self) -> None:
        checks = catalog_checks()
        self.assertEqual(len(checks), 20)
        failures = [item for item in checks if not item.passed]
        self.assertEqual(failures, [])

    def test_catalog_shape_matches_repository_contracts(self) -> None:
        catalog = load_catalog()
        topics = topic_map(catalog)
        self.assertEqual(len(topics), 11)
        self.assertEqual(len(event_topics(catalog)), 8)
        self.assertEqual(len(dlq_topics(catalog)), 3)
        subjects = subject_entries(load_subjects())
        self.assertEqual(len(subjects), 21)
        self.assertEqual(set(asyncapi_channel_names()), set(event_topics(catalog)))
        for name, topic in topics.items():
            self.assertEqual(topic["local"]["replicationFactor"], 1)
            self.assertEqual(topic["productionProposal"]["replicationFactor"], 3)
            self.assertEqual(topic["productionProposal"]["minInsyncReplicas"], 2)
            self.assertEqual(topic["cleanupPolicy"], "delete")
            if topic["kind"] == "event":
                self.assertTrue(topic["partitions"] > 0)
                self.assertTrue(topic["retentionMs"] > 0)
            self.assertNotIn(name, subjects)

    def test_sample_events_validate_against_actual_schemas(self) -> None:
        report = validate_sample_events()
        self.assertEqual(report["events"], 21)
        self.assertEqual(report["validated"], 21)
        self.assertEqual(report["subjects"], 21)
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["pii_hits"], [])

    def test_all_scenarios_pass(self) -> None:
        evidence = run_all_scenarios()
        self.assertTrue(evidence["overall_passed"])
        self.assertEqual(evidence["scenario_count"], 10)
        self.assertEqual(evidence["scenarios_passed"], 10)
        self.assertTrue(all(item["passed"] for item in evidence["scenarios"]))
        self.assertEqual(evidence["cloud_actions"], "NOT EXECUTED")
        self.assertEqual(evidence["kafka_broker_executed"], "NOT EXECUTED")
        self.assertEqual(evidence["schema_registry_executed"], "NOT EXECUTED")

    def test_scenario_registry_matches_config(self) -> None:
        config = load_scenarios()
        self.assertEqual(
            [name for name, _ in SCENARIOS], list(config["scenarios"].keys())
        )

    def test_offset_lag_replay_details(self) -> None:
        result = scenario_offset_lag_replay()
        details = result["details"]
        self.assertTrue(result["passed"])
        self.assertEqual(details["produced"], 600)
        self.assertEqual(details["attempts"], 200)
        self.assertEqual(details["unique_delivered"], 197)
        self.assertEqual(details["committed_after_eight_cycles"], 197)
        self.assertEqual(details["lag_after_eight_cycles"], 403)
        self.assertEqual(details["ingested"], 195)
        self.assertEqual(details["duplicates_ignored"], 3)
        self.assertEqual(details["poison_dead_lettered"], 2)
        self.assertEqual(details["replay_lag"], 0)
        self.assertEqual(details["replay_total_unique"], 600)

    def test_outbox_relay_details(self) -> None:
        result = scenario_outbox_relay_retry()
        details = result["details"]
        self.assertTrue(result["passed"])
        self.assertEqual(details["rows_total"], 12)
        self.assertEqual(details["published_rows"], 11)
        self.assertEqual(details["dead_letter_rows"], 1)
        self.assertEqual(details["duplicate_events"], 2)
        self.assertEqual(details["duplicate_event_ids"], ["evt-row-04", "evt-row-05"])
        self.assertEqual(details["broker_records"], 13)
        self.assertEqual(details["unique_published_events"], 11)
        self.assertEqual(details["cycles"], 10)
        self.assertEqual(details["total_attempts"], 29)

    def test_dlq_replay_details(self) -> None:
        result = scenario_dlq_replay()
        details = result["details"]
        self.assertTrue(result["passed"])
        self.assertEqual(details["cycle1_committed"], 6)
        self.assertEqual(details["cycle1_lag"], 2)
        self.assertEqual(details["cycle1_dlq"], 2)
        self.assertEqual(details["seek_offset"], 6)
        self.assertEqual(details["cycle2_lag"], 0)
        self.assertEqual(details["replay_appended"], 1)
        self.assertEqual(details["remaining_dlq"], 1)
        self.assertIn("dlq-error", details["dlq_headers_sample"])
        self.assertIn("dlq-source-offset", details["dlq_headers_sample"])

    def test_checklist_cloud_items_never_executed(self) -> None:
        checklist = load_checklist()
        items = [item for area in checklist["areas"] for item in area["items"]]
        self.assertEqual(len(items), 16)
        self.assertEqual(len(checklist["areas"]), 10)
        self.assertEqual([item["id"] for item in items][0], "S61-01")
        self.assertEqual([item["id"] for item in items][-1], "S61-16")
        self.assertTrue(all("NOT EXECUTED" in item["cloudEvidence"] for item in items))
        self.assertEqual(checklist["cloudActions"], "NOT EXECUTED")


class CliPlanAuditAndComparisonTests(unittest.TestCase):
    def test_cli_plan_is_loopback_only_and_not_executed(self) -> None:
        plan = build_cli_plan()
        self.assertEqual(validate_cli_plan(plan), [])
        self.assertFalse(plan["executed"])
        self.assertFalse(plan["localBrokerExecuted"])
        self.assertEqual(plan["cloudActions"], "NOT EXECUTED")
        self.assertEqual(plan["counts"]["topicsCreated"], 11)
        self.assertEqual(plan["counts"]["subjectsRegistered"], 21)
        self.assertEqual(plan["counts"]["consumerGroupsDescribed"], 3)
        self.assertEqual(plan["counts"]["aclTemplates"], 2)
        self.assertEqual(
            plan["consoleNavigationPath"],
            "Environments → Cluster → Topics → Messages → Schema → Consumers → ACLs → Connectors",
        )
        self.assertTrue(
            all("--dry-run" in group["resetDryRun"] for group in plan["consumerGroupPlan"])
        )
        self.assertTrue(
            all("kafka:29092" in item["localCommand"] for item in plan["topicCreatePlan"])
        )
        self.assertTrue(
            all("localhost:9092" not in item["localCommand"] for item in plan["topicCreatePlan"])
        )

    def test_cli_plan_detects_tampering(self) -> None:
        plan = build_cli_plan()
        tampered = copy.deepcopy(plan)
        tampered["cloudActions"] = "EXECUTED"
        tampered["topicCreatePlan"][0]["localCommand"] += " --partitions 99"
        tampered["consumerGroupPlan"][0]["resetDryRun"] = "kafka-consumer-groups --execute"
        errors = validate_cli_plan(tampered)
        self.assertTrue(any("cloudActions" in error for error in errors))
        self.assertTrue(any("dry-run" in error or "execute" in error for error in errors))

        bad_local = copy.deepcopy(plan)
        bad_local["subjectRegisterPlan"][0]["localCommand"] = "curl http://example.com"
        self.assertTrue(
            any("loopback" in error for error in validate_cli_plan(bad_local))
        )

    def test_comparison_scoring_and_warnings(self) -> None:
        result = evaluate_comparison()
        self.assertTrue(result["passed"], result["errors"])
        self.assertEqual(result["platform_count"], 9)
        self.assertEqual(result["cloud_actions"], "NOT EXECUTED")
        self.assertFalse(result["benchmark_claim"])
        self.assertFalse(result["price_claim"])
        self.assertAlmostEqual(sum(result["weights"].values()), 1.0)
        self.assertGreaterEqual(len(result["non_equivalence_warnings"]), 5)
        self.assertIn("apache-kafka", result["kafka_api_compatible_platforms"])
        self.assertIn("confluent-cloud", result["kafka_api_compatible_platforms"])
        self.assertNotIn("aws-sqs-sns", result["kafka_api_compatible_platforms"])
        for item in result["ranked"]:
            self.assertGreaterEqual(item["weighted_score"], 1.0)
            self.assertLessEqual(item["weighted_score"], 5.0)
        self.assertEqual(result["ranked"][0]["id"], "confluent-cloud")
        self.assertEqual(result["ranked"][-1]["id"], "aws-sqs-sns")

    def test_repo_audit_passes_with_recorded_gaps(self) -> None:
        report = run_audit()
        self.assertTrue(report["passed"])
        self.assertEqual(report["checks_total"], 52)
        self.assertEqual(report["checks_passed"], 52)
        self.assertEqual(report["cloud_actions"], "NOT EXECUTED")
        self.assertEqual(report["kafka_broker_executed"], "NOT EXECUTED")
        self.assertEqual(report["schema_registry_executed"], "NOT EXECUTED")
        self.assertEqual(report["docker_executed"], "NOT EXECUTED")
        self.assertEqual(report["recorded_gaps"], RECORDED_GAPS)
        gap_ids = {gap["id"] for gap in report["recorded_gaps"]}
        self.assertEqual(len(gap_ids), 10)
        for expected in (
            "GAP-TOPIC-IAC",
            "GAP-ACL-IAC",
            "GAP-REPLICATION",
            "GAP-AUTO-CREATE",
            "GAP-RETENTION",
            "GAP-ANALYTICS-DLQ",
            "GAP-DLQ-SCHEMA",
            "GAP-DLQ-NAMING",
            "GAP-EXACTLY-ONCE",
            "GAP-COMPOSE-HEALTHCHECK",
        ):
            self.assertIn(expected, gap_ids)
        self.assertTrue(
            all(
                gap["status"] in {"RECORDED - NOT FIXED", "NOT EXECUTED"}
                for gap in report["recorded_gaps"]
            )
        )

    def test_comparison_config_weights_are_qualitative_only(self) -> None:
        config = load_comparison()
        self.assertIn("not", config["scope"].lower())
        self.assertGreaterEqual(len(config["decisionGuide"]), 4)
        for platform in config["platforms"]:
            self.assertTrue(platform["pros"])
            self.assertTrue(platform["cons"])
            self.assertTrue(platform["impact"])


if __name__ == "__main__":
    unittest.main()
````

## Local validation evidence

Deterministic package evidence below was produced locally/offline with Python `3.12.12`, PyYAML `6.0.3` and Terraform `1.17.2`, without Docker. Separately, on 2026-12-20, the operator executed a real local loopback Docker Compose drill with pinned Apache Kafka `4.4.0` + Schema Registry `8.4.1`, recorded it in its own subsection below, and tore it down. No Confluent Cloud, Confluent CLI/Console, AWS, Azure or GCP credential/API was used or called; scenario values are simulator observations and loopback observations are local single-node evidence, not cloud measurements.

| Stage | Command executed | Recorded result | Honest scope |
|---:|---|---|---|
| 1 | Python compile all package `.py`; `bash -n scripts/run-local-validation.sh`; parse config/fixture JSON; `terraform -chdir=05_INFRASTRUCTURE/terraform fmt -check -recursive` | Python sources compiled without bytecode writes; 6 JSON configs/fixtures parsed; shell syntax valid; Terraform formatting exit 0 | Static syntax/format only |
| 2 | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/scan_project.py` | Scanner clean; no hardcoded secrets, DB/state/plan/tfvars/backend/cache/log residue, task markers or suppressions | Teaching guardrail only; self-excludes scanner path |
| 3 | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v` | `Ran 29 tests ... OK` covering schema validation/compatibility, Murmur2, assignments, event log, outbox relay, compaction, catalog/samples, scenarios, CLI plan, audit gaps and comparison | Local/offline tests only |
| 4 | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/run_local_lab.py --output <temp>/local-lab-evidence.json` | 10/10 scenarios passed; 108/108 checks; `cloud_actions=NOT EXECUTED`; `kafka_broker_executed=NOT EXECUTED`; `schema_registry_executed=NOT EXECUTED`; `docker_executed=NOT EXECUTED` | Deterministic in-process simulator only |
| 5 | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_streaming_contracts.py --output <temp>/contract-audit.json` | `passed=True`; 72/72 checks (catalog 20/20, static audit 52/52); 21/21 sample events valid with 0 errors/0 PII hits; 10 recorded gaps; cloud/broker/registry/docker/terraform plan-apply-destroy `NOT EXECUTED` | Static text/schema review only |
| 6 | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/compare_platforms.py --output <temp>/comparison.json` | 9 platforms; weights sum 1.0; 6 non-equivalence warnings; qualitative ranking Confluent Cloud 4.85 through AWS SQS + SNS 2.55; `benchmark_claim=false`, `price_claim=false`, `cloud_actions=NOT EXECUTED` | Teaching judgement, not vendor benchmark/price quote |
| 7 | Existing `verify_secrets_scan.py --root <package>` and `verify_terraform_structure.py` | Secret scan gate passed; Terraform structure validator preserved 14 modules/versions/lockfiles/backend/order/tests/no state residue | Compatibility gates only; no cloud call |
| 8 | `PYTHONDONTWRITEBYTECODE=1 bash scripts/run-local-validation.sh`; `python3 scripts/verify_reference_61.py`; `mmdc` render check | Runner exit 0; verifier confirms 24/24 exact full-file sections, 12/12 numbered Mermaid diagrams rendered, required disclosures present, map row 61/rows 60-51A preserved/pointer 62, table widths 0 errors; no cache/DB/log residue | Documentation/map consistency only |

### Separate executed local loopback drill (2026-12-20, torn down; cloud NOT EXECUTED)

The operator ran this disposable loopback drill with Docker `28.3.3` / Compose
`v2.39.2-desktop.1` against the already-pinned local images after Docker became
available. It used only `127.0.0.1` loopback ports and container-internal Kafka
tools; no cloud credential, cloud API, Confluent CLI/Console, paid lab or cloud
resource was used or touched.

| Step | Real local command/action (Docker) | Recorded result | Honest scope |
|---:|---|---|---|
| L1 | `docker compose -f contracts/compose.yaml up -d` for Apache Kafka `4.4.0` + Schema Registry `8.4.1` on loopback `127.0.0.1:19092`/`18085` | Kafka container healthy and reported `4.4.0`; Schema Registry HTTP `/subjects` returned `200 []` and logs started `8.4.1`; the compose `schema-registry` healthcheck reported **unhealthy** because the image has no `curl` (`/bin/sh: line 1: curl: command not found`), so `up --wait` fails on health despite working HTTP | Single-node local loopback RF1/minISR1; defect recorded as `GAP-COMPOSE-HEALTHCHECK`; `contracts/compose.yaml` was not edited |
| L2 | `PYTHONDONTWRITEBYTECODE=1 python3 contracts/scripts/verify_schema_registry.py` against `http://127.0.0.1:18085` | `OK: registered 21 JSON Schemas; compatible additive change accepted; breaking change rejected HTTP 409; cleanup complete`; `GET /subjects` returned 21 subjects; `GET /config` returned `BACKWARD_TRANSITIVE` | Local Schema Registry only; not Confluent Cloud and not a full JSON Schema specification conformance test |
| L3 | `docker compose -f contracts/compose.yaml exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:29092 ...` `--create`/`--describe` for all 11 catalog topics | All 11 topics existed and `--describe` matched catalog partitions, `cleanup.policy=delete`, retention ms and `min.insync.replicas=1` with local RF1; in-container `kafka:29092` is the working broker listener, so generated local plan commands were corrected from host `localhost:9092` to `kafka:29092` | Local RF1/minISR1 only; cloud RF3/minISR2 proposal remains unverified; local auto-create stays enabled in compose |
| L4 | `kafka-console-producer.sh`/`kafka-console-consumer.sh` with `parse.headers=true`/`parse.key=true` across the 8 event topics, then synthetic poison on `ecom.notification.dlq.v1` | 21 sample events produced with keys/headers (offset sum `21` across the 8 event topics); `ecom.orders.v1` consumed 4 records with key/headers and `ord_3001` at partition 5 offsets 0 then 1 in order; synthetic `dlq_61` record with `dlq-error`/`dlq-source-topic` headers produced/consumed on the DLQ topic | Local loopback only; synthetic sample data only, no production traffic or cloud broker |
| L5 | `kafka-console-consumer.sh` with `--group streaming-lab-61-verify`; `kafka-consumer-groups.sh --describe`; `kafka-consumer-groups.sh --reset-offsets --to-earliest --all-topics --dry-run` | Group consumed 4 `ecom.orders.v1` records; describe showed committed offsets with `LAG 0`; dry-run printed planned `NEW-OFFSET 0` only without executing; the probe group was deleted | Local loopback only; no approved replay, cloud group or cloud offset reset was touched |
| L6 | Delete the 11 lab topics; `docker compose -f contracts/compose.yaml down -v --remove-orphans`; check containers/networks/ports | Only broker-internal `__consumer_offsets` and `_schemas` remained before teardown; `ecom-contracts-kafka-1`, `ecom-contracts-schema-registry-1`, network `ecom-contracts_default` and volumes were removed; no `ecom-contracts` containers/network remained; loopback ports `19092`/`18085` were closed | Disposable local probe only; no cloud resource, credential or cost action executed; zero cost is never claimed |

### Deterministic scenario evidence

| Scenario | Observations recorded from the executed local run |
|---|---|
| `catalog_integrity` | 24 checks; catalog 20 checks pass; 11 topics (8 event + 3 DLQ), 21 subjects, 21 sample events; local RF1/minISR1 and production RF3/minISR2 proposals; all cleanup `delete` |
| `sample_event_validation` | 21 events, 21 validated against real repository schemas, 0 schema failures, 0 forbidden PII/document-byte keys |
| `schema_evolution` | 8 cases: 3 compatible (additive optional field, widen string to string or null, drop required keeping optional), 5 breaking (add required, narrow to integer, change const, remove enum value, forbid additionalProperties); in-memory registry accepts compatible and rejects breaking |
| `partition_ordering` | `ecom.orders.v1` 12 partitions, 3 keys x 5 events = 15 records; partitions by key `ord-1001 -> 6`, `ord-1002 -> 8`, `ord-1003 -> 6`; same key same partition true; per-key order preserved true; offsets contiguous true |
| `consumer_rebalance` | 48 records; 2 consumers each 6 partitions, 3 consumers each 4, 4 consumers each 3; assignments cover all partitions with no overlap; lag after rebalance 0 |
| `offset_lag_replay` | 600 produced; 200 attempts; 197 unique delivered/committed after 8 cycles; lag 403; 195 ingested; 3 duplicate deliveries ignored; 2 poison records dead-lettered; replay from earliest reaches lag 0 with 600 total unique events and 195 duplicates ignored |
| `outbox_relay_retry` | 12 rows; 11 published; 1 dead-lettered at max attempts 10 (`row 6`); 2 crash-after-ack duplicate records (`evt-row-04`, `evt-row-05`) deduped by `eventId`; 13 broker records; 11 unique events; 29 total attempts |
| `compaction_tombstone` | Synthetic `lab.compacted.v1` not cataloged; 19 raw records compact to 5 latest values for keys `key-1`..`key-5`; tombstone removes `key-0`; repository event topics all use `delete` true |
| `dlq_replay` | On `ecom.notification.dlq.v1` plan: 8 records; cycle 1 commits 6, ingests 4, dead-letters 2, lag 2; operator `seek(partition, 6)`; cycle 2 lag 0, appends 1 fixed replay, ingests 6; final ingested 7, 1 poison remains in DLQ; headers include `dlq-error`, `dlq-source-topic`, `dlq-source-offset`, `correlationId`, `eventId`, `eventType` |
| `cli_plan` | 11 topic create commands, 21 subject register commands, 3 consumer-group describe/dry-run plans, 2 ACL templates; Console path `Environments → Cluster → Topics → Messages → Schema → Consumers → ACLs → Connectors`; `executed=false`, `localBrokerExecuted=false`, `cloud_actions=NOT EXECUTED`; plan validation 0 errors |

### Qualitative platform comparison result (teaching judgements only)

| Rank | Platform | Weighted score | Kafka API compatible | Honest note |
|---:|---|---:|---|---|
| 1 | Confluent Cloud | 4.85 | Yes | Closest managed Kafka + Schema Registry/ACL/connector match; paid service with lock-in risk if provider features are used heavily |
| 2 | Amazon MSK | 4.40 | Yes | Managed Kafka-compatible inside AWS VPC; Schema Registry and connectors are separate services |
| 3 | Apache Kafka `4.4.0` self-managed | 4.25 | Yes | Exact local engine and full control; operator owns HA/upgrades/monitoring |
| 4 | Azure Event Hubs | 3.70 | Yes (subset) | Kafka-compatible surface differs in ACL/config limits; identity/pricing Azure-centric |
| 5 | Google Cloud Pub/Sub | 3.50 | No | Serverless subscriptions/ack/seek; not Kafka partitions/consumer-group offsets |
| 6 | Amazon Kinesis Data Streams | 3.40 | No | Shards/KCL differ from Kafka partitions and consumer groups |
| 7 | Azure Service Bus | 2.95 | No | Queue/topic/session enterprise messaging with built-in DLQ; not a partitioned event log |
| 8 | Amazon EventBridge | 2.85 | No | Serverless rule-based event bus; no Kafka partition/key ordering or consumer offsets |
| 9 | Amazon SQS + SNS | 2.55 | No | Simple managed queues/fan-out with FIFO limits; no partitioned log replay |

Weights: ordering `0.20`, replay `0.20`, ops `0.15`, delivery `0.15`, portability `0.15`, schema `0.15` (sum `1.00`). Six non-equivalence warnings cover feature differences, Kafka-compatibility subsets, per-key/per-session ordering limits, at-least-once consumer idempotency, non-portable Schema Registry concepts and no price/SLA/benchmark/exam guarantee. This table is **not vendor benchmarks** or a price quote.

### Recorded static audit and honest gaps

| Gap ID | Recorded finding | Status |
|---|---|---|
| `GAP-TOPIC-IAC` | No Terraform resources create/configure Kafka/Confluent topics, partitions, retention or cleanup policy; values live only in local compose defaults and lab catalog | `RECORDED - NOT FIXED` |
| `GAP-ACL-IAC` | No Terraform or repository config defines service accounts, Kafka ACLs or least-privilege topic/group permissions | `RECORDED - NOT FIXED` |
| `GAP-REPLICATION` | Local compose uses single-node KRaft RF1/minISR1; production RF3/minISR2 exists only as proposal | `RECORDED - NOT FIXED` |
| `GAP-AUTO-CREATE` | `contracts/compose.yaml` enables `KAFKA_AUTO_CREATE_TOPICS_ENABLE=true`; cloud disablement is not enforced in repo infrastructure | `RECORDED - NOT FIXED` |
| `GAP-RETENTION` | Event topic retention/cleanup policies are not codified outside this lab catalog; no delete-records/replay-window automation | `RECORDED - NOT FIXED` |
| `GAP-ANALYTICS-DLQ` | Analytics `ProjectionEventParser` skips malformed JSON without a DLQ side output, recorded in its source comment | `RECORDED - NOT FIXED` |
| `GAP-DLQ-SCHEMA` | DLQ topics carry raw poison bytes plus `dlq-*` headers and are absent from `subjects.json`/AsyncAPI | `RECORDED - NOT FIXED` |
| `GAP-DLQ-NAMING` | `ecom.notification.dlq.v1` is singular vs source `ecom.notifications.v1`; `ecom.audit.dlq.v1` has no `ecom.audit.v1` source topic | `RECORDED - NOT FIXED` |
| `GAP-EXACTLY-ONCE` | Outbox relay and consumers are at-least-once with idempotent ingestion; no Kafka transactions/exactly-once stream processing | `RECORDED - NOT FIXED` |
| `GAP-COMPOSE-HEALTHCHECK` | `contracts/compose.yaml` `schema-registry` healthcheck invokes `curl`, absent in the pinned `confluentinc/cp-schema-registry:8.4.1` image, so `up --wait` reports unhealthy while HTTP `/subjects` works; separate local loopback drill used `up -d`, verified HTTP and tore down. Cloud broker/registry proof remains `NOT EXECUTED` | `RECORDED - NOT FIXED` |

## Warnings, limitations and honest gap register

| # | Warning or limitation | Impact | Required future action |
|---:|---|---|---|
| 1 | Package lab is an in-process deterministic simulator; a separate single-node local loopback Kafka `4.4.0` + Schema Registry `8.4.1` drill was executed and torn down, but neither is Confluent Cloud | Simulator and single-node loopback observations cannot prove cloud RF3/minISR2, ACL, managed registry compatibility, scale or failover behavior | Approved Confluent Cloud lab reference `62` with captured redacted evidence; keep simulator/loopback results labeled local |
| 2 | Docker was unavailable during initial package authoring; the later 2026-12-20 local loopback drill used Docker and container-local Kafka tools, but no Confluent CLI/Console and no `curl` inside the Schema Registry image | `up --wait` reports Schema Registry unhealthy despite working HTTP (`GAP-COMPOSE-HEALTHCHECK`); cloud CLI/Console and production-grade CLI checks remain untested | Fix the healthcheck through an approved infrastructure change; use approved Confluent CLI/Console in reference `62` and record redacted output |
| 3 | Schema compatibility is an offline subset evaluator plus a local loopback Schema Registry `8.4.1` probe; not Confluent Cloud registry and not full JSON Schema specification conformance | Local loopback accepted additive and rejected breaking HTTP `409`; cloud subject/version and edge-case schema semantics remain unverified | Approved Confluent Cloud registry compatibility/rejection evidence and official compatibility semantics verification |
| 4 | Topic catalog partitions/retention and RF3/minISR2 are proposals only; local loopback probe topics were created and deleted with RF1/minISR1 | No cloud topic exists; cloud auto-create and managed defaults remain unverified | Apply approved catalog during reference `62`; disable auto-create; verify cloud broker `describe` output |
| 5 | No repository IaC for topics or ACLs; DLQ naming/schema/analytics DLQ/dedupe gaps are recorded | Drift, unauthorized topic access or silent analytics drops are possible in future environments | Approval-gated Infrastructure-as-Code/ACL design and approved code fixes; never inferred automatically from this lab |
| 6 | Outbox/consumers are at-least-once, not exactly-once; duplicates are expected on crash-after-ack | Consumer idempotency by `eventId` is mandatory; no transactional exactly-once guarantee exists | Preserve idempotent consumers or explicitly approve a new transaction design with tests |
| 7 | Platform comparison scores are qualitative teaching weights, not vendor benchmarks, SLAs or prices | Rankings must not be used as procurement or capacity proof | Verify official docs/limits/pricing/SLA and run approved proof-of-concept before paid decision |
| 8 | CLI/Console plan outputs are templates only with `REPLACE_WITH_*` tokens; separate local loopback drill executed local Kafka CLI equivalents and corrected in-container bootstrap to `kafka:29092` | No cloud credential/cluster/service-account listing, no cloud ACL or topic created; Confluent CLI/Console not exercised | Prefer Vault `43`/approved secret handling; capture redacted cloud CLI/Console evidence only in approved lab |
| 9 | No cloud credentials, state, plan, tfvars, backend, cache or cost data exist in this package | No cloud resource was created or destroyed; approved cloud labs can incur cost and billing lag | Written approval, budget/expiry/time-box/owner, teardown and residual check; **zero cost is never claimed** |
| 10 | Preserved boundaries: ECS Fargate primary, Vault `43` only secret manager, Consul non-secret only, Boundary operator access only, Nomad comparison-only, Packer EC2 AMIs only | Any future lab must not silently change runtime/secret/access/image boundaries or treat comparison as equivalence | New ADR and explicit approval for any boundary change; no feature parity, cross-cloud equivalence, exam guarantee or unverified claim |

## Cloud-only lab procedure (documented only, NOT EXECUTED)

Every step in this section is documented for a future explicitly approved cloud run and remains **NOT EXECUTED**. A separate local loopback Docker drill with Kafka `4.4.0` + Schema Registry `8.4.1` was executed and torn down on 2026-12-20 (see Local validation evidence), but no Confluent CLI/Console, Confluent Cloud, AWS/Azure/GCP API, cloud topic/ACL/subject mutation, paid lab, cloud teardown or cost check was executed in reference `61`. Reference `62` is the mandatory paid Confluent Cloud lab after approval; reference `63` certification drills come after that.

### Preconditions before any future cloud run

| Gate | Requirement | Evidence to record when approved |
|---:|---|---|
| 1 | Written human approval naming Confluent Cloud environment/cluster, cloud provider/region, owner, budget/expiry, time-box, stop conditions and teardown/residual owner | Written approval reference, budget/owner/time-box record |
| 2 | Explicit credential handling through Vault `43`/approved secret manager; no credentials, cluster ids or secrets in docs/commands/logs | Redacted credential-handling review and Vault path reference only |
| 3 | Confirm reference `61` local validation passed (including the documented 2026-12-20 local loopback drill and teardown) and read `GAP-TOPIC-IAC`/`GAP-ACL-IAC`/`GAP-AUTO-CREATE`/`GAP-RETENTION`/`GAP-REPLICATION`/`GAP-EXACTLY-ONCE`/`GAP-COMPOSE-HEALTHCHECK` with all 10 gaps visible | Local validation evidence and acknowledged gap register |
| 4 | Preserved runtime boundaries confirmed: ECS Fargate primary, Vault `43` secret manager, Consul non-secret, Boundary operator access, Nomad comparison-only, Packer EC2 AMIs only | Boundary/ADR review and no-change confirmation |
| 5 | Approved disposable environment, synthetic data only, no production data; cluster auto topic creation disabled before workloads; official pricing/limits/SLA verified for current date | Environment/budget approval and official documentation notes with date |
| 6 | Teardown/rollback plan, residual/billing-lag owner; **zero cost never claimed** | Teardown approval, stop conditions and residual checklist |

### Approval-gated cloud execution sequence (all steps NOT EXECUTED)

| Step | Action (future approved run only) | Expected real evidence if later executed | Status |
|---:|---|---|---|
| 1 | Confirm approval/budget/time-box; verify Confluent Cloud environment/cluster, region and official CLI/auth instructions without storing secrets | Approved environment identifier (redacted), dated official doc references | `NOT EXECUTED` |
| 2 | Use the plan from `config/topic-catalog.json`: create 11 topics with approved partitions/retention/`delete`, disable auto-create, verify RF3/minISR2 proposals and broker `describe` output | Topic list/describe showing names, partitions, retention, cleanup, RF/minISR | `NOT EXECUTED` |
| 3 | Register all 21 JSON Schemas under `<topic>-<eventType>-value` using approved CLI/Console path with `BACKWARD_TRANSITIVE`; store no secrets in repo | Subject/version listing and compatibility settings | `NOT EXECUTED` |
| 4 | Prove compatible evolution accepted and breaking evolution rejected by real Schema Registry; record redacted response without schema/credential leakage | Registry error/response and version state evidence | `NOT EXECUTED` |
| 5 | Produce redacted sample events from the 21 fixtures/outbox path; inspect key/partition/offset, headers `eventId`/`eventType`/`traceparent` and envelope; confirm no PII/document bytes | Redacted message samples and partition/offset listing | `NOT EXECUTED` |
| 6 | Verify consumer groups and lag; run `--dry-run` offset reset only, then an approved replay drill; inspect DLQ headers and approved DLQ replay; verify duplicate dedupe by `eventId` | Consumer-group describe/lag, dry-run output and approved replay evidence | `NOT EXECUTED` |
| 7 | Verify ACL/service-account model with least privilege using plan from `cli_plan.py`; approve service accounts and ACLs explicitly, confirm no broad wildcard permissions | Service-account/ACL listing, redacted principal mapping and secret-manager reference | `NOT EXECUTED` |
| 8 | Confirm analytics DLQ gap decision, DLQ naming/schema handling, and whether any topic needs compaction; keep `ecom.*.v1` at `delete` unless approved otherwise | Approved gap decision record and topic cleanup verification | `NOT EXECUTED` |
| 9 | Verify official pricing/limits/SLA at execution date and run budget/stop checks; no vendor benchmark claim is made | Dated official doc links/pricing review and budget status | `NOT EXECUTED` |
| 10 | Tear down approved topics/ACLs/subjects/environment as approved; check residual resources and billing lag | Teardown output, residual inventory and cost review with billing-lag note; zero cost never claimed | `NOT EXECUTED` |
| 11 | Update docs/map only after real redacted evidence exists; preserve references `01`–`60` and optional `51A`; keep reference `62`/`63` sequencing | Doc/map diff referencing real evidence only | `NOT EXECUTED` |

## Turn record / chat transcript

### Learner request / task

```text
next deteailed reference and all the details ready for implementation and apply

Continue strict numbered order at reference 61 after reference 60: create and validate the Confluent/data-streaming topics, schemas, events and platform comparison hands-on full reference plus dedicated lab package; cover every `ecom.*.v1` topic with partitions/retention/cleanup/key/compaction choice, event envelope and sample events from service outbox relays, Schema Registry subjects/compatibility/evolution, ACL/service-account model, consumer groups/offset/lag/replay/DLQ, CLI and Console navigation, and a situation-based comparison matrix for Confluent Cloud vs Apache Kafka vs Amazon MSK vs EventBridge vs SQS/SNS vs Kinesis vs Azure Event Hubs/Service Bus vs GCP Pub/Sub with pros/cons/impact and non-equivalence warnings; local Kafka 4.4.0 and Schema Registry 8.4.1 compose configs are reference configs only; any cloud/paid lab requires approval and teardown; this reference is mandatory before paid Confluent Cloud lab 62 and certification drills are 63; preserve references 01-60 and optional 51A; keep ECS Fargate primary, Vault 43 only secret manager, Consul non-secret only, Boundary operator access only, Nomad comparison-only, Packer EC2 AMIs only; do not execute unapproved broker/cloud actions; validate locally/offline, scan, render Mermaid, and update the service reference map only after real local validation with the serial cloud lab/verify/teardown/update procedure ready.
```

### Assistant final response (preserved)

- Completed reference `61` locally/offline only: added `04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab/` with 24 files — `.gitignore`, `README.md`, five configs (11-topic catalog with partitions/retention/`delete` cleanup/key rationale/compaction rationale, 8-case `BACKWARD_TRANSITIVE` evolution cases, 10-scenario inputs, 9-platform qualitative comparison with 6 non-equivalence warnings and decision guide, 16-item/10-area checklist), 21 reconstructed sample events, nine `streaming_lab` modules (schema subset validator/compatibility/in-memory registry, Murmur2 partitioner/range assignor, catalog/sample validation, event log/outbox relay/compaction simulator, comparison, plan-only CLI/Console generator, 52-check repository audit with 10 recorded gaps, 10 deterministic scenarios with 108 checks), scanner, local lab runner, streaming contract audit script, comparison script, eight-stage validation runner, reference verifier, 29 tests and complete reference document with 24 exact full-file sections and 12 numbered high-contrast Mermaid diagrams.
- Preserved references `01`–`60` and optional `51A`; no product service, contract, schema or Terraform module was edited. Boundaries remain: ECS Fargate primary runtime, Vault reference `43` only secret manager, Consul non-secret only, Boundary operator access only, Nomad comparison-only, Packer EC2 AMIs only. Local compose configs pin Apache Kafka `4.4.0` and Schema Registry `8.4.1` on `127.0.0.1` loopback but were only inspected statically.
- Executed locally/offline with Python `3.12.12`, PyYAML `6.0.3` and Terraform `1.17.2`: Python compile, JSON parse, shell syntax and `terraform fmt -check -recursive` passed; scanner clean; 29 tests OK; 10/10 in-process scenarios passed 108/108 checks (catalog 11 topics = 8 event + 3 DLQ, 21 subjects, 21/21 sample events valid with 0 errors/0 PII hits; evolution 3 compatible/5 breaking; partitions 15 records/12 partitions same-key order preserved; rebalance 48 records with 6/4/3 sizes and lag 0; offset/lag/replay 600 events, 197 committed, lag 403, 195 ingested, 3 duplicates ignored, 2 poison DLQ, replay lag 0 and 600 unique; outbox 12 rows/11 published/2 crash-after-ack duplicates deduped/1 dead-letter row 6/13 broker records/29 attempts; compaction synthetic 19 raw to 5 latest with 1 tombstone and repository topics `delete`; DLQ seek/replay 8 records cycle1 lag 2 DLQ 2, replay 1 fixed and 1 remaining; CLI plan 11 topics/21 subjects/3 consumer-groups/2 ACL templates, `executed=false`, `cloud_actions=NOT EXECUTED`); static contract audit 72/72 checks (catalog 20/20, audit 52/52) with 10 honest gaps; qualitative comparison passed 9 platforms with weights sum 1.0, 6 warnings and no benchmark/price claim; existing secret-scan/Terraform structure gates passed; reference verifier confirms 24/24 exact doc sections, 12/12 rendered Mermaid diagrams, map row `61`/prior rows preserved/pointer `62`, table widths 0 errors; temp evidence removed and no cache/DB/log residue remains.
- **NOT EXECUTED:** every Docker/compose start, Apache Kafka `4.4.0` broker, Schema Registry `8.4.1`, Kafka/Confluent CLI command, Confluent Console interaction, Confluent Cloud/CLI, AWS MSK/EventBridge/SQS/SNS/Kinesis, Azure Event Hubs/Service Bus, Google Cloud Pub/Sub, topic/subject/ACL mutation, credential/secret retrieval, paid lab reference `62`, certification drills `63`, Terraform real plan/apply/destroy and teardown/residual/cost action. Local simulator outputs and qualitative scores are not broker/cloud measurements, vendor benchmarks, prices, SLAs, feature parity, cross-cloud equivalence, compatibility guarantees or exam-pass guarantees; zero cost is never claimed.
- Updated `SERVICE_REFERENCE_MAP.md` only after real local validation: row `61` records local/offline validation evidence with all broker/cloud actions `NOT EXECUTED`, prior rows `01`–`60`/`51A` and history are preserved, and the canonical next numbered pointer is reference `62` (paid Confluent Cloud lab; reference `63` certification drills remain after it).


### Follow-up learner request / task

```text
With the Docker daemon now running, execute the previously blocked real local Docker validation for reference 61 against contracts/compose.yaml (Apache Kafka 4.4.0 + Schema Registry 8.4.1, loopback only), record honest local evidence, fix only real package defects found, update docs/map while keeping all cloud actions NOT EXECUTED, and tear down with no residue.
```

### Assistant follow-up response (preserved)

- Executed the real local loopback drill on 2026-12-20 with Docker `28.3.3` / Compose `v2.39.2-desktop.1` against pinned `apache/kafka:4.4.0` + `confluentinc/cp-schema-registry:8.4.1` on `127.0.0.1:19092`/`18085`; no cloud credentials or cloud APIs were used.
- `contracts/scripts/verify_schema_registry.py` succeeded live: `OK: registered 21 JSON Schemas; compatible additive change accepted; breaking change rejected HTTP 409; cleanup complete`; `GET /subjects` showed 21 subjects and `GET /config` returned `BACKWARD_TRANSITIVE`.
- Created/described all 11 catalog topics with catalog partitions/retention/`delete`/`min.insync.replicas=1` (local RF1); produced all 21 sample events with keys/headers across the 8 event topics (offset sum 21); consumed `ecom.orders.v1` observing `ord_3001` partition 5 offsets 0 then 1; produced/consumed a synthetic poison record on `ecom.notification.dlq.v1` with `dlq-error`/`dlq-source-topic` headers.
- Observed consumer group `streaming-lab-61-verify` committed offsets/`LAG 0` and `--reset-offsets --to-earliest --all-topics --dry-run` planned `NEW-OFFSET 0` only; deleted the group and all 11 lab topics. `docker compose -f contracts/compose.yaml down -v --remove-orphans` removed containers, network and volumes; no `ecom-contracts` containers/network or open `19092`/`18085` ports remained.
- Real defects/gaps found and recorded: `contracts/compose.yaml` `schema-registry` healthcheck calls `curl`, absent from the pinned `8.4.1` image, so `up --wait` reports unhealthy while HTTP works (`GAP-COMPOSE-HEALTHCHECK`, recorded not fixed; compose untouched); generated local CLI plans used host `localhost:9092`/`localhost:19092` inside `docker compose exec kafka`, so `cli_plan.py` and the affected test/scenario/verifier/doc file sections were corrected to in-container `kafka:29092`.
- Package validation re-run: scanner clean; 29 tests OK; 10/10 scenarios 108/108 checks; 72/72 static contract/catalog audit checks with 10 gaps; comparison 9 platforms/weights 1.0/6 warnings; 24/24 exact full-file doc sections; 12 numbered Mermaid diagrams rendered with `mmdc`; map row `61`/prior rows preserved/pointer `62`/table widths 0 errors; no cache/DB/log residue.
- **NOT EXECUTED:** all Confluent Cloud/CLI/Console, AWS MSK/EventBridge/SQS/SNS/Kinesis, Azure Event Hubs/Service Bus, GCP Pub/Sub, cloud credentials/API, cloud topic/subject/ACL mutation, paid lab reference `62`, certification drills `63`, Terraform real plan/apply/destroy and cloud teardown/cost actions. Local loopback evidence is not cloud proof; zero cost is never claimed. Preserved boundaries remain ECS Fargate primary, Vault reference `43` only secret manager, Consul non-secret only, Boundary operator only, Nomad comparison-only, Packer EC2 AMIs only.
- Updated `SERVICE_REFERENCE_MAP.md` row `61`, maintenance log and current follow-up pointer/evidence only after this real local validation, preserving prior rows/history and the canonical next pointer `62`.
