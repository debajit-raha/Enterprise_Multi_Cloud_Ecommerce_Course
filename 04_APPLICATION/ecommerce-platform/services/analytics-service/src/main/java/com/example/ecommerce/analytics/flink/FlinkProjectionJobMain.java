package com.example.ecommerce.analytics.flink;

import com.example.ecommerce.analytics.config.FlinkProjectionProperties;
import org.apache.flink.configuration.Configuration;
import org.apache.flink.configuration.CheckpointingOptions;
import org.apache.flink.configuration.ExternalizedCheckpointRetention;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;

/**
 * Cluster entry point for submitting one projection job via Flink CLI, for
 * example: flink run -c com.example.ecommerce.analytics.flink.FlinkProjectionJobMain
 * analytics-service.jar sales-daily-v1
 * Environment variables: DB_URL, DB_USERNAME, DB_PASSWORD,
 * KAFKA_BOOTSTRAP_SERVERS, CHECKPOINT_DIRECTORY, SAVEPOINT_DIRECTORY.
 */
public final class FlinkProjectionJobMain {
    private static StreamExecutionEnvironment runningEnvironment;

    private FlinkProjectionJobMain() {
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            throw new IllegalArgumentException(
                    "Usage: FlinkProjectionJobMain <sales-daily-v1|order-rate-v1|failure-signals-v1>");
        }
        String jobName = args[0];
        if (!SalesDailyProjectionJob.JOB_NAME.equals(jobName)
                && !OrderRateProjectionJob.JOB_NAME.equals(jobName)
                && !FailureSignalsProjectionJob.JOB_NAME.equals(jobName)) {
            throw new IllegalArgumentException("Unknown Flink projection job: " + jobName);
        }
        FlinkProjectionProperties props = new FlinkProjectionProperties();
        props.setBootstrapServers(env("KAFKA_BOOTSTRAP_SERVERS", props.getBootstrapServers()));
        props.setOrdersTopic(env("ORDERS_TOPIC", props.getOrdersTopic()));
        props.setPaymentsTopic(env("PAYMENTS_TOPIC", props.getPaymentsTopic()));
        props.setInvoicesTopic(env("INVOICES_TOPIC", props.getInvoicesTopic()));
        props.setGroupPrefix(env("FLINK_GROUP_PREFIX", props.getGroupPrefix()));
        props.setParallelism(Integer.parseInt(env("FLINK_PARALLELISM", "1")));
        props.setStartingOffsets(env("FLINK_STARTING_OFFSETS", props.getStartingOffsets()));

        Configuration configuration = new Configuration();
        configuration.set(CheckpointingOptions.CHECKPOINT_STORAGE, "filesystem");
        configuration.set(CheckpointingOptions.CHECKPOINTS_DIRECTORY,
                env("CHECKPOINT_DIRECTORY", "file:///tmp/ecommerce-flink-checkpoints"));
        configuration.set(CheckpointingOptions.SAVEPOINT_DIRECTORY,
                env("SAVEPOINT_DIRECTORY", "file:///tmp/ecommerce-flink-savepoints"));
        configuration.set(CheckpointingOptions.EXTERNALIZED_CHECKPOINT_RETENTION,
                ExternalizedCheckpointRetention.RETAIN_ON_CANCELLATION);

        String jdbcUrl = env("DB_URL", "jdbc:postgresql://localhost:5432/analytics");
        String jdbcUser = env("DB_USERNAME", "analytics");
        String jdbcPassword = env("DB_PASSWORD", "analytics");
        runningEnvironment = StreamExecutionEnvironment.getExecutionEnvironment(configuration);
        if (SalesDailyProjectionJob.JOB_NAME.equals(jobName)) {
            SalesDailyProjectionJob.attach(runningEnvironment, props, jdbcUrl, jdbcUser, jdbcPassword);
        } else if (OrderRateProjectionJob.JOB_NAME.equals(jobName)) {
            OrderRateProjectionJob.attach(runningEnvironment, props, jdbcUrl, jdbcUser, jdbcPassword);
        } else {
            FailureSignalsProjectionJob.attach(runningEnvironment, props, jdbcUrl, jdbcUser, jdbcPassword);
        }
        runningEnvironment.execute(jobName);
    }

    private static String env(String name, String defaultValue) {
        String value = System.getenv(name);
        return value == null || value.isBlank() ? defaultValue : value;
    }
}
