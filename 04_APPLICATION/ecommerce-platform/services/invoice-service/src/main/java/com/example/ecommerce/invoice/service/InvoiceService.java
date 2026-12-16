package com.example.ecommerce.invoice.service;

import com.example.ecommerce.invoice.api.DownloadUrlResponse;
import com.example.ecommerce.invoice.api.UploadRequest;
import com.example.ecommerce.invoice.config.InvoiceStorageProperties;
import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.IdempotencyConflictException;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.domain.InvoiceNotFoundException;
import com.example.ecommerce.invoice.domain.InvoicePage;
import com.example.ecommerce.invoice.domain.InvoiceNotReadyException;
import com.example.ecommerce.invoice.domain.InvoiceStatus;
import com.example.ecommerce.invoice.domain.InvoiceUploadNotReadyException;
import com.example.ecommerce.invoice.outbox.InvoiceEventFactory;
import com.example.ecommerce.invoice.outbox.OutboxEvent;
import com.example.ecommerce.invoice.repository.InvoiceRepository;
import com.example.ecommerce.invoice.scan.MalwareScanResult;
import com.example.ecommerce.invoice.scan.MalwareScanner;
import com.example.ecommerce.invoice.security.InvoiceActor;
import com.example.ecommerce.invoice.storage.InvoiceStorage;
import com.example.ecommerce.invoice.storage.StoredObject;
import com.example.ecommerce.invoice.web.CorrelationIdFilter;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;
import java.time.format.DateTimeParseException;
import java.util.Base64;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Service
public class InvoiceService {
    private final InvoiceRepository repository;
    private final InvoiceEventFactory eventFactory;
    private final InvoiceStorage storage;
    private final InvoiceStorageProperties properties;
    private final MalwareScanner malwareScanner;
    private final OrderReferenceClient orderReferenceClient;
    private final Clock clock;

    public InvoiceService(
            InvoiceRepository repository,
            InvoiceEventFactory eventFactory,
            InvoiceStorage storage,
            InvoiceStorageProperties properties,
            MalwareScanner malwareScanner,
            OrderReferenceClient orderReferenceClient,
            Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.storage = storage;
        this.properties = properties;
        this.malwareScanner = malwareScanner;
        this.orderReferenceClient = orderReferenceClient;
        this.clock = clock;
    }

    @Transactional
    public UploadRequestResult createUploadRequest(
            String idempotencyKey, UploadRequest request, InvoiceActor actor) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String ownerRef = actor.requireOwnerRef();
        String orderId = requireNonBlank(request.orderId(), "orderId");
        String fileName = request.fileName().trim();
        String contentType = request.contentType().trim().toLowerCase();
        long sizeBytes = request.sizeBytes();
        String sha256 = request.sha256().trim().toLowerCase();
        if (!properties.getAllowedContentTypes().contains(contentType)) {
            throw new IllegalArgumentException("Unsupported content type: " + contentType);
        }
        if (sizeBytes > properties.getMaxSizeBytes()) {
            throw new IllegalArgumentException("File size exceeds maximum allowed bytes: "
                    + properties.getMaxSizeBytes());
        }
        String requestHash = requestHash(orderId, fileName, contentType, sizeBytes, sha256);

