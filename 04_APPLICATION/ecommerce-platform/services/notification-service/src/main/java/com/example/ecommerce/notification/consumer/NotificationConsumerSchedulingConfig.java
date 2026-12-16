package com.example.ecommerce.notification.consumer;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;

// Scheduling is disabled in tests to prevent background polling while test code calls pollOnce directly.
@Configuration
@EnableScheduling
@ConditionalOnProperty(name = "ecommerce.notification.consumer.scheduling-enabled", havingValue = "true", matchIfMissing = true)
public class NotificationConsumerSchedulingConfig {
}
