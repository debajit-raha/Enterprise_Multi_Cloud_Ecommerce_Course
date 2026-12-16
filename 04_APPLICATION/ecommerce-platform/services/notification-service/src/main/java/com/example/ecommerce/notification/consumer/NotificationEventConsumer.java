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
