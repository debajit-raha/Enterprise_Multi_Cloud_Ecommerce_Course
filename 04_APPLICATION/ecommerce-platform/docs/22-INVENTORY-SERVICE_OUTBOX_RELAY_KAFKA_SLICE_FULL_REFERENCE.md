# 22 — Inventory Service PostgreSQL Outbox Relay to Kafka Slice Full Reference

> **Reference order:** 22 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/22-INVENTORY-SERVICE_OUTBOX_RELAY_KAFKA_SLICE_FULL_REFERENCE.md`
> **Service/scope:** inventory-service PostgreSQL outbox relay -> `ecom.inventory.v1`
> **Slice:** Inventory-service transactional outbox relay publishing existing `inventory.stock.reserved.v1` and other service events from PostgreSQL outbox to topic `ecom.inventory.v1` with `FOR UPDATE SKIP LOCKED`, synchronous idempotent producer, bounded retry attempts and dead-letter-visible failure state. Uses contracts from `19`.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — actual repository contains all files below and final validation passed on 2026-12-16
> **Predecessor references:** `19` contracts foundation; for later slices the immediately preceding numbered outbox/consumer slice
> **Successor in follow-up queue:** `23-PAYMENT-SERVICE_OUTBOX_RELAY_KAFKA_SLICE_FULL_REFERENCE.md`
> **Immutability rule:** this document and all earlier numbered `.md` files are immutable after apply. Any later contract/behavior change must be a new numbered reference and a new map log entry.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 22)

**Analogy in plain words:** The warehouse writes stock notes in the same shelf transaction as stock changes. A mailroom clerk sends each locked note to Kafka and marks it sent; failed sends retry/back off.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Carbon-copy tray | **Outbox table/item written atomically with business mutation** | Guarantees event note exists iff business change commits. | Lost events on crash between DB and Kafka. |
| Mailroom clerk | **Outbox relay poller (SKIP LOCKED/lock-safe)** | Moves notes from local DB tray to shared Kafka mailroom reliably. | Events never reach other services. |
| Delivery stamp | **published_at/published flag updated only after broker ack** | Prevents marking unsent notes as sent; retries failed sends with attempts/backoff. | Silent event loss or duplicate unsafe retries. |
| Envelope/header stamps | **eventId/eventType/schemaSubject/correlation/traceparent headers + JSON envelope** | Consumers can dedupe, schema-check and trace each event. | Breaking contracts/duplicate processing. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply relay configuration/publisher/repository changes and tests. | Connects inventory-service transactional outbox to Kafka. | Build passes; relay test compiles. |
| 2 | Run real integration test with Kafka 4.4.0 and PostgreSQL 18.7. | Proves real publish, contract envelope, headers, published mark, attempts. | Relay integration test PASSED. |
| 3 | Check DB outbox state for published rows vs unpublished/failed attempts. | Confirms no lost/duplicate event state. | Published timestamp exists; bad event hits max attempts/last_error. |
| 4 | Run root build. | Ensures relay changes do not regress other services. | All services succeed. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/inventory-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. Business mutation writes outbox row in same DB transaction"]:::step
    S2["2. Relay polls due unpublished rows with lock"]:::data
    S3["3. Publisher sends Kafka record with envelope + headers"]:::step
    S4["4. Mark row published after broker ack; retry/backoff on failure"]:::verify
    S5["5. Integration test asserts Kafka record + DB published state"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification (required distinction)

- **IMPLEMENTED IN THIS SLICE:** - Added PostgreSQL outbox repository with `FOR UPDATE SKIP LOCKED` due-row select inside relay transaction.
- Added idempotent acks=all Kafka producer, allow-list topic resolver, headers and synchronous broker ack.
- Added relay scheduler, typed env-driven properties and test scheduling disable flag.
- Added real PostgreSQL 18.7 + Kafka 4.4.0 integration test for `inventory.stock.reserved.v1` contract envelope, published marking, failure attempts/dead-letter and no republish.
- No existing API/security/business behavior changed; outbox writer remains in service transaction from first slice.
- **OPTIONAL COMPARISON LAB:** none added in this slice. AWS MSK/EventBridge/SQS/KMS/IAM/CloudWatch/Terraform and Confluent Cloud options remain future planned slices `44`–`65`; do not deploy them from this slice.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** OpenShift runtime, HashiCorp Nomad/Consul/Boundary, alternate databases, non-approved event brokers, and any cloud resource created outside Terraform/CI with budget/approval. No cloud deploy or credential was used here.
- **Removed files in this slice:** None

## Slice purpose and implemented scope

Inventory-service transactional outbox relay publishing existing `inventory.stock.reserved.v1` and other service events from PostgreSQL outbox to topic `ecom.inventory.v1` with `FOR UPDATE SKIP LOCKED`, synchronous idempotent producer, bounded retry attempts and dead-letter-visible failure state. Uses contracts from `19`.

Implemented:
- Added PostgreSQL outbox repository with `FOR UPDATE SKIP LOCKED` due-row select inside relay transaction.
- Added idempotent acks=all Kafka producer, allow-list topic resolver, headers and synchronous broker ack.
- Added relay scheduler, typed env-driven properties and test scheduling disable flag.
- Added real PostgreSQL 18.7 + Kafka 4.4.0 integration test for `inventory.stock.reserved.v1` contract envelope, published marking, failure attempts/dead-letter and no republish.
- No existing API/security/business behavior changed; outbox writer remains in service transaction from first slice.

Deferred / not in this slice:
- No cloud MSK/IAM/SASL/TLS, Terraform, observability dashboard or alerting (future slices).
- No Schema Registry wire serializer inside producer; registry gate is `19`; tests assert contract schema shape.
- No separate DLQ table/replay CLI; deadline state is `attempts >= maxAttempts` with `last_error`.
- No exponential backoff/jitter; next scheduled poll retries until maxAttempts.
- No PII/card/document bytes added to events.

## Absolute base path

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
```

All relative paths below are from `$APP_ROOT` unless explicitly prefixed with `04_APPLICATION/ecommerce-platform/`.

## File tree for this slice (status-marked)

Status legend: `NEW` created by this slice; `UPDATED` existing applied file changed by this slice; `COPIED` unchanged copy; `GENERATED` dependency lock/build metadata regenerated by Gradle — never hand-edit; `REFERENCE CHECK` inspected and unchanged.

```text
04_APPLICATION/ecommerce-platform/
├── gradle/libs.versions.toml                                   # REFERENCE CHECK: Kafka 4.4.0 added by 20; unchanged here
└── services/inventory-service/
    ├── build.gradle                                            # UPDATED: adds libs.kafka.clients
    ├── gradle.lockfile                                         # GENERATED: --write-locks
    └── src/
        ├── main/resources/application.yml                      # UPDATED: ecommerce.outbox.kafka settings
        ├── main/java/com/example/ecommerce/inventory/outbox/
        │   ├── InventoryOutboxRelay.java     # NEW
        │   ├── OutboxRepository.java                           # NEW: FOR UPDATE SKIP LOCKED + published/failed updates
        │   ├── KafkaOutboxMessagingConfig.java                 # NEW
        │   ├── KafkaOutboxProperties.java                      # NEW
        │   ├── KafkaOutboxSchedulingConfig.java                # NEW
        │   ├── KafkaTopicResolver.java                         # NEW
        │   ├── OutboxEventPublisher.java                       # NEW
        │   └── OutboxMessage.java                              # NEW
        └── test/java/com/example/ecommerce/inventory/
            ├── InventoryOutboxRelayIntegrationTests.java # NEW
            └── InventoryServiceIntegrationTests.java # UPDATED: scheduling disabled
```

Removed files: None.

## Complete file-purpose table (every file in this slice)

