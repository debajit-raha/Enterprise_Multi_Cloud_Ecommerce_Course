package com.example.ecommerce.order;

import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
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

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.checkout.saga.enabled=false"})
class OrderServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "orders-proof";
    private static final String AUDIENCE = "order-service";
    private static final String ADMIN_CUSTOMER_REF = "cust_admin_001";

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
    static String adminToken;
    static String customerAToken;
    static String customerBToken;
    static String auditorToken;
    static String writerOnlyToken;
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
        createClientScope(adminAccessToken, "orders.write");
        createClientScope(adminAccessToken, "orders.read.own");
        createClientScope(adminAccessToken, "orders.read.all");
        createClient(adminAccessToken, AUDIENCE, true,
                List.of("orders.write", "orders.read.own", "orders.read.all"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_CUSTOMER_REF, "admin-pass");
        createUser(adminAccessToken, "cust_security_a", "customer-a-pass");
        createUser(adminAccessToken, "cust_security_b", "customer-b-pass");
        createUser(adminAccessToken, "cust_auditor", "auditor-pass");
        createUser(adminAccessToken, "cust_writer", "writer-pass");
        adminToken = passwordToken(AUDIENCE, ADMIN_CUSTOMER_REF, "admin-pass",
                "openid orders.write orders.read.own orders.read.all");
        customerAToken = passwordToken(AUDIENCE, "cust_security_a", "customer-a-pass",
                "openid orders.write orders.read.own");
        customerBToken = passwordToken(AUDIENCE, "cust_security_b", "customer-b-pass",
                "openid orders.write orders.read.own");
        auditorToken = passwordToken(AUDIENCE, "cust_auditor", "auditor-pass", "openid orders.read.all");
        writerOnlyToken = passwordToken(AUDIENCE, "cust_writer", "writer-pass", "openid orders.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_CUSTOMER_REF, "admin-pass", "openid");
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

    @Test
    void createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent() throws Exception {
        String payload = """
                {
                  "customerRef": "cust_admin_001",
                  "currency": "USD",
                  "lines": [
                    {"sku": "SKU-001", "quantity": 2, "unitPriceMinor": 1299},
                    {"sku": "SKU-002", "quantity": 1, "unitPriceMinor": 500}
                  ]
                }
                """;
        HttpResponse<String> first = post("/v1/orders", "idem-create-1", "corr-create-1", payload);
        assertEquals(201, first.statusCode(), first.body());
        assertEquals("corr-create-1", first.headers().firstValue("X-Correlation-Id").orElse(null));
        String orderId = JsonPath.read(first.body(), "$.orderId");
        assertTrue(orderId.startsWith("ord_"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(first.body(), "$.status"));
        assertEquals(3098, ((Number) JsonPath.read(first.body(), "$.totalAmountMinor")).intValue());
        assertEquals("USD", JsonPath.read(first.body(), "$.currency"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM orders WHERE id = ?", Integer.class, orderId));
        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM order_lines WHERE order_id = ?", Integer.class, orderId));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'orders.order.placed.v1'",
                Integer.class, orderId));
        String outboxPayload = jdbcTemplate.queryForObject(
                "SELECT payload::text FROM outbox WHERE aggregate_id = ?", String.class, orderId);
        assertTrue(outboxPayload.contains("orders.order.placed.v1"));
        assertTrue(outboxPayload.contains(orderId));
        assertNotNull(jdbcTemplate.queryForObject(
                "SELECT JSONB_TYPEOF(payload) FROM outbox WHERE aggregate_id = ?", String.class, orderId));

        HttpResponse<String> replay = post("/v1/orders", "idem-create-1", "corr-replay-1", payload);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(orderId, JsonPath.read(replay.body(), "$.orderId"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM orders WHERE customer_ref = 'cust_admin_001'", Integer.class));

        HttpResponse<String> conflict = post("/v1/orders", "idem-create-1", "corr-conflict-1", """
                {
                  "customerRef": "cust_admin_001",
                  "currency": "USD",
                  "lines": [{"sku": "SKU-999", "quantity": 1, "unitPriceMinor": 1}]
                }
                """);
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void getOrderAndCancelOrderWriteOutboxEventAndRespectState() throws Exception {
        HttpResponse<String> created = postWithToken("/v1/orders", "idem-cancel-1", customerAToken,
                "corr-cancel-1", """
                {
                  "customerRef": "cust_security_a",
                  "currency": "EUR",
                  "lines": [{"sku": "SKU-003", "quantity": 1, "unitPriceMinor": 1500}]
                }
                """);
        assertEquals(201, created.statusCode(), created.body());
        String orderId = JsonPath.read(created.body(), "$.orderId");

        HttpResponse<String> fetched = getWithToken("/v1/orders/" + orderId, customerAToken);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals(orderId, JsonPath.read(fetched.body(), "$.orderId"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(fetched.body(), "$.status"));

        HttpResponse<String> cancelled = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-1", customerAToken, "corr-cancel-action",
                "{\"reason\":\"CUSTOMER_REQUEST\"}");
        assertEquals(200, cancelled.statusCode(), cancelled.body());
        assertEquals("CANCELLED", JsonPath.read(cancelled.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(cancelled.body(), "$.version")).longValue());

        HttpResponse<String> replay = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-1", customerAToken, "corr-cancel-action",
                "{\"reason\":\"CUSTOMER_REQUEST\"}");
        assertEquals(200, replay.statusCode(), replay.body());
        assertEquals("CANCELLED", JsonPath.read(replay.body(), "$.status"));

        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ?", Integer.class, orderId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = ? AND event_type = 'orders.order.cancelled.v1'
                """, Integer.class, orderId));
        String cancelPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'orders.order.cancelled.v1'
                """, String.class, orderId);
        assertTrue(cancelPayload.contains("CUSTOMER_REQUEST"));

        HttpResponse<String> conflict = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-2", customerAToken, "corr-cancel-action",
                "{\"reason\":\"OTHER\"}");
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("ORDER_STATE_CONFLICT", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void validationNotFoundAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/orders"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"customerRef":"cust_admin_001","currency":"USD",
                         "lines":[{"sku":"S","quantity":1,"unitPriceMinor":1}]}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));
        assertNotNull(JsonPath.read(missingHeader.body(), "$.correlationId"));

        HttpResponse<String> invalid = post("/v1/orders", "idem-validation-1", "corr-validation-1", """
                {"customerRef":"cust_admin_001","currency":"usd","lines":[]}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> notFound = get("/v1/orders/ord_missing");
        assertEquals(404, notFound.statusCode(), notFound.body());
        assertEquals("ORDER_NOT_FOUND", JsonPath.read(notFound.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));

        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));

        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("order-service"));
    }

    @Test
    void securityEnforcesJwtAudienceScopesAndOrderOwnership() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/orders/ord_missing"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/orders/ord_missing", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/orders/ord_missing", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> customerACreated = postWithToken("/v1/orders", "secure-cust-a-1",
                customerAToken, "corr-secure-a-1", """
                        {"customerRef":"cust_security_a","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-A","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(201, customerACreated.statusCode(), customerACreated.body());
        String orderId = JsonPath.read(customerACreated.body(), "$.orderId");

        HttpResponse<String> customerAGet = getWithToken("/v1/orders/" + orderId, customerAToken);
        assertEquals(200, customerAGet.statusCode(), customerAGet.body());
        assertEquals("cust_security_a", JsonPath.read(customerAGet.body(), "$.customerRef"));

        HttpResponse<String> customerBGet = getWithToken("/v1/orders/" + orderId, customerBToken);
        assertEquals(403, customerBGet.statusCode(), customerBGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBGet.body(), "$.code"));

        HttpResponse<String> customerBCancel = postWithToken("/v1/orders/" + orderId + "/cancel",
                "secure-cust-b-cancel", customerBToken, "corr-secure-b-cancel", """
                        {"reason":"IDOR_ATTEMPT"}
                        """);
        assertEquals(403, customerBCancel.statusCode(), customerBCancel.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBCancel.body(), "$.code"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(
                getWithToken("/v1/orders/" + orderId, adminToken).body(), "$.status"));

        HttpResponse<String> customerACreateOther = postWithToken("/v1/orders", "secure-cust-a-other",
                customerAToken, "corr-secure-a-other", """
                        {"customerRef":"cust_security_b","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-OTHER","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(403, customerACreateOther.statusCode(), customerACreateOther.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerACreateOther.body(), "$.code"));

        HttpResponse<String> auditorGet = getWithToken("/v1/orders/" + orderId, auditorToken);
        assertEquals(200, auditorGet.statusCode(), auditorGet.body());
        HttpResponse<String> auditorCreate = postWithToken("/v1/orders", "secure-auditor-create",
                auditorToken, "corr-secure-auditor", """
                        {"customerRef":"cust_auditor","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-AUD","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(403, auditorCreate.statusCode(), auditorCreate.body());
        assertEquals("FORBIDDEN", JsonPath.read(auditorCreate.body(), "$.code"));

        HttpResponse<String> writerCreate = postWithToken("/v1/orders", "secure-writer-create",
                writerOnlyToken, "corr-secure-writer", """
                        {"customerRef":"cust_writer","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-WRITER","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(201, writerCreate.statusCode(), writerCreate.body());
        String writerOrderId = JsonPath.read(writerCreate.body(), "$.orderId");
        HttpResponse<String> writerGet = getWithToken("/v1/orders/" + writerOrderId, writerOnlyToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return postWithToken(path, idempotencyKey, adminToken, correlationId, body);
    }

    private HttpResponse<String> postWithToken(
            String path, String idempotencyKey, String token, String correlationId, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }


    private HttpResponse<String> get(String path) throws Exception {
        return getWithToken(path, adminToken);
    }

    private HttpResponse<String> getWithToken(String path, String token) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(10))
                .GET();
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> send(HttpRequest request) throws Exception {
        return client.send(request, HttpResponse.BodyHandlers.ofString());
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
                {"name":"%s","description":"Order API scope %s","protocol":"openid-connect",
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
                   {"name":"order-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}},
                   {"name":"customer-id","protocol":"openid-connect",
                    "protocolMapper":"oidc-usermodel-property-mapper",
                    "config":{"user.attribute":"username","claim.name":"customer_id",
                    "jsonType.label":"String","access.token.claim":"true","id.token.claim":"false"}}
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
