package com.example.ecommerce.payment.provider;

import com.example.ecommerce.payment.config.PaymentProviderProperties;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

import java.util.UUID;

/**
 * Local deterministic sandbox adapter behind PaymentProvider ACL. No card data is accepted or
 * stored; only a synthetic token and provider reference cross the boundary. A real sandbox HTTP
 * adapter can replace this implementation when a provider sandbox account is approved.
 */
@Component
public class SandboxPaymentProvider implements PaymentProvider {
    public static final String PROVIDER = "sandbox";

    private final PaymentProviderProperties properties;

    public SandboxPaymentProvider(PaymentProviderProperties properties) {
        if (!StringUtils.hasText(properties.getSandboxApiKey())) {
            throw new IllegalStateException("ecommerce.payments.provider.sandbox-api-key must not be blank");
        }
        this.properties = properties;
    }

    @Override
    public ProviderDecision authorize(String provider, String paymentMethodToken, long amountMinor, String currency) {
        requireSandbox(provider);
        requireSandboxKey();
        if (paymentMethodToken.startsWith("tok_sandbox_declined")) {
            return new ProviderDecision(false, null, "SANDBOX_DECLINED");
        }
        if (paymentMethodToken.startsWith("tok_sandbox_unavailable")) {
            return new ProviderDecision(false, null, "SANDBOX_UNAVAILABLE");
        }
        return new ProviderDecision(true, "sbx_" + UUID.randomUUID().toString().replace("-", ""), null);
    }

    @Override
    public ProviderDecision capture(String provider, String providerReference) {
        requireSandbox(provider);
        requireSandboxKey();
        if (providerReference == null || !providerReference.startsWith("sbx_")) {
            return new ProviderDecision(false, providerReference, "INVALID_SANDBOX_REFERENCE");
        }
        return new ProviderDecision(true, providerReference, null);
    }

    @Override
    public ProviderDecision refund(String provider, String providerReference, long amountMinor) {
        requireSandbox(provider);
        requireSandboxKey();
        if (providerReference == null || !providerReference.startsWith("sbx_")) {
            return new ProviderDecision(false, providerReference, "INVALID_SANDBOX_REFERENCE");
        }
        return new ProviderDecision(true, "sbxref_" + UUID.randomUUID().toString().replace("-", ""), null);
    }

    private void requireSandbox(String provider) {
        if (!PROVIDER.equals(provider)) {
            throw new IllegalArgumentException("Unsupported sandbox provider: " + provider);
        }
    }

    private void requireSandboxKey() {
        if (!StringUtils.hasText(properties.getSandboxApiKey())) {
            throw new IllegalStateException("Sandbox provider API key is not configured");
        }
    }
}
