package com.example.ecommerce.order.saga;

public class CheckoutDependencyException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    private final String step;
    private final String reasonCode;
    private final boolean retryable;

    public CheckoutDependencyException(String step, String reasonCode, String message, boolean retryable) {
        super(message);
        this.step = step;
        this.reasonCode = reasonCode;
        this.retryable = retryable;
    }

    public CheckoutDependencyException(
            String step, String reasonCode, String message, boolean retryable, Throwable cause) {
        super(message, cause);
        this.step = step;
        this.reasonCode = reasonCode;
        this.retryable = retryable;
    }

    public String step() {
        return step;
    }

    public String reasonCode() {
        return reasonCode;
    }

    public boolean retryable() {
        return retryable;
    }
}