| Full relative path from workspace root | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/inventory-service/build.gradle` | UPDATED | Adds `implementation libs.kafka.clients` while preserving existing JDBC/Flyway/security dependencies. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.outbox.kafka` env-overridable relay settings for the inventory service. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/InventoryOutboxRelay.java` | NEW | Relay orchestrator for inventory: reads due unpublished outbox rows, publishes synchronously to Kafka, marks published or increments attempt/error; scheduled cycle can be disabled in tests. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxRepository.java` | NEW | PostgreSQL outbox query with FOR UPDATE SKIP LOCKED and published/failed updates. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaOutboxMessagingConfig.java` | NEW | Builds idempotent acks=all KafkaProducer bean with bounded timeouts; no Spring Kafka abstraction hides producer settings. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaOutboxProperties.java` | NEW | Typed `ecommerce.outbox.kafka` configuration properties with inline comments explaining each operational setting. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaOutboxSchedulingConfig.java` | NEW | Conditionally enables Spring scheduling for the relay (`ecommerce.outbox.kafka.scheduling-enabled`) so non-relay tests stay quiet. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaTopicResolver.java` | NEW | Allow-list mapping from eventType prefix to approved Kafka topic; unknown event types fail into outbox retry/DLQ state rather than creating arbitrary topics. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxEventPublisher.java` | NEW | Synchronous producer send with eventId/eventType/correlationId/schemaSubject headers and blocking broker acknowledgement; full payload JSON unchanged. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxMessage.java` | NEW | Internal relay projection record containing outbox row id, eventId, eventType, aggregateId, payload JSON, headers JSON, createdAt and attempts. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryOutboxRelayIntegrationTests.java` | NEW | Real PostgreSQL 18.7 + real Kafka 4.4.0 integration test for `inventory.stock.reserved.v1` on `ecom.inventory.v1`: publishes, asserts key/headers/contract, verifies published_at, verifies failure attempts/dead-letter at maxAttempts=2, verifies no republish. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java` | UPDATED | Adds scheduling disabled test property only; existing API/security/idempotency assertions unchanged. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle.lockfile` | GENERATED | Gradle dependency lock regenerated by `--write-locks` for Kafka clients and transitive dependencies; never edit manually. |

## Complete file contents (copy-paste full files)

Every new/updated source file is reproduced completely. `GENERATED` lockfiles are reproduced for exact reproducibility evidence; regenerate them with the Gradle command in the validation section rather than editing by hand. Existing unchanged service source files are `REFERENCE CHECK` and are not altered by this slice.
### File 22.1: `04_APPLICATION/ecommerce-platform/services/inventory-service/build.gradle`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/build.gradle`

Full application-repository-relative path: `services/inventory-service/build.gradle`

Status: `UPDATED` — Adds `implementation libs.kafka.clients` while preserving existing JDBC/Flyway/security dependencies.

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Inventory bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation libs.spring.security.oauth2.resource.server
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql
    implementation libs.kafka.clients

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.postgresql
}
```

### File 22.2: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/application.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/application.yml`

Full application-repository-relative path: `services/inventory-service/src/main/resources/application.yml`

Status: `UPDATED` — Adds `ecommerce.outbox.kafka` env-overridable relay settings for the inventory service.

```yaml
spring:
  application:
    name: inventory-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/inventory}
    username: ${DB_USERNAME:inventory}
    password: ${DB_PASSWORD:inventory}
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
    name: inventory-service
    description: Inventory bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/inventory-proof}
    audience: ${OAUTH_AUDIENCE:inventory-service}
  inventory:
    reservation-ttl: PT15M
  outbox:
    kafka:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${KAFKA_OUTBOX_CLIENT_ID:inventory-service-outbox-relay}
      poll-interval-ms: ${OUTBOX_POLL_INTERVAL_MS:2000}
      initial-delay-ms: ${OUTBOX_INITIAL_DELAY_MS:2000}
      max-attempts: ${OUTBOX_MAX_ATTEMPTS:10}
      batch-size: ${OUTBOX_BATCH_SIZE:50}
      send-timeout-ms: ${OUTBOX_SEND_TIMEOUT_MS:10000}
```

### File 22.3: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/InventoryOutboxRelay.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/InventoryOutboxRelay.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/InventoryOutboxRelay.java`

Status: `NEW` — Relay orchestrator for inventory: reads due unpublished outbox rows, publishes synchronously to Kafka, marks published or increments attempt/error; scheduled cycle can be disabled in tests.

```java
package com.example.ecommerce.inventory.outbox;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

import java.time.Clock;
import java.util.List;

@Component
public class InventoryOutboxRelay {
    private static final Logger log = LoggerFactory.getLogger(InventoryOutboxRelay.class);

    private final OutboxRepository repository;
    private final OutboxEventPublisher publisher;
    private final KafkaOutboxProperties properties;
    private final Clock clock;

    public InventoryOutboxRelay(
            OutboxRepository repository,
            OutboxEventPublisher publisher,
            KafkaOutboxProperties properties,
            Clock clock) {
        this.repository = repository;
        this.publisher = publisher;
        this.properties = properties;
        this.clock = clock;
    }

    @Scheduled(
            fixedDelayString = "${ecommerce.outbox.kafka.poll-interval-ms:2000}",
            initialDelayString = "${ecommerce.outbox.kafka.initial-delay-ms:2000}")
    public void scheduledRelay() {
        try {
            RelayResult result = relayDueEvents();
            if (result.processed() > 0) {
                log.info("Inventory outbox relay cycle processed={} published={} failed={}",
                        result.processed(), result.published(), result.failed());
            }
        } catch (RuntimeException ex) {
            log.error("Inventory outbox relay cycle failed", ex);
        }
    }

    // One transaction covers row locking, broker publish and DB mark; failures are recorded per row without aborting the batch.
    @Transactional
    public RelayResult relayDueEvents() {
        List<OutboxMessage> due = repository.findDue(properties.getBatchSize(), properties.getMaxAttempts());
        int published = 0;
        int failed = 0;
        for (OutboxMessage message : due) {
            try {
                publisher.publish(message);
                repository.markPublished(message.id(), clock.instant());
                published++;
            } catch (RuntimeException ex) {
                repository.markFailed(message.id(), ex.getMessage());
                failed++;
                log.warn("Inventory outbox event {} publish attempt failed", message.eventId(), ex);
            }
        }
        return new RelayResult(due.size(), published, failed);
    }

    public record RelayResult(int processed, int published, int failed) {
    }
}
```

### File 22.4: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxRepository.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxRepository.java`

Status: `NEW` — PostgreSQL outbox query with FOR UPDATE SKIP LOCKED and published/failed updates.

```java
package com.example.ecommerce.inventory.outbox;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.Timestamp;
import java.time.Instant;
import java.util.List;
import java.util.UUID;

@Repository
public class OutboxRepository {
    private final JdbcTemplate jdbcTemplate;

    public OutboxRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    // FOR UPDATE SKIP LOCKED lets multiple relay instances claim disjoint due rows when called inside a transaction.
    // Locking prevents duplicate publishers; a publish-then-commit crash can still redeliver and consumers dedupe by eventId.
    public List<OutboxMessage> findDue(int limit, int maxAttempts) {
        return jdbcTemplate.query("""
                SELECT id, event_id, event_type, aggregate_id, payload::text, headers::text,
                       created_at, attempts
                FROM outbox
                WHERE published_at IS NULL AND attempts < ?
                ORDER BY created_at ASC
                LIMIT ?
                FOR UPDATE SKIP LOCKED
                """,
                (rs, rowNum) -> new OutboxMessage(
                        UUID.fromString(rs.getString("id")),
                        UUID.fromString(rs.getString("event_id")),
                        rs.getString("event_type"),
                        rs.getString("aggregate_id"),
                        rs.getString("payload"),
                        rs.getString("headers"),
                        rs.getTimestamp("created_at").toInstant(),
                        rs.getInt("attempts")),
                maxAttempts, limit);
    }

    // Only unpublished rows are updated, keeping the mark idempotent if a row was already finalized.
    public void markPublished(UUID id, Instant publishedAt) {
        jdbcTemplate.update(
                "UPDATE outbox SET published_at = ?, last_error = NULL "
                        + "WHERE id = ? AND published_at IS NULL",
                Timestamp.from(publishedAt), id);
    }

    // Error text is truncated to avoid unbounded database growth from large stack/message strings.
    public void markFailed(UUID id, String error) {
        jdbcTemplate.update(
                "UPDATE outbox SET attempts = attempts + 1, last_error = ? "
                        + "WHERE id = ? AND published_at IS NULL",
                truncate(error), id);
    }

    private static String truncate(String value) {
        if (value == null) {
            return "unknown error";
        }
        return value.length() <= 1000 ? value : value.substring(0, 1000);
    }
}
```

### File 22.5: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaOutboxMessagingConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaOutboxMessagingConfig.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaOutboxMessagingConfig.java`

Status: `NEW` — Builds idempotent acks=all KafkaProducer bean with bounded timeouts; no Spring Kafka abstraction hides producer settings.

