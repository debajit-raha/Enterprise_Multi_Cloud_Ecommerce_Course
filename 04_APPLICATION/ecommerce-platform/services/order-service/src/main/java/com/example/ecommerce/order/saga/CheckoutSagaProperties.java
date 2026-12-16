package com.example.ecommerce.order.saga;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.checkout.saga")
public class CheckoutSagaProperties {
    // Feature switch exists so persistence/security-only tests do not call downstream HTTP services.
    // Production default is true; never disable it in a deployed checkout path.
    private boolean enabled = true;
    private String inventoryBaseUrl = "http://127.0.0.1:8081";
    private String paymentBaseUrl = "http://127.0.0.1:8082";
    private String tokenUri = "http://127.0.0.1:18080/realms/ecommerce/protocol/openid-connect/token";
    private String inventoryClientId = "order-inventory-client";
    private String inventoryClientSecret = "local-inventory-secret";
    private String inventoryScope = "inventory.write";
    private String paymentClientId = "order-payment-client";
    private String paymentClientSecret = "local-payment-secret";
    private String paymentScope = "payments.write";
    // Synthetic local adapter token; production replaces with tokenized instrument reference from BFF.
    private String paymentMethodToken = "tok_saga_approved";
    private long connectTimeoutMs = 2000L;
    private long requestTimeoutMs = 5000L;
    // Bounded retries use stable idempotency keys so a retry cannot create a second reservation or charge.
    private int maxAttempts = 3;
    private long retryBackoffMs = 200L;
    // Simple per-downstream circuit breaker prevents hammering a failing service from every request.
    private int circuitFailureThreshold = 5;
    private long circuitOpenMs = 10000L;

    public boolean isEnabled() { return enabled; }
    public void setEnabled(boolean enabled) { this.enabled = enabled; }
    public String getInventoryBaseUrl() { return inventoryBaseUrl; }
    public void setInventoryBaseUrl(String inventoryBaseUrl) { this.inventoryBaseUrl = inventoryBaseUrl; }
    public String getPaymentBaseUrl() { return paymentBaseUrl; }
    public void setPaymentBaseUrl(String paymentBaseUrl) { this.paymentBaseUrl = paymentBaseUrl; }
    public String getTokenUri() { return tokenUri; }
    public void setTokenUri(String tokenUri) { this.tokenUri = tokenUri; }
    public String getInventoryClientId() { return inventoryClientId; }
    public void setInventoryClientId(String inventoryClientId) { this.inventoryClientId = inventoryClientId; }
    public String getInventoryClientSecret() { return inventoryClientSecret; }
    public void setInventoryClientSecret(String inventoryClientSecret) { this.inventoryClientSecret = inventoryClientSecret; }
    public String getInventoryScope() { return inventoryScope; }
    public void setInventoryScope(String inventoryScope) { this.inventoryScope = inventoryScope; }
    public String getPaymentClientId() { return paymentClientId; }
    public void setPaymentClientId(String paymentClientId) { this.paymentClientId = paymentClientId; }
    public String getPaymentClientSecret() { return paymentClientSecret; }
    public void setPaymentClientSecret(String paymentClientSecret) { this.paymentClientSecret = paymentClientSecret; }
    public String getPaymentScope() { return paymentScope; }
    public void setPaymentScope(String paymentScope) { this.paymentScope = paymentScope; }
    public String getPaymentMethodToken() { return paymentMethodToken; }
    public void setPaymentMethodToken(String paymentMethodToken) { this.paymentMethodToken = paymentMethodToken; }
    public long getConnectTimeoutMs() { return connectTimeoutMs; }
    public void setConnectTimeoutMs(long connectTimeoutMs) { this.connectTimeoutMs = connectTimeoutMs; }
    public long getRequestTimeoutMs() { return requestTimeoutMs; }
    public void setRequestTimeoutMs(long requestTimeoutMs) { this.requestTimeoutMs = requestTimeoutMs; }
    public int getMaxAttempts() { return maxAttempts; }
    public void setMaxAttempts(int maxAttempts) { this.maxAttempts = maxAttempts; }
    public long getRetryBackoffMs() { return retryBackoffMs; }
    public void setRetryBackoffMs(long retryBackoffMs) { this.retryBackoffMs = retryBackoffMs; }
    public int getCircuitFailureThreshold() { return circuitFailureThreshold; }
    public void setCircuitFailureThreshold(int circuitFailureThreshold) { this.circuitFailureThreshold = circuitFailureThreshold; }
    public long getCircuitOpenMs() { return circuitOpenMs; }
    public void setCircuitOpenMs(long circuitOpenMs) { this.circuitOpenMs = circuitOpenMs; }
}
