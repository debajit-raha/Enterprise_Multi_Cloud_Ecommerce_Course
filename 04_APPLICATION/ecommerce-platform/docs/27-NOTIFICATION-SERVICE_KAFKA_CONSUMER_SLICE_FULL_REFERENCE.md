# 27 — Notification Service Kafka Consumer Slice Full Reference

> **Reference order:** 27 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/27-NOTIFICATION-SERVICE_KAFKA_CONSUMER_SLICE_FULL_REFERENCE.md`
> **Service/scope:** notification-service Kafka consumer for orders/payments/invoices topics -> existing idempotent `NotificationService.ingest` boundary
> **Slice:** Notification-service Kafka consumer subscribing to `ecom.orders.v1`, `ecom.payments.v1`, `ecom.invoices.v1`, running existing synthetic/template delivery through idempotent `NotificationService.ingest`, writing notification attempt + notification outbox event atomically, and routing poison records to DLQ.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — actual repository contains all files below and final validation passed on 2026-12-16
> **Predecessor references:** `19` contracts foundation; for later slices the immediately preceding numbered outbox/consumer slice
> **Successor in follow-up queue:** `28`–`65` in exact order per roadmap in `SERVICE_REFERENCE_MAP.md`. Next planned flow after 20–27 outbox+consumer is the next numbered service/saga/testing/observability/security/Terraform slices tracked in the map; do not skip dependency slices.
> **Immutability rule:** this document and all earlier numbered `.md` files are immutable after apply. Any later contract/behavior change must be a new numbered reference and a new map log entry.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 27)

**Analogy in plain words:** The post office receives orders/payments/invoices from the mailroom, turns relevant letters into notification attempts once, and sends poison letters to its own DLQ tray so one bad letter does not jam the belt.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Mailroom belt | **Kafka consumer for orders/payments/invoices topics** | Turns business events into notification attempts asynchronously. | Notifications never triggered. |
| One notice per letter ID | **NotificationService.ingest eventId dedup** | Duplicate Kafka delivery is ignored. | Duplicate customer notices. |
| Unsupported/poison tray | **ignored unsupported types + DLQ for bad JSON/validation** | Unsupported ignored; poison goes DLQ; transient errors rewind retry. | Stuck consumer or DLQ flooding. |
| Pseudonymous notice | **template mapping + synthetic contact lookup; no raw email in events/API** | Only supported templates produce safe attempts. | PII leak. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply notification consumer config/poller/DLQ + test updates. | Connects Kafka events to notification ingestion. | Build passes. |
| 2 | Run NotificationConsumerIntegrationTests with real Kafka 4.4.0 + PostgreSQL 18.7. | Proves duplicate ignored, attempt/outbox created, poison DLQ. | Consumer test PASSED. |
| 3 | Check test asserts eventId dedup and DLQ headers. | Confirms at-least-once consumption safe. | Duplicate event no second attempt; DLQ has error header. |
| 4 | Ensure scheduler isolation in tests is configured. | Avoids schedulers colliding in test JVM. | Test properties disable extra schedulers. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/notification-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. Poll orders/payments/invoices topics"]:::step
    S2["2. Map supported event type to template"]:::data
    S3["3. Ingest once per eventId; ignore unsupported"]:::security
    S4["4. Poison record to DLQ; transient error retries"]:::warn
    S5["5. Real Kafka+Postgres test asserts notification/outbox/DLQ"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification (required distinction)

- **IMPLEMENTED IN THIS SLICE:** - Added real Kafka consumer with manual offset commit and group `notification-service-ingest` default.
- Added idempotent DLQ producer with tracing headers `dlq-error`, `dlq-source-topic`, `dlq-source-offset`.
- Resolved Spring producer bean ambiguity with explicit `@Qualifier` on DLQ producer and outbox publisher.
- Added env-driven consumer properties and test scheduling disable flag.
- Added real Kafka + PostgreSQL integration test for confirmed order notification, duplicate ignore, single outbox event, poison DLQ and no reprocessing.
- Existing read-only HTTP API, OAuth2 scope boundary and PII-safe synthetic delivery unchanged.
- **OPTIONAL COMPARISON LAB:** none added in this slice. AWS MSK/EventBridge/SQS/KMS/IAM/CloudWatch/Terraform and Confluent Cloud options remain future planned slices `44`–`65`; do not deploy them from this slice.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** OpenShift runtime, HashiCorp Nomad/Consul/Boundary, alternate databases, non-approved event brokers, and any cloud resource created outside Terraform/CI with budget/approval. No cloud deploy or credential was used here.
- **Removed files in this slice:** None

## Slice purpose and implemented scope

Notification-service Kafka consumer subscribing to `ecom.orders.v1`, `ecom.payments.v1`, `ecom.invoices.v1`, running existing synthetic/template delivery through idempotent `NotificationService.ingest`, writing notification attempt + notification outbox event atomically, and routing poison records to DLQ.

Implemented:
- Added real Kafka consumer with manual offset commit and group `notification-service-ingest` default.
- Added idempotent DLQ producer with tracing headers `dlq-error`, `dlq-source-topic`, `dlq-source-offset`.
- Resolved Spring producer bean ambiguity with explicit `@Qualifier` on DLQ producer and outbox publisher.
- Added env-driven consumer properties and test scheduling disable flag.
- Added real Kafka + PostgreSQL integration test for confirmed order notification, duplicate ignore, single outbox event, poison DLQ and no reprocessing.
- Existing read-only HTTP API, OAuth2 scope boundary and PII-safe synthetic delivery unchanged.

Deferred / not in this slice:
- No real email provider/SMTP adapter; existing deterministic synthetic delivery remains.
- No cloud MSK/IAM/SASL/TLS, observability dashboard or Terraform (future slices).
- No Schema Registry consumer deserializer; contract compatibility gate `19` and service ingestion validation apply.
- No DLQ replay CLI/automation yet.
- No additional outbox/consumer event types beyond approved order/payment/invoice topics; unsupported event types are ignored by `NotificationService.ingest` and offsets committed.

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
├── gradle/libs.versions.toml                                   # REFERENCE CHECK: Kafka 4.4.0 from 20
└── services/notification-service/
    ├── build.gradle                                            # REFERENCE CHECK: Kafka dep from 25
    ├── gradle.lockfile                                         # REFERENCE CHECK: validated again by --write-locks
    └── src/
        ├── main/resources/application.yml                      # UPDATED: adds ecommerce.notification.consumer
        ├── main/java/com/example/ecommerce/notification/
        │   ├── consumer/
        │   │   ├── NotificationEventConsumer.java              # NEW
        │   │   ├── NotificationConsumerSchedulingConfig.java   # NEW
        │   │   ├── KafkaConsumerConfig.java                    # NEW
        │   │   └── KafkaConsumerProperties.java                # NEW
        │   └── outbox/
        │       └── OutboxEventPublisher.java                   # UPDATED: @Qualifier("outboxKafkaProducer")
        └── test/java/com/example/ecommerce/notification/
            ├── NotificationConsumerIntegrationTests.java       # NEW
            ├── NotificationServiceIntegrationTests.java        # UPDATED: disable both schedulers
            └── NotificationOutboxRelayIntegrationTests.java    # UPDATED: disable both schedulers
```

