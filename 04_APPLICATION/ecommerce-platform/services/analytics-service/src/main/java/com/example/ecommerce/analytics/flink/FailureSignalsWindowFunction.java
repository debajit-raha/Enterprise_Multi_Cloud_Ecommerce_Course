package com.example.ecommerce.analytics.flink;

import org.apache.flink.streaming.api.functions.windowing.ProcessWindowFunction;
import org.apache.flink.streaming.api.windowing.windows.TimeWindow;
import org.apache.flink.util.Collector;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;

public class FailureSignalsWindowFunction
        extends ProcessWindowFunction<ProjectionEvent, FailureSignalRecord, String, TimeWindow> {
    private static final long serialVersionUID = 1L;

    @Override
    public void process(
            String key,
            Context context,
            Iterable<ProjectionEvent> elements,
            Collector<FailureSignalRecord> out) {
        long count = 0L;
        String source = null;
        String reasonCode = null;
        for (ProjectionEvent event : elements) {
            count++;
            source = event.source;
            reasonCode = event.reasonCode;
        }
        if (source == null || reasonCode == null) {
            return;
        }
        LocalDate day = LocalDate.ofInstant(
                Instant.ofEpochMilli(context.window().getStart()), ZoneOffset.UTC);
        out.collect(new FailureSignalRecord(day.toString(), source, reasonCode, count));
    }
}
