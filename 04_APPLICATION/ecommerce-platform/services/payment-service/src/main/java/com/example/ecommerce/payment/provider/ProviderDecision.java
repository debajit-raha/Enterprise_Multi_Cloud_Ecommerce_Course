package com.example.ecommerce.payment.provider;

public record ProviderDecision(boolean approved, String providerReference, String failureCode) {
}
