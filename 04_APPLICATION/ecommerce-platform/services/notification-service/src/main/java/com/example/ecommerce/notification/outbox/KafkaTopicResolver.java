package com.example.ecommerce.notification.outbox;

import org.springframework.stereotype.Component;

import java.util.Map;

// Explicit allow-list mapping prevents a malformed outbox eventType from creating arbitrary Kafka topics.
@Component
public class KafkaTopicResolver {
    private static final Map<String, String> PREFIX_TO_TOPIC = Map.of(
            "catalog.", "ecom.catalog.v1",
            "orders.", "ecom.orders.v1",
            "inventory.", "ecom.inventory.v1",
            "payments.", "ecom.payments.v1",
            "invoices.", "ecom.invoices.v1",
            "notifications.", "ecom.notifications.v1",
            "analytics.", "ecom.analytics.v1");

    public String topicFor(String eventType) {
        for (Map.Entry<String, String> entry : PREFIX_TO_TOPIC.entrySet()) {
            if (eventType.startsWith(entry.getKey())) {
                return entry.getValue();
            }
        }
        throw new IllegalArgumentException("No Kafka topic mapping for event type: " + eventType);
    }
}
