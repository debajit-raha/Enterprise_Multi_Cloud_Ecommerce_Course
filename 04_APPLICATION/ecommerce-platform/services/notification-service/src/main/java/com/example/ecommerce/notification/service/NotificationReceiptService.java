package com.example.ecommerce.notification.service;

import com.example.ecommerce.notification.api.NotificationReceiptResponse;
import com.example.ecommerce.notification.config.NotificationProviderProperties;
import com.example.ecommerce.notification.domain.InvalidNotificationSignatureException;
import com.example.ecommerce.notification.domain.NotificationAttempt;
import com.example.ecommerce.notification.domain.NotificationNotFoundException;
import com.example.ecommerce.notification.domain.NotificationStatus;
import com.example.ecommerce.notification.outbox.NotificationEventFactory;
import com.example.ecommerce.notification.outbox.OutboxEvent;
import com.example.ecommerce.notification.repository.NotificationRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.time.Clock;
import java.time.Instant;

@Service
public class NotificationReceiptService {
    private final NotificationRepository repository;
    private final NotificationEventFactory eventFactory;
    private final NotificationProviderProperties properties;
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public NotificationReceiptService(
            NotificationRepository repository,
            NotificationEventFactory eventFactory,
            NotificationProviderProperties properties,
            ObjectMapper objectMapper,
            Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.properties = properties;
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    @Transactional
    public NotificationReceiptResponse handle(
            String provider, String eventId, String signature, String timestamp, String payload) {
        if (!"sandbox".equals(provider)) {
            throw new IllegalArgumentException("Unsupported notification receipt provider: " + provider);
        }
        if (!StringUtils.hasText(eventId)) {
            throw new IllegalArgumentException("X-Provider-Event-Id must not be blank");
        }
        if (!verifySignature(signature, timestamp, payload)) {
            throw new InvalidNotificationSignatureException();
        }
        JsonNode node;
        try {
            node = objectMapper.readTree(payload);
        } catch (RuntimeException ex) {
            throw new IllegalArgumentException("Notification receipt payload is not valid JSON", ex);
        }
        String payloadEventId = node.path("eventId").asString("");
        String notificationId = node.path("notificationId").asString("");
        String status = node.path("status").asString("").toUpperCase();
        if (!StringUtils.hasText(notificationId) || (!"DELIVERED".equals(status) && !"BOUNCED".equals(status))) {
            throw new IllegalArgumentException("Receipt payload requires notificationId and status DELIVERED|BOUNCED");
        }
        if (!payloadEventId.isBlank() && !payloadEventId.equals(eventId)) {
            throw new IllegalArgumentException("Receipt eventId header does not match payload eventId");
        }
        Instant now = clock.instant();
        boolean inserted = repository.insertReceiptEvent(provider, eventId.trim(), notificationId, status, now);
        if (!inserted) {
            return new NotificationReceiptResponse("DUPLICATE_IGNORED", provider, eventId.trim(), notificationId);
        }
        NotificationAttempt current = repository.findByIdForUpdate(notificationId)
                .orElseThrow(() -> new NotificationNotFoundException(notificationId));
        NotificationStatus target = "DELIVERED".equals(status) ? NotificationStatus.SENT : NotificationStatus.FAILED;
        String failureReason = target == NotificationStatus.FAILED ? "PROVIDER_BOUNCED" : null;
        Instant sentAt = target == NotificationStatus.SENT
                ? (current.sentAt() == null ? now : current.sentAt()) : current.sentAt();
        NotificationAttempt updated = new NotificationAttempt(
                current.id(), current.eventId(), current.eventType(), current.aggregateType(),
                current.aggregateId(), current.customerRef(), current.channel(), current.templateRef(),
                current.targetRef(), target, failureReason, current.attempts(),
                current.correlationId(), current.occurredAt(), sentAt,
                current.createdAt(), now, current.version() + 1);
        OutboxEvent event = null;
        if (target != current.status()) {
            event = target == NotificationStatus.SENT
                    ? eventFactory.sent(updated) : eventFactory.failed(updated);
        }
        repository.updateReceipt(updated, event);
        return new NotificationReceiptResponse("ACCEPTED", provider, eventId.trim(), notificationId);
    }

    private boolean verifySignature(String signature, String timestamp, String payload) {
        if (!StringUtils.hasText(signature) || !StringUtils.hasText(timestamp)) {
            return false;
        }
        long ts;
        try {
            ts = Long.parseLong(timestamp.trim());
        } catch (NumberFormatException ex) {
            return false;
        }
        if (Math.abs(clock.instant().getEpochSecond() - ts) > properties.getReceiptToleranceSeconds()) {
            return false;
        }
        String[] parts = signature.trim().split(",");
        String t = null;
        String v1 = null;
        for (String part : parts) {
            String[] pair = part.trim().split("=", 2);
            if (pair.length == 2 && "t".equals(pair[0])) {
                t = pair[1];
            } else if (pair.length == 2 && "v1".equals(pair[0])) {
                v1 = pair[1];
            }
        }
        if (t == null || v1 == null || !t.equals(timestamp.trim())) {
            return false;
        }
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(properties.getReceiptSecret().getBytes(StandardCharsets.UTF_8),
                    "HmacSHA256"));
            byte[] raw = mac.doFinal((t + "." + payload).getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(raw.length * 2);
            for (byte value : raw) {
                hex.append(String.format("%02x", value));
            }
            return MessageDigest.isEqual(hex.toString().getBytes(StandardCharsets.UTF_8),
                    v1.trim().toLowerCase().getBytes(StandardCharsets.UTF_8));
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException("HMAC-SHA256 is not available", ex);
        }
    }
}
