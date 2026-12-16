package com.example.ecommerce.platform.observability;

import io.micrometer.core.instrument.Gauge;
import io.micrometer.core.instrument.MeterRegistry;
import org.springframework.context.ApplicationContext;

import java.lang.reflect.Array;
import java.lang.reflect.Method;

/**
 * Registers optional derived gauges when the service has Flyway and/or JDBC outbox tables.
 * Uses reflection so catalog/BFF builds without Flyway/JDBC on the classpath still compile.
 */
final class DerivedMetrics {
    private DerivedMetrics() {
    }

    static void register(ApplicationContext context, MeterRegistry meterRegistry, String serviceName) {
        registerFlywayMetrics(context, meterRegistry, serviceName);
        registerOutboxMetrics(context, meterRegistry, serviceName);
    }

    private static void registerFlywayMetrics(
            ApplicationContext context, MeterRegistry meterRegistry, String serviceName) {
        try {
            Class<?> flywayClass = Class.forName("org.flywaydb.core.Flyway");
            String[] beanNames = context.getBeanNamesForType(flywayClass);
            if (beanNames.length == 0) {
                return;
            }
            Object flyway = context.getBean(beanNames[0]);
            Method infoMethod = flywayClass.getMethod("info");
            Gauge.builder("ecommerce.flyway.migrations.applied",
                            () -> flywayCount(infoMethod, flyway, "applied"))
                    .description("Applied Flyway migrations")
                    .tag("service", serviceName)
                    .register(meterRegistry);
            Gauge.builder("ecommerce.flyway.migrations.pending",
                            () -> flywayCount(infoMethod, flyway, "pending"))
                    .description("Pending Flyway migrations")
                    .tag("service", serviceName)
                    .register(meterRegistry);
        } catch (ReflectiveOperationException | LinkageError | RuntimeException ignored) {
            // Service has no Flyway bean or migration info is unavailable; no gauges registered.
        }
    }

    private static double flywayCount(Method infoMethod, Object flyway, String methodName) {
        try {
            Object info = infoMethod.invoke(flyway);
            Object migrations = info.getClass().getMethod(methodName).invoke(info);
            return migrations == null ? 0 : Array.getLength(migrations);
        } catch (ReflectiveOperationException | RuntimeException unavailable) {
            return 0;
        }
    }

    private static void registerOutboxMetrics(
            ApplicationContext context, MeterRegistry meterRegistry, String serviceName) {
        try {
            Class<?> jdbcClass = Class.forName("org.springframework.jdbc.core.JdbcTemplate");
            String[] beanNames = context.getBeanNamesForType(jdbcClass);
            if (beanNames.length == 0) {
                return;
            }
            Object jdbcTemplate = context.getBean(beanNames[0]);
            Method queryMethod = jdbcClass.getMethod("queryForObject", String.class, Class.class);
            Gauge.builder("ecommerce.outbox.pending.events",
                            () -> outboxNumber(queryMethod, jdbcTemplate,
                                    "SELECT COUNT(*) FROM outbox WHERE published_at IS NULL", Long.class))
                    .description("Unpublished outbox rows")
                    .tag("service", serviceName)
                    .register(meterRegistry);
            Gauge.builder("ecommerce.outbox.lag.seconds",
                            () -> outboxNumber(queryMethod, jdbcTemplate,
                                    "SELECT COALESCE(MAX(EXTRACT(EPOCH FROM (now() - created_at))), 0)::float8 "
                                            + "FROM outbox WHERE published_at IS NULL", Double.class))
                    .description("Age in seconds of the oldest unpublished outbox row")
                    .tag("service", serviceName)
                    .register(meterRegistry);
        } catch (ReflectiveOperationException | LinkageError | RuntimeException ignored) {
            // Service has no JDBC/JdbcTemplate or no outbox table (catalog/audit/analytics/bff).
        }
    }

    private static double outboxNumber(
            Method queryMethod, Object jdbcTemplate, String sql, Class<?> resultType) {
        try {
            Object value = queryMethod.invoke(jdbcTemplate, sql, resultType);
            return value instanceof Number number ? number.doubleValue() : 0;
        } catch (ReflectiveOperationException | RuntimeException unavailable) {
            return 0;
        }
    }
}
