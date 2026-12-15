package com.example.ecommerce.analytics;

import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class AnalyticsServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "analytics-proof";
    private static final String AUDIENCE = "analytics-service";

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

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
    static String readerToken;
    static String limitedToken;
    static String wrongAudienceToken;

    static {
        KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(command -> {
            command.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIp("127.0.0.1"), ExposedPort.tcp(8080)));
        });
        POSTGRES.start();
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String adminAccessToken = masterAdminToken();
        createRealm(adminAccessToken);
        createClientScope(adminAccessToken, "analytics.read");
        createClient(adminAccessToken, AUDIENCE, true, List.of("analytics.read"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, "analytics_reader", "reader-pass");
        createUser(adminAccessToken, "analytics_limited", "limited-pass");
        readerToken = passwordToken(AUDIENCE, "analytics_reader", "reader-pass",
                "openid analytics.read");
        limitedToken = passwordToken(AUDIENCE, "analytics_limited", "limited-pass", "openid");
        wrongAudienceToken = passwordToken("other-client", "analytics_reader", "reader-pass", "openid");
    }

    @DynamicPropertySource
    static void datasourceAndSecurityProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.security.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
        registry.add("ecommerce.security.audience", () -> AUDIENCE);
    }

    @AfterAll
    static void stopContainers() {
        KEYCLOAK.close();
        POSTGRES.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @BeforeEach
    void seedReadModels() {
        jdbcTemplate.update("DELETE FROM sales_daily");
        jdbcTemplate.update("DELETE FROM order_rate");
        jdbcTemplate.update("DELETE FROM failure_signals");
        jdbcTemplate.update("""
                INSERT INTO sales_daily (day, currency, order_count, gross_minor, updated_at)
                VALUES (DATE '2026-12-14', 'USD', 2, 5000, TIMESTAMPTZ '2026-12-14T23:00:00Z'),
                       (DATE '2026-12-15', 'USD', 3, 7500, TIMESTAMPTZ '2026-12-15T23:00:00Z'),
                       (DATE '2026-12-15', 'EUR', 1, 1000, TIMESTAMPTZ '2026-12-15T23:00:00Z')
                """);
        jdbcTemplate.update("""
                INSERT INTO order_rate (minute, order_count, updated_at)
                VALUES (TIMESTAMPTZ '2026-12-15T12:00:00Z', 1, TIMESTAMPTZ '2026-12-15T12:01:00Z'),
                       (TIMESTAMPTZ '2026-12-15T12:01:00Z', 2, TIMESTAMPTZ '2026-12-15T12:02:00Z'),
                       (TIMESTAMPTZ '2026-12-15T13:00:00Z', 5, TIMESTAMPTZ '2026-12-15T13:01:00Z')
                """);
        jdbcTemplate.update("""
                INSERT INTO failure_signals (day, source, reason_code, failure_count, updated_at)
                VALUES (DATE '2026-12-15', 'PAYMENT', 'PROVIDER_DECLINED', 2, TIMESTAMPTZ '2026-12-15T12:00:00Z'),
                       (DATE '2026-12-15', 'INVOICE', 'MAGIC_BYTES_MISMATCH', 1, TIMESTAMPTZ '2026-12-15T12:00:00Z'),
                       (DATE '2026-12-14', 'PAYMENT', 'PROVIDER_DECLINED', 1, TIMESTAMPTZ '2026-12-14T12:00:00Z')
                """);
    }

    @Test
    void readOnlyAnalyticsQueriesReturnAggregatedReadModels() throws Exception {
        HttpResponse<String> sales = get(
                "/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD");
        assertEquals(200, sales.statusCode(), sales.body());
        assertEquals(5, ((Number) JsonPath.read(sales.body(), "$.totalOrderCount")).intValue());
        assertEquals(12500, ((Number) JsonPath.read(sales.body(), "$.totalGrossMinor")).intValue());
        assertEquals(2, ((List<?>) JsonPath.read(sales.body(), "$.days")).size());
        assertEquals("2026-12-14", JsonPath.read(sales.body(), "$.days[0].day"));
        assertEquals(7500, ((Number) JsonPath.read(sales.body(), "$.days[1].grossMinor")).intValue());
        assertEquals("USD", JsonPath.read(sales.body(), "$.currency"));

        HttpResponse<String> eurSales = get(
                "/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=EUR");
        assertEquals(200, eurSales.statusCode(), eurSales.body());
        assertEquals(1, ((Number) JsonPath.read(eurSales.body(), "$.totalOrderCount")).intValue());
        assertEquals(1000, ((Number) JsonPath.read(eurSales.body(), "$.totalGrossMinor")).intValue());

        HttpResponse<String> rate = get(
                "/v1/analytics/order-rate?from=2026-12-15T12:00:00Z&to=2026-12-15T12:01:00Z");
        assertEquals(200, rate.statusCode(), rate.body());
        assertEquals(3, ((Number) JsonPath.read(rate.body(), "$.totalOrderCount")).intValue());
        assertEquals(2, ((List<?>) JsonPath.read(rate.body(), "$.buckets")).size());
        assertEquals(2, ((Number) JsonPath.read(rate.body(), "$.buckets[1].orderCount")).intValue());

        HttpResponse<String> failures = get(
                "/v1/analytics/failures?from=2026-12-14&to=2026-12-15");
        assertEquals(200, failures.statusCode(), failures.body());
        assertEquals(4, ((Number) JsonPath.read(failures.body(), "$.totalFailures")).intValue());
        assertEquals(3, ((List<?>) JsonPath.read(failures.body(), "$.signals")).size());

        HttpResponse<String> paymentFailures = get(
                "/v1/analytics/failures?from=2026-12-14&to=2026-12-15&source=payment");
        assertEquals(200, paymentFailures.statusCode(), paymentFailures.body());
        assertEquals(3, ((Number) JsonPath.read(paymentFailures.body(), "$.totalFailures")).intValue());
        assertEquals("PAYMENT", JsonPath.read(paymentFailures.body(), "$.source"));
    }

    @Test
    void emptyReadModelsReturnZeroTotals() throws Exception {
        jdbcTemplate.update("DELETE FROM sales_daily");
        HttpResponse<String> sales = get(
                "/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=GBP");
        assertEquals(200, sales.statusCode(), sales.body());
        assertEquals(0, ((Number) JsonPath.read(sales.body(), "$.totalOrderCount")).intValue());
        assertEquals(0, ((Number) JsonPath.read(sales.body(), "$.totalGrossMinor")).intValue());
        assertEquals(0, ((List<?>) JsonPath.read(sales.body(), "$.days")).size());
    }

    @Test
    void validationNoWriteEndpointsAndHealthContractsWork() throws Exception {
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/sales-summary?from=bad&to=2026-12-15&currency=USD").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-14&currency=USD").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=usd").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/failures?from=2026-12-15&to=2026-12-15&source=UNKNOWN").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/order-rate?from=2026-12-01T00:00:00Z&to=2026-12-15T00:00:00Z").body(),
                "$.code"));
        HttpResponse<String> missingParam = get("/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15");
        assertEquals(400, missingParam.statusCode(), missingParam.body());
        assertEquals("MISSING_PARAMETER", JsonPath.read(missingParam.body(), "$.code"));

        for (String method : List.of("POST", "PUT", "DELETE")) {
            HttpRequest.Builder builder = HttpRequest.newBuilder()
                    .uri(URI.create("http://localhost:" + port + "/v1/analytics/sales-summary"))
                    .header("Content-Type", "application/json")
                    .header("Authorization", "Bearer " + readerToken)
                    .timeout(Duration.ofSeconds(5));
            if ("POST".equals(method)) {
                builder.POST(HttpRequest.BodyPublishers.ofString("{}"));
            } else if ("PUT".equals(method)) {
                builder.PUT(HttpRequest.BodyPublishers.ofString("{}"));
            } else {
                builder.DELETE();
            }
            HttpResponse<String> response = client.send(builder.build(), HttpResponse.BodyHandlers.ofString());
            assertEquals(403, response.statusCode(), method + " body=" + response.body());
            assertEquals("FORBIDDEN", JsonPath.read(response.body(), "$.code"));
        }

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("analytics-service"));
        assertNotNull(live.headers().firstValue("X-Correlation-Id").orElse(null));
    }


    @Test
    void securityEnforcesJwtAudienceScopeAndKeepsAnalyticsReadOnlyBoundary() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port
                        + "/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken(
                "/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken(
                "/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> limited = getWithToken(
                "/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD", limitedToken);
        assertEquals(403, limited.statusCode(), limited.body());
        assertEquals("FORBIDDEN", JsonPath.read(limited.body(), "$.code"));

        HttpResponse<String> sales = getWithToken(
                "/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD", readerToken);
        assertEquals(200, sales.statusCode(), sales.body());
        assertEquals(12500, ((Number) JsonPath.read(sales.body(), "$.totalGrossMinor")).intValue());

        HttpResponse<String> failures = getWithToken(
                "/v1/analytics/failures?from=2026-12-14&to=2026-12-15", readerToken);
        assertEquals(200, failures.statusCode(), failures.body());
        HttpResponse<String> rate = getWithToken(
                "/v1/analytics/order-rate?from=2026-12-15T12:00:00Z&to=2026-12-15T13:00:00Z", readerToken);
        assertEquals(200, rate.statusCode(), rate.body());

        HttpResponse<String> missingParam = getWithToken(
                "/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15", readerToken);
        assertEquals(400, missingParam.statusCode(), missingParam.body());
        assertEquals("MISSING_PARAMETER", JsonPath.read(missingParam.body(), "$.code"));

        HttpResponse<String> postWithoutToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/analytics/sales-summary"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{}"))
                .build());
        assertEquals(401, postWithoutToken.statusCode(), postWithoutToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(postWithoutToken.body(), "$.code"));

        HttpResponse<String> postWithReader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/analytics/sales-summary"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + readerToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{}"))
                .build());
        assertEquals(403, postWithReader.statusCode(), postWithReader.body());
        assertEquals("FORBIDDEN", JsonPath.read(postWithReader.body(), "$.code"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private HttpResponse<String> get(String path) throws Exception {
        return getWithToken(path, readerToken);
    }

    private HttpResponse<String> getWithToken(String path, String token) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(10))
                .GET();
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return client.send(builder.build(), HttpResponse.BodyHandlers.ofString());
    }

    private static HttpResponse<String> send(HttpRequest request) throws Exception {
        try (HttpClient staticClient = HttpClient.newHttpClient()) {
            return staticClient.send(request, HttpResponse.BodyHandlers.ofString());
        }
    }
    private static String keycloakBase() {
        return "http://127.0.0.1:" + KEYCLOAK.getMappedPort(8080);
    }

    private static HttpResponse<String> sendStatic(HttpRequest request) throws Exception {
        try (HttpClient staticClient = HttpClient.newHttpClient()) {
            return staticClient.send(request, HttpResponse.BodyHandlers.ofString());
        }
    }

    private static String masterAdminToken() throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/master/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "grant_type=password&client_id=admin-cli&username=admin&password=admin"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static void createRealm(String token) throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "{\"realm\":\"" + REALM + "\",\"enabled\":true}"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClientScope(String token, String scopeName) throws Exception {
        String body = """
                {"name":"%s","description":"Analytics API scope %s","protocol":"openid-connect",
                 "attributes":{"include.in.token.scope":"true","display.on.consent.screen":"false"}}
                """.formatted(scopeName, scopeName);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/client-scopes"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClient(
            String token, String clientId, boolean withAudience, List<String> optionalScopes)
            throws Exception {
        String scopesJson = optionalScopes.stream()
                .map(scope -> "\"" + scope + "\"")
                .collect(java.util.stream.Collectors.joining(","));
        String mappers = withAudience
                ? """
                  "protocolMappers":[
                   {"name":"analytics-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}}
                  ],
                  """.formatted(AUDIENCE)
                : "";
        String body = """
                {"clientId":"%s","enabled":true,"publicClient":true,
                 "directAccessGrantsEnabled":true,"standardFlowEnabled":false,
                 "protocol":"openid-connect",
                 "optionalClientScopes":[%s],
                 %s
                 "fullScopeAllowed":true}
                """.formatted(clientId, scopesJson, mappers);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/clients"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createUser(String token, String username, String password) throws Exception {
        String body = """
                {"username":"%s","enabled":true,"email":"%s@example.invalid",
                 "firstName":"Synthetic","lastName":"User","emailVerified":true,
                 "credentials":[{"type":"password","value":"%s","temporary":false}]}
                """.formatted(username, username, password);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/users"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static String passwordToken(
            String clientId, String username, String password, String scope) throws Exception {
        String form = "grant_type=password&client_id=" + encode(clientId)
                + "&username=" + encode(username)
                + "&password=" + encode(password)
                + "&scope=" + encode(scope);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/" + REALM + "/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static String encode(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

}
