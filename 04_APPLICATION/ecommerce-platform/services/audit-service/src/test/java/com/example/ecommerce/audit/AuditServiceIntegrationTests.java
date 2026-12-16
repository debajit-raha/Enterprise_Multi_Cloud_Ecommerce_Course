package com.example.ecommerce.audit;

import com.example.ecommerce.audit.domain.AuditRecord;
import com.example.ecommerce.audit.domain.IngestionResult;
import com.example.ecommerce.audit.service.AuditService;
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
import org.springframework.dao.DataAccessException;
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
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"ecommerce.audit.consumer.scheduling-enabled=false", "ecommerce.audit.archive.scheduling-enabled=false"})
class AuditServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "audit-proof";
    private static final String AUDIENCE = "audit-service";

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
        createClientScope(adminAccessToken, "audit.read");
        createClient(adminAccessToken, AUDIENCE, true, List.of("audit.read"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, "audit_reader", "reader-pass");
        createUser(adminAccessToken, "audit_limited", "limited-pass");
        readerToken = passwordToken(AUDIENCE, "audit_reader", "reader-pass", "openid audit.read");
        limitedToken = passwordToken(AUDIENCE, "audit_limited", "limited-pass", "openid");
        wrongAudienceToken = passwordToken("other-client", "audit_reader", "reader-pass", "openid");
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
    private AuditService auditService;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void ingestionIsIdempotentAndQueryApiSupportsFiltersAndCursorPagination() throws Exception {
        String eventOne = eventJson("evt_audit_1", "orders.order.placed.v1",
                "2026-12-15T10:00:00Z", "ord_audit_1", "corr_audit_1");
        IngestionResult first = auditService.ingest(eventOne);
        assertEquals("INGESTED", first.status());
        assertTrue(first.recordId().startsWith("aud_"));

        IngestionResult duplicate = auditService.ingest(eventOne);
        assertEquals("DUPLICATE_IGNORED", duplicate.status());
        assertEquals(first.recordId(), duplicate.recordId());
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_records WHERE event_id = 'evt_audit_1'", Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_event_dedup WHERE event_id = 'evt_audit_1'", Integer.class));

        IngestionResult second = auditService.ingest(eventJson("evt_audit_2", "orders.order.confirmed.v1",
                "2026-12-15T11:00:00Z", "ord_audit_1", "corr_audit_2"));
        assertEquals("INGESTED", second.status());
        IngestionResult other = auditService.ingest(eventJson("evt_audit_3", "payments.payment.captured.v1",
                "2026-12-15T12:00:00Z", "ord_audit_2", "corr_audit_3"));
        assertEquals("INGESTED", other.status());

        HttpResponse<String> pageOne = get("/v1/audit/records?aggregateId=ord_audit_1&limit=1");
        assertEquals(200, pageOne.statusCode(), pageOne.body());
        assertEquals(1, ((java.util.List<?>) JsonPath.read(pageOne.body(), "$.records")).size());
        assertEquals("evt_audit_2", JsonPath.read(pageOne.body(), "$.records[0].eventId"));
        String cursor = JsonPath.read(pageOne.body(), "$.nextCursor");
        assertNotNull(cursor);

        HttpResponse<String> pageTwo = get("/v1/audit/records?aggregateId=ord_audit_1&limit=1&cursor=" + cursor);
        assertEquals(200, pageTwo.statusCode(), pageTwo.body());
        assertEquals("evt_audit_1", JsonPath.read(pageTwo.body(), "$.records[0].eventId"));
        assertNull(JsonPath.read(pageTwo.body(), "$.nextCursor"));

        HttpResponse<String> filtered = get(
                "/v1/audit/records?eventType=payments.payment.captured.v1&from=2026-12-15T11:30:00Z&to=2026-12-15T13:00:00Z");
        assertEquals(200, filtered.statusCode(), filtered.body());
        assertEquals(1, ((java.util.List<?>) JsonPath.read(filtered.body(), "$.records")).size());
        assertEquals("evt_audit_3", JsonPath.read(filtered.body(), "$.records[0].eventId"));
        assertEquals("ord_audit_2", JsonPath.read(filtered.body(), "$.records[0].aggregateId"));
        assertEquals("value-1", JsonPath.read(filtered.body(), "$.records[0].payload.proof"));

        HttpResponse<String> one = get("/v1/audit/records/" + first.recordId());
        assertEquals(200, one.statusCode(), one.body());
        assertEquals("evt_audit_1", JsonPath.read(one.body(), "$.eventId"));
        assertEquals("orders.order.placed.v1", JsonPath.read(one.body(), "$.eventType"));
        assertEquals("corr_audit_1", JsonPath.read(one.body(), "$.correlationId"));

        AuditRecord stored = auditService.getRecord(first.recordId());
        assertEquals(first.recordId(), stored.id());
        assertEquals("evt_audit_1", stored.eventId());
    }

    @Test
    void auditRecordsAreAppendOnlyAtDatabaseLevel() throws Exception {
        IngestionResult result = auditService.ingest(eventJson("evt_append_1", "invoices.invoice.processed.v1",
                "2026-12-15T13:00:00Z", "inv_audit_1", "corr_append_1"));
        String recordId = result.recordId();

        assertThrows(DataAccessException.class, () -> jdbcTemplate.update(
                "UPDATE audit_records SET aggregate_id = 'tampered' WHERE id = ?", recordId));
        assertThrows(DataAccessException.class, () -> jdbcTemplate.update(
                "DELETE FROM audit_records WHERE id = ?", recordId));
        assertThrows(DataAccessException.class, () -> jdbcTemplate.execute("TRUNCATE TABLE audit_records"));

        assertEquals("inv_audit_1", jdbcTemplate.queryForObject(
                "SELECT aggregate_id FROM audit_records WHERE id = ?", String.class, recordId));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_records WHERE aggregate_id = 'tampered'", Integer.class));
    }

    @Test
    void validationCursorErrorsNoWriteEndpointAndHealthContractsWork() throws Exception {
        assertThrows(IllegalArgumentException.class, () -> auditService.ingest("not-json"));
        assertThrows(IllegalArgumentException.class, () -> auditService.ingest("""
                {"eventId":"evt_bad","eventType":"x","occurredAt":"not-a-time","producer":"p",
                 "aggregateType":"A","aggregateId":"a","correlationId":"c","schemaSubject":"s"}
                """));
        assertThrows(IllegalArgumentException.class, () -> auditService.ingest("""
                {"eventId":"","eventType":"x","occurredAt":"2026-12-15T10:00:00Z","producer":"p",
                 "aggregateType":"A","aggregateId":"a","correlationId":"c","schemaSubject":"s"}
                """));

        HttpResponse<String> badCursor = get("/v1/audit/records?cursor=bm90LWEtY3Vyc29y");
        assertEquals(400, badCursor.statusCode(), badCursor.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badCursor.body(), "$.code"));

        HttpResponse<String> badFrom = get("/v1/audit/records?from=not-a-time");
        assertEquals(400, badFrom.statusCode(), badFrom.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badFrom.body(), "$.code"));

        HttpResponse<String> badLimit = get("/v1/audit/records?limit=0");
        assertEquals(400, badLimit.statusCode(), badLimit.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badLimit.body(), "$.code"));

        HttpResponse<String> missing = get("/v1/audit/records/aud_missing");
        assertEquals(404, missing.statusCode(), missing.body());
        assertEquals("AUDIT_RECORD_NOT_FOUND", JsonPath.read(missing.body(), "$.code"));

        HttpResponse<String> postAttempt = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/audit/records"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + readerToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write\"}"))
                .build());
        assertEquals(403, postAttempt.statusCode(), postAttempt.body());
        assertEquals("FORBIDDEN", JsonPath.read(postAttempt.body(), "$.code"));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_records WHERE event_id = 'evt_http_write'", Integer.class));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("audit-service"));
        assertFalse(live.body().isBlank());
    }


    @Test
    void securityEnforcesJwtAudienceScopeAndKeepsAuditReadOnlyBoundary() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/audit/records"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/audit/records", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/audit/records", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> limited = getWithToken("/v1/audit/records", limitedToken);
        assertEquals(403, limited.statusCode(), limited.body());
        assertEquals("FORBIDDEN", JsonPath.read(limited.body(), "$.code"));

        HttpResponse<String> reader = getWithToken("/v1/audit/records?limit=5", readerToken);
        assertEquals(200, reader.statusCode(), reader.body());
        assertNotNull(JsonPath.read(reader.body(), "$.records"));

        HttpResponse<String> missing = getWithToken("/v1/audit/records/aud_missing", readerToken);
        assertEquals(404, missing.statusCode(), missing.body());
        assertEquals("AUDIT_RECORD_NOT_FOUND", JsonPath.read(missing.body(), "$.code"));

        HttpResponse<String> postWithoutToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/audit/records"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write_anon\"}"))
                .build());
        assertEquals(401, postWithoutToken.statusCode(), postWithoutToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(postWithoutToken.body(), "$.code"));

        HttpResponse<String> postWithReader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/audit/records"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + readerToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write_reader\"}"))
                .build());
        assertEquals(403, postWithReader.statusCode(), postWithReader.body());
        assertEquals("FORBIDDEN", JsonPath.read(postWithReader.body(), "$.code"));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_records WHERE event_id IN ('evt_http_write_anon','evt_http_write_reader')",
                Integer.class));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private static String eventJson(
            String eventId, String eventType, String occurredAt, String aggregateId, String correlationId) {
        return """
                {
                  "eventId": "%s",
                  "eventType": "%s",
                  "eventVersion": 1,
                  "occurredAt": "%s",
                  "producer": "order-service",
                  "aggregateType": "Order",
                  "aggregateId": "%s",
                  "correlationId": "%s",
                  "causationId": null,
                  "traceparent": null,
                  "schemaSubject": "ecom.orders.v1-%s-value",
                  "payload": {"proof": "value-1", "aggregateId": "%s"}
                }
                """.formatted(eventId, eventType, occurredAt, aggregateId, correlationId, eventType, aggregateId);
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
                {"name":"%s","description":"Audit API scope %s","protocol":"openid-connect",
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
                   {"name":"audit-audience","protocol":"openid-connect",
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
