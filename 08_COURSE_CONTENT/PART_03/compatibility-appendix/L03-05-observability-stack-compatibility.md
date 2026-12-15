# L03-05 — OpenTelemetry, Prometheus, Grafana, Tempo and ELK Compatibility Check

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Course blueprint allocation: Part 03, lecture L03-05 of 18
- Prerequisites: L03-01 to L03-04 checkpoints passed
- Code implemented by this lecture: **NONE** — compatibility check only
- Source of truth: `03_COMPATIBILITY/RESEARCH_observability_stack.md`, `COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`

## Purpose

By the end of this lecture, a learner can explain the candidate versions for OpenTelemetry Java agent/BOM/Collector, Prometheus, Grafana, Tempo, Elasticsearch, Kibana and Logstash; why Java 21/Spring Boot 4.2 needs one instrumentation approach; which signal goes to which backend; what licensing and memory risks ELK/Grafana/Tempo carry; and why no observability container is started in COMP-01.

## Prerequisite check

1. L03-01 to L03-04 checkpoints passed.
2. Java 21 active and Docker CLI present (Docker proof still blocked).
3. Learner can open `03_COMPATIBILITY/RESEARCH_observability_stack.md` and `tools-versions.yaml`.
4. No running collector, Prometheus, Grafana, Tempo, Elasticsearch, Kibana or Logstash is required.

## Story

A building has a power meter, security cameras and a front-desk diary. The meter shows how much power is used, the camera shows the path a visitor took, and the diary records what was said. We are checking the equipment labels and plugs before switching anything on.

## Where the analogy is not exact

OpenTelemetry is instrumentation and a collector, not a single backend. Tempo stores traces, Prometheus stores metrics, Elasticsearch stores logs, and Grafana/Kibana are viewing tools. ELK is not the audit trail. The analogy helps remember the three signals; exact compatibility is in the official sources and matrix.

## Technical mapping

| Concept | Real component | Candidate |
|---|---|---|
| Traces + metrics + logs instrumentation | OpenTelemetry Java agent | `2.34.0` |
| OTel Java library versions | `opentelemetry-bom` | `1.69.0` |
| Alternative instrumentation | OTel Spring Boot starter | `2.34.0` |
| Telemetry collector | OTel Collector contrib | `0.167.0` |
| Metrics backend | Prometheus | `3.17.0` |
| Dashboards | Grafana | `13.4.0` |
| Traces backend | Grafana Tempo | `3.1.2` |
| Log store/search | Elasticsearch / Kibana / Logstash | `9.6.0` |
| Low-memory option | `observability-lite` profile | Tempo + Prometheus + Grafana without ELK |

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- **OTLP** — OpenTelemetry Protocol for exporting traces/metrics/logs.
- **Span / trace** — one timed step / the full path of a request across services.
- **Prometheus** — metrics scraping and query backend.
- **Grafana** — dashboard tool for metrics and traces.
- **Tempo** — Grafana trace storage backend.
- **ELK** — Elasticsearch, Logstash and Kibana for log ingestion/search.
- **AGPLv3** — strong copyleft licence; compliance review needed for distribution.
- **Redaction** — removing secrets/PII before export.

## Architecture explanation

The architecture uses OpenTelemetry for vendor-neutral instrumentation and OTLP export. A Java 21 service can use the OTel Java agent 2.34.0 or the OTel Spring Boot starter 2.34.0; choose one approach and prove no duplicate spans on Spring Boot 4.2.0. Libraries align through `opentelemetry-bom:1.69.0`. The OTel Collector contrib 0.167.0 receives OTLP and exports traces to Tempo 3.1.2, metrics to Prometheus 3.17.0, and logs through Logstash 9.6.0 to Elasticsearch 9.6.0, viewed in Kibana 9.6.0. Grafana 13.4.0 queries Prometheus and Tempo. ELK is an opt-in profile because memory use is high; `observability-lite` omits ELK on low-memory laptops. Licensing matters: OpenTelemetry and Prometheus are Apache-2.0; Grafana/Tempo OSS are AGPLv3; Elastic Stack 9.6.0 licensing is component/version-specific and must be verified before redistribution. No services or containers start in this lecture.

## Exact implementation steps

1. Confirm Java 21 and Docker CLI state:

   ```bash
   java -version
   docker --version
   ```

2. Open `03_COMPATIBILITY/RESEARCH_observability_stack.md` and read Java/Spring Boot, Docker image and licence constraints.
3. Locate the observability rows in the matrix:

   ```bash
   grep -nE "opentelemetry|prometheus|grafana|tempo|elasticsearch|kibana|logstash" 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
   ```

4. Read the `observability_stack` section in `tools-versions.yaml`.
5. Write the signal map in notes: **traces → Tempo; metrics → Prometheus; logs → Logstash → Elasticsearch → Kibana; dashboards → Grafana/Kibana**.
6. Write the instrumentation rule: **use agent OR starter, not both without proof; align with OTel BOM 1.69.0**.
7. Stop before starting Collector, Prometheus, Grafana, Tempo, ELK or any Docker Compose observability profile.

## Full code references

