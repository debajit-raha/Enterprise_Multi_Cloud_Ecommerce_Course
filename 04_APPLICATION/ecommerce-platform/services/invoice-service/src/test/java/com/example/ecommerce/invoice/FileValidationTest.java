package com.example.ecommerce.invoice;

import com.example.ecommerce.invoice.service.FileValidation;
import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class FileValidationTest {
    @Test
    void validatesMagicBytesAndSha256() {
        byte[] pdf = "%PDF-1.4 proof".getBytes(StandardCharsets.US_ASCII);
        byte[] png = new byte[] {(byte) 0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A, 1};
        byte[] jpeg = new byte[] {(byte) 0xFF, (byte) 0xD8, (byte) 0xFF, 1};
        byte[] text = "not-a-pdf".getBytes(StandardCharsets.US_ASCII);

        assertTrue(FileValidation.magicBytesMatch("application/pdf", pdf));
        assertTrue(FileValidation.magicBytesMatch("image/png", png));
        assertTrue(FileValidation.magicBytesMatch("image/jpeg", jpeg));
        assertFalse(FileValidation.magicBytesMatch("application/pdf", text));
        assertFalse(FileValidation.magicBytesMatch("text/plain", pdf));
        assertEquals(64, FileValidation.sha256Hex(pdf).length());
        assertEquals(FileValidation.sha256Hex(pdf), FileValidation.sha256Hex(pdf));
    }
}
