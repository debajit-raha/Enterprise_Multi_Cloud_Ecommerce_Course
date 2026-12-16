package com.example.ecommerce.order.api;

import com.example.ecommerce.order.security.InternalOrderActor;
import com.example.ecommerce.order.service.OrderInternalService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/internal/v1/orders")
public class InternalOrderController {
    private final OrderInternalService internalOrderService;

    public InternalOrderController(OrderInternalService internalOrderService) {
        this.internalOrderService = internalOrderService;
    }

    @GetMapping("/{orderId}/reference")
    public OrderReferenceResponse reference(
            @PathVariable("orderId") String orderId,
            JwtAuthenticationToken authentication) {
        return internalOrderService.reference(orderId, InternalOrderActor.from(authentication));
    }

    @PostMapping("/{orderId}/compensate")
    @ResponseStatus(HttpStatus.OK)
    public CompensationResponse compensate(
            @PathVariable("orderId") String orderId,
            @Valid @RequestBody CompensateOrderRequest request,
            JwtAuthenticationToken authentication) {
        return internalOrderService.compensate(
                orderId, request.reason().trim(), InternalOrderActor.from(authentication));
    }
}
