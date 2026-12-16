package com.example.ecommerce.payment.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.payments.provider")
public class PaymentProviderProperties {
    // Local synthetic sandbox credentials; production injects from secret manager/Vault (slice 43).
    private String sandboxApiKey = "local-sandbox-api-key";
    private String sandboxWebhookSecret = "local-sandbox-webhook-secret";
    // Reject webhook timestamps outside this window to prevent replay of old signed payloads.
    private long webhookToleranceSeconds = 300L;

    public String getSandboxApiKey() { return sandboxApiKey; }
    public void setSandboxApiKey(String sandboxApiKey) { this.sandboxApiKey = sandboxApiKey; }
    public String getSandboxWebhookSecret() { return sandboxWebhookSecret; }
    public void setSandboxWebhookSecret(String sandboxWebhookSecret) { this.sandboxWebhookSecret = sandboxWebhookSecret; }
    public long getWebhookToleranceSeconds() { return webhookToleranceSeconds; }
    public void setWebhookToleranceSeconds(long webhookToleranceSeconds) { this.webhookToleranceSeconds = webhookToleranceSeconds; }
}
