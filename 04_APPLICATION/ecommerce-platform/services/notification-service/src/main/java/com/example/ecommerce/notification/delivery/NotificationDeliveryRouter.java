package com.example.ecommerce.notification.delivery;

import com.example.ecommerce.notification.config.NotificationProviderProperties;
import com.example.ecommerce.notification.domain.NotificationContact;
import org.springframework.context.annotation.Primary;
import org.springframework.stereotype.Component;

@Primary
@Component
public class NotificationDeliveryRouter implements NotificationDelivery {
    private final SyntheticEmailDelivery synthetic;
    private final SandboxEmailDelivery sandbox;
    private final NotificationProviderProperties properties;

    public NotificationDeliveryRouter(
            SyntheticEmailDelivery synthetic,
            SandboxEmailDelivery sandbox,
            NotificationProviderProperties properties) {
        this.synthetic = synthetic;
        this.sandbox = sandbox;
        this.properties = properties;
    }

    @Override
    public DeliveryResult deliver(NotificationContact contact, String templateRef, String notificationId) {
        if ("sandbox".equals(properties.getMode())) {
            return sandbox.deliver(contact, templateRef, notificationId);
        }
        return synthetic.deliver(contact, templateRef, notificationId);
    }
}
