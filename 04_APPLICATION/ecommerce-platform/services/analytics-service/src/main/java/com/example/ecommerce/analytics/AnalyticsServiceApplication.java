package com.example.ecommerce.analytics;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class AnalyticsServiceApplication {
    private static ConfigurableApplicationContext applicationContext;

    public static void main(String[] args) {
        applicationContext = SpringApplication.run(AnalyticsServiceApplication.class, args);
        if (applicationContext == null) {
            throw new IllegalStateException("Application context was not created");
        }
    }
}
