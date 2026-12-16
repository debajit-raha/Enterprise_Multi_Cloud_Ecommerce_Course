package com.example.ecommerce.order.service;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.UUID;

@Repository
public class InternalOrderActionRepository {
    private final JdbcTemplate jdbcTemplate;

    public InternalOrderActionRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public void record(
            String orderId,
            String action,
            String actorRef,
            String actorSubject,
            String correlationId,
            String reason,
            String outcome,
            String detail,
            Instant createdAt) {
        jdbcTemplate.update("""
                        INSERT INTO order_internal_actions (
                            id, order_id, action, actor_ref, actor_subject, correlation_id,
                            reason, outcome, detail, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                UUID.randomUUID(), orderId, action, truncate(actorRef, 128), truncate(actorSubject, 128),
                truncate(correlationId, 128), reason == null ? null : truncate(reason, 128),
                truncate(outcome, 64), detail == null ? null : truncate(detail, 1000),
                OffsetDateTime.ofInstant(createdAt, ZoneOffset.UTC));
    }

    private static String truncate(String value, int max) {
        if (value == null) {
            return null;
        }
        return value.length() <= max ? value : value.substring(0, max);
    }
}