Removed files: None.

## Complete file-purpose table (every file in this slice)

| Full relative path from workspace root | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.notification.consumer` env-overridable settings alongside already-added outbox settings: bootstrap, client/group id, approved topics orders/payments/invoices, poll timing, max poll records, DLQ topic, send timeout. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/NotificationEventConsumer.java` | NEW | Manual-commit consumer polling order/payment/invoice topics, invoking `NotificationService.ingest` idempotent boundary, committing after ingest/DLQ, seeking transient errors, DLQ poison records; uses `@Qualifier("dlqKafkaProducer")` to disambiguate from outbox producer. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/KafkaConsumerConfig.java` | NEW | Builds manual-commit Kafka consumer and idempotent acks=all DLQ producer bean named `dlqKafkaProducer`. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/KafkaConsumerProperties.java` | NEW | Typed `ecommerce.notification.consumer` configuration with inline comments for approved topics, poll cadence, max records, DLQ. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/NotificationConsumerSchedulingConfig.java` | NEW | Conditionally enables consumer polling (`ecommerce.notification.consumer.scheduling-enabled`) independently from outbox scheduling config. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/outbox/OutboxEventPublisher.java` | UPDATED | Adds `@Qualifier("outboxKafkaProducer")` to disambiguate the outbox producer bean from the new DLQ producer bean; publish behavior unchanged. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationConsumerIntegrationTests.java` | NEW | Real Kafka 4.4.0 + PostgreSQL 18.7 test: produces confirmed order event twice + poison JSON, verifies single sent notification attempt with seeded synthetic contact, one outbox sent event, duplicate ignored, poison to DLQ with error header, no reprocessing. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationServiceIntegrationTests.java` | UPDATED | Disables both outbox and consumer scheduling test properties; existing notification/security/PII tests unchanged. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationOutboxRelayIntegrationTests.java` | UPDATED | Disables both outbox and consumer scheduling test properties so background consumer does not share test Kafka consumer/lifecycle. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/build.gradle` | REFERENCE CHECK | Kafka clients dependency was added in `25`; unchanged in `27`. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/gradle.lockfile` | REFERENCE CHECK | Kafka dependency already locked in `25`; lockfile validated again by `--write-locks clean build` in `27`. |

## Complete file contents (copy-paste full files)

Every new/updated source file is reproduced completely. `GENERATED` lockfiles are reproduced for exact reproducibility evidence; regenerate them with the Gradle command in the validation section rather than editing by hand. Existing unchanged service source files are `REFERENCE CHECK` and are not altered by this slice.
### File 27.1: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/application.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/application.yml`

Full application-repository-relative path: `services/notification-service/src/main/resources/application.yml`

Status: `UPDATED` — Adds `ecommerce.notification.consumer` env-overridable settings alongside already-added outbox settings: bootstrap, client/group id, approved topics orders/payments/invoices, poll timing, max poll records, DLQ topic, send timeout.

```yaml
spring:
  application:
    name: notification-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/notifications}
    username: ${DB_USERNAME:notifications}
    password: ${DB_PASSWORD:notifications}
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
    name: notification-service
    description: Notification bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/notifications-proof}
    audience: ${OAUTH_AUDIENCE:notification-service}
  outbox:
    kafka:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${KAFKA_OUTBOX_CLIENT_ID:notification-service-outbox-relay}
      poll-interval-ms: ${OUTBOX_POLL_INTERVAL_MS:2000}
      initial-delay-ms: ${OUTBOX_INITIAL_DELAY_MS:2000}
      max-attempts: ${OUTBOX_MAX_ATTEMPTS:10}
      batch-size: ${OUTBOX_BATCH_SIZE:50}
      send-timeout-ms: ${OUTBOX_SEND_TIMEOUT_MS:10000}
  notification:
    consumer:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${KAFKA_CONSUMER_CLIENT_ID:notification-service-consumer}
      group-id: ${KAFKA_CONSUMER_GROUP_ID:notification-service-ingest}
      topics: ${CONSUMER_TOPICS:ecom.orders.v1,ecom.payments.v1,ecom.invoices.v1}
      poll-interval-ms: ${CONSUMER_POLL_INTERVAL_MS:1000}
      initial-delay-ms: ${CONSUMER_INITIAL_DELAY_MS:1000}
      max-poll-records: ${CONSUMER_MAX_POLL_RECORDS:50}
      dlq-topic: ${CONSUMER_DLQ_TOPIC:ecom.notification.dlq.v1}
      send-timeout-ms: ${CONSUMER_SEND_TIMEOUT_MS:10000}
```

### File 27.2: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/NotificationEventConsumer.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/NotificationEventConsumer.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/NotificationEventConsumer.java`

Status: `NEW` — Manual-commit consumer polling order/payment/invoice topics, invoking `NotificationService.ingest` idempotent boundary, committing after ingest/DLQ, seeking transient errors, DLQ poison records; uses `@Qualifier("dlqKafkaProducer")` to disambiguate from outbox producer.

