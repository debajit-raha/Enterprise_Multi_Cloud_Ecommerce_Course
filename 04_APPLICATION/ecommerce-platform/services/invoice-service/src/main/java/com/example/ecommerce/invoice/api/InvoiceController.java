package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.security.InvoiceActor;
import com.example.ecommerce.invoice.service.InvoiceService;
import com.example.ecommerce.invoice.service.UploadRequestResult;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/invoices")
public class InvoiceController {
    private final InvoiceService invoiceService;

    public InvoiceController(InvoiceService invoiceService) {
        this.invoiceService = invoiceService;
    }

    @PostMapping("/upload-requests")
    @ResponseStatus(HttpStatus.CREATED)
    public UploadRequestResponse createUploadRequest(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody UploadRequest request,
            JwtAuthenticationToken authentication) {
        UploadRequestResult result = invoiceService.createUploadRequest(
                idempotencyKey, request, InvoiceActor.from(authentication));
        return UploadRequestResponse.from(result.invoice(), result.uploadUrl());
    }

    @PostMapping("/{invoiceId}/complete")
    public InvoiceResponse complete(
            @PathVariable("invoiceId") String invoiceId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            JwtAuthenticationToken authentication) {
        Invoice invoice = invoiceService.complete(
                invoiceId, idempotencyKey, InvoiceActor.from(authentication));
        return InvoiceResponse.from(invoice);
    }

    @GetMapping
    public InvoicePageResponse listInvoices(
            @RequestParam(value = "orderId", required = false) String orderId,
            @RequestParam(value = "status", required = false) String status,
            @RequestParam(value = "from", required = false) String from,
            @RequestParam(value = "to", required = false) String to,
            @RequestParam(value = "limit", defaultValue = "20") int limit,
            @RequestParam(value = "cursor", required = false) String cursor,
            JwtAuthenticationToken authentication) {
        return InvoicePageResponse.from(invoiceService.listInvoices(
                orderId, status, from, to, limit, cursor, InvoiceActor.from(authentication)));
    }

    @GetMapping("/{invoiceId}")
    public InvoiceResponse getInvoice(
            @PathVariable("invoiceId") String invoiceId,
            JwtAuthenticationToken authentication) {
        return InvoiceResponse.from(invoiceService.getInvoice(invoiceId, InvoiceActor.from(authentication)));
    }

    @GetMapping("/{invoiceId}/download-url")
    public DownloadUrlResponse getDownloadUrl(
            @PathVariable("invoiceId") String invoiceId,
            JwtAuthenticationToken authentication) {
        return invoiceService.createDownloadUrl(invoiceId, InvoiceActor.from(authentication));
    }
}
