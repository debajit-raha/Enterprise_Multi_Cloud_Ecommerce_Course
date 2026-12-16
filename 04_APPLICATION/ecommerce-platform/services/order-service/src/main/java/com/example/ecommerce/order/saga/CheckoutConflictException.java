package com.example.ecommerce.order.saga;

public class CheckoutConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    private final String reasonCode;
    private final String failedStep;

    public CheckoutConflictException(String reasonCode, String failedStep, String message) {
        super(message);
        this.reasonCode = reasonCode;
        this.failedStep = failedStep;
    }

    public CheckoutConflictException(String reasonCode, String failedStep, String message, Throwable cause) {
        super(message, cause);
        this.reasonCode = reasonCode;
        this.failedStep = failedStep;
    }

    public String reasonCode() {
        return reasonCode;
    }

    public String failedStep() {
        return failedStep;
    }
}
