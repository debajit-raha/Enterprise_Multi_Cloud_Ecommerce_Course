package com.example.ecommerce.notification;

import com.example.ecommerce.notification.domain.NotificationStatus;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class NotificationStatusTest {
    @Test
    void statusSuccessFlagIsExplicit() {
        assertTrue(NotificationStatus.SENT.isSuccessful());
        assertFalse(NotificationStatus.FAILED.isSuccessful());
    }
}
