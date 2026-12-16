package com.example.ecommerce.order.service;

import com.example.ecommerce.order.api.CancelOrderRequest;
import com.example.ecommerce.order.api.CreateOrderRequest;
import com.example.ecommerce.order.domain.IdempotencyConflictException;
import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import com.example.ecommerce.order.domain.OrderNotFoundException;
import com.example.ecommerce.order.domain.OrderStateConflictException;
import com.example.ecommerce.order.domain.OrderPage;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.domain.OrderStatusHistory;
import com.example.ecommerce.order.outbox.OrderEventFactory;
import com.example.ecommerce.order.outbox.OutboxEvent;
import com.example.ecommerce.order.repository.OrderRepository;
import com.example.ecommerce.order.security.OrderActor;
import com.example.ecommerce.order.web.CorrelationIdFilter;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;
import java.time.format.DateTimeParseException;
import java.util.Base64;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

@Service
public class OrderService {
    private final OrderRepository repository;
    private final OrderEventFactory eventFactory;
    private final Clock clock;

    public OrderService(OrderRepository repository, OrderEventFactory eventFactory, Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.clock = clock;
    }

    @Transactional
    public Order createOrder(CreateOrderRequest request, String idempotencyKey, OrderActor actor) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String customerRef = request.customerRef().trim();
        actor.requireOwnership(customerRef);
        String currency = request.currency().trim();
        List<OrderLine> lines = buildLines(request.lines());
        long totalAmountMinor = total(lines);
        String requestHash = requestHash(customerRef, currency, lines);

