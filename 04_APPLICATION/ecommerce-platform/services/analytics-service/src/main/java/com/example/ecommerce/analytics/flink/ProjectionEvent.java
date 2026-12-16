package com.example.ecommerce.analytics.flink;

/**
 * Flink POJO carrying the minimal fields needed by analytics projection jobs.
 * Keeping a flat POJO avoids Kryo serialization of arbitrary JSON trees inside
 * window state.
 */
public class ProjectionEvent {
    public String eventKind;
    public long occurredAtMillis;
    public String currency;
    public long amountMinor;
    public String source;
    public String reasonCode;

    public ProjectionEvent() {
    }

    public ProjectionEvent(
            String eventKind,
            long occurredAtMillis,
            String currency,
            long amountMinor,
            String source,
            String reasonCode) {
        this.eventKind = eventKind;
        this.occurredAtMillis = occurredAtMillis;
        this.currency = currency;
        this.amountMinor = amountMinor;
        this.source = source;
        this.reasonCode = reasonCode;
    }
}
