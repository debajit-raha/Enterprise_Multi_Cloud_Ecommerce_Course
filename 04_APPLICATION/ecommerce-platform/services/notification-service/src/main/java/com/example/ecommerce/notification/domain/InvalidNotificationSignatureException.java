package com.example.ecommerce.notification.domain;

public class InvalidNotificationSignatureException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvalidNotificationSignatureException() {
        super("Notification receipt signature is invalid or expired");
    }
}
