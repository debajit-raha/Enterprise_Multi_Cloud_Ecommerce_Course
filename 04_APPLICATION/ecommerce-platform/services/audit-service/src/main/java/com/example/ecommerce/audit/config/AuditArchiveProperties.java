package com.example.ecommerce.audit.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;

@ConfigurationProperties(prefix = "ecommerce.audit.archive")
public class AuditArchiveProperties {
    private boolean enabled = true;
    private boolean schedulingEnabled = true;
    private long pollIntervalMs = 3600000L;
    private long initialDelayMs = 60000L;
    private int monthsAhead = 2;
    // Default 365 days retention; local tests/config can lower cutoff explicitly.
    private Duration retention = Duration.ofDays(365);
    private boolean dropAfterArchive = false;
    private String endpoint = "http://127.0.0.1:19000";
    private String region = "us-east-1";
    private String accessKey = "minioadmin";
    private String secretKey = "minioadmin";
    private String bucket = "audit-archive";
    private boolean autoCreateBucket = false;

    public boolean isEnabled() { return enabled; }
    public void setEnabled(boolean enabled) { this.enabled = enabled; }
    public boolean isSchedulingEnabled() { return schedulingEnabled; }
    public void setSchedulingEnabled(boolean schedulingEnabled) { this.schedulingEnabled = schedulingEnabled; }
    public long getPollIntervalMs() { return pollIntervalMs; }
    public void setPollIntervalMs(long pollIntervalMs) { this.pollIntervalMs = pollIntervalMs; }
    public long getInitialDelayMs() { return initialDelayMs; }
    public void setInitialDelayMs(long initialDelayMs) { this.initialDelayMs = initialDelayMs; }
    public int getMonthsAhead() { return monthsAhead; }
    public void setMonthsAhead(int monthsAhead) { this.monthsAhead = monthsAhead; }
    public Duration getRetention() { return retention; }
    public void setRetention(Duration retention) { this.retention = retention; }
    public boolean isDropAfterArchive() { return dropAfterArchive; }
    public void setDropAfterArchive(boolean dropAfterArchive) { this.dropAfterArchive = dropAfterArchive; }
    public String getEndpoint() { return endpoint; }
    public void setEndpoint(String endpoint) { this.endpoint = endpoint; }
    public String getRegion() { return region; }
    public void setRegion(String region) { this.region = region; }
    public String getAccessKey() { return accessKey; }
    public void setAccessKey(String accessKey) { this.accessKey = accessKey; }
    public String getSecretKey() { return secretKey; }
    public void setSecretKey(String secretKey) { this.secretKey = secretKey; }
    public String getBucket() { return bucket; }
    public void setBucket(String bucket) { this.bucket = bucket; }
    public boolean isAutoCreateBucket() { return autoCreateBucket; }
    public void setAutoCreateBucket(boolean autoCreateBucket) { this.autoCreateBucket = autoCreateBucket; }
}
