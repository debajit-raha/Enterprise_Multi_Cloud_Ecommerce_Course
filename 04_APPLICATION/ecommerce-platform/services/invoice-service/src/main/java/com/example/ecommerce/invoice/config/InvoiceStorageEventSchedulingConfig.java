package com.example.ecommerce.invoice.config;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;

// Scheduling is disabled in tests that call the storage consumer manually.
@Configuration
@EnableScheduling
@ConditionalOnProperty(name = "ecommerce.invoices.storage-events.scheduling-enabled", havingValue = "true", matchIfMissing = true)
public class InvoiceStorageEventSchedulingConfig {
}
