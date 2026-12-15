package com.example.ecommerce.payment.service;

import com.example.ecommerce.payment.api.AuthorizePaymentRequest;
import com.example.ecommerce.payment.api.RefundPaymentRequest;
import com.example.ecommerce.payment.domain.IdempotencyConflictException;
import com.example.ecommerce.payment.domain.PaymentNotFoundException;
import com.example.ecommerce.payment.domain.PaymentRefund;
import com.example.ecommerce.payment.domain.PaymentStateConflictException;
import com.example.ecommerce.payment.domain.PaymentStatus;
import com.example.ecommerce.payment.domain.PaymentTransaction;
import com.example.ecommerce.payment.outbox.OutboxEvent;
import com.example.ecommerce.payment.outbox.PaymentEventFactory;
import com.example.ecommerce.payment.provider.PaymentProvider;
import com.example.ecommerce.payment.provider.ProviderDecision;
import com.example.ecommerce.payment.repository.PaymentRepository;
import com.example.ecommerce.payment.web.CorrelationIdFilter;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Service
public class PaymentService {
    private final PaymentRepository repository;
    private final PaymentEventFactory eventFactory;
    private final PaymentProvider provider;
    private final Clock clock;

    public PaymentService(
            PaymentRepository repository,
            PaymentEventFactory eventFactory,
            PaymentProvider provider,
            Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.provider = provider;
        this.clock = clock;
    }

    @Transactional
    public PaymentTransaction authorize(String idempotencyKey, AuthorizePaymentRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String orderId = requireNonBlank(request.orderId(), "orderId");
        String providerName = requireNonBlank(request.provider(), "provider");
        String currency = request.currency().trim();
        long amountMinor = request.amountMinor();
        String token = request.paymentMethodToken().trim();
        boolean captureNow = request.capture() == null || request.capture();
        String requestHash = authorizeHash(orderId, amountMinor, currency, providerName, token, captureNow);

        Optional<PaymentTransaction> existing = repository.findByOrderIdAndIdempotencyKey(orderId, key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different payment request");
            }
            return existing.get();
        }

