package com.example.ecommerce.order;

import com.example.ecommerce.platform.observability.SensitiveDataScrubber;
import com.example.ecommerce.platform.observability.TraceContext;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {
                "ecommerce.outbox.kafka.scheduling-enabled=false",
                "ecommerce.checkout.saga.enabled=false",
                "management.tracing.enabled=false"
        })
class ObservabilityIntegrationTests {
    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

    static {
        POSTGRES.start();
    }

    @DynamicPropertySource
    static void datasource(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
    }

    @AfterAll
    static void stopContainers() {
        POSTGRES.close();
    }

    @LocalServerPort
    private int port;

    @Test
    void httpTraceparentPrometheusMetricsAndRedactionScrubberWork() throws Exception {
        String incoming = "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01";
        try (HttpClient client = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(5)).build()) {
            HttpRequest request = HttpRequest.newBuilder()
                    .uri(URI.create("http://127.0.0.1:" + port + "/health/live"))
                    .header("traceparent", incoming)
                    .header("X-Correlation-Id", "corr-obs-unit")
                    .timeout(Duration.ofSeconds(5))
                    .GET()
                    .build();
            HttpResponse<String> response = client.send(request, HttpResponse.BodyHandlers.ofString());
            assertEquals(200, response.statusCode(), response.body());
            String outgoing = response.headers().firstValue("traceparent").orElse(null);
            assertNotNull(outgoing);
            TraceContext.ParsedTraceparent parsed = TraceContext.parse(outgoing);
            assertNotNull(parsed);
            assertEquals("4bf92f3577b34da6a3ce929d0e0e4736", parsed.traceId());
            assertNotEquals("00f067aa0ba902b7", parsed.spanId());
            assertEquals("corr-obs-unit", response.headers().firstValue("X-Correlation-Id").orElse(null));

            HttpResponse<String> metrics = client.send(HttpRequest.newBuilder()
                    .uri(URI.create("http://127.0.0.1:" + port + "/actuator/prometheus"))
                    .timeout(Duration.ofSeconds(5))
                    .GET()
                    .build(), HttpResponse.BodyHandlers.ofString());
            assertEquals(200, metrics.statusCode(), metrics.body());
            assertTrue(metrics.body().contains("http_server_requests"), "expected Micrometer HTTP metrics");
            assertTrue(metrics.body().contains("service=\"order-service\""), "expected service tag on metrics");
        }
    }

    @Test
    void traceContextRejectsInvalidTraceparentAndScrubberRemovesSensitiveValues() {
        assertEquals(null, TraceContext.parse("00-00000000000000000000000000000000-00f067aa0ba902b7-01"));
        assertEquals(null, TraceContext.parse("garbage"));
        String generated = TraceContext.newTraceparent(null);
        assertNotNull(TraceContext.parse(generated));
        String scrubbed = SensitiveDataScrubber.scrub(
                "Authorization: Bearer abc.def.ghi email=cust_e2e@example.invalid card=4111 1111 1111 1111 "
                        + "url=https://host/x?X-Amz-Signature=deadbeef&access_token=topsecret");
        assertFalse(scrubbed.contains("abc.def.ghi"));
        assertFalse(scrubbed.contains("cust_e2e@example.invalid"));
        assertFalse(scrubbed.contains("4111 1111 1111 1111"));
        assertFalse(scrubbed.contains("deadbeef"));
        assertFalse(scrubbed.contains("topsecret"));
    }
}
