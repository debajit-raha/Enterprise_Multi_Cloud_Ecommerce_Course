package com.example.ecommerce.payment.service;

import com.example.ecommerce.payment.api.WebhookResponse;
import com.example.ecommerce.payment.domain.InvalidWebhookSignatureException;
import com.example.ecommerce.payment.repository.WebhookRepository;
import com.example.ecommerce.payment.web.WebhookVerifier;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;

@Service
public class WebhookService {
    private final WebhookVerifier verifier;
    private final WebhookRepository repository;
    private final WebhookReconciliationService reconciliationService;
    private final Clock clock;

    public WebhookService(
            WebhookVerifier verifier,
            WebhookRepository repository,
            WebhookReconciliationService reconciliationService,
            Clock clock) {
        this.verifier = verifier;
        this.repository = repository;
        this.reconciliationService = reconciliationService;
        this.clock = clock;
    }

    @Transactional
    public WebhookResponse handle(
            String provider, String eventId, String signature, String timestamp, String payload) {
        if (!"synthetic".equals(provider) && !"sandbox".equals(provider)) {
            throw new IllegalArgumentException("Unsupported webhook provider: " + provider);
        }
        if (!StringUtils.hasText(eventId)) {
            throw new IllegalArgumentException("X-Provider-Event-Id must not be blank");
        }
        if (!verifier.verify(provider, payload, signature, timestamp)) {
            throw new InvalidWebhookSignatureException();
        }
        Instant now = clock.instant();
        boolean inserted = repository.insertIfAbsent(
                provider, eventId.trim(), sha256(payload), now);
        if (!inserted) {
            return new WebhookResponse("DUPLICATE_IGNORED", provider, eventId.trim());
        }
        String outcome = reconciliationService.reconcile(provider, eventId.trim(), payload);
        repository.markReconciliationOutcome(provider, eventId.trim(), outcome);
        return new WebhookResponse("ACCEPTED", provider, eventId.trim());
    }

    private static String sha256(String value) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest(value.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte b : digest) {
                hex.append(String.format("%02x", b));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }
}