```java
package com.example.ecommerce.notification.consumer;

import com.example.ecommerce.notification.domain.NotificationIngestionResult;
import com.example.ecommerce.notification.service.NotificationService;
import jakarta.annotation.PostConstruct;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.ConsumerRecords;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.clients.consumer.OffsetAndMetadata;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.apache.kafka.common.TopicPartition;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.Map;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

@Component
public class NotificationEventConsumer {
    private static final Logger log = LoggerFactory.getLogger(NotificationEventConsumer.class);

    private final KafkaConsumer<String, String> consumer;
    private final KafkaProducer<String, String> dlqProducer;
    private final NotificationService notificationService;
    private final KafkaConsumerProperties properties;

    public NotificationEventConsumer(
            KafkaConsumer<String, String> consumer,
            @Qualifier("dlqKafkaProducer") KafkaProducer<String, String> dlqProducer,
            NotificationService notificationService,
            KafkaConsumerProperties properties) {
        this.consumer = consumer;
        this.dlqProducer = dlqProducer;
        this.notificationService = notificationService;
        this.properties = properties;
    }

    @PostConstruct
    void subscribe() {
        consumer.subscribe(properties.topicList());
        log.info("notification-service subscribed to topics {} with group {}",
                properties.topicList(), properties.getGroupId());
    }

    @Scheduled(
            fixedDelayString = "${ecommerce.notification.consumer.poll-interval-ms:1000}",
            initialDelayString = "${ecommerce.notification.consumer.initial-delay-ms:1000}")
    public void scheduledPoll() {
        try {
            PollResult result = pollOnce(Duration.ofMillis(500));
            if (result.recordsConsumed() > 0) {
                log.info("notification consumer cycle consumed={} ingested={} duplicates={} deadLettered={}",
                        result.recordsConsumed(), result.ingested(),
                        result.duplicates(), result.deadLettered());
            }
        } catch (RuntimeException ex) {
            log.error("notification consumer poll cycle failed", ex);
        }
    }

    // Manual commit + seek-on-transient-error gives at-least-once processing; service-level ingestion is idempotent by eventId.
    // IllegalArgumentException means the payload can never be processed, so it is published to DLQ and the offset is committed.
    public PollResult pollOnce(Duration timeout) {
        ConsumerRecords<String, String> records = consumer.poll(timeout);
        int consumed = 0;
        int ingested = 0;
        int duplicates = 0;
        int deadLettered = 0;
        for (ConsumerRecord<String, String> record : records) {
            TopicPartition partition = new TopicPartition(record.topic(), record.partition());
            OffsetAndMetadata nextOffset = new OffsetAndMetadata(record.offset() + 1);
            try {
                NotificationIngestionResult result = notificationService.ingest(record.value());
                if ("DUPLICATE_IGNORED".equals(result.status())) {
                    duplicates++;
                } else if ("IGNORED_UNSUPPORTED_EVENT".equals(result.status())) {
                    log.debug("Ignored unsupported event type {}", record.headers().lastHeader("eventType"));
                } else {
                    ingested++;
                }
                consumer.commitSync(Map.of(partition, nextOffset));
                consumed++;
            } catch (IllegalArgumentException ex) {
                // Copy original headers so DLQ replay tooling can trace eventId/eventType/correlationId.
                sendToDlq(record, ex);
                consumer.commitSync(Map.of(partition, nextOffset));
                consumed++;
                deadLettered++;
                log.warn("notification poison record topic={} partition={} offset={} sent to DLQ {}: {}",
                        record.topic(), record.partition(), record.offset(),
                        properties.getDlqTopic(), ex.getMessage());
            } catch (RuntimeException ex) {
                // Transient failure (for example DB down): rewind and retry instead of dropping the event.
                consumer.seek(partition, record.offset());
                log.error("notification transient processing failure topic={} partition={} offset={}; offset not committed",
                        record.topic(), record.partition(), record.offset(), ex);
                break;
            }
        }
        return new PollResult(consumed, ingested, duplicates, deadLettered);
    }

    private void sendToDlq(ConsumerRecord<String, String> record, RuntimeException error) {
        ProducerRecord<String, String> dlqRecord = new ProducerRecord<>(
                properties.getDlqTopic(), record.key(), record.value());
        record.headers().forEach(header -> dlqRecord.headers().add(header));
        dlqRecord.headers().add("dlq-error",
                (error.getClass().getSimpleName() + ": " + rootMessage(error))
                        .getBytes(StandardCharsets.UTF_8));
        dlqRecord.headers().add("dlq-source-topic", record.topic().getBytes(StandardCharsets.UTF_8));
        dlqRecord.headers().add("dlq-source-offset",
                Long.toString(record.offset()).getBytes(StandardCharsets.UTF_8));
        try {
            dlqProducer.send(dlqRecord).get(properties.getSendTimeoutMs(), TimeUnit.MILLISECONDS);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Interrupted while publishing to DLQ", ex);
        } catch (ExecutionException | TimeoutException ex) {
            throw new IllegalStateException("Failed to publish poison record to DLQ", ex);
        }
    }

    private static String rootMessage(Throwable error) {
        Throwable current = error;
        while (current.getCause() != null) {
            current = current.getCause();
        }
        return current.getMessage() == null ? current.getClass().getSimpleName() : current.getMessage();
    }

    public record PollResult(int recordsConsumed, int ingested, int duplicates, int deadLettered) {
    }
}
```

### File 27.3: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/KafkaConsumerConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/KafkaConsumerConfig.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/KafkaConsumerConfig.java`

Status: `NEW` — Builds manual-commit Kafka consumer and idempotent acks=all DLQ producer bean named `dlqKafkaProducer`.

```java
package com.example.ecommerce.notification.consumer;

import org.apache.kafka.clients.consumer.ConsumerConfig;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.apache.kafka.common.serialization.StringSerializer;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.util.Properties;

@Configuration
@EnableConfigurationProperties(KafkaConsumerProperties.class)
public class KafkaConsumerConfig {
    @Bean(destroyMethod = "close")
    KafkaConsumer<String, String> eventKafkaConsumer(KafkaConsumerProperties properties) {
        Properties config = new Properties();
        config.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, properties.getBootstrapServers());
        config.put(ConsumerConfig.CLIENT_ID_CONFIG, properties.getClientId());
        config.put(ConsumerConfig.GROUP_ID_CONFIG, properties.getGroupId());
        // Manual commit: an offset is committed only after ingest or DLQ handoff succeeds.
        config.put(ConsumerConfig.ENABLE_AUTO_COMMIT_CONFIG, "false");
        // Earliest reset makes replay deterministic for a new consumer group in local/CI runs.
        config.put(ConsumerConfig.AUTO_OFFSET_RESET_CONFIG, "earliest");
        config.put(ConsumerConfig.MAX_POLL_RECORDS_CONFIG, Integer.toString(properties.getMaxPollRecords()));
        config.put(ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        config.put(ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        return new KafkaConsumer<>(config);
    }

    @Bean(destroyMethod = "close")
    KafkaProducer<String, String> dlqKafkaProducer(KafkaConsumerProperties properties) {
        Properties config = new Properties();
        config.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, properties.getBootstrapServers());
        config.put(ProducerConfig.CLIENT_ID_CONFIG, properties.getClientId() + "-dlq");
        // DLQ producer uses acks=all + idempotence so poison handoff is durable and not duplicated by retries.
        config.put(ProducerConfig.ACKS_CONFIG, "all");
        config.put(ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, "true");
        config.put(ProducerConfig.RETRIES_CONFIG, Integer.toString(Integer.MAX_VALUE));
        config.put(ProducerConfig.DELIVERY_TIMEOUT_MS_CONFIG, "120000");
        config.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        config.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        return new KafkaProducer<>(config);
    }
}
```

