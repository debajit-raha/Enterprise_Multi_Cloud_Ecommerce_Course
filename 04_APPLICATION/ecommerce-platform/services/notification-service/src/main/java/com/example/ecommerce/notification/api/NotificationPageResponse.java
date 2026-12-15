package com.example.ecommerce.notification.api;

import java.util.List;

public record NotificationPageResponse(List<NotificationResponse> notifications, String nextCursor) {
}
