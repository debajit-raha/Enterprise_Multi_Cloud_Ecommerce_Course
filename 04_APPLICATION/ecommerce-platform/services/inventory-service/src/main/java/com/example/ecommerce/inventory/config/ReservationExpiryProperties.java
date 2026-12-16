package com.example.ecommerce.inventory.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.inventory.expiry")
public class ReservationExpiryProperties {
    // Background expiry is enabled by default; scheduler isolation exists for deterministic tests.
    private boolean schedulingEnabled = true;
    private long pollIntervalMs = 5000L;
    private long initialDelayMs = 5000L;
    // Caps rows per cycle; each row is released in its own transaction to avoid long locks.
    private int batchSize = 50;
    private String reason = "RESERVATION_EXPIRED";

    public boolean isSchedulingEnabled() { return schedulingEnabled; }
    public void setSchedulingEnabled(boolean schedulingEnabled) { this.schedulingEnabled = schedulingEnabled; }
    public long getPollIntervalMs() { return pollIntervalMs; }
    public void setPollIntervalMs(long pollIntervalMs) { this.pollIntervalMs = pollIntervalMs; }
    public long getInitialDelayMs() { return initialDelayMs; }
    public void setInitialDelayMs(long initialDelayMs) { this.initialDelayMs = initialDelayMs; }
    public int getBatchSize() { return batchSize; }
    public void setBatchSize(int batchSize) { this.batchSize = batchSize; }
    public String getReason() { return reason; }
    public void setReason(String reason) { this.reason = reason; }
}
