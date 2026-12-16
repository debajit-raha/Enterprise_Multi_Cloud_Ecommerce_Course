# 37 — Analytics Service Flink Projection Jobs Slice Full Reference

> **Reference order:** 37 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/37-ANALYTICS-SERVICE_FLINK_PROJECTION_JOBS_SLICE_FULL_REFERENCE.md`
> **Service/scope:** analytics-service Flink projection jobs + analytics read-model tables
> **Slice:** Implements Flink 2.3.1 DataStream projection jobs sales-daily-v1, order-rate-v1 and failure-signals-v1 consuming real Kafka 4.4.0 business topics with event-time tumbling windows/watermarks and idempotent PostgreSQL UPSERT writes; includes checkpointing, savepoint creation and savepoint restore test, plus cluster entry point.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `36` (see `SERVICE_REFERENCE_MAP.md`)
> **Successor in follow-up queue:** `38` (Reference **38** (`38-API_EVENT_CONTRACT_E2E_SMOKE_BLACKBOX_TEST_SUITE_FULL_REFERENCE.md`) — full real HTTP/event E2E black-box suite across all eight business services including live invoice→order internal call. Do not skip ahead; apply in strict order.)

## Start here — real-life analogy, why it matters, and numbered visual map (reference 37)

**Analogy in plain words:** Three cooks (Flink jobs) read order/payment/invoice slips from the kitchen pass (Kafka) and update three whiteboards (read-model tables). They use slip event time, not wall clock, and keep a checkpoint/savepoint recipe card so if kitchen closes they resume without double-writing (UPSERT).

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Kitchen pass slips | **KafkaSource for orders/payments/invoices topics** | Streams real business events into Flink jobs. | No streaming projections or fake SQL-only claims. |
| Slip event time + waiting window | **event-time watermarks + tumbling windows (1 day sales/failures, 1 min order rate)** | Groups events by when they happened, tolerating bounded lateness. | Wrong windows when events arrive late/out of order. |
| Recipe card / savepoint | **checkpoint/savepoint storage + Flink MiniCluster restore test** | Recovers in-flight window state after job cancel/restart. | Lost/double-counted windows after failure. |
| Whiteboard UPSERT | **ON CONFLICT UPSERT JDBC sink** | Deterministic overwrite keeps read models consistent across replay. | Duplicate rows or missing aggregates. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply analytics Flink dependencies/catalog, build jvmArgs, config/classes/sink/parser/window/job main/tests. | Builds three real Flink projection jobs and cluster entry point. | Build succeeds; Flink classes compile. |
| 2 | Run FlinkProjectionJobsIntegrationTests with real Kafka 4.4.0, PostgreSQL 18.7 and Flink 2.3.1 MiniCluster. | Proves event-time sales/order-rate/failure outputs, UPSERT, checkpoint creation and savepoint restore state. | 2 Flink tests PASSED. |
| 3 | Inspect DB rows for expected window totals in test output. | Confirms exact aggregates and no double-count. | sales USD count=2 gross=3500; failures PAYMENT=2; etc. |
| 4 | Do not claim cloud/managed Flink deployment; local lab only. | Keeps deploy boundary honest. | Standalone cluster/KDA not run; limitations documented. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/analytics-service && ./gradlew --no-daemon --console=plain --write-locks clean build
cd services/analytics-service && ./gradlew --no-daemon --console=plain test --tests "*FlinkProjectionJobsIntegrationTests"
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
    S1["1. Flink reads Kafka events, parses to ProjectionEvent POJO"]:::step
    S2["2. Assign event-time timestamps + watermarks"]:::data
    S3["3. Keyed tumbling window sums counts/amounts/reasons"]:::step
    S4["4. JDBC UPSERT writes read-model tables"]:::data
    S5["5. Checkpoint/savepoint restore test verifies in-flight window state"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** Flink 2.3.1 jobs (sales-daily-v1, order-rate-v1, failure-signals-v1), event-time windows/watermarks, checkpoint config with filesystem checkpoint/savepoint storage, idempotent JDBC UPSERT sink, KafkaSource 5.1.0-2.3, real Kafka/Postgres/Flink MiniCluster tests including savepoint restore.
- **OPTIONAL COMPARISON LAB:** Deploying to standalone Flink cluster or managed Flink/KDA is not performed; no cloud resources. invoice-backlog-v1 is not implemented (was conditional in roadmap); analytics.sales.aggregated.v1 emission to ecom.analytics.v1 is not added in this slice (read model writes are implemented).
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** Starting an embedded MiniCluster from the query service process; using filesystem checkpoints in production without durable object storage; running with starting-offsets=earliest in production; relying on this slice without DLQ side-output for malformed Kafka records (parser logs/skips malformed JSON).
- **Removed files:** None.

## Behavior and visual flow

The query API remains read-only. Jobs run as separate Flink deployments via `FlinkProjectionJobMain <job>` (or embedded MiniCluster in tests). Each job parses versioned JSON envelopes, assigns event-time timestamps from payload/occurredAt, applies bounded out-of-orderness watermarks, aggregates tumbling windows (1 day for sales/failures, 1 minute for order rate) and writes PostgreSQL with ON CONFLICT UPSERT so checkpoint/savepoint replay is idempotent.

```text
Kafka topics (orders/payments/invoices)
   -> KafkaSource (group analytics-projection-<job>)
   -> ProjectionEventParser (flat map to POJO)
   -> timestamps + watermarks (bounded out-of-orderness + idleness)
   -> filter eventKind -> keyBy -> tumbling event-time window -> ProcessWindowFunction
   -> JdbcReadModelSink (UPSERT sales_daily / order_rate / failure_signals)
Checkpoints: filesystem CHECKPOINTS_DIRECTORY, EXACTLY_ONCE, RETAIN_ON_CANCELLATION
Savepoint: triggerSavepoint(CANONICAL) -> cancel -> restore from savepoint
Kafka offsets: committedOffsets() default (configurable earliest/latest for tests)
```

## File tree (status-marked)

```text
04_APPLICATION/ecommerce-platform/
├── gradle/libs.versions.toml                         # UPDATED: Flink 2.3.1 / connector 5.1.0-2.3
└── services/analytics-service/
    ├── build.gradle                                  # UPDATED: Flink deps + -add-opens
    ├── gradle.lockfile                               # UPDATED: generated dependency lock state
    └── src/
        ├── main/resources/
        │   ├── application.yml                       # UPDATED: ecommerce.analytics.flink.*
        │   └── META-INF/additional-spring-configuration-metadata.json # UPDATED
        ├── main/java/com/example/ecommerce/analytics/
        │   ├── config/FlinkProjectionConfig.java     # NEW
        │   ├── config/FlinkProjectionProperties.java # NEW
        │   └── flink/
        │       ├── FailureSignalsProjectionJob.java  # NEW
        │       ├── FailureSignalsWindowFunction.java # NEW
        │       ├── FailureSignalRecord.java          # NEW
        │       ├── FlinkProjectionJobMain.java       # NEW
        │       ├── FlinkProjectionJobSupport.java    # NEW
        │       ├── JdbcReadModelSink.java            # NEW
        │       ├── OrderRateProjectionJob.java       # NEW
        │       ├── OrderRateRecord.java              # NEW
        │       ├── OrderRateWindowFunction.java      # NEW
        │       ├── ProjectionEvent.java              # NEW
        │       ├── ProjectionEventParser.java        # NEW
        │       ├── RowBinder.java                    # NEW
        │       ├── SalesDailyProjectionJob.java      # NEW
        │       ├── SalesDailyWindowFunction.java     # NEW
        │       └── SalesProjectionRecord.java        # NEW
        └── test/java/com/example/ecommerce/analytics/
            └── FlinkProjectionJobsIntegrationTests.java # NEW
```

## Complete file-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml` | UPDATED | Adds Flink 2.3.1, Kafka connector 5.1.0-2.3, connector-base and observability catalog entries (final shared catalog). |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/build.gradle` | UPDATED | Adds Flink runtime/client/Kafka connector dependencies, lockfile versioning and Java 21 --add-opens test args for Flink MiniCluster. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/application.yml` | UPDATED | Adds ecommerce.analytics.flink settings and observability management configuration (final shared service config). |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/META-INF/additional-spring-configuration-metadata.json` | UPDATED | Declares typed metadata for Flink projection properties so IDE/YAML diagnostics stay clean. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/config/FlinkProjectionConfig.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/config/FlinkProjectionProperties.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FailureSignalRecord.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FailureSignalsProjectionJob.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FailureSignalsWindowFunction.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FlinkProjectionJobMain.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FlinkProjectionJobSupport.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/JdbcReadModelSink.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/OrderRateProjectionJob.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/OrderRateRecord.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/OrderRateWindowFunction.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/ProjectionEvent.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/ProjectionEventParser.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/RowBinder.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/SalesDailyProjectionJob.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/SalesDailyWindowFunction.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/SalesProjectionRecord.java` | NEW | Flink projection job implementation/factory/window/sink/parser/config class. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/test/java/com/example/ecommerce/analytics/FlinkProjectionJobsIntegrationTests.java` | NEW | Real Kafka 4.4.0 + PostgreSQL 18.7 + Flink 2.3.1 MiniCluster integration tests: event-time windows/UPSERT, checkpoint, savepoint, restore in-flight window state. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/gradle.lockfile` | UPDATED | Gradle dependency lockfile generated with `--write-locks`; contains Flink 2.3.1 / connector 5.1.0-2.3 / connector-base 2.3.1 + observability dependency resolution final snapshot (full contents below). |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/settings-gradle.lockfile` | UNCHANGED/REFERENCE | Build-logic/plugin lock state; not modified by slice 37 (present in repo). |


## Complete file contents (copy-paste full files)

### File 1: `gradle/libs.versions.toml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Status: `UPDATED` — Adds Flink 2.3.1, Kafka connector 5.1.0-2.3, connector-base and observability catalog entries (final shared catalog).

````toml
[versions]
java = "21"
springBoot = "4.2.0"
checkstyle = "14.5.0"
jacoco = "0.8.16"
postgresql = "42.7.15"
flyway = "13.14.0"
testcontainers = "2.0.5"
awsSdk = "2.61.0"
kafka = "4.4.0"
flink = "2.3.1"
flinkKafkaConnector = "5.1.0-2.3"

