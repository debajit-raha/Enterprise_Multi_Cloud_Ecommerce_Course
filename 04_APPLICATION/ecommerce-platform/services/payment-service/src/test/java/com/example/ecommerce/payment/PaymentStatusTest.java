package com.example.ecommerce.payment;

import com.example.ecommerce.payment.domain.PaymentStatus;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class PaymentStatusTest {
    @Test
    void lifecycleAllowsOnlyDefinedTransitions() {
        assertTrue(PaymentStatus.AUTHORIZED.canCapture());
        assertFalse(PaymentStatus.FAILED.canCapture());
        assertTrue(PaymentStatus.CAPTURED.canRefund());
        assertTrue(PaymentStatus.PARTIALLY_REFUNDED.canRefund());
        assertFalse(PaymentStatus.AUTHORIZED.canRefund());
        assertTrue(PaymentStatus.FAILED.isTerminal());
        assertTrue(PaymentStatus.REFUNDED.isTerminal());
    }
}
