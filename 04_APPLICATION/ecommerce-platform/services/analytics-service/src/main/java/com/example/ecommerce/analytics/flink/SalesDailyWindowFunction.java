package com.example.ecommerce.analytics.flink;

import org.apache.flink.streaming.api.functions.windowing.ProcessWindowFunction;
import org.apache.flink.streaming.api.windowing.windows.TimeWindow;
import org.apache.flink.util.Collector;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;

public class SalesDailyWindowFunction
        extends ProcessWindowFunction<ProjectionEvent, SalesProjectionRecord, String, TimeWindow> {
    private static final long serialVersionUID = 1L;

    @Override
    public void process(
            String currency,
            Context context,
            Iterable<ProjectionEvent> elements,
            Collector<SalesProjectionRecord> out) {
        long count = 0L;
        long gross = 0L;
        for (ProjectionEvent event : elements) {
            count++;
            gross += event.amountMinor;
        }
        LocalDate day = LocalDate.ofInstant(
                Instant.ofEpochMilli(context.window().getStart()), ZoneOffset.UTC);
        out.collect(new SalesProjectionRecord(day.toString(), currency, count, gross));
    }
}
