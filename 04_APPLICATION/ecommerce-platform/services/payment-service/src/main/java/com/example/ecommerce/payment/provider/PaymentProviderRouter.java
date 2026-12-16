package com.example.ecommerce.payment.provider;

import org.springframework.context.annotation.Primary;
import org.springframework.stereotype.Component;

/**
 * ACL router selecting the provider adapter by normalized provider code. Business services never
 * receive card data; only tokenized references and provider decisions cross this boundary.
 */
@Primary
@Component
public class PaymentProviderRouter implements PaymentProvider {
    private final SyntheticPaymentProvider synthetic;
    private final SandboxPaymentProvider sandbox;

    public PaymentProviderRouter(
            SyntheticPaymentProvider synthetic,
            SandboxPaymentProvider sandbox) {
        this.synthetic = synthetic;
        this.sandbox = sandbox;
    }

    @Override
    public ProviderDecision authorize(String provider, String paymentMethodToken, long amountMinor, String currency) {
        if ("synthetic".equals(provider)) {
            return synthetic.authorize(provider, paymentMethodToken, amountMinor, currency);
        }
        if (SandboxPaymentProvider.PROVIDER.equals(provider)) {
            return sandbox.authorize(provider, paymentMethodToken, amountMinor, currency);
        }
        throw new IllegalArgumentException("Unsupported payment provider: " + provider);
    }

    @Override
    public ProviderDecision capture(String provider, String providerReference) {
        if ("synthetic".equals(provider)) {
            return synthetic.capture(provider, providerReference);
        }
        if (SandboxPaymentProvider.PROVIDER.equals(provider)) {
            return sandbox.capture(provider, providerReference);
        }
        throw new IllegalArgumentException("Unsupported payment provider: " + provider);
    }

    @Override
    public ProviderDecision refund(String provider, String providerReference, long amountMinor) {
        if ("synthetic".equals(provider)) {
            return synthetic.refund(provider, providerReference, amountMinor);
        }
        if (SandboxPaymentProvider.PROVIDER.equals(provider)) {
            return sandbox.refund(provider, providerReference, amountMinor);
        }
        throw new IllegalArgumentException("Unsupported payment provider: " + provider);
    }
}
