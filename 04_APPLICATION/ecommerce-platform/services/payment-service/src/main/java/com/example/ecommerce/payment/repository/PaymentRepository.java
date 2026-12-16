package com.example.ecommerce.payment.repository;

import com.example.ecommerce.payment.domain.PaymentRefund;
import com.example.ecommerce.payment.domain.PaymentTransaction;
import com.example.ecommerce.payment.outbox.OutboxEvent;

import java.util.List;
import java.util.Optional;

public interface PaymentRepository {
    Optional<PaymentTransaction> findById(String paymentId);

    Optional<PaymentTransaction> findByIdForUpdate(String paymentId);

    Optional<PaymentTransaction> findByProviderReferenceForUpdate(String provider, String providerReference);

    Optional<PaymentTransaction> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey);

    Optional<PaymentRefund> findRefundByIdempotencyKey(String idempotencyKey);

    void insert(PaymentTransaction payment, List<OutboxEvent> events);

    void update(PaymentTransaction payment, List<OutboxEvent> events);

    void insertRefund(PaymentRefund refund, PaymentTransaction payment, OutboxEvent event);
}
