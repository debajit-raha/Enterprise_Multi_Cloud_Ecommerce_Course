package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.OrderPage;

import java.util.List;

public record OrderPageResponse(List<OrderResponse> orders, String nextCursor) {
    public static OrderPageResponse from(OrderPage page) {
        return new OrderPageResponse(
                page.orders().stream().map(OrderResponse::from).toList(),
                page.nextCursor());
    }
}