[libraries]
spring-boot-dependencies = { module = "org.springframework.boot:spring-boot-dependencies", version.ref = "springBoot" }
spring-boot-starter-webmvc = { module = "org.springframework.boot:spring-boot-starter-webmvc" }
spring-boot-starter-actuator = { module = "org.springframework.boot:spring-boot-starter-actuator" }
spring-security-oauth2-resource-server = { module = "org.springframework.boot:spring-boot-starter-security-oauth2-resource-server" }
spring-boot-starter-test = { module = "org.springframework.boot:spring-boot-starter-test" }
micrometer-registry-prometheus = { module = "io.micrometer:micrometer-registry-prometheus" }
spring-boot-starter-opentelemetry = { module = "org.springframework.boot:spring-boot-starter-opentelemetry" }
spring-boot-starter-validation = { module = "org.springframework.boot:spring-boot-starter-validation" }
spring-boot-starter-jdbc = { module = "org.springframework.boot:spring-boot-starter-jdbc" }
spring-boot-starter-flyway = { module = "org.springframework.boot:spring-boot-starter-flyway" }
postgresql-jdbc = { module = "org.postgresql:postgresql", version.ref = "postgresql" }
flyway-core = { module = "org.flywaydb:flyway-core", version.ref = "flyway" }
flyway-database-postgresql = { module = "org.flywaydb:flyway-database-postgresql", version.ref = "flyway" }
testcontainers-bom = { module = "org.testcontainers:testcontainers-bom", version.ref = "testcontainers" }
testcontainers-core = { module = "org.testcontainers:testcontainers" }
testcontainers-postgresql = { module = "org.testcontainers:testcontainers-postgresql" }
aws-sdk-bom = { module = "software.amazon.awssdk:bom", version.ref = "awsSdk" }
aws-sdk-s3 = { module = "software.amazon.awssdk:s3" }
aws-sdk-dynamodb = { module = "software.amazon.awssdk:dynamodb" }
kafka-clients = { module = "org.apache.kafka:kafka-clients", version.ref = "kafka" }
flink-streaming-java = { module = "org.apache.flink:flink-streaming-java", version.ref = "flink" }
flink-clients = { module = "org.apache.flink:flink-clients", version.ref = "flink" }
flink-runtime = { module = "org.apache.flink:flink-runtime", version.ref = "flink" }
flink-connector-kafka = { module = "org.apache.flink:flink-connector-kafka", version.ref = "flinkKafkaConnector" }
flink-connector-base = { module = "org.apache.flink:flink-connector-base", version.ref = "flink" }

[plugins]
springBoot = { id = "org.springframework.boot", version.ref = "springBoot" }
````

### File 2: `services/analytics-service/build.gradle`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/build.gradle`

Status: `UPDATED` — Adds Flink runtime/client/Kafka connector dependencies, lockfile versioning and Java 21 --add-opens test args for Flink MiniCluster.

````groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Analytics bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation libs.spring.security.oauth2.resource.server
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql
    implementation libs.flink.streaming.java
    implementation libs.flink.clients
    implementation libs.flink.runtime
    implementation libs.flink.connector.kafka
    implementation libs.flink.connector.base
    implementation libs.kafka.clients

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.postgresql
}

tasks.named('test') {
    jvmArgs(
            '--add-opens=java.base/java.lang=ALL-UNNAMED',
            '--add-opens=java.base/java.lang.invoke=ALL-UNNAMED',
            '--add-opens=java.base/java.lang.reflect=ALL-UNNAMED',
            '--add-opens=java.base/java.util=ALL-UNNAMED',
            '--add-opens=java.base/java.util.concurrent=ALL-UNNAMED',
            '--add-opens=java.base/java.io=ALL-UNNAMED',
            '--add-opens=java.base/java.nio=ALL-UNNAMED',
            '--add-opens=java.base/sun.nio.ch=ALL-UNNAMED',
            '--add-opens=java.base/java.net=ALL-UNNAMED')
}
````

### File 3: `services/analytics-service/src/main/resources/application.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/application.yml`

Status: `UPDATED` — Adds ecommerce.analytics.flink settings and observability management configuration (final shared service config).

````yaml
spring:
  application:
    name: analytics-service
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
  datasource:
    url: ${DB_URL:jdbc:postgresql://localhost:5432/analytics}
    username: ${DB_USERNAME:analytics}
    password: ${DB_PASSWORD:analytics}
    hikari:
      maximum-pool-size: 10
      connection-timeout: 3000
  flyway:
    enabled: true
    locations: classpath:db/migration
    baseline-on-migrate: false

server:
  port: 8080
  shutdown: graceful

management:
  endpoints:
    web:
      exposure:
        include: health,info,prometheus
  metrics:
    tags:
      service: ${spring.application.name}
    distribution:
      percentiles-histogram:
        http.server.requests: true
  tracing:
    sampling:
      probability: ${TRACING_SAMPLING_PROBABILITY:1.0}
  otlp:
    tracing:
      endpoint: ${OTEL_EXPORTER_OTLP_TRACES_ENDPOINT:http://127.0.0.1:4318/v1/traces}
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
    name: analytics-service
    description: Analytics bounded context read-only query service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/analytics-proof}
    audience: ${OAUTH_AUDIENCE:analytics-service}
  analytics:
    flink:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      orders-topic: ${ORDERS_TOPIC:ecom.orders.v1}
      payments-topic: ${PAYMENTS_TOPIC:ecom.payments.v1}
      invoices-topic: ${INVOICES_TOPIC:ecom.invoices.v1}
      group-prefix: ${FLINK_GROUP_PREFIX:analytics-projection}
      checkpoint-interval-ms: ${FLINK_CHECKPOINT_INTERVAL_MS:30000}
      checkpoint-timeout-ms: ${FLINK_CHECKPOINT_TIMEOUT_MS:120000}
      out-of-order-seconds: ${FLINK_OUT_OF_ORDER_SECONDS:5}
      idle-seconds: ${FLINK_IDLE_SECONDS:30}
      parallelism: ${FLINK_PARALLELISM:1}
      starting-offsets: ${FLINK_STARTING_OFFSETS:committed}
````

### File 4: `services/analytics-service/src/main/resources/META-INF/additional-spring-configuration-metadata.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/META-INF/additional-spring-configuration-metadata.json`

Status: `UPDATED` — Declares typed metadata for Flink projection properties so IDE/YAML diagnostics stay clean.

````json
{
  "properties": [
    {
      "name": "ecommerce.security.issuer-uri",
      "type": "java.lang.String"
    },
    {
      "name": "ecommerce.security.audience",
      "type": "java.lang.String"
    },
    {
      "name": "ecommerce.analytics.flink.bootstrap-servers",
      "type": "java.lang.String"
    },
    {
      "name": "ecommerce.analytics.flink.orders-topic",
      "type": "java.lang.String"
    },
    {
      "name": "ecommerce.analytics.flink.payments-topic",
      "type": "java.lang.String"
    },
    {
      "name": "ecommerce.analytics.flink.invoices-topic",
      "type": "java.lang.String"
    },
    {
      "name": "ecommerce.analytics.flink.group-prefix",
      "type": "java.lang.String"
    },
    {
      "name": "ecommerce.analytics.flink.checkpoint-interval-ms",
      "type": "java.lang.Long"
    },
    {
      "name": "ecommerce.analytics.flink.checkpoint-timeout-ms",
      "type": "java.lang.Long"
    },
    {
      "name": "ecommerce.analytics.flink.out-of-order-seconds",
      "type": "java.lang.Long"
    },
    {
      "name": "ecommerce.analytics.flink.idle-seconds",
      "type": "java.lang.Long"
    },
    {
      "name": "ecommerce.analytics.flink.parallelism",
      "type": "java.lang.Integer"
    },
    {
      "name": "ecommerce.analytics.flink.starting-offsets",
      "type": "java.lang.String"
    }
  ]
}
````

### File 5: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/config/FlinkProjectionConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/config/FlinkProjectionConfig.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties(FlinkProjectionProperties.class)
public class FlinkProjectionConfig {
}
````

### File 6: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/config/FlinkProjectionProperties.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/config/FlinkProjectionProperties.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.analytics.flink")
public class FlinkProjectionProperties {
    private String bootstrapServers = "127.0.0.1:19092";
    private String ordersTopic = "ecom.orders.v1";
    private String paymentsTopic = "ecom.payments.v1";
    private String invoicesTopic = "ecom.invoices.v1";
    private String groupPrefix = "analytics-projection";
    private long checkpointIntervalMs = 30000L;
    private long checkpointTimeoutMs = 120000L;
    private long outOfOrderSeconds = 5L;
    private long idleSeconds = 30L;
    private int parallelism = 1;
    private String startingOffsets = "committed";

    public String getBootstrapServers() { return bootstrapServers; }
    public void setBootstrapServers(String bootstrapServers) { this.bootstrapServers = bootstrapServers; }
    public String getOrdersTopic() { return ordersTopic; }
    public void setOrdersTopic(String ordersTopic) { this.ordersTopic = ordersTopic; }
    public String getPaymentsTopic() { return paymentsTopic; }
    public void setPaymentsTopic(String paymentsTopic) { this.paymentsTopic = paymentsTopic; }
    public String getInvoicesTopic() { return invoicesTopic; }
    public void setInvoicesTopic(String invoicesTopic) { this.invoicesTopic = invoicesTopic; }
    public String getGroupPrefix() { return groupPrefix; }
    public void setGroupPrefix(String groupPrefix) { this.groupPrefix = groupPrefix; }
    public long getCheckpointIntervalMs() { return checkpointIntervalMs; }
    public void setCheckpointIntervalMs(long checkpointIntervalMs) { this.checkpointIntervalMs = checkpointIntervalMs; }
    public long getCheckpointTimeoutMs() { return checkpointTimeoutMs; }
    public void setCheckpointTimeoutMs(long checkpointTimeoutMs) { this.checkpointTimeoutMs = checkpointTimeoutMs; }
    public long getOutOfOrderSeconds() { return outOfOrderSeconds; }
    public void setOutOfOrderSeconds(long outOfOrderSeconds) { this.outOfOrderSeconds = outOfOrderSeconds; }
    public long getIdleSeconds() { return idleSeconds; }
    public void setIdleSeconds(long idleSeconds) { this.idleSeconds = idleSeconds; }
    public int getParallelism() { return parallelism; }
    public void setParallelism(int parallelism) { this.parallelism = parallelism; }
    public String getStartingOffsets() { return startingOffsets; }
    public void setStartingOffsets(String startingOffsets) { this.startingOffsets = startingOffsets; }
}
````

### File 7: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FailureSignalRecord.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FailureSignalRecord.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

public class FailureSignalRecord {
    public String day;
    public String source;
    public String reasonCode;
    public long failureCount;

    public FailureSignalRecord() {
    }

    public FailureSignalRecord(String day, String source, String reasonCode, long failureCount) {
        this.day = day;
        this.source = source;
        this.reasonCode = reasonCode;
        this.failureCount = failureCount;
    }
}
````

### File 8: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FailureSignalsProjectionJob.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FailureSignalsProjectionJob.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

import com.example.ecommerce.analytics.config.FlinkProjectionProperties;
import org.apache.flink.streaming.api.datastream.DataStream;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;
import org.apache.flink.streaming.api.windowing.assigners.TumblingEventTimeWindows;

import java.time.Duration;
import java.util.List;

public final class FailureSignalsProjectionJob {
    public static final String JOB_NAME = "failure-signals-v1";

    private FailureSignalsProjectionJob() {
    }

    public static void attach(
            StreamExecutionEnvironment env,
            FlinkProjectionProperties props,
            String jdbcUrl,
            String jdbcUsername,
            String jdbcPassword) {
        FlinkProjectionJobSupport.configureStreaming(env, props);
        DataStream<ProjectionEvent> events = FlinkProjectionJobSupport.eventStream(
                env, props, JOB_NAME,
                List.of(props.getOrdersTopic(), props.getPaymentsTopic(), props.getInvoicesTopic()));
        events
                .filter(event -> "FAILURE".equals(event.eventKind))
                .name(JOB_NAME + "-filter")
                .uid(JOB_NAME + "-filter")
                .keyBy(event -> event.source + ":" + event.reasonCode)
                .window(TumblingEventTimeWindows.of(Duration.ofDays(1)))
                .process(new FailureSignalsWindowFunction())
                .name(JOB_NAME + "-window")
                .uid(JOB_NAME + "-window")
                .sinkTo(JdbcReadModelSink.failureSignals(jdbcUrl, jdbcUsername, jdbcPassword))
                .name(JOB_NAME + "-jdbc-upsert")
                .uid(JOB_NAME + "-jdbc-upsert");
    }
}
````

### File 9: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FailureSignalsWindowFunction.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FailureSignalsWindowFunction.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

import org.apache.flink.streaming.api.functions.windowing.ProcessWindowFunction;
import org.apache.flink.streaming.api.windowing.windows.TimeWindow;
import org.apache.flink.util.Collector;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;

public class FailureSignalsWindowFunction
        extends ProcessWindowFunction<ProjectionEvent, FailureSignalRecord, String, TimeWindow> {
    private static final long serialVersionUID = 1L;

    @Override
    public void process(
            String key,
            Context context,
            Iterable<ProjectionEvent> elements,
            Collector<FailureSignalRecord> out) {
        long count = 0L;
        String source = null;
        String reasonCode = null;
        for (ProjectionEvent event : elements) {
            count++;
            source = event.source;
            reasonCode = event.reasonCode;
        }
        if (source == null || reasonCode == null) {
            return;
        }
        LocalDate day = LocalDate.ofInstant(
                Instant.ofEpochMilli(context.window().getStart()), ZoneOffset.UTC);
        out.collect(new FailureSignalRecord(day.toString(), source, reasonCode, count));
    }
}
````

### File 10: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FlinkProjectionJobMain.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FlinkProjectionJobMain.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

import com.example.ecommerce.analytics.config.FlinkProjectionProperties;
import org.apache.flink.configuration.Configuration;
import org.apache.flink.configuration.CheckpointingOptions;
import org.apache.flink.configuration.ExternalizedCheckpointRetention;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;

/**
 * Cluster entry point for submitting one projection job via Flink CLI, for
 * example: flink run -c com.example.ecommerce.analytics.flink.FlinkProjectionJobMain
 * analytics-service.jar sales-daily-v1
 * Environment variables: DB_URL, DB_USERNAME, DB_PASSWORD,
 * KAFKA_BOOTSTRAP_SERVERS, CHECKPOINT_DIRECTORY, SAVEPOINT_DIRECTORY.
 */
public final class FlinkProjectionJobMain {
    private static StreamExecutionEnvironment runningEnvironment;

    private FlinkProjectionJobMain() {
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            throw new IllegalArgumentException(
                    "Usage: FlinkProjectionJobMain <sales-daily-v1|order-rate-v1|failure-signals-v1>");
        }
        String jobName = args[0];
        if (!SalesDailyProjectionJob.JOB_NAME.equals(jobName)
                && !OrderRateProjectionJob.JOB_NAME.equals(jobName)
                && !FailureSignalsProjectionJob.JOB_NAME.equals(jobName)) {
            throw new IllegalArgumentException("Unknown Flink projection job: " + jobName);
        }
        FlinkProjectionProperties props = new FlinkProjectionProperties();
        props.setBootstrapServers(env("KAFKA_BOOTSTRAP_SERVERS", props.getBootstrapServers()));
        props.setOrdersTopic(env("ORDERS_TOPIC", props.getOrdersTopic()));
        props.setPaymentsTopic(env("PAYMENTS_TOPIC", props.getPaymentsTopic()));
        props.setInvoicesTopic(env("INVOICES_TOPIC", props.getInvoicesTopic()));
        props.setGroupPrefix(env("FLINK_GROUP_PREFIX", props.getGroupPrefix()));
        props.setParallelism(Integer.parseInt(env("FLINK_PARALLELISM", "1")));
        props.setStartingOffsets(env("FLINK_STARTING_OFFSETS", props.getStartingOffsets()));

        Configuration configuration = new Configuration();
        configuration.set(CheckpointingOptions.CHECKPOINT_STORAGE, "filesystem");
        configuration.set(CheckpointingOptions.CHECKPOINTS_DIRECTORY,
                env("CHECKPOINT_DIRECTORY", "file:///tmp/ecommerce-flink-checkpoints"));
        configuration.set(CheckpointingOptions.SAVEPOINT_DIRECTORY,
                env("SAVEPOINT_DIRECTORY", "file:///tmp/ecommerce-flink-savepoints"));
        configuration.set(CheckpointingOptions.EXTERNALIZED_CHECKPOINT_RETENTION,
                ExternalizedCheckpointRetention.RETAIN_ON_CANCELLATION);

        String jdbcUrl = env("DB_URL", "jdbc:postgresql://localhost:5432/analytics");
        String jdbcUser = env("DB_USERNAME", "analytics");
        String jdbcPassword = env("DB_PASSWORD", "analytics");
        runningEnvironment = StreamExecutionEnvironment.getExecutionEnvironment(configuration);
        if (SalesDailyProjectionJob.JOB_NAME.equals(jobName)) {
            SalesDailyProjectionJob.attach(runningEnvironment, props, jdbcUrl, jdbcUser, jdbcPassword);
        } else if (OrderRateProjectionJob.JOB_NAME.equals(jobName)) {
            OrderRateProjectionJob.attach(runningEnvironment, props, jdbcUrl, jdbcUser, jdbcPassword);
        } else {
            FailureSignalsProjectionJob.attach(runningEnvironment, props, jdbcUrl, jdbcUser, jdbcPassword);
        }
        runningEnvironment.execute(jobName);
    }

    private static String env(String name, String defaultValue) {
        String value = System.getenv(name);
        return value == null || value.isBlank() ? defaultValue : value;
    }
}
````

