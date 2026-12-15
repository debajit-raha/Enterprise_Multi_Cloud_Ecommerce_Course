package com.example.ecommerce.inventory;

import com.example.ecommerce.inventory.domain.ReservationStatus;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class ReservationStatusTest {
    @Test
    void lifecycleAllowsOnlyHeldToTerminalTransition() {
        assertTrue(ReservationStatus.HELD.canCommit());
        assertTrue(ReservationStatus.HELD.canRelease());
        assertFalse(ReservationStatus.COMMITTED.canCommit());
        assertFalse(ReservationStatus.RELEASED.canRelease());
        assertTrue(ReservationStatus.COMMITTED.isTerminal());
        assertTrue(ReservationStatus.RELEASED.isTerminal());
    }
}