```java
package com.example.ecommerce.inventory.outbox;

import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.apache.kafka.common.serialization.StringSerializer;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.util.Properties;

@Configuration
@EnableConfigurationProperties(KafkaOutboxProperties.class)
public class KafkaOutboxMessagingConfig {
    @Bean(destroyMethod = "close")
    KafkaProducer<String, String> outboxKafkaProducer(KafkaOutboxProperties properties) {
        Properties config = new Properties();
        config.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, properties.getBootstrapServers());
        config.put(ProducerConfig.CLIENT_ID_CONFIG, properties.getClientId());
        config.put(ProducerConfig.ACKS_CONFIG, "all");
        config.put(ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, "true");
        config.put(ProducerConfig.MAX_IN_FLIGHT_REQUESTS_PER_CONNECTION, "5");
        config.put(ProducerConfig.RETRIES_CONFIG, Integer.toString(Integer.MAX_VALUE));
        config.put(ProducerConfig.DELIVERY_TIMEOUT_MS_CONFIG, "120000");
        config.put(ProducerConfig.REQUEST_TIMEOUT_MS_CONFIG, "30000");
        config.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        config.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        return new KafkaProducer<>(config);
    }
}
```

### File 22.6: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaOutboxProperties.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaOutboxProperties.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaOutboxProperties.java`

Status: `NEW` — Typed `ecommerce.outbox.kafka` configuration properties with inline comments explaining each operational setting.

```java
package com.example.ecommerce.inventory.outbox;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.outbox.kafka")
public class KafkaOutboxProperties {
    // Local Kafka bootstrap by default; production overrides via KAFKA_BOOTSTRAP_SERVERS with TLS/SASL.
    private String bootstrapServers = "127.0.0.1:19092";
    private String clientId = "inventory-service-outbox-relay";
    // Scheduled poll delay; small enough for low latency, large enough not to hammer the outbox table.
    private long pollIntervalMs = 2000L;
    private long initialDelayMs = 2000L;
    // After maxAttempts a row remains unpublished with attempts >= maxAttempts: operator-visible DLQ state.
    private int maxAttempts = 10;
    // Caps rows per relay cycle to bound transaction/lock duration and memory.
    private int batchSize = 50;
    // Bounds blocking Kafka send so a broker outage cannot stall the scheduler forever.
    private long sendTimeoutMs = 10000L;

    public String getBootstrapServers() {
        return bootstrapServers;
    }

    public void setBootstrapServers(String bootstrapServers) {
        this.bootstrapServers = bootstrapServers;
    }

    public String getClientId() {
        return clientId;
    }

    public void setClientId(String clientId) {
        this.clientId = clientId;
    }

    public long getPollIntervalMs() {
        return pollIntervalMs;
    }

    public void setPollIntervalMs(long pollIntervalMs) {
        this.pollIntervalMs = pollIntervalMs;
    }

    public long getInitialDelayMs() {
        return initialDelayMs;
    }

    public void setInitialDelayMs(long initialDelayMs) {
        this.initialDelayMs = initialDelayMs;
    }

    public int getMaxAttempts() {
        return maxAttempts;
    }

    public void setMaxAttempts(int maxAttempts) {
        this.maxAttempts = maxAttempts;
    }

    public int getBatchSize() {
        return batchSize;
    }

    public void setBatchSize(int batchSize) {
        this.batchSize = batchSize;
    }

    public long getSendTimeoutMs() {
        return sendTimeoutMs;
    }

    public void setSendTimeoutMs(long sendTimeoutMs) {
        this.sendTimeoutMs = sendTimeoutMs;
    }
}
```

### File 22.7: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaOutboxSchedulingConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaOutboxSchedulingConfig.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaOutboxSchedulingConfig.java`

Status: `NEW` — Conditionally enables Spring scheduling for the relay (`ecommerce.outbox.kafka.scheduling-enabled`) so non-relay tests stay quiet.

```java
package com.example.ecommerce.inventory.outbox;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;

// Scheduling is disabled in tests that do not exercise the relay to avoid background Kafka traffic.
@Configuration
@EnableScheduling
@ConditionalOnProperty(name = "ecommerce.outbox.kafka.scheduling-enabled", havingValue = "true", matchIfMissing = true)
public class KafkaOutboxSchedulingConfig {
}
```

### File 22.8: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaTopicResolver.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaTopicResolver.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/KafkaTopicResolver.java`

Status: `NEW` — Allow-list mapping from eventType prefix to approved Kafka topic; unknown event types fail into outbox retry/DLQ state rather than creating arbitrary topics.

```java
package com.example.ecommerce.inventory.outbox;

import org.springframework.stereotype.Component;

import java.util.Map;

// Explicit allow-list mapping prevents a malformed outbox eventType from creating arbitrary Kafka topics.
@Component
public class KafkaTopicResolver {
    private static final Map<String, String> PREFIX_TO_TOPIC = Map.of(
            "catalog.", "ecom.catalog.v1",
            "orders.", "ecom.orders.v1",
            "inventory.", "ecom.inventory.v1",
            "payments.", "ecom.payments.v1",
            "invoices.", "ecom.invoices.v1",
            "notifications.", "ecom.notifications.v1",
            "analytics.", "ecom.analytics.v1");

    public String topicFor(String eventType) {
        for (Map.Entry<String, String> entry : PREFIX_TO_TOPIC.entrySet()) {
            if (eventType.startsWith(entry.getKey())) {
                return entry.getValue();
            }
        }
        throw new IllegalArgumentException("No Kafka topic mapping for event type: " + eventType);
    }
}
```

### File 22.9: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxEventPublisher.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxEventPublisher.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxEventPublisher.java`

Status: `NEW` — Synchronous producer send with eventId/eventType/correlationId/schemaSubject headers and blocking broker acknowledgement; full payload JSON unchanged.

```java
package com.example.ecommerce.inventory.outbox;

import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.ObjectMapper;

import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

@Component
public class OutboxEventPublisher {
    private static final Logger log = LoggerFactory.getLogger(OutboxEventPublisher.class);
    private static final TypeReference<Map<String, String>> HEADER_MAP = new TypeReference<>() { };

    private final KafkaProducer<String, String> producer;
    private final KafkaTopicResolver topicResolver;
    private final KafkaOutboxProperties properties;
    private final ObjectMapper objectMapper;

    public OutboxEventPublisher(
            KafkaProducer<String, String> producer,
            KafkaTopicResolver topicResolver,
            KafkaOutboxProperties properties,
            ObjectMapper objectMapper) {
        this.producer = producer;
        this.topicResolver = topicResolver;
        this.properties = properties;
        this.objectMapper = objectMapper;
    }

    // Publish is synchronous so the relay only marks an outbox row published after broker acknowledgement.
    // At-least-once delivery is possible across a crash after broker ack and before DB mark; consumers dedupe by eventId.
    public void publish(OutboxMessage message) {
        String topic = topicResolver.topicFor(message.eventType());
        ProducerRecord<String, String> record = new ProducerRecord<>(
                topic, message.aggregateId(), message.payloadJson());
        // eventId enables consumer idempotency; correlationId/schemaSubject support tracing and contract checks.
        Map<String, String> headers = parseHeaders(message.headersJson());
        record.headers().add("eventId", message.eventId().toString().getBytes(StandardCharsets.UTF_8));
        record.headers().add("eventType", message.eventType().getBytes(StandardCharsets.UTF_8));
        for (Map.Entry<String, String> entry : headers.entrySet()) {
            record.headers().add(entry.getKey(), entry.getValue().getBytes(StandardCharsets.UTF_8));
        }
        try {
            var metadata = producer.send(record).get(properties.getSendTimeoutMs(), TimeUnit.MILLISECONDS);
            log.info("Published event {} type={} topic={} partition={} offset={}",
                    message.eventId(), message.eventType(), topic, metadata.partition(), metadata.offset());
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Interrupted while publishing outbox event " + message.eventId(), ex);
        } catch (ExecutionException | TimeoutException ex) {
            throw new IllegalStateException("Failed to publish outbox event " + message.eventId()
                    + " to topic " + topic + ": " + rootMessage(ex), ex);
        }
    }

    private Map<String, String> parseHeaders(String headersJson) {
        if (headersJson == null || headersJson.isBlank()) {
            return Map.of();
        }
        try {
            Map<String, String> parsed = objectMapper.readValue(headersJson, HEADER_MAP);
            return parsed == null ? Map.of() : parsed;
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Outbox headers are not valid JSON", ex);
        }
    }

    private static String rootMessage(Throwable error) {
        Throwable current = error;
        while (current.getCause() != null) {
            current = current.getCause();
        }
        return current.getMessage() == null ? current.getClass().getSimpleName() : current.getMessage();
    }
}
```

