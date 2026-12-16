package com.example.ecommerce.payment.service;

import com.example.ecommerce.payment.domain.PaymentReconciliationException;
import com.example.ecommerce.payment.domain.PaymentStatus;
import com.example.ecommerce.payment.domain.PaymentTransaction;
import com.example.ecommerce.payment.outbox.PaymentEventFactory;
import com.example.ecommerce.payment.repository.PaymentRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.time.Clock;
import java.time.Instant;
import java.util.List;

@Service
public class WebhookReconciliationService {
    private final PaymentRepository paymentRepository;
    private final PaymentEventFactory eventFactory;
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public WebhookReconciliationService(
            PaymentRepository paymentRepository,
            PaymentEventFactory eventFactory,
            ObjectMapper objectMapper,
            Clock clock) {
        this.paymentRepository = paymentRepository;
        this.eventFactory = eventFactory;
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    /**
     * Applies provider webhook business meaning beyond simple dedup: validates payment/order/amount/
     * currency/providerReference binding and reconciles AUTHORIZED payments to CAPTURED/FAILED.
     * Synthetic provider events are intentionally not reconciled here (existing synthetic contract).
     */
    @Transactional
    public String reconcile(String provider, String eventId, String payload) {
        if (!"sandbox".equals(provider)) {
            return "NOT_APPLICABLE";
        }
        JsonNode node;
        try {
            node = objectMapper.readTree(payload);
        } catch (RuntimeException ex) {
            throw new IllegalArgumentException("Sandbox webhook payload is not valid JSON", ex);
        }
        if (node == null || !node.isObject()) {
            throw new IllegalArgumentException("Sandbox webhook payload must be a JSON object");
        }
        String payloadEventId = node.path("eventId").asString("");
        if (!payloadEventId.isBlank() && !payloadEventId.equals(eventId)) {
            throw new IllegalArgumentException("Webhook eventId header does not match payload eventId");
        }
        String type = node.path("type").asString("");
        if (type.isBlank()) {
            throw new IllegalArgumentException("Webhook payload type is required");
        }
        if (!"payment.captured".equals(type) && !"payment.failed".equals(type)) {
            return "IGNORED_EVENT_TYPE";
        }
        String providerReference = node.path("providerReference").asString("");
        String orderId = node.path("orderId").asString("");
        String currency = node.path("currency").asString("");
        JsonNode amountNode = node.path("amountMinor");
        if (providerReference.isBlank() || orderId.isBlank() || currency.isBlank()
                || !amountNode.isNumber()) {
            throw new IllegalArgumentException(
                    "Webhook payload requires providerReference, orderId, amountMinor and currency");
        }
        long amountMinor = amountNode.asLong();
        PaymentTransaction payment = paymentRepository
                .findByProviderReferenceForUpdate(provider, providerReference)
                .orElseThrow(() -> new PaymentReconciliationException(
                        "No payment matches providerReference " + providerReference));
        if (!payment.orderId().equals(orderId)
                || payment.amountMinor() != amountMinor
                || !payment.currency().equals(currency)) {
            throw new PaymentReconciliationException(
                    "Webhook payment reference/order/amount/currency does not match stored payment "
                            + payment.id());
        }
        Instant now = clock.instant();
        if ("payment.captured".equals(type)) {
            if (payment.status() == PaymentStatus.CAPTURED) {
                return "ALREADY_CAPTURED";
            }
            if (payment.status() != PaymentStatus.AUTHORIZED) {
                throw new PaymentReconciliationException(
                        "Cannot reconcile captured event for payment " + payment.id()
                                + " in state " + payment.status());
            }
            PaymentTransaction captured = new PaymentTransaction(
                    payment.id(), payment.orderId(), payment.idempotencyKey(), payment.requestHash(),
                    payment.provider(), payment.providerReference(), payment.amountMinor(),
                    payment.refundedAmountMinor(), payment.currency(), PaymentStatus.CAPTURED, null,
                    payment.correlationId(), payment.createdAt(), now, payment.version() + 1);
            paymentRepository.update(captured, List.of(eventFactory.captured(captured)));
            return "CAPTURE_APPLIED";
        }
        if (payment.status() == PaymentStatus.FAILED) {
            return "ALREADY_FAILED";
        }
        if (payment.status() != PaymentStatus.AUTHORIZED) {
            throw new PaymentReconciliationException(
                    "Cannot reconcile failed event for payment " + payment.id()
                            + " in state " + payment.status());
        }
        String reasonCode = node.path("reasonCode").asString("");
        if (reasonCode.isBlank()) {
            reasonCode = "SANDBOX_FAILED";
        }
        PaymentTransaction failed = new PaymentTransaction(
                payment.id(), payment.orderId(), payment.idempotencyKey(), payment.requestHash(),
                payment.provider(), payment.providerReference(), payment.amountMinor(),
                payment.refundedAmountMinor(), payment.currency(), PaymentStatus.FAILED, reasonCode,
                payment.correlationId(), payment.createdAt(), now, payment.version() + 1);
        paymentRepository.update(failed, List.of(eventFactory.failed(failed)));
        return "FAILED_APPLIED";
    }
}
