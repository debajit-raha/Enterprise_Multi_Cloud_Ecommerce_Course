package com.example.ecommerce.invoice;

import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.domain.InvoiceStatus;
import com.example.ecommerce.invoice.outbox.InvoiceEventFactory;
import com.example.ecommerce.invoice.repository.InvoiceRepository;
import com.example.ecommerce.invoice.service.FileValidation;
import com.example.ecommerce.invoice.service.InvoiceStorageEventConsumer;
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
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;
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
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.NONE,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false",
                "ecommerce.invoices.storage-events.scheduling-enabled=false", "ecommerce.invoices.order-reference.enabled=false"})
class InvoiceStorageEventIntegrationTests {
    private static final String KAFKA_IMAGE =
            "apache/kafka@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f";
    private static final String MINIO_IMAGE =
            "cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a";
    private static final int KAFKA_PORT = 19092;
    private static final String BUCKET = "invoice-documents";
    private static final String EICAR =
            "X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*";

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
    static final MinioContainer MINIO = new MinioContainer(DockerImageName.parse(MINIO_IMAGE));
    static final KafkaContainer KAFKA = new KafkaContainer();

    static {
        POSTGRES.start();
        MINIO.start();
        KAFKA.start();
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.invoices.storage.endpoint",
                () -> "http://127.0.0.1:" + MINIO.getMappedPort(9000));
        registry.add("ecommerce.invoices.storage.region", () -> "us-east-1");
        registry.add("ecommerce.invoices.storage.access-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.secret-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.bucket", () -> BUCKET);
        registry.add("ecommerce.outbox.kafka.bootstrap-servers", () -> "127.0.0.1:" + KAFKA_PORT);
        registry.add("ecommerce.invoices.storage-events.bootstrap-servers",
                () -> "127.0.0.1:" + KAFKA_PORT);
        registry.add("ecommerce.invoices.storage-events.group-id", () -> "invoice-storage-test");
        registry.add("ecommerce.invoices.storage-events.max-attempts", () -> "2");
    }

    @AfterAll
    static void stopContainers() {
        KAFKA.close();
        MINIO.close();
        POSTGRES.close();
    }

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    InvoiceRepository invoiceRepository;

    @Autowired
    InvoiceEventFactory eventFactory;

    @Autowired
    InvoiceStorageEventConsumer consumer;

    @Autowired
    S3Client s3Client;

    @Autowired
    ObjectMapper objectMapper;

    @Test
    void storageEventsAuthoritativelyCompleteProcessQuarantineRetryDeadLetterAndDeduplicate() throws Exception {
        byte[] validPdf = "%PDF-1.4 storage event proof".getBytes(StandardCharsets.US_ASCII);
        Invoice processedInvoice = seedInvoice("inv_storage_ok", "ord_storage_ok", "storage-ok.pdf", validPdf);
        putObject(processedInvoice.objectKey(), validPdf);
        String okEventId = UUID.randomUUID().toString();
        String okEnvelope = envelope(okEventId, processedInvoice, validPdf.length, "etag-ok");
        sendEvent(okEnvelope);
        PollTotals ok = pollUntil(result -> result.processed() > 0);
        assertEquals(1, ok.processed);

        assertEquals("PROCESSED", jdbcTemplate.queryForObject(
                "SELECT status FROM invoices WHERE id = 'inv_storage_ok'", String.class));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = 'inv_storage_ok'", Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'inv_storage_ok' AND event_type = 'invoices.invoice.processed.v1'
                """, Integer.class));
        Integer byteaColumns = jdbcTemplate.queryForObject("""
                SELECT count(*) FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name IN ('invoices', 'documents', 'storage_events')
                  AND data_type = 'bytea'
                """, Integer.class);
        assertEquals(0, byteaColumns);
        assertEquals("PROCESSED", jdbcTemplate.queryForObject(
                "SELECT status FROM storage_events WHERE event_id = ?", String.class, okEventId));

        // Duplicate eventId must be ignored without duplicate outbox/document/state.
        sendEvent(okEnvelope);
        PollTotals duplicate = pollUntil(result -> result.duplicates() > 0);
        assertEquals(1, duplicate.duplicates);
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = 'inv_storage_ok'", Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'inv_storage_ok' AND event_type = 'invoices.invoice.processed.v1'
                """, Integer.class));

        // Malware scan stage quarantines EICAR object and records failed event.
        byte[] infected = ("%PDF-1.4\n" + EICAR + "\n").getBytes(StandardCharsets.US_ASCII);
        Invoice infectedInvoice = seedInvoice(
                "inv_storage_bad", "ord_storage_bad", "infected.pdf", infected);
        putObject(infectedInvoice.objectKey(), infected);
        String badEventId = UUID.randomUUID().toString();
        sendEvent(envelope(badEventId, infectedInvoice, infected.length, "etag-bad"));
        PollTotals quarantined = pollUntil(result -> result.quarantined() > 0);
        assertEquals(1, quarantined.quarantined);
        assertEquals("QUARANTINED", jdbcTemplate.queryForObject(
                "SELECT status FROM invoices WHERE id = 'inv_storage_bad'", String.class));
        assertEquals("MALWARE_DETECTED", jdbcTemplate.queryForObject(
                "SELECT failure_reason FROM invoices WHERE id = 'inv_storage_bad'", String.class));
        String quarantinedKey = jdbcTemplate.queryForObject(
                "SELECT object_key FROM invoices WHERE id = 'inv_storage_bad'", String.class);
        assertTrue(quarantinedKey.startsWith("quarantine/uploads/inv_storage_bad/"));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'inv_storage_bad' AND event_type = 'invoices.invoice.failed.v1'
                """, Integer.class));
        assertFalse(s3Client.listObjectsV2(builder -> builder.bucket(BUCKET).prefix(
                "uploads/inv_storage_bad/")).contents().iterator().hasNext());
        assertEquals("QUARANTINED", jdbcTemplate.queryForObject(
                "SELECT status FROM storage_events WHERE event_id = ?", String.class, badEventId));

        // Missing object retries; after maxAttempts it moves to DLQ and DEAD_LETTERED ledger.
        Invoice missingInvoice = seedInvoice("inv_storage_missing", "ord_storage_missing",
                "missing.pdf", validPdf);
        String missingEventId = UUID.randomUUID().toString();
        String missingEnvelope = envelope(missingEventId, missingInvoice, validPdf.length, "etag-missing");
        sendEvent(missingEnvelope);
        PollTotals retry = pollUntil(result -> result.deadLettered() > 0);
        assertEquals(1, retry.deadLettered);
        assertEquals("DEAD_LETTERED", jdbcTemplate.queryForObject(
                "SELECT status FROM storage_events WHERE event_id = ?", String.class, missingEventId));
        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT attempts FROM storage_events WHERE event_id = ?", Integer.class, missingEventId));
        ConsumerRecord<String, String> dlq = awaitDlqRecord(missingEnvelope);
        assertNotNull(dlq.headers().lastHeader("dlq-error"));
        String dlqError = new String(dlq.headers().lastHeader("dlq-error").value(), StandardCharsets.UTF_8);
        assertTrue(dlqError.contains("StorageEventRetryableException"), dlqError);

        // Malformed record goes directly to DLQ.
        sendEvent("{not-json");
        PollTotals poison = pollUntil(result -> result.deadLettered() > 0);
        assertEquals(1, poison.deadLettered);
        ConsumerRecord<String, String> poisonRecord = awaitDlqRecord("{not-json");
        assertTrue(new String(poisonRecord.headers().lastHeader("dlq-error").value(), StandardCharsets.UTF_8)
                .contains("IllegalArgumentException"));
    }

    private Invoice seedInvoice(
            String invoiceId, String orderId, String fileName, byte[] bytes) {
        Instant now = Instant.now();
        String objectKey = "uploads/" + invoiceId + "/" + fileName;
        Invoice invoice = new Invoice(
                invoiceId, orderId, "cust_storage", InvoiceStatus.UPLOAD_REQUESTED,
                "idem-" + invoiceId, "hash-" + invoiceId, "corr-" + invoiceId,
                fileName, "application/pdf", bytes.length, FileValidation.sha256Hex(bytes),
                objectKey, now.plus(Duration.ofMinutes(10)), null, null, null, now, now, 0);
        invoiceRepository.insert(invoice, eventFactory.uploadRequested(invoice));
        return invoice;
    }

    private void putObject(String objectKey, byte[] bytes) {
        s3Client.putObject(PutObjectRequest.builder()
                        .bucket(BUCKET).key(objectKey).contentType("application/pdf").build(),
                RequestBody.fromBytes(bytes));
    }

    private String envelope(String eventId, Invoice invoice, long sizeBytes, String etag) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("invoiceId", invoice.id());
        payload.put("objectKey", invoice.objectKey());
        payload.put("bucket", BUCKET);
        payload.put("etag", etag);
        payload.put("sizeBytes", sizeBytes);
        payload.put("contentType", "application/pdf");
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId);
        envelope.put("eventType", "invoices.storage.object_uploaded.v1");
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", Instant.now().toString());
        envelope.put("producer", "invoice-storage");
        envelope.put("aggregateType", "Invoice");
        envelope.put("aggregateId", invoice.id());
        envelope.put("correlationId", invoice.correlationId());
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", "ecom.invoices.storage.v1-invoices.storage.object_uploaded.v1-value");
        envelope.put("payload", payload);
        return objectMapper.writeValueAsString(envelope);
    }

    private void sendEvent(String value) throws Exception {
        Properties config = new Properties();
        config.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        config.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        config.put(ProducerConfig.ACKS_CONFIG, "all");
        try (KafkaProducer<String, String> producer = new KafkaProducer<>(config)) {
            producer.send(new ProducerRecord<>("ecom.invoices.storage.v1", "inv", value))
                    .get(20, TimeUnit.SECONDS);
        }
    }

    private PollTotals pollUntil(Predicate condition) {
        int processed = 0;
        int quarantined = 0;
        int duplicates = 0;
        int deadLettered = 0;
        long deadline = System.nanoTime() + Duration.ofSeconds(45).toNanos();
        while (System.nanoTime() < deadline) {
            InvoiceStorageEventConsumer.PollResult result = consumer.pollOnce(Duration.ofMillis(500));
            processed += result.processed();
            quarantined += result.quarantined();
            duplicates += result.duplicates();
            deadLettered += result.deadLettered();
            PollTotals totals = new PollTotals(processed, quarantined, duplicates, deadLettered);
            if (condition.test(totals)) {
                return totals;
            }
        }
        throw new AssertionError("Timed out waiting for storage consumer condition");
    }

    @FunctionalInterface
    private interface Predicate {
        boolean test(PollTotals totals);
    }

    private record PollTotals(int processed, int quarantined, int duplicates, int deadLettered) {
    }

    private static ConsumerRecord<String, String> awaitDlqRecord(String expectedValue) {
        Properties config = new Properties();
        config.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ConsumerConfig.GROUP_ID_CONFIG, "invoice-storage-dlq-check-" + UUID.randomUUID());
        config.put(ConsumerConfig.AUTO_OFFSET_RESET_CONFIG, "earliest");
        config.put(ConsumerConfig.ENABLE_AUTO_COMMIT_CONFIG, "false");
        config.put(ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        config.put(ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        try (KafkaConsumer<String, String> dlqConsumer = new KafkaConsumer<>(config)) {
            dlqConsumer.subscribe(List.of("ecom.invoices.storage.dlq.v1"));
            long deadline = System.nanoTime() + Duration.ofSeconds(30).toNanos();
            while (System.nanoTime() < deadline) {
                ConsumerRecords<String, String> records = dlqConsumer.poll(Duration.ofMillis(500));
                for (ConsumerRecord<String, String> record : records) {
                    if (expectedValue.equals(record.value())) {
                        return record;
                    }
                }
            }
        }
        throw new AssertionError("Expected DLQ record not found");
    }
}
