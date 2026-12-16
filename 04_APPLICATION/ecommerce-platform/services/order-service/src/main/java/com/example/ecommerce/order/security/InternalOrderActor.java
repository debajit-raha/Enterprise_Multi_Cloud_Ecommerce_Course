package com.example.ecommerce.order.security;

import com.example.ecommerce.order.domain.OrderAccessDeniedException;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.util.StringUtils;

import java.util.Objects;

/**
 * Service identity for internal order endpoints. It is derived only from validated JWT claims
 * (client_id/azp + sub); user tokens must never be accepted on internal routes even if a scope
 * misconfiguration exists, so a missing service client identity is denied.
 */
public record InternalOrderActor(String clientId, String subject) {
    public static InternalOrderActor from(JwtAuthenticationToken authentication) {
        Objects.requireNonNull(authentication, "authentication");
        String clientId = authentication.getToken().getClaimAsString("client_id");
        if (!StringUtils.hasText(clientId)) {
            clientId = authentication.getToken().getClaimAsString("azp");
        }
        String subject = authentication.getToken().getSubject();
        if (!StringUtils.hasText(clientId) || !StringUtils.hasText(subject)) {
            throw new OrderAccessDeniedException(
                    "Internal order endpoints require a service client identity");
        }
        return new InternalOrderActor(clientId.trim(), subject.trim());
    }
}
