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
import java.sql.Timestamp;
import java.time.Duration;
import java.time.Instant;
import java.util.Base64;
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
    private static final String INTERNAL_REF_SCOPE = "orders.internal.reference";
    private static final String INTERNAL_COMPENSATE_SCOPE = "orders.internal.compensate";
    private static final String INVOICE_CLIENT_ID = "invoice-service";
    private static final String INVOICE_CLIENT_SECRET = "invoice-local-secret";
    private static final String RECOVERY_CLIENT_ID = "saga-recovery-worker";
    private static final String RECOVERY_CLIENT_SECRET = "recovery-local-secret";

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
    static String historyAToken;
    static String historyBToken;
    static String invoiceServiceToken;
    static String sagaRecoveryToken;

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
        createClientScope(adminAccessToken, INTERNAL_REF_SCOPE);
        createClientScope(adminAccessToken, INTERNAL_COMPENSATE_SCOPE);
        createClient(adminAccessToken, AUDIENCE, true,
                List.of("orders.write", "orders.read.own", "orders.read.all"));
        createServiceClient(adminAccessToken, INVOICE_CLIENT_ID, INVOICE_CLIENT_SECRET,
                List.of(INTERNAL_REF_SCOPE));
        createServiceClient(adminAccessToken, RECOVERY_CLIENT_ID, RECOVERY_CLIENT_SECRET,
                List.of(INTERNAL_COMPENSATE_SCOPE));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_CUSTOMER_REF, "admin-pass");
        createUser(adminAccessToken, "cust_security_a", "customer-a-pass");
        createUser(adminAccessToken, "cust_security_b", "customer-b-pass");
        createUser(adminAccessToken, "cust_auditor", "auditor-pass");
        createUser(adminAccessToken, "cust_writer", "writer-pass");
        createUser(adminAccessToken, "cust_history_a", "history-a-pass");
        createUser(adminAccessToken, "cust_history_b", "history-b-pass");
        adminToken = passwordToken(AUDIENCE, ADMIN_CUSTOMER_REF, "admin-pass",
                "openid orders.write orders.read.own orders.read.all");
        customerAToken = passwordToken(AUDIENCE, "cust_security_a", "customer-a-pass",
                "openid orders.write orders.read.own");
        customerBToken = passwordToken(AUDIENCE, "cust_security_b", "customer-b-pass",
                "openid orders.write orders.read.own");
        auditorToken = passwordToken(AUDIENCE, "cust_auditor", "auditor-pass", "openid orders.read.all");
        writerOnlyToken = passwordToken(AUDIENCE, "cust_writer", "writer-pass", "openid orders.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_CUSTOMER_REF, "admin-pass", "openid");
        historyAToken = passwordToken(AUDIENCE, "cust_history_a", "history-a-pass",
                "openid orders.write orders.read.own");
        historyBToken = passwordToken(AUDIENCE, "cust_history_b", "history-b-pass",
                "openid orders.write orders.read.own");
        invoiceServiceToken = clientCredentialsToken(
                INVOICE_CLIENT_ID, INVOICE_CLIENT_SECRET, INTERNAL_REF_SCOPE);
        sagaRecoveryToken = clientCredentialsToken(
                RECOVERY_CLIENT_ID, RECOVERY_CLIENT_SECRET, INTERNAL_COMPENSATE_SCOPE);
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

    @Test
    void orderListSupportsOwnershipFiltersCursorAndHistoryTransitions() throws Exception {
        HttpResponse<String> first = postWithToken("/v1/orders", "history-idem-a1", historyAToken,
                "corr-history-a1", """
                        {"customerRef":"cust_history_a","currency":"USD",
                         "lines":[{"sku":"SKU-HIST-A1","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(201, first.statusCode(), first.body());
        String orderA1 = JsonPath.read(first.body(), "$.orderId");
        HttpResponse<String> second = postWithToken("/v1/orders", "history-idem-a2", historyAToken,
                "corr-history-a2", """
                        {"customerRef":"cust_history_a","currency":"USD",
                         "lines":[{"sku":"SKU-HIST-A2","quantity":1,"unitPriceMinor":200}]}
                        """);
        assertEquals(201, second.statusCode(), second.body());
        String orderA2 = JsonPath.read(second.body(), "$.orderId");
        HttpResponse<String> other = postWithToken("/v1/orders", "history-idem-b1", historyBToken,
                "corr-history-b1", """
                        {"customerRef":"cust_history_b","currency":"EUR",
                         "lines":[{"sku":"SKU-HIST-B1","quantity":1,"unitPriceMinor":300}]}
                        """);
        assertEquals(201, other.statusCode(), other.body());
        String orderB1 = JsonPath.read(other.body(), "$.orderId");

        HttpResponse<String> pageOne = getWithToken("/v1/orders?limit=1", historyAToken);
        assertEquals(200, pageOne.statusCode(), pageOne.body());
        assertEquals(1, ((List<?>) JsonPath.read(pageOne.body(), "$.orders")).size());
        String cursor = JsonPath.read(pageOne.body(), "$.nextCursor");
        assertNotNull(cursor);
        HttpResponse<String> pageTwo = getWithToken(
                "/v1/orders?limit=1&cursor=" + URLEncoder.encode(cursor, StandardCharsets.UTF_8),
                historyAToken);
        assertEquals(200, pageTwo.statusCode(), pageTwo.body());
        List<String> allOwnIds = List.of(
                JsonPath.read(pageOne.body(), "$.orders[0].orderId"),
                JsonPath.read(pageTwo.body(), "$.orders[0].orderId"));
        assertTrue(allOwnIds.contains(orderA1) && allOwnIds.contains(orderA2));
        assertTrue(!allOwnIds.contains(orderB1));

        HttpResponse<String> foreignFilter = getWithToken(
                "/v1/orders?customerRef=cust_history_b", historyAToken);
        assertEquals(403, foreignFilter.statusCode(), foreignFilter.body());

        HttpResponse<String> readAll = getWithToken(
                "/v1/orders?customerRef=cust_history_b", auditorToken);
        assertEquals(200, readAll.statusCode(), readAll.body());
        assertEquals(orderB1, JsonPath.read(readAll.body(), "$.orders[0].orderId"));

        HttpResponse<String> statusFilter = getWithToken(
                "/v1/orders?status=CANCELLED", historyAToken);
        assertEquals(200, statusFilter.statusCode(), statusFilter.body());
        assertEquals(0, ((List<?>) JsonPath.read(statusFilter.body(), "$.orders")).size());

        HttpResponse<String> cancelled = postWithToken("/v1/orders/" + orderA1 + "/cancel",
                "history-cancel-a1", historyAToken, "corr-history-cancel",
                "{\"reason\":\"CUSTOMER_REQUEST\"}");
        assertEquals(200, cancelled.statusCode(), cancelled.body());
        HttpResponse<String> cancelledList = getWithToken(
                "/v1/orders?status=CANCELLED", historyAToken);
        assertEquals(200, cancelledList.statusCode(), cancelledList.body());
        assertEquals(orderA1, JsonPath.read(cancelledList.body(), "$.orders[0].orderId"));

        HttpResponse<String> history = getWithToken(
                "/v1/orders/" + orderA1 + "/history", historyAToken);
        assertEquals(200, history.statusCode(), history.body());
        assertEquals(2, ((List<?>) JsonPath.read(history.body(), "$")).size());
        assertEquals("PENDING_PAYMENT", JsonPath.read(history.body(), "$[0].status"));
        assertEquals("CREATED", JsonPath.read(history.body(), "$[0].reason"));
        assertEquals("CANCELLED", JsonPath.read(history.body(), "$[1].status"));
        assertEquals("CUSTOMER_REQUEST", JsonPath.read(history.body(), "$[1].reason"));
        assertEquals("cust_history_a", JsonPath.read(history.body(), "$[0].actorRef"));

        assertEquals(403, getWithToken("/v1/orders/" + orderA1 + "/history", historyBToken).statusCode());
        assertEquals(200, getWithToken("/v1/orders/" + orderA1 + "/history", auditorToken).statusCode());
        assertEquals(400, getWithToken("/v1/orders?limit=0", historyAToken).statusCode());
        assertEquals(400, getWithToken("/v1/orders?status=NOPE", historyAToken).statusCode());
        assertEquals(400, getWithToken("/v1/orders?from=not-a-date", historyAToken).statusCode());
        assertEquals(400, getWithToken("/v1/orders?cursor=bad", historyAToken).statusCode());
        assertEquals(400, getWithToken("/v1/orders?from=2026-12-17T00:00:00Z&to=2026-12-16T00:00:00Z",
                historyAToken).statusCode());
    }

    @Test
    void internalReferenceAndCompensateEndpointsAreServiceOnlyRecordActorAndRecoverSaga() throws Exception {
        Instant now = Instant.parse("2026-12-16T12:00:00Z");
        seedOrder("ord_internal_ref_1", "PENDING_PAYMENT", "cust_internal_ref_1",
                "internal-ref-idem-1", "hash-ref-1", "corr-ref-1", now);
        seedSaga("ord_internal_ref_1", "STARTED", null, null, null, null, null, now);

        HttpResponse<String> reference = getInternal("/internal/v1/orders/ord_internal_ref_1/reference",
                invoiceServiceToken);
        assertEquals(200, reference.statusCode(), reference.body());
        assertEquals("ord_internal_ref_1", JsonPath.read(reference.body(), "$.orderId"));
        assertEquals("cust_internal_ref_1", JsonPath.read(reference.body(), "$.customerRef"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(reference.body(), "$.status"));
        assertEquals(500, ((Number) JsonPath.read(reference.body(), "$.totalAmountMinor")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM order_internal_actions
                WHERE order_id = 'ord_internal_ref_1' AND action = 'ORDER_REFERENCE_READ'
                  AND actor_ref = 'invoice-service' AND outcome = 'SUCCESS'
                """, Integer.class));

        assertEquals(401, getInternal("/internal/v1/orders/ord_internal_ref_1/reference", null).statusCode());
        assertEquals(403, getInternal("/internal/v1/orders/ord_internal_ref_1/reference", adminToken).statusCode());
        assertEquals(403, getInternal("/internal/v1/orders/ord_internal_ref_1/reference",
                sagaRecoveryToken).statusCode());
        assertEquals(401, getInternal("/internal/v1/orders/ord_internal_ref_1/reference",
                "not-a-jwt").statusCode());
        assertEquals(404, getInternal("/internal/v1/orders/ord_missing/reference",
                invoiceServiceToken).statusCode());

        // A stuck/compensating saga with no stored downstream ids recovers by controlled transition.
        seedOrder("ord_internal_comp_1", "PENDING_PAYMENT", "cust_internal_comp_1",
                "internal-comp-idem-1", "hash-comp-1", "corr-comp-1", now);
        seedSaga("ord_internal_comp_1", "COMPENSATING", null, null,
                "PAYMENT_FAILED", "PAYMENT", "previous cleanup failed", now);
        HttpResponse<String> compensated = postInternalCompensate(
                "/internal/v1/orders/ord_internal_comp_1/compensate", sagaRecoveryToken,
                "{\"reason\":\"RECOVERY_RETRY\"}", "corr-comp-recover-1");
        assertEquals(200, compensated.statusCode(), compensated.body());
        assertEquals("FAILED", JsonPath.read(compensated.body(), "$.orderStatus"));
        assertEquals("COMPENSATED", JsonPath.read(compensated.body(), "$.sagaStatus"));
        assertEquals(true, JsonPath.read(compensated.body(), "$.compensatedNow"));
        assertEquals("saga-recovery-worker", JsonPath.read(compensated.body(), "$.actorRef"));
        assertEquals("COMPENSATED", jdbcTemplate.queryForObject(
                "SELECT status FROM checkout_sagas WHERE order_id = 'ord_internal_comp_1'", String.class));
        assertEquals("FAILED", jdbcTemplate.queryForObject(
                "SELECT status FROM orders WHERE id = 'ord_internal_comp_1'", String.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'ord_internal_comp_1' AND event_type = 'orders.order.failed.v1'
                """, Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM order_internal_actions
                WHERE order_id = 'ord_internal_comp_1' AND action = 'ORDER_COMPENSATE'
                  AND actor_ref = 'saga-recovery-worker' AND reason = 'RECOVERY_RETRY'
                  AND outcome = 'COMPENSATED'
                """, Integer.class));

        HttpResponse<String> replay = postInternalCompensate(
                "/internal/v1/orders/ord_internal_comp_1/compensate", sagaRecoveryToken,
                "{\"reason\":\"RECOVERY_RETRY\"}", "corr-comp-recover-2");
        assertEquals(200, replay.statusCode(), replay.body());
        assertEquals(false, JsonPath.read(replay.body(), "$.compensatedNow"));
        assertEquals("COMPENSATED", JsonPath.read(replay.body(), "$.sagaStatus"));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM order_internal_actions
                WHERE order_id = 'ord_internal_comp_1' AND outcome = 'ALREADY_COMPENSATED'
                """, Integer.class));

        // A confirmed order must not be silently compensated through this internal endpoint.
        seedOrder("ord_internal_done_1", "CONFIRMED", "cust_internal_done_1",
                "internal-done-idem-1", "hash-done-1", "corr-done-1", now);
        seedSaga("ord_internal_done_1", "COMPLETED", "rsv_done", "pay_done",
                null, null, null, now);
        HttpResponse<String> rejected = postInternalCompensate(
                "/internal/v1/orders/ord_internal_done_1/compensate", sagaRecoveryToken,
                "{\"reason\":\"RECOVERY_RETRY\"}", "corr-done-comp-1");
        assertEquals(409, rejected.statusCode(), rejected.body());
        assertEquals("ORDER_STATE_CONFLICT", JsonPath.read(rejected.body(), "$.code"));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM order_internal_actions
                WHERE order_id = 'ord_internal_done_1' AND outcome = 'REJECTED_COMPLETED'
                """, Integer.class));

        // Scope separation and actor checks: reference caller cannot compensate; customer token cannot.
        assertEquals(403, postInternalCompensate(
                "/internal/v1/orders/ord_internal_ref_1/compensate", invoiceServiceToken,
                "{\"reason\":\"RECOVERY_RETRY\"}", "corr-scope-1").statusCode());
        assertEquals(403, postInternalCompensate(
                "/internal/v1/orders/ord_internal_ref_1/compensate", adminToken,
                "{\"reason\":\"RECOVERY_RETRY\"}", "corr-scope-2").statusCode());
        assertEquals(400, postInternalCompensate(
                "/internal/v1/orders/ord_internal_ref_1/compensate", sagaRecoveryToken,
                "{\"reason\":\"bad reason\"}", "corr-validation-1").statusCode());
        assertEquals(404, postInternalCompensate(
                "/internal/v1/orders/ord_missing/compensate", sagaRecoveryToken,
                "{\"reason\":\"RECOVERY_RETRY\"}", "corr-missing-1").statusCode());
    }

    private void seedOrder(String orderId, String status, String customerRef, String idemKey,
                           String requestHash, String correlationId, Instant now) {
        Timestamp ts = Timestamp.from(now);
        jdbcTemplate.update("""
                        INSERT INTO orders (
                            id, customer_ref, status, total_amount_minor, currency, idempotency_key,
                            request_hash, correlation_id, cancel_idempotency_key, created_at, updated_at, version
                        ) VALUES (?, ?, ?, 500, 'USD', ?, ?, ?, NULL, ?, ?, 0)
                        """,
                orderId, customerRef, status, idemKey, requestHash, correlationId, ts, ts);
    }

    private void seedSaga(String orderId, String status, String reservationId, String paymentId,
                          String failureReason, String failedStep, String lastError, Instant now) {
        Timestamp ts = Timestamp.from(now);
        jdbcTemplate.update("""
                        INSERT INTO checkout_sagas (
                            order_id, status, reservation_id, payment_id, failure_reason, failed_step,
                            last_error, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
                        """,
                orderId, status, reservationId, paymentId, failureReason, failedStep, lastError, ts, ts);
    }

    private HttpResponse<String> getInternal(String path, String token) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(10))
                .GET();
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> postInternalCompensate(
            String path, String token, String body, String correlationId) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + token)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private static void createServiceClient(
            String token, String clientId, String secret, List<String> optionalScopes)
            throws Exception {
        String scopesJson = optionalScopes.stream()
                .map(scope -> "\"" + scope + "\"")
                .collect(java.util.stream.Collectors.joining(","));
        String body = """
                {"clientId":"%s","enabled":true,"publicClient":false,
                 "secret":"%s","serviceAccountsEnabled":true,
                 "directAccessGrantsEnabled":false,"standardFlowEnabled":false,
                 "protocol":"openid-connect",
                 "optionalClientScopes":[%s],
                 "protocolMappers":[
                   {"name":"order-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}}
                 ],
                 "fullScopeAllowed":true}
                """.formatted(clientId, secret, scopesJson, AUDIENCE);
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

    private static String clientCredentialsToken(
            String clientId, String clientSecret, String scope) throws Exception {
        String basic = Base64.getEncoder().encodeToString(
                (clientId + ":" + clientSecret).getBytes(StandardCharsets.UTF_8));
        String form = "grant_type=client_credentials&scope=" + encode(scope);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/" + REALM + "/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .header("Authorization", "Basic " + basic)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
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
