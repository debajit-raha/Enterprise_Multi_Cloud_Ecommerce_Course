package com.example.ecommerce.invoice.repository;

import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.outbox.OutboxEvent;

import java.util.Optional;

public interface InvoiceRepository {
    Optional<Invoice> findById(String invoiceId);

    Optional<Invoice> findByIdForUpdate(String invoiceId);

    Optional<Invoice> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey);

    void insert(Invoice invoice, OutboxEvent event);

    void markProcessed(Invoice invoice, Document document, OutboxEvent event);

    void markQuarantined(Invoice invoice, OutboxEvent event);
}