### File 22.10: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxMessage.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxMessage.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxMessage.java`

Status: `NEW` — Internal relay projection record containing outbox row id, eventId, eventType, aggregateId, payload JSON, headers JSON, createdAt and attempts.

```java
package com.example.ecommerce.inventory.outbox;

import java.time.Instant;
import java.util.UUID;

// Internal relay projection only; never exposed through HTTP APIs.
public record OutboxMessage(
        UUID id,
        UUID eventId,
        String eventType,
        String aggregateId,
        String payloadJson,
        String headersJson,
        Instant createdAt,
        int attempts) {
}
```

### File 22.11: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryOutboxRelayIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryOutboxRelayIntegrationTests.java`

Full application-repository-relative path: `services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryOutboxRelayIntegrationTests.java`

Status: `NEW` — Real PostgreSQL 18.7 + real Kafka 4.4.0 integration test for `inventory.stock.reserved.v1` on `ecom.inventory.v1`: publishes, asserts key/headers/contract, verifies published_at, verifies failure attempts/dead-letter at maxAttempts=2, verifies no republish.

```java
package com.example.ecommerce.inventory;

import com.example.ecommerce.inventory.outbox.InventoryOutboxRelay;
import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import org.apache.kafka.clients.consumer.ConsumerConfig;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.ConsumerRecords;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Timestamp;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.NONE,
        properties = "ecommerce.outbox.kafka.scheduling-enabled=false")
class InventoryOutboxRelayIntegrationTests {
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
                    new PortBinding(Ports.Binding.bindIpAndPort("127.0.0.1", KAFKA_PORT),
                            ExposedPort.tcp(9092))));
            setWaitStrategy(Wait.forListeningPort().withStartupTimeout(Duration.ofSeconds(90)));
        }
    }

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));
    static final KafkaContainer KAFKA = new KafkaContainer();

    static {
        POSTGRES.start();
        KAFKA.start();
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.outbox.kafka.bootstrap-servers", () -> "127.0.0.1:" + KAFKA_PORT);
        registry.add("ecommerce.outbox.kafka.max-attempts", () -> "2");
        registry.add("ecommerce.outbox.kafka.batch-size", () -> "20");
        registry.add("ecommerce.outbox.kafka.send-timeout-ms", () -> "10000");
    }

    @AfterAll
    static void stopContainers() {
        KAFKA.close();
        POSTGRES.close();
    }

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    InventoryOutboxRelay relay;

    @Autowired
    ObjectMapper objectMapper;

    @Test
    void relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() throws Exception {
        Instant now = Instant.parse("2026-12-16T10:00:00Z");
        UUID validId = UUID.randomUUID();
        UUID validEventId = UUID.randomUUID();
        Object payload = objectMapper.readTree("""
                {"reservationId": "res_relay_1", "orderId": "ord_relay_1", "sku": "SKU-RELAY-1", "quantity": 1, "status": "HELD"}
                """);
        String envelope = envelope(validEventId, "inventory.stock.reserved.v1", "inventory-service", "Inventory",
                "res_relay_1", "ecom.inventory.v1-inventory.stock.reserved.v1-value", "corr-relay-1", now, payload);
        Map<String, String> headers = Map.of("eventType", "inventory.stock.reserved.v1",
                "correlationId", "corr-relay-1", "schemaSubject", "ecom.inventory.v1-inventory.stock.reserved.v1-value");
        insertOutbox(validId, validEventId, "inventory.stock.reserved.v1", "res_relay_1", envelope,
                objectMapper.writeValueAsString(headers), now);

        UUID failingId = UUID.randomUUID();
        UUID failingEventId = UUID.randomUUID();
        String failingEnvelope = envelope(failingEventId, "bogus.event.v1", "inventory-service", "Inventory",
                "res_relay_1", "bogus-value", "corr-relay-2", now, Map.of("value", "x"));
        insertOutbox(failingId, failingEventId, "bogus.event.v1", "res_relay_1", failingEnvelope,
                "{}", now);

        InventoryOutboxRelay.RelayResult first = relay.relayDueEvents();
        assertEquals(2, first.processed(), first.toString());
        assertEquals(1, first.published(), first.toString());
        assertEquals(1, first.failed(), first.toString());

        ConsumerRecord<String, String> record = awaitRecord("ecom.inventory.v1", "res_relay_1");
        assertEquals("res_relay_1", record.key());
        assertNotNull(record.headers().lastHeader("eventId"));
        assertNotNull(record.headers().lastHeader("eventType"));
        assertNotNull(record.headers().lastHeader("schemaSubject"));
        assertNotNull(record.headers().lastHeader("correlationId"));
        assertEquals(validEventId.toString(),
                new String(record.headers().lastHeader("eventId").value(), StandardCharsets.UTF_8));
        assertContractEnvelope(objectMapper, record.value(), "inventory.stock.reserved.v1", "ecom.inventory.v1-inventory.stock.reserved.v1-value");

        Map<String, Object> published = jdbcTemplate.queryForMap(
                "SELECT published_at, attempts, last_error FROM outbox WHERE id = ?", validId);
        assertNotNull(published.get("published_at"));
        assertEquals(0, ((Number) published.get("attempts")).intValue());
        assertNull(published.get("last_error"));

        Map<String, Object> failed = jdbcTemplate.queryForMap(
                "SELECT published_at, attempts, last_error FROM outbox WHERE id = ?", failingId);
        assertNull(failed.get("published_at"));
        assertEquals(1, ((Number) failed.get("attempts")).intValue());
        assertTrue(failed.get("last_error").toString().contains("No Kafka topic mapping"));

        InventoryOutboxRelay.RelayResult second = relay.relayDueEvents();
        assertEquals(1, second.processed(), second.toString());
        assertEquals(0, second.published(), second.toString());
        assertEquals(1, second.failed(), second.toString());
        Map<String, Object> deadLettered = jdbcTemplate.queryForMap(
                "SELECT published_at, attempts, last_error FROM outbox WHERE id = ?", failingId);
        assertNull(deadLettered.get("published_at"));
        assertEquals(2, ((Number) deadLettered.get("attempts")).intValue());
        assertTrue(deadLettered.get("last_error").toString().contains("No Kafka topic mapping"));

        InventoryOutboxRelay.RelayResult third = relay.relayDueEvents();
        assertEquals(0, third.processed(), third.toString());
        assertEquals(0, third.published(), third.toString());
        assertEquals(0, third.failed(), third.toString());
    }

    private void insertOutbox(UUID id, UUID eventId, String eventType, String aggregateId,
                              String payloadJson, String headersJson, Instant createdAt) {
        jdbcTemplate.update("""
                INSERT INTO outbox (id, event_id, event_type, aggregate_id, payload, headers, created_at)
                VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                """, id, eventId, eventType, aggregateId, payloadJson, headersJson,
                Timestamp.from(createdAt));
    }

    private String envelope(UUID eventId, String eventType, String producer, String aggregateType,
                            String aggregateId, String schemaSubject, String correlationId,
                            Instant occurredAt, Object payload) {
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", occurredAt.toString());
        envelope.put("producer", producer);
        envelope.put("aggregateType", aggregateType);
        envelope.put("aggregateId", aggregateId);
        envelope.put("correlationId", correlationId);
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        return objectMapper.writeValueAsString(envelope);
    }

    private static ConsumerRecord<String, String> awaitRecord(String topic, String key) {
        Properties config = new Properties();
        config.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ConsumerConfig.GROUP_ID_CONFIG, "outbox-relay-test-" + UUID.randomUUID());
        config.put(ConsumerConfig.AUTO_OFFSET_RESET_CONFIG, "earliest");
        config.put(ConsumerConfig.ENABLE_AUTO_COMMIT_CONFIG, "false");
        config.put(ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        config.put(ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        try (KafkaConsumer<String, String> consumer = new KafkaConsumer<>(config)) {
            consumer.subscribe(List.of(topic));
            long deadline = System.nanoTime() + Duration.ofSeconds(30).toNanos();
            while (System.nanoTime() < deadline) {
                ConsumerRecords<String, String> records = consumer.poll(Duration.ofMillis(500));
                for (ConsumerRecord<String, String> record : records) {
                    if (key.equals(record.key())) {
                        return record;
                    }
                }
            }
        }
        throw new AssertionError("No Kafka record found for key " + key + " on topic " + topic);
    }

    private static void assertContractEnvelope(
            ObjectMapper mapper, String json, String eventType, String subject) throws Exception {
        JsonNode envelope = mapper.readTree(json);
        Path schemaPath = Path.of("../../contracts/schemas/events/" + eventType + ".schema.json");
        assertTrue(Files.isRegularFile(schemaPath), "Missing contract schema " + schemaPath.toAbsolutePath());
        JsonNode schema = mapper.readTree(Files.readString(schemaPath));
        for (JsonNode required : schema.get("required")) {
            assertTrue(envelope.has(required.asString()), "Missing envelope field " + required.asString());
        }
        assertEquals(eventType, envelope.get("eventType").asString());
        assertEquals(subject, envelope.get("schemaSubject").asString());
        assertEquals(1, envelope.get("eventVersion").asInt());
        assertEquals("inventory-service", envelope.get("producer").asString());
        JsonNode payload = envelope.get("payload");
        for (JsonNode required : schema.get("properties").get("payload").get("required")) {
            assertTrue(payload.has(required.asString()), "Missing payload field " + required.asString());
        }
    }
}
```

