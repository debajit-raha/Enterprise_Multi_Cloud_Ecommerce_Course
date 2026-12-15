package com.example.ecommerce.analytics.api;

import com.example.ecommerce.analytics.domain.SalesDaily;

import java.time.Instant;
import java.time.LocalDate;
import java.util.List;

public record SalesSummaryResponse(
        LocalDate from,
        LocalDate to,
        String currency,
        long totalOrderCount,
        long totalGrossMinor,
        List<DaySales> days) {

    public static SalesSummaryResponse from(
            LocalDate from, LocalDate to, String currency, List<SalesDaily> rows) {
        long totalOrders = rows.stream().mapToLong(SalesDaily::orderCount).sum();
        long totalGross = rows.stream().mapToLong(SalesDaily::grossMinor).sum();
        return new SalesSummaryResponse(
                from, to, currency, totalOrders, totalGross,
                rows.stream().map(DaySales::from).toList());
    }

    public record DaySales(LocalDate day, String currency, long orderCount, long grossMinor, Instant updatedAt) {
        static DaySales from(SalesDaily row) {
            return new DaySales(row.day(), row.currency(), row.orderCount(), row.grossMinor(), row.updatedAt());
        }
    }
}
