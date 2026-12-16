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
