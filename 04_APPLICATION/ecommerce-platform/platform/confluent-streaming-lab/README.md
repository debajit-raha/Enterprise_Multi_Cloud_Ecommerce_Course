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
