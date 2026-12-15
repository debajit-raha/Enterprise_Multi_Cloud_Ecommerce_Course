package com.example.ecommerce.notification.api;

import com.example.ecommerce.notification.domain.NotificationPage;
import com.example.ecommerce.notification.service.NotificationService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/notifications")
public class NotificationController {
    private final NotificationService notificationService;

    public NotificationController(NotificationService notificationService) {
        this.notificationService = notificationService;
    }

    @GetMapping
    public NotificationPageResponse list(
            @RequestParam(value = "status", required = false) String status,
            @RequestParam(value = "from", required = false) String from,
            @RequestParam(value = "to", required = false) String to,
            @RequestParam(value = "limit", defaultValue = "50") int limit,
            @RequestParam(value = "cursor", required = false) String cursor) {
        NotificationPage page = notificationService.search(status, from, to, limit, cursor);
        return new NotificationPageResponse(
                page.attempts().stream().map(NotificationResponse::from).toList(),
                page.nextCursor());
    }

    @GetMapping("/{notificationId}")
    public NotificationResponse get(@PathVariable("notificationId") String notificationId) {
        return NotificationResponse.from(notificationService.getNotification(notificationId));
    }
}
