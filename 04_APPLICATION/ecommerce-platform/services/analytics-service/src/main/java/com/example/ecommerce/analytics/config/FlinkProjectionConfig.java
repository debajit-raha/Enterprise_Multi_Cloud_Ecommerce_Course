package com.example.ecommerce.analytics.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties(FlinkProjectionProperties.class)
public class FlinkProjectionConfig {
}
