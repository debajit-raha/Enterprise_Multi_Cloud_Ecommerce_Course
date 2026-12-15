package com.example.ecommerce.order.service;

import com.example.ecommerce.order.api.CancelOrderRequest;
import com.example.ecommerce.order.api.CreateOrderRequest;
import com.example.ecommerce.order.domain.IdempotencyConflictException;
import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import com.example.ecommerce.order.domain.OrderNotFoundException;
import com.example.ecommerce.order.domain.OrderStateConflictException;
import com.example.ecommerce.order.domain.OrderStatus;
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
        repository.updateCancellation(cancelled, event);
        return cancelled;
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
