package com.example.ecommerce.invoice.storage;

import java.time.Duration;
import java.util.Optional;

public interface InvoiceStorage {
    String createUploadUrl(String objectKey, String contentType, Duration expiry);

    String createDownloadUrl(String objectKey, Duration expiry);

    Optional<StoredObject> headObject(String objectKey);

    byte[] getObjectBytes(String objectKey);

    String quarantine(String sourceKey, String targetKey);
}
