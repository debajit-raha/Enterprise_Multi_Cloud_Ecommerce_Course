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
