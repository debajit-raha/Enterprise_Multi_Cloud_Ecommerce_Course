package com.example.ecommerce.notification.delivery;

import com.example.ecommerce.notification.domain.NotificationContact;
import org.springframework.stereotype.Component;

/**
 * Deterministic local provider adapter behind NotificationDelivery port. It returns a provider
 * receipt reference (notification id) without exposing raw email; receipt webhook confirms or
 * bounces delivery. Real provider HTTP/SMTP adapter remains future replacement behind same port.
 */
@Component
public class SandboxEmailDelivery implements NotificationDelivery {
    @Override
    public DeliveryResult deliver(NotificationContact contact, String templateRef, String notificationId) {
        if (contact.email().startsWith("bounce-")) {
            return new DeliveryResult(false, "PROVIDER_REJECTED");
        }
        return new DeliveryResult(true, null);
    }
}
