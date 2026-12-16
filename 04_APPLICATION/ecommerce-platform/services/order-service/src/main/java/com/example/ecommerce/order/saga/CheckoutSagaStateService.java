package com.example.ecommerce.order.saga;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.outbox.OrderEventFactory;
import com.example.ecommerce.order.outbox.OutboxEvent;
import com.example.ecommerce.order.repository.OrderRepository;
import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Clock;
import java.time.Instant;
import java.util.Locale;
import java.util.Optional;

@Service
public class CheckoutSagaStateService {
    private final CheckoutSagaRepository sagaRepository;
    private final OrderRepository orderRepository;
    private final OrderEventFactory eventFactory;
    private final Clock clock;
    private final MeterRegistry meterRegistry;

    public CheckoutSagaStateService(
            CheckoutSagaRepository sagaRepository,
            OrderRepository orderRepository,
            OrderEventFactory eventFactory,
            Clock clock,
            MeterRegistry meterRegistry) {
        this.sagaRepository = sagaRepository;
        this.orderRepository = orderRepository;
        this.eventFactory = eventFactory;
        this.clock = clock;
        this.meterRegistry = meterRegistry;
    }

    @Transactional
    public CheckoutSaga begin(String orderId) {
        sagaRepository.insertIfAbsent(orderId, clock.instant());
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga was not created for " + orderId));
    }

    @Transactional(readOnly = true)
    public CheckoutSaga get(String orderId) {
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga not found for " + orderId));
    }

    @Transactional(readOnly = true)
    public Optional<CheckoutSaga> find(String orderId) {
        return sagaRepository.find(orderId);
    }

    @Transactional
    public CheckoutSaga markInventoryReserved(String orderId, String reservationId) {
        CheckoutSaga saga = require(orderId);
        if (saga.reservationId() != null && saga.reservationId().equals(reservationId)
                && saga.status() != CheckoutSagaStatus.STARTED) {
            return saga;
        }
        return save(saga, CheckoutSagaStatus.INVENTORY_RESERVED, reservationId, saga.paymentId(),
                null, null, null);
    }

    @Transactional
    public CheckoutSaga markPaymentAuthorized(String orderId, String paymentId) {
        CheckoutSaga saga = require(orderId);
        if (paymentId.equals(saga.paymentId())
                && (saga.status() == CheckoutSagaStatus.PAYMENT_AUTHORIZED
                    || saga.status() == CheckoutSagaStatus.COMPLETED)) {
            return saga;
        }
        return save(saga, CheckoutSagaStatus.PAYMENT_AUTHORIZED, saga.reservationId(), paymentId,
                null, null, null);
    }

    @Transactional
    public Order completeConfirmed(String orderId, String paymentId) {
        CheckoutSaga saga = require(orderId);
        Instant now = clock.instant();
        Order current = orderRepository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new IllegalStateException("Order not found during saga completion " + orderId));
        Order result = current;
        if (current.status() == OrderStatus.PENDING_PAYMENT) {
            Order confirmed = new Order(
                    current.id(), current.customerRef(), OrderStatus.CONFIRMED,
                    current.totalAmountMinor(), current.currency(), current.idempotencyKey(),
                    current.requestHash(), current.correlationId(), current.cancelIdempotencyKey(),
                    current.createdAt(), now, current.version() + 1, current.lines());
            OutboxEvent event = eventFactory.orderConfirmed(confirmed, paymentId);
            orderRepository.updateConfirmation(confirmed, event, "checkout-saga");
            result = confirmed;
        } else if (current.status() != OrderStatus.CONFIRMED) {
            throw new CheckoutConflictException("ORDER_STATE_CONFLICT", "CONFIRM",
                    "Order " + orderId + " cannot be confirmed from state " + current.status());
        }
        if (saga.status() != CheckoutSagaStatus.COMPLETED) {
            save(saga, CheckoutSagaStatus.COMPLETED, saga.reservationId(), paymentId,
                    null, null, null);
        }
        return result;
    }

    @Transactional
    public Order failCompensated(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.COMPENSATED, reasonCode, failedStep, error);
    }

    @Transactional
    public Order failCompensating(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.COMPENSATING, reasonCode, failedStep, error);
    }

    @Transactional
    public Order failWithoutReservation(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.FAILED, reasonCode, failedStep, error);
    }

    private Order failInternal(
            String orderId, CheckoutSagaStatus targetSagaStatus,
            String reasonCode, String failedStep, String error) {
        CheckoutSaga saga = require(orderId);
        Instant now = clock.instant();
        Order current = orderRepository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new IllegalStateException("Order not found during saga failure " + orderId));
        Order result = current;
        if (current.status() == OrderStatus.PENDING_PAYMENT) {
            Order failed = new Order(
                    current.id(), current.customerRef(), OrderStatus.FAILED,
                    current.totalAmountMinor(), current.currency(), current.idempotencyKey(),
                    current.requestHash(), current.correlationId(), current.cancelIdempotencyKey(),
                    current.createdAt(), now, current.version() + 1, current.lines());
            OutboxEvent event = eventFactory.orderFailed(failed, reasonCode, failedStep);
            orderRepository.updateFailure(failed, event, reasonCode, "checkout-saga");
            result = failed;
        } else if (current.status() != OrderStatus.FAILED && current.status() != OrderStatus.CANCELLED) {
            throw new CheckoutConflictException("ORDER_STATE_CONFLICT", failedStep,
                    "Order " + orderId + " cannot be failed from state " + current.status());
        }
        save(saga, targetSagaStatus, saga.reservationId(), saga.paymentId(),
                reasonCode, failedStep, truncate(error));
        return result;
    }

    private CheckoutSaga require(String orderId) {
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga not found for " + orderId));
    }

    private CheckoutSaga save(
            CheckoutSaga saga,
            CheckoutSagaStatus status,
            String reservationId,
            String paymentId,
            String failureReason,
            String failedStep,
            String lastError) {
        CheckoutSaga updated = new CheckoutSaga(
                saga.orderId(), status, reservationId, paymentId, failureReason, failedStep,
                lastError, saga.createdAt(), clock.instant(), saga.version() + 1);
        sagaRepository.update(updated, saga.version());
        recordTerminalMetric(status);
        return updated;
    }

    private void recordTerminalMetric(CheckoutSagaStatus status) {
        if (status == CheckoutSagaStatus.COMPLETED || status == CheckoutSagaStatus.COMPENSATING
                || status == CheckoutSagaStatus.COMPENSATED || status == CheckoutSagaStatus.FAILED) {
            Counter.builder("ecommerce.checkout.saga")
                    .description("Checkout saga terminal/compensation transitions")
                    .tag("outcome", status.name().toLowerCase(Locale.ROOT))
                    .register(meterRegistry)
                    .increment();
        }
    }

    private static String truncate(String value) {
        if (value == null) {
            return null;
        }
        return value.length() <= 1000 ? value : value.substring(0, 1000);
    }
}
