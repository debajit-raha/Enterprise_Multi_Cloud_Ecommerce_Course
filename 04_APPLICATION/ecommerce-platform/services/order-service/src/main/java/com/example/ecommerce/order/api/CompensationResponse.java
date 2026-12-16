package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.saga.CheckoutSaga;
import com.example.ecommerce.order.saga.CheckoutSagaStatus;
import com.example.ecommerce.order.security.InternalOrderActor;

import java.time.Instant;

public record CompensationResponse(
        String orderId,
        String orderStatus,
        String sagaStatus,
        String reservationId,
        String paymentId,
        String reasonCode,
        String failedStep,
        boolean compensatedNow,
        String actorRef,
        Instant recordedAt) {

    public static CompensationResponse from(
            Order order,
            CheckoutSaga saga,
            boolean compensatedNow,
            InternalOrderActor actor,
            Instant recordedAt) {
        String sagaStatus = saga.status() == CheckoutSagaStatus.COMPENSATING && compensatedNow
                ? CheckoutSagaStatus.COMPENSATED.name() : saga.status().name();
        return new CompensationResponse(
                order.id(),
                order.status().name(),
                compensatedNow ? CheckoutSagaStatus.COMPENSATED.name() : sagaStatus,
                saga.reservationId(),
                saga.paymentId(),
                saga.failureReason(),
                saga.failedStep(),
                compensatedNow,
                actor.clientId(),
                recordedAt);
    }
}
