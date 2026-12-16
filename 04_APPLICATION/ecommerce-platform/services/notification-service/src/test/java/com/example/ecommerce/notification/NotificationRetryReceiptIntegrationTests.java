package com.example.ecommerce.notification;

import com.example.ecommerce.notification.service.NotificationRetryWorker;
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

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.sql.Timestamp;
import java.time.Duration;
import java.time.Instant;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false",
                "ecommerce.notification.consumer.scheduling-enabled=false",
                "ecommerce.notifications.retry.scheduling-enabled=false",
                "ecommerce.notifications.provider.mode=sandbox",
                "ecommerce.notifications.provider.receipt-secret=test-receipt-secret",
                "ecommerce.notifications.provider.receipt-tolerance-seconds=300",
                "ecommerce.notifications.retry.max-attempts=3",
                "ecommerce.notifications.retry.backoff-seconds=0"})
class NotificationRetryReceiptIntegrationTests {
    private static final String RECEIPT_SECRET = "test-receipt-secret";
    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

    static {
        POSTGRES.start();
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
    }

    @AfterAll
    static void stopContainers() {
        POSTGRES.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    NotificationRetryWorker retryWorker;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void retrySchedulerBackoffDeadLetterAndSignedReceiptReconciliationWork() throws Exception {
        Instant now = Instant.now();
        Timestamp past = Timestamp.from(now.minus(Duration.ofMinutes(5)));
        seedAttempt("ntf_retry_ok", "cust_synthetic_001", "FAILED", 1, past);
        seedAttempt("ntf_retry_dlq", "cust_synthetic_bounce", "FAILED", 2, past);
        seedAttempt("ntf_receipt_1", "cust_synthetic_001", "SENT", 1, null);

        NotificationRetryWorker.RetryResult retried = retryWorker.retryDue();
        assertEquals(2, retried.processed(), retried.toString());
        assertEquals(1, retried.sent(), retried.toString());
        assertEquals(1, retried.deadLettered(), retried.toString());
        assertEquals("SENT", jdbcTemplate.queryForObject(
                "SELECT status FROM notification_attempts WHERE id = 'ntf_retry_ok'", String.class));
        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT attempts FROM notification_attempts WHERE id = 'ntf_retry_ok'", Integer.class));
        assertNotNull(jdbcTemplate.queryForObject(
                "SELECT sent_at FROM notification_attempts WHERE id = 'ntf_retry_ok'", Timestamp.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'ntf_retry_ok' AND event_type = 'notifications.notification.sent.v1'
                """, Integer.class));
        assertEquals("DEAD_LETTERED", jdbcTemplate.queryForObject(
                "SELECT status FROM notification_attempts WHERE id = 'ntf_retry_dlq'", String.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM notification_dlq WHERE notification_id = 'ntf_retry_dlq'
                """, Integer.class));
        NotificationRetryWorker.RetryResult second = retryWorker.retryDue();
        assertEquals(0, second.processed(), second.toString());

        Instant receiptTime = Instant.now();
        String payload = """
                {"eventId":"evt_rcpt_bounce_1","notificationId":"ntf_receipt_1",
                 "status":"BOUNCED","providerReceiptId":"ntf_receipt_1"}
                """.trim();
        String signature = signature(receiptTime.getEpochSecond(), payload);
        HttpResponse<String> accepted = receipt("sandbox", "evt_rcpt_bounce_1", signature,
                Long.toString(receiptTime.getEpochSecond()), payload);
        assertEquals(200, accepted.statusCode(), accepted.body());
        assertEquals("ACCEPTED", JsonPath.read(accepted.body(), "$.status"));
        assertEquals("FAILED", jdbcTemplate.queryForObject(
                "SELECT status FROM notification_attempts WHERE id = 'ntf_receipt_1'", String.class));
        assertEquals("PROVIDER_BOUNCED", jdbcTemplate.queryForObject(
                "SELECT failure_reason FROM notification_attempts WHERE id = 'ntf_receipt_1'", String.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'ntf_receipt_1' AND event_type = 'notifications.notification.failed.v1'
                """, Integer.class));
        assertTrue(!accepted.body().contains("@example.invalid"));

        HttpResponse<String> duplicate = receipt("sandbox", "evt_rcpt_bounce_1", signature,
                Long.toString(receiptTime.getEpochSecond()), payload);
        assertEquals(200, duplicate.statusCode(), duplicate.body());
        assertEquals("DUPLICATE_IGNORED", JsonPath.read(duplicate.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'ntf_receipt_1' AND event_type = 'notifications.notification.failed.v1'
                """, Integer.class));

        long stale = receiptTime.getEpochSecond() - 1000;
        String stalePayload = payload.replace("evt_rcpt_bounce_1", "evt_rcpt_stale");
        HttpResponse<String> staleResponse = receipt("sandbox", "evt_rcpt_stale",
                signature(stale, stalePayload), Long.toString(stale), stalePayload);
        assertEquals(401, staleResponse.statusCode(), staleResponse.body());
        assertEquals("INVALID_NOTIFICATION_SIGNATURE", JsonPath.read(staleResponse.body(), "$.code"));
        HttpResponse<String> badSignature = receipt("sandbox", "evt_rcpt_bad", "t=1,v1=deadbeef",
                "1", payload);
        assertEquals(401, badSignature.statusCode(), badSignature.body());

        String unknownPayload = payload.replace("evt_rcpt_bounce_1", "evt_rcpt_unknown")
                .replace("ntf_receipt_1", "ntf_missing");
        long nowSeconds = Instant.now().getEpochSecond();
        HttpResponse<String> unknown = receipt("sandbox", "evt_rcpt_unknown",
                signature(nowSeconds, unknownPayload), Long.toString(nowSeconds), unknownPayload);
        assertEquals(404, unknown.statusCode(), unknown.body());
    }

    private void seedAttempt(
            String id, String customerRef, String status, int attempts, Timestamp nextAttemptAt) {
        Timestamp now = Timestamp.from(Instant.now());
        jdbcTemplate.update("""
                        INSERT INTO notification_attempts (
                            id, event_id, event_type, aggregate_type, aggregate_id, customer_ref,
                            channel, template_ref, target_ref, status, failure_reason, attempts,
                            correlation_id, occurred_at, sent_at, created_at, updated_at, version,
                            next_attempt_at
                        ) VALUES (?, ?, 'orders.order.confirmed.v1', 'Order', 'ord_retry_1', ?,
                                  'EMAIL', 'ORDER_CONFIRMED', ?, ?, ?, ?, 'corr-retry-1',
                                  ?, ?, ?, ?, 0, ?)
                        """,
                id, "evt-" + id, customerRef, customerRef, status,
                "SENT".equals(status) ? null : "PROVIDER_REJECTED", attempts,
                now, "SENT".equals(status) ? now : null, now, now, nextAttemptAt);
    }

    private HttpResponse<String> receipt(
            String provider, String eventId, String signature, String timestamp, String payload)
            throws Exception {
        return client.send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/notifications/receipts/" + provider))
                .header("Content-Type", "application/json")
                .header("X-Provider-Event-Id", eventId)
                .header("X-Notification-Signature", signature)
                .header("X-Notification-Timestamp", timestamp)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(payload))
                .build(), HttpResponse.BodyHandlers.ofString());
    }

    private static String signature(long timestamp, String payload) throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(RECEIPT_SECRET.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
        byte[] raw = mac.doFinal((timestamp + "." + payload).getBytes(StandardCharsets.UTF_8));
        StringBuilder hex = new StringBuilder(raw.length * 2);
        for (byte value : raw) {
            hex.append(String.format("%02x", value));
        }
        return "t=" + timestamp + ",v1=" + hex;
    }
}
