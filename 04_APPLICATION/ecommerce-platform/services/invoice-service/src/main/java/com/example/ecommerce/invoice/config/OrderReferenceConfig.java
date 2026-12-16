package com.example.ecommerce.invoice.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties(OrderReferenceProperties.class)
public class OrderReferenceConfig {
}