### File 27.4: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/KafkaConsumerProperties.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/KafkaConsumerProperties.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/KafkaConsumerProperties.java`

Status: `NEW` — Typed `ecommerce.notification.consumer` configuration with inline comments for approved topics, poll cadence, max records, DLQ.

```java
package com.example.ecommerce.notification.consumer;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.util.Arrays;
import java.util.List;

@ConfigurationProperties(prefix = "ecommerce.notification.consumer")
public class KafkaConsumerProperties {
    private String bootstrapServers = "127.0.0.1:19092";
    private String clientId = "notification-service-consumer";
    private String groupId = "notification-service-ingest";
    // Consumer subscribes only to the approved business topics for this service.
    private String topics = "ecom.orders.v1,ecom.payments.v1,ecom.invoices.v1";
    // Bounded poll cadence; each cycle commits offsets only after successful idempotent ingestion.
    private long pollIntervalMs = 1000L;
    private long initialDelayMs = 1000L;
    // Caps records per poll so a burst cannot exceed transaction/memory limits.
    private int maxPollRecords = 50;
    // Poison records are routed here instead of blocking the partition forever.
    private String dlqTopic = "ecom.notification.dlq.v1";
    private long sendTimeoutMs = 10000L;

    public List<String> topicList() {
        return Arrays.stream(topics.split(","))
                .map(String::trim)
                .filter(topic -> !topic.isEmpty())
                .toList();
    }

    public String getBootstrapServers() { return bootstrapServers; }
    public void setBootstrapServers(String bootstrapServers) { this.bootstrapServers = bootstrapServers; }
    public String getClientId() { return clientId; }
    public void setClientId(String clientId) { this.clientId = clientId; }
    public String getGroupId() { return groupId; }
    public void setGroupId(String groupId) { this.groupId = groupId; }
    public String getTopics() { return topics; }
    public void setTopics(String topics) { this.topics = topics; }
    public long getPollIntervalMs() { return pollIntervalMs; }
    public void setPollIntervalMs(long pollIntervalMs) { this.pollIntervalMs = pollIntervalMs; }
    public long getInitialDelayMs() { return initialDelayMs; }
    public void setInitialDelayMs(long initialDelayMs) { this.initialDelayMs = initialDelayMs; }
    public int getMaxPollRecords() { return maxPollRecords; }
    public void setMaxPollRecords(int maxPollRecords) { this.maxPollRecords = maxPollRecords; }
    public String getDlqTopic() { return dlqTopic; }
    public void setDlqTopic(String dlqTopic) { this.dlqTopic = dlqTopic; }
    public long getSendTimeoutMs() { return sendTimeoutMs; }
    public void setSendTimeoutMs(long sendTimeoutMs) { this.sendTimeoutMs = sendTimeoutMs; }
}
```

### File 27.5: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/NotificationConsumerSchedulingConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/NotificationConsumerSchedulingConfig.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/consumer/NotificationConsumerSchedulingConfig.java`

Status: `NEW` — Conditionally enables consumer polling (`ecommerce.notification.consumer.scheduling-enabled`) independently from outbox scheduling config.

```java
package com.example.ecommerce.notification.consumer;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;

// Scheduling is disabled in tests to prevent background polling while test code calls pollOnce directly.
@Configuration
@EnableScheduling
@ConditionalOnProperty(name = "ecommerce.notification.consumer.scheduling-enabled", havingValue = "true", matchIfMissing = true)
public class NotificationConsumerSchedulingConfig {
}
```

### File 27.6: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/outbox/OutboxEventPublisher.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/outbox/OutboxEventPublisher.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/outbox/OutboxEventPublisher.java`

Status: `UPDATED` — Adds `@Qualifier("outboxKafkaProducer")` to disambiguate the outbox producer bean from the new DLQ producer bean; publish behavior unchanged.

```java
package com.example.ecommerce.notification.outbox;

import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Qualifier;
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
            @Qualifier("outboxKafkaProducer") KafkaProducer<String, String> producer,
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

### File 27.7: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationConsumerIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationConsumerIntegrationTests.java`

Full application-repository-relative path: `services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationConsumerIntegrationTests.java`

Status: `NEW` — Real Kafka 4.4.0 + PostgreSQL 18.7 test: produces confirmed order event twice + poison JSON, verifies single sent notification attempt with seeded synthetic contact, one outbox sent event, duplicate ignored, poison to DLQ with error header, no reprocessing.

