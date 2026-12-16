package com.example.ecommerce.order.saga;

import com.example.ecommerce.order.domain.Order;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

@Service
public class CheckoutSagaOrchestrator {
    private static final Logger log = LoggerFactory.getLogger(CheckoutSagaOrchestrator.class);

    private final CheckoutSagaProperties properties;
    private final CheckoutSagaStateService state;
    private final InventoryPaymentClient client;

    public CheckoutSagaOrchestrator(
            CheckoutSagaProperties properties,
            CheckoutSagaStateService state,
            InventoryPaymentClient client) {
        this.properties = properties;
        this.state = state;
        this.client = client;
    }

    public Order orchestrateIfEnabled(Order order) {
        if (!properties.isEnabled()) {
            return order;
        }
        return orchestrate(order);
    }

    public Order orchestrate(Order order) {
        // Saga state is persisted before any remote call so a crash always leaves a recoverable record.
        CheckoutSaga saga = state.begin(order.id());
        if (saga.status() == CheckoutSagaStatus.COMPLETED) {
            return order;
        }
        if (saga.status() == CheckoutSagaStatus.COMPENSATED || saga.status() == CheckoutSagaStatus.FAILED) {
            throw new CheckoutConflictException(
                    saga.failureReason() == null ? "CHECKOUT_FAILED" : saga.failureReason(),
                    saga.failedStep() == null ? "CHECKOUT" : saga.failedStep(),
                    "Checkout already failed for order " + order.id() + " with reason " + saga.failureReason());
        }
        if (saga.status() == CheckoutSagaStatus.COMPENSATING) {
            boolean cleaned = cleanup(order, saga.reservationId(), saga.paymentId());
            if (cleaned) {
                state.failCompensated(order.id(),
                        saga.failureReason() == null ? "CHECKOUT_FAILED" : saga.failureReason(),
                        saga.failedStep() == null ? "RECOVERY" : saga.failedStep(), saga.lastError());
            }
            throw new CheckoutConflictException(
                    saga.failureReason() == null ? "CHECKOUT_FAILED" : saga.failureReason(),
                    saga.failedStep() == null ? "RECOVERY" : saga.failedStep(),
                    "Checkout compensation requires recovery for order " + order.id());
        }

        String reservationId = saga.reservationId();
        if (reservationId == null) {
            try {
                InventoryPaymentClient.Reservation reservation = client.reserveInventory(order);
                reservationId = reservation.reservationId();
                saga = state.markInventoryReserved(order.id(), reservationId);
            } catch (CheckoutDependencyException ex) {
                log.warn("Checkout inventory reservation failed order={} reason={}", order.id(), ex.reasonCode());
                state.failWithoutReservation(order.id(), ex.reasonCode(), "INVENTORY", ex.getMessage());
                throw new CheckoutConflictException(ex.reasonCode(), "INVENTORY",
                        "Checkout failed at INVENTORY (" + ex.reasonCode() + ")", ex);
            }
        }

        String paymentId = saga.paymentId();
        if (paymentId == null) {
            try {
                InventoryPaymentClient.Payment payment = client.authorizePayment(order);
                if (!"CAPTURED".equals(payment.status()) && !"AUTHORIZED".equals(payment.status())) {
                    String reason = payment.failureReason().isBlank()
                            ? "PAYMENT_FAILED" : payment.failureReason();
                    // A declined payment has no captured funds to refund; only release the held stock.
                    compensateAndThrow(order, reason, "PAYMENT", reservationId, null,
                            "Payment status " + payment.status());
                }
                paymentId = payment.paymentId();
                saga = state.markPaymentAuthorized(order.id(), paymentId);
            } catch (CheckoutDependencyException ex) {
                log.warn("Checkout payment call failed order={} reason={}", order.id(), ex.reasonCode());
                compensateAndThrow(order, ex.reasonCode(), "PAYMENT", reservationId, null, ex.getMessage());
            }
        }

        try {
            client.commitReservation(reservationId, order.id(), order.correlationId());
        } catch (CheckoutDependencyException ex) {
            log.warn("Checkout inventory commit failed order={} reason={}", order.id(), ex.reasonCode());
            compensateAndThrow(order, ex.reasonCode(), "INVENTORY_COMMIT",
                    reservationId, paymentId, ex.getMessage());
        }

        Order confirmed = state.completeConfirmed(order.id(), paymentId);
        log.info("Checkout saga completed order={} reservation={} payment={}",
                order.id(), reservationId, paymentId);
        return confirmed;
    }

    private void compensateAndThrow(
            Order order,
            String reasonCode,
            String failedStep,
            String reservationId,
            String paymentToRefund,
            String error) {
        boolean cleaned = true;
        String cleanupError = null;
        if (paymentToRefund != null) {
            try {
                client.refundPayment(paymentToRefund, order, "SAGA_COMPENSATION");
            } catch (RuntimeException ex) {
                cleaned = false;
                cleanupError = "refund failed: " + ex.getMessage();
            }
        }
        if (reservationId != null) {
            try {
                client.releaseReservation(reservationId, order.id(), order.correlationId(), "SAGA_COMPENSATION");
            } catch (RuntimeException ex) {
                cleaned = false;
                cleanupError = (cleanupError == null ? "" : cleanupError + "; ")
                        + "release failed: " + ex.getMessage();
            }
        }
        String recordedError = cleanupError == null ? error : cleanupError;
        if (cleaned) {
            state.failCompensated(order.id(), reasonCode, failedStep, recordedError);
        } else {
            // Keep COMPENSATING for the controlled recovery/compensation endpoint in the next slice.
            state.failCompensating(order.id(), reasonCode, failedStep, recordedError);
        }
        throw new CheckoutConflictException(reasonCode, failedStep,
                "Checkout failed at " + failedStep + " (" + reasonCode + ")");
    }

    private boolean cleanup(Order order, String reservationId, String paymentId) {
        boolean cleaned = true;
        if (paymentId != null) {
            try {
                client.refundPayment(paymentId, order, "SAGA_COMPENSATION");
            } catch (RuntimeException ex) {
                log.debug("Saga cleanup refund failed: {}", ex.getClass().getSimpleName());
                cleaned = false;
            }
        }
        if (reservationId != null) {
            try {
                client.releaseReservation(reservationId, order.id(), order.correlationId(), "SAGA_COMPENSATION");
            } catch (RuntimeException ex) {
                log.debug("Saga cleanup reservation release failed: {}", ex.getClass().getSimpleName());
                cleaned = false;
            }
        }
        return cleaned;
    }
}