        Instant now = clock.instant();
        String paymentId = "pay_" + UUID.randomUUID().toString().replace("-", "");
        String correlationId = CorrelationIdFilter.currentCorrelationId();
        ProviderDecision decision = provider.authorize(providerName, token, amountMinor, currency);
        PaymentTransaction payment;
        List<OutboxEvent> events = new ArrayList<>();
        if (!decision.approved()) {
            payment = new PaymentTransaction(
                    paymentId, orderId, key, requestHash, providerName, null, amountMinor, 0L,
                    currency, PaymentStatus.FAILED, decision.failureCode(), correlationId,
                    now, now, 0);
            events.add(eventFactory.failed(payment));
        } else if (captureNow) {
            ProviderDecision captureDecision = provider.capture(providerName, decision.providerReference());
            if (!captureDecision.approved()) {
                payment = new PaymentTransaction(
                        paymentId, orderId, key, requestHash, providerName, decision.providerReference(),
                        amountMinor, 0L, currency, PaymentStatus.FAILED, captureDecision.failureCode(),
                        correlationId, now, now, 0);
                events.add(eventFactory.authorized(payment));
                events.add(eventFactory.failed(payment));
            } else {
                payment = new PaymentTransaction(
                        paymentId, orderId, key, requestHash, providerName, decision.providerReference(),
                        amountMinor, 0L, currency, PaymentStatus.CAPTURED, null, correlationId,
                        now, now, 0);
                events.add(eventFactory.authorized(payment));
                events.add(eventFactory.captured(payment));
            }
        } else {
            payment = new PaymentTransaction(
                    paymentId, orderId, key, requestHash, providerName, decision.providerReference(),
                    amountMinor, 0L, currency, PaymentStatus.AUTHORIZED, null, correlationId,
                    now, now, 0);
            events.add(eventFactory.authorized(payment));
        }
        repository.insert(payment, events);
        return payment;
    }

    @Transactional
    public PaymentTransaction capture(String paymentId, String idempotencyKey) {
        requireNonBlank(idempotencyKey, "Idempotency-Key");
        PaymentTransaction current = repository.findByIdForUpdate(paymentId)
                .orElseThrow(() -> new PaymentNotFoundException(paymentId));
        if (current.status() == PaymentStatus.CAPTURED) {
            return current;
        }
        if (!current.status().canCapture()) {
            throw new PaymentStateConflictException(
                    "Payment " + paymentId + " cannot be captured from state " + current.status());
        }
        ProviderDecision decision = provider.capture(current.provider(), current.providerReference());
        if (!decision.approved()) {
            throw new PaymentStateConflictException(
                    "Provider capture failed for payment " + paymentId + ": " + decision.failureCode());
        }
        Instant now = clock.instant();
        PaymentTransaction captured = new PaymentTransaction(
                current.id(), current.orderId(), current.idempotencyKey(), current.requestHash(),
                current.provider(), current.providerReference(), current.amountMinor(),
                current.refundedAmountMinor(), current.currency(), PaymentStatus.CAPTURED, null,
                current.correlationId(), current.createdAt(), now, current.version() + 1);
        repository.update(captured, List.of(eventFactory.captured(captured)));
        return captured;
    }

    @Transactional
    public PaymentTransaction refund(String paymentId, String idempotencyKey, RefundPaymentRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String reason = requireNonBlank(request.reason(), "reason");
        long amountMinor = request.amountMinor();
        String requestHash = refundHash(paymentId, amountMinor, reason);

        Optional<PaymentRefund> existingRefund = repository.findRefundByIdempotencyKey(key);
        if (existingRefund.isPresent()) {
            if (!existingRefund.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different refund request");
            }
            return repository.findById(paymentId)
                    .orElseThrow(() -> new PaymentNotFoundException(paymentId));
        }

        PaymentTransaction current = repository.findByIdForUpdate(paymentId)
                .orElseThrow(() -> new PaymentNotFoundException(paymentId));
        if (!current.status().canRefund()) {
            throw new PaymentStateConflictException(
                    "Payment " + paymentId + " cannot be refunded from state " + current.status());
        }
        if (amountMinor > current.remainingRefundableAmountMinor()) {
            throw new PaymentStateConflictException(
                    "Refund amount exceeds remaining refundable amount " + current.remainingRefundableAmountMinor());
        }
        ProviderDecision decision = provider.refund(
                current.provider(), current.providerReference(), amountMinor);
        if (!decision.approved()) {
            throw new PaymentStateConflictException(
                    "Provider refund failed for payment " + paymentId + ": " + decision.failureCode());
        }
        Instant now = clock.instant();
        long newRefundedAmount = current.refundedAmountMinor() + amountMinor;
        PaymentStatus newStatus = newRefundedAmount == current.amountMinor()
                ? PaymentStatus.REFUNDED : PaymentStatus.PARTIALLY_REFUNDED;
        PaymentTransaction updated = new PaymentTransaction(
                current.id(), current.orderId(), current.idempotencyKey(), current.requestHash(),
                current.provider(), current.providerReference(), current.amountMinor(),
                newRefundedAmount, current.currency(), newStatus, null, current.correlationId(),
                current.createdAt(), now, current.version() + 1);
        PaymentRefund refund = new PaymentRefund(
                "ref_" + UUID.randomUUID().toString().replace("-", ""),
                paymentId, amountMinor, reason, key, requestHash, decision.providerReference(),
                CorrelationIdFilter.currentCorrelationId(), now);
        repository.insertRefund(refund, updated, eventFactory.refunded(updated, refund));
        return updated;
    }

    @Transactional(readOnly = true)
    public PaymentTransaction getPayment(String paymentId) {
        return repository.findById(paymentId)
                .orElseThrow(() -> new PaymentNotFoundException(paymentId));
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static String authorizeHash(
            String orderId, long amountMinor, String currency, String provider,
            String token, boolean captureNow) {
        return sha256(orderId + "|" + amountMinor + "|" + currency + "|" + provider
                + "|" + token + "|" + captureNow);
    }

    private static String refundHash(String paymentId, long amountMinor, String reason) {
        return sha256(paymentId + "|" + amountMinor + "|" + reason);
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
