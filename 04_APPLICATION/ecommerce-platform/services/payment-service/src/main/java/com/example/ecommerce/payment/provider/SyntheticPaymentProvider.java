package com.example.ecommerce.payment.provider;

import org.springframework.stereotype.Component;

import java.util.UUID;

/**
 * Local deterministic course adapter. It never receives or stores card data and makes no external
 * calls. A real provider sandbox adapter replaces this in a later bounded slice.
 */
@Component
public class SyntheticPaymentProvider implements PaymentProvider {
    private static final String SUPPORTED_PROVIDER = "synthetic";

    @Override
    public ProviderDecision authorize(String provider, String paymentMethodToken, long amountMinor, String currency) {
        requireSupported(provider);
        if (paymentMethodToken.startsWith("tok_declined")) {
            return new ProviderDecision(false, null, "PROVIDER_DECLINED");
        }
        if (paymentMethodToken.startsWith("tok_unavailable")) {
            return new ProviderDecision(false, null, "PROVIDER_UNAVAILABLE");
        }
        return new ProviderDecision(true, "prov_" + UUID.randomUUID().toString().replace("-", ""), null);
    }

    @Override
    public ProviderDecision capture(String provider, String providerReference) {
        requireSupported(provider);
        return new ProviderDecision(true, providerReference, null);
    }

    @Override
    public ProviderDecision refund(String provider, String providerReference, long amountMinor) {
        requireSupported(provider);
        return new ProviderDecision(true, "provref_" + UUID.randomUUID().toString().replace("-", ""), null);
    }

    private static void requireSupported(String provider) {
        if (!SUPPORTED_PROVIDER.equals(provider)) {
            throw new IllegalArgumentException("Unsupported payment provider: " + provider);
        }
    }
}
