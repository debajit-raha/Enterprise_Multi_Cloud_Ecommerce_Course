package com.example.ecommerce.order.security;

import com.example.ecommerce.order.domain.OrderAccessDeniedException;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.util.StringUtils;

import java.util.Objects;

public record OrderActor(String customerRef, boolean canReadAll) {
    public static final String CUSTOMER_ID_CLAIM = "customer_id";
    private static final String SCOPE_PREFIX = "SCOPE_";

    public static OrderActor from(JwtAuthenticationToken authentication) {
        Objects.requireNonNull(authentication, "authentication");
        String customerId = authentication.getToken().getClaimAsString(CUSTOMER_ID_CLAIM);
        String subject = authentication.getToken().getSubject();
        String resolvedCustomerRef = StringUtils.hasText(customerId) ? customerId.trim() : subject;
        boolean readAll = authentication.getAuthorities().stream()
                .anyMatch(authority -> (SCOPE_PREFIX + "orders.read.all").equals(authority.getAuthority()));
        return new OrderActor(resolvedCustomerRef, readAll);
    }

    public void requireOwnership(String targetCustomerRef) {
        if (!StringUtils.hasText(customerRef) || !customerRef.equals(targetCustomerRef)) {
            throw new OrderAccessDeniedException(
                    "Authenticated customer is not allowed to modify orders for another customer");
        }
    }

    public void requireReadAccess(String orderCustomerRef) {
        if (!canReadAll && (customerRef == null || !customerRef.equals(orderCustomerRef))) {
            throw new OrderAccessDeniedException("Authenticated customer cannot access this order");
        }
    }
}
