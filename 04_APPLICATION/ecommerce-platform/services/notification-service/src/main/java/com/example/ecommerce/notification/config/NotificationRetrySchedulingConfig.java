package com.example.ecommerce.notification.config;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;

@Configuration
@EnableScheduling
@ConditionalOnProperty(name = "ecommerce.notifications.retry.scheduling-enabled", havingValue = "true", matchIfMissing = true)
public class NotificationRetrySchedulingConfig {
}
