package com.example.ecommerce.analytics.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.analytics.flink")
public class FlinkProjectionProperties {
    private String bootstrapServers = "127.0.0.1:19092";
    private String ordersTopic = "ecom.orders.v1";
    private String paymentsTopic = "ecom.payments.v1";
    private String invoicesTopic = "ecom.invoices.v1";
    private String groupPrefix = "analytics-projection";
    private long checkpointIntervalMs = 30000L;
    private long checkpointTimeoutMs = 120000L;
    private long outOfOrderSeconds = 5L;
    private long idleSeconds = 30L;
    private int parallelism = 1;
    private String startingOffsets = "committed";

    public String getBootstrapServers() { return bootstrapServers; }
    public void setBootstrapServers(String bootstrapServers) { this.bootstrapServers = bootstrapServers; }
    public String getOrdersTopic() { return ordersTopic; }
    public void setOrdersTopic(String ordersTopic) { this.ordersTopic = ordersTopic; }
    public String getPaymentsTopic() { return paymentsTopic; }
    public void setPaymentsTopic(String paymentsTopic) { this.paymentsTopic = paymentsTopic; }
    public String getInvoicesTopic() { return invoicesTopic; }
    public void setInvoicesTopic(String invoicesTopic) { this.invoicesTopic = invoicesTopic; }
    public String getGroupPrefix() { return groupPrefix; }
    public void setGroupPrefix(String groupPrefix) { this.groupPrefix = groupPrefix; }
    public long getCheckpointIntervalMs() { return checkpointIntervalMs; }
    public void setCheckpointIntervalMs(long checkpointIntervalMs) { this.checkpointIntervalMs = checkpointIntervalMs; }
    public long getCheckpointTimeoutMs() { return checkpointTimeoutMs; }
    public void setCheckpointTimeoutMs(long checkpointTimeoutMs) { this.checkpointTimeoutMs = checkpointTimeoutMs; }
    public long getOutOfOrderSeconds() { return outOfOrderSeconds; }
    public void setOutOfOrderSeconds(long outOfOrderSeconds) { this.outOfOrderSeconds = outOfOrderSeconds; }
    public long getIdleSeconds() { return idleSeconds; }
    public void setIdleSeconds(long idleSeconds) { this.idleSeconds = idleSeconds; }
    public int getParallelism() { return parallelism; }
    public void setParallelism(int parallelism) { this.parallelism = parallelism; }
    public String getStartingOffsets() { return startingOffsets; }
    public void setStartingOffsets(String startingOffsets) { this.startingOffsets = startingOffsets; }
}
