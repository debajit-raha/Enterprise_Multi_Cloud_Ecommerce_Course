package com.example.ecommerce.bff;

import java.time.Instant;

public final class BffSession {
    private final String id;
    private final String subject;
    private final String csrfToken;
    private final Instant createdAt;
    private String accessToken;
    private String refreshToken;
    private String previousRefreshTokenHash;
    private Instant lastAccessedAt;
    private int refreshCount;

    public BffSession(String id, String subject, String csrfToken, String accessToken,
                      String refreshToken, Instant createdAt) {
        this.id = id;
        this.subject = subject;
        this.csrfToken = csrfToken;
        this.accessToken = accessToken;
        this.refreshToken = refreshToken;
        this.createdAt = createdAt;
        this.lastAccessedAt = createdAt;
    }

    public String id() { return id; }
    public String subject() { return subject; }
    public String csrfToken() { return csrfToken; }
    public Instant createdAt() { return createdAt; }
    public Instant lastAccessedAt() { return lastAccessedAt; }
    public String accessToken() { return accessToken; }
    public String refreshToken() { return refreshToken; }
    public String previousRefreshTokenHash() { return previousRefreshTokenHash; }
    public int refreshCount() { return refreshCount; }

    void touch(Instant now) {
        this.lastAccessedAt = now;
    }

    void rotate(OidcClient.TokenResponse tokens, Instant now) {
        this.previousRefreshTokenHash = Pkce.sha256Hex(this.refreshToken);
        this.accessToken = tokens.accessToken();
        this.refreshToken = tokens.refreshToken() == null || tokens.refreshToken().isBlank()
                ? this.refreshToken : tokens.refreshToken();
        this.refreshCount++;
        this.lastAccessedAt = now;
    }

    // Package-private test hook to simulate a client replaying an old rotated refresh token.
    void replaceRefreshTokenForReuseTest(String token) {
        this.refreshToken = token;
    }
}
