package com.example.ecommerce.bff;

import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.utility.DockerImageName;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.Base64;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.DEFINED_PORT,
        properties = {
                "server.port=18200",
                "ecommerce.bff.cookie-secure=false",
                "ecommerce.bff.redirect-uri=http://127.0.0.1:18200/bff/callback",
                "management.tracing.enabled=false"
        })
class BffSecurityIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "bff-proof";
    private static final String CLIENT_ID = "bff-client";
    private static final String CLIENT_SECRET = "local-bff-secret";
    private static final String BFF = "http://127.0.0.1:18200";

    private static final class KeycloakContainer extends GenericContainer<KeycloakContainer> {
        KeycloakContainer() {
            super(DockerImageName.parse(KEYCLOAK_IMAGE));
            addEnv("KC_BOOTSTRAP_ADMIN_USERNAME", "admin");
            addEnv("KC_BOOTSTRAP_ADMIN_PASSWORD", "admin");
            setCommand("start-dev");
            addExposedPort(8080);
            setWaitStrategy(Wait.forLogMessage(".*Listening on: http://0.0.0.0:8080.*", 1)
                    .withStartupTimeout(Duration.ofSeconds(120)));
        }
    }

    static KeycloakContainer KEYCLOAK = new KeycloakContainer();

    static {
        KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(command -> {
            command.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIp("127.0.0.1"), ExposedPort.tcp(8080)));
        });
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String base = keycloakBase();
        HttpClient client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(5)).build();
        String adminToken = null;
        for (int i = 0; i < 60; i++) {
            try {
                HttpResponse<String> response = client.send(HttpRequest.newBuilder()
                                .uri(URI.create(base + "/realms/master/protocol/openid-connect/token"))
                                .header("Content-Type", "application/x-www-form-urlencoded")
                                .POST(HttpRequest.BodyPublishers.ofString(
                                        "grant_type=password&client_id=admin-cli&username=admin&password=admin"))
                                .timeout(Duration.ofSeconds(10)).build(),
                        HttpResponse.BodyHandlers.ofString());
                if (response.statusCode() == 200) {
                    adminToken = new ObjectMapper().readTree(response.body()).path("access_token").asString();
                    break;
                }
            } catch (Exception ignored) {
                // Keycloak still starting.
            }
            Thread.sleep(1000);
        }
        assertNotNull(adminToken, "Keycloak admin token must be issued");
        Map<String, String> headers = Map.of("Authorization", "Bearer " + adminToken,
                "Content-Type", "application/json");
        send(client, "POST", base + "/admin/realms",
                "{\"realm\":\"" + REALM + "\",\"enabled\":true,\"sslRequired\":\"none\","
                        + "\"revokeRefreshToken\":true,\"refreshTokenMaxReuse\":0}", headers, 201, 409);
        send(client, "PUT", base + "/admin/realms/" + REALM,
                "{\"realm\":\"" + REALM + "\",\"enabled\":true,\"sslRequired\":\"none\","
                        + "\"revokeRefreshToken\":true,\"refreshTokenMaxReuse\":0}", headers, 204);
        String clientBody = """
                {"clientId":"bff-client","enabled":true,"publicClient":false,
                 "secret":"local-bff-secret","standardFlowEnabled":true,
                 "directAccessGrantsEnabled":false,"serviceAccountsEnabled":false,
                 "redirectUris":["http://127.0.0.1:18200/bff/callback"],
                 "webOrigins":["*"],"protocol":"openid-connect","fullScopeAllowed":true,
                 "attributes":{"pkce.code.challenge.method":"S256","revoke.refresh.token":"true"}}
                """;
        send(client, "POST", base + "/admin/realms/" + REALM + "/clients", clientBody, headers, 201, 409);
        String userBody = """
                {"username":"bff_user","enabled":true,"email":"bff_user@example.invalid",
                 "firstName":"Bff","lastName":"User","emailVerified":true,
                 "credentials":[{"type":"password","value":"bff-pass","temporary":false}]}
                """;
        send(client, "POST", base + "/admin/realms/" + REALM + "/users", userBody, headers, 201, 409);
    }

    private static void send(HttpClient client, String method, String url, String body,
                             Map<String, String> headers, int... expected) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder(URI.create(url))
                .timeout(Duration.ofSeconds(10))
                .method(method, body == null ? HttpRequest.BodyPublishers.noBody()
                        : HttpRequest.BodyPublishers.ofString(body));
        headers.forEach(builder::header);
        HttpResponse<String> response = client.send(builder.build(), HttpResponse.BodyHandlers.ofString());
        for (int status : expected) {
            if (response.statusCode() == status) {
                return;
            }
        }
        throw new AssertionError(method + " " + url + " -> " + response.statusCode() + ": " + response.body());
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("ecommerce.bff.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
    }

    @AfterAll
    static void stopContainer() {
        KEYCLOAK.close();
    }

    @Autowired
    SessionStore sessionStore;

    private final HttpClient http = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .followRedirects(HttpClient.Redirect.NEVER)
            .build();
    private final ObjectMapper mapper = new ObjectMapper();

    @Test
    void authorizationCodePkceCreatesHttpOnlySessionAndNeverExposesTokens() throws Exception {
        LoginResult login = login();
        assertEquals("bff_user", login.subject());
        assertNotNull(login.csrfToken());
        BffSession serverSession = sessionStore.peek(login.sessionId()).orElseThrow();
        assertNotNull(serverSession.accessToken());
        assertNotNull(serverSession.refreshToken());
        // Cookie attributes: HttpOnly + SameSite=Lax + Path=/bff (Secure enabled in production config).
        assertTrue(login.sessionSetCookie().contains("HttpOnly"), login.sessionSetCookie());
        assertTrue(login.sessionSetCookie().contains("SameSite=Lax"), login.sessionSetCookie());
        assertTrue(login.sessionSetCookie().contains("Path=/bff"), login.sessionSetCookie());
        assertTrue(BffCookies.issue("BFF_SESSION", "x", "/bff", true, Duration.ofMinutes(5)).contains("; Secure"));
        // Login redirect used PKCE S256 and state.
        assertTrue(login.authorizationUrl().contains("code_challenge_method=S256"), login.authorizationUrl());
        assertTrue(login.authorizationUrl().contains("code_challenge="), login.authorizationUrl());
        // Session response contains no raw tokens.
        HttpResponse<String> session = get("/bff/session", login.cookies());
        assertEquals(200, session.statusCode(), session.body());
        JsonNode body = mapper.readTree(session.body());
        assertFalse(session.body().contains("access_token"));
        assertFalse(session.body().contains("refresh_token"));
        assertFalse(session.body().contains(serverSession.accessToken()));
        assertFalse(session.body().contains(serverSession.refreshToken()));
        assertEquals("bff_user", body.path("subject").asString());
        assertEquals(login.csrfToken(), body.path("csrfToken").asString());
        assertEquals(0, body.path("refreshCount").asInt());
    }

    @Test
    void refreshRequiresCsrfRotatesTokensDetectsReuseAndEnforcesTimeouts() throws Exception {
        LoginResult login = login();
        String oldRefreshToken = sessionStore.peek(login.sessionId()).orElseThrow().refreshToken();
        assertEquals(403, post("/bff/refresh", login.cookies(), null, null).statusCode());
        assertEquals(403, post("/bff/refresh", login.cookies(), login.csrfToken(), "wrong").statusCode());
        Map<String, String> csrf = Map.of("X-CSRF-Token", login.csrfToken());
        HttpResponse<String> refresh1 = post("/bff/refresh", login.cookies(), login.csrfToken(), null);
        assertEquals(200, refresh1.statusCode(), refresh1.body());
        assertEquals(1, mapper.readTree(refresh1.body()).path("refreshCount").asInt());
        String newRefreshToken = sessionStore.peek(login.sessionId()).orElseThrow().refreshToken();
        assertNotEquals(oldRefreshToken, newRefreshToken);
        HttpResponse<String> refresh2 = post("/bff/refresh", login.cookies(), login.csrfToken(), null);
        assertEquals(200, refresh2.statusCode(), refresh2.body());
        assertEquals(2, mapper.readTree(refresh2.body()).path("refreshCount").asInt());
        // Simulate replay of a rotated-out token stored server-side; Keycloak revokes the session on
        // refresh-token reuse and BFF invalidates the local session on invalid_grant.
        BffSession session = sessionStore.peek(login.sessionId()).orElseThrow();
        session.replaceRefreshTokenForReuseTest(oldRefreshToken);
        HttpResponse<String> reuse = post("/bff/refresh", login.cookies(), login.csrfToken(), null);
        assertEquals(401, reuse.statusCode(), reuse.body());
        assertEquals("REFRESH_TOKEN_REUSED_OR_REVOKED", mapper.readTree(reuse.body()).path("code").asString());
        assertEquals(401, get("/bff/session", login.cookies()).statusCode());
        HttpResponse<String> directOld = keycloakRefresh(oldRefreshToken);
        assertEquals(400, directOld.statusCode(), directOld.body());
        assertTrue(directOld.body().contains("invalid_grant"), directOld.body());

        LoginResult idleLogin = login();
        sessionStore.expireIdleForTest(idleLogin.sessionId());
        assertEquals(401, get("/bff/session", idleLogin.cookies()).statusCode());

        LoginResult absoluteLogin = login();
        sessionStore.expireAbsoluteForTest(absoluteLogin.sessionId());
        assertEquals(401, get("/bff/session", absoluteLogin.cookies()).statusCode());
        assertTrue(csrf.containsKey("X-CSRF-Token"));
    }

    @Test
    void logoutRequiresCsrfRevokesRefreshTokenAndClearsCookie() throws Exception {
        LoginResult login = login();
        String refreshToken = sessionStore.peek(login.sessionId()).orElseThrow().refreshToken();
        assertEquals(403, post("/bff/logout", login.cookies(), null, null).statusCode());
        HttpResponse<String> logout = post("/bff/logout", login.cookies(), login.csrfToken(), null);
        assertEquals(200, logout.statusCode(), logout.body());
        assertTrue(mapper.readTree(logout.body()).path("loggedOut").asBoolean());
        String clearCookie = logout.headers().allValues("set-cookie").stream()
                .filter(value -> value.startsWith("BFF_SESSION=")).findFirst().orElse("");
        assertTrue(clearCookie.contains("Max-Age=0"), clearCookie);
        assertTrue(clearCookie.contains("HttpOnly"), clearCookie);
        assertEquals(401, get("/bff/session", login.cookies()).statusCode());
        assertTrue(sessionStore.peek(login.sessionId()).isEmpty());
        assertEquals(400, keycloakRefresh(refreshToken).statusCode());
    }

    private HttpResponse<String> keycloakRefresh(String refreshToken) throws Exception {
        String basic = Base64.getEncoder().encodeToString(
                (CLIENT_ID + ":" + CLIENT_SECRET).getBytes(StandardCharsets.UTF_8));
        return http.send(HttpRequest.newBuilder()
                        .uri(URI.create(keycloakBase() + "/realms/" + REALM + "/protocol/openid-connect/token"))
                        .header("Authorization", "Basic " + basic)
                        .header("Content-Type", "application/x-www-form-urlencoded")
                        .POST(HttpRequest.BodyPublishers.ofString(
                                "grant_type=refresh_token&refresh_token=" + enc(refreshToken)))
                        .timeout(Duration.ofSeconds(10)).build(),
                HttpResponse.BodyHandlers.ofString());
    }

    private LoginResult login() throws Exception {
        Map<String, String> cookies = new LinkedHashMap<>();
        HttpResponse<String> start = http.send(HttpRequest.newBuilder()
                .uri(URI.create(BFF + "/bff/login?returnTo=/"))
                .GET().timeout(Duration.ofSeconds(10)).build(), HttpResponse.BodyHandlers.ofString());
        assertEquals(302, start.statusCode(), start.body());
        storeCookies(start, cookies);
        String authUrl = start.headers().firstValue("location").orElseThrow();
        String location = authUrl;
        String html = null;
        for (int i = 0; i < 6; i++) {
            HttpResponse<String> page = http.send(HttpRequest.newBuilder()
                    .uri(URI.create(location))
                    .header("Cookie", cookieHeader(cookies))
                    .GET().timeout(Duration.ofSeconds(10)).build(), HttpResponse.BodyHandlers.ofString());
            storeCookies(page, cookies);
            if (page.statusCode() == 302) {
                location = page.headers().firstValue("location").orElseThrow();
                if (location.startsWith("/")) {
                    location = keycloakBase() + location;
                }
                continue;
            }
            assertEquals(200, page.statusCode(), page.body());
            html = page.body();
            break;
        }
        assertNotNull(html, "Keycloak login page must render");
        Matcher actionMatcher = Pattern.compile("action=\"([^\"]+)\"").matcher(html);
        assertTrue(actionMatcher.find(), "Login form action missing");
        String action = htmlUnescape(actionMatcher.group(1));
        Map<String, String> form = new LinkedHashMap<>();
        Matcher inputMatcher = Pattern.compile("<input\\b[^>]*>").matcher(html);
        while (inputMatcher.find()) {
            String tag = inputMatcher.group();
            String name = attr(tag, "name");
            String value = attr(tag, "value");
            if (name != null && value != null && !"username".equals(name) && !"password".equals(name)) {
                form.put(name, htmlUnescape(value));
            }
        }
        form.put("username", "bff_user");
        form.put("password", "bff-pass");
        String formBody = form.entrySet().stream()
                .map(e -> enc(e.getKey()) + "=" + enc(e.getValue()))
                .reduce((a, b) -> a + "&" + b).orElse("");
        HttpResponse<String> submitted = http.send(HttpRequest.newBuilder()
                .uri(URI.create(action))
                .header("Cookie", cookieHeader(cookies))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .POST(HttpRequest.BodyPublishers.ofString(formBody))
                .timeout(Duration.ofSeconds(10)).build(), HttpResponse.BodyHandlers.ofString());
        storeCookies(submitted, cookies);
        assertEquals(302, submitted.statusCode(), submitted.body());
        String callback = submitted.headers().firstValue("location").orElseThrow();
        HttpResponse<String> callbackResponse = http.send(HttpRequest.newBuilder()
                .uri(URI.create(callback))
                .header("Cookie", cookieHeader(cookies))
                .GET().timeout(Duration.ofSeconds(10)).build(), HttpResponse.BodyHandlers.ofString());
        storeCookies(callbackResponse, cookies);
        assertEquals(200, callbackResponse.statusCode(), callbackResponse.body());
        JsonNode session = mapper.readTree(callbackResponse.body());
        String sessionCookieHeader = callbackResponse.headers().allValues("set-cookie").stream()
                .filter(value -> value.startsWith("BFF_SESSION=")).findFirst().orElseThrow();
        String sessionId = cookies.get("BFF_SESSION");
        return new LoginResult(new LinkedHashMap<>(cookies), sessionId,
                session.path("csrfToken").asString(), session.path("subject").asString(),
                sessionCookieHeader, authUrl);
    }

    private HttpResponse<String> get(String path, Map<String, String> cookies) throws Exception {
        return http.send(HttpRequest.newBuilder()
                .uri(URI.create(BFF + path))
                .header("Cookie", cookieHeader(cookies))
                .GET().timeout(Duration.ofSeconds(10)).build(), HttpResponse.BodyHandlers.ofString());
    }

    private HttpResponse<String> post(String path, Map<String, String> cookies,
                                      String csrfToken, String wrongCsrf) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create(BFF + path))
                .header("Cookie", cookieHeader(cookies))
                .POST(HttpRequest.BodyPublishers.noBody())
                .timeout(Duration.ofSeconds(10));
        if (csrfToken != null) {
            builder.header("X-CSRF-Token", wrongCsrf != null ? wrongCsrf : csrfToken);
        }
        return http.send(builder.build(), HttpResponse.BodyHandlers.ofString());
    }

    private static void storeCookies(HttpResponse<String> response, Map<String, String> cookies) {
        for (String header : response.headers().allValues("set-cookie")) {
            int semi = header.indexOf(';');
            String pair = semi >= 0 ? header.substring(0, semi) : header;
            int eq = pair.indexOf('=');
            if (eq <= 0) {
                continue;
            }
            String name = pair.substring(0, eq).trim();
            String value = pair.substring(eq + 1).trim();
            if (value.isEmpty() || header.contains("Max-Age=0")) {
                cookies.remove(name);
            } else {
                cookies.put(name, value);
            }
        }
    }

    private static String cookieHeader(Map<String, String> cookies) {
        return cookies.entrySet().stream()
                .map(e -> e.getKey() + "=" + e.getValue())
                .reduce((a, b) -> a + "; " + b).orElse("");
    }

    private static String attr(String tag, String name) {
        Matcher matcher = Pattern.compile(name + "=\"([^\"]*)\"").matcher(tag);
        return matcher.find() ? matcher.group(1) : null;
    }

    private static String htmlUnescape(String value) {
        return value.replace("&amp;", "&").replace("&quot;", "\"")
                .replace("&#x2F;", "/").replace("&#47;", "/").replace("&lt;", "<").replace("&gt;", ">");
    }

    private static String keycloakBase() {
        return "http://127.0.0.1:" + KEYCLOAK.getMappedPort(8080);
    }

    private static String enc(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

    private record LoginResult(Map<String, String> cookies, String sessionId, String csrfToken,
                               String subject, String sessionSetCookie, String authorizationUrl) {
    }
}
