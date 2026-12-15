# Compatibility Research — OpenTelemetry, Prometheus, Grafana, Tempo and ELK

- Family: OpenTelemetry, Prometheus, Grafana, Tempo and ELK
- Research date: 2026-12-15
- Status: CANDIDATE — no observability stack proof yet
- Follows: Prompt 02 (one named technology family at a time)

## Official sources checked (accessed 2026-12-15)

| Source | URL | What it establishes |
|---|---|---|
| OpenTelemetry Java instrumentation README | https://github.com/open-telemetry/opentelemetry-java-instrumentation | Java agent JAR attaches to Java 8+ applications; library/framework auto-instrumentation list |
| OTel Java instrumentation releases | https://github.com/open-telemetry/opentelemetry-java-instrumentation/releases | Current observed agent release v2.34.0 (2026-11-18) |
| OTel Java BOM Maven metadata | https://repo1.maven.org/maven2/io/opentelemetry/opentelemetry-bom/maven-metadata.xml | Current release 1.69.0 (updated 2026-12-11) |
| OTel Spring Boot starter Maven metadata | https://repo1.maven.org/maven2/io/opentelemetry/instrumentation/opentelemetry-spring-boot-starter/maven-metadata.xml | Current release 2.34.0 |
| OTel Collector releases | https://github.com/open-telemetry/opentelemetry-collector-releases/releases | Current observed release v0.167.0 (2026-12-11) |
| Prometheus releases | https://github.com/prometheus/prometheus/releases | Current observed release v3.17.0 (2026-12-11) |
| Grafana releases | https://github.com/grafana/grafana/releases | Current observed release v13.4.0 (2026-12-08) |
| Grafana Tempo releases | https://github.com/grafana/tempo/releases | Current observed release v3.1.2 (2026-12-10) |
| Elasticsearch releases | https://github.com/elastic/elasticsearch/releases | Current observed release v9.6.0 (2026-12-07) |
| Kibana releases | https://github.com/elastic/kibana/releases | Current observed release v9.6.0 (2026-12-07) |
| Logstash releases | https://github.com/elastic/logstash/releases | Current observed release v9.6.0 (2026-12-07) |
| Elastic licensing FAQ | https://www.elastic.co/pricing/faq/licensing | AGPLv3 option added for free portions of Elasticsearch/Kibana source; verify component/version licence |
| Grafana licensing | https://grafana.com/licensing/ | Grafana core OSS projects moved from Apache-2.0 to AGPLv3 in April 2021 |

## Candidate selection and rationale

| Component | Candidate | Why | Status |
|---|---|---|---|
| OpenTelemetry Java agent | `2.34.0` | Current observed agent release; attaches to Java 8+; must be proved on Java 21 and Spring Boot 4.2.0 | CANDIDATE |
| OpenTelemetry Java BOM | `1.69.0` | Current Maven BOM for SDK/API/extensions; align all OTel Java libraries through BOM | CANDIDATE |
| OpenTelemetry Spring Boot starter | `2.34.0` | Current instrumentation starter; verify Boot 4.2 compatibility vs agent-only approach | CANDIDATE |
| OpenTelemetry Collector (contrib) | `0.167.0` | Current collector release; OTLP receiver/exporter, batch/redaction processors | CANDIDATE |
| Prometheus | `3.17.0` | Current release observed 2026-12-11; metrics backend; Apache-2.0 | CANDIDATE |
| Grafana | `13.4.0` | Current release observed 2026-12-08; dashboards for traces/metrics; AGPLv3 OSS | CANDIDATE |
| Grafana Tempo | `3.1.2` | Current release observed 2026-12-10; traces backend; AGPLv3 OSS | CANDIDATE |
| Elasticsearch | `9.6.0` | Current release observed 2026-12-07; log indexing/search; component-specific Elastic licence | CANDIDATE |
| Kibana | `9.6.0` | Current release observed 2026-12-07; log search dashboards; component-specific Elastic licence | CANDIDATE |
| Logstash | `9.6.0` | Current release observed 2026-12-07; log ingestion/transform; component-specific Elastic licence | CANDIDATE |
| Fluent Bit | Not selected for v1 | Architecture allows Logstash; avoid second log shipper unless Logstash resource use is proven too heavy | NOT_SELECTED |

## Java 21 / Spring Boot 4.2 compatibility notes

1. OTel Java agent supports Java 8+; our services use Java 21 LTS. Verify agent 2.34.0 on Java 21 and Spring Boot 4.2.0 with real startup/trace evidence.
2. Choose one instrumentation approach: Java agent or OTel Spring Boot starter, not both unless the instrumentation list proves no duplicate spans. The agent is easier for auto-instrumentation; the starter gives code-level control.
3. Use `opentelemetry-bom:1.69.0` to align SDK/API versions; do not mix unrelated OTel Java library versions.
4. Spring Boot 4.2 includes Micrometer tracing support; if Micrometer tracing is used instead of OTel Java agent, record the bridge/version in a separate proof. Do not silently mix two tracing bridges.
5. OTLP is the wire contract: services/collector use OTLP gRPC/HTTP; Tempo receives OTLP traces; Prometheus scrapes/remote-writes metrics; logs go through Logstash to Elasticsearch. Exact exporter endpoints and ports are verified in the local proof.
6. W3C `traceparent` propagation over HTTP and Kafka headers must be verified in the local trace proof (ADR-0009/ADR-0018).

