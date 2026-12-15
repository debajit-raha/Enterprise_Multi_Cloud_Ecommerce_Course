package com.example.ecommerce.audit.repository;

import com.example.ecommerce.audit.domain.AuditRecord;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface AuditRepository {
    boolean insertDedupIfAbsent(String eventId, String recordId, Instant occurredAt, Instant ingestedAt);

    Optional<String> findRecordIdByEventId(String eventId);

    void insertRecord(AuditRecord record);

    Optional<AuditRecord> findById(String recordId);

    List<AuditRecord> search(
            String aggregateId,
            String eventType,
            Instant from,
            Instant to,
            Instant cursorOccurredAt,
            String cursorId,
            int limit);
}
