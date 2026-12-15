package com.example.ecommerce.notification;

import com.example.ecommerce.notification.domain.NotificationIngestionResult;
import com.example.ecommerce.notification.domain.NotificationPage;
import com.example.ecommerce.notification.service.NotificationService;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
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
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class NotificationServiceIntegrationTests {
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
    private NotificationService notificationService;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void confirmedOrderSendsNotificationIsIdempotentAndQueryWorks() throws Exception {
        assertEquals(4, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_contacts", Integer.class));

        String eventJson = eventJson("evt_ntf_1", "orders.order.confirmed.v1",
                "2026-12-15T10:00:00Z", "Order", "ord_ntf_1", "corr_ntf_1", "cust_synthetic_001");
        NotificationIngestionResult first = notificationService.ingest(eventJson);
        assertEquals("SENT", first.status());
        assertNotNull(first.notificationId());
        assertTrue(first.notificationId().startsWith("ntf_"));

        NotificationIngestionResult duplicate = notificationService.ingest(eventJson);
        assertEquals("DUPLICATE_IGNORED", duplicate.status());
        assertEquals(first.notificationId(), duplicate.notificationId());
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_attempts WHERE event_id = 'evt_ntf_1'", Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = ? AND event_type = 'notifications.notification.sent.v1'
                """, Integer.class, first.notificationId()));

        NotificationIngestionResult second = notificationService.ingest(eventJson("evt_ntf_2",
                "payments.payment.failed.v1", "2026-12-15T11:00:00Z", "Payment", "pay_ntf_1",
                "corr_ntf_2", "cust_synthetic_002"));
        assertEquals("SENT", second.status());

        HttpResponse<String> one = get("/v1/notifications/" + first.notificationId());
        assertEquals(200, one.statusCode(), one.body());
        assertEquals("SENT", JsonPath.read(one.body(), "$.status"));
        assertEquals("EMAIL", JsonPath.read(one.body(), "$.channel"));
        assertEquals("ORDER_CONFIRMED", JsonPath.read(one.body(), "$.templateRef"));
        assertEquals("cust_synthetic_001", JsonPath.read(one.body(), "$.targetRef"));
        assertFalse(one.body().contains("example.invalid"));
        assertFalse(one.body().contains("customer-001"));

        HttpResponse<String> sentPage = get("/v1/notifications?status=SENT&limit=1");
        assertEquals(200, sentPage.statusCode(), sentPage.body());
        assertEquals(1, ((List<?>) JsonPath.read(sentPage.body(), "$.notifications")).size());
        String cursor = JsonPath.read(sentPage.body(), "$.nextCursor");
        assertNotNull(cursor);

        HttpResponse<String> sentPageTwo = get("/v1/notifications?status=SENT&limit=1&cursor=" + cursor);
        assertEquals(200, sentPageTwo.statusCode(), sentPageTwo.body());
        assertEquals(1, ((List<?>) JsonPath.read(sentPageTwo.body(), "$.notifications")).size());
        assertNull(JsonPath.read(sentPageTwo.body(), "$.nextCursor"));

        HttpResponse<String> filtered = get(
                "/v1/notifications?from=2026-12-15T00:00:00Z&to=2027-01-01T00:00:00Z&limit=20");
        assertEquals(200, filtered.statusCode(), filtered.body());
        List<String> filteredEventIds = JsonPath.read(filtered.body(), "$.notifications[*].eventId");
        assertTrue(filteredEventIds.contains("evt_ntf_1"));
        assertTrue(filteredEventIds.contains("evt_ntf_2"));

        NotificationPage page = notificationService.search("SENT", null, null, 1, null);
        assertEquals(1, page.attempts().size());
        assertNotNull(page.nextCursor());
    }

    @Test
    void failuresAndUnsupportedEventsAreHandledWithoutLeakingEmail() throws Exception {
        assertEquals("IGNORED_UNSUPPORTED_EVENT", notificationService.ingest(eventJson("evt_ntf_unsupported",
                "catalog.product.created.v1", "2026-12-15T12:00:00Z", "Product", "prd_1",
                "corr_unsupported", "cust_synthetic_001")).status());
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_attempts WHERE event_id = 'evt_ntf_unsupported'",
                Integer.class));

        NotificationIngestionResult missing = notificationService.ingest(eventJson("evt_ntf_missing",
                "orders.order.cancelled.v1", "2026-12-15T12:10:00Z", "Order", "ord_missing",
                "corr_missing", "cust_unknown"));
        assertEquals("FAILED", missing.status());
        assertEquals("CONTACT_NOT_FOUND", JsonPath.read(
                get("/v1/notifications/" + missing.notificationId()).body(), "$.failureReason"));

        NotificationIngestionResult disabled = notificationService.ingest(eventJson("evt_ntf_disabled",
                "invoices.invoice.processed.v1", "2026-12-15T12:20:00Z", "Invoice", "inv_disabled",
                "corr_disabled", "cust_synthetic_disabled"));
        assertEquals("FAILED", disabled.status());
        assertEquals("CONTACT_DISABLED", JsonPath.read(
                get("/v1/notifications/" + disabled.notificationId()).body(), "$.failureReason"));

        NotificationIngestionResult bounced = notificationService.ingest(eventJson("evt_ntf_bounce",
                "payments.payment.failed.v1", "2026-12-15T12:30:00Z", "Payment", "pay_bounce",
                "corr_bounce", "cust_synthetic_bounce"));
        assertEquals("FAILED", bounced.status());
        assertEquals("PROVIDER_REJECTED", JsonPath.read(
                get("/v1/notifications/" + bounced.notificationId()).body(), "$.failureReason"));

        for (String notificationId : List.of(missing.notificationId(),
                disabled.notificationId(), bounced.notificationId())) {
            assertEquals(1, jdbcTemplate.queryForObject("""
                    SELECT count(*) FROM outbox
                    WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                    """, Integer.class, notificationId));
            String payload = jdbcTemplate.queryForObject("""
                    SELECT payload::text FROM outbox
                    WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                    """, String.class, notificationId);
            assertFalse(payload.contains("example.invalid"));
            assertFalse(payload.contains("customer-001"));
        }
        String bouncedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                """, String.class, bounced.notificationId());
        assertTrue(bouncedPayload.contains("PROVIDER_REJECTED"));

        NotificationIngestionResult replay = notificationService.ingest(eventJson("evt_ntf_bounce",
                "payments.payment.failed.v1", "2026-12-15T12:30:00Z", "Payment", "pay_bounce",
                "corr_bounce", "cust_synthetic_bounce"));
        assertEquals("DUPLICATE_IGNORED", replay.status());
        assertEquals(bounced.notificationId(), replay.notificationId());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                """, Integer.class, bounced.notificationId()));

        HttpResponse<String> failedOnly = get("/v1/notifications?status=FAILED&limit=20");
        assertEquals(200, failedOnly.statusCode(), failedOnly.body());
        assertEquals(3, ((List<?>) JsonPath.read(failedOnly.body(), "$.notifications")).size());
    }

    @Test
    void validationCursorErrorsNoWriteEndpointAndHealthContractsWork() throws Exception {
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("not-json"));
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("""
                {"eventId":"","eventType":"orders.order.confirmed.v1","occurredAt":"2026-12-15T10:00:00Z",
                 "aggregateType":"Order","aggregateId":"ord_1","correlationId":"c","payload":{}}
                """));
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("""
                {"eventId":"evt_no_ref","eventType":"orders.order.confirmed.v1",
                 "occurredAt":"2026-12-15T10:00:00Z","aggregateType":"Order","aggregateId":"ord_1",
                 "correlationId":"c","payload":{}}
                """));
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("""
                {"eventId":"evt_bad_time","eventType":"orders.order.confirmed.v1",
                 "occurredAt":"not-a-time","aggregateType":"Order","aggregateId":"ord_1",
                 "correlationId":"c","payload":{"customerRef":"cust_synthetic_001"}}
                """));

        HttpResponse<String> badStatus = get("/v1/notifications?status=UNKNOWN");
        assertEquals(400, badStatus.statusCode(), badStatus.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badStatus.body(), "$.code"));
        HttpResponse<String> badCursor = get("/v1/notifications?cursor=bm90LWEtY3Vyc29y");
        assertEquals(400, badCursor.statusCode(), badCursor.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badCursor.body(), "$.code"));
        HttpResponse<String> badLimit = get("/v1/notifications?limit=0");
        assertEquals(400, badLimit.statusCode(), badLimit.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badLimit.body(), "$.code"));

        HttpResponse<String> missing = get("/v1/notifications/ntf_missing");
        assertEquals(404, missing.statusCode(), missing.body());
        assertEquals("NOTIFICATION_NOT_FOUND", JsonPath.read(missing.body(), "$.code"));

        HttpResponse<String> postAttempt = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/notifications"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write\"}"))
                .build());
        assertEquals(405, postAttempt.statusCode(), postAttempt.body());
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_attempts WHERE event_id = 'evt_http_write'",
                Integer.class));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("notification-service"));
    }

    private static String eventJson(
            String eventId, String eventType, String occurredAt, String aggregateType,
            String aggregateId, String correlationId, String customerRef) {
        return """
                {
                  "eventId": "%s",
                  "eventType": "%s",
                  "eventVersion": 1,
                  "occurredAt": "%s",
                  "producer": "order-service",
                  "aggregateType": "%s",
                  "aggregateId": "%s",
                  "correlationId": "%s",
                  "causationId": null,
                  "traceparent": null,
                  "schemaSubject": "ecom.orders.v1-%s-value",
                  "payload": {"customerRef": "%s", "proof": "value-1"}
                }
                """.formatted(eventId, eventType, occurredAt, aggregateType, aggregateId,
                correlationId, eventType, customerRef);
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
