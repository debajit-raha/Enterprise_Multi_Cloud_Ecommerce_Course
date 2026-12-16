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
