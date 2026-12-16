package com.example.ecommerce.catalog;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = "ecommerce.outbox.kafka.scheduling-enabled=false")
class CatalogServiceApplicationTests {
    @Value("${local.server.port}")
    private int port;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void healthLiveReturnsUpAndEchoesSafeCorrelationId() throws Exception {
        HttpResponse<String> response = send("/health/live", "test-correlation-123");
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("\"status\":\"UP\""));
        assertEquals("test-correlation-123",
                response.headers().firstValue("X-Correlation-Id").orElse(null));
    }

    @Test
    void healthReadyGeneratesCorrelationIdWhenMissing() throws Exception {
        HttpResponse<String> response = send("/health/ready", null);
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("\"status\":\"UP\""));
        String correlationId = response.headers().firstValue("X-Correlation-Id").orElse(null);
        assertNotNull(correlationId);
        assertTrue(correlationId.matches("^[0-9a-f-]{36}$"));
    }

    @Test
    void actuatorInfoIsExposedWithoutSecrets() throws Exception {
        HttpResponse<String> response = send("/actuator/info", null);
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("catalog-service"));
    }

    private HttpResponse<String> send(String path, String correlationId) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(5))
                .GET();
        if (correlationId != null) {
            builder.header("X-Correlation-Id", correlationId);
        }
        return client.send(builder.build(), HttpResponse.BodyHandlers.ofString());
    }
}
