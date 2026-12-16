package com.example.ecommerce.inventory.repository;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.StockAdjustment;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.outbox.OutboxEvent;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface InventoryRepository {
    Optional<StockItem> findStockItem(String sku);

    Optional<StockItem> findStockItemForUpdate(String sku);

    void insertStockItem(StockItem item);

    void updateStockItem(StockItem updated, long expectedVersion);

    Optional<Reservation> findReservationByIdempotencyKey(String orderId, String idempotencyKey);

    Optional<Reservation> findReservationForUpdate(String reservationId);

    Optional<String> findNextExpiredHeldForUpdate(Instant now);

    void insertReservation(Reservation reservation, List<OutboxEvent> events);

    void updateReservation(Reservation reservation, List<OutboxEvent> events);

    Optional<StockAdjustment> findAdjustmentByIdempotencyKey(String idempotencyKey);

    void insertAdjustment(StockAdjustment adjustment, OutboxEvent event);
}
