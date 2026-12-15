package com.example.ecommerce.inventory.service;

import com.example.ecommerce.inventory.api.AdjustStockRequest;
import com.example.ecommerce.inventory.api.CreateReservationRequest;
import com.example.ecommerce.inventory.domain.IdempotencyConflictException;
import com.example.ecommerce.inventory.domain.InsufficientStockException;
import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.ReservationLine;
import com.example.ecommerce.inventory.domain.ReservationNotFoundException;
import com.example.ecommerce.inventory.domain.ReservationStateConflictException;
import com.example.ecommerce.inventory.domain.ReservationStatus;
import com.example.ecommerce.inventory.domain.StockAdjustment;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.domain.StockItemNotFoundException;
import com.example.ecommerce.inventory.outbox.InventoryEventFactory;
import com.example.ecommerce.inventory.outbox.OutboxEvent;
import com.example.ecommerce.inventory.repository.InventoryRepository;
import com.example.ecommerce.inventory.security.InventoryActor;
import com.example.ecommerce.inventory.web.CorrelationIdFilter;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.regex.Pattern;

@Service
public class InventoryService {
    private static final Pattern REASON_PATTERN = Pattern.compile("^[A-Z0-9_]{1,64}$");

    private final InventoryRepository repository;
    private final InventoryEventFactory eventFactory;
    private final Clock clock;
    private final Duration reservationTtl;

