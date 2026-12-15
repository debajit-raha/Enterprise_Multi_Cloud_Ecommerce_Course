package com.example.ecommerce.payment.web;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;

@Component
public class WebhookVerifier {
    private final String secret;

    public WebhookVerifier(@Value("${ecommerce.payments.webhook-secret}") String secret) {
        if (!StringUtils.hasText(secret)) {
            throw new IllegalStateException("ecommerce.payments.webhook-secret must not be blank");
        }
        this.secret = secret;
    }

    public boolean verify(String payload, String providedSignature) {
        if (!StringUtils.hasText(providedSignature)) {
            return false;
        }
        String expected = hmacSha256Hex(payload);
        return MessageDigest.isEqual(
                expected.getBytes(StandardCharsets.UTF_8),
                providedSignature.trim().toLowerCase().getBytes(StandardCharsets.UTF_8));
    }

    private String hmacSha256Hex(String payload) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
            byte[] raw = mac.doFinal(payload.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(raw.length * 2);
            for (byte value : raw) {
                hex.append(String.format("%02x", value));
            }
            return hex.toString();
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException("HMAC-SHA256 is not available", ex);
        }
    }
}
