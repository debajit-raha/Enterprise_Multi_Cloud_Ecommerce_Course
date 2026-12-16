package com.example.ecommerce.notification.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.notifications.provider")
public class NotificationProviderProperties {
    // synthetic preserves existing local behavior; sandbox is the deterministic provider receipt adapter.
    private String mode = "synthetic";
    private String receiptSecret = "local-notification-receipt-secret";
    private long receiptToleranceSeconds = 300L;

    public String getMode() { return mode; }
    public void setMode(String mode) { this.mode = mode; }
    public String getReceiptSecret() { return receiptSecret; }
    public void setReceiptSecret(String receiptSecret) { this.receiptSecret = receiptSecret; }
    public long getReceiptToleranceSeconds() { return receiptToleranceSeconds; }
    public void setReceiptToleranceSeconds(long receiptToleranceSeconds) { this.receiptToleranceSeconds = receiptToleranceSeconds; }
}
