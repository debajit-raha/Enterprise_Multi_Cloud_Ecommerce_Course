package com.example.ecommerce.invoice.service;

import com.example.ecommerce.invoice.config.InvoiceStorageEventProperties;
import com.example.ecommerce.invoice.storage.StorageEventCompletionService;
import com.example.ecommerce.invoice.storage.StorageEventEnvelope;
import com.example.ecommerce.invoice.storage.StorageEventLedgerService;
import com.example.ecommerce.invoice.storage.StorageEventRetryableException;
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
import tools.jackson.databind.ObjectMapper;

import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

@Component
public class InvoiceStorageEventConsumer {
    private static final Logger log = LoggerFactory.getLogger(InvoiceStorageEventConsumer.class);

    private final KafkaConsumer<String, String> consumer;
    private final KafkaProducer<String, String> dlqProducer;
    private final StorageEventLedgerService ledger;
    private final StorageEventCompletionService completionService;
    private final InvoiceStorageEventProperties properties;
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public InvoiceStorageEventConsumer(
            KafkaConsumer<String, String> consumer,
            @Qualifier("invoiceStorageDlqKafkaProducer") KafkaProducer<String, String> dlqProducer,
            StorageEventLedgerService ledger,
            StorageEventCompletionService completionService,
            InvoiceStorageEventProperties properties,
            ObjectMapper objectMapper,
            Clock clock) {
        this.consumer = consumer;
        this.dlqProducer = dlqProducer;
        this.ledger = ledger;
        this.completionService = completionService;
        this.properties = properties;
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    @PostConstruct
    void subscribe() {
        consumer.subscribe(List.of(properties.getTopic()));
        log.info("invoice-service storage consumer subscribed to {} with group {}",
                properties.getTopic(), properties.getGroupId());
    }

    @Scheduled(
            fixedDelayString = "${ecommerce.invoices.storage-events.poll-interval-ms:1000}",
            initialDelayString = "${ecommerce.invoices.storage-events.initial-delay-ms:1000}")
    public void scheduledPoll() {
        try {
            PollResult result = pollOnce(Duration.ofMillis(500));
            if (result.recordsConsumed() > 0 || result.retryScheduled() > 0) {
                log.info("Invoice storage consumer cycle consumed={} processed={} quarantined={} "
                                + "duplicates={} retried={} deadLettered={}",
                        result.recordsConsumed(), result.processed(), result.quarantined(),
                        result.duplicates(), result.retryScheduled(), result.deadLettered());
            }
        } catch (RuntimeException ex) {
            log.error("Invoice storage consumer poll cycle failed", ex);
        }
    }

    public PollResult pollOnce(Duration timeout) {
        ConsumerRecords<String, String> records = consumer.poll(timeout);
        int consumed = 0;
        int processed = 0;
        int quarantined = 0;
        int duplicates = 0;
        int retryScheduled = 0;
        int deadLettered = 0;
        for (ConsumerRecord<String, String> record : records) {
            TopicPartition partition = new TopicPartition(record.topic(), record.partition());
            OffsetAndMetadata nextOffset = new OffsetAndMetadata(record.offset() + 1);
            StorageEventEnvelope event;
            try {
                event = parse(record.value());
            } catch (IllegalArgumentException ex) {
                sendToDlq(record, ex);
                consumer.commitSync(Map.of(partition, nextOffset));
                consumed++;
                deadLettered++;
                continue;
            }
            StorageEventLedgerService.LedgerRecord ledgerRecord =
                    ledger.registerIfAbsent(event, clock.instant());
            if (ledgerRecord.isTerminal()) {
                consumer.commitSync(Map.of(partition, nextOffset));
                consumed++;
                duplicates++;
                continue;
            }
            try {
                StorageEventCompletionService.CompletionOutcome outcome =
                        completionService.complete(event);
                ledger.markOutcome(event.eventId(), outcome.name(), clock.instant());
                consumer.commitSync(Map.of(partition, nextOffset));
                consumed++;
                if (outcome == StorageEventCompletionService.CompletionOutcome.PROCESSED) {
                    processed++;
                } else {
                    quarantined++;
                }
            } catch (StorageEventRetryableException ex) {
                int attempts = ledger.recordRetry(event.eventId(), ex.getMessage());
                if (attempts >= properties.getMaxAttempts()) {
                    sendToDlq(record, ex);
                    ledger.markDeadLettered(event.eventId(), ex.getMessage(), clock.instant());
                    consumer.commitSync(Map.of(partition, nextOffset));
                    consumed++;
                    deadLettered++;
                } else {
                    consumer.seek(partition, record.offset());
                    retryScheduled++;
                    break;
                }
            } catch (IllegalArgumentException ex) {
                sendToDlq(record, ex);
                ledger.markDeadLettered(event.eventId(), ex.getMessage(), clock.instant());
                consumer.commitSync(Map.of(partition, nextOffset));
                consumed++;
                deadLettered++;
            } catch (RuntimeException ex) {
                int attempts = ledger.recordRetry(event.eventId(), ex.getMessage());
                if (attempts >= properties.getMaxAttempts()) {
                    sendToDlq(record, ex);
                    ledger.markDeadLettered(event.eventId(), ex.getMessage(), clock.instant());
                    consumer.commitSync(Map.of(partition, nextOffset));
                    consumed++;
                    deadLettered++;
                } else {
                    consumer.seek(partition, record.offset());
                    retryScheduled++;
                    break;
                }
            }
        }
        return new PollResult(consumed, processed, quarantined, duplicates, retryScheduled, deadLettered);
    }

    private StorageEventEnvelope parse(String value) {
        try {
            StorageEventEnvelope event = objectMapper.readValue(value, StorageEventEnvelope.class);
            if (event == null) {
                throw new IllegalArgumentException("Storage event body is null");
            }
            return event;
        } catch (IllegalArgumentException ex) {
            throw ex;
        } catch (RuntimeException ex) {
            throw new IllegalArgumentException("Storage event body is not valid JSON: " + ex.getMessage(), ex);
        }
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
            throw new IllegalStateException("Interrupted while publishing storage event to DLQ", ex);
        } catch (ExecutionException | TimeoutException ex) {
            throw new IllegalStateException("Failed to publish storage event to DLQ", ex);
        }
    }

    private static String rootMessage(Throwable error) {
        Throwable current = error;
        while (current.getCause() != null) {
            current = current.getCause();
        }
        return current.getMessage() == null ? current.getClass().getSimpleName() : current.getMessage();
    }

    public record PollResult(
            int recordsConsumed,
            int processed,
            int quarantined,
            int duplicates,
            int retryScheduled,
            int deadLettered) {
    }
}
