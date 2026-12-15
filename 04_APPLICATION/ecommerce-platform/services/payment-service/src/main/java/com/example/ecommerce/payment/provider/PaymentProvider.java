package com.example.ecommerce.payment.provider;

public interface PaymentProvider {
    ProviderDecision authorize(String provider, String paymentMethodToken, long amountMinor, String currency);

    ProviderDecision capture(String provider, String providerReference);

    ProviderDecision refund(String provider, String providerReference, long amountMinor);
}
