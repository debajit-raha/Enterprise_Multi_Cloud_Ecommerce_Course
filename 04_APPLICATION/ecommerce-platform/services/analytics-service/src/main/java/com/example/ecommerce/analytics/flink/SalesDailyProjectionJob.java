package com.example.ecommerce.analytics.flink;

import com.example.ecommerce.analytics.config.FlinkProjectionProperties;
import org.apache.flink.streaming.api.datastream.DataStream;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;
import org.apache.flink.streaming.api.windowing.assigners.TumblingEventTimeWindows;

import java.time.Duration;
import java.util.List;

public final class SalesDailyProjectionJob {
    public static final String JOB_NAME = "sales-daily-v1";

    private SalesDailyProjectionJob() {
    }

    public static void attach(
            StreamExecutionEnvironment env,
            FlinkProjectionProperties props,
            String jdbcUrl,
            String jdbcUsername,
            String jdbcPassword) {
        FlinkProjectionJobSupport.configureStreaming(env, props);
        DataStream<ProjectionEvent> events = FlinkProjectionJobSupport.eventStream(
                env, props, JOB_NAME, List.of(props.getOrdersTopic()));
        events
                .filter(event -> "ORDER_PLACED".equals(event.eventKind))
                .name(JOB_NAME + "-filter")
                .uid(JOB_NAME + "-filter")
                .keyBy(event -> event.currency)
                .window(TumblingEventTimeWindows.of(Duration.ofDays(1)))
                .process(new SalesDailyWindowFunction())
                .name(JOB_NAME + "-window")
                .uid(JOB_NAME + "-window")
                .sinkTo(JdbcReadModelSink.salesDaily(jdbcUrl, jdbcUsername, jdbcPassword))
                .name(JOB_NAME + "-jdbc-upsert")
                .uid(JOB_NAME + "-jdbc-upsert");
    }
}