### File 11: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FlinkProjectionJobSupport.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/FlinkProjectionJobSupport.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

import com.example.ecommerce.analytics.config.FlinkProjectionProperties;
import org.apache.flink.api.common.eventtime.WatermarkStrategy;
import org.apache.flink.api.common.serialization.SimpleStringSchema;
import org.apache.flink.api.common.typeinfo.TypeInformation;
import org.apache.flink.configuration.ExternalizedCheckpointRetention;
import org.apache.flink.connector.kafka.source.KafkaSource;
import org.apache.flink.connector.kafka.source.enumerator.initializer.OffsetsInitializer;
import org.apache.flink.core.execution.CheckpointingMode;
import org.apache.flink.streaming.api.datastream.DataStream;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;

import java.time.Duration;
import java.util.List;

final class FlinkProjectionJobSupport {
    private FlinkProjectionJobSupport() {
    }

    static void configureStreaming(StreamExecutionEnvironment env, FlinkProjectionProperties props) {
        env.getConfig().setParallelism(props.getParallelism());
        env.getCheckpointConfig().setCheckpointingConsistencyMode(CheckpointingMode.EXACTLY_ONCE);
        env.getCheckpointConfig().setCheckpointInterval(props.getCheckpointIntervalMs());
        env.getCheckpointConfig().setCheckpointTimeout(props.getCheckpointTimeoutMs());
        env.getCheckpointConfig().setMinPauseBetweenCheckpoints(100L);
        env.getCheckpointConfig().setMaxConcurrentCheckpoints(1);
        env.getCheckpointConfig().setTolerableCheckpointFailureNumber(3);
        env.getCheckpointConfig().setExternalizedCheckpointRetention(
                ExternalizedCheckpointRetention.RETAIN_ON_CANCELLATION);
    }

    private static OffsetsInitializer offsetsInitializer(String mode) {
        return switch (mode == null ? "committed" : mode.trim().toLowerCase(java.util.Locale.ROOT)) {
            case "earliest" -> OffsetsInitializer.earliest();
            case "latest" -> OffsetsInitializer.latest();
            case "committed" -> OffsetsInitializer.committedOffsets();
            default -> throw new IllegalArgumentException(
                    "Unsupported Flink starting-offsets mode: " + mode);
        };
    }

    static DataStream<ProjectionEvent> eventStream(
            StreamExecutionEnvironment env,
            FlinkProjectionProperties props,
            String jobName,
            List<String> topics) {
        KafkaSource<String> source = KafkaSource.<String>builder()
                .setBootstrapServers(props.getBootstrapServers())
                .setTopics(topics)
                .setGroupId(props.getGroupPrefix() + "-" + jobName)
                .setStartingOffsets(offsetsInitializer(props.getStartingOffsets()))
                .setValueOnlyDeserializer(new SimpleStringSchema())
                .build();
        DataStream<ProjectionEvent> events = env
                .fromSource(source, WatermarkStrategy.noWatermarks(),
                        jobName + "-source", TypeInformation.of(String.class))
                .flatMap(new ProjectionEventParser())
                .name(jobName + "-parse")
                .uid(jobName + "-parse");
        return events.assignTimestampsAndWatermarks(
                WatermarkStrategy.<ProjectionEvent>forBoundedOutOfOrderness(
                                Duration.ofSeconds(props.getOutOfOrderSeconds()))
                        .withTimestampAssigner((event, previous) -> event.occurredAtMillis)
                        .withIdleness(Duration.ofSeconds(props.getIdleSeconds())));
    }
}
````

### File 12: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/JdbcReadModelSink.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/JdbcReadModelSink.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

import org.apache.flink.api.connector.sink2.Sink;
import org.apache.flink.api.connector.sink2.SinkWriter;
import org.apache.flink.api.connector.sink2.WriterInitContext;

import java.io.IOException;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.time.Instant;
import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;

/**
 * Small JDBC sink using idempotent UPSERT statements. Window results may be
 * re-emitted after recovery; deterministic overwrite keeps read models
 * consistent without requiring Flink's JDBC connector or XA transactions.
 */
public final class JdbcReadModelSink<T> implements Sink<T> {
    private static final long serialVersionUID = 1L;

    private final String jdbcUrl;
    private final String username;
    private final String password;
    private final String sql;
    private final RowBinder<T> binder;

