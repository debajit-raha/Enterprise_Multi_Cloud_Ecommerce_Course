package com.example.ecommerce.invoice.repository;

import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.domain.InvoiceStatus;
import com.example.ecommerce.invoice.outbox.OutboxEvent;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface InvoiceRepository {
    Optional<Invoice> findById(String invoiceId);

    Optional<Invoice> findByIdForUpdate(String invoiceId);

    Optional<Invoice> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey);

    List<Invoice> search(
            String ownerRef,
            String orderId,
            InvoiceStatus status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorInvoiceId,
            int limit);

    void insert(Invoice invoice, OutboxEvent event);

    void markProcessed(Invoice invoice, Document document, OutboxEvent event);

    void markQuarantined(Invoice invoice, OutboxEvent event);
}
