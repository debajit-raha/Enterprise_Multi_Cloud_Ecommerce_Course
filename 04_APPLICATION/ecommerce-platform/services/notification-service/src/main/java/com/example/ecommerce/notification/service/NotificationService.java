package com.example.ecommerce.notification.service;

import com.example.ecommerce.notification.delivery.DeliveryResult;
import com.example.ecommerce.notification.delivery.NotificationDelivery;
import com.example.ecommerce.notification.domain.NotificationAttempt;
import com.example.ecommerce.notification.domain.NotificationContact;
import com.example.ecommerce.notification.domain.NotificationEventMessage;
import com.example.ecommerce.notification.domain.NotificationIngestionResult;
import com.example.ecommerce.notification.domain.NotificationNotFoundException;
import com.example.ecommerce.notification.domain.NotificationPage;
import com.example.ecommerce.notification.domain.NotificationStatus;
import com.example.ecommerce.notification.outbox.NotificationEventFactory;
import com.example.ecommerce.notification.outbox.OutboxEvent;
import com.example.ecommerce.notification.repository.NotificationRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;
import tools.jackson.databind.ObjectMapper;

import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Instant;
import java.time.format.DateTimeParseException;
import java.util.Base64;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;

@Service
public class NotificationService {
    private static final int MAX_LIMIT = 200;
    private static final Map<String, String> EVENT_TEMPLATES = Map.of(
            "orders.order.confirmed.v1", "ORDER_CONFIRMED",
            "orders.order.cancelled.v1", "ORDER_CANCELLED",
            "payments.payment.failed.v1", "PAYMENT_FAILED",
            "invoices.invoice.processed.v1", "INVOICE_READY",
            "invoices.invoice.failed.v1", "INVOICE_FAILED");

