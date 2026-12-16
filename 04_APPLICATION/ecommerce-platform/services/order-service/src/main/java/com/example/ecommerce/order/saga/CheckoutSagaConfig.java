package com.example.ecommerce.order.saga;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties(CheckoutSagaProperties.class)
public class CheckoutSagaConfig {
}