```java
package com.example.ecommerce.notification;

import com.example.ecommerce.notification.consumer.NotificationEventConsumer;
import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import org.apache.kafka.clients.consumer.ConsumerConfig;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.ConsumerRecords;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.apache.kafka.common.serialization.StringSerializer;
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
import tools.jackson.databind.ObjectMapper;

import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.UUID;
import java.util.concurrent.TimeUnit;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.NONE,
        properties = {"ecommerce.notification.consumer.scheduling-enabled=false", "ecommerce.outbox.kafka.scheduling-enabled=false"})
class NotificationConsumerIntegrationTests {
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
        registry.add("ecommerce.notification.consumer.bootstrap-servers", () -> "127.0.0.1:" + KAFKA_PORT);
        registry.add("ecommerce.notification.consumer.group-id", () -> "notification-consumer-test");
        registry.add("ecommerce.notification.consumer.poll-interval-ms", () -> "1000");
        registry.add("ecommerce.notification.consumer.initial-delay-ms", () -> "1000");
    }

    @AfterAll
    static void stopContainers() {
        KAFKA.close();
        POSTGRES.close();
    }

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    NotificationEventConsumer consumer;

    @Autowired
    ObjectMapper objectMapper;

    private String envelope(UUID eventId, Instant occurredAt) {
        Object payload = objectMapper.readTree("""
                {"orderId":"ord_consumer_1","paymentId":"pay_consumer_1","customerRef":"cust_synthetic_001","status":"CONFIRMED","confirmedAt":"2026-12-16T10:00:00Z"}
                """);
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", "orders.order.confirmed.v1");
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", occurredAt.toString());
        envelope.put("producer", "order-service");
        envelope.put("aggregateType", "Order");
        envelope.put("aggregateId", "ord_consumer_1");
        envelope.put("correlationId", "corr-consumer-1");
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", "ecom.orders.v1-orders.order.confirmed.v1-value");
        envelope.put("payload", payload);
        return objectMapper.writeValueAsString(envelope);
    }

    @Test
    void consumesRealKafkaEventsIdempotentlyAndDeadLettersPoisonRecord() throws Exception {
        UUID eventId = UUID.randomUUID();
        Instant occurredAt = Instant.parse("2026-12-16T10:00:00Z");
        String valid = envelope(eventId, occurredAt);
        send("ecom.orders.v1", "ord_consumer_1", valid);
        send("ecom.orders.v1", "ord_consumer_1", valid);
        send("ecom.orders.v1", "bad-key", "{not-json");

        int consumed = 0;
        int ingested = 0;
        int duplicates = 0;
        int deadLettered = 0;
        long deadline = System.nanoTime() + Duration.ofSeconds(45).toNanos();
        while (consumed < 3 && System.nanoTime() < deadline) {
            NotificationEventConsumer.PollResult result = consumer.pollOnce(Duration.ofMillis(500));
            consumed += result.recordsConsumed();
            ingested += result.ingested();
            duplicates += result.duplicates();
            deadLettered += result.deadLettered();
        }
        assertEquals(3, consumed);
        assertEquals(1, ingested);
        assertEquals(1, duplicates);
        assertEquals(1, deadLettered);

        Map<String, Object> attempt = jdbcTemplate.queryForMap(
                "SELECT event_id, status, template_ref, target_ref, attempts FROM notification_attempts WHERE event_id = ?",
                eventId.toString());
        assertEquals("SENT", attempt.get("status"));
        assertEquals("ORDER_CONFIRMED", attempt.get("template_ref"));
        assertEquals("cust_synthetic_001", attempt.get("target_ref"));
        assertEquals(1, ((Number) attempt.get("attempts")).intValue());
        Integer attempts = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM notification_attempts WHERE event_id = ?", Integer.class, eventId.toString());
        assertEquals(1, attempts);
        Integer outbox = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM outbox WHERE event_type = 'notifications.notification.sent.v1'", Integer.class);
        assertEquals(1, outbox);

        ConsumerRecord<String, String> dlq = awaitRecord("ecom.notification.dlq.v1", "{not-json");
        assertNotNull(dlq.headers().lastHeader("dlq-error"));
        String error = new String(dlq.headers().lastHeader("dlq-error").value(), StandardCharsets.UTF_8);
        assertTrue(error.contains("IllegalArgumentException"), error);

        NotificationEventConsumer.PollResult after = consumer.pollOnce(Duration.ofMillis(500));
        assertEquals(0, after.recordsConsumed());
    }

    private static void send(String topic, String key, String value) throws Exception {
        Properties config = new Properties();
        config.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        config.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        config.put(ProducerConfig.ACKS_CONFIG, "all");
        try (KafkaProducer<String, String> producer = new KafkaProducer<>(config)) {
            producer.send(new ProducerRecord<>(topic, key, value)).get(20, TimeUnit.SECONDS);
        }
    }

    private static ConsumerRecord<String, String> awaitRecord(String topic, String expectedValue) {
        Properties config = new Properties();
        config.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ConsumerConfig.GROUP_ID_CONFIG, "dlq-check-" + UUID.randomUUID());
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
                    if (expectedValue.equals(record.value())) {
                        return record;
                    }
                }
            }
        }
        throw new AssertionError("No record with expected payload found on topic " + topic);
    }
}
```

### File 27.8: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationServiceIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationServiceIntegrationTests.java`

Full application-repository-relative path: `services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationServiceIntegrationTests.java`

Status: `UPDATED` — Disables both outbox and consumer scheduling test properties; existing notification/security/PII tests unchanged.

