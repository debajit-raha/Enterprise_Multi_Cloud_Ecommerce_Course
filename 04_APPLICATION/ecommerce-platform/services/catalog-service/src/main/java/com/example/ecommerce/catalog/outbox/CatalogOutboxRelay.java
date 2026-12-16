package com.example.ecommerce.catalog.outbox;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.time.Clock;
import java.util.List;

@Component
public class CatalogOutboxRelay {
    private static final Logger log = LoggerFactory.getLogger(CatalogOutboxRelay.class);

    private final CatalogOutboxRepository repository;
    private final OutboxEventPublisher publisher;
    private final KafkaOutboxProperties properties;
    private final Clock clock;

    public CatalogOutboxRelay(
            CatalogOutboxRepository repository,
            OutboxEventPublisher publisher,
            KafkaOutboxProperties properties,
            Clock clock) {
        this.repository = repository;
        this.publisher = publisher;
        this.properties = properties;
        this.clock = clock;
    }

    @Scheduled(
            fixedDelayString = "${ecommerce.outbox.kafka.poll-interval-ms:2000}",
            initialDelayString = "${ecommerce.outbox.kafka.initial-delay-ms:2000}")
    public void scheduledRelay() {
        try {
            RelayResult result = relayDueEvents();
            if (result.processed() > 0) {
                log.info("Catalog outbox relay cycle processed={} published={} failed={}",
                        result.processed(), result.published(), result.failed());
            }
        } catch (RuntimeException ex) {
            log.error("Catalog outbox relay cycle failed", ex);
        }
    }

    // Each due row is published then conditionally marked; failure increments attempts for bounded retry/DLQ visibility.
    public RelayResult relayDueEvents() {
        List<OutboxMessage> due = repository.findDue(properties.getBatchSize(), properties.getMaxAttempts());
        int published = 0;
        int failed = 0;
        for (OutboxMessage message : due) {
            try {
                publisher.publish(message);
                repository.markPublished(message.eventId(), clock.instant());
                published++;
            } catch (RuntimeException ex) {
                repository.markFailed(message.eventId(), ex.getMessage());
                failed++;
                log.warn("Catalog outbox event {} publish attempt failed", message.eventId(), ex);
            }
        }
        return new RelayResult(due.size(), published, failed);
    }

    public record RelayResult(int processed, int published, int failed) {
    }
}
