package com.example.ecommerce.order.saga;

import org.springframework.stereotype.Component;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Component
public class SimpleCircuitBreaker {
    private final CheckoutSagaProperties properties;
    private final Map<String, State> states = new ConcurrentHashMap<>();

    public SimpleCircuitBreaker(CheckoutSagaProperties properties) {
        this.properties = properties;
    }

    public void beforeCall(String downstream) {
        State state = states.computeIfAbsent(downstream, ignored -> new State());
        synchronized (state) {
            if (state.openUntilMillis > System.currentTimeMillis()) {
                throw new CheckoutDependencyException(downstream, "CIRCUIT_OPEN",
                        "Circuit breaker is open for " + downstream, true);
            }
        }
    }

    public void onSuccess(String downstream) {
        State state = states.computeIfAbsent(downstream, ignored -> new State());
        synchronized (state) {
            state.failures = 0;
            state.openUntilMillis = 0L;
        }
    }

    public void onFailure(String downstream) {
        State state = states.computeIfAbsent(downstream, ignored -> new State());
        synchronized (state) {
            state.failures++;
            if (state.failures >= properties.getCircuitFailureThreshold()) {
                state.openUntilMillis = System.currentTimeMillis() + properties.getCircuitOpenMs();
                state.failures = 0;
            }
        }
    }

    private static final class State {
        private int failures;
        private long openUntilMillis;
    }
}