```java
package com.example.ecommerce.notification;

import com.example.ecommerce.notification.domain.NotificationIngestionResult;
import com.example.ecommerce.notification.domain.NotificationPage;
import com.example.ecommerce.notification.service.NotificationService;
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
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.notification.consumer.scheduling-enabled=false"})
class NotificationServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "notifications-proof";
    private static final String AUDIENCE = "notification-service";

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
    static String readerToken;
    static String limitedToken;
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
        createClientScope(adminAccessToken, "notifications.read");
        createClient(adminAccessToken, AUDIENCE, true, List.of("notifications.read"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, "notification_reader", "reader-pass");
        createUser(adminAccessToken, "notification_limited", "limited-pass");
        readerToken = passwordToken(AUDIENCE, "notification_reader", "reader-pass",
                "openid notifications.read");
        limitedToken = passwordToken(AUDIENCE, "notification_limited", "limited-pass", "openid");
        wrongAudienceToken = passwordToken("other-client", "notification_reader", "reader-pass", "openid");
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
    private NotificationService notificationService;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void confirmedOrderSendsNotificationIsIdempotentAndQueryWorks() throws Exception {
        assertEquals(4, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_contacts", Integer.class));

        String eventJson = eventJson("evt_ntf_1", "orders.order.confirmed.v1",
                "2026-12-15T10:00:00Z", "Order", "ord_ntf_1", "corr_ntf_1", "cust_synthetic_001");
        NotificationIngestionResult first = notificationService.ingest(eventJson);
        assertEquals("SENT", first.status());
        assertNotNull(first.notificationId());
        assertTrue(first.notificationId().startsWith("ntf_"));

        NotificationIngestionResult duplicate = notificationService.ingest(eventJson);
        assertEquals("DUPLICATE_IGNORED", duplicate.status());
        assertEquals(first.notificationId(), duplicate.notificationId());
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_attempts WHERE event_id = 'evt_ntf_1'", Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = ? AND event_type = 'notifications.notification.sent.v1'
                """, Integer.class, first.notificationId()));

        NotificationIngestionResult second = notificationService.ingest(eventJson("evt_ntf_2",
                "payments.payment.failed.v1", "2026-12-15T11:00:00Z", "Payment", "pay_ntf_1",
                "corr_ntf_2", "cust_synthetic_002"));
        assertEquals("SENT", second.status());

        HttpResponse<String> one = get("/v1/notifications/" + first.notificationId());
        assertEquals(200, one.statusCode(), one.body());
        assertEquals("SENT", JsonPath.read(one.body(), "$.status"));
        assertEquals("EMAIL", JsonPath.read(one.body(), "$.channel"));
        assertEquals("ORDER_CONFIRMED", JsonPath.read(one.body(), "$.templateRef"));
        assertEquals("cust_synthetic_001", JsonPath.read(one.body(), "$.targetRef"));
        assertFalse(one.body().contains("example.invalid"));
        assertFalse(one.body().contains("customer-001"));

        HttpResponse<String> sentPage = get("/v1/notifications?status=SENT&limit=1");
        assertEquals(200, sentPage.statusCode(), sentPage.body());
        assertEquals(1, ((List<?>) JsonPath.read(sentPage.body(), "$.notifications")).size());
        String cursor = JsonPath.read(sentPage.body(), "$.nextCursor");
        assertNotNull(cursor);

        HttpResponse<String> sentPageTwo = get("/v1/notifications?status=SENT&limit=1&cursor=" + cursor);
        assertEquals(200, sentPageTwo.statusCode(), sentPageTwo.body());
        assertEquals(1, ((List<?>) JsonPath.read(sentPageTwo.body(), "$.notifications")).size());
        assertNull(JsonPath.read(sentPageTwo.body(), "$.nextCursor"));

        HttpResponse<String> filtered = get(
                "/v1/notifications?from=2026-12-15T00:00:00Z&to=2027-01-01T00:00:00Z&limit=20");
        assertEquals(200, filtered.statusCode(), filtered.body());
        List<String> filteredEventIds = JsonPath.read(filtered.body(), "$.notifications[*].eventId");
        assertTrue(filteredEventIds.contains("evt_ntf_1"));
        assertTrue(filteredEventIds.contains("evt_ntf_2"));

        NotificationPage page = notificationService.search("SENT", null, null, 1, null);
        assertEquals(1, page.attempts().size());
        assertNotNull(page.nextCursor());
    }

    @Test
    void failuresAndUnsupportedEventsAreHandledWithoutLeakingEmail() throws Exception {
        assertEquals("IGNORED_UNSUPPORTED_EVENT", notificationService.ingest(eventJson("evt_ntf_unsupported",
                "catalog.product.created.v1", "2026-12-15T12:00:00Z", "Product", "prd_1",
                "corr_unsupported", "cust_synthetic_001")).status());
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_attempts WHERE event_id = 'evt_ntf_unsupported'",
                Integer.class));

        NotificationIngestionResult missing = notificationService.ingest(eventJson("evt_ntf_missing",
                "orders.order.cancelled.v1", "2026-12-15T12:10:00Z", "Order", "ord_missing",
                "corr_missing", "cust_unknown"));
        assertEquals("FAILED", missing.status());
        assertEquals("CONTACT_NOT_FOUND", JsonPath.read(
                get("/v1/notifications/" + missing.notificationId()).body(), "$.failureReason"));

        NotificationIngestionResult disabled = notificationService.ingest(eventJson("evt_ntf_disabled",
                "invoices.invoice.processed.v1", "2026-12-15T12:20:00Z", "Invoice", "inv_disabled",
                "corr_disabled", "cust_synthetic_disabled"));
        assertEquals("FAILED", disabled.status());
        assertEquals("CONTACT_DISABLED", JsonPath.read(
                get("/v1/notifications/" + disabled.notificationId()).body(), "$.failureReason"));

        NotificationIngestionResult bounced = notificationService.ingest(eventJson("evt_ntf_bounce",
                "payments.payment.failed.v1", "2026-12-15T12:30:00Z", "Payment", "pay_bounce",
                "corr_bounce", "cust_synthetic_bounce"));
        assertEquals("FAILED", bounced.status());
        assertEquals("PROVIDER_REJECTED", JsonPath.read(
                get("/v1/notifications/" + bounced.notificationId()).body(), "$.failureReason"));

        for (String notificationId : List.of(missing.notificationId(),
                disabled.notificationId(), bounced.notificationId())) {
            assertEquals(1, jdbcTemplate.queryForObject("""
                    SELECT count(*) FROM outbox
                    WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                    """, Integer.class, notificationId));
            String payload = jdbcTemplate.queryForObject("""
                    SELECT payload::text FROM outbox
                    WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                    """, String.class, notificationId);
            assertFalse(payload.contains("example.invalid"));
            assertFalse(payload.contains("customer-001"));
        }
        String bouncedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                """, String.class, bounced.notificationId());
        assertTrue(bouncedPayload.contains("PROVIDER_REJECTED"));

        NotificationIngestionResult replay = notificationService.ingest(eventJson("evt_ntf_bounce",
                "payments.payment.failed.v1", "2026-12-15T12:30:00Z", "Payment", "pay_bounce",
                "corr_bounce", "cust_synthetic_bounce"));
        assertEquals("DUPLICATE_IGNORED", replay.status());
        assertEquals(bounced.notificationId(), replay.notificationId());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                """, Integer.class, bounced.notificationId()));

        HttpResponse<String> failedOnly = get("/v1/notifications?status=FAILED&limit=20");
        assertEquals(200, failedOnly.statusCode(), failedOnly.body());
        assertEquals(3, ((List<?>) JsonPath.read(failedOnly.body(), "$.notifications")).size());
    }

    @Test
    void validationCursorErrorsNoWriteEndpointAndHealthContractsWork() throws Exception {
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("not-json"));
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("""
                {"eventId":"","eventType":"orders.order.confirmed.v1","occurredAt":"2026-12-15T10:00:00Z",
                 "aggregateType":"Order","aggregateId":"ord_1","correlationId":"c","payload":{}}
                """));
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("""
                {"eventId":"evt_no_ref","eventType":"orders.order.confirmed.v1",
                 "occurredAt":"2026-12-15T10:00:00Z","aggregateType":"Order","aggregateId":"ord_1",
                 "correlationId":"c","payload":{}}
                """));
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("""
                {"eventId":"evt_bad_time","eventType":"orders.order.confirmed.v1",
                 "occurredAt":"not-a-time","aggregateType":"Order","aggregateId":"ord_1",
                 "correlationId":"c","payload":{"customerRef":"cust_synthetic_001"}}
                """));

        HttpResponse<String> badStatus = get("/v1/notifications?status=UNKNOWN");
        assertEquals(400, badStatus.statusCode(), badStatus.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badStatus.body(), "$.code"));
        HttpResponse<String> badCursor = get("/v1/notifications?cursor=bm90LWEtY3Vyc29y");
        assertEquals(400, badCursor.statusCode(), badCursor.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badCursor.body(), "$.code"));
        HttpResponse<String> badLimit = get("/v1/notifications?limit=0");
        assertEquals(400, badLimit.statusCode(), badLimit.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badLimit.body(), "$.code"));

        HttpResponse<String> missing = get("/v1/notifications/ntf_missing");
        assertEquals(404, missing.statusCode(), missing.body());
        assertEquals("NOTIFICATION_NOT_FOUND", JsonPath.read(missing.body(), "$.code"));

        HttpResponse<String> postAttempt = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/notifications"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + readerToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write\"}"))
                .build());
        assertEquals(403, postAttempt.statusCode(), postAttempt.body());
        assertEquals("FORBIDDEN", JsonPath.read(postAttempt.body(), "$.code"));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_attempts WHERE event_id = 'evt_http_write'",
                Integer.class));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("notification-service"));
    }


    @Test
    void securityEnforcesJwtAudienceScopeAndKeepsNotificationReadOnlyBoundary() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/notifications"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));
        assertFalse(noToken.body().contains("example.invalid"));
        assertFalse(noToken.body().contains("customer-001"));

        HttpResponse<String> invalidToken = getWithToken("/v1/notifications", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/notifications", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> limited = getWithToken("/v1/notifications", limitedToken);
        assertEquals(403, limited.statusCode(), limited.body());
        assertEquals("FORBIDDEN", JsonPath.read(limited.body(), "$.code"));
        assertFalse(limited.body().contains("example.invalid"));
        assertFalse(limited.body().contains("customer-001"));

        HttpResponse<String> reader = getWithToken("/v1/notifications?limit=5", readerToken);
        assertEquals(200, reader.statusCode(), reader.body());
        assertNotNull(JsonPath.read(reader.body(), "$.notifications"));
        assertFalse(reader.body().contains("example.invalid"));
        assertFalse(reader.body().contains("customer-001"));

        HttpResponse<String> missing = getWithToken("/v1/notifications/ntf_missing", readerToken);
        assertEquals(404, missing.statusCode(), missing.body());
        assertEquals("NOTIFICATION_NOT_FOUND", JsonPath.read(missing.body(), "$.code"));

        HttpResponse<String> postWithoutToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/notifications"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write_anon\"}"))
                .build());
        assertEquals(401, postWithoutToken.statusCode(), postWithoutToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(postWithoutToken.body(), "$.code"));

        HttpResponse<String> postWithReader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/notifications"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + readerToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write_reader\"}"))
                .build());
        assertEquals(403, postWithReader.statusCode(), postWithReader.body());
        assertEquals("FORBIDDEN", JsonPath.read(postWithReader.body(), "$.code"));
        assertEquals(0, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM notification_attempts
                WHERE event_id IN ('evt_http_write_anon','evt_http_write_reader')
                """, Integer.class));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private static String eventJson(
            String eventId, String eventType, String occurredAt, String aggregateType,
            String aggregateId, String correlationId, String customerRef) {
        return """
                {
                  "eventId": "%s",
                  "eventType": "%s",
                  "eventVersion": 1,
                  "occurredAt": "%s",
                  "producer": "order-service",
                  "aggregateType": "%s",
                  "aggregateId": "%s",
                  "correlationId": "%s",
                  "causationId": null,
                  "traceparent": null,
                  "schemaSubject": "ecom.orders.v1-%s-value",
                  "payload": {"customerRef": "%s", "proof": "value-1"}
                }
                """.formatted(eventId, eventType, occurredAt, aggregateType, aggregateId,
                correlationId, eventType, customerRef);
    }

    private HttpResponse<String> get(String path) throws Exception {
        return getWithToken(path, readerToken);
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
                {"name":"%s","description":"Notification API scope %s","protocol":"openid-connect",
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
                   {"name":"notification-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}}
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

### File 27.9: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationOutboxRelayIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationOutboxRelayIntegrationTests.java`

Full application-repository-relative path: `services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationOutboxRelayIntegrationTests.java`

Status: `UPDATED` — Disables both outbox and consumer scheduling test properties so background consumer does not share test Kafka consumer/lifecycle.

```java
package com.example.ecommerce.notification;

import com.example.ecommerce.notification.outbox.NotificationOutboxRelay;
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
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.notification.consumer.scheduling-enabled=false"})
class NotificationOutboxRelayIntegrationTests {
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
    NotificationOutboxRelay relay;

    @Autowired
    ObjectMapper objectMapper;

    @Test
    void relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() throws Exception {
        Instant now = Instant.parse("2026-12-16T10:00:00Z");
        UUID validId = UUID.randomUUID();
        UUID validEventId = UUID.randomUUID();
        Object payload = objectMapper.readTree("""
                {"notificationId": "ntf_relay_1", "channel": "EMAIL", "templateRef": "ORDER_CONFIRMED", "targetRef": "cust_relay_1", "attempts": 1, "status": "SENT"}
                """);
        String envelope = envelope(validEventId, "notifications.notification.sent.v1", "notification-service", "Notification",
                "ntf_relay_1", "ecom.notifications.v1-notifications.notification.sent.v1-value", "corr-relay-1", now, payload);
        Map<String, String> headers = Map.of("eventType", "notifications.notification.sent.v1",
                "correlationId", "corr-relay-1", "schemaSubject", "ecom.notifications.v1-notifications.notification.sent.v1-value");
        insertOutbox(validId, validEventId, "notifications.notification.sent.v1", "ntf_relay_1", envelope,
                objectMapper.writeValueAsString(headers), now);

        UUID failingId = UUID.randomUUID();
        UUID failingEventId = UUID.randomUUID();
        String failingEnvelope = envelope(failingEventId, "bogus.event.v1", "notification-service", "Notification",
                "ntf_relay_1", "bogus-value", "corr-relay-2", now, Map.of("value", "x"));
        insertOutbox(failingId, failingEventId, "bogus.event.v1", "ntf_relay_1", failingEnvelope,
                "{}", now);

        NotificationOutboxRelay.RelayResult first = relay.relayDueEvents();
        assertEquals(2, first.processed(), first.toString());
        assertEquals(1, first.published(), first.toString());
        assertEquals(1, first.failed(), first.toString());

        ConsumerRecord<String, String> record = awaitRecord("ecom.notifications.v1", "ntf_relay_1");
        assertEquals("ntf_relay_1", record.key());
        assertNotNull(record.headers().lastHeader("eventId"));
        assertNotNull(record.headers().lastHeader("eventType"));
        assertNotNull(record.headers().lastHeader("schemaSubject"));
        assertNotNull(record.headers().lastHeader("correlationId"));
        assertEquals(validEventId.toString(),
                new String(record.headers().lastHeader("eventId").value(), StandardCharsets.UTF_8));
        assertContractEnvelope(objectMapper, record.value(), "notifications.notification.sent.v1", "ecom.notifications.v1-notifications.notification.sent.v1-value");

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

        NotificationOutboxRelay.RelayResult second = relay.relayDueEvents();
        assertEquals(1, second.processed(), second.toString());
        assertEquals(0, second.published(), second.toString());
        assertEquals(1, second.failed(), second.toString());
        Map<String, Object> deadLettered = jdbcTemplate.queryForMap(
                "SELECT published_at, attempts, last_error FROM outbox WHERE id = ?", failingId);
        assertNull(deadLettered.get("published_at"));
        assertEquals(2, ((Number) deadLettered.get("attempts")).intValue());
        assertTrue(deadLettered.get("last_error").toString().contains("No Kafka topic mapping"));

        NotificationOutboxRelay.RelayResult third = relay.relayDueEvents();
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
        assertEquals("notification-service", envelope.get("producer").asString());
        JsonNode payload = envelope.get("payload");
        for (JsonNode required : schema.get("properties").get("payload").get("required")) {
            assertTrue(payload.has(required.asString()), "Missing payload field " + required.asString());
        }
    }
}
```

