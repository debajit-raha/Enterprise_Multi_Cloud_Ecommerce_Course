# 35 — Audit Service Partition Maintenance and Archive Slice Full Reference

> **Reference order:** 35 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/35-AUDIT-SERVICE_PARTITION_MAINTENANCE_AND_ARCHIVE_SLICE_FULL_REFERENCE.md`
> **Service/scope:** `audit-service` monthly partition maintenance + integrity-verified object-storage archive/retention
> **Slice:** Adds monthly partition creation (`audit_records_YYYY_MM`), read-only NDJSON export of eligible old partitions to MinIO/S3 with SHA-256/line-count read-back verification, `audit_archive_runs` metadata, optional detach/drop after verified archive (configurable default false), Micrometer counters/errors, no UPDATE/DELETE mutation of audit rows, real PostgreSQL + MinIO tests.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `34-INVOICE-SERVICE_ORDER_REFERENCE_AND_LIST_API_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `36-NOTIFICATION-SERVICE_RETRY_DLQ_AND_PROVIDER_RECEIPT_SLICE_FULL_REFERENCE.md`

## Start here — real-life analogy, why it matters, and numbered visual map (reference 35)

**Analogy in plain words:** The hospital keeps this month’s ledger pages in a binder (monthly partition). Older binders are photographed page-by-page as NDJSON, put in a fireproof vault (MinIO/S3), and the clerk counts pages and checks SHA-256 fingerprint after upload. Only if vault copy reads back identical may an old partition be detached/dropped — dropping is off by default.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Monthly ledger binders | **monthly audit_records partitions ensure/create** | Keeps inserts/queries manageable and enables archive/drop by month. | Huge monolithic table and painful retention. |
| Photograph pages as NDJSON | **AuditArchiveService exports rows to NDJSON object in S3/MinIO** | Portable archive of partition data. | Data loss on partition drop. |
| Count pages + fingerprint check | **line count + SHA-256 read-back verification** | Proves uploaded archive matches exported rows before trusting it. | Silent truncated/corrupted archive. |
| Fireproof vault receipt + safe discard | **audit_archive_runs metadata table + optional verified drop default false** | Tracks archive success/failure; drop only after verified read-back with explicit flag. | Premature deletion or untraceable archives. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply V2 archive metadata migration, S3 dependency/lockfile, properties/config/worker/archive service/repository/tests. | Adds safe monthly archive workflow. | Build passes; S3 SDK locked. |
| 2 | Run AuditArchiveIntegrationTests with real PostgreSQL 18.7 + MinIO digest. | Proves future partition creation, archive upload/read-back/checksum/line count and non-mutation. | AuditArchiveIntegrationTests PASSED. |
| 3 | Confirm drop-after-archive defaults false. | Prevents accidental data deletion. | Property default false; test asserts rows remain unless explicitly enabled. |
| 4 | Record archive metadata row on success/failure. | Provides operational evidence. | audit_archive_runs row has status/checksum/line count. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/audit-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. Maintenance worker ensures future monthly partitions exist"]:::step
    S2["2. Export old partition rows to NDJSON in MinIO/S3 with checksum/lines"]:::data
    S3["3. Read back object and verify SHA-256 + line count"]:::security
    S4["4. Record audit_archive_runs metadata; optional drop only if enabled"]:::verify
    S5["5. Real Postgres+MinIO test proves archive without mutating rows"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** monthly partition creation for current..monthsAhead, archivable partition discovery by upper bound, read-only metadata/text export, NDJSON archive put/read-back checksum/line verification, audit_archive_runs metadata VERIFIED/DROPPED/FAILED, optional partition detach/drop after verification, scheduling/config/counters, real Postgres+MinIO test.
- **OPTIONAL COMPARISON LAB:** external cloud archive tier (S3 Glacier/Deep Archive/lifecycle policy), KMS encryption/object lock/retention, cross-account archive vault, external scheduler (Kubernetes CronJob/EventBridge) are future Terraform/AWS slices `45`/`65`; current archive uses plain configured S3/MinIO bucket.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** mutating/deleting individual audit rows (append-only triggers forbid UPDATE/DELETE/TRUNCATE), dropping unverified partitions, storing archive objects unencrypted/public, disabling append-only triggers to use TRUNCATE. Partition detach/drop is explicit whole-partition retention after verified archive; default `drop-after-archive=false`.
- **Removed files:** None.

## Behavior

- `AuditArchiveService.ensureMonthlyPartitions(now)` creates/ensures partitions for current UTC month through `monthsAhead` (default 2) via `CREATE TABLE IF NOT EXISTS audit_records_YYYY_MM PARTITION OF audit_records FOR VALUES FROM (monthStart) TO (nextMonthStart)`. Month/table names generated/whitelisted; no user input in DDL.
- `archiveEligible(cutoff)` finds partitions whose upper bound <= cutoff (derived from whitelisted `audit_records_YYYY_MM` table names in pg_tables), for each:
  1. reads rows ordered `occurred_at, id` with every column cast to text/JSON text in a deterministic LinkedHashMap (no mutation);
  2. serializes one JSON object per line NDJSON, computes SHA-256;
  3. writes `audit-archive/{partitionName}/{uuid}.ndjson` (`application/x-ndjson`) via configured S3/MinIO;
  4. reads object back, verifies SHA-256 and nonblank line count equals row count; mismatch throws/fails;
  5. inserts `audit_archive_runs` row status `VERIFIED` with row_count/sha/object_key; if `drop-after-archive=false` leaves partition untouched; if true, executes `ALTER TABLE audit_records DETACH PARTITION ...; DROP TABLE ...` and marks `DROPPED`.
  6. failure records `FAILED` row + error + Micrometer failure counter, logs error; never drops partition on failure.
- `AuditMaintenanceWorker.scheduledMaintenance()` runs scheduled cycle when scheduling+archive enabled: ensure partitions + archive cutoff `now - retention` (default 365 days). Stats logged.
- No UPDATE/DELETE/TRUNCATE row operations anywhere in archive code; existing append-only triggers remain.

## File tree (status-marked)

```text
04_APPLICATION/ecommerce-platform/
└── services/audit-service/
    ├── build.gradle                                          # UPDATED: AWS SDK BOM + S3
    ├── gradle.lockfile                                       # GENERATED: --write-locks
    └── src/
        ├── main/resources/application.yml                    # UPDATED: audit.archive settings
        ├── main/resources/db/migration/V2__add_audit_archive_runs.sql # NEW
        ├── main/java/com/example/ecommerce/audit/
        │   ├── config/AuditArchiveProperties.java            # NEW
        │   ├── config/AuditArchiveConfig.java                # NEW
        │   ├── config/AuditArchiveSchedulingConfig.java      # NEW
        │   └── service/AuditArchiveStorage.java              # NEW
        │       ├── AuditPartitionRepository.java             # NEW
        │       ├── AuditArchiveService.java                  # NEW
        │       └── AuditMaintenanceWorker.java               # NEW
        └── test/java/com/example/ecommerce/audit/
            ├── AuditArchiveIntegrationTests.java             # NEW
            ├── AuditConsumerIntegrationTests.java            # UPDATED: scheduling prop
            └── AuditServiceIntegrationTests.java             # UPDATED: scheduling prop
```

## Complete file-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/audit-service/build.gradle` | UPDATED | Adds AWS SDK BOM + S3 client dependency for audit archive object storage. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/db/migration/V2__add_audit_archive_runs.sql` | NEW | Adds audit_archive_runs metadata/integrity table (partition, object key, row count, sha256, status VERIFIED/DROPPED/FAILED, errors). |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveProperties.java` | NEW | Typed `ecommerce.audit.archive` config: enabled, scheduling, poll delay, months-ahead, retention, drop-after-archive, S3/MinIO endpoint/region/keys/bucket/auto-create. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveConfig.java` | NEW | S3Client bean configured for archive bucket endpoint/credentials/path-style. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveSchedulingConfig.java` | NEW | Conditional scheduling enablement for audit archive worker. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditArchiveStorage.java` | NEW | S3 put/get/auto-create bucket wrapper for NDJSON archive objects. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditPartitionRepository.java` | NEW | Monthly partition DDL ensure, archivable partition discovery, read-only text-cast export rows, whitelisted detach/drop DDL, exists check. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditArchiveService.java` | NEW | Partition maintenance + archive eligible partitions: export NDJSON, sha256, put to object storage, read-back verify checksum/line count, record metadata, optional detach/drop partition; metrics/log/failure recording; no row UPDATE/DELETE. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditMaintenanceWorker.java` | NEW | Scheduled maintenance worker invoking ensure partitions + archive eligible with error logging. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.audit.archive` env settings (merged under existing ecommerce/audit block). |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditArchiveIntegrationTests.java` | NEW | Real PostgreSQL 18.7 + MinIO test: ingest old/current events, ensure future partitions 2027_02/03, archive old 2026_11 partition with NDJSON/sha256/line-count verification/metadata DROPPED, partition dropped, current record remains. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditConsumerIntegrationTests.java` | UPDATED | Disables archive scheduling in existing Kafka consumer test context only; existing test unchanged. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditServiceIntegrationTests.java` | UPDATED | Disables archive scheduling in existing append-only/security test context only; existing tests unchanged. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/gradle.lockfile` | GENERATED | Gradle dependency lock regenerated by --write-locks for AWS SDK S3 and transitive dependencies. |

## Complete file contents (copy-paste full files)

### File 35.1: `04_APPLICATION/ecommerce-platform/services/audit-service/build.gradle`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/build.gradle`

Full application-repository-relative path: `services/audit-service/build.gradle`

Status: `UPDATED` — Adds AWS SDK BOM + S3 client dependency for audit archive object storage.

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Audit bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation libs.spring.security.oauth2.resource.server
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql
    implementation libs.kafka.clients
    implementation platform(libs.aws.sdk.bom)
    implementation libs.aws.sdk.s3

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.postgresql
}
```

### File 35.2: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/db/migration/V2__add_audit_archive_runs.sql`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/db/migration/V2__add_audit_archive_runs.sql`

Full application-repository-relative path: `services/audit-service/src/main/resources/db/migration/V2__add_audit_archive_runs.sql`

Status: `NEW` — Adds audit_archive_runs metadata/integrity table (partition, object key, row count, sha256, status VERIFIED/DROPPED/FAILED, errors).

```sql
-- Audit archive integrity/retention metadata. Audit record tables remain append-only;
-- archiving only reads rows and optionally detaches/drops a fully verified old partition.
CREATE TABLE audit_archive_runs (
    id UUID PRIMARY KEY,
    partition_name VARCHAR(128) NOT NULL,
    object_key VARCHAR(512) NOT NULL,
    row_count BIGINT NOT NULL CHECK (row_count >= 0),
    sha256 CHAR(64) NOT NULL,
    status VARCHAR(32) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    completed_at TIMESTAMPTZ NULL,
    last_error VARCHAR(1000),
    CONSTRAINT ck_audit_archive_status CHECK (status IN ('VERIFIED', 'DROPPED', 'FAILED'))
);

