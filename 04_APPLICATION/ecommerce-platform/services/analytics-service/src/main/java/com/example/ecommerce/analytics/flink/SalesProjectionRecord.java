package com.example.ecommerce.analytics.flink;

public class SalesProjectionRecord {
    public String day;
    public String currency;
    public long orderCount;
    public long grossMinor;

    public SalesProjectionRecord() {
    }

    public SalesProjectionRecord(String day, String currency, long orderCount, long grossMinor) {
        this.day = day;
        this.currency = currency;
        this.orderCount = orderCount;
        this.grossMinor = grossMinor;
    }
}