## OS/architecture and Docker image constraints

| Component | Candidate image/tag | Deployment notes |
|---|---|---|
| OTel Collector | `otel/opentelemetry-collector-contrib:0.167.0` (verify tag) | Linux container; OTLP 4317/4318; config mounted read-only |
| Prometheus | `prom/prometheus:v3.17.0` | Linux container; metrics port 9090; persistent volume optional in lab |
| Grafana | `grafana/grafana:13.4.0` | Linux container; port 3000; admin password from secret/env, never default in shared lab |
| Tempo | `grafana/tempo:3.1.2` | Linux container; OTLP receiver, local storage volume; verify ports/config |
| Elasticsearch | `docker.elastic.co/elasticsearch/elasticsearch:9.6.0` | Linux container; single-node dev mode, memory limit, vm.max_map_count requirement to verify |
| Kibana | `docker.elastic.co/kibana/kibana:9.6.0` | Linux container; connects to Elasticsearch; port 5601 |
| Logstash | `docker.elastic.co/logstash/logstash:9.6.0` | Linux container; pipeline config mounted read-only |

All images require a working Docker daemon. The local Docker Desktop is older than candidate pins and no Compose proof exists; no image pull has been performed. Pin tags/digests; never use `latest` in reproducible files.

## Licensing summary

| Component | License observed | Course note |
|---|---|---|
| OpenTelemetry Java agent/Collector | Apache-2.0 | Apache-2.0 repositories |
| Prometheus | Apache-2.0 | Metrics backend |
| Grafana | AGPL-3.0 (OSS) | Grafana core OSS moved to AGPLv3; Enterprise/commercial features are separate |
| Grafana Tempo | AGPL-3.0 | Traces backend OSS |
| Elasticsearch / Kibana / Logstash | Component/version-specific (GitHub license metadata NOASSERTION; Elastic FAQ documents AGPLv3 option for free portions of Elasticsearch/Kibana source, alongside Elastic License 2.0/SSPL) | Verify exact 9.6.0 licence before redistribution; Elastic Cloud/commercial features have separate terms |

## Operational constraints

1. ELK is an opt-in observability profile because Elasticsearch/Kibana memory usage is high; `observability-lite` (Tempo + Prometheus + Grafana without ELK) remains the low-memory option.
2. Local lab must bind ports to localhost; only synthetic data; no real PII/tokens/presigned URLs in logs/spans.
3. Verify redaction before Logstash/Elasticsearch indexing; Kibana access must be restricted.
4. No production observability backend is created; no Elastic Cloud/AWS CloudWatch/X-Ray/Tempo cloud resource in COMP-01.
5. Verify alerting only in later OBS-01 lab; no false claim of SLO achievement.
6. Retention must be explicit; Elasticsearch index lifecycle and Tempo/Prometheus retention configured in local lab.

## Verification plan (not yet run)

1. Unblock Docker/Compose proof; then pull/run pinned images locally (localhost only) and capture versions/digests.
2. Start OTel Collector with OTLP receivers; run a Spring Boot 4.2/Java 21 minimal app with agent 2.34.0; verify trace in Tempo and metrics in Prometheus and logs in Elasticsearch/Kibana.
3. Verify trace-to-log correlation via `traceId`; verify redaction negative test (no token/PII).
4. Verify Grafana queries Tempo + Prometheus; Kibana queries Elasticsearch; verify lifecycle/retention.
5. Verify memory footprint on lab machine; decide whether ELK remains in full local profile or optional only.
6. Promote rows from `CANDIDATE` only after actual command output is saved.

## Blockers

- No local OTel Collector, Prometheus, Grafana, Tempo, Elasticsearch, Kibana or Logstash installed; no image pull.
- Docker local stack is older than candidate pins and no Compose proof exists.
- No Java 21/Spring Boot 4.2 OTel agent/starter proof, no OTLP trace/metric/log correlation proof.
- Elastic 9.6.0 licensing and memory requirements need explicit verification; Grafana/Tempo AGPLv3 review for distribution.
- No Gradle 9.9.4/Maven 3.10.3 build proof; Java 21/Temurin proof pending.
- All prior blockers remain: Docker, Terraform/OpenTofu, CDK/Maven, AWS SDK/services, Kafka/Confluent/Flink, data/Testcontainers/MinIO/Keycloak, and lecture draft status.
