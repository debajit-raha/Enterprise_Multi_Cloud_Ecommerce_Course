package com.example.ecommerce.platform.observability;

import ch.qos.logback.classic.spi.ILoggingEvent;
import ch.qos.logback.classic.spi.IThrowableProxy;
import ch.qos.logback.classic.spi.ThrowableProxyUtil;
import ch.qos.logback.core.LayoutBase;
import org.slf4j.MDC;

import java.time.Instant;

/**
 * Minimal ECS-compatible JSON console layout with MDC trace/span/correlation
 * fields and message scrubbing. Avoids printing request bodies, headers or
 * exception payloads that could contain secrets.
 */
public class EcsJsonLayout extends LayoutBase<ILoggingEvent> {
    private String serviceName = "unknown-service";
    private String serviceVersion = "unknown";

    public void setServiceName(String serviceName) {
        this.serviceName = serviceName;
    }

    public void setServiceVersion(String serviceVersion) {
        this.serviceVersion = serviceVersion;
    }

    @Override
    public String doLayout(ILoggingEvent event) {
        StringBuilder json = new StringBuilder(512);
        json.append('{');
        field(json, "@timestamp", Instant.ofEpochMilli(event.getTimeStamp()).toString());
        json.append(",\"log\":{\"level\":");
        quote(json, event.getLevel().toString());
        json.append(",\"logger\":");
        quote(json, event.getLoggerName());
        json.append("},\"process\":{\"pid\":");
        json.append(ProcessHandle.current().pid());
        json.append(",\"thread\":{\"name\":");
        quote(json, event.getThreadName());
        json.append("}},\"service\":{\"name\":");
        quote(json, serviceName);
        json.append(",\"version\":");
        quote(json, serviceVersion);
        json.append("},\"message\":");
        quote(json, SensitiveDataScrubber.scrub(event.getFormattedMessage()));
        putMdc(json, TraceContext.TRACE_ID);
        putMdc(json, TraceContext.SPAN_ID);
        putMdc(json, TraceContext.CORRELATION_ID);
        IThrowableProxy proxy = event.getThrowableProxy();
        if (proxy != null) {
            json.append(",\"error\":{\"type\":");
            quote(json, proxy.getClassName());
            json.append(",\"message\":");
            quote(json, SensitiveDataScrubber.scrub(proxy.getMessage()));
            json.append(",\"stack_trace\":");
            quote(json, SensitiveDataScrubber.scrub(
                    ThrowableProxyUtil.asString(proxy)));
            json.append('}');
        }
        json.append(",\"ecs\":{\"version\":\"8.11\"}}\n");
        return json.toString();
    }

    private static void putMdc(StringBuilder json, String key) {
        String value = MDC.get(key);
        if (value != null && !value.isBlank()) {
            json.append(',');
            quote(json, key);
            json.append(':');
            quote(json, value);
        }
    }

    private static void field(StringBuilder json, String key, String value) {
        quote(json, key);
        json.append(':');
        quote(json, value);
    }

    private static void quote(StringBuilder json, String value) {
        if (value == null) {
            json.append("null");
            return;
        }
        json.append('"');
        for (int i = 0; i < value.length(); i++) {
            char c = value.charAt(i);
            switch (c) {
                case '"' -> json.append("\\\"");
                case '\\' -> json.append("\\\\");
                case '\n' -> json.append("\\n");
                case '\r' -> json.append("\\r");
                case '\t' -> json.append("\\t");
                default -> {
                    if (c < 0x20) {
                        json.append(String.format("\\u%04x", (int) c));
                    } else {
                        json.append(c);
                    }
                }
            }
        }
        json.append('"');
    }
}
