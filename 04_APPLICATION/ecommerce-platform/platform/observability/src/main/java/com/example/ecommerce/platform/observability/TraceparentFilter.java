package com.example.ecommerce.platform.observability;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.slf4j.MDC;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;

/**
 * Accepts or creates W3C traceparent for every HTTP request, adds traceId/spanId
 * to MDC for structured logs, and returns the server traceparent response header.
 */
public class TraceparentFilter extends OncePerRequestFilter {
    private static final Logger log = LoggerFactory.getLogger(TraceparentFilter.class);
    public static final String TRACEPARENT_HEADER = "traceparent";
    private static final String SERVICE_KEY = "service";
    private static final String VERSION_KEY = "version";

    private final String serviceName;
    private final String serviceVersion;

    public TraceparentFilter(String serviceName, String serviceVersion) {
        this.serviceName = serviceName;
        this.serviceVersion = serviceVersion;
    }

    @Override
    protected void doFilterInternal(
            HttpServletRequest request, HttpServletResponse response, FilterChain filterChain)
            throws ServletException, IOException {
        String incoming = request.getHeader(TRACEPARENT_HEADER);
        String traceparent = TraceContext.newTraceparent(incoming);
        TraceContext.ParsedTraceparent parsed = TraceContext.parse(traceparent);
        if (parsed != null) {
            MDC.put(TraceContext.TRACE_ID, parsed.traceId());
            MDC.put(TraceContext.SPAN_ID, parsed.spanId());
        }
        MDC.put(SERVICE_KEY, serviceName);
        MDC.put(VERSION_KEY, serviceVersion);
        String incomingCorrelation = request.getHeader("X-Correlation-Id");
        if (incomingCorrelation != null && incomingCorrelation.matches("^[A-Za-z0-9._-]{1,128}$")) {
            MDC.put(TraceContext.CORRELATION_ID, incomingCorrelation);
        }
        response.setHeader(TRACEPARENT_HEADER, traceparent);
        log.info("http.request.start method={} path={}", request.getMethod(), request.getRequestURI());
        try {
            filterChain.doFilter(request, response);
        } finally {
            MDC.remove(TraceContext.TRACE_ID);
            MDC.remove(TraceContext.SPAN_ID);
            MDC.remove(SERVICE_KEY);
            MDC.remove(VERSION_KEY);
        }
    }
}
