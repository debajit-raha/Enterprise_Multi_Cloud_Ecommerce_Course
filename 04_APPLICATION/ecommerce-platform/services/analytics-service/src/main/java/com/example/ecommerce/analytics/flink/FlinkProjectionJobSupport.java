package com.example.ecommerce.analytics.flink;

import com.example.ecommerce.analytics.config.FlinkProjectionProperties;
import org.apache.flink.api.common.eventtime.WatermarkStrategy;
import org.apache.flink.api.common.serialization.SimpleStringSchema;
import org.apache.flink.api.common.typeinfo.TypeInformation;
import org.apache.flink.configuration.ExternalizedCheckpointRetention;
import org.apache.flink.connector.kafka.source.KafkaSource;
import org.apache.flink.connector.kafka.source.enumerator.initializer.OffsetsInitializer;
import org.apache.flink.core.execution.CheckpointingMode;
import org.apache.flink.streaming.api.datastream.DataStream;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;

import java.time.Duration;
import java.util.List;

final class FlinkProjectionJobSupport {
    private FlinkProjectionJobSupport() {
    }

    static void configureStreaming(StreamExecutionEnvironment env, FlinkProjectionProperties props) {
        env.getConfig().setParallelism(props.getParallelism());
        env.getCheckpointConfig().setCheckpointingConsistencyMode(CheckpointingMode.EXACTLY_ONCE);
        env.getCheckpointConfig().setCheckpointInterval(props.getCheckpointIntervalMs());
        env.getCheckpointConfig().setCheckpointTimeout(props.getCheckpointTimeoutMs());
        env.getCheckpointConfig().setMinPauseBetweenCheckpoints(100L);
        env.getCheckpointConfig().setMaxConcurrentCheckpoints(1);
        env.getCheckpointConfig().setTolerableCheckpointFailureNumber(3);
        env.getCheckpointConfig().setExternalizedCheckpointRetention(
                ExternalizedCheckpointRetention.RETAIN_ON_CANCELLATION);
    }

    private static OffsetsInitializer offsetsInitializer(String mode) {
        return switch (mode == null ? "committed" : mode.trim().toLowerCase(java.util.Locale.ROOT)) {
            case "earliest" -> OffsetsInitializer.earliest();
            case "latest" -> OffsetsInitializer.latest();
            case "committed" -> OffsetsInitializer.committedOffsets();
            default -> throw new IllegalArgumentException(
                    "Unsupported Flink starting-offsets mode: " + mode);
        };
    }

    static DataStream<ProjectionEvent> eventStream(
            StreamExecutionEnvironment env,
            FlinkProjectionProperties props,
            String jobName,
            List<String> topics) {
        KafkaSource<String> source = KafkaSource.<String>builder()
                .setBootstrapServers(props.getBootstrapServers())
                .setTopics(topics)
                .setGroupId(props.getGroupPrefix() + "-" + jobName)
                .setStartingOffsets(offsetsInitializer(props.getStartingOffsets()))
                .setValueOnlyDeserializer(new SimpleStringSchema())
                .build();
        DataStream<ProjectionEvent> events = env
                .fromSource(source, WatermarkStrategy.noWatermarks(),
                        jobName + "-source", TypeInformation.of(String.class))
                .flatMap(new ProjectionEventParser())
                .name(jobName + "-parse")
                .uid(jobName + "-parse");
        return events.assignTimestampsAndWatermarks(
                WatermarkStrategy.<ProjectionEvent>forBoundedOutOfOrderness(
                                Duration.ofSeconds(props.getOutOfOrderSeconds()))
                        .withTimestampAssigner((event, previous) -> event.occurredAtMillis)
                        .withIdleness(Duration.ofSeconds(props.getIdleSeconds())));
    }
}
