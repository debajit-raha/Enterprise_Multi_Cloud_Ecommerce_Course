package com.example.ecommerce.audit.config;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;

@Configuration
@EnableScheduling
@ConditionalOnProperty(name = "ecommerce.audit.archive.scheduling-enabled", havingValue = "true", matchIfMissing = true)
public class AuditArchiveSchedulingConfig {
}