    private JdbcReadModelSink(
            String jdbcUrl, String username, String password, String sql, RowBinder<T> binder) {
        this.jdbcUrl = jdbcUrl;
        this.username = username;
        this.password = password;
        this.sql = sql;
        this.binder = binder;
    }

    public static JdbcReadModelSink<SalesProjectionRecord> salesDaily(
            String jdbcUrl, String username, String password) {
        String sql = """
                INSERT INTO sales_daily (day, currency, order_count, gross_minor, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT (day, currency) DO UPDATE SET
                    order_count = EXCLUDED.order_count,
                    gross_minor = EXCLUDED.gross_minor,
                    updated_at = EXCLUDED.updated_at
                """;
        return new JdbcReadModelSink<>(jdbcUrl, username, password, sql, (statement, record) -> {
            statement.setObject(1, LocalDate.parse(record.day));
            statement.setString(2, record.currency);
            statement.setLong(3, record.orderCount);
            statement.setLong(4, record.grossMinor);
            statement.setTimestamp(5, Timestamp.from(Instant.now()));
        });
    }

    public static JdbcReadModelSink<OrderRateRecord> orderRate(
            String jdbcUrl, String username, String password) {
        String sql = """
                INSERT INTO order_rate (minute, order_count, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT (minute) DO UPDATE SET
                    order_count = EXCLUDED.order_count,
                    updated_at = EXCLUDED.updated_at
                """;
        return new JdbcReadModelSink<>(jdbcUrl, username, password, sql, (statement, record) -> {
            statement.setObject(1, OffsetDateTime.ofInstant(
                    Instant.parse(record.minute), ZoneOffset.UTC));
            statement.setLong(2, record.orderCount);
            statement.setTimestamp(3, Timestamp.from(Instant.now()));
        });
    }

    public static JdbcReadModelSink<FailureSignalRecord> failureSignals(
            String jdbcUrl, String username, String password) {
        String sql = """
                INSERT INTO failure_signals (day, source, reason_code, failure_count, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT (day, source, reason_code) DO UPDATE SET
                    failure_count = EXCLUDED.failure_count,
                    updated_at = EXCLUDED.updated_at
                """;
        return new JdbcReadModelSink<>(jdbcUrl, username, password, sql, (statement, record) -> {
            statement.setObject(1, LocalDate.parse(record.day));
            statement.setString(2, record.source);
            statement.setString(3, record.reasonCode);
            statement.setLong(4, record.failureCount);
            statement.setTimestamp(5, Timestamp.from(Instant.now()));
        });
    }

    @Override
    public SinkWriter<T> createWriter(WriterInitContext context) throws IOException {
        return new JdbcSinkWriter<>(jdbcUrl, username, password, sql, binder);
    }

    private static final class JdbcSinkWriter<T> implements SinkWriter<T> {
        private final String sql;
        private final RowBinder<T> binder;
        private final Connection connection;
        private final PreparedStatement statement;

        private JdbcSinkWriter(
                String jdbcUrl, String username, String password, String sql, RowBinder<T> binder)
                throws IOException {
            this.sql = sql;
            this.binder = binder;
            try {
                this.connection = DriverManager.getConnection(jdbcUrl, username, password);
                this.connection.setAutoCommit(false);
                this.statement = connection.prepareStatement(sql);
            } catch (SQLException ex) {
                throw new IOException("Failed to open analytics read-model JDBC sink", ex);
            }
        }

        @Override
        public void write(T element, Context context) throws IOException {
            try {
                binder.bind(statement, element);
                statement.executeUpdate();
            } catch (SQLException ex) {
                throw new IOException("Failed to upsert analytics read-model row with SQL " + sql, ex);
            }
        }

        @Override
        public void flush(boolean endOfInput) throws IOException {
            try {
                connection.commit();
            } catch (SQLException ex) {
                throw new IOException("Failed to commit analytics read-model sink", ex);
            }
        }

        @Override
        public void close() throws IOException {
            try {
                statement.close();
                connection.close();
            } catch (SQLException ex) {
                throw new IOException("Failed to close analytics read-model sink", ex);
            }
        }
    }
}
````

### File 13: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/OrderRateProjectionJob.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/OrderRateProjectionJob.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

import com.example.ecommerce.analytics.config.FlinkProjectionProperties;
import org.apache.flink.streaming.api.datastream.DataStream;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;
import org.apache.flink.streaming.api.windowing.assigners.TumblingEventTimeWindows;

import java.time.Duration;
import java.util.List;

public final class OrderRateProjectionJob {
    public static final String JOB_NAME = "order-rate-v1";

    private OrderRateProjectionJob() {
    }

    public static void attach(
            StreamExecutionEnvironment env,
            FlinkProjectionProperties props,
            String jdbcUrl,
            String jdbcUsername,
            String jdbcPassword) {
        FlinkProjectionJobSupport.configureStreaming(env, props);
        DataStream<ProjectionEvent> events = FlinkProjectionJobSupport.eventStream(
                env, props, JOB_NAME, List.of(props.getOrdersTopic()));
        events
                .filter(event -> "ORDER_PLACED".equals(event.eventKind))
                .name(JOB_NAME + "-filter")
                .uid(JOB_NAME + "-filter")
                .keyBy(event -> event.currency)
                .window(TumblingEventTimeWindows.of(Duration.ofMinutes(1)))
                .process(new OrderRateWindowFunction())
                .name(JOB_NAME + "-window")
                .uid(JOB_NAME + "-window")
                .sinkTo(JdbcReadModelSink.orderRate(jdbcUrl, jdbcUsername, jdbcPassword))
                .name(JOB_NAME + "-jdbc-upsert")
                .uid(JOB_NAME + "-jdbc-upsert");
    }
}
````

### File 14: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/OrderRateRecord.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/OrderRateRecord.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

public class OrderRateRecord {
    public String minute;
    public long orderCount;

    public OrderRateRecord() {
    }

    public OrderRateRecord(String minute, long orderCount) {
        this.minute = minute;
        this.orderCount = orderCount;
    }
}
````

### File 15: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/OrderRateWindowFunction.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/OrderRateWindowFunction.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

import org.apache.flink.streaming.api.functions.windowing.ProcessWindowFunction;
import org.apache.flink.streaming.api.windowing.windows.TimeWindow;
import org.apache.flink.util.Collector;

import java.time.Instant;

public class OrderRateWindowFunction
        extends ProcessWindowFunction<ProjectionEvent, OrderRateRecord, String, TimeWindow> {
    private static final long serialVersionUID = 1L;

    @Override
    public void process(
            String key,
            Context context,
            Iterable<ProjectionEvent> elements,
            Collector<OrderRateRecord> out) {
        long count = 0L;
        for (ProjectionEvent event : elements) {
            if (event != null) {
                count++;
            }
        }
        String minute = Instant.ofEpochMilli(context.window().getStart()).toString();
        out.collect(new OrderRateRecord(minute, count));
    }
}
````

### File 16: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/ProjectionEvent.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/ProjectionEvent.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

/**
 * Flink POJO carrying the minimal fields needed by analytics projection jobs.
 * Keeping a flat POJO avoids Kryo serialization of arbitrary JSON trees inside
 * window state.
 */
public class ProjectionEvent {
    public String eventKind;
    public long occurredAtMillis;
    public String currency;
    public long amountMinor;
    public String source;
    public String reasonCode;

    public ProjectionEvent() {
    }

    public ProjectionEvent(
            String eventKind,
            long occurredAtMillis,
            String currency,
            long amountMinor,
            String source,
            String reasonCode) {
        this.eventKind = eventKind;
        this.occurredAtMillis = occurredAtMillis;
        this.currency = currency;
        this.amountMinor = amountMinor;
        this.source = source;
        this.reasonCode = reasonCode;
    }
}
````

### File 17: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/ProjectionEventParser.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/ProjectionEventParser.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

import org.apache.flink.api.common.functions.FlatMapFunction;
import org.apache.flink.util.Collector;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.time.Instant;

/**
 * Parses versioned event envelopes into ProjectionEvent POJOs. Unsupported
 * event types are ignored; malformed JSON is ignored so one poison record
 * cannot stop a partition. Production deployments should add a DLQ side
 * output (documented as a limitation of this slice).
 */
public class ProjectionEventParser implements FlatMapFunction<String, ProjectionEvent> {
    private static final Logger log = LoggerFactory.getLogger(ProjectionEventParser.class);
    private static final long serialVersionUID = 1L;
    private transient ObjectMapper mapper;

    @Override
    public void flatMap(String value, Collector<ProjectionEvent> out) {
        JsonNode root;
        try {
            root = mapper().readTree(value);
        } catch (RuntimeException ex) {
            log.debug("Skipping malformed analytics event JSON: {}", ex.getClass().getSimpleName());
            return;
        }
        if (root == null || !root.isObject()) {
            return;
        }
        String eventType = text(root, "eventType");
        JsonNode payload = root.get("payload");
        if (eventType == null || payload == null || !payload.isObject()) {
            return;
        }
        long occurredAtMillis;
        switch (eventType) {
            case "orders.order.placed.v1" -> {
                occurredAtMillis = parseMillis(firstText(payload, "placedAt", root, "occurredAt"));
                if (occurredAtMillis <= 0) {
                    return;
                }
                String currency = text(payload, "currency");
                if (currency == null && payload.get("total") != null) {
                    currency = text(payload.get("total"), "currency");
                }
                long amountMinor = longValue(payload.get("total"), "amountMinor");
                if (currency == null || amountMinor < 0) {
                    return;
                }
                out.collect(new ProjectionEvent(
                        "ORDER_PLACED", occurredAtMillis, currency, amountMinor, null, null));
            }
            case "payments.payment.failed.v1" -> {
                occurredAtMillis = parseMillis(firstText(payload, "failedAt", root, "occurredAt"));
                if (occurredAtMillis <= 0) {
                    return;
                }
                String reason = text(payload, "reasonCode");
                out.collect(new ProjectionEvent(
                        "FAILURE", occurredAtMillis, null, 0L, "PAYMENT",
                        reason == null || reason.isBlank() ? "UNKNOWN" : reason));
            }
            case "invoices.invoice.failed.v1" -> {
                occurredAtMillis = parseMillis(firstText(payload, "failedAt", root, "occurredAt"));
                if (occurredAtMillis <= 0) {
                    return;
                }
                String reason = text(payload, "reasonCode");
                out.collect(new ProjectionEvent(
                        "FAILURE", occurredAtMillis, null, 0L, "INVOICE",
                        reason == null || reason.isBlank() ? "UNKNOWN" : reason));
            }
            case "orders.order.failed.v1" -> {
                String failedStep = text(payload, "failedStep");
                if (failedStep == null || !failedStep.startsWith("INVENTORY")) {
                    return;
                }
                occurredAtMillis = parseMillis(firstText(payload, "failedAt", root, "occurredAt"));
                if (occurredAtMillis <= 0) {
                    return;
                }
                String reason = text(payload, "reasonCode");
                out.collect(new ProjectionEvent(
                        "FAILURE", occurredAtMillis, null, 0L, "INVENTORY",
                        reason == null || reason.isBlank() ? "UNKNOWN" : reason));
            }
            default -> {
                // Unsupported event types are not part of analytics projections.
            }
        }
    }

