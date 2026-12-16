# 20 — Catalog Service DynamoDB Outbox Relay to Kafka Slice Full Reference

> **Reference order:** 20 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/20-CATALOG-SERVICE_OUTBOX_RELAY_KAFKA_SLICE_FULL_REFERENCE.md`
> **Service/scope:** catalog-service DynamoDB outbox relay/publisher -> `ecom.catalog.v1`
> **Slice:** Catalog-service transactional outbox relay that publishes existing DynamoDB outbox items written atomically with product mutations by reference `09` to Kafka topic `ecom.catalog.v1`. Uses the event envelope/schema subjects frozen in reference `19`.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — actual repository contains all files below and final validation passed on 2026-12-16
> **Predecessor references:** `19` contracts foundation; for later slices the immediately preceding numbered outbox/consumer slice
> **Successor in follow-up queue:** `21-ORDER-SERVICE_OUTBOX_RELAY_KAFKA_SLICE_FULL_REFERENCE.md` then `22`–`65` in exact order.
> **Immutability rule:** this document and all earlier numbered `.md` files are immutable after apply. Any later contract/behavior change must be a new numbered reference and a new map log entry.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 20)

**Analogy in plain words:** The catalog desk keeps a carbon-copy new-product tray. A mailroom clerk checks the tray, publishes each note to Kafka, and stamps it sent only after the mailroom confirms receipt.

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
| 1 | Apply relay configuration/publisher/repository changes and tests. | Connects catalog-service transactional outbox to Kafka. | Build passes; relay test compiles. |
| 2 | Run real integration test with Kafka 4.4.0 and DynamoDB Local. | Proves real publish, contract envelope, headers, published mark, attempts. | Relay integration test PASSED. |
| 3 | Check DB outbox state for published rows vs unpublished/failed attempts. | Confirms no lost/duplicate event state. | Published timestamp exists; bad event hits max attempts/last_error. |
| 4 | Run root build. | Ensures relay changes do not regress other services. | All services succeed. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/catalog-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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

- **IMPLEMENTED IN THIS SLICE:** - Added DynamoDB outbox due-item scan repository, relay scheduler and manual cycle result.
- Added synchronous idempotent Kafka producer with `acks=all`, headers, allow-list topic resolver and bounded send timeout.
- Added env-driven configuration and test scheduling disable flag.
- Added real DynamoDB Local + real Kafka 4.4.0 integration test including contract schema assertion and dead-letter/attempt behavior.
- No HTTP API behavior, product persistence transaction, or security configuration changed.
- **OPTIONAL COMPARISON LAB:** none added in this slice. AWS MSK/EventBridge/SQS/KMS/IAM/CloudWatch/Terraform and Confluent Cloud options remain future planned slices `44`–`65`; do not deploy them from this slice.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** OpenShift runtime, HashiCorp Nomad/Consul/Boundary, alternate databases, non-approved event brokers, and any cloud resource created outside Terraform/CI with budget/approval. No cloud deploy or credential was used here.
- **Removed files in this slice:** None

## Slice purpose and implemented scope

Catalog-service transactional outbox relay that publishes existing DynamoDB outbox items written atomically with product mutations by reference `09` to Kafka topic `ecom.catalog.v1`. Uses the event envelope/schema subjects frozen in reference `19`.

Implemented:
- Added DynamoDB outbox due-item scan repository, relay scheduler and manual cycle result.
- Added synchronous idempotent Kafka producer with `acks=all`, headers, allow-list topic resolver and bounded send timeout.
- Added env-driven configuration and test scheduling disable flag.
- Added real DynamoDB Local + real Kafka 4.4.0 integration test including contract schema assertion and dead-letter/attempt behavior.
- No HTTP API behavior, product persistence transaction, or security configuration changed.

Deferred / not in this slice:
- No cloud MSK/IAM/SASL/TLS wiring or Terraform (future `44`–`65`).
- No Schema Registry wire serializer/magic-byte encoding in service producer; registry compatibility gate is reference `19` and contract envelope assertions run in tests.
- No DynamoDB Streams; local slice uses filtered Scan. High-volume production should move to dedicated outbox GSI/Streams or lease-based claim before horizontal relay scaling.
- No observability dashboard/alerts (future observability slice); structured logs and result counters exist.
- No retry backoff/jitter beyond next scheduled poll; attempts increment each failed cycle up to maxAttempts.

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
├── gradle/                                                     # REFERENCE CHECK (unchanged folder structure)
│   └── libs.versions.toml                                      # UPDATED: adds Kafka 4.4.0 clients library
└── services/catalog-service/
    ├── build.gradle                                            # UPDATED: adds libs.kafka.clients
    ├── gradle.lockfile                                         # GENERATED: --write-locks
    └── src/
        ├── main/resources/application.yml                      # UPDATED: ecommerce.outbox.kafka settings
        ├── main/java/com/example/ecommerce/catalog/outbox/
        │   ├── CatalogOutboxRelay.java                         # NEW
        │   ├── CatalogOutboxRepository.java                    # NEW
        │   ├── KafkaOutboxMessagingConfig.java                 # NEW
        │   ├── KafkaOutboxProperties.java                      # NEW
        │   ├── KafkaOutboxSchedulingConfig.java                # NEW
        │   ├── KafkaTopicResolver.java                         # NEW
        │   ├── OutboxEventPublisher.java                       # NEW
        │   └── OutboxMessage.java                              # NEW
        └── test/java/com/example/ecommerce/catalog/
            ├── CatalogOutboxRelayIntegrationTests.java         # NEW
            ├── CatalogServiceApplicationTests.java             # UPDATED: scheduling disabled property
            └── ProductServiceIntegrationTests.java             # UPDATED: scheduling disabled property
```

Removed files: None.

## Complete file-purpose table (every file in this slice)

