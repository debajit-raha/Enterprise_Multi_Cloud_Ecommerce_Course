package com.example.ecommerce.payment;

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
import org.springframework.test.context.TestPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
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
        properties = "ecommerce.outbox.kafka.scheduling-enabled=false")
@TestPropertySource(properties = "ecommerce.payments.webhook-secret=test-webhook-secret")
class PaymentServiceIntegrationTests {
    private static final String WEBHOOK_SECRET = "test-webhook-secret";
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "payments-proof";
    private static final String AUDIENCE = "payment-service";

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
    static String readerToken;
    static String writerToken;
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
        createClientScope(adminAccessToken, "payments.read");
        createClientScope(adminAccessToken, "payments.write");
        createClient(adminAccessToken, AUDIENCE, true, List.of("payments.read", "payments.write"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, "payment_admin", "admin-pass");
        createUser(adminAccessToken, "payment_reader", "reader-pass");
        createUser(adminAccessToken, "payment_writer", "writer-pass");
        adminToken = passwordToken(AUDIENCE, "payment_admin", "admin-pass",
                "openid payments.read payments.write");
        readerToken = passwordToken(AUDIENCE, "payment_reader", "reader-pass", "openid payments.read");
        writerToken = passwordToken(AUDIENCE, "payment_writer", "writer-pass", "openid payments.write");
        wrongAudienceToken = passwordToken("other-client", "payment_admin", "admin-pass", "openid");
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
    void authorizeSaleCaptureRefundLifecycleAndIdempotencyWork() throws Exception {
        HttpResponse<String> sale = authorize("pay-idem-1", "corr-pay-1", """
                {"orderId":"ord_pay_1","amountMinor":2500,"currency":"USD",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(201, sale.statusCode(), sale.body());
        String paymentId = JsonPath.read(sale.body(), "$.paymentId");
        assertTrue(paymentId.startsWith("pay_"));
        assertEquals("CAPTURED", JsonPath.read(sale.body(), "$.status"));
        assertEquals(2500, ((Number) JsonPath.read(sale.body(), "$.amountMinor")).intValue());
        assertEquals(0, ((Number) JsonPath.read(sale.body(), "$.refundedAmountMinor")).intValue());
        assertEquals("USD", JsonPath.read(sale.body(), "$.currency"));
        assertTrue(JsonPath.read(sale.body(), "$.providerReference").toString().startsWith("prov_"));
        assertEquals("corr-pay-1", sale.headers().firstValue("X-Correlation-Id").orElse(null));

        assertEquals(2, outboxCount(paymentId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.authorized.v1'
                """, Integer.class, paymentId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));
        String authorizedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'payments.payment.authorized.v1'
                """, String.class, paymentId);
        assertTrue(authorizedPayload.contains("ord_pay_1"));
        assertTrue(authorizedPayload.contains("prov_"));

        HttpResponse<String> replay = authorize("pay-idem-1", "corr-pay-2", """
                {"orderId":"ord_pay_1","amountMinor":2500,"currency":"USD",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(paymentId, JsonPath.read(replay.body(), "$.paymentId"));
        assertEquals(2, outboxCount(paymentId));

        HttpResponse<String> conflict = authorize("pay-idem-1", "corr-pay-3", """
                {"orderId":"ord_pay_1","amountMinor":9999,"currency":"USD",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));

        HttpResponse<String> partialRefund = refund(paymentId, "ref-idem-1", "corr-ref-1",
                "{\"amountMinor\":1000,\"reason\":\"CUSTOMER_GOODWILL\"}");
        assertEquals(200, partialRefund.statusCode(), partialRefund.body());
        assertEquals("PARTIALLY_REFUNDED", JsonPath.read(partialRefund.body(), "$.status"));
        assertEquals(1000, ((Number) JsonPath.read(partialRefund.body(), "$.refundedAmountMinor")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.refunded.v1'
                """, Integer.class, paymentId));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM payment_refunds WHERE payment_id = ?", Integer.class, paymentId));

        HttpResponse<String> refundReplay = refund(paymentId, "ref-idem-1", "corr-ref-2",
                "{\"amountMinor\":1000,\"reason\":\"CUSTOMER_GOODWILL\"}");
        assertEquals(200, refundReplay.statusCode(), refundReplay.body());
        assertEquals(1000, ((Number) JsonPath.read(refundReplay.body(), "$.refundedAmountMinor")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM payment_refunds WHERE payment_id = ?", Integer.class, paymentId));

        HttpResponse<String> refundConflict = refund(paymentId, "ref-idem-1", "corr-ref-3",
                "{\"amountMinor\":500,\"reason\":\"CUSTOMER_GOODWILL\"}");
        assertEquals(409, refundConflict.statusCode(), refundConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(refundConflict.body(), "$.code"));

        HttpResponse<String> fullRemainder = refund(paymentId, "ref-idem-2", "corr-ref-4",
                "{\"amountMinor\":1500,\"reason\":\"RETURN\"}");
        assertEquals(200, fullRemainder.statusCode(), fullRemainder.body());
        assertEquals("REFUNDED", JsonPath.read(fullRemainder.body(), "$.status"));
        assertEquals(2500, ((Number) JsonPath.read(fullRemainder.body(), "$.refundedAmountMinor")).intValue());

        HttpResponse<String> overRefund = refund(paymentId, "ref-idem-3", "corr-ref-5",
                "{\"amountMinor\":1,\"reason\":\"RETURN\"}");
        assertEquals(409, overRefund.statusCode(), overRefund.body());
        assertEquals("PAYMENT_STATE_CONFLICT", JsonPath.read(overRefund.body(), "$.code"));

        HttpResponse<String> fetched = get("/v1/payments/" + paymentId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals("REFUNDED", JsonPath.read(fetched.body(), "$.status"));
    }

    @Test
    void declinedAuthorizationWritesFailedEventAndBlocksCapture() throws Exception {
        HttpResponse<String> declined = authorize("pay-idem-2", "corr-pay-declined", """
                {"orderId":"ord_pay_2","amountMinor":500,"currency":"EUR",
                 "provider":"synthetic","paymentMethodToken":"tok_declined_card"}
                """);
        assertEquals(201, declined.statusCode(), declined.body());
        String paymentId = JsonPath.read(declined.body(), "$.paymentId");
        assertEquals("FAILED", JsonPath.read(declined.body(), "$.status"));
        assertEquals("PROVIDER_DECLINED", JsonPath.read(declined.body(), "$.failureReason"));
        assertEquals(1, outboxCount(paymentId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.failed.v1'
                """, Integer.class, paymentId));
        assertEquals(0, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));

        HttpResponse<String> capture = postNoBody("/v1/payments/" + paymentId + "/capture",
                "cap-declined-1", "corr-cap-declined");
        assertEquals(409, capture.statusCode(), capture.body());
        assertEquals("PAYMENT_STATE_CONFLICT", JsonPath.read(capture.body(), "$.code"));
    }

    @Test
    void delayedCaptureTransitionsAuthorizedToCaptured() throws Exception {
        HttpResponse<String> authorized = authorize("pay-idem-3", "corr-pay-auth", """
                {"orderId":"ord_pay_3","amountMinor":1200,"currency":"GBP",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok","capture":false}
                """);
        assertEquals(201, authorized.statusCode(), authorized.body());
        String paymentId = JsonPath.read(authorized.body(), "$.paymentId");
        assertEquals("AUTHORIZED", JsonPath.read(authorized.body(), "$.status"));
        assertEquals(1, outboxCount(paymentId));

        HttpResponse<String> capture = postNoBody("/v1/payments/" + paymentId + "/capture",
                "cap-delayed-1", "corr-cap-delayed-1");
        assertEquals(200, capture.statusCode(), capture.body());
        assertEquals("CAPTURED", JsonPath.read(capture.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(capture.body(), "$.version")).longValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));

        HttpResponse<String> captureReplay = postNoBody("/v1/payments/" + paymentId + "/capture",
                "cap-delayed-2", "corr-cap-delayed-2");
        assertEquals(200, captureReplay.statusCode(), captureReplay.body());
        assertEquals("CAPTURED", JsonPath.read(captureReplay.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));
    }

    @Test
    void webhookSignatureVerificationAndDeduplicationWork() throws Exception {
        String payload = "{\"eventId\":\"evt_wh_1\",\"type\":\"payment.synthetic\"}";
        String signature = hmacSha256Hex(WEBHOOK_SECRET, payload);

        HttpResponse<String> accepted = webhook("synthetic", "evt_wh_1", signature, payload);
        assertEquals(200, accepted.statusCode(), accepted.body());
        assertEquals("ACCEPTED", JsonPath.read(accepted.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM webhook_events WHERE provider = 'synthetic' AND event_id = 'evt_wh_1'",
                Integer.class));

        HttpResponse<String> duplicate = webhook("synthetic", "evt_wh_1", signature, payload);
        assertEquals(200, duplicate.statusCode(), duplicate.body());
        assertEquals("DUPLICATE_IGNORED", JsonPath.read(duplicate.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM webhook_events WHERE provider = 'synthetic' AND event_id = 'evt_wh_1'",
                Integer.class));

        HttpResponse<String> badSignature = webhook("synthetic", "evt_wh_2", "deadbeef", payload);
        assertEquals(401, badSignature.statusCode(), badSignature.body());
        assertEquals("INVALID_WEBHOOK_SIGNATURE", JsonPath.read(badSignature.body(), "$.code"));

        HttpResponse<String> missingSignature = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/webhooks/synthetic"))
                .header("Content-Type", "application/json")
                .header("X-Provider-Event-Id", "evt_wh_3")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString(payload))
                .build());
        assertEquals(400, missingSignature.statusCode(), missingSignature.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingSignature.body(), "$.code"));
    }

    @Test
    void validationNotFoundAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/authorize"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"orderId":"ord_x","amountMinor":100,"currency":"USD",
                         "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));

        HttpResponse<String> invalid = authorize("pay-invalid-1", "corr-invalid", """
                {"orderId":"","amountMinor":0,"currency":"usd",
                 "provider":"synthetic","paymentMethodToken":"x"}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> unsupportedProvider = authorize("pay-invalid-2", "corr-invalid-2", """
                {"orderId":"ord_pay_x","amountMinor":100,"currency":"USD",
                 "provider":"real-bank","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(400, unsupportedProvider.statusCode(), unsupportedProvider.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(unsupportedProvider.body(), "$.code"));

        HttpResponse<String> notFound = get("/v1/payments/pay_missing");
        assertEquals(404, notFound.statusCode(), notFound.body());
        assertEquals("PAYMENT_NOT_FOUND", JsonPath.read(notFound.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("payment-service"));
    }

    @Test
    void securityEnforcesJwtAudienceScopesAndKeepsWebhookSignatureBoundary() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/pay_missing"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/payments/pay_missing", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/payments/pay_missing", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> writerAuthorized = authorizeWithToken("pay-sec-w-1", "corr-sec-w-1",
                writerToken, """
                        {"orderId":"ord_sec_pay_1","amountMinor":1200,"currency":"USD",
                         "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok","capture":false}
                        """);
        assertEquals(201, writerAuthorized.statusCode(), writerAuthorized.body());
        String paymentId = JsonPath.read(writerAuthorized.body(), "$.paymentId");
        assertEquals("AUTHORIZED", JsonPath.read(writerAuthorized.body(), "$.status"));

        HttpResponse<String> writerCapture = postNoBodyWithToken(
                "/v1/payments/" + paymentId + "/capture", "cap-sec-w-1", writerToken, "corr-sec-cap-1");
        assertEquals(200, writerCapture.statusCode(), writerCapture.body());
        assertEquals("CAPTURED", JsonPath.read(writerCapture.body(), "$.status"));

        HttpResponse<String> writerRefund = refundWithToken(paymentId, "ref-sec-w-1", writerToken,
                "corr-sec-ref-1", "{\"amountMinor\":200,\"reason\":\"SECURITY_TEST\"}");
        assertEquals(200, writerRefund.statusCode(), writerRefund.body());
        assertEquals("PARTIALLY_REFUNDED", JsonPath.read(writerRefund.body(), "$.status"));

        HttpResponse<String> writerGet = getWithToken("/v1/payments/" + paymentId, writerToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));

        HttpResponse<String> readerGet = getWithToken("/v1/payments/" + paymentId, readerToken);
        assertEquals(200, readerGet.statusCode(), readerGet.body());
        assertEquals("PARTIALLY_REFUNDED", JsonPath.read(readerGet.body(), "$.status"));

        HttpResponse<String> readerAuthorize = authorizeWithToken("pay-sec-r-1", "corr-sec-r-1",
                readerToken, """
                        {"orderId":"ord_sec_pay_2","amountMinor":100,"currency":"USD",
                         "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                        """);
        assertEquals(403, readerAuthorize.statusCode(), readerAuthorize.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerAuthorize.body(), "$.code"));

        HttpResponse<String> readerCapture = postNoBodyWithToken(
                "/v1/payments/" + paymentId + "/capture", "cap-sec-r-1", readerToken, "corr-sec-cap-r");
        assertEquals(403, readerCapture.statusCode(), readerCapture.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerCapture.body(), "$.code"));

        HttpResponse<String> readerRefund = refundWithToken(paymentId, "ref-sec-r-1", readerToken,
                "corr-sec-ref-r", "{\"amountMinor\":100,\"reason\":\"SECURITY_TEST\"}");
        assertEquals(403, readerRefund.statusCode(), readerRefund.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerRefund.body(), "$.code"));

        String webhookPayload = "{\"eventId\":\"evt_sec_wh_1\",\"type\":\"payment.synthetic\"}";
        String webhookSignature = hmacSha256Hex(WEBHOOK_SECRET, webhookPayload);
        HttpResponse<String> webhookOk = webhook(
                "synthetic", "evt_sec_wh_1", webhookSignature, webhookPayload);
        assertEquals(200, webhookOk.statusCode(), webhookOk.body());
        assertEquals("ACCEPTED", JsonPath.read(webhookOk.body(), "$.status"));
        HttpResponse<String> webhookBadSignature = webhook(
                "synthetic", "evt_sec_wh_2", "deadbeef", webhookPayload);
        assertEquals(401, webhookBadSignature.statusCode(), webhookBadSignature.body());
        assertEquals("INVALID_WEBHOOK_SIGNATURE", JsonPath.read(webhookBadSignature.body(), "$.code"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private HttpResponse<String> authorize(String idempotencyKey, String correlationId, String body)
            throws Exception {
        return authorizeWithToken(idempotencyKey, correlationId, adminToken, body);
    }

    private HttpResponse<String> authorizeWithToken(
            String idempotencyKey, String correlationId, String token, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/authorize"))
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

    private HttpResponse<String> refund(String paymentId, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return refundWithToken(paymentId, idempotencyKey, adminToken, correlationId, body);
    }

    private HttpResponse<String> refundWithToken(
            String paymentId, String idempotencyKey, String token, String correlationId, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/" + paymentId + "/refund"))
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

    private HttpResponse<String> postNoBody(String path, String idempotencyKey, String correlationId)
            throws Exception {
        return postNoBodyWithToken(path, idempotencyKey, adminToken, correlationId);
    }

    private HttpResponse<String> postNoBodyWithToken(
            String path, String idempotencyKey, String token, String correlationId)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.noBody());
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> webhook(String provider, String eventId, String signature, String payload)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/webhooks/" + provider))
                .header("Content-Type", "application/json")
                .header("X-Provider-Event-Id", eventId)
                .header("X-Provider-Signature", signature)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(payload))
                .build());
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

    private int outboxCount(String paymentId) {
        Integer count = jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ?", Integer.class, paymentId);
        return count == null ? 0 : count;
    }

    private static String hmacSha256Hex(String secret, String payload) throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
        byte[] raw = mac.doFinal(payload.getBytes(StandardCharsets.UTF_8));
        StringBuilder hex = new StringBuilder(raw.length * 2);
        for (byte value : raw) {
            hex.append(String.format("%02x", value));
        }
        return hex.toString();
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
                {"name":"%s","description":"Payment API scope %s","protocol":"openid-connect",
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
                   {"name":"payment-audience","protocol":"openid-connect",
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
