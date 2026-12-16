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
        properties = {"ecommerce.notification.consumer.scheduling-enabled=false", "ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.notifications.retry.scheduling-enabled=false"})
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