### File 27.10: `04_APPLICATION/ecommerce-platform/services/notification-service/build.gradle`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/build.gradle`

Full application-repository-relative path: `services/notification-service/build.gradle`

Status: `REFERENCE CHECK` — Kafka clients dependency was added in `25`; unchanged in `27`.

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Notification bounded context service'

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

### File 27.11: `04_APPLICATION/ecommerce-platform/services/notification-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/gradle.lockfile`

Full application-repository-relative path: `services/notification-service/gradle.lockfile`

Status: `REFERENCE CHECK` — Kafka dependency already locked in `25`; lockfile validated again by `--write-locks clean build` in `27`.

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

| Choice | Situation | Pros | Cons / production impact |
|---|---|---|---|
| Consume order/payment/invoice topics only | Notifications react to confirmed/cancelled orders, payment failures and invoice ready/failed | Minimal topic ACL/routing surface; unsupported event types ignored safely | New notification trigger requires config + template mapping change and contract review |
| Reuse `NotificationService.ingest` idempotency | Duplicate Kafka delivery inevitable with manual commit/retry | EventId dedup enforced by DB unique constraint and repository lookup; outbox event written atomically with attempt | Duplicates still incur broker/consumer work; monitor consumer lag/duplicates |
| Manual commit after ingest + DLQ | Must not lose notifications or block partitions | Crash replays safely; poison doesn't stall partition | DLQ needs monitoring/replay; ingestion calls synthetic delivery inside transaction so a long provider call would hold DB transaction in future provider adapter |
| Explicit `@Qualifier` for producers | Service has both outbox publisher and DLQ producer | Both beans coexist deterministically; no ambiguous injection | Adding more Kafka producers requires unique bean names/qualifiers |
| Disable both schedulers in tests | Same Spring context has outbox relay and consumer poller | Prevents background poller sharing consumer and ConcurrentModificationException; deterministic tests | Test properties must list both; production defaults true via matchIfMissing |
| Synthetic delivery boundary retained | Local course cannot depend on real email provider | Deterministic tests; no PII leak to events/logs | Production must replace adapter with real provider with timeout/retry/idempotency and secrets management |

### Warnings — what NOT to implement wrongly

1. Do **not** let Spring autowire `KafkaProducer` by type after adding consumer beans; keep `@Qualifier("outboxKafkaProducer")` and `@Qualifier("dlqKafkaProducer")`. Removing qualifiers causes startup ambiguity failure.
2. Do **not** enable auto-commit; commit only after `NotificationService.ingest` transaction or DLQ handoff succeeds.
3. Do **not** treat transient DB/provider failure as poison; only deterministic `IllegalArgumentException` goes to DLQ, transient failures seek and retry.
4. Do **not** log raw email/phone; `NotificationService` stores pseudonymous `targetRef`/customerRef and tests assert no raw email leak. Keep DLQ payload safe/protected in production.
5. Do **not** send notification events or API responses with raw PII; only `notifications.notification.sent.v1`/`failed.v1` contract fields.
6. Do **not** run notification tests with only one scheduler disabled; both `ecommerce.outbox.kafka.scheduling-enabled` and `ecommerce.notification.consumer.scheduling-enabled` must be false in tests that do not exercise schedulers, otherwise the background consumer shares the KafkaConsumer/consumer group.
7. Do **not** remove JWT/`notifications.read` read-only security boundary; this slice adds ingestion only through Kafka/internal service method.
8. Do **not** bypass the notification outbox or publish notification events directly from consumer code; `NotificationService.ingest` writes attempt+outbox atomically and relay `25` publishes.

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
cd services/notification-service
./gradlew --no-daemon --console=plain --write-locks clean build
```

Test executed (real Kafka 4.4.0 + real PostgreSQL 18.7, pinned images):
- `NotificationConsumerIntegrationTests > consumesRealKafkaEventsIdempotentlyAndDeadLettersPoisonRecord() PASSED`
- Existing `NotificationOutboxRelayIntegrationTests > relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() PASSED`
- Existing `NotificationServiceIntegrationTests` 4 tests PASSED
- Existing `NotificationStatusTest` 1 test PASSED

What the consumer test actually proves:
1. Produces `orders.order.confirmed.v1` envelope twice (same eventId) with `customerRef=cust_synthetic_001` plus `{not-json` poison to real Kafka `ecom.orders.v1`.
2. Manual poll loop consumes 3 records: 1 ingested, 1 duplicate ignored, 1 dead-lettered.
3. PostgreSQL `notification_attempts` has exactly one row for eventId: `status=SENT`, `template_ref=ORDER_CONFIRMED`, `target_ref=cust_synthetic_001`, attempts=1.
4. PostgreSQL `outbox` has exactly one `notifications.notification.sent.v1` event produced atomically by ingestion.
5. Poison record lands on real Kafka `ecom.notification.dlq.v1` with `dlq-error` containing `IllegalArgumentException`.
6. Another poll returns 0 records, confirming offsets committed after processing.

### Actual final test result (root `./scripts/build-all.sh` run on 2026-12-16)

```text
Final root build `./scripts/build-all.sh`: `notification-service` BUILD SUCCESSFUL with 7 tests passed (1 consumer + 1 outbox relay + 4 service integration + 1 status). ECJ 0 warnings/0 errors; contracts+wrappers passed.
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

- First notification consumer run failed at runtime with `ConcurrentModificationException: KafkaConsumer is not safe for multi-threaded access`. Root cause: consumer scheduling was enabled via the separate consumer scheduling config even though the test disabled outbox scheduling (or vice versa), so background poller and test thread shared the same KafkaConsumer. Fixed by disabling both scheduling properties in all notification tests that do not exercise background scheduling; tests then passed deterministically. This is documented honestly.
- First context load also failed with `NoUniqueBeanDefinitionException` for `KafkaProducer<String,String>` because both `outboxKafkaProducer` and `dlqKafkaProducer` existed. Fixed with explicit `@Qualifier` on `NotificationEventConsumer` DLQ producer and `NotificationOutboxRelay`/`OutboxEventPublisher` producer; no suppression hacks.
- No mocks, no cloud calls.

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

This slice is `27`. Next reference-creation/apply flow is: **`28`–`65` in exact order per roadmap in `SERVICE_REFERENCE_MAP.md`. Next planned flow after 20–27 outbox+consumer is the next numbered service/saga/testing/observability/security/Terraform slices tracked in the map; do not skip dependency slices.**. Continue in strict numbered order; do not skip dependencies and do not modify applied references in place. Deployment remains blocked until all mandatory gates pass and a deployment report shows PASS for every required category; no cloud deployment is approved by this document.
