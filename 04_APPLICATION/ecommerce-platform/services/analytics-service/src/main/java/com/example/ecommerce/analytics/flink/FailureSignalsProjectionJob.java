package com.example.ecommerce.analytics.flink;

import com.example.ecommerce.analytics.config.FlinkProjectionProperties;
import org.apache.flink.streaming.api.datastream.DataStream;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;
import org.apache.flink.streaming.api.windowing.assigners.TumblingEventTimeWindows;

import java.time.Duration;
import java.util.List;

public final class FailureSignalsProjectionJob {
    public static final String JOB_NAME = "failure-signals-v1";

    private FailureSignalsProjectionJob() {
    }

    public static void attach(
            StreamExecutionEnvironment env,
            FlinkProjectionProperties props,
            String jdbcUrl,
            String jdbcUsername,
            String jdbcPassword) {
        FlinkProjectionJobSupport.configureStreaming(env, props);
        DataStream<ProjectionEvent> events = FlinkProjectionJobSupport.eventStream(
                env, props, JOB_NAME,
                List.of(props.getOrdersTopic(), props.getPaymentsTopic(), props.getInvoicesTopic()));
        events
                .filter(event -> "FAILURE".equals(event.eventKind))
                .name(JOB_NAME + "-filter")
                .uid(JOB_NAME + "-filter")
                .keyBy(event -> event.source + ":" + event.reasonCode)
                .window(TumblingEventTimeWindows.of(Duration.ofDays(1)))
                .process(new FailureSignalsWindowFunction())
                .name(JOB_NAME + "-window")
                .uid(JOB_NAME + "-window")
                .sinkTo(JdbcReadModelSink.failureSignals(jdbcUrl, jdbcUsername, jdbcPassword))
                .name(JOB_NAME + "-jdbc-upsert")
                .uid(JOB_NAME + "-jdbc-upsert");
    }
}
