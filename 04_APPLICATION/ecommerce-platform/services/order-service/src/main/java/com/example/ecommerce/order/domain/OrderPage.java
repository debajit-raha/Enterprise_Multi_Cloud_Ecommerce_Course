package com.example.ecommerce.order.domain;

import java.util.List;

public record OrderPage(List<Order> orders, String nextCursor) {
}
