package com.example.ecommerce.bff;

import org.springframework.stereotype.Component;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentMap;

@Component
public class SessionStore {
    private final ConcurrentMap<String, BffSession> sessions = new ConcurrentHashMap<>();
    private final BffProperties properties;
    private final Clock clock;

    public SessionStore(BffProperties properties) {
        this.properties = properties;
        this.clock = Clock.systemUTC();
    }

    public BffSession create(String subject, OidcClient.TokenResponse tokens) {
        String id = Pkce.randomToken(32);
        BffSession session = new BffSession(id, subject, Pkce.randomToken(24),
                tokens.accessToken(), tokens.refreshToken(), clock.instant());
        sessions.put(id, session);
        return session;
    }

    public Optional<BffSession> findValid(String sessionId) {
        if (sessionId == null || sessionId.isBlank()) {
            return Optional.empty();
        }
        BffSession session = sessions.get(sessionId);
        if (session == null) {
            return Optional.empty();
        }
        Instant now = clock.instant();
        if (isExpired(session, now)) {
            sessions.remove(sessionId);
            return Optional.empty();
        }
        session.touch(now);
        return Optional.of(session);
    }

    public Optional<BffSession> peek(String sessionId) {
        return Optional.ofNullable(sessions.get(sessionId));
    }

    public synchronized RefreshOutcome refresh(String sessionId, OidcClient oidcClient) {
        BffSession session = sessions.get(sessionId);
        if (session == null) {
            return RefreshOutcome.invalid("SESSION_NOT_FOUND");
        }
        Instant now = clock.instant();
        if (isExpired(session, now)) {
            sessions.remove(sessionId);
            return RefreshOutcome.invalid("SESSION_EXPIRED");
        }
        synchronized (session) {
            String oldRefreshToken = session.refreshToken();
            try {
                OidcClient.TokenResponse rotated = oidcClient.refresh(oldRefreshToken);
                session.rotate(rotated, now);
                return RefreshOutcome.success(session);
            } catch (OidcClient.OidcClientException ex) {
                // Upstream invalid_grant after rotation means the stored token was reused/revoked.
                boolean reuse = ex.getMessage() != null && ex.getMessage().contains("invalid_grant");
                sessions.remove(sessionId);
                return RefreshOutcome.invalid(reuse ? "REFRESH_TOKEN_REUSED_OR_REVOKED" : "REFRESH_FAILED");
            }
        }
    }

    public void remove(String sessionId) {
        if (sessionId != null) {
            sessions.remove(sessionId);
        }
    }

    public boolean isExpired(BffSession session, Instant now) {
        Duration idle = properties.getSessionIdleTimeout();
        Duration absolute = properties.getSessionAbsoluteTimeout();
        return now.isAfter(session.createdAt().plus(absolute))
                || now.isAfter(session.lastAccessedAt().plus(idle));
    }

    // Package-private test hooks for deterministic timeout tests without sleeping.
    void expireIdleForTest(String sessionId) {
        BffSession session = sessions.get(sessionId);
        if (session != null) {
            session.touch(clock.instant().minus(properties.getSessionIdleTimeout()).minusSeconds(1));
        }
    }

    void expireAbsoluteForTest(String sessionId) {
        BffSession session = sessions.get(sessionId);
        if (session != null) {
            session.touch(clock.instant().minus(properties.getSessionAbsoluteTimeout()).minusSeconds(1));
        }
    }

    public record RefreshOutcome(boolean success, BffSession session, String errorCode) {
        static RefreshOutcome success(BffSession session) {
            return new RefreshOutcome(true, session, null);
        }

        static RefreshOutcome invalid(String errorCode) {
            return new RefreshOutcome(false, null, errorCode);
        }
    }
}
