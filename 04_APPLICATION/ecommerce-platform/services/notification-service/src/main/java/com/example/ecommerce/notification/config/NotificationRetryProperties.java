package com.example.ecommerce.notification.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.notifications.retry")
public class NotificationRetryProperties {
    private boolean enabled = true;
    private boolean schedulingEnabled = true;
    private long pollIntervalMs = 5000L;
    private long initialDelayMs = 5000L;
    private int batchSize = 20;
    private int maxAttempts = 3;
    private long backoffSeconds = 60L;

    public boolean isEnabled() { return enabled; }
    public void setEnabled(boolean enabled) { this.enabled = enabled; }
    public boolean isSchedulingEnabled() { return schedulingEnabled; }
    public void setSchedulingEnabled(boolean schedulingEnabled) { this.schedulingEnabled = schedulingEnabled; }
    public long getPollIntervalMs() { return pollIntervalMs; }
    public void setPollIntervalMs(long pollIntervalMs) { this.pollIntervalMs = pollIntervalMs; }
    public long getInitialDelayMs() { return initialDelayMs; }
    public void setInitialDelayMs(long initialDelayMs) { this.initialDelayMs = initialDelayMs; }
    public int getBatchSize() { return batchSize; }
    public void setBatchSize(int batchSize) { this.batchSize = batchSize; }
    public int getMaxAttempts() { return maxAttempts; }
    public void setMaxAttempts(int maxAttempts) { this.maxAttempts = maxAttempts; }
    public long getBackoffSeconds() { return backoffSeconds; }
    public void setBackoffSeconds(long backoffSeconds) { this.backoffSeconds = backoffSeconds; }
}
