package com.example.ecommerce.payment.web;

import com.example.ecommerce.payment.config.PaymentProviderProperties;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.time.Instant;

@Component
public class WebhookVerifier {
    private final String syntheticSecret;
    private final PaymentProviderProperties providerProperties;

    public WebhookVerifier(
            @Value("${ecommerce.payments.webhook-secret}") String syntheticSecret,
            PaymentProviderProperties providerProperties) {
        if (!StringUtils.hasText(syntheticSecret)) {
            throw new IllegalStateException("ecommerce.payments.webhook-secret must not be blank");
        }
        this.syntheticSecret = syntheticSecret;
        this.providerProperties = providerProperties;
    }

    public boolean verify(String provider, String payload, String providedSignature, String timestamp) {
        if (!StringUtils.hasText(providedSignature)) {
            return false;
        }
        if ("synthetic".equals(provider)) {
            // Backward-compatible synthetic signature: raw payload HMAC-SHA256 hex.
            return constantTimeEquals(hmacSha256Hex(syntheticSecret, payload), providedSignature);
        }
        if ("sandbox".equals(provider)) {
            return verifySandbox(payload, providedSignature, timestamp);
        }
        return false;
    }

    private boolean verifySandbox(String payload, String providedSignature, String timestamp) {
        if (!StringUtils.hasText(timestamp) || !StringUtils.hasText(providerProperties.getSandboxWebhookSecret())) {
            return false;
        }
        long timestampSeconds;
        try {
            timestampSeconds = Long.parseLong(timestamp.trim());
        } catch (NumberFormatException ex) {
            return false;
        }
        long now = Instant.now().getEpochSecond();
        long tolerance = providerProperties.getWebhookToleranceSeconds();
        if (Math.abs(now - timestampSeconds) > tolerance) {
            return false;
        }
        // Sandbox signature header format: t=<unix-seconds>,v1=<hex hmac(secret, timestamp + "." + payload)>
        String[] parts = providedSignature.trim().split(",");
        String signedTimestamp = null;
        String v1 = null;
        for (String part : parts) {
            String[] pair = part.trim().split("=", 2);
            if (pair.length == 2 && "t".equals(pair[0])) {
                signedTimestamp = pair[1];
            } else if (pair.length == 2 && "v1".equals(pair[0])) {
                v1 = pair[1];
            }
        }
        if (signedTimestamp == null || v1 == null || !signedTimestamp.equals(timestamp.trim())) {
            return false;
        }
        String expected = hmacSha256Hex(providerProperties.getSandboxWebhookSecret(),
                signedTimestamp + "." + payload);
        return constantTimeEquals(expected, v1);
    }

    private static boolean constantTimeEquals(String expected, String provided) {
        return MessageDigest.isEqual(
                expected.getBytes(StandardCharsets.UTF_8),
                provided.trim().toLowerCase().getBytes(StandardCharsets.UTF_8));
    }

    private static String hmacSha256Hex(String secret, String value) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
            byte[] raw = mac.doFinal(value.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(raw.length * 2);
            for (byte valueByte : raw) {
                hex.append(String.format("%02x", valueByte));
            }
            return hex.toString();
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException("HMAC-SHA256 is not available", ex);
        }
    }
}
