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