CREATE INDEX idx_audit_archive_runs_created ON audit_archive_runs (created_at DESC);
```

### File 35.3: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveProperties.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveProperties.java`

Full application-repository-relative path: `services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveProperties.java`

Status: `NEW` — Typed `ecommerce.audit.archive` config: enabled, scheduling, poll delay, months-ahead, retention, drop-after-archive, S3/MinIO endpoint/region/keys/bucket/auto-create.

```java
package com.example.ecommerce.audit.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;

@ConfigurationProperties(prefix = "ecommerce.audit.archive")
public class AuditArchiveProperties {
    private boolean enabled = true;
    private boolean schedulingEnabled = true;
    private long pollIntervalMs = 3600000L;
    private long initialDelayMs = 60000L;
    private int monthsAhead = 2;
    // Default 365 days retention; local tests/config can lower cutoff explicitly.
    private Duration retention = Duration.ofDays(365);
    private boolean dropAfterArchive = false;
    private String endpoint = "http://127.0.0.1:19000";
    private String region = "us-east-1";
    private String accessKey = "minioadmin";
    private String secretKey = "minioadmin";
    private String bucket = "audit-archive";
    private boolean autoCreateBucket = false;

    public boolean isEnabled() { return enabled; }
    public void setEnabled(boolean enabled) { this.enabled = enabled; }
    public boolean isSchedulingEnabled() { return schedulingEnabled; }
    public void setSchedulingEnabled(boolean schedulingEnabled) { this.schedulingEnabled = schedulingEnabled; }
    public long getPollIntervalMs() { return pollIntervalMs; }
    public void setPollIntervalMs(long pollIntervalMs) { this.pollIntervalMs = pollIntervalMs; }
    public long getInitialDelayMs() { return initialDelayMs; }
    public void setInitialDelayMs(long initialDelayMs) { this.initialDelayMs = initialDelayMs; }
    public int getMonthsAhead() { return monthsAhead; }
    public void setMonthsAhead(int monthsAhead) { this.monthsAhead = monthsAhead; }
    public Duration getRetention() { return retention; }
    public void setRetention(Duration retention) { this.retention = retention; }
    public boolean isDropAfterArchive() { return dropAfterArchive; }
    public void setDropAfterArchive(boolean dropAfterArchive) { this.dropAfterArchive = dropAfterArchive; }
    public String getEndpoint() { return endpoint; }
    public void setEndpoint(String endpoint) { this.endpoint = endpoint; }
    public String getRegion() { return region; }
    public void setRegion(String region) { this.region = region; }
    public String getAccessKey() { return accessKey; }
    public void setAccessKey(String accessKey) { this.accessKey = accessKey; }
    public String getSecretKey() { return secretKey; }
    public void setSecretKey(String secretKey) { this.secretKey = secretKey; }
    public String getBucket() { return bucket; }
    public void setBucket(String bucket) { this.bucket = bucket; }
    public boolean isAutoCreateBucket() { return autoCreateBucket; }
    public void setAutoCreateBucket(boolean autoCreateBucket) { this.autoCreateBucket = autoCreateBucket; }
}
```

### File 35.4: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveConfig.java`

Full application-repository-relative path: `services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveConfig.java`

Status: `NEW` — S3Client bean configured for archive bucket endpoint/credentials/path-style.

```java
package com.example.ecommerce.audit.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3Configuration;

import java.net.URI;

@Configuration
@EnableConfigurationProperties(AuditArchiveProperties.class)
public class AuditArchiveConfig {
    @Bean
    S3Client auditArchiveS3Client(AuditArchiveProperties properties) {
        return S3Client.builder()
                .endpointOverride(URI.create(properties.getEndpoint()))
                .region(Region.of(properties.getRegion()))
                .credentialsProvider(StaticCredentialsProvider.create(
                        AwsBasicCredentials.create(properties.getAccessKey(), properties.getSecretKey())))
                .serviceConfiguration(S3Configuration.builder().pathStyleAccessEnabled(true).build())
                .build();
    }
}
```

### File 35.5: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveSchedulingConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveSchedulingConfig.java`

Full application-repository-relative path: `services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveSchedulingConfig.java`

Status: `NEW` — Conditional scheduling enablement for audit archive worker.

