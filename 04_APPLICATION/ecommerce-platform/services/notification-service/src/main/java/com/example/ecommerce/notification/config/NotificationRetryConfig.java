package com.example.ecommerce.notification.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties({NotificationRetryProperties.class, NotificationProviderProperties.class})
public class NotificationRetryConfig {
}
