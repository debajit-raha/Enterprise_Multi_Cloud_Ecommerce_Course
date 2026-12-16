package com.example.ecommerce.bff;

import java.time.Duration;

public final class BffCookies {
    public static final String SESSION_COOKIE = "BFF_SESSION";
    public static final String LOGIN_COOKIE = "BFF_LOGIN";

    private BffCookies() {
    }

    public static String issue(String name, String value, String path, boolean secure, Duration maxAge) {
        StringBuilder builder = new StringBuilder();
        builder.append(name).append('=').append(value)
                .append("; Path=").append(path)
                .append("; HttpOnly; SameSite=Lax");
        if (secure) {
            builder.append("; Secure");
        }
        if (maxAge != null) {
            builder.append("; Max-Age=").append(maxAge.toSeconds());
        }
        return builder.toString();
    }

    public static String clear(String name, String path, boolean secure) {
        return issue(name, "", path, secure, Duration.ZERO);
    }
}