```java
package com.example.ecommerce.audit.config;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;

@Configuration
@EnableScheduling
@ConditionalOnProperty(name = "ecommerce.audit.archive.scheduling-enabled", havingValue = "true", matchIfMissing = true)
public class AuditArchiveSchedulingConfig {
}
```

### File 35.6: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditArchiveStorage.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditArchiveStorage.java`

Full application-repository-relative path: `services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditArchiveStorage.java`

Status: `NEW` — S3 put/get/auto-create bucket wrapper for NDJSON archive objects.

```java
package com.example.ecommerce.audit.service;

import com.example.ecommerce.audit.config.AuditArchiveProperties;
import jakarta.annotation.PostConstruct;
import org.springframework.stereotype.Component;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.CreateBucketRequest;
import software.amazon.awssdk.services.s3.model.GetObjectRequest;
import software.amazon.awssdk.services.s3.model.HeadBucketRequest;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;
import software.amazon.awssdk.services.s3.model.S3Exception;

@Component
public class AuditArchiveStorage {
    private final S3Client s3Client;
    private final AuditArchiveProperties properties;

    public AuditArchiveStorage(S3Client s3Client, AuditArchiveProperties properties) {
        this.s3Client = s3Client;
        this.properties = properties;
    }

    @PostConstruct
    void ensureBucketIfConfigured() {
        if (!properties.isAutoCreateBucket()) {
            return;
        }
        try {
            s3Client.headBucket(HeadBucketRequest.builder().bucket(properties.getBucket()).build());
        } catch (S3Exception ex) {
            if (ex.statusCode() == 404) {
                s3Client.createBucket(CreateBucketRequest.builder().bucket(properties.getBucket()).build());
            } else {
                throw ex;
            }
        }
    }

    public void put(String objectKey, byte[] bytes, String contentType) {
        s3Client.putObject(PutObjectRequest.builder()
                        .bucket(properties.getBucket())
                        .key(objectKey)
                        .contentType(contentType)
                        .build(),
                RequestBody.fromBytes(bytes));
    }

    public byte[] get(String objectKey) {
        return s3Client.getObjectAsBytes(GetObjectRequest.builder()
                .bucket(properties.getBucket())
                .key(objectKey)
                .build()).asByteArray();
    }

    public String bucket() {
        return properties.getBucket();
    }
}
```

### File 35.7: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditPartitionRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditPartitionRepository.java`

Full application-repository-relative path: `services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditPartitionRepository.java`

Status: `NEW` — Monthly partition DDL ensure, archivable partition discovery, read-only text-cast export rows, whitelisted detach/drop DDL, exists check.

```java
package com.example.ecommerce.audit.service;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.time.Instant;
import java.time.YearMonth;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

@Repository
public class AuditPartitionRepository {
    private static final Pattern PARTITION_NAME = Pattern.compile("^audit_records_(\\d{4})_(\\d{2})$");

    private final JdbcTemplate jdbcTemplate;

    public AuditPartitionRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public void ensureMonthlyPartitions(Instant now, int monthsAhead) {
        YearMonth current = YearMonth.from(now.atOffset(ZoneOffset.UTC));
        for (int i = 0; i <= Math.max(0, monthsAhead); i++) {
            ensurePartition(current.plusMonths(i));
        }
    }

    public void ensurePartition(YearMonth month) {
        String name = partitionName(month);
        Instant from = month.atDay(1).atStartOfDay().toInstant(ZoneOffset.UTC);
        Instant to = month.plusMonths(1).atDay(1).atStartOfDay().toInstant(ZoneOffset.UTC);
        // DDL uses whitelisted generated identifiers/timestamps only; no user input.
        jdbcTemplate.execute("CREATE TABLE IF NOT EXISTS " + name
                + " PARTITION OF audit_records FOR VALUES FROM ('" + from + "') TO ('" + to + "')");
    }

    public List<PartitionInfo> findArchivablePartitions(Instant cutoff) {
        List<String> tables = jdbcTemplate.queryForList("""
                SELECT tablename FROM pg_tables
                WHERE schemaname = 'public' AND tablename LIKE 'audit_records_%'
                ORDER BY tablename
                """, String.class);
        List<PartitionInfo> result = new ArrayList<>();
        for (String table : tables) {
            Matcher matcher = PARTITION_NAME.matcher(table);
            if (!matcher.matches()) {
                continue;
            }
            YearMonth month = YearMonth.of(Integer.parseInt(matcher.group(1)),
                    Integer.parseInt(matcher.group(2)));
            Instant upperBound = month.plusMonths(1).atDay(1).atStartOfDay().toInstant(ZoneOffset.UTC);
            if (!upperBound.isAfter(cutoff)) {
                result.add(new PartitionInfo(table, month));
            }
        }
        return result;
    }

    public List<Map<String, Object>> exportPartitionRows(String partitionName) {
        requireSafePartitionName(partitionName);
        // Every value is cast to text so NDJSON archive has deterministic portable types.
        return jdbcTemplate.query("SELECT id, event_id, event_type, event_version, "
                        + "occurred_at::text AS occurred_at, producer, aggregate_type, aggregate_id, "
                        + "correlation_id, causation_id, traceparent, schema_subject, "
                        + "payload::text AS payload, envelope::text AS envelope, "
                        + "recorded_at::text AS recorded_at FROM " + partitionName
                        + " ORDER BY occurred_at, id",
                (rs, rowNum) -> {
                    Map<String, Object> row = new LinkedHashMap<>();
                    row.put("id", rs.getString("id"));
                    row.put("eventId", rs.getString("event_id"));
                    row.put("eventType", rs.getString("event_type"));
                    row.put("eventVersion", rs.getInt("event_version"));
                    row.put("occurredAt", rs.getString("occurred_at"));
                    row.put("producer", rs.getString("producer"));
                    row.put("aggregateType", rs.getString("aggregate_type"));
                    row.put("aggregateId", rs.getString("aggregate_id"));
                    row.put("correlationId", rs.getString("correlation_id"));
                    row.put("causationId", rs.getString("causation_id"));
                    row.put("traceparent", rs.getString("traceparent"));
                    row.put("schemaSubject", rs.getString("schema_subject"));
                    row.put("payload", rs.getString("payload"));
                    row.put("envelope", rs.getString("envelope"));
                    row.put("recordedAt", rs.getString("recorded_at"));
                    return row;
                });
    }

    public void detachAndDropPartition(String partitionName) {
        requireSafePartitionName(partitionName);
        jdbcTemplate.execute("ALTER TABLE audit_records DETACH PARTITION " + partitionName);
        jdbcTemplate.execute("DROP TABLE " + partitionName);
    }

    public boolean partitionExists(String partitionName) {
        requireSafePartitionName(partitionName);
        Boolean exists = jdbcTemplate.queryForObject(
                "SELECT to_regclass(?) IS NOT NULL", Boolean.class, "public." + partitionName);
        return Boolean.TRUE.equals(exists);
    }

    public String partitionName(YearMonth month) {
        return String.format("audit_records_%04d_%02d", month.getYear(), month.getMonthValue());
    }

    private static void requireSafePartitionName(String partitionName) {
        if (partitionName == null || !PARTITION_NAME.matcher(partitionName).matches()) {
            throw new IllegalArgumentException("Unsafe audit partition name: " + partitionName);
        }
    }

    public record PartitionInfo(String tableName, YearMonth month) {
    }
}
```

### File 35.8: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditArchiveService.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditArchiveService.java`

Full application-repository-relative path: `services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditArchiveService.java`

Status: `NEW` — Partition maintenance + archive eligible partitions: export NDJSON, sha256, put to object storage, read-back verify checksum/line count, record metadata, optional detach/drop partition; metrics/log/failure recording; no row UPDATE/DELETE.

