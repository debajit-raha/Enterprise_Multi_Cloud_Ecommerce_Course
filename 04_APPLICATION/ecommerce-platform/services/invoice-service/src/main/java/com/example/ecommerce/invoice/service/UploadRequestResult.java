package com.example.ecommerce.invoice.service;

import com.example.ecommerce.invoice.domain.Invoice;

public record UploadRequestResult(Invoice invoice, String uploadUrl) {
}