    private ObjectMapper mapper() {
        if (mapper == null) {
            mapper = new ObjectMapper();
        }
        return mapper;
    }

    private static String firstText(JsonNode payload, String payloadField, JsonNode root, String rootField) {
        String value = text(payload, payloadField);
        return value != null ? value : text(root, rootField);
    }

    private static String text(JsonNode node, String field) {
        if (node == null) {
            return null;
        }
        JsonNode child = node.get(field);
        if (child == null || child.isNull() || !child.isString()) {
            return null;
        }
        return child.asString();
    }

    private static long longValue(JsonNode node, String field) {
        if (node == null) {
            return -1L;
        }
        JsonNode child = node.get(field);
        if (child == null || !child.isNumber()) {
            return -1L;
        }
        return child.asLong();
    }

    private static long parseMillis(String value) {
        if (value == null || value.isBlank()) {
            return -1L;
        }
        try {
            return Instant.parse(value.trim()).toEpochMilli();
        } catch (RuntimeException ex) {
            log.debug("Skipping event with invalid ISO timestamp: {}", ex.getClass().getSimpleName());
            return -1L;
        }
    }
}
````

### File 18: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/RowBinder.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/RowBinder.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

import java.io.Serializable;
import java.sql.PreparedStatement;
import java.sql.SQLException;

@FunctionalInterface
public interface RowBinder<T> extends Serializable {
    void bind(PreparedStatement statement, T record) throws SQLException;
}
````

### File 19: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/SalesDailyProjectionJob.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/SalesDailyProjectionJob.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

import com.example.ecommerce.analytics.config.FlinkProjectionProperties;
import org.apache.flink.streaming.api.datastream.DataStream;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;
import org.apache.flink.streaming.api.windowing.assigners.TumblingEventTimeWindows;

import java.time.Duration;
import java.util.List;

public final class SalesDailyProjectionJob {
    public static final String JOB_NAME = "sales-daily-v1";

    private SalesDailyProjectionJob() {
    }

    public static void attach(
            StreamExecutionEnvironment env,
            FlinkProjectionProperties props,
            String jdbcUrl,
            String jdbcUsername,
            String jdbcPassword) {
        FlinkProjectionJobSupport.configureStreaming(env, props);
        DataStream<ProjectionEvent> events = FlinkProjectionJobSupport.eventStream(
                env, props, JOB_NAME, List.of(props.getOrdersTopic()));
        events
                .filter(event -> "ORDER_PLACED".equals(event.eventKind))
                .name(JOB_NAME + "-filter")
                .uid(JOB_NAME + "-filter")
                .keyBy(event -> event.currency)
                .window(TumblingEventTimeWindows.of(Duration.ofDays(1)))
                .process(new SalesDailyWindowFunction())
                .name(JOB_NAME + "-window")
                .uid(JOB_NAME + "-window")
                .sinkTo(JdbcReadModelSink.salesDaily(jdbcUrl, jdbcUsername, jdbcPassword))
                .name(JOB_NAME + "-jdbc-upsert")
                .uid(JOB_NAME + "-jdbc-upsert");
    }
}
````

### File 20: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/SalesDailyWindowFunction.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/SalesDailyWindowFunction.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

import org.apache.flink.streaming.api.functions.windowing.ProcessWindowFunction;
import org.apache.flink.streaming.api.windowing.windows.TimeWindow;
import org.apache.flink.util.Collector;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;

public class SalesDailyWindowFunction
        extends ProcessWindowFunction<ProjectionEvent, SalesProjectionRecord, String, TimeWindow> {
    private static final long serialVersionUID = 1L;

    @Override
    public void process(
            String currency,
            Context context,
            Iterable<ProjectionEvent> elements,
            Collector<SalesProjectionRecord> out) {
        long count = 0L;
        long gross = 0L;
        for (ProjectionEvent event : elements) {
            count++;
            gross += event.amountMinor;
        }
        LocalDate day = LocalDate.ofInstant(
                Instant.ofEpochMilli(context.window().getStart()), ZoneOffset.UTC);
        out.collect(new SalesProjectionRecord(day.toString(), currency, count, gross));
    }
}
````

### File 21: `services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/SalesProjectionRecord.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/flink/SalesProjectionRecord.java`

Status: `NEW` — Flink projection job implementation/factory/window/sink/parser/config class.

````java
package com.example.ecommerce.analytics.flink;

public class SalesProjectionRecord {
    public String day;
    public String currency;
    public long orderCount;
    public long grossMinor;

    public SalesProjectionRecord() {
    }

    public SalesProjectionRecord(String day, String currency, long orderCount, long grossMinor) {
        this.day = day;
        this.currency = currency;
        this.orderCount = orderCount;
        this.grossMinor = grossMinor;
    }
}
````

### File 22: `services/analytics-service/src/test/java/com/example/ecommerce/analytics/FlinkProjectionJobsIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/test/java/com/example/ecommerce/analytics/FlinkProjectionJobsIntegrationTests.java`

Status: `NEW` — Real Kafka 4.4.0 + PostgreSQL 18.7 + Flink 2.3.1 MiniCluster integration tests: event-time windows/UPSERT, checkpoint, savepoint, restore in-flight window state.

````java
package com.example.ecommerce.analytics;

