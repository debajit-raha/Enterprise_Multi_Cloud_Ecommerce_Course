package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.OrderLine;

public record OrderLineResponse(String sku, int quantity, long unitPriceMinor, long lineTotalMinor) {
    public static OrderLineResponse from(OrderLine line) {
        return new OrderLineResponse(line.sku(), line.quantity(), line.unitPriceMinor(), line.lineTotalMinor());
    }
}
