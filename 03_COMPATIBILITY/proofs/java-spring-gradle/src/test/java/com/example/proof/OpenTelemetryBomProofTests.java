package com.example.proof;

import io.opentelemetry.api.common.AttributeKey;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

class OpenTelemetryBomProofTests {
    @Test
    void opentelemetryApiFromBomResolves() {
        String version = AttributeKey.class.getPackage().getImplementationVersion();
        assertEquals("1.69.0", version);
    }
}
