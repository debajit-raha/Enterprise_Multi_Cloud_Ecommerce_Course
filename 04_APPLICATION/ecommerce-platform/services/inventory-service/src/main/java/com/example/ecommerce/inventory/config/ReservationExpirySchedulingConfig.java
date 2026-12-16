package com.example.ecommerce.inventory.config;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;

// Conditional scheduling avoids background expiry in unrelated persistence/security tests.
@Configuration
@EnableScheduling
@ConditionalOnProperty(name = "ecommerce.inventory.expiry.scheduling-enabled", havingValue = "true", matchIfMissing = true)
public class ReservationExpirySchedulingConfig {
}