        Optional<Order> existing = repository.findByCustomerRefAndIdempotencyKey(customerRef, key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different request payload");
            }
            return existing.get();
        }

        Instant now = clock.instant();
        Order order = new Order(
                "ord_" + UUID.randomUUID().toString().replace("-", ""),
                customerRef,
                OrderStatus.PENDING_PAYMENT,
                totalAmountMinor,
                currency,
                key,
                requestHash,
                CorrelationIdFilter.currentCorrelationId(),
                null,
                now,
                now,
                0,
                lines);
        OutboxEvent event = eventFactory.orderPlaced(order);
        repository.insert(order, event);
        return order;
    }

    @Transactional(readOnly = true)
    public Order getOrder(String orderId, OrderActor actor) {
        Order order = repository.findById(orderId).orElseThrow(() -> new OrderNotFoundException(orderId));
        actor.requireReadAccess(order.customerRef());
        return order;
    }

    @Transactional(readOnly = true)
    public OrderPage listOrders(
            String customerRefFilter,
            String statusFilter,
            String fromText,
            String toText,
            int limit,
            String cursorText,
            OrderActor actor) {
        if (limit < 1 || limit > 100) {
            throw new IllegalArgumentException("limit must be between 1 and 100");
        }
        String effectiveCustomerRef;
        if (actor.canReadAll()) {
            effectiveCustomerRef = trimToNull(customerRefFilter);
        } else {
            if (StringUtils.hasText(customerRefFilter)
                    && !customerRefFilter.trim().equals(actor.customerRef())) {
                throw new com.example.ecommerce.order.domain.OrderAccessDeniedException(
                        "Authenticated customer can only list own orders");
            }
            effectiveCustomerRef = actor.customerRef();
        }
        OrderStatus status = null;
        if (StringUtils.hasText(statusFilter)) {
            try {
                status = OrderStatus.valueOf(statusFilter.trim().toUpperCase());
            } catch (IllegalArgumentException ex) {
                throw new IllegalArgumentException("status must be a valid order status", ex);
            }
        }
        Instant from = parseOptionalInstant(fromText, "from");
        Instant to = parseOptionalInstant(toText, "to");
        if (from != null && to != null && from.isAfter(to)) {
            throw new IllegalArgumentException("from must not be after to");
        }
        Cursor cursor = decodeCursor(cursorText);
        int fetchLimit = limit + 1;
        List<Order> rows = repository.search(
                effectiveCustomerRef, status, from, to,
                cursor.createdAt(), cursor.orderId(), fetchLimit);
        boolean hasMore = rows.size() > limit;
        List<Order> page = hasMore ? rows.subList(0, limit) : rows;
        String nextCursor = hasMore ? encodeCursor(page.getLast()) : null;
        return new OrderPage(List.copyOf(page), nextCursor);
    }

    @Transactional(readOnly = true)
    public List<OrderStatusHistory> getOrderHistory(String orderId, OrderActor actor) {
        Order order = repository.findById(orderId).orElseThrow(() -> new OrderNotFoundException(orderId));
        actor.requireReadAccess(order.customerRef());
        return repository.findHistory(orderId);
    }

    @Transactional
    public Order cancelOrder(
            String orderId, String idempotencyKey, CancelOrderRequest request, OrderActor actor) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        Order current = repository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        actor.requireOwnership(current.customerRef());
        if (current.status() == OrderStatus.CANCELLED && key.equals(current.cancelIdempotencyKey())) {
            return current;
        }
        if (!current.status().canTransitionTo(OrderStatus.CANCELLED)) {
            throw new OrderStateConflictException(
                    "Order " + orderId + " cannot be cancelled from state " + current.status());
        }
        Instant now = clock.instant();
        Order cancelled = new Order(
                current.id(),
                current.customerRef(),
                OrderStatus.CANCELLED,
                current.totalAmountMinor(),
                current.currency(),
                current.idempotencyKey(),
                current.requestHash(),
                current.correlationId(),
                key,
                current.createdAt(),
                now,
                current.version() + 1,
                current.lines());
        OutboxEvent event = eventFactory.orderCancelled(cancelled, request.reason().trim());
        repository.updateCancellation(cancelled, event, request.reason().trim(), actor.customerRef());
        return cancelled;
    }

    private static Instant parseOptionalInstant(String value, String name) {
        if (!StringUtils.hasText(value)) {
            return null;
        }
        try {
            return Instant.parse(value.trim());
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException(name + " must be an ISO-8601 instant", ex);
        }
    }

    private static String encodeCursor(Order order) {
        String raw = order.createdAt().toString() + "|" + order.id();
        return Base64.getUrlEncoder().withoutPadding().encodeToString(raw.getBytes(StandardCharsets.UTF_8));
    }

    private static Cursor decodeCursor(String cursor) {
        if (!StringUtils.hasText(cursor)) {
            return new Cursor(null, null);
        }
        try {
            String raw = new String(Base64.getUrlDecoder().decode(cursor.trim()), StandardCharsets.UTF_8);
            int separator = raw.indexOf('|');
            if (separator <= 0 || separator == raw.length() - 1) {
                throw new IllegalArgumentException("cursor is malformed");
            }
            Instant createdAt = Instant.parse(raw.substring(0, separator));
            return new Cursor(createdAt, raw.substring(separator + 1));
        } catch (IllegalArgumentException | DateTimeParseException ex) {
            throw new IllegalArgumentException("cursor is invalid", ex);
        }
    }

    private static String trimToNull(String value) {
        return StringUtils.hasText(value) ? value.trim() : null;
    }

    private record Cursor(Instant createdAt, String orderId) {
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static List<OrderLine> buildLines(List<CreateOrderRequest.OrderLineRequest> requestLines) {
        List<OrderLine> lines = new ArrayList<>();
        Set<String> skus = new HashSet<>();
        for (CreateOrderRequest.OrderLineRequest requestLine : requestLines) {
            String sku = requestLine.sku().trim();
            if (!skus.add(sku)) {
                throw new IllegalArgumentException("Duplicate SKU in order: " + sku);
            }
            long lineTotal;
            try {
                lineTotal = Math.multiplyExact((long) requestLine.quantity(), requestLine.unitPriceMinor());
            } catch (ArithmeticException ex) {
                throw new IllegalArgumentException("Line total overflow for SKU " + sku, ex);
            }
            lines.add(new OrderLine(sku, requestLine.quantity(), requestLine.unitPriceMinor(), lineTotal));
        }
        return lines;
    }

    private static long total(List<OrderLine> lines) {
        long total = 0;
        for (OrderLine line : lines) {
            try {
                total = Math.addExact(total, line.lineTotalMinor());
            } catch (ArithmeticException ex) {
                throw new IllegalArgumentException("Order total overflow", ex);
            }
        }
        return total;
    }

    private static String requestHash(String customerRef, String currency, List<OrderLine> lines) {
        StringBuilder canonical = new StringBuilder(customerRef).append('|').append(currency);
        for (OrderLine line : lines) {
            canonical.append('|')
                    .append(line.sku())
                    .append(':')
                    .append(line.quantity())
                    .append(':')
                    .append(line.unitPriceMinor());
        }
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest(canonical.toString().getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte value : digest) {
                hex.append(String.format("%02x", value));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }
}
