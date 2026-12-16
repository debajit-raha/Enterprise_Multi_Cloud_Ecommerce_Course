package com.example.ecommerce.invoice.repository;

import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.domain.InvoiceStatus;
import com.example.ecommerce.invoice.outbox.OutboxEvent;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

@Repository
public class JdbcInvoiceRepository implements InvoiceRepository {
    private static final String INVOICE_COLUMNS = """
            id, order_id, owner_ref, status, idempotency_key, request_hash, correlation_id, file_name,
            content_type, expected_size_bytes, expected_sha256, object_key, upload_expires_at,
            uploaded_at, processed_at, failure_reason, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcInvoiceRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<Invoice> findById(String invoiceId) {
        return queryInvoice("SELECT " + INVOICE_COLUMNS + " FROM invoices WHERE id = ?", invoiceId);
    }

    @Override
    public Optional<Invoice> findByIdForUpdate(String invoiceId) {
        return queryInvoice("SELECT " + INVOICE_COLUMNS
                + " FROM invoices WHERE id = ? FOR UPDATE", invoiceId);
    }

    @Override
    public Optional<Invoice> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey) {
        return queryInvoice("SELECT " + INVOICE_COLUMNS
                + " FROM invoices WHERE order_id = ? AND idempotency_key = ?", orderId, idempotencyKey);
    }

    @Override
    public void insert(Invoice invoice, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO invoices (
                            id, order_id, owner_ref, status, idempotency_key, request_hash, correlation_id,
                            file_name, content_type, expected_size_bytes, expected_sha256,
                            object_key, upload_expires_at, uploaded_at, processed_at,
                            failure_reason, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                invoice.id(), invoice.orderId(), invoice.ownerRef(), invoice.status().name(), invoice.idempotencyKey(),
                invoice.requestHash(), invoice.correlationId(), invoice.fileName(), invoice.contentType(),
                invoice.expectedSizeBytes(), invoice.expectedSha256(), invoice.objectKey(),
                toOffsetDateTime(invoice.uploadExpiresAt()), toOffsetDateTime(invoice.uploadedAt()),
                toOffsetDateTime(invoice.processedAt()), invoice.failureReason(),
                toOffsetDateTime(invoice.createdAt()), toOffsetDateTime(invoice.updatedAt()),
                invoice.version());
        insertOutbox(event);
    }

    @Override
    public void markProcessed(Invoice invoice, Document document, OutboxEvent event) {
        int rows = jdbcTemplate.update("""
                        UPDATE invoices
                        SET status = ?, object_key = ?, uploaded_at = ?, processed_at = ?,
                            failure_reason = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                invoice.status().name(), invoice.objectKey(), toOffsetDateTime(invoice.uploadedAt()),
                toOffsetDateTime(invoice.processedAt()), invoice.failureReason(),
                toOffsetDateTime(invoice.updatedAt()), invoice.version(),
                invoice.id(), invoice.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for invoice " + invoice.id());
        }
        jdbcTemplate.update("""
                        INSERT INTO documents (
                            id, invoice_id, object_key, file_name, content_type,
                            actual_size_bytes, actual_sha256, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                document.id(), document.invoiceId(), document.objectKey(), document.fileName(),
                document.contentType(), document.actualSizeBytes(), document.actualSha256(),
                toOffsetDateTime(document.createdAt()));
        insertOutbox(event);
    }

    @Override
    public void markQuarantined(Invoice invoice, OutboxEvent event) {
        int rows = jdbcTemplate.update("""
                        UPDATE invoices
                        SET status = ?, object_key = ?, uploaded_at = ?, processed_at = ?,
                            failure_reason = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                invoice.status().name(), invoice.objectKey(), toOffsetDateTime(invoice.uploadedAt()),
                toOffsetDateTime(invoice.processedAt()), invoice.failureReason(),
                toOffsetDateTime(invoice.updatedAt()), invoice.version(),
                invoice.id(), invoice.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for invoice " + invoice.id());
        }
        insertOutbox(event);
    }

    @Override
    public List<Invoice> search(
            String ownerRef,
            String orderId,
            InvoiceStatus status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorInvoiceId,
            int limit) {
        StringBuilder sql = new StringBuilder("SELECT " + INVOICE_COLUMNS + " FROM invoices WHERE 1 = 1");
        List<Object> args = new ArrayList<>();
        if (ownerRef != null) {
            sql.append(" AND owner_ref = ?");
            args.add(ownerRef);
        }
        if (orderId != null) {
            sql.append(" AND order_id = ?");
            args.add(orderId);
        }
        if (status != null) {
            sql.append(" AND status = ?");
            args.add(status.name());
        }
        if (from != null) {
            sql.append(" AND created_at >= ?");
            args.add(toOffsetDateTime(from));
        }
        if (to != null) {
            sql.append(" AND created_at <= ?");
            args.add(toOffsetDateTime(to));
        }
        if (cursorCreatedAt != null && cursorInvoiceId != null) {
            sql.append(" AND (created_at, id) < (?, ?)");
            args.add(toOffsetDateTime(cursorCreatedAt));
            args.add(cursorInvoiceId);
        }
        sql.append(" ORDER BY created_at DESC, id DESC LIMIT ?");
        args.add(limit);
        return jdbcTemplate.query(sql.toString(), (rs, rowNum) -> mapInvoice(rs), args.toArray());
    }

    private Optional<Invoice> queryInvoice(String sql, Object... args) {
        List<Invoice> invoices = jdbcTemplate.query(sql, (rs, rowNum) -> mapInvoice(rs), args);
        return invoices.stream().findFirst();
    }

    private static Invoice mapInvoice(ResultSet rs) throws SQLException {
        return new Invoice(
                rs.getString("id"),
                rs.getString("order_id"),
                rs.getString("owner_ref"),
                InvoiceStatus.valueOf(rs.getString("status")),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                rs.getString("file_name"),
                rs.getString("content_type"),
                rs.getLong("expected_size_bytes"),
                rs.getString("expected_sha256"),
                rs.getString("object_key"),
                toInstant(rs.getObject("upload_expires_at", OffsetDateTime.class)),
                toInstant(rs.getObject("uploaded_at", OffsetDateTime.class)),
                toInstant(rs.getObject("processed_at", OffsetDateTime.class)),
                rs.getString("failure_reason"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private void insertOutbox(OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO outbox (
                            id, event_id, event_type, aggregate_id, payload, headers, created_at
                        ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                        """,
                event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return instant == null ? null : OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
