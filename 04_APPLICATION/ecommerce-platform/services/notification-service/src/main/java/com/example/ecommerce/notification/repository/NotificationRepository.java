package com.example.ecommerce.notification.repository;

import com.example.ecommerce.notification.domain.NotificationAttempt;
import com.example.ecommerce.notification.domain.NotificationContact;
import com.example.ecommerce.notification.outbox.OutboxEvent;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface NotificationRepository {
    Optional<NotificationAttempt> findById(String notificationId);

    Optional<NotificationAttempt> findByEventId(String eventId);

    Optional<NotificationContact> findContact(String customerRef);

    void insert(NotificationAttempt attempt, OutboxEvent event);

    List<NotificationAttempt> search(
            String status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorId,
            int limit);
}
