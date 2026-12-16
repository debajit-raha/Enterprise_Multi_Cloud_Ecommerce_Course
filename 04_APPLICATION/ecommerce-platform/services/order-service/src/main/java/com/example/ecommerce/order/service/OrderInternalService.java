package com.example.ecommerce.order.service;

import com.example.ecommerce.order.api.CompensationResponse;
import com.example.ecommerce.order.api.OrderReferenceResponse;
import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderNotFoundException;
import com.example.ecommerce.order.domain.OrderStateConflictException;
import com.example.ecommerce.order.repository.OrderRepository;
import com.example.ecommerce.order.saga.CheckoutConflictException;
import com.example.ecommerce.order.saga.CheckoutSaga;
import com.example.ecommerce.order.saga.CheckoutSagaStateService;
import com.example.ecommerce.order.saga.CheckoutSagaStatus;
import com.example.ecommerce.order.saga.InventoryPaymentClient;
import com.example.ecommerce.order.security.InternalOrderActor;
import com.example.ecommerce.order.web.CorrelationIdFilter;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.time.Clock;
import java.time.Instant;

@Service
public class OrderInternalService {
    private static final Logger log = LoggerFactory.getLogger(OrderInternalService.class);

    private final OrderRepository orderRepository;
    private final CheckoutSagaStateService sagaStateService;
    private final InventoryPaymentClient inventoryPaymentClient;
    private final InternalOrderActionRepository actionRepository;
    private final Clock clock;

    public OrderInternalService(
            OrderRepository orderRepository,
            CheckoutSagaStateService sagaStateService,
            InventoryPaymentClient inventoryPaymentClient,
            InternalOrderActionRepository actionRepository,
            Clock clock) {
        this.orderRepository = orderRepository;
        this.sagaStateService = sagaStateService;
        this.inventoryPaymentClient = inventoryPaymentClient;
        this.actionRepository = actionRepository;
        this.clock = clock;
    }

    public OrderReferenceResponse reference(String orderId, InternalOrderActor actor) {
        Order order = orderRepository.findById(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        recordAction(order.id(), "ORDER_REFERENCE_READ", actor, null, "SUCCESS", null);
        log.info("Internal order reference accessed order={} actor={} correlation={}",
                order.id(), actor.clientId(), CorrelationIdFilter.currentCorrelationId());
        return OrderReferenceResponse.from(order);
    }

    public CompensationResponse compensate(String orderId, String reason, InternalOrderActor actor) {
        Order order = orderRepository.findById(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        CheckoutSaga saga = sagaStateService.find(orderId)
                .orElseThrow(() -> new OrderStateConflictException(
                        "Order " + orderId + " has no checkout saga to compensate"));

        if (saga.status() == CheckoutSagaStatus.COMPLETED) {
            recordAction(order.id(), "ORDER_COMPENSATE", actor, reason, "REJECTED_COMPLETED",
                    "confirmed orders must use a business refund/cancellation flow");
            throw new OrderStateConflictException(
                    "Completed checkout saga for order " + orderId + " cannot be compensated internally");
        }
        if (saga.status() == CheckoutSagaStatus.COMPENSATED
                || saga.status() == CheckoutSagaStatus.FAILED) {
            recordAction(order.id(), "ORDER_COMPENSATE", actor, reason,
                    "ALREADY_" + saga.status().name(), null);
            return CompensationResponse.from(order, saga, false, actor, clock.instant());
        }

        try {
            // Idempotency keys are stable per order/operation, so retrying a failed compensation
            // never charges/refunds twice or releases another reservation.
            if (saga.paymentId() != null) {
                inventoryPaymentClient.refundPayment(saga.paymentId(), order, "INTERNAL_COMPENSATION");
            }
            if (saga.reservationId() != null) {
                inventoryPaymentClient.releaseReservation(
                        saga.reservationId(), order.id(), order.correlationId(), reason);
            }
            String reasonCode = saga.failureReason() == null ? "INTERNAL_COMPENSATION" : saga.failureReason();
            String failedStep = saga.failedStep() == null ? "RECOVERY" : saga.failedStep();
            Order failedOrder = sagaStateService.failCompensated(
                    order.id(), reasonCode, failedStep, "compensated by " + actor.clientId());
            CheckoutSaga compensated = sagaStateService.get(order.id());
            Instant now = clock.instant();
            recordAction(order.id(), "ORDER_COMPENSATE", actor, reason, "COMPENSATED", null);
            log.info("Internal order compensation completed order={} actor={} reservation={} payment={}",
                    order.id(), actor.clientId(), saga.reservationId(), saga.paymentId());
            return CompensationResponse.from(failedOrder, compensated, true, actor, now);
        } catch (RuntimeException ex) {
            sagaStateService.failCompensating(order.id(), reason, "RECOVERY", ex.getMessage());
            recordAction(order.id(), "ORDER_COMPENSATE", actor, reason, "COMPENSATION_INCOMPLETE",
                    ex.getMessage());
            log.warn("Internal order compensation incomplete order={} actor={}",
                    order.id(), actor.clientId(), ex);
            throw new CheckoutConflictException("COMPENSATION_INCOMPLETE", "RECOVERY",
                    "Controlled compensation could not be completed for order " + orderId, ex);
        }
    }

    private void recordAction(
            String orderId,
            String action,
            InternalOrderActor actor,
            String reason,
            String outcome,
            String detail) {
        actionRepository.record(
                orderId,
                action,
                actor.clientId(),
                actor.subject(),
                CorrelationIdFilter.currentCorrelationId(),
                reason,
                outcome,
                detail,
                clock.instant());
    }
}
