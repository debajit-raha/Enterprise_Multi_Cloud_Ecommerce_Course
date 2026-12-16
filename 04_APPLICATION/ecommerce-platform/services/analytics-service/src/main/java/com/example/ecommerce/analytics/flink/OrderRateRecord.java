package com.example.ecommerce.analytics.flink;

public class OrderRateRecord {
    public String minute;
    public long orderCount;

    public OrderRateRecord() {
    }

    public OrderRateRecord(String minute, long orderCount) {
        this.minute = minute;
        this.orderCount = orderCount;
    }
}
