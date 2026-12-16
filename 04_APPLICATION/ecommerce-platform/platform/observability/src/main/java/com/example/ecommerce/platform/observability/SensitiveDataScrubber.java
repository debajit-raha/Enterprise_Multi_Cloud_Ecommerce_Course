package com.example.ecommerce.platform.observability;

import java.util.regex.Pattern;

/**
 * Best-effort scrubbing for diagnostic strings. Application code must never log
 * raw credentials, presigned URLs, card data or PII in the first place; this is
 * defense in depth for log pipelines and error messages.
 */
public final class SensitiveDataScrubber {
    private static final Pattern BEARER = Pattern.compile("(?i)Bearer\\s+[A-Za-z0-9._~+/=-]+");
    private static final Pattern JWT = Pattern.compile("eyJ[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+");
    private static final Pattern EMAIL = Pattern.compile("[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}");
    private static final Pattern CARD = Pattern.compile("\\b(?:\\d[ -]?){13,19}\\b");
    private static final Pattern SECRET_QUERY = Pattern.compile(
            "(?i)(access_token|refresh_token|client_secret|password|secret|X-Amz-Signature|X-Amz-Credential)=([^&\\s\"']+)");
    private static final Pattern JSON_SECRET = Pattern.compile(
            "(?i)\"(access_token|refresh_token|client_secret|password|secret|authorization)\"\\s*:\\s*\"[^\"]*\"");

    private SensitiveDataScrubber() {
    }

    public static String scrub(String value) {
        if (value == null) {
            return null;
        }
        String scrubbed = BEARER.matcher(value).replaceAll("Bearer [REDACTED]");
        scrubbed = JWT.matcher(scrubbed).replaceAll("[REDACTED_JWT]");
        scrubbed = JSON_SECRET.matcher(scrubbed).replaceAll("\"$1\":\"[REDACTED]\"");
        scrubbed = SECRET_QUERY.matcher(scrubbed).replaceAll("$1=[REDACTED]");
        scrubbed = EMAIL.matcher(scrubbed).replaceAll("[REDACTED_EMAIL]");
        scrubbed = CARD.matcher(scrubbed).replaceAll("[REDACTED_CARD]");
        return scrubbed;
    }
}
