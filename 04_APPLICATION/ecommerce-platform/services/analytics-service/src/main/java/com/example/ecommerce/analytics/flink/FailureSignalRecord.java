package com.example.ecommerce.analytics.flink;

public class FailureSignalRecord {
    public String day;
    public String source;
    public String reasonCode;
    public long failureCount;

    public FailureSignalRecord() {
    }

    public FailureSignalRecord(String day, String source, String reasonCode, long failureCount) {
        this.day = day;
        this.source = source;
        this.reasonCode = reasonCode;
        this.failureCount = failureCount;
    }
}