        Optional<Invoice> existing = repository.findByOrderIdAndIdempotencyKey(orderId, key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different upload request");
            }
            Invoice invoice = existing.get();
            actor.requireWriteAccess(invoice.ownerRef());
            String uploadUrl = storage.createUploadUrl(
                    invoice.objectKey(), invoice.contentType(), properties.getPresignTtl());
            return new UploadRequestResult(invoice, uploadUrl);
        }

        orderReferenceClient.validateOrderReference(orderId, ownerRef);
        Instant now = clock.instant();
        String invoiceId = "inv_" + UUID.randomUUID().toString().replace("-", "");
        String objectKey = "uploads/" + invoiceId + "/" + fileName;
        Invoice invoice = new Invoice(
                invoiceId,
                orderId,
                ownerRef,
                InvoiceStatus.UPLOAD_REQUESTED,
                key,
                requestHash,
                CorrelationIdFilter.currentCorrelationId(),
                fileName,
                contentType,
                sizeBytes,
                sha256,
                objectKey,
                now.plus(properties.getPresignTtl()),
                null,
                null,
                null,
                now,
                now,
                0);
        OutboxEvent event = eventFactory.uploadRequested(invoice);
        repository.insert(invoice, event);
        String uploadUrl = storage.createUploadUrl(objectKey, contentType, properties.getPresignTtl());
        return new UploadRequestResult(invoice, uploadUrl);
    }

    @Transactional
    public Invoice complete(String invoiceId, String idempotencyKey, InvoiceActor actor) {
        requireNonBlank(idempotencyKey, "Idempotency-Key");
        Invoice current = repository.findByIdForUpdate(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
        actor.requireWriteAccess(current.ownerRef());
        if (current.status().isTerminal()) {
            return current;
        }
        Optional<StoredObject> head = storage.headObject(current.objectKey());
        if (head.isEmpty()) {
            throw new InvoiceUploadNotReadyException(invoiceId);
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
            return quarantined;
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
        repository.markProcessed(processed, document, eventFactory.processed(processed, document));
        return processed;
    }

    @Transactional(readOnly = true)
    public Invoice getInvoice(String invoiceId, InvoiceActor actor) {
        Invoice invoice = repository.findById(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
        actor.requireReadAccess(invoice.ownerRef());
        return invoice;
    }

    @Transactional(readOnly = true)
    public InvoicePage listInvoices(
            String orderIdFilter,
            String statusFilter,
            String fromText,
            String toText,
            int limit,
            String cursorText,
            InvoiceActor actor) {
        if (limit < 1 || limit > 100) {
            throw new IllegalArgumentException("limit must be between 1 and 100");
        }
        String ownerRef = actor.canReadAll() ? null : actor.requireOwnerRef();
        InvoiceStatus status = null;
        if (StringUtils.hasText(statusFilter)) {
            try {
                status = InvoiceStatus.valueOf(statusFilter.trim().toUpperCase());
            } catch (IllegalArgumentException ex) {
                throw new IllegalArgumentException("status must be UPLOAD_REQUESTED, PROCESSED or QUARANTINED", ex);
            }
        }
        Instant from = parseOptionalInstant(fromText, "from");
        Instant to = parseOptionalInstant(toText, "to");
        if (from != null && to != null && from.isAfter(to)) {
            throw new IllegalArgumentException("from must not be after to");
        }
        Cursor cursor = decodeCursor(cursorText);
        List<Invoice> rows = repository.search(
                ownerRef, trimToNull(orderIdFilter), status, from, to,
                cursor.createdAt(), cursor.invoiceId(), limit + 1);
        boolean hasMore = rows.size() > limit;
        List<Invoice> page = hasMore ? rows.subList(0, limit) : rows;
        String nextCursor = hasMore ? encodeCursor(page.getLast()) : null;
        return new InvoicePage(List.copyOf(page), nextCursor);
    }

    @Transactional(readOnly = true)
    public DownloadUrlResponse createDownloadUrl(String invoiceId, InvoiceActor actor) {
        Invoice invoice = repository.findById(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
        actor.requireReadAccess(invoice.ownerRef());
        if (invoice.status() != InvoiceStatus.PROCESSED) {
            throw new InvoiceNotReadyException(invoiceId, invoice.status().name());
        }
        Instant expiresAt = clock.instant().plus(properties.getPresignTtl());
        String downloadUrl = storage.createDownloadUrl(invoice.objectKey(), properties.getPresignTtl());
        return new DownloadUrlResponse(invoiceId, downloadUrl, expiresAt);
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

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static Instant parseOptionalInstant(String value, String name) {
        if (!StringUtils.hasText(value)) {
            return null;
        }
        try {
            return Instant.parse(value.trim());
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException(name + " must be an ISO-8601 instant", ex);
        }
    }

    private static String encodeCursor(Invoice invoice) {
        String raw = invoice.createdAt().toString() + "|" + invoice.id();
        return Base64.getUrlEncoder().withoutPadding().encodeToString(raw.getBytes(StandardCharsets.UTF_8));
    }

    private static Cursor decodeCursor(String cursor) {
        if (!StringUtils.hasText(cursor)) {
            return new Cursor(null, null);
        }
        try {
            String raw = new String(Base64.getUrlDecoder().decode(cursor.trim()), StandardCharsets.UTF_8);
            int separator = raw.indexOf('|');
            if (separator <= 0 || separator == raw.length() - 1) {
                throw new IllegalArgumentException("cursor is malformed");
            }
            Instant createdAt = Instant.parse(raw.substring(0, separator));
            return new Cursor(createdAt, raw.substring(separator + 1));
        } catch (IllegalArgumentException | DateTimeParseException ex) {
            throw new IllegalArgumentException("cursor is invalid", ex);
        }
    }

    private static String trimToNull(String value) {
        return StringUtils.hasText(value) ? value.trim() : null;
    }

    private record Cursor(Instant createdAt, String invoiceId) {
    }

    private static String requestHash(
            String orderId, String fileName, String contentType, long sizeBytes, String sha256) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest((orderId + "|" + fileName + "|" + contentType + "|" + sizeBytes + "|" + sha256)
                            .getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte value : digest) {
                hex.append(String.format("%02x", value));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }
}
