package com.example.ecommerce.notification.domain;

import java.util.List;

public record NotificationPage(List<NotificationAttempt> attempts, String nextCursor) {
}
