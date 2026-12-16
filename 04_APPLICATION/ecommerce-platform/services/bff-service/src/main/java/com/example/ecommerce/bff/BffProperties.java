package com.example.ecommerce.bff;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;

@ConfigurationProperties(prefix = "ecommerce.bff")
public class BffProperties {
    private String issuerUri = "http://127.0.0.1:18080/realms/ecommerce";
    private String clientId = "bff-client";
    private String clientSecret = "local-bff-secret";
    private String redirectUri = "http://127.0.0.1:8080/bff/callback";
    private String scopes = "openid";
    private boolean cookieSecure = true;
    private Duration sessionIdleTimeout = Duration.ofMinutes(30);
    private Duration sessionAbsoluteTimeout = Duration.ofHours(8);
    private Duration loginTransactionTimeout = Duration.ofMinutes(5);

    public String getIssuerUri() { return issuerUri; }
    public void setIssuerUri(String issuerUri) { this.issuerUri = issuerUri; }
    public String getClientId() { return clientId; }
    public void setClientId(String clientId) { this.clientId = clientId; }
    public String getClientSecret() { return clientSecret; }
    public void setClientSecret(String clientSecret) { this.clientSecret = clientSecret; }
    public String getRedirectUri() { return redirectUri; }
    public void setRedirectUri(String redirectUri) { this.redirectUri = redirectUri; }
    public String getScopes() { return scopes; }
    public void setScopes(String scopes) { this.scopes = scopes; }
    public boolean isCookieSecure() { return cookieSecure; }
    public void setCookieSecure(boolean cookieSecure) { this.cookieSecure = cookieSecure; }
    public Duration getSessionIdleTimeout() { return sessionIdleTimeout; }
    public void setSessionIdleTimeout(Duration sessionIdleTimeout) { this.sessionIdleTimeout = sessionIdleTimeout; }
    public Duration getSessionAbsoluteTimeout() { return sessionAbsoluteTimeout; }
    public void setSessionAbsoluteTimeout(Duration sessionAbsoluteTimeout) { this.sessionAbsoluteTimeout = sessionAbsoluteTimeout; }
    public Duration getLoginTransactionTimeout() { return loginTransactionTimeout; }
    public void setLoginTransactionTimeout(Duration loginTransactionTimeout) { this.loginTransactionTimeout = loginTransactionTimeout; }
}
