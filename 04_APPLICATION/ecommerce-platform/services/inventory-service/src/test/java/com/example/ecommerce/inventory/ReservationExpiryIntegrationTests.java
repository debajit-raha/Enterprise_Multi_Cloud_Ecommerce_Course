package com.example.ecommerce.inventory;

import com.example.ecommerce.inventory.service.ReservationExpiryWorker;
import io.micrometer.core.instrument.MeterRegistry;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.sql.Timestamp;
import java.time.Duration;
import java.time.Instant;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.NONE,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false",
                "ecommerce.inventory.expiry.scheduling-enabled=false"})
class ReservationExpiryIntegrationTests {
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

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    ReservationExpiryWorker worker;

    @Autowired
    MeterRegistry meterRegistry;

    @Test
    void expiryReleasesOnlyDueHeldReservationsExactlyOnceWithOutboxAndConcurrentWorkers() throws Exception {
        Instant now = Instant.now();
        Timestamp created = Timestamp.from(now.minus(Duration.ofHours(2)));
        jdbcTemplate.update("""
                        INSERT INTO stock_items (sku, on_hand_quantity, reserved_quantity, version, updated_at)
                        VALUES ('SKU-EXP-1', 10, 3, 0, ?)
                        """, Timestamp.from(now));
        seedReservation("res_exp_due", "ord_exp_due", "SKU-EXP-1", 2,
                "idem-exp-due", created, Timestamp.from(now.minus(Duration.ofMinutes(1))));
        seedReservation("res_exp_future", "ord_exp_future", "SKU-EXP-1", 1,
                "idem-exp-future", created, Timestamp.from(now.plus(Duration.ofMinutes(30))));

        CountDownLatch start = new CountDownLatch(1);
        ExecutorService pool = Executors.newFixedThreadPool(2);
        try {
            Future<ReservationExpiryWorker.ExpiryResult> first = pool.submit(() -> {
                start.await();
                return worker.expireDueReservations();
            });
            Future<ReservationExpiryWorker.ExpiryResult> second = pool.submit(() -> {
                start.await();
                return worker.expireDueReservations();
            });
            start.countDown();
            ReservationExpiryWorker.ExpiryResult one = first.get();
            ReservationExpiryWorker.ExpiryResult two = second.get();
            assertEquals(1, one.released() + two.released());
            assertEquals(0, one.failed() + two.failed());
        } finally {
            pool.shutdownNow();
        }

        assertEquals("RELEASED", jdbcTemplate.queryForObject(
                "SELECT status FROM reservations WHERE id = 'res_exp_due'", String.class));
        assertEquals("HELD", jdbcTemplate.queryForObject(
                "SELECT status FROM reservations WHERE id = 'res_exp_future'", String.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT reserved_quantity FROM stock_items WHERE sku = 'SKU-EXP-1'
                """, Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'res_exp_due' AND event_type = 'inventory.stock.released.v1'
                """, Integer.class));
        String payload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = 'res_exp_due' AND event_type = 'inventory.stock.released.v1'
                """, String.class);
        assertTrue(payload.contains("RESERVATION_EXPIRED"));
        assertTrue(payload.contains("SKU-EXP-1"));
        assertTrue(meterRegistry.get("inventory.reservation.expired").counter().count() >= 1.0);

        ReservationExpiryWorker.ExpiryResult repeat = worker.expireDueReservations();
        assertEquals(0, repeat.released());
        assertEquals(0, repeat.failed());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'res_exp_due' AND event_type = 'inventory.stock.released.v1'
                """, Integer.class));
    }

    private void seedReservation(
            String reservationId,
            String orderId,
            String sku,
            int quantity,
            String idempotencyKey,
            Timestamp createdAt,
            Timestamp expiresAt) {
        jdbcTemplate.update("""
                        INSERT INTO reservations (
                            id, order_id, status, idempotency_key, request_hash, correlation_id,
                            expires_at, created_at, updated_at, version
                        ) VALUES (?, ?, 'HELD', ?, ?, ?, ?, ?, ?, 0)
                        """,
                reservationId, orderId, idempotencyKey, "hash-" + reservationId,
                "corr-" + reservationId, expiresAt, createdAt, createdAt);
        jdbcTemplate.update("""
                        INSERT INTO reservation_lines (reservation_id, sku, quantity, created_at)
                        VALUES (?, ?, ?, ?)
                        """, reservationId, sku, quantity, createdAt);
    }
}
