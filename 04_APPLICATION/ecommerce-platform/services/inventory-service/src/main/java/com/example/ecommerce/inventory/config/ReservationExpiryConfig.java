package com.example.ecommerce.inventory.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties(ReservationExpiryProperties.class)
public class ReservationExpiryConfig {
}