### File 22.12: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java`

Full application-repository-relative path: `services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java`

Status: `UPDATED` — Adds scheduling disabled test property only; existing API/security/idempotency assertions unchanged.

```java
package com.example.ecommerce.inventory;

import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = "ecommerce.outbox.kafka.scheduling-enabled=false")
class InventoryServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "inventory-proof";
    private static final String AUDIENCE = "inventory-service";
    private static final String ADMIN_USER = "admin_synthetic";

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

    private static final class KeycloakContainer extends GenericContainer<KeycloakContainer> {
        KeycloakContainer() {
            super(DockerImageName.parse(KEYCLOAK_IMAGE));
            addEnv("KC_BOOTSTRAP_ADMIN_USERNAME", "admin");
            addEnv("KC_BOOTSTRAP_ADMIN_PASSWORD", "admin");
            setCommand("start-dev");
            addExposedPort(8080);
            setWaitStrategy(Wait.forLogMessage(".*Listening on: http://0.0.0.0:8080.*", 1)
                    .withStartupTimeout(Duration.ofSeconds(120)));
        }
    }

    static KeycloakContainer KEYCLOAK = new KeycloakContainer();
    static String adminToken;
    static String readerToken;
    static String writerToken;
    static String wrongAudienceToken;

    static {
        KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(command -> {
            command.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIp("127.0.0.1"), ExposedPort.tcp(8080)));
        });
        POSTGRES.start();
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String adminAccessToken = masterAdminToken();
        createRealm(adminAccessToken);
        createClientScope(adminAccessToken, "inventory.read");
        createClientScope(adminAccessToken, "inventory.write");
        createClient(adminAccessToken, AUDIENCE, true, List.of("inventory.read", "inventory.write"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_USER, "admin-pass");
        createUser(adminAccessToken, "reader_user", "reader-pass");
        createUser(adminAccessToken, "writer_user", "writer-pass");
        adminToken = passwordToken(AUDIENCE, ADMIN_USER, "admin-pass",
                "openid inventory.read inventory.write");
        readerToken = passwordToken(AUDIENCE, "reader_user", "reader-pass", "openid inventory.read");
        writerToken = passwordToken(AUDIENCE, "writer_user", "writer-pass", "openid inventory.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_USER, "admin-pass", "openid");
    }

    @DynamicPropertySource
    static void datasourceAndSecurityProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.security.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
        registry.add("ecommerce.security.audience", () -> AUDIENCE);
    }

    @AfterAll
    static void stopContainers() {
        KEYCLOAK.close();
        POSTGRES.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void adjustmentReservationCommitLifecycleAndIdempotencyWork() throws Exception {
        HttpResponse<String> adjust = post("/v1/inventory/adjustments", "adj-life-1", "corr-adj-1", """
                {"sku":"SKU-LIFE-1","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """);
        assertEquals(200, adjust.statusCode(), adjust.body());
        assertEquals("SKU-LIFE-1", JsonPath.read(adjust.body(), "$.sku"));
        assertEquals(10, ((Number) JsonPath.read(adjust.body(), "$.onHandQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(adjust.body(), "$.reservedQuantity")).intValue());
        assertEquals(10, ((Number) JsonPath.read(adjust.body(), "$.availableQuantity")).intValue());
        assertEquals("corr-adj-1", adjust.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> adjustReplay = post("/v1/inventory/adjustments", "adj-life-1", "corr-adj-2", """
                {"sku":"SKU-LIFE-1","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """);
        assertEquals(200, adjustReplay.statusCode(), adjustReplay.body());
        assertEquals(10, ((Number) JsonPath.read(adjustReplay.body(), "$.onHandQuantity")).intValue());

        HttpResponse<String> adjustConflict = post("/v1/inventory/adjustments", "adj-life-1", "corr-adj-3", """
                {"sku":"SKU-LIFE-1","delta":99,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """);
        assertEquals(409, adjustConflict.statusCode(), adjustConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(adjustConflict.body(), "$.code"));

        HttpResponse<String> reserve = post("/v1/inventory/reservations", "res-life-1", "corr-res-1", """
                {"orderId":"ord_life_1","lines":[{"sku":"SKU-LIFE-1","quantity":3}]}
                """);
        assertEquals(201, reserve.statusCode(), reserve.body());
        String reservationId = JsonPath.read(reserve.body(), "$.reservationId");
        assertTrue(reservationId.startsWith("res_"));
        assertEquals("HELD", JsonPath.read(reserve.body(), "$.status"));
        assertNotNull(JsonPath.read(reserve.body(), "$.expiresAt"));

        HttpResponse<String> stockAfterReserve = get("/v1/inventory/SKU-LIFE-1");
        assertEquals(200, stockAfterReserve.statusCode(), stockAfterReserve.body());
        assertEquals(10, ((Number) JsonPath.read(stockAfterReserve.body(), "$.onHandQuantity")).intValue());
        assertEquals(3, ((Number) JsonPath.read(stockAfterReserve.body(), "$.reservedQuantity")).intValue());
        assertEquals(7, ((Number) JsonPath.read(stockAfterReserve.body(), "$.availableQuantity")).intValue());

        HttpResponse<String> reserveReplay = post("/v1/inventory/reservations", "res-life-1", "corr-res-2", """
                {"orderId":"ord_life_1","lines":[{"sku":"SKU-LIFE-1","quantity":3}]}
                """);
        assertEquals(201, reserveReplay.statusCode(), reserveReplay.body());
        assertEquals(reservationId, JsonPath.read(reserveReplay.body(), "$.reservationId"));
        assertEquals(3, ((Number) JsonPath.read(get("/v1/inventory/SKU-LIFE-1").body(),
                "$.reservedQuantity")).intValue());

        HttpResponse<String> reserveConflict = post("/v1/inventory/reservations", "res-life-1", "corr-res-3", """
                {"orderId":"ord_life_1","lines":[{"sku":"SKU-LIFE-1","quantity":4}]}
                """);
        assertEquals(409, reserveConflict.statusCode(), reserveConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(reserveConflict.body(), "$.code"));

        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE event_type = 'inventory.stock.adjusted.v1' AND aggregate_id = 'SKU-LIFE-1'
                """, Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE event_type = 'inventory.stock.reserved.v1' AND aggregate_id = ?
                """, Integer.class, reservationId));
        String reservedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox WHERE aggregate_id = ? AND event_type = 'inventory.stock.reserved.v1'
                """, String.class, reservationId);
        assertTrue(reservedPayload.contains("SKU-LIFE-1"));
        assertTrue(reservedPayload.contains("ord_life_1"));

        HttpResponse<String> commit = postNoBody("/v1/inventory/reservations/" + reservationId + "/commit",
                "commit-life-1", "corr-commit-1");
        assertEquals(200, commit.statusCode(), commit.body());
        assertEquals("COMMITTED", JsonPath.read(commit.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(commit.body(), "$.version")).longValue());
        HttpResponse<String> stockAfterCommit = get("/v1/inventory/SKU-LIFE-1");
        assertEquals(7, ((Number) JsonPath.read(stockAfterCommit.body(), "$.onHandQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(stockAfterCommit.body(), "$.reservedQuantity")).intValue());
        assertEquals(7, ((Number) JsonPath.read(stockAfterCommit.body(), "$.availableQuantity")).intValue());

        HttpResponse<String> commitReplay = postNoBody("/v1/inventory/reservations/" + reservationId + "/commit",
                "commit-life-2", "corr-commit-2");
        assertEquals(200, commitReplay.statusCode(), commitReplay.body());
        assertEquals("COMMITTED", JsonPath.read(commitReplay.body(), "$.status"));

        HttpResponse<String> releaseCommitted = delete("/v1/inventory/reservations/" + reservationId + "?reason=CUSTOMER_CANCELLED",
                "release-life-1", "corr-release-1");
        assertEquals(409, releaseCommitted.statusCode(), releaseCommitted.body());
        assertEquals("RESERVATION_STATE_CONFLICT", JsonPath.read(releaseCommitted.body(), "$.code"));
    }

    @Test
    void releaseRestoresAvailabilityAndIsIdempotent() throws Exception {
        assertEquals(200, post("/v1/inventory/adjustments", "adj-release-1", "corr-adj-release-1", """
                {"sku":"SKU-REL-1","delta":5,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """).statusCode());
        HttpResponse<String> reserve = post("/v1/inventory/reservations", "res-release-1", "corr-res-release-1", """
                {"orderId":"ord_release_1","lines":[{"sku":"SKU-REL-1","quantity":2}]}
                """);
        assertEquals(201, reserve.statusCode(), reserve.body());
        String reservationId = JsonPath.read(reserve.body(), "$.reservationId");

        HttpResponse<String> release = delete("/v1/inventory/reservations/" + reservationId
                + "?reason=CUSTOMER_CANCELLED", "release-action-1", "corr-release-action-1");
        assertEquals(200, release.statusCode(), release.body());
        assertEquals("RELEASED", JsonPath.read(release.body(), "$.status"));
        assertEquals(5, ((Number) JsonPath.read(get("/v1/inventory/SKU-REL-1").body(),
                "$.onHandQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(get("/v1/inventory/SKU-REL-1").body(),
                "$.reservedQuantity")).intValue());

        HttpResponse<String> replay = delete("/v1/inventory/reservations/" + reservationId
                + "?reason=CUSTOMER_CANCELLED", "release-action-2", "corr-release-action-2");
        assertEquals(200, replay.statusCode(), replay.body());
        assertEquals("RELEASED", JsonPath.read(replay.body(), "$.status"));
        assertEquals(0, ((Number) JsonPath.read(get("/v1/inventory/SKU-REL-1").body(),
                "$.reservedQuantity")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE event_type = 'inventory.stock.released.v1' AND aggregate_id = ?
                """, Integer.class, reservationId));
        String releasedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE event_type = 'inventory.stock.released.v1' AND aggregate_id = ?
                """, String.class, reservationId);
        assertTrue(releasedPayload.contains("CUSTOMER_CANCELLED"));
    }

    @Test
    void validationUnknownStockInsufficientStockAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/inventory/reservations"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"orderId":"ord_x","lines":[{"sku":"SKU-X","quantity":1}]}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));

        HttpResponse<String> invalid = post("/v1/inventory/reservations", "res-invalid-1", "corr-invalid-1", """
                {"orderId":"","lines":[]}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> unknown = post("/v1/inventory/reservations", "res-unknown-1", "corr-unknown-1", """
                {"orderId":"ord_unknown_1","lines":[{"sku":"SKU-MISSING","quantity":1}]}
                """);
        assertEquals(404, unknown.statusCode(), unknown.body());
        assertEquals("STOCK_ITEM_NOT_FOUND", JsonPath.read(unknown.body(), "$.code"));

        assertEquals(200, post("/v1/inventory/adjustments", "adj-ins-1", "corr-adj-ins-1", """
                {"sku":"SKU-INS-1","delta":3,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """).statusCode());
        HttpResponse<String> tooMuch = post("/v1/inventory/reservations", "res-ins-1", "corr-res-ins-1", """
                {"orderId":"ord_ins_1","lines":[{"sku":"SKU-INS-1","quantity":4}]}
                """);
        assertEquals(409, tooMuch.statusCode(), tooMuch.body());
        assertEquals("INSUFFICIENT_STOCK", JsonPath.read(tooMuch.body(), "$.code"));

        HttpResponse<String> reserve = post("/v1/inventory/reservations", "res-ins-2", "corr-res-ins-2", """
                {"orderId":"ord_ins_2","lines":[{"sku":"SKU-INS-1","quantity":2}]}
                """);
        assertEquals(201, reserve.statusCode(), reserve.body());
        HttpResponse<String> badAdjust = post("/v1/inventory/adjustments", "adj-ins-2", "corr-adj-ins-2", """
                {"sku":"SKU-INS-1","delta":-2,"reason":"DAMAGE","actorRef":"admin_synthetic"}
                """);
        assertEquals(409, badAdjust.statusCode(), badAdjust.body());
        assertEquals("INSUFFICIENT_STOCK", JsonPath.read(badAdjust.body(), "$.code"));

        HttpResponse<String> notFoundStock = get("/v1/inventory/SKU-MISSING");
        assertEquals(404, notFoundStock.statusCode(), notFoundStock.body());
        assertEquals("STOCK_ITEM_NOT_FOUND", JsonPath.read(notFoundStock.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("inventory-service"));
    }

    @Test
    void concurrentReservationsDoNotOversell() throws Exception {
        assertEquals(200, post("/v1/inventory/adjustments", "adj-conc-1", "corr-adj-conc-1", """
                {"sku":"SKU-CONC-1","delta":1,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """).statusCode());

        CountDownLatch ready = new CountDownLatch(2);
        CountDownLatch start = new CountDownLatch(1);
        try (ExecutorService executor = Executors.newFixedThreadPool(2)) {
            List<Future<Integer>> futures = new ArrayList<>();
            for (int i = 0; i < 2; i++) {
                int index = i;
                futures.add(executor.submit(() -> {
                    ready.countDown();
                    start.await();
                    HttpResponse<String> response = post("/v1/inventory/reservations",
                            "res-conc-" + index, "corr-conc-" + index, """
                                    {"orderId":"ord_conc_%d","lines":[{"sku":"SKU-CONC-1","quantity":1}]}
                                    """.formatted(index));
                    return response.statusCode();
                }));
            }
            ready.await();
            start.countDown();
            int created = 0;
            int conflicts = 0;
            for (Future<Integer> future : futures) {
                int status = future.get();
                if (status == 201) {
                    created++;
                } else if (status == 409) {
                    conflicts++;
                }
            }
            assertEquals(1, created);
            assertEquals(1, conflicts);
        }
        HttpResponse<String> stock = get("/v1/inventory/SKU-CONC-1");
        assertEquals(1, ((Number) JsonPath.read(stock.body(), "$.onHandQuantity")).intValue());
        assertEquals(1, ((Number) JsonPath.read(stock.body(), "$.reservedQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(stock.body(), "$.availableQuantity")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM reservation_lines WHERE sku = 'SKU-CONC-1'
                """, Integer.class));
    }

    @Test
    void securityEnforcesJwtAudienceScopesAndAdjustmentActorIntegrity() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/inventory/SKU-SEC-1"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/inventory/SKU-SEC-1", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/inventory/SKU-SEC-1", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> adminAdjust = postWithToken("/v1/inventory/adjustments", "adj-sec-1",
                adminToken, "corr-sec-adm-1", """
                        {"sku":"SKU-SEC-1","delta":20,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                        """);
        assertEquals(200, adminAdjust.statusCode(), adminAdjust.body());
        assertEquals(20, ((Number) JsonPath.read(adminAdjust.body(), "$.onHandQuantity")).intValue());

        HttpResponse<String> readerGet = getWithToken("/v1/inventory/SKU-SEC-1", readerToken);
        assertEquals(200, readerGet.statusCode(), readerGet.body());
        HttpResponse<String> readerAdjust = postWithToken("/v1/inventory/adjustments", "adj-sec-reader",
                readerToken, "corr-sec-reader", """
                        {"sku":"SKU-SEC-1","delta":1,"reason":"RESTOCK","actorRef":"reader_user"}
                        """);
        assertEquals(403, readerAdjust.statusCode(), readerAdjust.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerAdjust.body(), "$.code"));
        HttpResponse<String> readerReserve = postWithToken("/v1/inventory/reservations", "res-sec-reader",
                readerToken, "corr-sec-reader-res", """
                        {"orderId":"ord_sec_reader","lines":[{"sku":"SKU-SEC-1","quantity":1}]}
                        """);
        assertEquals(403, readerReserve.statusCode(), readerReserve.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerReserve.body(), "$.code"));

        HttpResponse<String> writerAdjust = postWithToken("/v1/inventory/adjustments", "adj-sec-writer",
                writerToken, "corr-sec-writer", """
                        {"sku":"SKU-SEC-1","delta":5,"reason":"RESTOCK","actorRef":"writer_user"}
                        """);
        assertEquals(200, writerAdjust.statusCode(), writerAdjust.body());
        assertEquals(25, ((Number) JsonPath.read(writerAdjust.body(), "$.onHandQuantity")).intValue());
        HttpResponse<String> writerGet = getWithToken("/v1/inventory/SKU-SEC-1", writerToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));

        HttpResponse<String> spoofed = postWithToken("/v1/inventory/adjustments", "adj-sec-spoof",
                adminToken, "corr-sec-spoof", """
                        {"sku":"SKU-SEC-1","delta":1,"reason":"RESTOCK","actorRef":"another_actor"}
                        """);
        assertEquals(403, spoofed.statusCode(), spoofed.body());
        assertEquals("FORBIDDEN", JsonPath.read(spoofed.body(), "$.code"));
        assertEquals(25, ((Number) JsonPath.read(
                getWithToken("/v1/inventory/SKU-SEC-1", adminToken).body(), "$.onHandQuantity")).intValue());

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return postWithToken(path, idempotencyKey, adminToken, correlationId, body);
    }

    private HttpResponse<String> postWithToken(
            String path, String idempotencyKey, String token, String correlationId, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> postNoBody(String path, String idempotencyKey, String correlationId)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Authorization", "Bearer " + adminToken)
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.noBody())
                .build());
    }

    private HttpResponse<String> delete(String path, String idempotencyKey, String correlationId) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Authorization", "Bearer " + adminToken)
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .DELETE()
                .build());
    }

    private HttpResponse<String> get(String path) throws Exception {
        return getWithToken(path, adminToken);
    }

    private HttpResponse<String> getWithToken(String path, String token) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(10))
                .GET();
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> send(HttpRequest request) throws Exception {
        return client.send(request, HttpResponse.BodyHandlers.ofString());
    }
    private static String keycloakBase() {
        return "http://127.0.0.1:" + KEYCLOAK.getMappedPort(8080);
    }

    private static HttpResponse<String> sendStatic(HttpRequest request) throws Exception {
        try (HttpClient staticClient = HttpClient.newHttpClient()) {
            return staticClient.send(request, HttpResponse.BodyHandlers.ofString());
        }
    }

    private static String masterAdminToken() throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/master/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "grant_type=password&client_id=admin-cli&username=admin&password=admin"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static void createRealm(String token) throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "{\"realm\":\"" + REALM + "\",\"enabled\":true}"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClientScope(String token, String scopeName) throws Exception {
        String body = """
                {"name":"%s","description":"Inventory API scope %s","protocol":"openid-connect",
                 "attributes":{"include.in.token.scope":"true","display.on.consent.screen":"false"}}
                """.formatted(scopeName, scopeName);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/client-scopes"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClient(
            String token, String clientId, boolean withAudience, List<String> optionalScopes)
            throws Exception {
        String scopesJson = optionalScopes.stream()
                .map(scope -> "\"" + scope + "\"")
                .collect(java.util.stream.Collectors.joining(","));
        String mappers = withAudience
                ? """
                  "protocolMappers":[
                   {"name":"inventory-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}},
                   {"name":"actor-ref","protocol":"openid-connect",
                    "protocolMapper":"oidc-usermodel-property-mapper",
                    "config":{"user.attribute":"username","claim.name":"actor_ref",
                    "jsonType.label":"String","access.token.claim":"true","id.token.claim":"false"}}
                  ],
                  """.formatted(AUDIENCE)
                : "";
        String body = """
                {"clientId":"%s","enabled":true,"publicClient":true,
                 "directAccessGrantsEnabled":true,"standardFlowEnabled":false,
                 "protocol":"openid-connect",
                 "optionalClientScopes":[%s],
                 %s
                 "fullScopeAllowed":true}
                """.formatted(clientId, scopesJson, mappers);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/clients"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createUser(String token, String username, String password) throws Exception {
        String body = """
                {"username":"%s","enabled":true,"email":"%s@example.invalid",
                 "firstName":"Synthetic","lastName":"User","emailVerified":true,
                 "credentials":[{"type":"password","value":"%s","temporary":false}]}
                """.formatted(username, username, password);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/users"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static String passwordToken(
            String clientId, String username, String password, String scope) throws Exception {
        String form = "grant_type=password&client_id=" + encode(clientId)
                + "&username=" + encode(username)
                + "&password=" + encode(password)
                + "&scope=" + encode(scope);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/" + REALM + "/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static String encode(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

}
```

