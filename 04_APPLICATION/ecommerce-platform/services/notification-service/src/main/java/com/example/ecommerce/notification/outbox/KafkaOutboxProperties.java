package com.example.ecommerce.notification.outbox;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.outbox.kafka")
public class KafkaOutboxProperties {
    // Local Kafka bootstrap by default; production overrides via KAFKA_BOOTSTRAP_SERVERS with TLS/SASL.
    private String bootstrapServers = "127.0.0.1:19092";
    private String clientId = "notification-service-outbox-relay";
    // Scheduled poll delay; small enough for low latency, large enough not to hammer the outbox table.
    private long pollIntervalMs = 2000L;
    private long initialDelayMs = 2000L;
    // After maxAttempts a row remains unpublished with attempts >= maxAttempts: operator-visible DLQ state.
    private int maxAttempts = 10;
    // Caps rows per relay cycle to bound transaction/lock duration and memory.
    private int batchSize = 50;
    // Bounds blocking Kafka send so a broker outage cannot stall the scheduler forever.
    private long sendTimeoutMs = 10000L;

    public String getBootstrapServers() {
        return bootstrapServers;
    }

    public void setBootstrapServers(String bootstrapServers) {
        this.bootstrapServers = bootstrapServers;
    }

    public String getClientId() {
        return clientId;
    }

    public void setClientId(String clientId) {
        this.clientId = clientId;
    }

    public long getPollIntervalMs() {
        return pollIntervalMs;
    }

    public void setPollIntervalMs(long pollIntervalMs) {
        this.pollIntervalMs = pollIntervalMs;
    }

    public long getInitialDelayMs() {
        return initialDelayMs;
    }

    public void setInitialDelayMs(long initialDelayMs) {
        this.initialDelayMs = initialDelayMs;
    }

    public int getMaxAttempts() {
        return maxAttempts;
    }

    public void setMaxAttempts(int maxAttempts) {
        this.maxAttempts = maxAttempts;
    }

    public int getBatchSize() {
        return batchSize;
    }

    public void setBatchSize(int batchSize) {
        this.batchSize = batchSize;
    }

    public long getSendTimeoutMs() {
        return sendTimeoutMs;
    }

    public void setSendTimeoutMs(long sendTimeoutMs) {
        this.sendTimeoutMs = sendTimeoutMs;
    }
}