| Full relative path from workspace root | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml` | UPDATED | Adds pinned Kafka clients version `4.4.0` and `kafka-clients` library alias used by every outbox/consumer slice; all other pins unchanged. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/build.gradle` | UPDATED | Adds `implementation libs.kafka.clients` while preserving validation/OAuth2/AWS DynamoDB dependencies. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.outbox.kafka` env-overridable settings (bootstrap, client id, poll/initial delay, max attempts, batch size, send timeout). |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRelay.java` | NEW | Relay orchestrator for catalog: reads due unpublished outbox rows, publishes synchronously to Kafka, marks published or increments attempt/error; scheduled cycle can be disabled in tests. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRepository.java` | NEW | DynamoDB conditional outbox access/polling. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxMessagingConfig.java` | NEW | Builds idempotent acks=all KafkaProducer bean with bounded timeouts; no Spring Kafka abstraction hides producer settings. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxProperties.java` | NEW | Typed `ecommerce.outbox.kafka` configuration properties with inline comments explaining each operational setting. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxSchedulingConfig.java` | NEW | Conditionally enables Spring scheduling for the relay (`ecommerce.outbox.kafka.scheduling-enabled`) so non-relay tests stay quiet. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaTopicResolver.java` | NEW | Allow-list mapping from eventType prefix to approved Kafka topic; unknown event types fail into outbox retry/DLQ state rather than creating arbitrary topics. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxEventPublisher.java` | NEW | Synchronous producer send with eventId/eventType/correlationId/schemaSubject headers and blocking broker acknowledgement; full payload JSON unchanged. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxMessage.java` | NEW | Internal relay projection record containing outbox row id, eventId, eventType, aggregateId, payload JSON, headers JSON, createdAt and attempts. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogOutboxRelayIntegrationTests.java` | NEW | Real DynamoDB Local + Kafka 4.4.0 integration test: publishes valid catalog event, verifies Kafka key/headers/payload and contract schema, verifies PUBLISHED attribute, verifies unknown event retries to max attempts/dead-letter, verifies no republish. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java` | UPDATED | Adds `ecommerce.outbox.kafka.scheduling-enabled=false` to keep background relay disabled in bootstrap health tests; no assertions changed. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java` | UPDATED | Adds `ecommerce.outbox.kafka.scheduling-enabled=false` to keep background relay disabled in product/security tests; no business/security assertion changed. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle.lockfile` | GENERATED | Gradle dependency lock regenerated by `--write-locks` for Kafka clients and transitive dependencies; never edit manually. |

## Complete file contents (copy-paste full files)

Every new/updated source file is reproduced completely. `GENERATED` lockfiles are reproduced for exact reproducibility evidence; regenerate them with the Gradle command in the validation section rather than editing by hand. Existing unchanged service source files are `REFERENCE CHECK` and are not altered by this slice.
### File 20.1: `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Full application-repository-relative path: `gradle/libs.versions.toml`

Status: `UPDATED` — Adds pinned Kafka clients version `4.4.0` and `kafka-clients` library alias used by every outbox/consumer slice; all other pins unchanged.

```toml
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

[libraries]
spring-boot-dependencies = { module = "org.springframework.boot:spring-boot-dependencies", version.ref = "springBoot" }
spring-boot-starter-webmvc = { module = "org.springframework.boot:spring-boot-starter-webmvc" }
spring-boot-starter-actuator = { module = "org.springframework.boot:spring-boot-starter-actuator" }
spring-security-oauth2-resource-server = { module = "org.springframework.boot:spring-boot-starter-security-oauth2-resource-server" }
spring-boot-starter-test = { module = "org.springframework.boot:spring-boot-starter-test" }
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

[plugins]
springBoot = { id = "org.springframework.boot", version.ref = "springBoot" }
```

### File 20.2: `04_APPLICATION/ecommerce-platform/services/catalog-service/build.gradle`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/build.gradle`

Full application-repository-relative path: `services/catalog-service/build.gradle`

Status: `UPDATED` — Adds `implementation libs.kafka.clients` while preserving validation/OAuth2/AWS DynamoDB dependencies.

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Catalogue bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation libs.spring.security.oauth2.resource.server
    implementation platform(libs.aws.sdk.bom)
    implementation libs.aws.sdk.dynamodb
    implementation libs.kafka.clients

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.core
}
```

### File 20.3: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application.yml`

Full application-repository-relative path: `services/catalog-service/src/main/resources/application.yml`

