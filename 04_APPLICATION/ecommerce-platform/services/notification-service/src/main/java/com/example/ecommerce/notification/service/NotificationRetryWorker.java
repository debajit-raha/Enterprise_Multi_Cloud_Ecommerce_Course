package com.example.ecommerce.notification.service;

import com.example.ecommerce.notification.config.NotificationRetryProperties;
import com.example.ecommerce.notification.delivery.DeliveryResult;
import com.example.ecommerce.notification.delivery.NotificationDelivery;
import com.example.ecommerce.notification.domain.NotificationAttempt;
import com.example.ecommerce.notification.domain.NotificationContact;
import com.example.ecommerce.notification.domain.NotificationStatus;
import com.example.ecommerce.notification.outbox.NotificationEventFactory;
import com.example.ecommerce.notification.repository.NotificationRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;

import java.time.Clock;
import java.time.Instant;
import java.util.Optional;

@Component
public class NotificationRetryWorker {
    private static final Logger log = LoggerFactory.getLogger(NotificationRetryWorker.class);

    private final NotificationRepository repository;
    private final NotificationDelivery delivery;
    private final NotificationEventFactory eventFactory;
    private final NotificationRetryProperties properties;
    private final TransactionTemplate transactionTemplate;
    private final Clock clock;

    public NotificationRetryWorker(
            NotificationRepository repository,
            NotificationDelivery delivery,
            NotificationEventFactory eventFactory,
            NotificationRetryProperties properties,
            PlatformTransactionManager transactionManager,
            Clock clock) {
        this.repository = repository;
        this.delivery = delivery;
        this.eventFactory = eventFactory;
        this.properties = properties;
        this.transactionTemplate = new TransactionTemplate(transactionManager);
        this.clock = clock;
    }

    @Scheduled(
            fixedDelayString = "${ecommerce.notifications.retry.poll-interval-ms:5000}",
            initialDelayString = "${ecommerce.notifications.retry.initial-delay-ms:5000}")
    public void scheduledRetry() {
        try {
            RetryResult result = retryDue();
            if (result.processed() > 0) {
                log.info("Notification retry cycle processed={} sent={} failed={} deadLettered={}",
                        result.processed(), result.sent(), result.failed(), result.deadLettered());
            }
        } catch (RuntimeException ex) {
            log.error("Notification retry cycle failed", ex);
        }
    }

    public RetryResult retryDue() {
        if (!properties.isEnabled()) {
            return new RetryResult(0, 0, 0, 0);
        }
        int processed = 0;
        int sent = 0;
        int failed = 0;
        int deadLettered = 0;
        for (int i = 0; i < properties.getBatchSize(); i++) {
            RetryOutcome outcome = transactionTemplate.execute(status -> retryNext());
            if (outcome == null || outcome == RetryOutcome.NONE) {
                break;
            }
            processed++;
            if (outcome == RetryOutcome.SENT) {
                sent++;
            } else if (outcome == RetryOutcome.DEAD_LETTERED) {
                deadLettered++;
            } else {
                failed++;
                // Backoff scheduling: if next retry is in future, stop current batch.
                if (properties.getBackoffSeconds() > 0) {
                    break;
                }
            }
        }
        return new RetryResult(processed, sent, failed, deadLettered);
    }

    private RetryOutcome retryNext() {
        Instant now = clock.instant();
        Optional<NotificationAttempt> maybe = repository.findNextRetryDueForUpdate(
                now, properties.getMaxAttempts());
        if (maybe.isEmpty()) {
            return RetryOutcome.NONE;
        }
        NotificationAttempt attempt = maybe.get();
        Optional<NotificationContact> contact = attempt.customerRef() == null
                ? Optional.empty() : repository.findContact(attempt.customerRef());
        DeliveryResult result;
        if (contact.isEmpty()) {
            result = new DeliveryResult(false, "CONTACT_NOT_FOUND");
        } else if (!contact.get().enabled()) {
            result = new DeliveryResult(false, "CONTACT_DISABLED");
        } else {
            result = delivery.deliver(contact.get(), attempt.templateRef(), attempt.id());
        }
        int nextAttempts = attempt.attempts() + 1;
        if (result.delivered()) {
            NotificationAttempt sent = new NotificationAttempt(
                    attempt.id(), attempt.eventId(), attempt.eventType(), attempt.aggregateType(),
                    attempt.aggregateId(), attempt.customerRef(), attempt.channel(), attempt.templateRef(),
                    attempt.targetRef(), NotificationStatus.SENT, null, nextAttempts,
                    attempt.correlationId(), attempt.occurredAt(), now, attempt.createdAt(), now,
                    attempt.version() + 1);
            repository.markRetrySuccess(sent, eventFactory.sent(sent));
            return RetryOutcome.SENT;
        }
        String failureReason = result.failureCode() == null ? "DELIVERY_FAILED" : result.failureCode();
        if (nextAttempts >= properties.getMaxAttempts()) {
            NotificationAttempt dead = new NotificationAttempt(
                    attempt.id(), attempt.eventId(), attempt.eventType(), attempt.aggregateType(),
                    attempt.aggregateId(), attempt.customerRef(), attempt.channel(), attempt.templateRef(),
                    attempt.targetRef(), NotificationStatus.DEAD_LETTERED, failureReason, nextAttempts,
                    attempt.correlationId(), attempt.occurredAt(), null, attempt.createdAt(), now,
                    attempt.version() + 1);
            repository.markDeadLettered(dead, failureReason, "retry attempts exhausted", now);
            return RetryOutcome.DEAD_LETTERED;
        }
        NotificationAttempt retryFailed = new NotificationAttempt(
                attempt.id(), attempt.eventId(), attempt.eventType(), attempt.aggregateType(),
                attempt.aggregateId(), attempt.customerRef(), attempt.channel(), attempt.templateRef(),
                attempt.targetRef(), NotificationStatus.FAILED, failureReason, nextAttempts,
                attempt.correlationId(), attempt.occurredAt(), null, attempt.createdAt(), now,
                attempt.version() + 1);
        repository.markRetryFailed(retryFailed, now.plusSeconds(properties.getBackoffSeconds()));
        return RetryOutcome.FAILED;
    }

    private enum RetryOutcome {
        NONE,
        SENT,
        FAILED,
        DEAD_LETTERED
    }

    public record RetryResult(int processed, int sent, int failed, int deadLettered) {
    }
}
