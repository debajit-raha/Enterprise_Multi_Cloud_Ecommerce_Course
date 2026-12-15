package com.example.ecommerce.invoice.security;

import com.example.ecommerce.invoice.domain.InvoiceAccessDeniedException;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.util.StringUtils;

import java.util.Objects;

public record InvoiceActor(String customerRef, boolean canReadAll) {
    public static final String CUSTOMER_ID_CLAIM = "customer_id";
    private static final String SCOPE_PREFIX = "SCOPE_";

    public static InvoiceActor from(JwtAuthenticationToken authentication) {
        Objects.requireNonNull(authentication, "authentication");
        String customerId = authentication.getToken().getClaimAsString(CUSTOMER_ID_CLAIM);
        String subject = authentication.getToken().getSubject();
        String resolved = StringUtils.hasText(customerId) ? customerId.trim() : subject;
        boolean readAll = authentication.getAuthorities().stream()
                .anyMatch(authority -> (SCOPE_PREFIX + "invoices.read.all").equals(authority.getAuthority()));
        return new InvoiceActor(resolved, readAll);
    }

    public String requireOwnerRef() {
        if (!StringUtils.hasText(customerRef)) {
            throw new InvoiceAccessDeniedException(
                    "Authenticated principal has no customer identity for invoice ownership");
        }
        return customerRef;
    }

    public void requireReadAccess(String ownerRef) {
        if (!canReadAll && (customerRef == null || !customerRef.equals(ownerRef))) {
            throw new InvoiceAccessDeniedException("Authenticated customer cannot access this invoice");
        }
    }

    public void requireWriteAccess(String ownerRef) {
        if (!canReadAll && (customerRef == null || !customerRef.equals(ownerRef))) {
            throw new InvoiceAccessDeniedException("Authenticated customer cannot modify this invoice");
        }
    }
}