    public InventoryService(
            InventoryRepository repository,
            InventoryEventFactory eventFactory,
            Clock clock,
            @Value("${ecommerce.inventory.reservation-ttl:PT15M}") Duration reservationTtl) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.clock = clock;
        this.reservationTtl = reservationTtl;
    }

    @Transactional(readOnly = true)
    public StockItem getStock(String sku) {
        return repository.findStockItem(sku)
                .orElseThrow(() -> new StockItemNotFoundException(sku));
    }

    @Transactional
    public Reservation reserve(String idempotencyKey, CreateReservationRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String orderId = requireNonBlank(request.orderId(), "orderId");
        List<ReservationLine> lines = buildLines(request.lines());
        String requestHash = reservationHash(orderId, lines);

        Optional<Reservation> existing = repository.findReservationByIdempotencyKey(orderId, key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different reservation request");
            }
            return existing.get();
        }

        for (ReservationLine line : lines) {
            StockItem item = repository.findStockItemForUpdate(line.sku())
                    .orElseThrow(() -> new StockItemNotFoundException(line.sku()));
            if (item.availableQuantity() < line.quantity()) {
                throw new InsufficientStockException(line.sku(), line.quantity(), item.availableQuantity());
            }
        }

        Instant now = clock.instant();
        String reservationId = "res_" + UUID.randomUUID().toString().replace("-", "");
        Reservation reservation = new Reservation(
                reservationId,
                orderId,
                ReservationStatus.HELD,
                key,
                requestHash,
                CorrelationIdFilter.currentCorrelationId(),
                now.plus(reservationTtl),
                now,
                now,
                0,
                lines);
        for (ReservationLine line : lines) {
            StockItem item = repository.findStockItemForUpdate(line.sku())
                    .orElseThrow(() -> new StockItemNotFoundException(line.sku()));
            int newReserved;
            try {
                newReserved = Math.addExact(item.reservedQuantity(), line.quantity());
            } catch (ArithmeticException ex) {
                throw new InsufficientStockException(line.sku(), line.quantity(), item.availableQuantity(), ex);
            }
            StockItem updated = new StockItem(
                    item.sku(), item.onHandQuantity(), newReserved, item.version() + 1, now);
            repository.updateStockItem(updated, item.version());
        }
        List<OutboxEvent> events = eventFactory.stockReserved(reservation);
        repository.insertReservation(reservation, events);
        return reservation;
    }

    @Transactional
    public Reservation commit(String reservationId, String idempotencyKey) {
        requireNonBlank(idempotencyKey, "Idempotency-Key");
        Reservation current = repository.findReservationForUpdate(reservationId)
                .orElseThrow(() -> new ReservationNotFoundException(reservationId));
        if (current.status() == ReservationStatus.COMMITTED) {
            return current;
        }
        if (!current.status().canCommit()) {
            throw new ReservationStateConflictException(
                    "Reservation " + reservationId + " cannot be committed from state " + current.status());
        }
        Instant now = clock.instant();
        for (ReservationLine line : current.lines()) {
            StockItem item = repository.findStockItemForUpdate(line.sku())
                    .orElseThrow(() -> new StockItemNotFoundException(line.sku()));
            int newOnHand = item.onHandQuantity() - line.quantity();
            int newReserved = item.reservedQuantity() - line.quantity();
            if (newOnHand < 0 || newReserved < 0) {
                throw new IllegalStateException("Inconsistent stock state for SKU " + line.sku());
            }
            StockItem updated = new StockItem(
                    item.sku(), newOnHand, newReserved, item.version() + 1, now);
            repository.updateStockItem(updated, item.version());
        }
        Reservation committed = new Reservation(
                current.id(), current.orderId(), ReservationStatus.COMMITTED,
                current.idempotencyKey(), current.requestHash(), current.correlationId(),
                current.expiresAt(), current.createdAt(), now, current.version() + 1, current.lines());
        repository.updateReservation(committed, List.of());
        return committed;
    }

    @Transactional
    public Reservation release(String reservationId, String idempotencyKey, String reason) {
        requireNonBlank(idempotencyKey, "Idempotency-Key");
        String normalizedReason = normalizeReason(reason);
        Reservation current = repository.findReservationForUpdate(reservationId)
                .orElseThrow(() -> new ReservationNotFoundException(reservationId));
        if (current.status() == ReservationStatus.RELEASED) {
            return current;
        }
        if (!current.status().canRelease()) {
            throw new ReservationStateConflictException(
                    "Reservation " + reservationId + " cannot be released from state " + current.status());
        }
        Instant now = clock.instant();
        for (ReservationLine line : current.lines()) {
            StockItem item = repository.findStockItemForUpdate(line.sku())
                    .orElseThrow(() -> new StockItemNotFoundException(line.sku()));
            int newReserved = item.reservedQuantity() - line.quantity();
            if (newReserved < 0) {
                throw new IllegalStateException("Inconsistent stock state for SKU " + line.sku());
            }
            StockItem updated = new StockItem(
                    item.sku(), item.onHandQuantity(), newReserved, item.version() + 1, now);
            repository.updateStockItem(updated, item.version());
        }
        Reservation released = new Reservation(
                current.id(), current.orderId(), ReservationStatus.RELEASED,
                current.idempotencyKey(), current.requestHash(), current.correlationId(),
                current.expiresAt(), current.createdAt(), now, current.version() + 1, current.lines());
        List<OutboxEvent> events = eventFactory.stockReleased(released, normalizedReason);
        repository.updateReservation(released, events);
        return released;
    }

    @Transactional
    public StockItem adjust(String idempotencyKey, AdjustStockRequest request, InventoryActor actor) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String sku = requireNonBlank(request.sku(), "sku");
        int delta = request.delta();
        if (delta == 0) {
            throw new IllegalArgumentException("delta must not be zero");
        }
        String reason = normalizeReason(request.reason());
        String actorRef = requireNonBlank(request.actorRef(), "actorRef");
        actor.requireActorRef(actorRef);
        String requestHash = adjustmentHash(sku, delta, reason, actorRef);

        Optional<StockAdjustment> existing = repository.findAdjustmentByIdempotencyKey(key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different adjustment request");
            }
            return repository.findStockItem(sku)
                    .orElseThrow(() -> new StockItemNotFoundException(sku));
        }

        Instant now = clock.instant();
        Optional<StockItem> locked = repository.findStockItemForUpdate(sku);
        StockItem updated;
        if (locked.isEmpty()) {
            if (delta < 0) {
                throw new StockItemNotFoundException(sku);
            }
            updated = new StockItem(sku, delta, 0, 0, now);
            repository.insertStockItem(updated);
        } else {
            StockItem current = locked.get();
            int newOnHand;
            try {
                newOnHand = Math.addExact(current.onHandQuantity(), delta);
            } catch (ArithmeticException ex) {
                throw new IllegalArgumentException("Stock adjustment overflow for SKU " + sku, ex);
            }
            if (newOnHand < current.reservedQuantity()) {
                throw new InsufficientStockException(sku, Math.abs(delta), current.availableQuantity());
            }
            updated = new StockItem(sku, newOnHand, current.reservedQuantity(),
                    current.version() + 1, now);
            repository.updateStockItem(updated, current.version());
        }

        String correlationId = CorrelationIdFilter.currentCorrelationId();
        StockAdjustment adjustment = new StockAdjustment(
                UUID.randomUUID(), sku, delta, reason, actorRef, key, requestHash, correlationId, now);
        OutboxEvent event = eventFactory.stockAdjusted(updated, delta, reason, actorRef, correlationId);
        repository.insertAdjustment(adjustment, event);
        return updated;
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static String normalizeReason(String reason) {
        String trimmed = requireNonBlank(reason, "reason");
        if (!REASON_PATTERN.matcher(trimmed).matches()) {
            throw new IllegalArgumentException("reason must match ^[A-Z0-9_]{1,64}$");
        }
        return trimmed;
    }

    private static List<ReservationLine> buildLines(List<CreateReservationRequest.ReservationLineRequest> requestLines) {
        List<ReservationLine> lines = new ArrayList<>();
        Set<String> skus = new HashSet<>();
        for (CreateReservationRequest.ReservationLineRequest line : requestLines) {
            String sku = line.sku().trim();
            if (!skus.add(sku)) {
                throw new IllegalArgumentException("Duplicate SKU in reservation: " + sku);
            }
            lines.add(new ReservationLine(sku, line.quantity()));
        }
        lines.sort(Comparator.comparing(ReservationLine::sku));
        return lines;
    }

    private static String reservationHash(String orderId, List<ReservationLine> lines) {
        StringBuilder canonical = new StringBuilder(orderId);
        for (ReservationLine line : lines) {
            canonical.append('|').append(line.sku()).append(':').append(line.quantity());
        }
        return sha256(canonical.toString());
    }

    private static String adjustmentHash(String sku, int delta, String reason, String actorRef) {
        return sha256(sku + "|" + delta + "|" + reason + "|" + actorRef);
    }

    private static String sha256(String value) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest(value.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte b : digest) {
                hex.append(String.format("%02x", b));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }
}
