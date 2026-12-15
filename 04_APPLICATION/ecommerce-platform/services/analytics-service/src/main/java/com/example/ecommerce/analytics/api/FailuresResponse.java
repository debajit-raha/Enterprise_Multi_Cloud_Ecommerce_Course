package com.example.ecommerce.analytics.api;

import com.example.ecommerce.analytics.domain.FailureSignal;

import java.time.LocalDate;
import java.util.List;

public record FailuresResponse(
        LocalDate from,
        LocalDate to,
        String source,
        long totalFailures,
        List<Signal> signals) {

    public static FailuresResponse from(
            LocalDate from, LocalDate to, String source, List<FailureSignal> rows) {
        long total = rows.stream().mapToLong(FailureSignal::failureCount).sum();
        return new FailuresResponse(
                from, to, source, total,
                rows.stream().map(Signal::from).toList());
    }

    public record Signal(LocalDate day, String source, String reasonCode, long failureCount) {
        static Signal from(FailureSignal row) {
            return new Signal(row.day(), row.source(), row.reasonCode(), row.failureCount());
        }
    }
}
