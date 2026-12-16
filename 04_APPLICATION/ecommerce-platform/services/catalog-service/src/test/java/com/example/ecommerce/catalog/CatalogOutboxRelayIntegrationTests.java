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