### File 22.13: `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle.lockfile`

Full application-repository-relative path: `services/inventory-service/gradle.lockfile`

Status: `GENERATED` — Gradle dependency lock regenerated by `--write-locks` for Kafka clients and transitive dependencies; never edit manually.

```text
# This is a Gradle generated file for dependency locking.
# Manual edits can break the build and are not advised.
# This file is expected to be part of source control.
# To regenerate this file, run: ./gradlew :dependencies --write-locks
at.yawk.lz4:lz4-java:1.11.2=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
biz.aQute.bnd:biz.aQute.bnd.annotation:7.1.0=compileClasspath,testCompileClasspath
ch.qos.logback:logback-classic:1.6.6=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
ch.qos.logback:logback-core:1.6.6=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml.jackson.core:jackson-annotations:2.21=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml:classmate:1.8.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-api:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-transport-zerodep:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-transport:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.luben:zstd-jni:1.5.7-17=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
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
com.vaadin.external.google:android-json:0.0.20131108.vaadin1=testCompileClasspath,testRuntimeClasspath
com.zaxxer:HikariCP:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
commons-beanutils:commons-beanutils:1.11.0=checkstyle
commons-codec:commons-codec:1.22.1=testCompileClasspath,testRuntimeClasspath
commons-collections:commons-collections:3.2.2=checkstyle
commons-io:commons-io:2.20.0=testCompileClasspath,testRuntimeClasspath
commons-logging:commons-logging:1.4.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
info.picocli:picocli:4.7.7=checkstyle
io.micrometer:micrometer-commons:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-core:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-jakarta9:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-observation:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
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
org.apache.commons:commons-compress:1.28.0=testCompileClasspath,testRuntimeClasspath
org.apache.commons:commons-lang3:3.21.0=testCompileClasspath,testRuntimeClasspath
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
org.javassist:javassist:3.28.0-GA=checkstyle
org.jboss.logging:jboss-logging:3.6.3.Final=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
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
org.objenesis:objenesis:3.3=testRuntimeClasspath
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
org.skyscreamer:jsonassert:1.5.3=testCompileClasspath,testRuntimeClasspath
org.slf4j:jul-to-slf4j:2.0.20=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.slf4j:slf4j-api:2.0.20=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.slf4j:slf4j-simple:2.0.20=checkstyle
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
org.xerial.snappy:snappy-java:1.1.10.7=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.xmlresolver:xmlresolver:6.1.0=checkstyle
org.xmlunit:xmlunit-core:2.14.0=testCompileClasspath,testRuntimeClasspath
org.yaml:snakeyaml:2.7=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-core:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-databind:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson:jackson-bom:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
empty=annotationProcessor,developmentOnly,testAndDevelopmentOnly,testAnnotationProcessor
```

