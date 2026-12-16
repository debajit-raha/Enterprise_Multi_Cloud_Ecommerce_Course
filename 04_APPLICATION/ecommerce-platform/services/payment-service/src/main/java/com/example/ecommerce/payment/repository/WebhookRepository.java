package com.example.ecommerce.payment.repository;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;

@Repository
public class WebhookRepository {
    private final JdbcTemplate jdbcTemplate;

    public WebhookRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public boolean insertIfAbsent(String provider, String eventId, String payloadHash, Instant receivedAt) {
        int rows = jdbcTemplate.update("""
                        INSERT INTO webhook_events (provider, event_id, payload_hash, received_at)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT (provider, event_id) DO NOTHING
                        """,
                provider, eventId, payloadHash,
                OffsetDateTime.ofInstant(receivedAt, ZoneOffset.UTC));
        return rows == 1;
    }

    public void markReconciliationOutcome(String provider, String eventId, String outcome) {
        jdbcTemplate.update("""
                        UPDATE webhook_events
                        SET reconciliation_outcome = ?
                        WHERE provider = ? AND event_id = ?
                        """,
                outcome, provider, eventId);
    }
}
