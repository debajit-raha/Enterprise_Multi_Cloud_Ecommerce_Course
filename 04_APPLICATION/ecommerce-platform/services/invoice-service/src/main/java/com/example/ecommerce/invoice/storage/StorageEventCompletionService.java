package com.example.ecommerce.invoice.storage;

import com.example.ecommerce.invoice.config.InvoiceStorageProperties;
import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.domain.InvoiceStatus;
import com.example.ecommerce.invoice.outbox.InvoiceEventFactory;
import com.example.ecommerce.invoice.outbox.OutboxEvent;
import com.example.ecommerce.invoice.repository.InvoiceRepository;
import com.example.ecommerce.invoice.scan.MalwareScanResult;
import com.example.ecommerce.invoice.scan.MalwareScanner;
import com.example.ecommerce.invoice.service.FileValidation;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.Clock;
import java.time.Instant;
import java.util.Optional;
import java.util.UUID;

@Service
public class StorageEventCompletionService {
    public static final String STORAGE_EVENT_TYPE = "invoices.storage.object_uploaded.v1";

    private final InvoiceRepository repository;
    private final InvoiceEventFactory eventFactory;
    private final InvoiceStorage storage;
    private final InvoiceStorageProperties properties;
    private final MalwareScanner malwareScanner;
    private final Clock clock;

    public StorageEventCompletionService(
            InvoiceRepository repository,
            InvoiceEventFactory eventFactory,
            InvoiceStorage storage,
            InvoiceStorageProperties properties,
            MalwareScanner malwareScanner,
            Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.storage = storage;
        this.properties = properties;
        this.malwareScanner = malwareScanner;
        this.clock = clock;
    }

    @Transactional
    public CompletionOutcome complete(StorageEventEnvelope event) {
        validateEnvelope(event);
        StorageEventEnvelope.StorageObjectPayload payload = event.payload();
        Invoice current = repository.findByIdForUpdate(payload.invoiceId())
                .orElseThrow(() -> new IllegalArgumentException(
                        "Storage event references unknown invoice: " + payload.invoiceId()));
        if (!properties.getBucket().equals(payload.bucket())) {
            throw new IllegalArgumentException(
                    "Storage event bucket does not match configured invoice bucket");
        }
        if (!current.objectKey().equals(payload.objectKey())) {
            throw new IllegalArgumentException(
                    "Storage event objectKey does not match invoice objectKey");
        }
        if (current.status().isTerminal()) {
            return current.status() == InvoiceStatus.PROCESSED
                    ? CompletionOutcome.PROCESSED : CompletionOutcome.QUARANTINED;
        }
        Optional<StoredObject> head = storage.headObject(current.objectKey());
        if (head.isEmpty()) {
            throw new StorageEventRetryableException(
                    "Uploaded object is not visible in storage yet: " + current.objectKey());
        }
        Instant now = clock.instant();
        String failureReason = validateUploadedObject(current, head.get());
        if (failureReason != null) {
            String quarantineKey = "quarantine/" + current.objectKey();
            String quarantinedKey = storage.quarantine(current.objectKey(), quarantineKey);
            Invoice quarantined = new Invoice(
                    current.id(), current.orderId(), current.ownerRef(), InvoiceStatus.QUARANTINED,
                    current.idempotencyKey(), current.requestHash(), current.correlationId(),
                    current.fileName(), current.contentType(), current.expectedSizeBytes(),
                    current.expectedSha256(), quarantinedKey, current.uploadExpiresAt(),
                    now, null, failureReason, current.createdAt(), now, current.version() + 1);
            repository.markQuarantined(quarantined, eventFactory.failed(quarantined));
            return CompletionOutcome.QUARANTINED;
        }
        byte[] bytes = storage.getObjectBytes(current.objectKey());
        String actualSha256 = FileValidation.sha256Hex(bytes);
        Document document = new Document(
                "doc_" + UUID.randomUUID().toString().replace("-", ""),
                current.id(),
                current.objectKey(),
                current.fileName(),
                current.contentType(),
                bytes.length,
                actualSha256,
                now);
        Invoice processed = new Invoice(
                current.id(), current.orderId(), current.ownerRef(), InvoiceStatus.PROCESSED,
                current.idempotencyKey(), current.requestHash(), current.correlationId(),
                current.fileName(), current.contentType(), current.expectedSizeBytes(),
                current.expectedSha256(), current.objectKey(), current.uploadExpiresAt(),
                now, now, null, current.createdAt(), now, current.version() + 1);
        OutboxEvent eventOut = eventFactory.processed(processed, document);
        repository.markProcessed(processed, document, eventOut);
        return CompletionOutcome.PROCESSED;
    }

    private String validateUploadedObject(Invoice invoice, StoredObject stored) {
        if (stored.sizeBytes() != invoice.expectedSizeBytes()) {
            return "SIZE_MISMATCH";
        }
        if (stored.contentType() == null
                || !stored.contentType().toLowerCase().startsWith(invoice.contentType())) {
            return "CONTENT_TYPE_MISMATCH";
        }
        byte[] bytes = storage.getObjectBytes(invoice.objectKey());
        if (bytes.length != invoice.expectedSizeBytes()) {
            return "SIZE_MISMATCH";
        }
        String actualSha256 = FileValidation.sha256Hex(bytes);
        if (!actualSha256.equals(invoice.expectedSha256())) {
            return "CHECKSUM_MISMATCH";
        }
        if (!FileValidation.magicBytesMatch(invoice.contentType(), bytes)) {
            return "MAGIC_BYTES_MISMATCH";
        }
        MalwareScanResult scan = malwareScanner.scan(bytes, invoice.contentType());
        if (!scan.clean()) {
            return "MALWARE_DETECTED";
        }
        return null;
    }

    private static void validateEnvelope(StorageEventEnvelope event) {
        if (event == null || !StringUtils.hasText(event.eventId())) {
            throw new IllegalArgumentException("Storage event eventId is required");
        }
        if (!STORAGE_EVENT_TYPE.equals(event.eventType())) {
            throw new IllegalArgumentException("Unsupported storage event type: " + event.eventType());
        }
        if (event.eventVersion() == null || event.eventVersion() != 1) {
            throw new IllegalArgumentException("Unsupported storage eventVersion: " + event.eventVersion());
        }
        StorageEventEnvelope.StorageObjectPayload payload = event.payload();
        if (payload == null
                || !StringUtils.hasText(payload.invoiceId())
                || !StringUtils.hasText(payload.objectKey())
                || !StringUtils.hasText(payload.bucket())
                || !StringUtils.hasText(payload.etag())
                || payload.sizeBytes() == null || payload.sizeBytes() <= 0
                || !StringUtils.hasText(payload.contentType())) {
            throw new IllegalArgumentException("Storage event payload is incomplete");
        }
    }

    public enum CompletionOutcome {
        PROCESSED,
        QUARANTINED
    }
}