import com.example.ecommerce.analytics.config.FlinkProjectionProperties;
import com.example.ecommerce.analytics.flink.FailureSignalsProjectionJob;
import com.example.ecommerce.analytics.flink.OrderRateProjectionJob;
import com.example.ecommerce.analytics.flink.SalesDailyProjectionJob;
import org.apache.flink.configuration.CheckpointingOptions;
import org.apache.flink.configuration.Configuration;
import org.apache.flink.configuration.ExternalizedCheckpointRetention;
import org.apache.flink.core.execution.JobClient;
import org.apache.flink.core.execution.SavepointFormatType;
import org.apache.flink.runtime.jobgraph.SavepointRestoreSettings;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;
import org.apache.flink.streaming.api.graph.StreamGraph;
import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.clients.admin.NewTopic;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.apache.kafka.common.serialization.StringSerializer;
import org.flywaydb.core.Flyway;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.net.URI;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class FlinkProjectionJobsIntegrationTests {
    private static final String KAFKA_IMAGE =
            "apache/kafka@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f";
    private static final int KAFKA_PORT = 19092;

    private static final class KafkaContainer extends GenericContainer<KafkaContainer> {
        KafkaContainer() {
            super(DockerImageName.parse(KAFKA_IMAGE));
            addExposedPort(9092);
            withEnv(Map.ofEntries(
                    Map.entry("KAFKA_NODE_ID", "1"),
                    Map.entry("KAFKA_PROCESS_ROLES", "broker,controller"),
                    Map.entry("KAFKA_CONTROLLER_QUORUM_VOTERS", "1@localhost:9093"),
                    Map.entry("KAFKA_LISTENERS", "PLAINTEXT://:9092,CONTROLLER://:9093"),
                    Map.entry("KAFKA_ADVERTISED_LISTENERS", "PLAINTEXT://localhost:" + KAFKA_PORT),
                    Map.entry("KAFKA_CONTROLLER_LISTENER_NAMES", "CONTROLLER"),
                    Map.entry("KAFKA_INTER_BROKER_LISTENER_NAME", "PLAINTEXT"),
                    Map.entry("KAFKA_LISTENER_SECURITY_PROTOCOL_MAP", "CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT"),
                    Map.entry("KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR", "1"),
                    Map.entry("KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR", "1"),
                    Map.entry("KAFKA_TRANSACTION_STATE_LOG_MIN_ISR", "1"),
                    Map.entry("KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS", "0"),
                    Map.entry("KAFKA_AUTO_CREATE_TOPICS_ENABLE", "true")));
            withCreateContainerCmdModifier(cmd -> cmd.getHostConfig().withPortBindings(
                    new com.github.dockerjava.api.model.PortBinding(
                            com.github.dockerjava.api.model.Ports.Binding.bindIpAndPort("127.0.0.1", KAFKA_PORT),
                            com.github.dockerjava.api.model.ExposedPort.tcp(9092))));
            setWaitStrategy(Wait.forListeningPort().withStartupTimeout(Duration.ofSeconds(90)));
        }
    }

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));
    static final KafkaContainer KAFKA = new KafkaContainer();

    static {
        POSTGRES.start();
        KAFKA.start();
        Flyway.configure()
                .dataSource(POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword())
                .locations("classpath:db/migration")
                .load()
                .migrate();
    }

    @AfterAll
    static void stopContainers() {
        KAFKA.close();
        POSTGRES.close();
    }

    @BeforeEach
    void resetTables() throws Exception {
        try (java.sql.Connection connection = java.sql.DriverManager.getConnection(
                POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword());
             java.sql.Statement statement = connection.createStatement()) {
            statement.execute("TRUNCATE TABLE sales_daily, order_rate, failure_signals");
        }
        createTopics("ecom.orders.v1", "ecom.payments.v1", "ecom.invoices.v1");
    }

    @Test
    void flinkJobsConsumeRealKafkaEventsAndUpsertEventTimeWindowsIntoPostgres() throws Exception {
        Properties producerConfig = producerConfig();
        try (KafkaProducer<String, String> producer = new KafkaProducer<>(producerConfig)) {
            sendOrderPlaced(producer, "ord-1", "USD", 1000, "2026-12-15T10:00:00Z");
            sendOrderPlaced(producer, "ord-2", "USD", 2500, "2026-12-15T10:00:30Z");
            sendOrderPlaced(producer, "ord-3", "EUR", 700, "2026-12-15T10:01:10Z");
            sendOrderPlaced(producer, "ord-4", "USD", 500, "2026-12-17T00:00:01Z");
            sendOrderPlaced(producer, "ord-5", "USD", 100, "2026-12-18T00:00:01Z");

            sendFailure(producer, "ecom.payments.v1", "payments.payment.failed.v1", "OPEN", "pay-1",
                    "2026-12-15T10:05:00Z", Map.of(
                            "paymentId", "pay-1", "orderId", "ord-1", "status", "FAILED",
                            "amount", Map.of("amountMinor", 1000, "currency", "USD"),
                            "currency", "USD", "provider", "sandbox",
                            "reasonCode", "PROVIDER_DECLINED", "failedAt", "2026-12-15T10:05:00Z"));
            sendFailure(producer, "ecom.payments.v1", "payments.payment.failed.v1", "OPEN", "pay-2",
                    "2026-12-15T10:06:00Z", Map.of(
                            "paymentId", "pay-2", "orderId", "ord-2", "status", "FAILED",
                            "amount", Map.of("amountMinor", 2500, "currency", "USD"),
                            "currency", "USD", "provider", "sandbox",
                            "reasonCode", "PROVIDER_DECLINED", "failedAt", "2026-12-15T10:06:00Z"));
            sendFailure(producer, "ecom.invoices.v1", "invoices.invoice.failed.v1", "INV", "inv-1",
                    "2026-12-15T11:00:00Z", Map.of(
                            "invoiceId", "inv-1", "orderId", "ord-1", "reasonCode", "MALWARE_DETECTED",
                            "quarantineReference", "quarantine/inv-1", "failedAt", "2026-12-15T11:00:00Z"));
            sendFailure(producer, "ecom.orders.v1", "orders.order.failed.v1", "ORD", "ord-3",
                    "2026-12-15T12:00:00Z", Map.of(
                            "orderId", "ord-3", "customerRef", "cust-1", "status", "FAILED",
                            "reasonCode", "INSUFFICIENT_STOCK", "failedStep", "INVENTORY",
                            "failedAt", "2026-12-15T12:00:00Z"));
            // A payment failure that also failed the order must not be double-counted.
            sendFailure(producer, "ecom.orders.v1", "orders.order.failed.v1", "ORD", "ord-1",
                    "2026-12-15T12:01:00Z", Map.of(
                            "orderId", "ord-1", "customerRef", "cust-1", "status", "FAILED",
                            "reasonCode", "PROVIDER_DECLINED", "failedStep", "PAYMENT",
                            "failedAt", "2026-12-15T12:01:00Z"));
            producer.flush();
        }

        FlinkProjectionProperties props = testProperties();
        Path checkpointRoot = Files.createTempDirectory("flink-checkpoints-");
        Path savepointRoot = Files.createTempDirectory("flink-savepoints-");
        StreamExecutionEnvironment salesEnv = localEnvironment(checkpointRoot.resolve("sales"), savepointRoot.resolve("sales"));
        StreamExecutionEnvironment rateEnv = localEnvironment(checkpointRoot.resolve("rate"), savepointRoot.resolve("rate"));
        StreamExecutionEnvironment failureEnv = localEnvironment(checkpointRoot.resolve("failures"), savepointRoot.resolve("failures"));
        SalesDailyProjectionJob.attach(salesEnv, props, POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword());
        OrderRateProjectionJob.attach(rateEnv, props, POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword());
        FailureSignalsProjectionJob.attach(failureEnv, props, POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword());
        JobClient salesJob = salesEnv.executeAsync("sales-daily-v1-test");
        JobClient rateJob = rateEnv.executeAsync("order-rate-v1-test");
        JobClient failureJob = failureEnv.executeAsync("failure-signals-v1-test");
        try {
            awaitRow("SELECT order_count FROM sales_daily WHERE day = DATE '2026-12-15' AND currency = 'USD'", 2L, 60);
            awaitRow("SELECT order_count FROM sales_daily WHERE day = DATE '2026-12-15' AND currency = 'EUR'", 1L, 30);
            awaitRow("SELECT gross_minor FROM sales_daily WHERE day = DATE '2026-12-15' AND currency = 'USD'", 3500L, 30);
            awaitRow("SELECT order_count FROM order_rate WHERE minute = TIMESTAMPTZ '2026-12-15T10:00:00Z'", 2L, 30);
            awaitRow("SELECT order_count FROM order_rate WHERE minute = TIMESTAMPTZ '2026-12-15T10:01:00Z'", 1L, 30);
            awaitRow("SELECT failure_count FROM failure_signals WHERE day = DATE '2026-12-15' AND source = 'PAYMENT' AND reason_code = 'PROVIDER_DECLINED'", 2L, 30);
            awaitRow("SELECT failure_count FROM failure_signals WHERE day = DATE '2026-12-15' AND source = 'INVOICE' AND reason_code = 'MALWARE_DETECTED'", 1L, 30);
            awaitRow("SELECT failure_count FROM failure_signals WHERE day = DATE '2026-12-15' AND source = 'INVENTORY' AND reason_code = 'INSUFFICIENT_STOCK'", 1L, 30);
        } finally {
            salesJob.cancel().get(30, TimeUnit.SECONDS);
            rateJob.cancel().get(30, TimeUnit.SECONDS);
            failureJob.cancel().get(30, TimeUnit.SECONDS);
        }
    }

    @Test
    void flinkJobCheckpointsSavepointAndRestoresInFlightWindowState() throws Exception {
        FlinkProjectionProperties props = testProperties();
        props.setCheckpointIntervalMs(200L);
        Path checkpointRoot = Files.createTempDirectory("flink-cp-save-");
        Path savepointRoot = Files.createTempDirectory("flink-sp-save-");

        try (KafkaProducer<String, String> producer = new KafkaProducer<>(producerConfig())) {
            sendOrderPlaced(producer, "ord-sp-1", "USD", 400, "2026-12-18T10:00:00Z");
            producer.flush();
        }

        StreamExecutionEnvironment firstEnv = localEnvironment(checkpointRoot, savepointRoot);
        SalesDailyProjectionJob.attach(firstEnv, props, POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword());
        JobClient firstJob = firstEnv.executeAsync("sales-daily-savepoint-source");
        String savepointPath;
        try {
            awaitCheckpointFile(checkpointRoot, 60);
            savepointPath = firstJob.triggerSavepoint(
                    savepointRoot.toUri().toString(), SavepointFormatType.CANONICAL)
                    .get(60, TimeUnit.SECONDS);
            assertNotNull(savepointPath);
            assertTrue(Files.exists(Path.of(URI.create(savepointPath))), "savepoint path must exist: " + savepointPath);
            assertTrue(hasMetadataFile(Path.of(URI.create(savepointPath))),
                    "savepoint must contain checkpoint metadata");
        } finally {
            firstJob.cancel().get(30, TimeUnit.SECONDS);
        }

        try (KafkaProducer<String, String> producer = new KafkaProducer<>(producerConfig())) {
            sendOrderPlaced(producer, "ord-sp-2", "USD", 600, "2026-12-18T10:30:00Z");
            sendOrderPlaced(producer, "ord-sp-3", "USD", 50, "2026-12-20T00:00:01Z");
            producer.flush();
        }

        StreamExecutionEnvironment restoredEnv = localEnvironment(checkpointRoot, savepointRoot);
        SalesDailyProjectionJob.attach(restoredEnv, props, POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword());
        StreamGraph graph = restoredEnv.getStreamGraph();
        graph.setSavepointRestoreSettings(SavepointRestoreSettings.forPath(savepointPath, true));
        JobClient restoredJob = restoredEnv.executeAsync(graph);
        try {
            awaitRow("SELECT order_count FROM sales_daily WHERE day = DATE '2026-12-18' AND currency = 'USD'", 2L, 60);
            awaitRow("SELECT gross_minor FROM sales_daily WHERE day = DATE '2026-12-18' AND currency = 'USD'", 1000L, 30);
        } finally {
            restoredJob.cancel().get(30, TimeUnit.SECONDS);
        }
    }

    private static FlinkProjectionProperties testProperties() {
        FlinkProjectionProperties props = new FlinkProjectionProperties();
        props.setBootstrapServers("127.0.0.1:" + KAFKA_PORT);
        props.setGroupPrefix("analytics-flink-test-" + UUID.randomUUID());
        props.setStartingOffsets("earliest");
        props.setCheckpointIntervalMs(500L);
        props.setOutOfOrderSeconds(0L);
        props.setIdleSeconds(1L);
        props.setParallelism(1);
        return props;
    }

    private static StreamExecutionEnvironment localEnvironment(Path checkpointDir, Path savepointDir) {
        Configuration configuration = new Configuration();
        configuration.set(CheckpointingOptions.CHECKPOINT_STORAGE, "filesystem");
        configuration.set(CheckpointingOptions.CHECKPOINTS_DIRECTORY, checkpointDir.toUri().toString());
        configuration.set(CheckpointingOptions.SAVEPOINT_DIRECTORY, savepointDir.toUri().toString());
        configuration.set(CheckpointingOptions.EXTERNALIZED_CHECKPOINT_RETENTION,
                ExternalizedCheckpointRetention.RETAIN_ON_CANCELLATION);
        return StreamExecutionEnvironment.createLocalEnvironment(1, configuration);
    }

    private static Properties producerConfig() {
        Properties config = new Properties();
        config.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ProducerConfig.ACKS_CONFIG, "all");
        config.put(ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, "true");
        config.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        config.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        return config;
    }

    private static void createTopics(String... topics) throws Exception {
        Properties config = new Properties();
        config.put("bootstrap.servers", "127.0.0.1:" + KAFKA_PORT);
        try (AdminClient admin = AdminClient.create(config)) {
            java.util.Set<String> existing = admin.listTopics().names().get(30, TimeUnit.SECONDS);
            List<NewTopic> missing = java.util.Arrays.stream(topics)
                    .filter(topic -> !existing.contains(topic))
                    .map(topic -> new NewTopic(topic, 1, (short) 1))
                    .toList();
            if (!missing.isEmpty()) {
                admin.createTopics(missing).all().get(30, TimeUnit.SECONDS);
            }
        }
    }

    private static void sendOrderPlaced(
            KafkaProducer<String, String> producer, String orderId, String currency,
            long amountMinor, String placedAt) {
        Map<String, Object> payload = Map.of(
                "orderId", orderId,
                "customerRef", "cust-" + orderId,
                "status", "PENDING_PAYMENT",
                "lines", List.of(Map.of("sku", "SKU-1", "quantity", 1,
                        "unitPriceMinor", amountMinor, "lineTotalMinor", amountMinor)),
                "total", Map.of("amountMinor", amountMinor, "currency", currency),
                "currency", currency,
                "placedAt", placedAt);
        sendEnvelope(producer, "ecom.orders.v1", "orders.order.placed.v1", "order-service",
                "Order", orderId, "ecom.orders.v1-orders.order.placed.v1-value",
                "corr-" + orderId, placedAt, payload);
    }

    private static void sendFailure(
            KafkaProducer<String, String> producer, String topic, String eventType,
            String aggregateType, String aggregateId, String occurredAt, Map<String, Object> payload) {
        sendEnvelope(producer, topic, eventType, eventType.substring(0, eventType.indexOf('.')),
                aggregateType, aggregateId, topic + "-" + eventType + "-value",
                "corr-" + aggregateId, occurredAt, payload);
    }

    private static void sendEnvelope(
            KafkaProducer<String, String> producer, String topic, String eventType, String producerName,
            String aggregateType, String aggregateId, String schemaSubject, String correlationId,
            String occurredAt, Map<String, Object> payload) {
        tools.jackson.databind.ObjectMapper mapper = new tools.jackson.databind.ObjectMapper();
        Map<String, Object> fields = new java.util.LinkedHashMap<>();
        fields.put("eventId", UUID.randomUUID().toString());
        fields.put("eventType", eventType);
        fields.put("eventVersion", 1);
        fields.put("occurredAt", occurredAt);
        fields.put("producer", producerName);
        fields.put("aggregateType", aggregateType);
        fields.put("aggregateId", aggregateId);
        fields.put("correlationId", correlationId);
        fields.put("causationId", null);
        fields.put("traceparent", null);
        fields.put("schemaSubject", schemaSubject);
        fields.put("payload", payload);
        String envelope = mapper.writeValueAsString(fields);
        ProducerRecord<String, String> record = new ProducerRecord<>(
                topic, aggregateId, envelope);
        Instant occurred = Instant.parse(occurredAt);
        record.headers().add("eventType", eventType.getBytes(java.nio.charset.StandardCharsets.UTF_8));
        record.headers().add("schemaSubject", schemaSubject.getBytes(java.nio.charset.StandardCharsets.UTF_8));
        record.headers().add("correlationId", correlationId.getBytes(java.nio.charset.StandardCharsets.UTF_8));
        producer.send(record, (metadata, exception) -> {
            if (exception != null) {
                throw new IllegalStateException("Failed to publish test event", exception);
            }
        });
        assertNotNull(occurred);
    }

    private static void awaitRow(String query, long expected, int seconds) throws Exception {
        long deadline = System.nanoTime() + Duration.ofSeconds(seconds).toNanos();
        Long last = null;
        while (System.nanoTime() < deadline) {
            last = queryLong(query);
            if (last != null && last == expected) {
                return;
            }
            Thread.sleep(250L);
        }
        assertEquals(expected, last, "Timed out waiting for query: " + query);
    }

    private static Long queryLong(String query) throws Exception {
        try (java.sql.Connection connection = java.sql.DriverManager.getConnection(
                POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword());
             java.sql.Statement statement = connection.createStatement();
             java.sql.ResultSet resultSet = statement.executeQuery(query)) {
            return resultSet.next() ? resultSet.getLong(1) : null;
        }
    }

    private static void awaitCheckpointFile(Path root, int seconds) throws Exception {
        long deadline = System.nanoTime() + Duration.ofSeconds(seconds).toNanos();
        while (System.nanoTime() < deadline) {
            try (Stream<Path> paths = Files.walk(root)) {
                if (paths.anyMatch(path -> path.getFileName().toString().equals("_metadata"))) {
                    return;
                }
            }
            Thread.sleep(250L);
        }
        throw new AssertionError("No Flink checkpoint metadata found under " + root);
    }

    private static boolean hasMetadataFile(Path directory) throws Exception {
        try (Stream<Path> paths = Files.walk(directory)) {
            return paths.anyMatch(path -> path.getFileName().toString().equals("_metadata"));
        }
    }
}
````



