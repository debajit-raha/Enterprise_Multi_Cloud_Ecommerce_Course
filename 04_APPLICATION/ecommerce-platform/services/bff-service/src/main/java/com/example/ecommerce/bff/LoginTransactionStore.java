package com.example.ecommerce.bff;

import org.springframework.stereotype.Component;

import java.time.Clock;
import java.time.Instant;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentMap;

@Component
public class LoginTransactionStore {
    private final ConcurrentMap<String, LoginTransaction> transactions = new ConcurrentHashMap<>();
    private final BffProperties properties;
    private final Clock clock = Clock.systemUTC();

    public LoginTransactionStore(BffProperties properties) {
        this.properties = properties;
    }

    public LoginTransaction start(String returnTo) {
        String state = Pkce.randomToken(24);
        String nonce = Pkce.randomToken(24);
        String codeVerifier = Pkce.verifier();
        String safeReturnTo = returnTo != null && returnTo.startsWith("/") && !returnTo.startsWith("//")
                ? returnTo : "/";
        LoginTransaction transaction = new LoginTransaction(
                state, nonce, codeVerifier, Pkce.challenge(codeVerifier),
                safeReturnTo, clock.instant());
        transactions.put(state, transaction);
        return transaction;
    }

    public Optional<LoginTransaction> consume(String state) {
        if (state == null || state.isBlank()) {
            return Optional.empty();
        }
        LoginTransaction transaction = transactions.remove(state);
        if (transaction == null) {
            return Optional.empty();
        }
        if (clock.instant().isAfter(transaction.createdAt().plus(properties.getLoginTransactionTimeout()))) {
            return Optional.empty();
        }
        return Optional.of(transaction);
    }

    public record LoginTransaction(
            String state,
            String nonce,
            String codeVerifier,
            String codeChallenge,
            String returnTo,
            Instant createdAt) {
    }
}