Status: `UPDATED` — Adds `ecommerce.outbox.kafka` env-overridable settings (bootstrap, client id, poll/initial delay, max attempts, batch size, send timeout).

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

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/catalog-proof}
    audience: ${OAUTH_AUDIENCE:catalog-service}
  catalog:
    endpoint: ${CATALOG_DYNAMODB_ENDPOINT:http://127.0.0.1:18000}
    region: ${CATALOG_DYNAMODB_REGION:us-east-1}
    access-key: ${CATALOG_DYNAMODB_ACCESS_KEY:local}
    secret-key: ${CATALOG_DYNAMODB_SECRET_KEY:local}
    table-name: ${CATALOG_TABLE_NAME:ecom-catalog-local}
    auto-create-table: ${CATALOG_AUTO_CREATE_TABLE:false}
  outbox:
    kafka:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${KAFKA_OUTBOX_CLIENT_ID:catalog-service-outbox-relay}
      poll-interval-ms: ${OUTBOX_POLL_INTERVAL_MS:2000}
      initial-delay-ms: ${OUTBOX_INITIAL_DELAY_MS:2000}
      max-attempts: ${OUTBOX_MAX_ATTEMPTS:10}
      batch-size: ${OUTBOX_BATCH_SIZE:50}
      send-timeout-ms: ${OUTBOX_SEND_TIMEOUT_MS:10000}
```

### File 20.4: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRelay.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRelay.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRelay.java`

Status: `NEW` — Relay orchestrator for catalog: reads due unpublished outbox rows, publishes synchronously to Kafka, marks published or increments attempt/error; scheduled cycle can be disabled in tests.

```java
package com.example.ecommerce.catalog.outbox;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.time.Clock;
import java.util.List;

@Component
public class CatalogOutboxRelay {
    private static final Logger log = LoggerFactory.getLogger(CatalogOutboxRelay.class);

    private final CatalogOutboxRepository repository;
    private final OutboxEventPublisher publisher;
    private final KafkaOutboxProperties properties;
    private final Clock clock;

    public CatalogOutboxRelay(
            CatalogOutboxRepository repository,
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
                log.info("Catalog outbox relay cycle processed={} published={} failed={}",
                        result.processed(), result.published(), result.failed());
            }
        } catch (RuntimeException ex) {
            log.error("Catalog outbox relay cycle failed", ex);
        }
    }

    // Each due row is published then conditionally marked; failure increments attempts for bounded retry/DLQ visibility.
    public RelayResult relayDueEvents() {
        List<OutboxMessage> due = repository.findDue(properties.getBatchSize(), properties.getMaxAttempts());
        int published = 0;
        int failed = 0;
        for (OutboxMessage message : due) {
            try {
                publisher.publish(message);
                repository.markPublished(message.eventId(), clock.instant());
                published++;
            } catch (RuntimeException ex) {
                repository.markFailed(message.eventId(), ex.getMessage());
                failed++;
                log.warn("Catalog outbox event {} publish attempt failed", message.eventId(), ex);
            }
        }
        return new RelayResult(due.size(), published, failed);
    }

    public record RelayResult(int processed, int published, int failed) {
    }
}
```

### File 20.5: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRepository.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRepository.java`

Status: `NEW` — DynamoDB conditional outbox access/polling.

```java
package com.example.ecommerce.catalog.outbox;

import com.example.ecommerce.catalog.config.CatalogDynamoDbProperties;
import org.springframework.stereotype.Repository;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeValue;
import software.amazon.awssdk.services.dynamodb.model.PutItemRequest;
import software.amazon.awssdk.services.dynamodb.model.ScanRequest;
import software.amazon.awssdk.services.dynamodb.model.ScanResponse;
import software.amazon.awssdk.services.dynamodb.model.UpdateItemRequest;

import java.time.Instant;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Repository
public class CatalogOutboxRepository {
    private static final String OUTBOX_PK_PREFIX = "OUTBOX#";

    private final DynamoDbClient dynamoDbClient;
    private final String tableName;

    public CatalogOutboxRepository(DynamoDbClient dynamoDbClient, CatalogDynamoDbProperties properties) {
        this.dynamoDbClient = dynamoDbClient;
        this.tableName = properties.getTableName();
    }

    // Local slice uses a filtered Scan; for high-volume production prefer a dedicated outbox GSI/Streams or lease-based claim.
    // The PUBLISHED_AT condition makes markPublished idempotent under a duplicate relay attempt.
    public List<OutboxMessage> findDue(int limit, int maxAttempts) {
        List<OutboxMessage> messages = new ArrayList<>();
        Map<String, AttributeValue> exclusiveStartKey = null;
        while (messages.size() < limit) {
            ScanRequest.Builder builder = ScanRequest.builder()
                    .tableName(tableName)
                    .filterExpression("begins_with(PK, :prefix) AND attribute_not_exists(PUBLISHED_AT) "
                            + "AND (attribute_not_exists(ATTEMPTS) OR ATTEMPTS < :maxAttempts)")
                    .expressionAttributeValues(Map.of(
                            ":prefix", string(OUTBOX_PK_PREFIX),
                            ":maxAttempts", number(maxAttempts)))
                    .limit(limit);
            if (exclusiveStartKey != null) {
                builder.exclusiveStartKey(exclusiveStartKey);
            }
            ScanResponse response = dynamoDbClient.scan(builder.build());
            for (Map<String, AttributeValue> item : response.items()) {
                messages.add(mapMessage(item));
                if (messages.size() >= limit) {
                    break;
                }
            }
            if (!response.hasLastEvaluatedKey() || response.lastEvaluatedKey().isEmpty()) {
                break;
            }
            exclusiveStartKey = response.lastEvaluatedKey();
        }
        return messages;
    }

    public void markPublished(UUID eventId, Instant publishedAt) {
        Map<String, AttributeValue> key = outboxKey(eventId);
        dynamoDbClient.updateItem(UpdateItemRequest.builder()
                .tableName(tableName)
                .key(key)
                .updateExpression("SET PUBLISHED_AT = :publishedAt, #status = :status REMOVE LAST_ERROR")
                .conditionExpression("attribute_exists(PK) AND attribute_not_exists(PUBLISHED_AT)")
                .expressionAttributeNames(Map.of("#status", "STATUS"))
                .expressionAttributeValues(Map.of(
                        ":publishedAt", string(publishedAt.toString()),
                        ":status", string("PUBLISHED")))
                .build());
    }

    public void markFailed(UUID eventId, String error) {
        Map<String, AttributeValue> key = outboxKey(eventId);
        dynamoDbClient.updateItem(UpdateItemRequest.builder()
                .tableName(tableName)
                .key(key)
                .updateExpression("SET ATTEMPTS = if_not_exists(ATTEMPTS, :zero) + :one, "
                        + "LAST_ERROR = :error, #status = :status")
                .conditionExpression("attribute_exists(PK) AND attribute_not_exists(PUBLISHED_AT)")
                .expressionAttributeNames(Map.of("#status", "STATUS"))
                .expressionAttributeValues(Map.of(
                        ":zero", number(0),
                        ":one", number(1),
                        ":error", string(truncate(error)),
                        ":status", string("RETRY_PENDING")))
                .build());
    }

    public void putOutboxItem(OutboxRecord outbox) {
        Map<String, AttributeValue> item = new HashMap<>();
        item.put("PK", string(OUTBOX_PK_PREFIX + outbox.eventId()));
        item.put("SK", string("EVENT"));
        item.put("EVENT_ID", string(outbox.eventId().toString()));
        item.put("EVENT_TYPE", string(outbox.eventType()));
        item.put("AGGREGATE_ID", string(outbox.aggregateId()));
        item.put("PAYLOAD", string(outbox.payloadJson()));
        item.put("HEADERS", string(outbox.headersJson()));
        item.put("CREATED_AT", string(outbox.createdAt().toString()));
        dynamoDbClient.putItem(PutItemRequest.builder().tableName(tableName).item(item).build());
    }

    public Map<String, AttributeValue> getOutboxItem(UUID eventId) {
        return dynamoDbClient.getItem(software.amazon.awssdk.services.dynamodb.model.GetItemRequest.builder()
                        .tableName(tableName)
                        .key(outboxKey(eventId))
                        .build())
                .item();
    }

    private OutboxMessage mapMessage(Map<String, AttributeValue> item) {
        UUID eventId = UUID.fromString(item.get("EVENT_ID").s());
        return new OutboxMessage(
                UUID.fromString(item.get("PK").s().substring(OUTBOX_PK_PREFIX.length())),
                eventId,
                item.get("EVENT_TYPE").s(),
                item.get("AGGREGATE_ID").s(),
                item.get("PAYLOAD").s(),
                item.containsKey("HEADERS") ? item.get("HEADERS").s() : "{}",
                Instant.parse(item.get("CREATED_AT").s()),
                attributeInt(item.get("ATTEMPTS")));
    }

    private static Map<String, AttributeValue> outboxKey(UUID eventId) {
        return Map.of("PK", string(OUTBOX_PK_PREFIX + eventId), "SK", string("EVENT"));
    }

    private static int attributeInt(AttributeValue value) {
        return value == null || value.n() == null ? 0 : Integer.parseInt(value.n());
    }

    private static String truncate(String value) {
        if (value == null) {
            return "unknown error";
        }
        return value.length() <= 1000 ? value : value.substring(0, 1000);
    }

    private static AttributeValue string(String value) {
        return AttributeValue.builder().s(value).build();
    }

    private static AttributeValue number(long value) {
        return AttributeValue.builder().n(Long.toString(value)).build();
    }
}
```

### File 20.6: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxMessagingConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxMessagingConfig.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxMessagingConfig.java`

Status: `NEW` — Builds idempotent acks=all KafkaProducer bean with bounded timeouts; no Spring Kafka abstraction hides producer settings.

```java
package com.example.ecommerce.catalog.outbox;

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

### File 20.7: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxProperties.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxProperties.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxProperties.java`

Status: `NEW` — Typed `ecommerce.outbox.kafka` configuration properties with inline comments explaining each operational setting.

```java
package com.example.ecommerce.catalog.outbox;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.outbox.kafka")
public class KafkaOutboxProperties {
    // Local Kafka bootstrap by default; production overrides via KAFKA_BOOTSTRAP_SERVERS with TLS/SASL.
    private String bootstrapServers = "127.0.0.1:19092";
    private String clientId = "catalog-service-outbox-relay";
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

### File 20.8: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxSchedulingConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxSchedulingConfig.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxSchedulingConfig.java`

Status: `NEW` — Conditionally enables Spring scheduling for the relay (`ecommerce.outbox.kafka.scheduling-enabled`) so non-relay tests stay quiet.

```java
package com.example.ecommerce.catalog.outbox;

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

### File 20.9: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaTopicResolver.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaTopicResolver.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaTopicResolver.java`

Status: `NEW` — Allow-list mapping from eventType prefix to approved Kafka topic; unknown event types fail into outbox retry/DLQ state rather than creating arbitrary topics.

```java
package com.example.ecommerce.catalog.outbox;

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

### File 20.10: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxEventPublisher.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxEventPublisher.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxEventPublisher.java`

Status: `NEW` — Synchronous producer send with eventId/eventType/correlationId/schemaSubject headers and blocking broker acknowledgement; full payload JSON unchanged.

```java
package com.example.ecommerce.catalog.outbox;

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

### File 20.11: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxMessage.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxMessage.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxMessage.java`

Status: `NEW` — Internal relay projection record containing outbox row id, eventId, eventType, aggregateId, payload JSON, headers JSON, createdAt and attempts.

```java
package com.example.ecommerce.catalog.outbox;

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

### File 20.12: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogOutboxRelayIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogOutboxRelayIntegrationTests.java`

Full application-repository-relative path: `services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogOutboxRelayIntegrationTests.java`

Status: `NEW` — Real DynamoDB Local + Kafka 4.4.0 integration test: publishes valid catalog event, verifies Kafka key/headers/payload and contract schema, verifies PUBLISHED attribute, verifies unknown event retries to max attempts/dead-letter, verifies no republish.

```java
package com.example.ecommerce.catalog;

import com.example.ecommerce.catalog.domain.IdempotencyItem;
import com.example.ecommerce.catalog.domain.Product;
import com.example.ecommerce.catalog.domain.ProductStatus;
import com.example.ecommerce.catalog.outbox.CatalogEventFactory;
import com.example.ecommerce.catalog.outbox.CatalogOutboxRelay;
import com.example.ecommerce.catalog.outbox.CatalogOutboxRepository;
import com.example.ecommerce.catalog.outbox.OutboxRecord;
import com.example.ecommerce.catalog.repository.ProductRepository;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;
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
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.utility.DockerImageName;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeValue;
import software.amazon.awssdk.services.dynamodb.model.ScanRequest;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.NONE,
        properties = "ecommerce.outbox.kafka.scheduling-enabled=false")
class CatalogOutboxRelayIntegrationTests {
    private static final String DYNAMODB_IMAGE =
            "amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86";
    private static final String KAFKA_IMAGE =
            "apache/kafka@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f";
    private static final String TABLE_NAME = "ecom-catalog-outbox-test";
    private static final int KAFKA_PORT = 19092;

    private static final class DynamoDbLocalContainer extends GenericContainer<DynamoDbLocalContainer> {
        DynamoDbLocalContainer() {
            super(DockerImageName.parse(DYNAMODB_IMAGE));
            addExposedPort(8000);
            setCommand("-jar", "DynamoDBLocal.jar", "-inMemory", "-sharedDb");
            setWaitStrategy(Wait.forListeningPort().withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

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

    static final DynamoDbLocalContainer DYNAMODB = new DynamoDbLocalContainer();
    static final KafkaContainer KAFKA = new KafkaContainer();

    static {
        DYNAMODB.start();
        KAFKA.start();
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("ecommerce.catalog.endpoint",
                () -> "http://127.0.0.1:" + DYNAMODB.getMappedPort(8000));
        registry.add("ecommerce.catalog.region", () -> "us-east-1");
        registry.add("ecommerce.catalog.access-key", () -> "local");
        registry.add("ecommerce.catalog.secret-key", () -> "local");
        registry.add("ecommerce.catalog.table-name", () -> TABLE_NAME);
        registry.add("ecommerce.catalog.auto-create-table", () -> "true");
        registry.add("ecommerce.outbox.kafka.bootstrap-servers", () -> "127.0.0.1:" + KAFKA_PORT);
        registry.add("ecommerce.outbox.kafka.poll-interval-ms", () -> "3600000");
        registry.add("ecommerce.outbox.kafka.initial-delay-ms", () -> "3600000");
        registry.add("ecommerce.outbox.kafka.max-attempts", () -> "2");
        registry.add("ecommerce.outbox.kafka.batch-size", () -> "20");
        registry.add("ecommerce.outbox.kafka.send-timeout-ms", () -> "10000");
    }

    @AfterAll
    static void stopContainers() {
        KAFKA.close();
        DYNAMODB.close();
    }

    @Autowired
    ProductRepository productRepository;

    @Autowired
    CatalogOutboxRepository outboxRepository;

    @Autowired
    CatalogOutboxRelay relay;

    @Autowired
    CatalogEventFactory eventFactory;

    @Autowired
    DynamoDbClient dynamoDbClient;

    @Autowired
    ObjectMapper objectMapper;

    @Test
    void relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() throws Exception {
        Instant now = Instant.parse("2026-12-16T10:00:00Z");
        Product product = new Product("prd_relay_1", "SKU-RELAY-1", "Relay Product",
                2599L, "USD", "books", ProductStatus.ACTIVE, 0L, now, now);
        OutboxRecord created = eventFactory.created(product, "corr-relay-1");
        productRepository.create(product,
                new IdempotencyItem("idem-relay-1", "hash-relay-1", product.productId(), now), created);

        UUID failingEventId = UUID.randomUUID();
        Product failingProduct = new Product("prd_relay_2", "SKU-RELAY-2", "Relay Product Two",
                999L, "USD", "books", ProductStatus.ACTIVE, 0L, now, now);
        OutboxRecord failing = new OutboxRecord(failingEventId, "bogus.event.v1",
                failingProduct.productId(), "{}", "{}", now);
        productRepository.create(failingProduct,
                new IdempotencyItem("idem-relay-2", "hash-relay-2", failingProduct.productId(), now), failing);

        CatalogOutboxRelay.RelayResult first = relay.relayDueEvents();
        assertEquals(2, first.processed());
        assertEquals(1, first.published());
        assertEquals(1, first.failed());

        ConsumerRecord<String, String> record = awaitRecord("ecom.catalog.v1", product.productId());
        assertEquals(product.productId(), record.key());
        assertNotNull(record.headers().lastHeader("eventId"));
        assertNotNull(record.headers().lastHeader("eventType"));
        assertNotNull(record.headers().lastHeader("schemaSubject"));
        assertNotNull(record.headers().lastHeader("correlationId"));
        assertEquals(created.eventId().toString(),
                new String(record.headers().lastHeader("eventId").value(), StandardCharsets.UTF_8));
        assertContractEnvelope(objectMapper, record.value(), "catalog.product.created.v1",
                "ecom.catalog.v1-catalog.product.created.v1-value");

        Map<String, AttributeValue> publishedItem = outboxRepository.getOutboxItem(created.eventId());
        assertEquals("PUBLISHED", publishedItem.get("STATUS").s());
        assertNotNull(publishedItem.get("PUBLISHED_AT"));
        assertFalse(publishedItem.containsKey("LAST_ERROR"));

        Map<String, AttributeValue> failedItem = outboxRepository.getOutboxItem(failingEventId);
        assertEquals("1", failedItem.get("ATTEMPTS").n());
        assertTrue(failedItem.get("LAST_ERROR").s().contains("No Kafka topic mapping"));

        CatalogOutboxRelay.RelayResult second = relay.relayDueEvents();
        assertEquals(1, second.processed());
        assertEquals(0, second.published());
        assertEquals(1, second.failed());
        Map<String, AttributeValue> deadLettered = outboxRepository.getOutboxItem(failingEventId);
        assertEquals("2", deadLettered.get("ATTEMPTS").n());
        assertTrue(deadLettered.get("LAST_ERROR").s().contains("No Kafka topic mapping"));

        CatalogOutboxRelay.RelayResult third = relay.relayDueEvents();
        assertEquals(0, third.processed());
        assertEquals(0, third.published());
        assertEquals(0, third.failed());

        List<String> remaining = new ArrayList<>();
        dynamoDbClient.scan(ScanRequest.builder().tableName(TABLE_NAME).build()).items().forEach(item -> {
            if (item.containsKey("PUBLISHED_AT") && item.get("EVENT_ID").s().equals(created.eventId().toString())) {
                remaining.add(item.get("STATUS").s());
            }
        });
        assertEquals(List.of("PUBLISHED"), remaining);
    }

    private static ConsumerRecord<String, String> awaitRecord(String topic, String key) {
        Properties config = new Properties();
        config.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ConsumerConfig.GROUP_ID_CONFIG, "catalog-relay-test-" + UUID.randomUUID());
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
        assertEquals("catalog-service", envelope.get("producer").asString());
        JsonNode payload = envelope.get("payload");
        for (JsonNode required : schema.get("properties").get("payload").get("required")) {
            assertTrue(payload.has(required.asString()), "Missing payload field " + required.asString());
        }
    }
}
```

### File 20.13: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java`

Full application-repository-relative path: `services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java`

Status: `UPDATED` — Adds `ecommerce.outbox.kafka.scheduling-enabled=false` to keep background relay disabled in bootstrap health tests; no assertions changed.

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

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = "ecommerce.outbox.kafka.scheduling-enabled=false")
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

