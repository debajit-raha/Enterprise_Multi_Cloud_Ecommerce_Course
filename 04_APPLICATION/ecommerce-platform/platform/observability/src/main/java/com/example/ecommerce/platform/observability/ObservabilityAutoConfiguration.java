package com.example.ecommerce.platform.observability;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.AutoConfiguration;
import org.springframework.boot.autoconfigure.condition.ConditionalOnWebApplication;
import org.springframework.boot.web.servlet.FilterRegistrationBean;
import org.springframework.context.annotation.Bean;
import org.springframework.core.Ordered;

@AutoConfiguration
@ConditionalOnWebApplication(type = ConditionalOnWebApplication.Type.SERVLET)
public class ObservabilityAutoConfiguration {
    @Bean
    FilterRegistrationBean<TraceparentFilter> traceparentFilter(
            @Value("${spring.application.name:unknown-service}") String serviceName,
            @Value("${info.app.version:unknown}") String serviceVersion) {
        FilterRegistrationBean<TraceparentFilter> registration = new FilterRegistrationBean<>();
        registration.setFilter(new TraceparentFilter(serviceName, serviceVersion));
        registration.setOrder(Ordered.HIGHEST_PRECEDENCE);
        registration.addUrlPatterns("/*");
        return registration;
    }
}
