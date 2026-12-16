package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.InvoicePage;

import java.util.List;

public record InvoicePageResponse(List<InvoiceResponse> invoices, String nextCursor) {
    public static InvoicePageResponse from(InvoicePage page) {
        return new InvoicePageResponse(
                page.invoices().stream().map(InvoiceResponse::from).toList(),
                page.nextCursor());
    }
}
