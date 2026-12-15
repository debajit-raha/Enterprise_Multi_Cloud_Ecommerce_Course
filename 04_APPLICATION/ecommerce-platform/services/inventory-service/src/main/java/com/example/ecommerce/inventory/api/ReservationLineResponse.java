package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.ReservationLine;

public record ReservationLineResponse(String sku, int quantity) {
    public static ReservationLineResponse from(ReservationLine line) {
        return new ReservationLineResponse(line.sku(), line.quantity());
    }
}
