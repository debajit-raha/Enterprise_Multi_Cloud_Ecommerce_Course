package com.example.ecommerce.notification.outbox;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;

// Scheduling is disabled in tests that do not exercise the relay to avoid background Kafka traffic.
@Configuration
@EnableScheduling
@ConditionalOnProperty(name = "ecommerce.outbox.kafka.scheduling-enabled", havingValue = "true", matchIfMissing = true)
public class KafkaOutboxSchedulingConfig {
}
