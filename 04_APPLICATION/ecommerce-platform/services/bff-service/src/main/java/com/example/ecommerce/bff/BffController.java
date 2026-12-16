package com.example.ecommerce.bff;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CookieValue;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.LinkedHashMap;
import java.util.Map;

@RestController
@RequestMapping("/bff")
public class BffController {
    private static final Logger log = LoggerFactory.getLogger(BffController.class);
    private final BffProperties properties;
    private final OidcClient oidcClient;
    private final LoginTransactionStore loginTransactions;
    private final SessionStore sessions;

    public BffController(
            BffProperties properties,
            OidcClient oidcClient,
            LoginTransactionStore loginTransactions,
            SessionStore sessions) {
        this.properties = properties;
        this.oidcClient = oidcClient;
        this.loginTransactions = loginTransactions;
        this.sessions = sessions;
    }

    @GetMapping("/login")
    public ResponseEntity<Void> login(@RequestParam(value = "returnTo", required = false) String returnTo) {
        LoginTransactionStore.LoginTransaction transaction = loginTransactions.start(returnTo);
        URI authorizationUri = URI.create(oidcClient.authorizationUrl(
                transaction.state(), transaction.nonce(), transaction.codeChallenge()));
        HttpHeaders headers = new HttpHeaders();
        headers.setLocation(authorizationUri);
        headers.add(HttpHeaders.SET_COOKIE, BffCookies.issue(
                BffCookies.LOGIN_COOKIE, transaction.state(), "/bff",
                properties.isCookieSecure(), properties.getLoginTransactionTimeout()));
        return new ResponseEntity<>(headers, HttpStatus.FOUND);
    }

    @GetMapping("/callback")
    public ResponseEntity<Map<String, Object>> callback(
            @RequestParam("code") String code,
            @RequestParam("state") String state,
            @CookieValue(value = BffCookies.LOGIN_COOKIE, required = false) String loginCookie) {
        if (loginCookie == null || !constantTimeEquals(loginCookie, state)) {
            throw new BffException(HttpStatus.UNAUTHORIZED, "INVALID_LOGIN_STATE",
                    "Login state or cookie is missing or does not match");
        }
        LoginTransactionStore.LoginTransaction transaction = loginTransactions.consume(state)
                .orElseThrow(() -> new BffException(HttpStatus.UNAUTHORIZED, "INVALID_LOGIN_STATE",
                        "Login transaction is missing or expired"));
        OidcClient.TokenResponse tokens;
        try {
            tokens = oidcClient.exchangeCode(code, transaction.codeVerifier());
        } catch (OidcClient.OidcClientException ex) {
            throw new BffException(HttpStatus.UNAUTHORIZED, "LOGIN_EXCHANGE_FAILED",
                    "Authorization code exchange failed (HTTP " + ex.status() + ")");
        }
        String subject = oidcClient.subjectFromUserInfo(tokens.accessToken());
        BffSession session = sessions.create(subject, tokens);
        HttpHeaders headers = new HttpHeaders();
        headers.add(HttpHeaders.SET_COOKIE, BffCookies.issue(
                BffCookies.SESSION_COOKIE, session.id(), "/bff",
                properties.isCookieSecure(), properties.getSessionAbsoluteTimeout()));
        headers.add(HttpHeaders.SET_COOKIE, BffCookies.clear(
                BffCookies.LOGIN_COOKIE, "/bff", properties.isCookieSecure()));
        return ResponseEntity.ok().headers(headers).body(sessionView(session));
    }

    @GetMapping("/session")
    public Map<String, Object> session(
            @CookieValue(value = BffCookies.SESSION_COOKIE, required = false) String sessionCookie) {
        BffSession session = requireSession(sessionCookie);
        return sessionView(session);
    }

    @PostMapping("/refresh")
    public Map<String, Object> refresh(
            @CookieValue(value = BffCookies.SESSION_COOKIE, required = false) String sessionCookie,
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrfToken) {
        BffSession session = requireSession(sessionCookie);
        requireCsrf(session, csrfToken);
        SessionStore.RefreshOutcome outcome = sessions.refresh(session.id(), oidcClient);
        if (!outcome.success()) {
            throw new BffException(HttpStatus.UNAUTHORIZED, outcome.errorCode(),
                    "Session refresh was rejected; login is required again");
        }
        return sessionView(outcome.session());
    }

    @PostMapping("/logout")
    public ResponseEntity<Map<String, Object>> logout(
            @CookieValue(value = BffCookies.SESSION_COOKIE, required = false) String sessionCookie,
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrfToken) {
        BffSession session = requireSession(sessionCookie);
        requireCsrf(session, csrfToken);
        try {
            oidcClient.revoke(session.refreshToken());
        } catch (OidcClient.OidcClientException ex) {
            // Local logout still removes server-side session; revocation retry is operational follow-up.
            log.warn("Refresh token revocation failed during logout status={}", ex.status());
        }
        sessions.remove(session.id());
        HttpHeaders headers = new HttpHeaders();
        headers.add(HttpHeaders.SET_COOKIE, BffCookies.clear(
                BffCookies.SESSION_COOKIE, "/bff", properties.isCookieSecure()));
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("loggedOut", true);
        return ResponseEntity.ok().headers(headers).body(body);
    }

    private BffSession requireSession(String sessionCookie) {
        return sessions.findValid(sessionCookie)
                .orElseThrow(() -> new BffException(HttpStatus.UNAUTHORIZED, "SESSION_REQUIRED",
                        "A valid BFF session is required"));
    }

    private void requireCsrf(BffSession session, String csrfToken) {
        if (csrfToken == null || !constantTimeEquals(csrfToken, session.csrfToken())) {
            throw new BffException(HttpStatus.FORBIDDEN, "CSRF_TOKEN_INVALID",
                    "Missing or invalid CSRF token");
        }
    }

    private Map<String, Object> sessionView(BffSession session) {
        Map<String, Object> view = new LinkedHashMap<>();
        view.put("authenticated", true);
        view.put("subject", session.subject());
        view.put("csrfToken", session.csrfToken());
        view.put("refreshCount", session.refreshCount());
        view.put("idleExpiresAt", session.lastAccessedAt().plus(properties.getSessionIdleTimeout()));
        view.put("absoluteExpiresAt", session.createdAt().plus(properties.getSessionAbsoluteTimeout()));
        return view;
    }

    private static boolean constantTimeEquals(String left, String right) {
        if (left == null || right == null) {
            return false;
        }
        return MessageDigest.isEqual(
                left.getBytes(StandardCharsets.UTF_8), right.getBytes(StandardCharsets.UTF_8));
    }
}
