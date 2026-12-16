package com.example.ecommerce.invoice.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.invoices.order-reference")
public class OrderReferenceProperties {
    // Feature switch for isolated invoice tests; production default is true.
    private boolean enabled = true;
    private String baseUrl = "http://127.0.0.1:8083";
    private String tokenUri = "http://127.0.0.1:18080/realms/ecommerce/protocol/openid-connect/token";
    private String clientId = "invoice-service";
    private String clientSecret = "local-invoice-secret";
    private String scope = "orders.internal.reference";
    private String requiredStatus = "CONFIRMED";
    private boolean validateOwner = true;
    private long connectTimeoutMs = 2000L;
    private long requestTimeoutMs = 5000L;

    public boolean isEnabled() { return enabled; }
    public void setEnabled(boolean enabled) { this.enabled = enabled; }
    public String getBaseUrl() { return baseUrl; }
    public void setBaseUrl(String baseUrl) { this.baseUrl = baseUrl; }
    public String getTokenUri() { return tokenUri; }
    public void setTokenUri(String tokenUri) { this.tokenUri = tokenUri; }
    public String getClientId() { return clientId; }
    public void setClientId(String clientId) { this.clientId = clientId; }
    public String getClientSecret() { return clientSecret; }
    public void setClientSecret(String clientSecret) { this.clientSecret = clientSecret; }
    public String getScope() { return scope; }
    public void setScope(String scope) { this.scope = scope; }
    public String getRequiredStatus() { return requiredStatus; }
    public void setRequiredStatus(String requiredStatus) { this.requiredStatus = requiredStatus; }
    public boolean isValidateOwner() { return validateOwner; }
    public void setValidateOwner(boolean validateOwner) { this.validateOwner = validateOwner; }
    public long getConnectTimeoutMs() { return connectTimeoutMs; }
    public void setConnectTimeoutMs(long connectTimeoutMs) { this.connectTimeoutMs = connectTimeoutMs; }
    public long getRequestTimeoutMs() { return requestTimeoutMs; }
    public void setRequestTimeoutMs(long requestTimeoutMs) { this.requestTimeoutMs = requestTimeoutMs; }
}