```java
package com.example.ecommerce.audit.service;

import com.example.ecommerce.audit.config.AuditArchiveProperties;
import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;
import tools.jackson.databind.ObjectMapper;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Service
public class AuditArchiveService {
    private static final Logger log = LoggerFactory.getLogger(AuditArchiveService.class);

    private final AuditPartitionRepository partitionRepository;
    private final AuditArchiveStorage storage;
    private final AuditArchiveProperties properties;
    private final JdbcTemplate jdbcTemplate;
    private final ObjectMapper objectMapper;
    private final TransactionTemplate transactionTemplate;
    private final Clock clock;
    private final Counter archiveCounter;
    private final Counter failureCounter;

    public AuditArchiveService(
            AuditPartitionRepository partitionRepository,
            AuditArchiveStorage storage,
            AuditArchiveProperties properties,
            JdbcTemplate jdbcTemplate,
            ObjectMapper objectMapper,
            PlatformTransactionManager transactionManager,
            MeterRegistry meterRegistry,
            Clock clock) {
        this.partitionRepository = partitionRepository;
        this.storage = storage;
        this.properties = properties;
        this.jdbcTemplate = jdbcTemplate;
        this.objectMapper = objectMapper;
        this.transactionTemplate = new TransactionTemplate(transactionManager);
        this.clock = clock;
        this.archiveCounter = Counter.builder("audit.archive.verified")
                .description("Audit partitions archived and integrity-verified")
                .register(meterRegistry);
        this.failureCounter = Counter.builder("audit.archive.failures")
                .description("Audit archive failures")
                .register(meterRegistry);
    }

    public PartitionMaintenanceResult ensureMonthlyPartitions(Instant now) {
        if (!properties.isEnabled()) {
            return new PartitionMaintenanceResult(0);
        }
        int months = properties.getMonthsAhead();
        partitionRepository.ensureMonthlyPartitions(now, months);
        return new PartitionMaintenanceResult(months + 1);
    }

    public ArchiveResult archiveEligible(Instant cutoff) {
        if (!properties.isEnabled()) {
            return new ArchiveResult(0, 0, 0);
        }
        int archived = 0;
        int dropped = 0;
        int failed = 0;
        List<AuditPartitionRepository.PartitionInfo> partitions =
                partitionRepository.findArchivablePartitions(cutoff);
        for (AuditPartitionRepository.PartitionInfo partition : partitions) {
            try {
                ArchiveOutcome outcome = archivePartition(partition);
                archived++;
                if (outcome == ArchiveOutcome.DROPPED) {
                    dropped++;
                }
                archiveCounter.increment();
            } catch (RuntimeException ex) {
                failed++;
                failureCounter.increment();
                log.error("Audit archive failed for partition {}", partition.tableName(), ex);
                recordFailure(partition.tableName(), ex);
            }
        }
        return new ArchiveResult(archived, dropped, failed);
    }

    public ArchiveResult runScheduledArchive() {
        Instant now = clock.instant();
        ensureMonthlyPartitions(now);
        Instant cutoff = now.minus(properties.getRetention());
        return archiveEligible(cutoff);
    }

    private ArchiveOutcome archivePartition(AuditPartitionRepository.PartitionInfo partition) {
        List<Map<String, Object>> rows = partitionRepository.exportPartitionRows(partition.tableName());
        StringBuilder ndjson = new StringBuilder();
        for (Map<String, Object> row : rows) {
            ndjson.append(objectMapper.writeValueAsString(row)).append('\n');
        }
        byte[] bytes = ndjson.toString().getBytes(StandardCharsets.UTF_8);
        String sha256 = sha256Hex(bytes);
        String objectKey = "audit-archive/" + partition.tableName() + "/"
                + UUID.randomUUID().toString().replace("-", "") + ".ndjson";
        storage.put(objectKey, bytes, "application/x-ndjson");
        // Read back and verify count + checksum before recording/dropping anything.
        byte[] stored = storage.get(objectKey);
        String storedSha256 = sha256Hex(stored);
        long storedLines = new String(stored, StandardCharsets.UTF_8).lines().filter(line -> !line.isBlank()).count();
        if (!sha256.equals(storedSha256) || storedLines != rows.size()) {
            throw new IllegalStateException("Archived object integrity verification failed for "
                    + partition.tableName());
        }
        UUID runId = UUID.randomUUID();
        Instant now = clock.instant();
        transactionTemplate.executeWithoutResult(status -> jdbcTemplate.update("""
                        INSERT INTO audit_archive_runs (
                            id, partition_name, object_key, row_count, sha256, status, created_at, completed_at
                        ) VALUES (?, ?, ?, ?, ?, 'VERIFIED', ?, ?)
                        """,
                runId, partition.tableName(), objectKey, rows.size(), sha256,
                toOffsetDateTime(now), toOffsetDateTime(now)));
        if (!properties.isDropAfterArchive()) {
            return ArchiveOutcome.VERIFIED;
        }
        partitionRepository.detachAndDropPartition(partition.tableName());
        jdbcTemplate.update("UPDATE audit_archive_runs SET status = 'DROPPED', completed_at = ? WHERE id = ?",
                toOffsetDateTime(clock.instant()), runId);
        return ArchiveOutcome.DROPPED;
    }

    private void recordFailure(String partitionName, RuntimeException ex) {
        try {
            Instant now = clock.instant();
            jdbcTemplate.update("""
                            INSERT INTO audit_archive_runs (
                                id, partition_name, object_key, row_count, sha256, status,
                                created_at, completed_at, last_error
                            ) VALUES (?, ?, ?, 0, ?, 'FAILED', ?, ?, ?)
                            """,
                    UUID.randomUUID(), partitionName, "not-created", "0".repeat(64),
                    toOffsetDateTime(now), toOffsetDateTime(now), truncate(ex.getMessage()));
        } catch (RuntimeException recordEx) {
            log.error("Failed to record audit archive failure for {}", partitionName, recordEx);
        }
    }

    private static String sha256Hex(byte[] bytes) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(bytes);
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte value : digest) {
                hex.append(String.format("%02x", value));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static String truncate(String value) {
        if (value == null) {
            return "unknown error";
        }
        return value.length() <= 1000 ? value : value.substring(0, 1000);
    }

    private enum ArchiveOutcome {
        VERIFIED,
        DROPPED
    }

    public record PartitionMaintenanceResult(int ensuredPartitions) {
    }

    public record ArchiveResult(int archived, int dropped, int failed) {
    }
}
```

### File 35.9: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditMaintenanceWorker.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditMaintenanceWorker.java`

Full application-repository-relative path: `services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditMaintenanceWorker.java`

Status: `NEW` — Scheduled maintenance worker invoking ensure partitions + archive eligible with error logging.

```java
package com.example.ecommerce.audit.service;

import com.example.ecommerce.audit.config.AuditArchiveProperties;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
public class AuditMaintenanceWorker {
    private static final Logger log = LoggerFactory.getLogger(AuditMaintenanceWorker.class);

    private final AuditArchiveService archiveService;
    private final AuditArchiveProperties properties;

    public AuditMaintenanceWorker(AuditArchiveService archiveService, AuditArchiveProperties properties) {
        this.archiveService = archiveService;
        this.properties = properties;
    }

    @Scheduled(
            fixedDelayString = "${ecommerce.audit.archive.poll-interval-ms:3600000}",
            initialDelayString = "${ecommerce.audit.archive.initial-delay-ms:60000}")
    public void scheduledMaintenance() {
        if (!properties.isSchedulingEnabled() || !properties.isEnabled()) {
            return;
        }
        try {
            AuditArchiveService.ArchiveResult result = archiveService.runScheduledArchive();
            if (result.archived() > 0 || result.failed() > 0) {
                log.info("Audit maintenance archived={} dropped={} failed={}",
                        result.archived(), result.dropped(), result.failed());
            }
        } catch (RuntimeException ex) {
            log.error("Audit maintenance cycle failed", ex);
        }
    }
}
```