### File 23: `services/analytics-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/analytics-service/gradle.lockfile`

Status: `UPDATED` — Generated Gradle lockfile; includes Flink 2.3.1 artifacts and (final shared state) observability dependencies added in slice 39.

````text
# This is a Gradle generated file for dependency locking.
# Manual edits can break the build and are not advised.
# This file is expected to be part of source control.
# To regenerate this file, run: ./gradlew :dependencies --write-locks
at.yawk.lz4:lz4-java:1.10.3=compileClasspath,testCompileClasspath
at.yawk.lz4:lz4-java:1.11.2=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
biz.aQute.bnd:biz.aQute.bnd.annotation:7.1.0=compileClasspath,testCompileClasspath
ch.qos.logback:logback-classic:1.6.6=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
ch.qos.logback:logback-core:1.6.6=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.esotericsoftware:kryo:5.6.2=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.esotericsoftware:minlog:1.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.esotericsoftware:reflectasm:1.11.9=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml.jackson.core:jackson-annotations:2.22=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml.jackson.core:jackson-core:2.22.4=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml.jackson.core:jackson-databind:2.22.4=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml.jackson.datatype:jackson-datatype-jdk8:2.22.4=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml.jackson.datatype:jackson-datatype-jsr310:2.22.4=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml.jackson:jackson-bom:2.22.4=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml:classmate:1.8.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-api:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-transport-zerodep:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-transport:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.luben:zstd-jni:1.5.7-17=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
com.google.code.findbugs:jsr305:1.3.9=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.google.code.findbugs:jsr305:3.0.2=checkstyle
com.google.errorprone:error_prone_annotations:2.38.0=compileClasspath,testCompileClasspath
com.google.errorprone:error_prone_annotations:2.52.0=checkstyle
com.google.guava:failureaccess:1.0.3=checkstyle
com.google.guava:guava:33.8.0-jre=checkstyle
com.google.guava:listenablefuture:9999.0-empty-to-avoid-conflict-with-guava=checkstyle
com.google.j2objc:j2objc-annotations:3.1=checkstyle
com.jayway.jsonpath:json-path:3.0.0=testCompileClasspath,testRuntimeClasspath
com.nimbusds:nimbus-jose-jwt:10.9.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.puppycrawl.tools:checkstyle:14.5.0=checkstyle
com.squareup.okhttp3:okhttp-jvm:5.5.1=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
com.squareup.okhttp3:okhttp:5.5.1=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
com.squareup.okio:okio-jvm:3.18.1=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
com.squareup.okio:okio:3.18.1=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
com.vaadin.external.google:android-json:0.0.20131108.vaadin1=testCompileClasspath,testRuntimeClasspath
com.zaxxer:HikariCP:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
commons-beanutils:commons-beanutils:1.11.0=checkstyle
commons-cli:commons-cli:1.5.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
commons-codec:commons-codec:1.22.1=testCompileClasspath,testRuntimeClasspath
commons-collections:commons-collections:3.2.2=checkstyle,compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
commons-io:commons-io:2.15.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath
commons-io:commons-io:2.20.0=testCompileClasspath,testRuntimeClasspath
commons-logging:commons-logging:1.4.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
info.picocli:picocli:4.7.7=checkstyle
io.micrometer:context-propagation:1.2.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-commons:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-core:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-jakarta9:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-observation:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-registry-otlp:1.18.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.micrometer:micrometer-registry-prometheus:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-tracing-bridge-otel:1.8.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.micrometer:micrometer-tracing:1.8.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry.semconv:opentelemetry-semconv:1.45.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-api:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-common:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-context:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-exporter-common:1.68.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-exporter-otlp-common:1.68.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-exporter-otlp:1.68.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-exporter-sender-okhttp:1.68.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-extension-trace-propagators:1.68.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-sdk-common:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-sdk-logs:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-sdk-metrics:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-sdk-trace:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-sdk:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.prometheus:prometheus-metrics-config:1.10.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.prometheus:prometheus-metrics-core:1.10.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.prometheus:prometheus-metrics-exposition-formats:1.10.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.prometheus:prometheus-metrics-exposition-textformats:1.10.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.prometheus:prometheus-metrics-model:1.10.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.prometheus:prometheus-metrics-tracer-common:1.10.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
jakarta.activation:jakarta.activation-api:2.1.4=testCompileClasspath,testRuntimeClasspath
jakarta.annotation:jakarta.annotation-api:3.0.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
jakarta.validation:jakarta.validation-api:3.1.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
jakarta.xml.bind:jakarta.xml.bind-api:4.0.5=testCompileClasspath,testRuntimeClasspath
net.bytebuddy:byte-buddy-agent:1.18.17=testCompileClasspath,testRuntimeClasspath
net.bytebuddy:byte-buddy:1.18.17=testCompileClasspath,testRuntimeClasspath
net.java.dev.jna:jna:5.18.1=testCompileClasspath,testRuntimeClasspath
net.minidev:accessors-smart:2.6.1=testCompileClasspath,testRuntimeClasspath
net.minidev:json-smart:2.6.1=testCompileClasspath,testRuntimeClasspath
net.sf.saxon:Saxon-HE:13.1=checkstyle
org.antlr:antlr4-runtime:4.13.2=checkstyle
org.apache.commons:commons-compress:1.26.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath
org.apache.commons:commons-compress:1.28.0=testCompileClasspath,testRuntimeClasspath
org.apache.commons:commons-lang3:3.21.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.commons:commons-math3:3.6.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.commons:commons-text:1.10.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-annotations:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-clients:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-connector-base:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-connector-datagen:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-connector-kafka:5.1.0-2.3=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-core-api:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-core:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-datastream-api:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-datastream:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-file-sink-common:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-hadoop-fs:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-metrics-core:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-queryable-state-client-java:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-rpc-akka-loader:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-rpc-core:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-runtime:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-shaded-asm-9:9.9.1-21.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-shaded-guava:33.5.0-jre-21.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-shaded-jackson:2.20.1-21.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-shaded-netty:4.2.6.Final-21.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-shaded-zookeeper-3:3.7.2-21.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.flink:flink-streaming-java:2.3.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.kafka:kafka-clients:4.4.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.logging.log4j:log4j-api:2.26.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.logging.log4j:log4j-to-slf4j:2.26.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-core:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-el:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-websocket:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apiguardian:apiguardian-api:1.1.2=testCompileClasspath
org.assertj:assertj-core:3.27.7=testCompileClasspath,testRuntimeClasspath
org.awaitility:awaitility:4.3.0=testCompileClasspath,testRuntimeClasspath
org.checkerframework:checker-qual:3.55.1=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.flywaydb:flyway-core:13.14.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.flywaydb:flyway-database-cockroachdb:13.14.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.flywaydb:flyway-database-postgresql:13.14.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.hamcrest:hamcrest:3.0=testCompileClasspath,testRuntimeClasspath
org.hdrhistogram:HdrHistogram:2.2.2=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.hibernate.validator:hibernate-validator:9.1.6.Final=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.jacoco:org.jacoco.agent:0.8.16=jacocoAgent,jacocoAnt
org.jacoco:org.jacoco.ant:0.8.16=jacocoAnt
org.jacoco:org.jacoco.core:0.8.16=jacocoAnt
org.jacoco:org.jacoco.report:0.8.16=jacocoAnt
org.javassist:javassist:3.24.0-GA=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.javassist:javassist:3.28.0-GA=checkstyle
org.jboss.logging:jboss-logging:3.6.3.Final=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.jetbrains.kotlin:kotlin-stdlib:2.4.21=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.jetbrains:annotations:13.0=productionRuntimeClasspath,runtimeClasspath
org.jetbrains:annotations:17.0.0=testCompileClasspath,testRuntimeClasspath
org.jspecify:jspecify:1.0.1=checkstyle,compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter-api:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter-engine:6.1.3=testRuntimeClasspath
org.junit.jupiter:junit-jupiter-params:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.platform:junit-platform-commons:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.platform:junit-platform-engine:6.1.3=testRuntimeClasspath
org.junit.platform:junit-platform-launcher:6.1.3=testRuntimeClasspath
org.junit:junit-bom:6.1.3=testCompileClasspath,testRuntimeClasspath
org.mockito:mockito-core:5.24.0=testCompileClasspath,testRuntimeClasspath
org.mockito:mockito-junit-jupiter:5.24.0=testCompileClasspath,testRuntimeClasspath
org.objenesis:objenesis:3.4=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.opentest4j:opentest4j:1.3.0=testCompileClasspath,testRuntimeClasspath
org.osgi:org.osgi.annotation.bundle:2.0.0=compileClasspath,testCompileClasspath
org.osgi:org.osgi.annotation.versioning:1.1.2=compileClasspath,testCompileClasspath
org.osgi:org.osgi.resource:1.0.0=compileClasspath,testCompileClasspath
org.osgi:org.osgi.service.serviceloader:1.0.0=compileClasspath,testCompileClasspath
org.ow2.asm:asm-commons:9.11.1=jacocoAnt
org.ow2.asm:asm-tree:9.11.1=jacocoAnt
org.ow2.asm:asm:9.11.1=jacocoAnt,testCompileClasspath,testRuntimeClasspath
org.postgresql:postgresql:42.7.15=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.reflections:reflections:0.10.2=checkstyle
org.rnorth.duct-tape:duct-tape:1.0.8=testCompileClasspath,testRuntimeClasspath
org.roaringbitmap:RoaringBitmap:1.3.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.skyscreamer:jsonassert:1.5.3=testCompileClasspath,testRuntimeClasspath
org.slf4j:jul-to-slf4j:2.0.20=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.slf4j:slf4j-api:2.0.20=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.slf4j:slf4j-simple:2.0.20=checkstyle
org.snakeyaml:snakeyaml-engine:2.6=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-actuator-autoconfigure:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-actuator:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-autoconfigure:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-dependencies:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-flyway:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-health:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-http-converter:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-jackson:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-jdbc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-metrics:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-observation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-tracing-opentelemetry:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-tracing:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-opentelemetry:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-persistence:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-security-oauth2-resource-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-security:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-servlet:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-sql:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-actuator:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-flyway:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-jackson:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-jdbc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-logging:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-micrometer-metrics:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-opentelemetry:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-security-oauth2-resource-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-security:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-test:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-tomcat-runtime:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-tomcat:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-validation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-webmvc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-test-autoconfigure:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-test:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-tomcat:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-transaction:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-validation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-web-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-webmvc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-config:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-core:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-crypto:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-oauth2-core:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-oauth2-jose:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-oauth2-resource-server:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-web:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-aop:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-beans:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-context:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-core:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-expression:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-jdbc:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-test:7.1.0=testCompileClasspath,testRuntimeClasspath
org.springframework:spring-tx:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-web:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-webmvc:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-bom:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-database-commons:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-jdbc:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-postgresql:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers:2.0.5=testCompileClasspath,testRuntimeClasspath
org.xerial.snappy:snappy-java:1.1.10.12=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.xmlresolver:xmlresolver:6.1.0=checkstyle
org.xmlunit:xmlunit-core:2.14.0=testCompileClasspath,testRuntimeClasspath
org.yaml:snakeyaml:2.7=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-core:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-databind:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson:jackson-bom:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.profiler:async-profiler:2.9=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
empty=annotationProcessor,developmentOnly,testAndDevelopmentOnly,testAnnotationProcessor
````


