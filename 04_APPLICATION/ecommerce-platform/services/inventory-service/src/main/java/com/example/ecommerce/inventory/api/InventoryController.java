package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.security.InventoryActor;
import com.example.ecommerce.inventory.service.InventoryService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/inventory")
public class InventoryController {
    private final InventoryService inventoryService;

    public InventoryController(InventoryService inventoryService) {
        this.inventoryService = inventoryService;
    }

    @GetMapping("/{sku}")
    public StockLevelResponse getStock(@PathVariable("sku") String sku) {
        return StockLevelResponse.from(inventoryService.getStock(sku));
    }

    @PostMapping("/reservations")
    @ResponseStatus(HttpStatus.CREATED)
    public ReservationResponse reserve(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CreateReservationRequest request) {
        Reservation reservation = inventoryService.reserve(idempotencyKey, request);
        return ReservationResponse.from(reservation);
    }

    @PostMapping("/reservations/{reservationId}/commit")
    public ReservationResponse commit(
            @PathVariable("reservationId") String reservationId,
            @RequestHeader("Idempotency-Key") String idempotencyKey) {
        return ReservationResponse.from(inventoryService.commit(reservationId, idempotencyKey));
    }

    @DeleteMapping("/reservations/{reservationId}")
    public ReservationResponse release(
            @PathVariable("reservationId") String reservationId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @RequestParam(value = "reason", defaultValue = "RELEASED") String reason) {
        return ReservationResponse.from(inventoryService.release(reservationId, idempotencyKey, reason));
    }

    @PostMapping("/adjustments")
    public StockLevelResponse adjust(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody AdjustStockRequest request,
            JwtAuthenticationToken authentication) {
        StockItem item = inventoryService.adjust(idempotencyKey, request, InventoryActor.from(authentication));
        return StockLevelResponse.from(item);
    }
}