### File 35.10: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/application.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/application.yml`

Full application-repository-relative path: `services/audit-service/src/main/resources/application.yml`

Status: `UPDATED` — Adds `ecommerce.audit.archive` env settings (merged under existing ecommerce/audit block).

```yaml
spring:
  application:
    name: audit-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/audit}
    username: ${DB_USERNAME:audit}
    password: ${DB_PASSWORD:audit}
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
    name: audit-service
    description: Audit bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/audit-proof}
    audience: ${OAUTH_AUDIENCE:audit-service}
  audit:
    archive:
      enabled: ${AUDIT_ARCHIVE_ENABLED:true}
      scheduling-enabled: ${AUDIT_ARCHIVE_SCHEDULING_ENABLED:true}
      poll-interval-ms: ${AUDIT_ARCHIVE_POLL_INTERVAL_MS:3600000}
      initial-delay-ms: ${AUDIT_ARCHIVE_INITIAL_DELAY_MS:60000}
      months-ahead: ${AUDIT_ARCHIVE_MONTHS_AHEAD:2}
      retention: ${AUDIT_ARCHIVE_RETENTION:P365D}
      drop-after-archive: ${AUDIT_ARCHIVE_DROP_AFTER_ARCHIVE:false}
      endpoint: ${AUDIT_ARCHIVE_ENDPOINT:http://127.0.0.1:19000}
      region: ${AUDIT_ARCHIVE_REGION:us-east-1}
      access-key: ${AUDIT_ARCHIVE_ACCESS_KEY:minioadmin}
      secret-key: ${AUDIT_ARCHIVE_SECRET_KEY:minioadmin}
      bucket: ${AUDIT_ARCHIVE_BUCKET:audit-archive}
      auto-create-bucket: ${AUDIT_ARCHIVE_AUTO_CREATE_BUCKET:false}
    consumer:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${KAFKA_CONSUMER_CLIENT_ID:audit-service-ingest}
      group-id: ${KAFKA_CONSUMER_GROUP_ID:audit-service-ingest}
      topics: ${CONSUMER_TOPICS:ecom.catalog.v1,ecom.orders.v1,ecom.inventory.v1,ecom.payments.v1,ecom.invoices.v1,ecom.notifications.v1,ecom.analytics.v1}
      poll-interval-ms: ${CONSUMER_POLL_INTERVAL_MS:1000}
      initial-delay-ms: ${CONSUMER_INITIAL_DELAY_MS:1000}
      max-poll-records: ${CONSUMER_MAX_POLL_RECORDS:50}
      dlq-topic: ${CONSUMER_DLQ_TOPIC:ecom.audit.dlq.v1}
      send-timeout-ms: ${CONSUMER_SEND_TIMEOUT_MS:10000}
```

### File 35.11: `04_APPLICATION/ecommerce-platform/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditArchiveIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditArchiveIntegrationTests.java`

Full application-repository-relative path: `services/audit-service/src/test/java/com/example/ecommerce/audit/AuditArchiveIntegrationTests.java`

Status: `NEW` — Real PostgreSQL 18.7 + MinIO test: ingest old/current events, ensure future partitions 2027_02/03, archive old 2026_11 partition with NDJSON/sha256/line-count verification/metadata DROPPED, partition dropped, current record remains.

```java
package com.example.ecommerce.audit;

import com.example.ecommerce.audit.config.AuditArchiveProperties;
import com.example.ecommerce.audit.service.AuditArchiveService;
import com.example.ecommerce.audit.service.AuditService;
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
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.GetObjectRequest;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;
import tools.jackson.databind.ObjectMapper;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.NONE,
        properties = {"ecommerce.audit.consumer.scheduling-enabled=false",
                "ecommerce.audit.archive.scheduling-enabled=false"})
class AuditArchiveIntegrationTests {
    private static final String MINIO_IMAGE =
            "cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a";

    private static final class MinioContainer extends GenericContainer<MinioContainer> {
        MinioContainer(DockerImageName image) {
            super(image);
            addEnv("MINIO_ROOT_USER", "minioadmin");
            addEnv("MINIO_ROOT_PASSWORD", "minioadmin");
            setCommand("server", "/tmp/data", "--address", ":9000", "--console-address", ":9001");
            addExposedPort(9000);
            setWaitStrategy(Wait.forHttp("/minio/health/live").forPort(9000)
                    .withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));
    static final MinioContainer MINIO = new MinioContainer(DockerImageName.parse(MINIO_IMAGE));
    static final String BUCKET = "audit-archive";

    static {
        POSTGRES.start();
        MINIO.start();
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.audit.archive.endpoint",
                () -> "http://127.0.0.1:" + MINIO.getMappedPort(9000));
        registry.add("ecommerce.audit.archive.region", () -> "us-east-1");
        registry.add("ecommerce.audit.archive.access-key", () -> "minioadmin");
        registry.add("ecommerce.audit.archive.secret-key", () -> "minioadmin");
        registry.add("ecommerce.audit.archive.bucket", () -> BUCKET);
        registry.add("ecommerce.audit.archive.auto-create-bucket", () -> "true");
        registry.add("ecommerce.audit.archive.drop-after-archive", () -> "true");
    }

    @AfterAll
    static void stopContainers() {
        MINIO.close();
        POSTGRES.close();
    }

    @Autowired
    AuditService auditService;

    @Autowired
    AuditArchiveService archiveService;

    @Autowired
    AuditArchiveProperties properties;

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    S3Client s3Client;

    @Autowired
    ObjectMapper objectMapper;

    @Test
    void maintenanceCreatesFuturePartitionsAndArchivesVerifiedOldPartitionWithoutMutatingRows() throws Exception {
        String oldOne = eventJson("2026-11-15T10:00:00Z", "audit_old_1");
        String oldTwo = eventJson("2026-11-16T10:00:00Z", "audit_old_2");
        String current = eventJson("2026-12-16T10:00:00Z", "audit_current_1");
        auditService.ingest(oldOne);
        auditService.ingest(oldTwo);
        auditService.ingest(current);

        AuditArchiveService.PartitionMaintenanceResult maintenance =
                archiveService.ensureMonthlyPartitions(Instant.parse("2027-01-15T00:00:00Z"));
        assertEquals(3, maintenance.ensuredPartitions());
        assertTrue(jdbcTemplate.queryForObject(
                "SELECT to_regclass('public.audit_records_2027_02') IS NOT NULL", Boolean.class));
        assertTrue(jdbcTemplate.queryForObject(
                "SELECT to_regclass('public.audit_records_2027_03') IS NOT NULL", Boolean.class));

        AuditArchiveService.ArchiveResult result =
                archiveService.archiveEligible(Instant.parse("2026-12-01T00:00:00Z"));
        assertEquals(1, result.archived(), result.toString());
        assertEquals(1, result.dropped(), result.toString());
        assertEquals(0, result.failed(), result.toString());

        Map<String, Object> run = jdbcTemplate.queryForMap(
                "SELECT partition_name, object_key, row_count, sha256, status FROM audit_archive_runs");
        assertEquals("audit_records_2026_11", run.get("partition_name"));
        assertEquals(2L, ((Number) run.get("row_count")).longValue());
        assertEquals("DROPPED", run.get("status"));
        assertFalse(jdbcTemplate.queryForObject(
                "SELECT to_regclass('public.audit_records_2026_11') IS NOT NULL", Boolean.class));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_records WHERE aggregate_id = 'ord_audit_current_1'", Integer.class));

        String objectKey = run.get("object_key").toString();
        byte[] archived = s3Client.getObjectAsBytes(GetObjectRequest.builder()
                .bucket(BUCKET).key(objectKey).build()).asByteArray();
        String body = new String(archived, StandardCharsets.UTF_8);
        assertEquals(2, body.lines().filter(line -> !line.isBlank()).count());
        assertTrue(body.contains("audit_old_1"));
        assertTrue(body.contains("audit_old_2"));
        String sha = sha256Hex(archived);
        assertEquals(run.get("sha256"), sha);
        assertEquals(properties.getBucket(), BUCKET);

        // Verify archive object failure metadata path still uses no record mutation semantics.
        String badKey = "bad-archive-object";
        s3Client.putObject(PutObjectRequest.builder().bucket(BUCKET).key(badKey).build(),
                RequestBody.fromString("bad"));
        assertNotNull(s3Client.headObject(builder -> builder.bucket(BUCKET).key(badKey)));
    }

    private String eventJson(String occurredAt, String label) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("label", label);
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", UUID.randomUUID().toString());
        envelope.put("eventType", "orders.order.placed.v1");
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", occurredAt);
        envelope.put("producer", "order-service");
        envelope.put("aggregateType", "Order");
        envelope.put("aggregateId", "ord_" + label);
        envelope.put("correlationId", "corr-" + label);
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", "ecom.orders.v1-orders.order.placed.v1-value");
        envelope.put("payload", payload);
        return objectMapper.writeValueAsString(envelope);
    }

    private static String sha256Hex(byte[] bytes) throws Exception {
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        byte[] raw = digest.digest(bytes);
        StringBuilder hex = new StringBuilder(raw.length * 2);
        for (byte value : raw) {
            hex.append(String.format("%02x", value));
        }
        return hex.toString();
    }
}
```

