package com.example.ecommerce.analytics.api;

import com.example.ecommerce.analytics.domain.OrderRateBucket;

import java.time.Instant;
import java.util.List;

public record OrderRateResponse(
        Instant from,
        Instant to,
        long totalOrderCount,
        List<Bucket> buckets) {

    public static OrderRateResponse from(Instant from, Instant to, List<OrderRateBucket> rows) {
        long total = rows.stream().mapToLong(OrderRateBucket::orderCount).sum();
        return new OrderRateResponse(
                from, to, total,
                rows.stream().map(bucket -> new Bucket(bucket.minute(), bucket.orderCount())).toList());
    }

    public record Bucket(Instant minute, long orderCount) {
    }
}