---

## Production impact, situation-based choices, pros/cons and warnings

('| Choice | Situation | Pros | Cons / production impact |\n|---|---|---|---|\n| PostgreSQL outbox poll with `FOR UPDATE SKIP LOCKED` inside relay transaction | Multiple service instances can poll same outbox table | Instances claim disjoint rows; no duplicate publish between concurrent pollers while transaction holds row locks | Row locks held during synchronous Kafka send; long broker outage can hold locks until send timeout; keep batch small and timeout bounded |\n| Attempts + last_error without separate DLQ table | Existing `outbox` schema already has `attempts` and `last_error` from first slices | No migration needed; operators can query attempts >= maxAttempts | No dedicated dead-letter metadata/table or alert; production slice should add dead-letter table/metric and replay command |\n| Synchronous Kafka send + mark published | Need at-least-once durability | Published_at set only after ack; failure increments attempts | Crash after ack before commit can redeliver; consumers must dedupe by eventId |\n| Idempotent producer acks=all | Broker retries/outages | Durable and retry-safe within producer session | Not exactly-once across sessions; client id uniqueness and observability required |\n| Scheduled poll interval/batch limits | Continuous near-real-time relay | Simple operation, bounded cycle cost | Polling adds latency (up to poll interval) and DB load; tune per environment and monitor lag |\n| Event-specific topic mapping and schemas | Service emits several event types to one domain topic | Clear ownership and contract subjects | Adding a new event type requires contract reference + topic mapping review |',)

