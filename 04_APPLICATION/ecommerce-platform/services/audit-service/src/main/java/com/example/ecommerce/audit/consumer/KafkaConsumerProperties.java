package com.example.ecommerce.audit.consumer;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.util.Arrays;
import java.util.List;

@ConfigurationProperties(prefix = "ecommerce.audit.consumer")
public class KafkaConsumerProperties {
    private String bootstrapServers = "127.0.0.1:19092";
    private String clientId = "audit-service-ingest";
    private String groupId = "audit-service-ingest";
    // Consumer subscribes only to the approved business topics for this service.
    private String topics = "ecom.catalog.v1,ecom.orders.v1,ecom.inventory.v1,ecom.payments.v1,ecom.invoices.v1,ecom.notifications.v1,ecom.analytics.v1";
    // Bounded poll cadence; each cycle commits offsets only after successful idempotent ingestion.
    private long pollIntervalMs = 1000L;
    private long initialDelayMs = 1000L;
    // Caps records per poll so a burst cannot exceed transaction/memory limits.
    private int maxPollRecords = 50;
    // Poison records are routed here instead of blocking the partition forever.
    private String dlqTopic = "ecom.audit.dlq.v1";
    private long sendTimeoutMs = 10000L;

    public List<String> topicList() {
        return Arrays.stream(topics.split(","))
                .map(String::trim)
                .filter(topic -> !topic.isEmpty())
                .toList();
    }

    public String getBootstrapServers() { return bootstrapServers; }
    public void setBootstrapServers(String bootstrapServers) { this.bootstrapServers = bootstrapServers; }
    public String getClientId() { return clientId; }
    public void setClientId(String clientId) { this.clientId = clientId; }
    public String getGroupId() { return groupId; }
    public void setGroupId(String groupId) { this.groupId = groupId; }
    public String getTopics() { return topics; }
    public void setTopics(String topics) { this.topics = topics; }
    public long getPollIntervalMs() { return pollIntervalMs; }
    public void setPollIntervalMs(long pollIntervalMs) { this.pollIntervalMs = pollIntervalMs; }
    public long getInitialDelayMs() { return initialDelayMs; }
    public void setInitialDelayMs(long initialDelayMs) { this.initialDelayMs = initialDelayMs; }
    public int getMaxPollRecords() { return maxPollRecords; }
    public void setMaxPollRecords(int maxPollRecords) { this.maxPollRecords = maxPollRecords; }
    public String getDlqTopic() { return dlqTopic; }
    public void setDlqTopic(String dlqTopic) { this.dlqTopic = dlqTopic; }
    public long getSendTimeoutMs() { return sendTimeoutMs; }
    public void setSendTimeoutMs(long sendTimeoutMs) { this.sendTimeoutMs = sendTimeoutMs; }
}