### File 20.14: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java`

Full application-repository-relative path: `services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java`

Status: `UPDATED` — Adds `ecommerce.outbox.kafka.scheduling-enabled=false` to keep background relay disabled in product/security tests; no business/security assertion changed.

```java
package com.example.ecommerce.catalog;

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
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.utility.DockerImageName;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeValue;
import software.amazon.awssdk.services.dynamodb.model.ScanRequest;
import software.amazon.awssdk.services.dynamodb.model.ScanResponse;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.URLEncoder;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = "ecommerce.outbox.kafka.scheduling-enabled=false")
class ProductServiceIntegrationTests {
    private static final String DYNAMODB_IMAGE =
            "amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86";
    private static final String TABLE_NAME = "ecom-catalog-test";
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "catalog-proof";
    private static final String AUDIENCE = "catalog-service";
    private static final String ADMIN_USER = "admin-user";
    private static final String ADMIN_PASSWORD = "admin-pass";
    private static final String READER_USER = "reader-user";
    private static final String READER_PASSWORD = "reader-pass";
    private static final String WRITER_USER = "writer-user";
    private static final String WRITER_PASSWORD = "writer-pass";

    private static final class DynamoDbLocalContainer extends GenericContainer<DynamoDbLocalContainer> {
        DynamoDbLocalContainer() {
            super(DockerImageName.parse(DYNAMODB_IMAGE));
            addExposedPort(8000);
            setCommand("-jar", "DynamoDBLocal.jar", "-inMemory", "-sharedDb");
            setWaitStrategy(Wait.forListeningPort().withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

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

    static final DynamoDbLocalContainer DYNAMODB = new DynamoDbLocalContainer();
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
        DYNAMODB.start();
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String adminAccessToken = masterAdminToken();
        createRealm(adminAccessToken);
        createClientScope(adminAccessToken, "catalog.read");
        createClientScope(adminAccessToken, "catalog.write");
        createClient(adminAccessToken, AUDIENCE, true,
                List.of("catalog.read", "catalog.write"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_USER, ADMIN_PASSWORD);
        createUser(adminAccessToken, READER_USER, READER_PASSWORD);
        createUser(adminAccessToken, WRITER_USER, WRITER_PASSWORD);
        adminToken = passwordToken(AUDIENCE, ADMIN_USER, ADMIN_PASSWORD,
                "openid catalog.read catalog.write");
        readerToken = passwordToken(AUDIENCE, READER_USER, READER_PASSWORD, "openid catalog.read");
        writerToken = passwordToken(AUDIENCE, WRITER_USER, WRITER_PASSWORD, "openid catalog.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_USER, ADMIN_PASSWORD, "openid");
    }

    @DynamicPropertySource
    static void dynamoProperties(DynamicPropertyRegistry registry) {
        registry.add("ecommerce.catalog.endpoint",
                () -> "http://127.0.0.1:" + DYNAMODB.getMappedPort(8000));
        registry.add("ecommerce.catalog.region", () -> "us-east-1");
        registry.add("ecommerce.catalog.access-key", () -> "local");
        registry.add("ecommerce.catalog.secret-key", () -> "local");
        registry.add("ecommerce.catalog.table-name", () -> TABLE_NAME);
        registry.add("ecommerce.catalog.auto-create-table", () -> "true");
        registry.add("ecommerce.security.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
        registry.add("ecommerce.security.audience", () -> AUDIENCE);
    }

    @AfterAll
    static void stopContainers() {
        KEYCLOAK.close();
        DYNAMODB.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    private DynamoDbClient dynamoDbClient;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void createProductIsIdempotentEnforcesSkuUniquenessAndWritesOutbox() throws Exception {
        String body = productBody("SKU-CREATE-1", "Test Product One", 1299, "USD", "books");
        HttpResponse<String> created = post("/v1/products", "create-idem-1", "corr-create-1", body);
        assertEquals(201, created.statusCode(), created.body());
        String productId = JsonPath.read(created.body(), "$.productId");
        assertTrue(productId.startsWith("prd_"));
        assertEquals("SKU-CREATE-1", JsonPath.read(created.body(), "$.sku"));
        assertEquals("ACTIVE", JsonPath.read(created.body(), "$.status"));
        assertEquals(0L, ((Number) JsonPath.read(created.body(), "$.version")).longValue());
        assertEquals("corr-create-1", created.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> fetched = get("/v1/products/" + productId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals("Test Product One", JsonPath.read(fetched.body(), "$.title"));
        HttpResponse<String> bySku = get("/v1/products/by-sku/SKU-CREATE-1");
        assertEquals(200, bySku.statusCode(), bySku.body());
        assertEquals(productId, JsonPath.read(bySku.body(), "$.productId"));

        HttpResponse<String> replay = post("/v1/products", "create-idem-1", "corr-create-2", body);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(productId, JsonPath.read(replay.body(), "$.productId"));
        assertEquals(1, countProductItems("SKU#SKU-CREATE-1"));

        HttpResponse<String> idemConflict = post("/v1/products", "create-idem-1", "corr-create-3",
                productBody("SKU-CREATE-1", "Different Title", 1299, "USD", "books"));
        assertEquals(409, idemConflict.statusCode(), idemConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(idemConflict.body(), "$.code"));

        HttpResponse<String> duplicateSku = post("/v1/products", "create-idem-2", "corr-create-4",
                productBody("SKU-CREATE-1", "Another Product", 500, "USD", "books"));
        assertEquals(409, duplicateSku.statusCode(), duplicateSku.body());
        assertEquals("SKU_ALREADY_EXISTS", JsonPath.read(duplicateSku.body(), "$.code"));

        List<Map<String, AttributeValue>> outbox = outboxItems(productId);
        assertEquals(1, outbox.size());
        assertEquals("catalog.product.created.v1", outbox.get(0).get("EVENT_TYPE").s());
        assertTrue(outbox.get(0).get("PAYLOAD").s().contains(productId));
        assertTrue(outbox.get(0).get("PAYLOAD").s().contains("SKU-CREATE-1"));
    }

    @Test
    void updatePatchVersionConflictsAndArchiveFlowWork() throws Exception {
        HttpResponse<String> created = post("/v1/products", "update-idem-1", "corr-update-1",
                productBody("SKU-UPD-1", "Initial Product", 1000, "USD", "books"));
        assertEquals(201, created.statusCode(), created.body());
        String productId = JsonPath.read(created.body(), "$.productId");

        HttpResponse<String> put = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-1", "Updated Product", 1500, "USD", "books", "ACTIVE", 0));
        assertEquals(200, put.statusCode(), put.body());
        assertEquals("Updated Product", JsonPath.read(put.body(), "$.title"));
        assertEquals(1L, ((Number) JsonPath.read(put.body(), "$.version")).longValue());

        HttpResponse<String> stalePut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-1", "Stale Update", 1600, "USD", "books", "ACTIVE", 0));
        assertEquals(409, stalePut.statusCode(), stalePut.body());
        assertEquals("PRODUCT_VERSION_CONFLICT", JsonPath.read(stalePut.body(), "$.code"));

        HttpResponse<String> patch = patch("/v1/products/" + productId, """
                {"title":"Patched Product","category":"electronics","version":1}
                """);
        assertEquals(200, patch.statusCode(), patch.body());
        assertEquals("Patched Product", JsonPath.read(patch.body(), "$.title"));
        assertEquals("electronics", JsonPath.read(patch.body(), "$.category"));
        assertEquals(2L, ((Number) JsonPath.read(patch.body(), "$.version")).longValue());

        HttpResponse<String> stalePatch = patch("/v1/products/" + productId, """
                {"title":"Stale Patch","version":1}
                """);
        assertEquals(409, stalePatch.statusCode(), stalePatch.body());
        assertEquals("PRODUCT_VERSION_CONFLICT", JsonPath.read(stalePatch.body(), "$.code"));

        HttpResponse<String> other = post("/v1/products", "update-idem-2", "corr-update-2",
                productBody("SKU-UPD-EXISTING", "Existing SKU", 700, "USD", "toys"));
        assertEquals(201, other.statusCode(), other.body());
        HttpResponse<String> skuConflictPut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-EXISTING", "Patched Product", 1500, "USD", "electronics", "ACTIVE", 2));
        assertEquals(409, skuConflictPut.statusCode(), skuConflictPut.body());
        assertEquals("SKU_ALREADY_EXISTS", JsonPath.read(skuConflictPut.body(), "$.code"));

        HttpResponse<String> skuChangePut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-NEW", "Patched Product", 1500, "USD", "electronics", "ACTIVE", 2));
        assertEquals(200, skuChangePut.statusCode(), skuChangePut.body());
        assertEquals("SKU-UPD-NEW", JsonPath.read(skuChangePut.body(), "$.sku"));
        assertEquals(404, get("/v1/products/by-sku/SKU-UPD-1").statusCode());
        assertEquals(200, get("/v1/products/by-sku/SKU-UPD-NEW").statusCode());

        HttpResponse<String> archive = delete("/v1/products/" + productId + "?reason=OBSOLETE", "3");
        assertEquals(200, archive.statusCode(), archive.body());
        assertEquals("ARCHIVED", JsonPath.read(archive.body(), "$.status"));
        assertEquals(4L, ((Number) JsonPath.read(archive.body(), "$.version")).longValue());

        HttpResponse<String> archiveReplay = delete("/v1/products/" + productId + "?reason=OBSOLETE", "3");
        assertEquals(200, archiveReplay.statusCode(), archiveReplay.body());
        assertEquals("ARCHIVED", JsonPath.read(archiveReplay.body(), "$.status"));

        List<String> eventTypes = outboxItems(productId).stream()
                .map(item -> item.get("EVENT_TYPE").s())
                .toList();
        assertEquals(1, eventTypes.stream().filter("catalog.product.created.v1"::equals).count());
        assertEquals(3, eventTypes.stream().filter("catalog.product.updated.v1"::equals).count());
        assertEquals(1, eventTypes.stream().filter("catalog.product.archived.v1"::equals).count());
    }

    @Test
    void listFilteringCursorPaginationValidationAndHealthContractsWork() throws Exception {
        for (int i = 1; i <= 3; i++) {
            HttpResponse<String> created = post("/v1/products", "list-idem-" + i, "corr-list-" + i,
                    productBody("SKU-LIST-" + i, "List Product " + i, 100L * i, "USD", "garden"));
            assertEquals(201, created.statusCode(), created.body());
        }
        HttpResponse<String> firstPage = get("/v1/products?status=ACTIVE&category=garden&limit=2");
        assertEquals(200, firstPage.statusCode(), firstPage.body());
        assertEquals(2, ((List<?>) JsonPath.read(firstPage.body(), "$.products")).size());
        String cursor = JsonPath.read(firstPage.body(), "$.nextCursor");
        assertNotNull(cursor);
        HttpResponse<String> secondPage = get(
                "/v1/products?status=ACTIVE&category=garden&limit=2&cursor=" + cursor);
        assertEquals(200, secondPage.statusCode(), secondPage.body());
        assertEquals(1, ((List<?>) JsonPath.read(secondPage.body(), "$.products")).size());
        assertNull(JsonPath.read(secondPage.body(), "$.nextCursor"));

        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?status=UNKNOWN").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?limit=0").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?cursor=bm90LWEtY3Vyc29y").body(), "$.code"));
        assertEquals(404, get("/v1/products/prd_missing").statusCode());
        assertEquals(404, get("/v1/products/by-sku/NO-SUCH-SKU").statusCode());
        assertEquals(400, post("/v1/products", "bad-validation", "corr-validation",
                "{\"sku\":\"\",\"title\":\"\",\"priceAmountMinor\":-1,\"currency\":\"usd\",\"category\":\"\"}")
                .statusCode());
        assertEquals(400, postNoHeader("/v1/products", """
                {"sku":"SKU-NO-HEADER","title":"No Header","priceAmountMinor":1,"currency":"USD","category":"books"}
                """).statusCode());
        HttpResponse<String> archiveNoHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/products/prd_missing"))
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .DELETE()
                .build());
        assertEquals(400, archiveNoHeader.statusCode(), archiveNoHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(archiveNoHeader.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("catalog-service"));
    }

    @Test
    void concurrentCreatesWithSameSkuProduceExactlyOneSuccess() throws Exception {
        CountDownLatch ready = new CountDownLatch(2);
        CountDownLatch start = new CountDownLatch(1);
        try (ExecutorService executor = Executors.newFixedThreadPool(2)) {
            List<Future<Integer>> futures = new ArrayList<>();
            for (int i = 0; i < 2; i++) {
                int index = i;
                futures.add(executor.submit(() -> {
                    ready.countDown();
                    start.await();
                    return post("/v1/products", "concurrent-idem-" + index, "corr-concurrent-" + index,
                            productBody("SKU-CONCURRENT-1", "Concurrent Product " + index, 250, "USD", "toys"))
                            .statusCode();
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
        assertEquals(1, countProductItems("SKU#SKU-CONCURRENT-1"));
    }

    private List<Map<String, AttributeValue>> outboxItems(String aggregateId) {
        ScanResponse response = dynamoDbClient.scan(ScanRequest.builder()
                .tableName(TABLE_NAME)
                .filterExpression("begins_with(PK, :prefix) AND AGGREGATE_ID = :aggregateId")
                .expressionAttributeValues(Map.of(
                        ":prefix", AttributeValue.builder().s("OUTBOX#").build(),
                        ":aggregateId", AttributeValue.builder().s(aggregateId).build()))
                .build());
        return response.items();
    }

    private int countProductItems(String pk) {
        ScanResponse response = dynamoDbClient.scan(ScanRequest.builder()
                .tableName(TABLE_NAME)
                .filterExpression("PK = :pk")
                .expressionAttributeValues(Map.of(
                        ":pk", AttributeValue.builder().s(pk).build()))
                .build());
        return response.count() == null ? response.items().size() : response.count();
    }

    private static String productBody(
            String sku, String title, long priceAmountMinor, String currency, String category) {
        return """
                {"sku":"%s","title":"%s","priceAmountMinor":%d,"currency":"%s","category":"%s"}
                """.formatted(sku, title, priceAmountMinor, currency, category);
    }

    private static String updateBody(
            String sku, String title, long priceAmountMinor, String currency,
            String category, String status, long version) {
        return """
                {"sku":"%s","title":"%s","priceAmountMinor":%d,"currency":"%s","category":"%s","status":"%s","version":%d}
                """.formatted(sku, title, priceAmountMinor, currency, category, status, version);
    }

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> postNoHeader(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> put(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(10))
                .PUT(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> patch(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(10))
                .method("PATCH", HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> delete(String path, String ifMatch) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Authorization", "Bearer " + adminToken)
                .header("If-Match", ifMatch)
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
                .timeout(Duration.ofSeconds(5))
                .GET();
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> postWithToken(
            String path, String idempotencyKey, String token, String body) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> send(HttpRequest request) throws Exception {
        return client.send(request, HttpResponse.BodyHandlers.ofString());
    }
    @Test
    void securityEnforcesJwtAudienceAndScopesWithProblemDetails() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/products"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/products", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/products", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> readerGet = getWithToken("/v1/products?limit=5", readerToken);
        assertEquals(200, readerGet.statusCode(), readerGet.body());
        HttpResponse<String> readerPost = postWithToken("/v1/products", "security-idem-reader",
                readerToken, productBody("SKU-SEC-READER", "Reader Forbidden", 100, "USD", "books"));
        assertEquals(403, readerPost.statusCode(), readerPost.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerPost.body(), "$.code"));

        HttpResponse<String> writerGet = getWithToken("/v1/products?limit=5", writerToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));
        HttpResponse<String> writerPost = postWithToken("/v1/products", "security-idem-writer",
                writerToken, productBody("SKU-SEC-WRITER", "Writer Allowed", 200, "USD", "books"));
        assertEquals(201, writerPost.statusCode(), writerPost.body());
        assertEquals("SKU-SEC-WRITER", JsonPath.read(writerPost.body(), "$.sku"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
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
                {"name":"%s","description":"Catalog API scope %s","protocol":"openid-connect",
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
        String mapper = withAudience
                ? """
                  "protocolMappers":[{"name":"catalog-audience","protocol":"openid-connect",
                   "protocolMapper":"oidc-audience-mapper",
                   "config":{"included.client.audience":"%s","access.token.claim":"true",
                   "id.token.claim":"false"}}],
                  """.formatted(AUDIENCE)
                : "";
        String body = """
                {"clientId":"%s","enabled":true,"publicClient":true,
                 "directAccessGrantsEnabled":true,"standardFlowEnabled":false,
                 "protocol":"openid-connect",
                 "optionalClientScopes":[%s],
                 %s
                 "fullScopeAllowed":true}
                """.formatted(clientId, scopesJson, mapper);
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

### File 20.15: `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle.lockfile`

Full application-repository-relative path: `services/catalog-service/gradle.lockfile`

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
io.netty:netty-buffer:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-base:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-compression:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-http2:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-http:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-marshalling:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-protobuf:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-common:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-handler:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-resolver:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-transport-classes-epoll:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-transport-native-unix-common:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-transport:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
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
org.apache.httpcomponents.client5:httpclient5:5.6.5=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.apache.httpcomponents.core5:httpcore5-h2:5.4.4=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.apache.httpcomponents.core5:httpcore5:5.4.4=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.apache.kafka:kafka-clients:4.4.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.logging.log4j:log4j-api:2.26.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.logging.log4j:log4j-to-slf4j:2.26.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-core:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-el:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-websocket:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apiguardian:apiguardian-api:1.1.2=testCompileClasspath
org.assertj:assertj-core:3.27.7=testCompileClasspath,testRuntimeClasspath
org.awaitility:awaitility:4.3.0=testCompileClasspath,testRuntimeClasspath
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
org.reactivestreams:reactive-streams:1.0.4=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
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
org.springframework.boot:spring-boot-health:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-http-converter:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-jackson:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-metrics:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-observation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-security-oauth2-resource-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-security:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-servlet:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-actuator:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-jackson:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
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
org.springframework:spring-test:7.1.0=testCompileClasspath,testRuntimeClasspath
org.springframework:spring-web:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-webmvc:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-bom:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers:2.0.5=testCompileClasspath,testRuntimeClasspath
org.xerial.snappy:snappy-java:1.1.10.7=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.xmlresolver:xmlresolver:6.1.0=checkstyle
org.xmlunit:xmlunit-core:2.14.0=testCompileClasspath,testRuntimeClasspath
org.yaml:snakeyaml:2.7=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:annotations:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:apache5-client:2.61.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
software.amazon.awssdk:auth:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:aws-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:aws-json-protocol:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:bom:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:checksums-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:checksums:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:dynamodb:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:endpoints-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:eventstream:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-auth-aws-eventstream:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-auth-aws:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-auth-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-auth:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-client-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:identity-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:json-utils:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:metrics-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:netty-nio-client:2.61.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
software.amazon.awssdk:profiles:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:protocol-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:regions:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:retries-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:retries:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:sdk-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:third-party-jackson-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:utils-lite:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:utils:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-core:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-databind:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson:jackson-bom:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
empty=annotationProcessor,developmentOnly,testAndDevelopmentOnly,testAnnotationProcessor
```

