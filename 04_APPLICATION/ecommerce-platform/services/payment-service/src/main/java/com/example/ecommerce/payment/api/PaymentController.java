package com.example.ecommerce.payment.api;

import com.example.ecommerce.payment.domain.PaymentTransaction;
import com.example.ecommerce.payment.service.PaymentService;
import com.example.ecommerce.payment.service.WebhookService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/payments")
public class PaymentController {
    private final PaymentService paymentService;
    private final WebhookService webhookService;

    public PaymentController(PaymentService paymentService, WebhookService webhookService) {
        this.paymentService = paymentService;
        this.webhookService = webhookService;
    }

    @PostMapping("/authorize")
    @ResponseStatus(HttpStatus.CREATED)
    public PaymentResponse authorize(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody AuthorizePaymentRequest request) {
        PaymentTransaction payment = paymentService.authorize(idempotencyKey, request);
        return PaymentResponse.from(payment);
    }

    @PostMapping("/{paymentId}/capture")
    public PaymentResponse capture(
            @PathVariable("paymentId") String paymentId,
            @RequestHeader("Idempotency-Key") String idempotencyKey) {
        return PaymentResponse.from(paymentService.capture(paymentId, idempotencyKey));
    }

    @PostMapping("/{paymentId}/refund")
    public PaymentResponse refund(
            @PathVariable("paymentId") String paymentId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody RefundPaymentRequest request) {
        return PaymentResponse.from(paymentService.refund(paymentId, idempotencyKey, request));
    }

    @GetMapping("/{paymentId}")
    public PaymentResponse getPayment(@PathVariable("paymentId") String paymentId) {
        return PaymentResponse.from(paymentService.getPayment(paymentId));
    }

    @PostMapping("/webhooks/{provider}")
    public WebhookResponse webhook(
            @PathVariable("provider") String provider,
            @RequestHeader("X-Provider-Event-Id") String eventId,
            @RequestHeader("X-Provider-Signature") String signature,
            @RequestHeader(value = "X-Provider-Timestamp", required = false) String timestamp,
            @RequestBody String payload) {
        return webhookService.handle(provider, eventId, signature, timestamp, payload);
    }
}