- `03_COMPATIBILITY/RESEARCH_observability_stack.md` (exists)
- `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv` (exists)
- `tools-versions.yaml` (exists)
- `03_COMPATIBILITY/evidence/env-observability-2026-12-15.txt` (exists)
- `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` (exists)
- Application code, collector config, dashboards and Compose files: `NOT CREATED`

## Updated new file tree and file structure

```text
03_COMPATIBILITY/
  RESEARCH_observability_stack.md
  COMPATIBILITY_MATRIX.csv
  evidence/env-observability-2026-12-15.txt
tools-versions.yaml
08_COURSE_CONTENT/PART_03/lectures/L03-05-observability-stack-compatibility.md
```

## Complete commands

```bash
java -version
docker --version
grep -nE "opentelemetry|prometheus|grafana|tempo|elasticsearch|kibana|logstash" 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
grep -n -A 95 "observability_stack:" tools-versions.yaml
cat 03_COMPATIBILITY/RESEARCH_observability_stack.md
```

## Spoken narration

In this lecture we check the observability equipment before starting any monitoring container. OpenTelemetry is our vendor-neutral instrumentation layer: Java agent or Spring Boot starter version 2.34.0, OTel BOM 1.69.0, and Collector 0.167.0. We export traces to Tempo 3.1.2, metrics to Prometheus 3.17.0, and logs through Logstash 9.6.0 into Elasticsearch 9.6.0 and Kibana 9.6.0, with Grafana 13.4.0 viewing traces and metrics. ELK is an opt-in profile because Elasticsearch memory use is high, and the lite profile skips ELK on small laptops. Licensing needs care: OpenTelemetry and Prometheus are Apache-2.0, Grafana and Tempo OSS are AGPLv3, and Elastic Stack licensing is component and version specific. Nothing starts yet; the Docker proof is still blocked.

## On-screen action

- Show OTel agent/BOM/Collector rows.
- Show the signal map: traces, metrics, logs and viewers.
- Show Grafana/Tempo AGPLv3 and Elastic licensing notes.
- Show the localhost/port and redaction rules.

## Terminal action

- Run `java -version` and `docker --version` only.
- Run grep on matrix/YAML.
- Do not run Docker Compose, `otelcol`, `prometheus`, `grafana`, `tempo`, `elasticsearch`, `kibana` or `logstash`.

## Code action

No application code, collector config, dashboard JSON, Logstash pipeline or Compose file is created. Those belong to later observability and implementation Parts after Docker and build proofs pass.

## Expected output

Java reports 21.x; Docker CLI reports local stack (older than candidate pins); matrix rows show OTel/Prometheus/Grafana/Tempo/Elastic components as `CANDIDATE`; YAML proof is `BLOCKED`.

## Pause / checkpoint

1. Which three signals do traces, metrics and logs represent?
2. Which backend receives traces, and which receives logs?
3. Why choose only one of OTel Java agent or Spring Boot starter initially?
4. Why is ELK an opt-in profile?
5. What are the licence differences among OpenTelemetry, Grafana/Tempo and Elastic Stack?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Duplicate spans in traces | Remove the extra instrumentation path; use either Java agent or starter, then re-test. |
| ELK containers consume too much memory | Use `observability-lite` without ELK for low-memory machines; document that ELK is not running. |
| Missing logs in Kibana | Verify Logstash pipeline, Elasticsearch index and traceId mapping; do not claim log search until verified. |
| Grafana cannot query Tempo/Prometheus | Verify datasource endpoints and localhost ports; record error evidence, do not fake screenshot. |
| Licence unclear for Elastic/Grafana | Verify official licence for exact 9.6.0 / 13.4.0 / 3.1.2 and AGPLv3 obligations before distribution. |
| Secret or token appears in logs/spans | Redaction failure: fix before export; never record or commit the sensitive sample. |

## Security and cost implications

- No observability container or cloud backend is started; no cloud cost is incurred.
- All local ports bind localhost; Grafana admin password and Elasticsearch security are configured from secrets/env, not defaults in shared labs.
- Redaction before export; no tokens, card data, PII or presigned URLs in logs/spans.
- ELK memory/disk cost is local; Elastic Cloud/AWS observability later requires budget approval.

## Test evidence

No executable proof was run. `E-COMP01-08` records only environment/release metadata. Proof remains `BLOCKED` until Docker/Compose proof, Java 21/Spring Boot 4.2 agent proof, trace/metric/log correlation, redaction test and ELK lifecycle/memory tests are executed and saved.

## Exercise

Write the signal flow from a Spring Boot request to Grafana/Kibana and state two licence risks.

## Answer key

A Spring Boot request creates spans/traces exported by OTel Collector to Tempo and viewed in Grafana; metrics go to Prometheus and Grafana; logs go through Logstash to Elasticsearch and Kibana. Licence risks: Grafana/Tempo OSS are AGPLv3; Elastic Stack 9.6.0 is component/version-specific and needs verification before redistribution.

## Transition

Later Part 03 units install and verify the Gradle wrapper, Terraform, Node.js, AWS CLI, Confluent CLI and the preflight script. Do not start observability containers until the Docker Compose proof and this family proof are approved.
