package com.example.ecommerce.inventory.security;

import com.example.ecommerce.inventory.domain.InventoryAccessDeniedException;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.util.StringUtils;

import java.util.Objects;

public record InventoryActor(String actorRef) {
    public static final String ACTOR_REF_CLAIM = "actor_ref";

    public static InventoryActor from(JwtAuthenticationToken authentication) {
        Objects.requireNonNull(authentication, "authentication");
        String actorRef = authentication.getToken().getClaimAsString(ACTOR_REF_CLAIM);
        return new InventoryActor(StringUtils.hasText(actorRef) ? actorRef.trim() : null);
    }

    public void requireActorRef(String requestedActorRef) {
        if (!StringUtils.hasText(actorRef) || !actorRef.equals(requestedActorRef)) {
            throw new InventoryAccessDeniedException(
                    "Authenticated actor is not allowed to record adjustments for another actor");
        }
    }
}