---

## Production impact, situation-based choices, pros/cons and warnings

| Choice | Situation | Pros | Cons / production impact |
|---|---|---|---|
| DynamoDB outbox poll + conditional update | Course/local DynamoDB table already has atomic product+outbox transact write | No table schema migration or Streams infra; works with DynamoDB Local | Filtered Scan cost grows with table size; not horizontally safe without claim/lease; production should use GSI/Streams or leader election |
| Synchronous Kafka send then DB mark | Need no acknowledged loss and honest published state | Only marks PUBLISHED after broker ack; failure leaves retryable state | Crash between ack and mark yields duplicate delivery (at-least-once); consumers must dedupe by eventId |
| Idempotent producer acks=all | Broker/network retries must not silently lose records | Strong durability and producer retry safety within a session | Does not dedupe across producer sessions; client-id/env must be unique per instance in production |
| Allow-list topic resolver | Malformed/internal eventType must not create arbitrary topics | Prevents topic injection/sprawl; failure visible in outbox LAST_ERROR | Unknown events never publish; operators must fix and replay |
| Scheduling disable property | Existing integration tests use same Spring context | Prevents background Kafka traffic/port contention in tests | Tests that exercise scheduling must not accidentally set false; production defaults true |
| No card/raw PII in catalog events | Public catalog data only | Schema validation and event payload safe | Never add supplier secrets/private pricing to catalog event payload |