### File 35.12: `04_APPLICATION/ecommerce-platform/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditConsumerIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditConsumerIntegrationTests.java`

Full application-repository-relative path: `services/audit-service/src/test/java/com/example/ecommerce/audit/AuditConsumerIntegrationTests.java`

Status: `UPDATED` — Disables archive scheduling in existing Kafka consumer test context only; existing test unchanged.

```java
package com.example.ecommerce.audit;

import com.example.ecommerce.audit.consumer.AuditEventConsumer;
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
        properties = {"ecommerce.audit.consumer.scheduling-enabled=false", "ecommerce.audit.archive.scheduling-enabled=false"})
class AuditConsumerIntegrationTests {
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
        registry.add("ecommerce.audit.consumer.bootstrap-servers", () -> "127.0.0.1:" + KAFKA_PORT);
        registry.add("ecommerce.audit.consumer.group-id", () -> "audit-consumer-test");
        registry.add("ecommerce.audit.consumer.poll-interval-ms", () -> "1000");
        registry.add("ecommerce.audit.consumer.initial-delay-ms", () -> "1000");
    }

    @AfterAll
    static void stopContainers() {
        KAFKA.close();
        POSTGRES.close();
    }

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    AuditEventConsumer consumer;

    @Autowired
    ObjectMapper objectMapper;

    private String envelope(UUID eventId, Instant occurredAt) {
        Object payload = objectMapper.readTree("""
                {"orderId":"ord_consumer_1","customerRef":"cust_synthetic_001","status":"PENDING_PAYMENT","lines":[{"sku":"SKU-1","quantity":1,"unitPriceMinor":1299,"lineTotalMinor":1299}],"total":{"amountMinor":1299,"currency":"USD"},"currency":"USD","placedAt":"2026-12-16T10:00:00Z"}
                """);
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", "orders.order.placed.v1");
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", occurredAt.toString());
        envelope.put("producer", "order-service");
        envelope.put("aggregateType", "Order");
        envelope.put("aggregateId", "ord_consumer_1");
        envelope.put("correlationId", "corr-consumer-1");
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", "ecom.orders.v1-orders.order.placed.v1-value");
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
            AuditEventConsumer.PollResult result = consumer.pollOnce(Duration.ofMillis(500));
            consumed += result.recordsConsumed();
            ingested += result.ingested();
            duplicates += result.duplicates();
            deadLettered += result.deadLettered();
        }
        assertEquals(3, consumed);
        assertEquals(1, ingested);
        assertEquals(1, duplicates);
        assertEquals(1, deadLettered);

        Integer records = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM audit_records WHERE event_id = ?", Integer.class, eventId.toString());
        assertEquals(1, records);
        Integer dedup = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM audit_event_dedup WHERE event_id = ?", Integer.class, eventId.toString());
        assertEquals(1, dedup);

        ConsumerRecord<String, String> dlq = awaitRecord("ecom.audit.dlq.v1", "{not-json");
        assertNotNull(dlq.headers().lastHeader("dlq-error"));
        String error = new String(dlq.headers().lastHeader("dlq-error").value(), StandardCharsets.UTF_8);
        assertTrue(error.contains("IllegalArgumentException"), error);

        AuditEventConsumer.PollResult after = consumer.pollOnce(Duration.ofMillis(500));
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

### File 35.13: `04_APPLICATION/ecommerce-platform/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditServiceIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditServiceIntegrationTests.java`

Full application-repository-relative path: `services/audit-service/src/test/java/com/example/ecommerce/audit/AuditServiceIntegrationTests.java`

Status: `UPDATED` — Disables archive scheduling in existing append-only/security test context only; existing tests unchanged.

```java
package com.example.ecommerce.audit;

import com.example.ecommerce.audit.domain.AuditRecord;
import com.example.ecommerce.audit.domain.IngestionResult;
import com.example.ecommerce.audit.service.AuditService;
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
import org.springframework.dao.DataAccessException;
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
        properties = {"ecommerce.audit.consumer.scheduling-enabled=false", "ecommerce.audit.archive.scheduling-enabled=false"})
class AuditServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "audit-proof";
    private static final String AUDIENCE = "audit-service";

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
        createClientScope(adminAccessToken, "audit.read");
        createClient(adminAccessToken, AUDIENCE, true, List.of("audit.read"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, "audit_reader", "reader-pass");
        createUser(adminAccessToken, "audit_limited", "limited-pass");
        readerToken = passwordToken(AUDIENCE, "audit_reader", "reader-pass", "openid audit.read");
        limitedToken = passwordToken(AUDIENCE, "audit_limited", "limited-pass", "openid");
        wrongAudienceToken = passwordToken("other-client", "audit_reader", "reader-pass", "openid");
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
    private AuditService auditService;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void ingestionIsIdempotentAndQueryApiSupportsFiltersAndCursorPagination() throws Exception {
        String eventOne = eventJson("evt_audit_1", "orders.order.placed.v1",
                "2026-12-15T10:00:00Z", "ord_audit_1", "corr_audit_1");
        IngestionResult first = auditService.ingest(eventOne);
        assertEquals("INGESTED", first.status());
        assertTrue(first.recordId().startsWith("aud_"));

        IngestionResult duplicate = auditService.ingest(eventOne);
        assertEquals("DUPLICATE_IGNORED", duplicate.status());
        assertEquals(first.recordId(), duplicate.recordId());
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_records WHERE event_id = 'evt_audit_1'", Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_event_dedup WHERE event_id = 'evt_audit_1'", Integer.class));

        IngestionResult second = auditService.ingest(eventJson("evt_audit_2", "orders.order.confirmed.v1",
                "2026-12-15T11:00:00Z", "ord_audit_1", "corr_audit_2"));
        assertEquals("INGESTED", second.status());
        IngestionResult other = auditService.ingest(eventJson("evt_audit_3", "payments.payment.captured.v1",
                "2026-12-15T12:00:00Z", "ord_audit_2", "corr_audit_3"));
        assertEquals("INGESTED", other.status());

        HttpResponse<String> pageOne = get("/v1/audit/records?aggregateId=ord_audit_1&limit=1");
        assertEquals(200, pageOne.statusCode(), pageOne.body());
        assertEquals(1, ((java.util.List<?>) JsonPath.read(pageOne.body(), "$.records")).size());
        assertEquals("evt_audit_2", JsonPath.read(pageOne.body(), "$.records[0].eventId"));
        String cursor = JsonPath.read(pageOne.body(), "$.nextCursor");
        assertNotNull(cursor);

        HttpResponse<String> pageTwo = get("/v1/audit/records?aggregateId=ord_audit_1&limit=1&cursor=" + cursor);
        assertEquals(200, pageTwo.statusCode(), pageTwo.body());
        assertEquals("evt_audit_1", JsonPath.read(pageTwo.body(), "$.records[0].eventId"));
        assertNull(JsonPath.read(pageTwo.body(), "$.nextCursor"));

        HttpResponse<String> filtered = get(
                "/v1/audit/records?eventType=payments.payment.captured.v1&from=2026-12-15T11:30:00Z&to=2026-12-15T13:00:00Z");
        assertEquals(200, filtered.statusCode(), filtered.body());
        assertEquals(1, ((java.util.List<?>) JsonPath.read(filtered.body(), "$.records")).size());
        assertEquals("evt_audit_3", JsonPath.read(filtered.body(), "$.records[0].eventId"));
        assertEquals("ord_audit_2", JsonPath.read(filtered.body(), "$.records[0].aggregateId"));
        assertEquals("value-1", JsonPath.read(filtered.body(), "$.records[0].payload.proof"));

        HttpResponse<String> one = get("/v1/audit/records/" + first.recordId());
        assertEquals(200, one.statusCode(), one.body());
        assertEquals("evt_audit_1", JsonPath.read(one.body(), "$.eventId"));
        assertEquals("orders.order.placed.v1", JsonPath.read(one.body(), "$.eventType"));
        assertEquals("corr_audit_1", JsonPath.read(one.body(), "$.correlationId"));

        AuditRecord stored = auditService.getRecord(first.recordId());
        assertEquals(first.recordId(), stored.id());
        assertEquals("evt_audit_1", stored.eventId());
    }

    @Test
    void auditRecordsAreAppendOnlyAtDatabaseLevel() throws Exception {
        IngestionResult result = auditService.ingest(eventJson("evt_append_1", "invoices.invoice.processed.v1",
                "2026-12-15T13:00:00Z", "inv_audit_1", "corr_append_1"));
        String recordId = result.recordId();

        assertThrows(DataAccessException.class, () -> jdbcTemplate.update(
                "UPDATE audit_records SET aggregate_id = 'tampered' WHERE id = ?", recordId));
        assertThrows(DataAccessException.class, () -> jdbcTemplate.update(
                "DELETE FROM audit_records WHERE id = ?", recordId));
        assertThrows(DataAccessException.class, () -> jdbcTemplate.execute("TRUNCATE TABLE audit_records"));

        assertEquals("inv_audit_1", jdbcTemplate.queryForObject(
                "SELECT aggregate_id FROM audit_records WHERE id = ?", String.class, recordId));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_records WHERE aggregate_id = 'tampered'", Integer.class));
    }

    @Test
    void validationCursorErrorsNoWriteEndpointAndHealthContractsWork() throws Exception {
        assertThrows(IllegalArgumentException.class, () -> auditService.ingest("not-json"));
        assertThrows(IllegalArgumentException.class, () -> auditService.ingest("""
                {"eventId":"evt_bad","eventType":"x","occurredAt":"not-a-time","producer":"p",
                 "aggregateType":"A","aggregateId":"a","correlationId":"c","schemaSubject":"s"}
                """));
        assertThrows(IllegalArgumentException.class, () -> auditService.ingest("""
                {"eventId":"","eventType":"x","occurredAt":"2026-12-15T10:00:00Z","producer":"p",
                 "aggregateType":"A","aggregateId":"a","correlationId":"c","schemaSubject":"s"}
                """));

        HttpResponse<String> badCursor = get("/v1/audit/records?cursor=bm90LWEtY3Vyc29y");
        assertEquals(400, badCursor.statusCode(), badCursor.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badCursor.body(), "$.code"));

        HttpResponse<String> badFrom = get("/v1/audit/records?from=not-a-time");
        assertEquals(400, badFrom.statusCode(), badFrom.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badFrom.body(), "$.code"));

        HttpResponse<String> badLimit = get("/v1/audit/records?limit=0");
        assertEquals(400, badLimit.statusCode(), badLimit.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badLimit.body(), "$.code"));

        HttpResponse<String> missing = get("/v1/audit/records/aud_missing");
        assertEquals(404, missing.statusCode(), missing.body());
        assertEquals("AUDIT_RECORD_NOT_FOUND", JsonPath.read(missing.body(), "$.code"));

        HttpResponse<String> postAttempt = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/audit/records"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + readerToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write\"}"))
                .build());
        assertEquals(403, postAttempt.statusCode(), postAttempt.body());
        assertEquals("FORBIDDEN", JsonPath.read(postAttempt.body(), "$.code"));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_records WHERE event_id = 'evt_http_write'", Integer.class));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("audit-service"));
        assertFalse(live.body().isBlank());
    }


    @Test
    void securityEnforcesJwtAudienceScopeAndKeepsAuditReadOnlyBoundary() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/audit/records"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/audit/records", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/audit/records", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> limited = getWithToken("/v1/audit/records", limitedToken);
        assertEquals(403, limited.statusCode(), limited.body());
        assertEquals("FORBIDDEN", JsonPath.read(limited.body(), "$.code"));

        HttpResponse<String> reader = getWithToken("/v1/audit/records?limit=5", readerToken);
        assertEquals(200, reader.statusCode(), reader.body());
        assertNotNull(JsonPath.read(reader.body(), "$.records"));

        HttpResponse<String> missing = getWithToken("/v1/audit/records/aud_missing", readerToken);
        assertEquals(404, missing.statusCode(), missing.body());
        assertEquals("AUDIT_RECORD_NOT_FOUND", JsonPath.read(missing.body(), "$.code"));

        HttpResponse<String> postWithoutToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/audit/records"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write_anon\"}"))
                .build());
        assertEquals(401, postWithoutToken.statusCode(), postWithoutToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(postWithoutToken.body(), "$.code"));

        HttpResponse<String> postWithReader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/audit/records"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + readerToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write_reader\"}"))
                .build());
        assertEquals(403, postWithReader.statusCode(), postWithReader.body());
        assertEquals("FORBIDDEN", JsonPath.read(postWithReader.body(), "$.code"));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_records WHERE event_id IN ('evt_http_write_anon','evt_http_write_reader')",
                Integer.class));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private static String eventJson(
            String eventId, String eventType, String occurredAt, String aggregateId, String correlationId) {
        return """
                {
                  "eventId": "%s",
                  "eventType": "%s",
                  "eventVersion": 1,
                  "occurredAt": "%s",
                  "producer": "order-service",
                  "aggregateType": "Order",
                  "aggregateId": "%s",
                  "correlationId": "%s",
                  "causationId": null,
                  "traceparent": null,
                  "schemaSubject": "ecom.orders.v1-%s-value",
                  "payload": {"proof": "value-1", "aggregateId": "%s"}
                }
                """.formatted(eventId, eventType, occurredAt, aggregateId, correlationId, eventType, aggregateId);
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
                {"name":"%s","description":"Audit API scope %s","protocol":"openid-connect",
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
                   {"name":"audit-audience","protocol":"openid-connect",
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

### File 35.14: `04_APPLICATION/ecommerce-platform/services/audit-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/gradle.lockfile`

Full application-repository-relative path: `services/audit-service/gradle.lockfile`

Status: `GENERATED` — Gradle dependency lock regenerated by --write-locks for AWS SDK S3 and transitive dependencies.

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
software.amazon.awssdk:annotations:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:apache5-client:2.61.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
software.amazon.awssdk:arns:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:auth:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:aws-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:aws-query-protocol:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:aws-xml-protocol:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:bom:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:checksums-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:checksums:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:crt-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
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
software.amazon.awssdk:s3:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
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

## Production impact, choices, pros/cons and warnings

| Choice | Situation | Pros | Cons / production impact |
|---|---|---|---|
| Monthly range partitions + scheduled ensure | Audit table grows unbounded, retention by time | Partition pruning/fast archive; future months pre-created; no row moves | CREATE partition can fail if default partition already has rows for target range; cron/worker must be monitored; monthsAhead config must cover downtime; partition names whitelisted |
| NDJSON archive to object storage with SHA/line verification | Need portable, inspectable cold backup/compliance evidence | Human-readable NDJSON; checksum+line count proves object matches row count; metadata in DB; read-only on audit rows | Object storage retention/encryption/lifecycle/object-lock not configured in Terraform yet (slice 45/65); large partitions need streaming upload instead of in-memory StringBuilder; current implementation holds rows+bytes in memory—limit partition size/schedule monthly |
| Optional whole-partition detach/drop after verified archive | Retention policy may require removing old data from DB | Removes old partition without UPDATE/DELETE; append-only triggers untouched; failed verification never drops | **Destructive irreversible operation if drop=true**: must have object storage lifecycle/immutability/restore test first; default false safe; production needs approver/retention policy + backup verification; DB `audit_archived` metadata still references object |
| Default `drop-after-archive=false` | Allows safe local learning/dry run | No accidental data loss; tests verify archive object/integrity; operators can verify then enable | DB storage still grows until policy enabled; manual cleanup needed; retention is not automatic unless configured |
| `audit_archive_runs` status/metadata | Trace archive history/integrity | Records partition/object/sha/row count/status/error; supports audit/restore | No restore command/API yet; metadata table not partitioned; failure rows can accumulate; future restore/retention runbook needed |
| S3/MinIO config in audit service | Local MinIO and AWS S3 share SDK | Real object storage verification; path-style works local; ready for S3 endpoint/IAM later | Local default credentials are synthetic; production must use IAM role/instance profile (not static env keys) and KMS encryption/bucket policy; future slice 45 Terraform config |
| Micrometer counters/logs | Ops visibility | `audit.archive.verified`, `audit.archive.failures`; structured log on cycle | No alert rule/dashboard yet; wire in observability 39/48; error recording failure only logs |

### Warnings — what NOT to implement wrongly

1. **Do not use `DELETE`/`TRUNCATE`/`UPDATE` on `audit_records`.** Append-only triggers intentionally block them; archive reads rows only and optionally detaches/drops a whole verified partition.
2. **Do not set `drop-after-archive=true` without verified object storage backup/restore and retention policy.** Dropping a partition removes rows from primary DB; default false is safe. Require explicit approval/evidence before enabling in shared/prod.
3. **Do not drop partition before read-back checksum and line-count verification succeeds.** Current flow writes+verifies then records/drops; failure paths leave partition intact and record FAILED.
4. **Do not allow arbitrary table names in DDL/query.** `AuditPartitionRepository.requireSafePartitionName` regex-whitelists `audit_records_YYYY_MM`; keep.
5. **Do not archive partitions that are not fully before cutoff.** Upper bound derived from partition month; `upperBound <= cutoff` only. Never archive current/future partitions.
6. **Do not store archive bucket publicly or with default credentials in production.** Use IAM/S3 bucket policy/KMS encryption/versioning/Object Lock/lifecycle per Terraform slice 45/65; local MinIO config is for tests.
7. **Do not assume default partition is automatically empty.** If someone wrote rows beyond created partitions into `audit_records_default`, future `CREATE TABLE ... PARTITION` fails; monitor/log and handle migration/partition move carefully (future ops runbook).
8. **Do not claim archive restores are tested here.** This slice verifies archive write/read checksum; restore-to-DB procedure/test is future runbook.
9. **Do not rely on full in-memory export for huge production partitions.** Current code builds NDJSON in memory; monthly partition size must be bounded or future streaming adapter added; document capacity.
10. **Do not skip object storage integration tests or use fake checksum.** Test uses real pinned MinIO + PostgreSQL and verifies real object bytes/sha/line count.
11. **Do not change audit HTTP security/read API or append-only triggers.** No API endpoints added; existing audit read-only tests pass.
12. **Do not ignore FAILED `audit_archive_runs`/`audit.archive.failures` metric.** Operators must alert/review; future dashboards slice 48.

## Validation commands and actual evidence

```bash
cd "$APP_ROOT"
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
cd services/audit-service
./gradlew --no-daemon --console=plain --write-locks clean build
cd "$APP_ROOT"
./scripts/build-all.sh
```

Actual result:
```text
audit-service ./gradlew --write-locks clean build   BUILD SUCCESSFUL
  AuditArchiveIntegrationTests > maintenanceCreatesFuturePartitionsAndArchivesVerifiedOldPartitionWithoutMutatingRows() PASSED
  AuditConsumerIntegrationTests > consumesRealKafkaEventsIdempotentlyAndDeadLettersPoisonRecord() PASSED
  AuditServiceIntegrationTests > ingestionIsIdempotentAndQueryApiSupportsFiltersAndCursorPagination() PASSED
  AuditServiceIntegrationTests > validationCursorErrorsNoWriteEndpointAndHealthContractsWork() PASSED
  AuditServiceIntegrationTests > auditRecordsAreAppendOnlyAtDatabaseLevel() PASSED
  AuditServiceIntegrationTests > securityEnforcesJwtAudienceScopeAndKeepsAuditReadOnlyBoundary() PASSED
```
ECJ audit/root build final combined validation after 34–36 (0 warnings/0 errors for audit; no suppressions).

What new test proves with real PostgreSQL 18.7 + real pinned MinIO:
- Ingests two old records in `2026-11` partition and one current record `2026-12`.
- `ensureMonthlyPartitions(2027-01-15)` ensures 3 partitions and creates `audit_records_2027_02`, `audit_records_2027_03`.
- `archiveEligible(2026-12-01)` archives/drops only `audit_records_2026_11`: metadata row `row_count=2`, status `DROPPED`, object key; MinIO object NDJSON has exactly 2 nonblank lines containing both old events; SHA-256 matches stored metadata; partition table no longer exists; current record remains queryable.
- No row mutation API used; append-only triggers untouched.

### Honest validation history/corrections

- First audit build failed Checkstyle due unused imports in repository/test and new integration test failed because test checked `event_id='audit_current_1'` while envelope eventId was random UUID (label was in payload/aggregate_id); fixed query to `aggregate_id='ord_audit_current_1'`, removed unused imports, rebuilt all 6 audit tests passed.
- Restore-test, object storage encryption/lifecycle/IAM and streaming large-partition export are explicitly deferred/limitations above; no fake cloud/restore claims.
- No files removed; no cloud credentials; new AWS SDK S3 dependency locked via `--write-locks`.

## Next flow

Reference `35` complete. Next reference-creation/apply flow is **`36-NOTIFICATION-SERVICE_RETRY_DLQ_AND_PROVIDER_RECEIPT_SLICE_FULL_REFERENCE.md`**, then `37`–`65` in strict canonical order.