### Warnings — what NOT to implement wrongly

1. Do **not** remove `FOR UPDATE SKIP LOCKED` or make `relayDueEvents()` non-transactional; without the lock, multiple relay instances can publish the same row concurrently.
2. Do **not** widen the transaction to include long external calls or to swallow DB errors silently; current design bounds send timeout and batch size. For high throughput, add a lease/dead-letter table and metrics in a new numbered slice rather than editing applied code.
3. Do **not** mark a row published before Kafka ack or commit offsets on failure; that loses events.
4. Do **not** treat `attempts >= maxAttempts` as deleted; rows remain for operator reconciliation/replay. Never auto-clear `last_error` without a replay decision.
5. Do **not** emit `inventory.stock.reserved.v1` or other `inventory` events with card data/raw PII/untrusted document content; keep payloads aligned with `contracts/schemas/events/`.
6. Do **not** bypass the outbox by publishing in service code after commit; outbox+DB transaction is the atomicity boundary.
7. Do **not** disable security/JWT or use local credentials in production; this slice changes only event relay plumbing.
8. Do **not** run tests with Kafka fixed port 19092 concurrently across Gradle invocations; run root `build-all.sh` sequentially or give each CI job isolated Docker/port namespace in a future CI hardening slice.

## Validation commands, tests and actual evidence

### Environment/tooling

- JDK: OpenJDK 21.0.13.1 (`$(/usr/libexec/java_home -v 21)`), Gradle wrapper 9.9.4, Spring Boot 4.2.0.
- No mocks: real Apache Kafka 4.4.0 pinned image `apache/kafka@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f`; real PostgreSQL 18.7; real DynamoDB Local pinned `amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86` where applicable; real MinIO pinned where applicable. Keycloak 26.8.2 is used by pre-existing security integration tests.
- Contracts source of truth: `contracts/schemas/events/*.schema.json` from reference `19`; relay/consumer tests read and assert those contract schemas and real Kafka topic keys/headers/values.

### Per-service build/test command actually run

```bash
cd "$APP_ROOT"
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
cd services/inventory-service
./gradlew --no-daemon --console=plain --write-locks clean build
```

- New relay integration test passed with real PostgreSQL 18.7 + real Kafka 4.4.0 + real contract schema read from `contracts/schemas/events/`.
- Existing `InventoryServiceIntegrationTests` and status/unit tests passed unchanged in behavior (only scheduling test property added).
- Test inserts a valid `inventory.stock.reserved.v1` envelope and a deliberately unknown `bogus.event.v1` row, verifies published row (`published_at` set, attempts 0, last_error null), consumed Kafka key/headers/contract, failure row attempts=1/2 with `No Kafka topic mapping` error, third cycle processes 0 due rows (maxAttempts=2), no duplicate publish.

### Actual final test result (root `./scripts/build-all.sh` run on 2026-12-16)

```text
Final root build `./scripts/build-all.sh`: `inventory-service` BUILD SUCCESSFUL including `InventoryOutboxRelayIntegrationTests` and all existing `InventoryServiceIntegrationTests`. ECJ 0 warnings/0 errors; contracts+wrappers passed.
BUILD SUCCESSFUL for all 8 services (ROOT_RC=0)
```

### Explicit ECJ resource/unused audit actually run

```bash
ECJ='/Users/debajitraha/.vscode/extensions/redhat.java-1.59.0-darwin-arm64/server/plugins/org.eclipse.jdt.core.compiler.batch_3.47.100.v20261201-0841.jar'
# For each changed service, test runtime classpath was printed with a temporary Gradle init script,
# then main+test sources were compiled with:
java -jar "$ECJ" -21 -proc:none -cp <test-runtime-classpath> -d <temp-out> \
  -warn:+resource,+unused $(find src/main/java src/test/java -name '*.java' | sort)
```

Actual result for changed services `catalog`, `order`, `inventory`, `payment`, `invoice`, `audit`, `notification`:

```text
ECJ_RC_catalog=0
ECJ_RC_order=0
ECJ_RC_inventory=0
ECJ_RC_payment=0
ECJ_RC_invoice=0
ECJ_RC_audit=0
ECJ_RC_notification=0
warnings=0 errors=0
```

No `@SuppressWarnings("resource")` or other warning suppression was added. Gradle compiles with `-Xlint:all -Werror` and Checkstyle `maxWarnings=0`.

### Contracts and wrapper gates actually run

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/verify-contracts.sh
```

Actual result:

```text
OK for all 8 Gradle wrapper properties checksums
OK: 8 OpenAPI 3.1 contracts, 20 JSON schemas, 7 AsyncAPI channels/subjects validated
```

### Honest validation history / corrections made during implementation

- During implementation the relay initially called `markPublished(message.eventId(), ...)` / `markFailed(message.eventId(), ...)` for PostgreSQL rows, but the table primary key is `id` (separate from `event_id`). Integration test caught `published_at` still null; fixed to use `message.id()` and reran successfully. This is an honest correction record.
- Added `FOR UPDATE SKIP LOCKED` plus `@Transactional` on `relayDueEvents()` to make multi-instance polling safe; final root build revalidated all services/tests and ECJ 0 warnings.
- No mocks and no cloud resources were used.

### Cleanup / residual local resources

```bash
docker ps -a --format '{{.Names}} {{.Image}}' | grep -E 'ecom-contracts|kafka|postgres|minio' || true
docker compose -f "$APP_ROOT/contracts/compose.yaml" down -v --remove-orphans
```

Testcontainers containers are closed by `@AfterAll`/Ryuk; no `ecom-contracts` compose containers remain after reference `19` validation. No cloud resource, AWS account, credential, or billing change was made. Container images/volumes may remain in local Docker cache; remove manually only if you want to reclaim local disk.

## Manual local operation (no cloud)

1. Start Kafka locally only (pinned compose from `19` provides Kafka + Schema Registry; services default to `127.0.0.1:19092`):
   ```bash
   cd "$APP_ROOT"
   docker compose -f contracts/compose.yaml up -d kafka
   ```
2. Run the service with required environment overrides for PostgreSQL/DynamoDB/MinIO/Keycloak per earlier references. For this slice the new relay/consumer uses:
   - `KAFKA_BOOTSTRAP_SERVERS` (default `127.0.0.1:19092`)
   - outbox: `KAFKA_OUTBOX_CLIENT_ID`, `OUTBOX_POLL_INTERVAL_MS`, `OUTBOX_INITIAL_DELAY_MS`, `OUTBOX_MAX_ATTEMPTS`, `OUTBOX_BATCH_SIZE`, `OUTBOX_SEND_TIMEOUT_MS`
   - consumer (`26`/`27`): `KAFKA_CONSUMER_CLIENT_ID`, `KAFKA_CONSUMER_GROUP_ID`, `CONSUMER_TOPICS`, `CONSUMER_POLL_INTERVAL_MS`, `CONSUMER_INITIAL_DELAY_MS`, `CONSUMER_MAX_POLL_RECORDS`, `CONSUMER_DLQ_TOPIC`, `CONSUMER_SEND_TIMEOUT_MS`
3. Stop local stack:
   ```bash
   docker compose -f contracts/compose.yaml down -v --remove-orphans
   ```

## Next flow

This slice is `22`. Next reference-creation/apply flow is: **`23-PAYMENT-SERVICE_OUTBOX_RELAY_KAFKA_SLICE_FULL_REFERENCE.md`**. Continue in strict numbered order; do not skip dependencies and do not modify applied references in place. Deployment remains blocked until all mandatory gates pass and a deployment report shows PASS for every required category; no cloud deployment is approved by this document.
