package com.example.ecommerce.notification.delivery;

import com.example.ecommerce.notification.domain.NotificationContact;
import org.springframework.stereotype.Component;

/**
 * Deterministic local course adapter. It makes no external calls and never exposes raw email in
 * events or API responses. A real email provider adapter replaces this in a later bounded slice.
 */
@Component
public class SyntheticEmailDelivery implements NotificationDelivery {
    @Override
    public DeliveryResult deliver(NotificationContact contact, String templateRef, String notificationId) {
        if (contact.email().startsWith("bounce-")) {
            return new DeliveryResult(false, "PROVIDER_REJECTED");
        }
        return new DeliveryResult(true, null);
    }
}
