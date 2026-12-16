package com.example.ecommerce.notification.repository;

import com.example.ecommerce.notification.domain.NotificationAttempt;
import com.example.ecommerce.notification.domain.NotificationContact;
import com.example.ecommerce.notification.outbox.OutboxEvent;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface NotificationRepository {
    Optional<NotificationAttempt> findById(String notificationId);

    Optional<NotificationAttempt> findByIdForUpdate(String notificationId);

    Optional<NotificationAttempt> findNextRetryDueForUpdate(Instant now, int maxAttempts);

    Optional<NotificationAttempt> findByEventId(String eventId);

    Optional<NotificationContact> findContact(String customerRef);

    void insert(NotificationAttempt attempt, OutboxEvent event);

    void markRetrySuccess(NotificationAttempt attempt, OutboxEvent event);

    void markRetryFailed(NotificationAttempt attempt, Instant nextAttemptAt);

    void markDeadLettered(NotificationAttempt attempt, String reason, String lastError, Instant now);

    void updateReceipt(NotificationAttempt attempt, OutboxEvent event);

    boolean insertReceiptEvent(
            String provider, String eventId, String notificationId, String outcome, Instant receivedAt);

    List<NotificationAttempt> search(
            String status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorId,
            int limit);
}
