package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.saga.CheckoutSagaOrchestrator;
import com.example.ecommerce.order.security.OrderActor;
import com.example.ecommerce.order.service.OrderService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/orders")
public class OrderController {
    private final OrderService orderService;
    private final CheckoutSagaOrchestrator checkoutSagaOrchestrator;

    public OrderController(OrderService orderService, CheckoutSagaOrchestrator checkoutSagaOrchestrator) {
        this.orderService = orderService;
        this.checkoutSagaOrchestrator = checkoutSagaOrchestrator;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public OrderResponse createOrder(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CreateOrderRequest request,
            JwtAuthenticationToken authentication) {
        Order order = orderService.createOrder(request, idempotencyKey, OrderActor.from(authentication));
        Order result = checkoutSagaOrchestrator.orchestrateIfEnabled(order);
        return OrderResponse.from(result);
    }

    @GetMapping("/{orderId}")
    public OrderResponse getOrder(
            @PathVariable("orderId") String orderId,
            JwtAuthenticationToken authentication) {
        return OrderResponse.from(orderService.getOrder(orderId, OrderActor.from(authentication)));
    }

    @PostMapping("/{orderId}/cancel")
    public OrderResponse cancelOrder(
            @PathVariable("orderId") String orderId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CancelOrderRequest request,
            JwtAuthenticationToken authentication) {
        Order order = orderService.cancelOrder(orderId, idempotencyKey, request, OrderActor.from(authentication));
        return OrderResponse.from(order);
    }
}
