package com.example.ecommerce.invoice.storage;

public record StorageEventEnvelope(
        String eventId,
        String eventType,
        Integer eventVersion,
        String occurredAt,
        String producer,
        String aggregateType,
        String aggregateId,
        String correlationId,
        String causationId,
        String traceparent,
        String schemaSubject,
        StorageObjectPayload payload) {

    public record StorageObjectPayload(
            String invoiceId,
            String objectKey,
            String bucket,
            String etag,
            Long sizeBytes,
            String contentType) {
    }
}
