package com.example.ecommerce.platform.observability;

import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;

/**
 * Counts HTTP 401/403 responses (authentication/authorization failures, including
 * Keycloak/resource-server token failures) without recording tokens, principals or paths.
 */
public class AuthFailureMetricsFilter extends OncePerRequestFilter {
    private final MeterRegistry meterRegistry;
    private final String serviceName;

    public AuthFailureMetricsFilter(MeterRegistry meterRegistry, String serviceName) {
        this.meterRegistry = meterRegistry;
        this.serviceName = serviceName;
    }

    @Override
    protected void doFilterInternal(
            HttpServletRequest request, HttpServletResponse response, FilterChain filterChain)
            throws ServletException, IOException {
        try {
            filterChain.doFilter(request, response);
        } finally {
            int status = response.getStatus();
            if (status == HttpServletResponse.SC_UNAUTHORIZED || status == HttpServletResponse.SC_FORBIDDEN) {
                Counter.builder("ecommerce.auth.failures")
                        .description("HTTP 401/403 authentication or authorization failures")
                        .tag("service", serviceName)
                        .tag("status", Integer.toString(status))
                        .register(meterRegistry)
                        .increment();
            }
        }
    }
}
