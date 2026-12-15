package com.example.ecommerce.notification.delivery;

import com.example.ecommerce.notification.domain.NotificationContact;

public interface NotificationDelivery {
    DeliveryResult deliver(NotificationContact contact, String templateRef, String notificationId);
}