    private final NotificationRepository repository;
    private final NotificationDelivery delivery;
    private final NotificationEventFactory eventFactory;
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public NotificationService(
            NotificationRepository repository,
            NotificationDelivery delivery,
            NotificationEventFactory eventFactory,
            ObjectMapper objectMapper,
            Clock clock) {
        this.repository = repository;
        this.delivery = delivery;
        this.eventFactory = eventFactory;
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    /**
     * Internal idempotent ingestion boundary for the future Kafka consumers. There is intentionally
     * no HTTP write endpoint for notifications.
     */
    @Transactional
    public NotificationIngestionResult ingest(String envelopeJson) {
        if (!StringUtils.hasText(envelopeJson)) {
            throw new IllegalArgumentException("Event envelope must not be blank");
        }
        NotificationEventMessage message;
        try {
            message = objectMapper.readValue(envelopeJson, NotificationEventMessage.class);
        } catch (RuntimeException ex) {
            throw new IllegalArgumentException("Event envelope is not valid JSON: " + ex.getMessage(), ex);
        }
        if (message == null) {
            throw new IllegalArgumentException("Event envelope must not be null");
        }
        requireNonBlank(message.eventId(), "eventId");
        requireNonBlank(message.eventType(), "eventType");
        String eventType = message.eventType().trim();
        String templateRef = EVENT_TEMPLATES.get(eventType);
        if (templateRef == null) {
            return new NotificationIngestionResult("IGNORED_UNSUPPORTED_EVENT", null);
        }
        requireNonBlank(message.occurredAt(), "occurredAt");
        requireNonBlank(message.aggregateType(), "aggregateType");
        requireNonBlank(message.aggregateId(), "aggregateId");
        requireNonBlank(message.correlationId(), "correlationId");
        Instant occurredAt;
        try {
            occurredAt = Instant.parse(message.occurredAt().trim());
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException("occurredAt must be an ISO-8601 instant", ex);
        }
        Map<String, Object> payload = message.payload() == null ? Map.of() : message.payload();
        String customerRef = extractCustomerRef(payload);

        Optional<NotificationAttempt> existing = repository.findByEventId(message.eventId().trim());
        if (existing.isPresent()) {
            return new NotificationIngestionResult("DUPLICATE_IGNORED", existing.get().id());
        }

        Instant now = clock.instant();
        String notificationId = "ntf_" + UUID.randomUUID().toString().replace("-", "");
        NotificationStatus status;
        String failureReason = null;
        Instant sentAt = null;
        Optional<NotificationContact> contact = repository.findContact(customerRef);
        if (contact.isEmpty()) {
            status = NotificationStatus.FAILED;
            failureReason = "CONTACT_NOT_FOUND";
        } else if (!contact.get().enabled()) {
            status = NotificationStatus.FAILED;
            failureReason = "CONTACT_DISABLED";
        } else {
            DeliveryResult deliveryResult = delivery.deliver(contact.get(), templateRef, notificationId);
            if (deliveryResult.delivered()) {
                status = NotificationStatus.SENT;
                sentAt = now;
            } else {
                status = NotificationStatus.FAILED;
                failureReason = deliveryResult.failureCode() == null
                        ? "DELIVERY_FAILED" : deliveryResult.failureCode();
            }
        }
        NotificationAttempt attempt = new NotificationAttempt(
                notificationId,
                message.eventId().trim(),
                eventType,
                message.aggregateType().trim(),
                message.aggregateId().trim(),
                customerRef,
                "EMAIL",
                templateRef,
                customerRef,
                status,
                failureReason,
                1,
                message.correlationId().trim(),
                occurredAt,
                sentAt,
                now,
                now,
                0);
        OutboxEvent event = status.isSuccessful()
                ? eventFactory.sent(attempt)
                : eventFactory.failed(attempt);
        repository.insert(attempt, event);
        return new NotificationIngestionResult(status.name(), notificationId);
    }

    @Transactional(readOnly = true)
    public NotificationPage search(String status, String from, String to, int limit, String cursor) {
        if (limit < 1 || limit > MAX_LIMIT) {
            throw new IllegalArgumentException("limit must be between 1 and " + MAX_LIMIT);
        }
        String normalizedStatus = null;
        if (StringUtils.hasText(status)) {
            try {
                normalizedStatus = NotificationStatus.valueOf(status.trim().toUpperCase()).name();
            } catch (IllegalArgumentException ex) {
                throw new IllegalArgumentException("status must be SENT or FAILED", ex);
            }
        }
        Instant fromInstant = parseOptionalInstant(from, "from");
        Instant toInstant = parseOptionalInstant(to, "to");
        if (fromInstant != null && toInstant != null && fromInstant.isAfter(toInstant)) {
            throw new IllegalArgumentException("from must not be after to");
        }
        Cursor decoded = decodeCursor(cursor);
        int fetchLimit = limit + 1;
        List<NotificationAttempt> rows = repository.search(
                normalizedStatus, fromInstant, toInstant,
                decoded.createdAt(), decoded.recordId(), fetchLimit);
        boolean hasMore = rows.size() > limit;
        List<NotificationAttempt> page = hasMore ? rows.subList(0, limit) : rows;
        String nextCursor = hasMore ? encodeCursor(page.getLast()) : null;
        return new NotificationPage(List.copyOf(page), nextCursor);
    }

    @Transactional(readOnly = true)
    public NotificationAttempt getNotification(String notificationId) {
        return repository.findById(notificationId)
                .orElseThrow(() -> new NotificationNotFoundException(notificationId));
    }

    private static String extractCustomerRef(Map<String, Object> payload) {
        Object value = payload.get("customerRef");
        if (!(value instanceof String customerRef) || !StringUtils.hasText(customerRef)) {
            throw new IllegalArgumentException("payload.customerRef must be a non-blank string");
        }
        return customerRef.trim();
    }

    private static void requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
    }

    private static Instant parseOptionalInstant(String value, String name) {
        if (!StringUtils.hasText(value)) {
            return null;
        }
        try {
            return Instant.parse(value.trim());
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException(name + " must be an ISO-8601 instant", ex);
        }
    }

    private static String encodeCursor(NotificationAttempt attempt) {
        String raw = attempt.createdAt().toString() + "|" + attempt.id();
        return Base64.getUrlEncoder().withoutPadding().encodeToString(raw.getBytes(StandardCharsets.UTF_8));
    }

    private static Cursor decodeCursor(String cursor) {
        if (!StringUtils.hasText(cursor)) {
            return new Cursor(null, null);
        }
        try {
            String raw = new String(Base64.getUrlDecoder().decode(cursor.trim()), StandardCharsets.UTF_8);
            int separator = raw.indexOf('|');
            if (separator <= 0 || separator == raw.length() - 1) {
                throw new IllegalArgumentException("cursor is malformed");
            }
            Instant createdAt = Instant.parse(raw.substring(0, separator));
            String recordId = raw.substring(separator + 1);
            return new Cursor(createdAt, recordId);
        } catch (IllegalArgumentException | DateTimeParseException ex) {
            throw new IllegalArgumentException("cursor is invalid", ex);
        }
    }

    private record Cursor(Instant createdAt, String recordId) {
    }
}
