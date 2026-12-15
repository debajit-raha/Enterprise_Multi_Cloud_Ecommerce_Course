package com.example.ecommerce.audit.api;

import java.util.List;

public record AuditPageResponse(List<AuditRecordResponse> records, String nextCursor) {
}
