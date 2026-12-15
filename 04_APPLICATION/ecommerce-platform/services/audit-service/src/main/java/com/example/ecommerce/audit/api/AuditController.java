package com.example.ecommerce.audit.api;

import com.example.ecommerce.audit.domain.AuditPage;
import com.example.ecommerce.audit.domain.AuditRecord;
import com.example.ecommerce.audit.service.AuditService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.databind.ObjectMapper;

@RestController
@RequestMapping("/v1/audit/records")
public class AuditController {
    private final AuditService auditService;
    private final ObjectMapper objectMapper;

    public AuditController(AuditService auditService, ObjectMapper objectMapper) {
        this.auditService = auditService;
        this.objectMapper = objectMapper;
    }

    @GetMapping
    public AuditPageResponse list(
            @RequestParam(value = "aggregateId", required = false) String aggregateId,
            @RequestParam(value = "eventType", required = false) String eventType,
            @RequestParam(value = "from", required = false) String from,
            @RequestParam(value = "to", required = false) String to,
            @RequestParam(value = "limit", defaultValue = "50") int limit,
            @RequestParam(value = "cursor", required = false) String cursor) {
        AuditPage page = auditService.search(aggregateId, eventType, from, to, limit, cursor);
        return new AuditPageResponse(
                page.records().stream()
                        .map(record -> AuditRecordResponse.from(record, objectMapper))
                        .toList(),
                page.nextCursor());
    }

    @GetMapping("/{recordId}")
    public AuditRecordResponse get(@PathVariable("recordId") String recordId) {
        AuditRecord record = auditService.getRecord(recordId);
        return AuditRecordResponse.from(record, objectMapper);
    }
}
