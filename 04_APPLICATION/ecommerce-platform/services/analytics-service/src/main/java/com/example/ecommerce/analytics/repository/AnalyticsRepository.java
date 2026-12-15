package com.example.ecommerce.analytics.repository;

import com.example.ecommerce.analytics.domain.FailureSignal;
import com.example.ecommerce.analytics.domain.OrderRateBucket;
import com.example.ecommerce.analytics.domain.SalesDaily;

import java.time.Instant;
import java.time.LocalDate;
import java.util.List;

public interface AnalyticsRepository {
    List<SalesDaily> findSales(LocalDate from, LocalDate to, String currency);

    List<OrderRateBucket> findOrderRate(Instant from, Instant to);

    List<FailureSignal> findFailures(LocalDate from, LocalDate to, String source);
}
