package com.example.ecommerce.notification.api;

import com.example.ecommerce.notification.service.NotificationReceiptService;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/notifications/receipts")
public class NotificationReceiptController {
    private final NotificationReceiptService receiptService;

    public NotificationReceiptController(NotificationReceiptService receiptService) {
        this.receiptService = receiptService;
    }

    @PostMapping("/{provider}")
    public NotificationReceiptResponse receive(
            @PathVariable("provider") String provider,
            @RequestHeader("X-Provider-Event-Id") String eventId,
            @RequestHeader("X-Notification-Signature") String signature,
            @RequestHeader("X-Notification-Timestamp") String timestamp,
            @RequestBody String payload) {
        return receiptService.handle(provider, eventId, signature, timestamp, payload);
    }
}
