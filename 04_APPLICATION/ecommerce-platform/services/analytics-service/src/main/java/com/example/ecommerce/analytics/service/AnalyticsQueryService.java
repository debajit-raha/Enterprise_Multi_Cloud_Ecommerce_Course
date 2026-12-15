package com.example.ecommerce.analytics.service;

import com.example.ecommerce.analytics.api.FailuresResponse;
import com.example.ecommerce.analytics.api.OrderRateResponse;
import com.example.ecommerce.analytics.api.SalesSummaryResponse;
import com.example.ecommerce.analytics.domain.FailureSignal;
import com.example.ecommerce.analytics.domain.OrderRateBucket;
import com.example.ecommerce.analytics.domain.SalesDaily;
import com.example.ecommerce.analytics.repository.AnalyticsRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Pattern;

@Service
public class AnalyticsQueryService {
    private static final Pattern CURRENCY_PATTERN = Pattern.compile("^[A-Z]{3}$");
    private static final Set<String> FAILURE_SOURCES = Set.of("PAYMENT", "INVOICE", "INVENTORY");
    private static final int MAX_DAYS = 366;
    private static final Duration MAX_ORDER_RATE_RANGE = Duration.ofDays(7);

    private final AnalyticsRepository repository;

    public AnalyticsQueryService(AnalyticsRepository repository) {
        this.repository = repository;
    }

    @Transactional(readOnly = true)
    public SalesSummaryResponse salesSummary(String fromRaw, String toRaw, String currencyRaw) {
        LocalDate from = parseDate(fromRaw, "from");
        LocalDate to = parseDate(toRaw, "to");
        validateDateRange(from, to);
        String currency = requireNonBlank(currencyRaw, "currency");
        if (!CURRENCY_PATTERN.matcher(currency).matches()) {
            throw new IllegalArgumentException("currency must be a 3-letter ISO-4217 code");
        }
        List<SalesDaily> rows = repository.findSales(from, to, currency);
        return SalesSummaryResponse.from(from, to, currency, rows);
    }

    @Transactional(readOnly = true)
    public OrderRateResponse orderRate(String fromRaw, String toRaw) {
        Instant from = parseInstant(fromRaw, "from");
        Instant to = parseInstant(toRaw, "to");
        if (from.isAfter(to)) {
            throw new IllegalArgumentException("from must not be after to");
        }
        if (Duration.between(from, to).compareTo(MAX_ORDER_RATE_RANGE) > 0) {
            throw new IllegalArgumentException("order-rate range must not exceed 7 days");
        }
        List<OrderRateBucket> rows = repository.findOrderRate(from, to);
        return OrderRateResponse.from(from, to, rows);
    }

    @Transactional(readOnly = true)
    public FailuresResponse failures(String fromRaw, String toRaw, String sourceRaw) {
        LocalDate from = parseDate(fromRaw, "from");
        LocalDate to = parseDate(toRaw, "to");
        validateDateRange(from, to);
        String source = null;
        if (StringUtils.hasText(sourceRaw)) {
            source = sourceRaw.trim().toUpperCase(Locale.ROOT);
            if (!FAILURE_SOURCES.contains(source)) {
                throw new IllegalArgumentException("source must be one of PAYMENT, INVOICE, INVENTORY");
            }
        }
        List<FailureSignal> rows = repository.findFailures(from, to, source);
        return FailuresResponse.from(from, to, source, rows);
    }

    private static void validateDateRange(LocalDate from, LocalDate to) {
        if (from.isAfter(to)) {
            throw new IllegalArgumentException("from must not be after to");
        }
        if (Duration.between(from.atStartOfDay(), to.plusDays(1).atStartOfDay()).toDays() > MAX_DAYS) {
            throw new IllegalArgumentException("date range must not exceed " + MAX_DAYS + " days");
        }
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static LocalDate parseDate(String value, String name) {
        String trimmed = requireNonBlank(value, name);
        try {
            return LocalDate.parse(trimmed);
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException(name + " must be an ISO date (YYYY-MM-DD)", ex);
        }
    }

    private static Instant parseInstant(String value, String name) {
        String trimmed = requireNonBlank(value, name);
        try {
            return Instant.parse(trimmed);
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException(name + " must be an ISO-8601 instant", ex);
        }
    }
}
