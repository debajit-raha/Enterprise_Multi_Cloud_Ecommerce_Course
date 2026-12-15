package com.example.ecommerce.audit;

import com.example.ecommerce.audit.domain.AuditRecord;
import com.example.ecommerce.audit.domain.IngestionResult;
import com.example.ecommerce.audit.service.AuditService;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.dao.DataAccessException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class AuditServiceIntegrationTests {
    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

    static {
        POSTGRES.start();
    }

    @DynamicPropertySource
    static void datasourceProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
    }

    @AfterAll
    static void stopPostgres() {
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
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write\"}"))
                .build());
        assertEquals(405, postAttempt.statusCode(), postAttempt.body());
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
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
    }

    private HttpResponse<String> send(HttpRequest request) throws Exception {
        return client.send(request, HttpResponse.BodyHandlers.ofString());
    }
}
