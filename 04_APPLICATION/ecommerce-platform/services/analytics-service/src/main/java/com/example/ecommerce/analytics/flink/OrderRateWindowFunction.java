package com.example.ecommerce.analytics.flink;

import org.apache.flink.streaming.api.functions.windowing.ProcessWindowFunction;
import org.apache.flink.streaming.api.windowing.windows.TimeWindow;
import org.apache.flink.util.Collector;

import java.time.Instant;

public class OrderRateWindowFunction
        extends ProcessWindowFunction<ProjectionEvent, OrderRateRecord, String, TimeWindow> {
    private static final long serialVersionUID = 1L;

    @Override
    public void process(
            String key,
            Context context,
            Iterable<ProjectionEvent> elements,
            Collector<OrderRateRecord> out) {
        long count = 0L;
        for (ProjectionEvent event : elements) {
            if (event != null) {
                count++;
            }
        }
        String minute = Instant.ofEpochMilli(context.window().getStart()).toString();
        out.collect(new OrderRateRecord(minute, count));
    }
}
