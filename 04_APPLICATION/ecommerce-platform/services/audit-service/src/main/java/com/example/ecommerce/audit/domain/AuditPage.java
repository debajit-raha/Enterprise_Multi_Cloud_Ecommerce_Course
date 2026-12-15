package com.example.ecommerce.audit.domain;

import java.util.List;

public record AuditPage(List<AuditRecord> records, String nextCursor) {
}