### Warnings — what NOT to implement wrongly

1. Do **not** publish directly from `ProductService`/controller after DB commit; that recreates the dual-write bug reference `09` avoided. Keep outbox write in the same DynamoDB transaction.
2. Do **not** change `KafkaTopicResolver` to derive arbitrary topics from untrusted event strings; keep allow-list mapping.
3. Do **not** mark the outbox row PUBLISHED before broker acknowledgement or on exception; that loses events permanently.
4. Do **not** assume exactly-once end-to-end. Duplicate delivery after a crash is expected; consumers (`26`/`27`) must remain idempotent by eventId.
5. Do **not** turn off Kafka producer `acks=all` or idempotence to “improve speed” without a new ADR and measured durability tradeoff.
6. Do **not** use the DynamoDB filtered Scan pattern at large scale without adding the production claim/lease/GSI/Streams design from the roadmap; note it as a known scaling limitation.
7. Do **not** put AWS credentials or Schema Registry URLs into source; production uses IAM/SASL/TLS env/secret injection, never local defaults.
8. Do **not** bypass `contracts/schemas/events/catalog.product.*.v1.schema.json` shape; contract changes require a new numbered contract reference and compatibility/dual-publish plan.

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
cd services/catalog-service
./gradlew --no-daemon --console=plain --write-locks clean build
```

Test executed by the service build (real DynamoDB Local + real Kafka 4.4.0, pinned images):
- `CatalogOutboxRelayIntegrationTests > relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() PASSED`
- Existing `CatalogServiceApplicationTests` 3 health bootstrap tests PASSED.
- Existing `ProductServiceIntegrationTests` 5 product/security tests PASSED.

What the relay test actually proves:
1. Product+outbox item created through the real repository against DynamoDB Local.
2. `relayDueEvents()` publishes a real Kafka record to `ecom.catalog.v1` keyed by aggregate/product id.
3. Kafka headers include `eventId`, `eventType`, `schemaSubject`, `correlationId`.
4. Consumed value matches `contracts/schemas/events/catalog.product.created.v1.schema.json` required envelope/payload fields, const eventType/subject, producer and version.
5. DynamoDB outbox item becomes `STATUS=PUBLISHED`, has `PUBLISHED_AT`, no `LAST_ERROR`.
6. An outbox row with unknown eventType fails topic resolution, increments `ATTEMPTS`, records `LAST_ERROR`, reaches maxAttempts=2 and is not retried on the third cycle.
7. No successful row is republished.

### Actual final test result (root `./scripts/build-all.sh` run on 2026-12-16)

```text
Final root build: `./scripts/build-all.sh` passed all 8 services (`catalog-service` 9 tests passed, BUILD SUCCESSFUL). ECJ `-warn:+resource,+unused` 0 warnings/0 errors for catalog and all other changed services. Contracts + wrappers gates passed.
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

- First implementation attempt failed at test compile because Kafka container port binding mapped host `19092` to container `19092` while Kafka listens on `9092`. Fixed to bind host `19092 -> container 9092` and wait for listening port; then passed. This is documented honestly rather than hiding the failure.
- Existing catalog tests initially triggered the background relay producer/scheduler in their Spring contexts. Added typed `ecommerce.outbox.kafka.scheduling-enabled=false` test property only; no production behavior suppressed.
- Checkstyle initially flagged one unused import and Jackson 3 `asText()` deprecation under `-Werror`; fixed to `asString()` and removed unused import. Final build and ECJ clean.
- No test mocks or cloud calls were used.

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

This slice is `20`. Next reference-creation/apply flow is: **`21-ORDER-SERVICE_OUTBOX_RELAY_KAFKA_SLICE_FULL_REFERENCE.md` then `22`–`65` in exact order.**. Continue in strict numbered order; do not skip dependencies and do not modify applied references in place. Deployment remains blocked until all mandatory gates pass and a deployment report shows PASS for every required category; no cloud deployment is approved by this document.
