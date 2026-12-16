package com.example.ecommerce.bff;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import tools.jackson.databind.ObjectMapper;

@Configuration
public class BffConfig {
    @Bean
    OidcClient oidcClient(BffProperties properties, ObjectMapper objectMapper) {
        return new OidcClient(properties, objectMapper);
    }
}
