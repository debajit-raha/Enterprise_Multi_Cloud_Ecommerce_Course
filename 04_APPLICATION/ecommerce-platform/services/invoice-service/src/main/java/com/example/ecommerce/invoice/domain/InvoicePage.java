package com.example.ecommerce.invoice.domain;

import java.util.List;

public record InvoicePage(List<Invoice> invoices, String nextCursor) {
}