## Applied changes and exact locations (line-accurate audit)

**Snapshot honesty:** this document is generated from the final workspace files. Two shared files were modified again later in slice 39: `gradle/libs.versions.toml` (observability catalog lines 20–21) and `services/analytics-service/src/main/resources/application.yml` (management observability block lines 36–48). Slice 37's exact additions are identified below; the full-file contents above reflect the final state, not a frozen slice-37-only snapshot.

| File | Change type | Exact final line numbers | Replacement / inserted content |
|---|---|---|---|
| `gradle/libs.versions.toml` | UPDATED | line 11 inserted `flink = "2.3.1"`, line 12 inserted `flinkKafkaConnector = "5.1.0-2.3"` (after line 10 `kafka = "4.4.0"`) | New `[versions]` keys. |
| `gradle/libs.versions.toml` | UPDATED | lines 35–39 inserted after line 34 `kafka-clients` | `flink-streaming-java`, `flink-clients`, `flink-runtime`, `flink-connector-kafka`, `flink-connector-base` library entries. |
| `services/analytics-service/build.gradle` | UPDATED | lines 18–23 inserted | `implementation libs.flink.streaming.java`, `.clients`, `.runtime`, `.connector.kafka`, `.connector.base`, `libs.kafka.clients`. |
| `services/analytics-service/build.gradle` | UPDATED | lines 29–40 appended after dependencies closing brace line 27 | `tasks.named('test') { jvmArgs(...) }` with nine `--add-opens` JVM args for Flink on JDK 21. |
| `services/analytics-service/src/main/resources/application.yml` | UPDATED | lines 68–80 inserted under existing `ecommerce:` block after security audience line 67 | Entire `analytics.flink.*` block (bootstrap, topics, group prefix, checkpoint interval/timeout, out-of-order, idle, parallelism, starting offsets). (Lines 36–48 are slice 39 observability additions.) |
| `services/analytics-service/src/main/resources/META-INF/additional-spring-configuration-metadata.json` | UPDATED | properties entries lines 12–52 (11 new objects) | Added all `ecommerce.analytics.flink.*` metadata entries (bootstrap-servers, orders/payments/invoices-topic, group-prefix, checkpoint-interval-ms, checkpoint-timeout-ms, out-of-order-seconds, idle-seconds, parallelism, starting-offsets). |
| `services/analytics-service/gradle.lockfile` | UPDATED | full 243-line file appended above | Generated by `./gradlew --write-locks clean build`; locks Flink/Kafka/OTel dependency graph. |
| All `flink/*.java`, `config/Flink*.java`, `FlinkProjectionJobsIntegrationTests.java` | NEW | all lines 1..EOF (see line counts in file sections) | Entire files newly created; exact full contents above. |

### Dependency delta (exact)

| Configuration | Artifact | Version | Lockfile evidence |
|---|---|---|---|
| implementation | `org.apache.flink:flink-streaming-java` | 2.3.1 | `services/analytics-service/gradle.lockfile` |
| implementation | `org.apache.flink:flink-clients` | 2.3.1 | same |
| implementation | `org.apache.flink:flink-runtime` | 2.3.1 | same |
| implementation | `org.apache.flink:flink-connector-kafka` | 5.1.0-2.3 | same |
| implementation | `org.apache.flink:flink-connector-base` | 2.3.1 | same |
| implementation | `org.apache.kafka:kafka-clients` | 4.4.0 | same |
| final shared catalog (slice 39) | `io.micrometer:micrometer-registry-prometheus`, `org.springframework.boot:spring-boot-starter-opentelemetry` | Boot-managed (Micrometer/OTel versions in lockfile) | same |

**Lockfile limitation:** `settings-gradle.lockfile` was not modified by slice 37 and is listed in the tree only as reference, not copied as a changed file.


## Production impact, choices, pros/cons and warnings

### Production impact and choices
- Flink 2.3.1 + flink-connector-kafka 5.1.0-2.3 + flink-connector-base 2.3.1 compile and run on JDK 21 with the documented --add-opens; connector resolved Kafka clients to 4.4.0 matching the rest of the platform.
- Pros: real event-time semantics, checkpoint/savepoint recovery verified, deterministic read-model overwrite on replay, analytics-service stays read-only and small.
- Cons: JDBC sink is a small custom Sink V2 (no schema migration/DDL management beyond Flyway); job main uses filesystem checkpoint storage; malformed events are skipped rather than routed to a DLQ side output.
- Flink dependencies are large (~hundreds of MB) and included in analytics-service bootJar when built as a single jar; production can package/filter a dedicated job jar.

### Warnings — what NOT to implement wrongly

## Warnings
- Do not switch test starting-offsets to earliest in production without understanding replay/UPSERT impact.
- Do not remove `ON CONFLICT DO UPDATE` from the sink: replay after crash can re-emit window results.
- Do not treat `occurredAt` as processing time; late events beyond watermark/out-of-orderness are dropped by default.
- Do not deploy Flink jobs as a second Spring bean inside analytics-service without an ADR; use the cluster entry point.

## Validation commands and actual evidence

```bash
cd 04_APPLICATION/ecommerce-platform/services/analytics-service
./gradlew --no-daemon --console=plain --write-locks clean build
cd ..
../scripts/build-all.sh
grep -R "@SuppressWarnings" services/analytics-service/src/main/java || true
```

### Actual evidence recorded on 2026-12-16

- `analytics-service --write-locks clean build`: BUILD SUCCESSFUL; tests: `AnalyticsServiceIntegrationTests` 4 passed + `FlinkProjectionJobsIntegrationTests` 2 passed (real Kafka 4.4.0, PostgreSQL 18.7, Flink 2.3.1 MiniCluster; event-time sales/order-rate/failure windows + UPSERT; checkpoint metadata created, savepoint path created with metadata, job cancelled, restored from savepoint and in-flight window state recomputed order_count=2/gross=1000).
- Final root `./scripts/build-all.sh`: `ROOT_RC=0` for all 9 Gradle projects (8 business services + new BFF service).
- ECJ (`-warn:+resource,+unused`, `-proc:none`) on analytics-service + shared observability sources: 0 warnings / 0 errors; no `@SuppressWarnings`/TODO/HACK found.
- Contracts validator: 8 OpenAPI 3.1 / 21 JSON Schemas / 8 AsyncAPI channels passed.

**Final-state re-verification (2026-12-16 after all slices):** final root `./scripts/build-all.sh` clean-built all 9 Gradle projects including analytics-service (`ROOT_RC=0`); analytics-service had 6 passing tests (`AnalyticsServiceIntegrationTests` 4 + `FlinkProjectionJobsIntegrationTests` 2) in the final build; the Flink tests were also re-run after the final ECJ cleanup (`--write-locks test --tests '*FlinkProjectionJobsIntegrationTests'` → `BUILD SUCCESSFUL`, both tests PASSED). ECJ final audit on analytics-service + shared observability: 0 warnings/0 errors. No code changed after the final root build.

### Honest limitations / deferred items

Standalone Flink cluster deployment, savepoint storage on S3/MinIO, DLQ side-output for poison events, invoice-backlog-v1 job, and emitting analytics.sales.aggregated.v1 to Kafka are not implemented in this slice; Flink test uses filesystem checkpoints in a temp directory.

## Next flow

Reference **38** (`38-API_EVENT_CONTRACT_E2E_SMOKE_BLACKBOX_TEST_SUITE_FULL_REFERENCE.md`) — full real HTTP/event E2E black-box suite across all eight business services including live invoice→order internal call. Do not skip ahead; apply in strict order.
