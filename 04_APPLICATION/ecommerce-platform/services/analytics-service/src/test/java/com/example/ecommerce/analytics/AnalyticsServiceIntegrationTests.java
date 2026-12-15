package com.example.ecommerce.analytics;

import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class AnalyticsServiceIntegrationTests {
    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

    static {
        POSTGRES.start();
    }

    @DynamicPropertySource
    static void datasourceProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
    }

    @AfterAll
    static void stopPostgres() {
        POSTGRES.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @BeforeEach
    void seedReadModels() {
        jdbcTemplate.update("DELETE FROM sales_daily");
        jdbcTemplate.update("DELETE FROM order_rate");
        jdbcTemplate.update("DELETE FROM failure_signals");
        jdbcTemplate.update("""
                INSERT INTO sales_daily (day, currency, order_count, gross_minor, updated_at)
                VALUES (DATE '2026-12-14', 'USD', 2, 5000, TIMESTAMPTZ '2026-12-14T23:00:00Z'),
                       (DATE '2026-12-15', 'USD', 3, 7500, TIMESTAMPTZ '2026-12-15T23:00:00Z'),
                       (DATE '2026-12-15', 'EUR', 1, 1000, TIMESTAMPTZ '2026-12-15T23:00:00Z')
                """);
        jdbcTemplate.update("""
                INSERT INTO order_rate (minute, order_count, updated_at)
                VALUES (TIMESTAMPTZ '2026-12-15T12:00:00Z', 1, TIMESTAMPTZ '2026-12-15T12:01:00Z'),
                       (TIMESTAMPTZ '2026-12-15T12:01:00Z', 2, TIMESTAMPTZ '2026-12-15T12:02:00Z'),
                       (TIMESTAMPTZ '2026-12-15T13:00:00Z', 5, TIMESTAMPTZ '2026-12-15T13:01:00Z')
                """);
        jdbcTemplate.update("""
                INSERT INTO failure_signals (day, source, reason_code, failure_count, updated_at)
                VALUES (DATE '2026-12-15', 'PAYMENT', 'PROVIDER_DECLINED', 2, TIMESTAMPTZ '2026-12-15T12:00:00Z'),
                       (DATE '2026-12-15', 'INVOICE', 'MAGIC_BYTES_MISMATCH', 1, TIMESTAMPTZ '2026-12-15T12:00:00Z'),
                       (DATE '2026-12-14', 'PAYMENT', 'PROVIDER_DECLINED', 1, TIMESTAMPTZ '2026-12-14T12:00:00Z')
                """);
    }

    @Test
    void readOnlyAnalyticsQueriesReturnAggregatedReadModels() throws Exception {
        HttpResponse<String> sales = get(
                "/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD");
        assertEquals(200, sales.statusCode(), sales.body());
        assertEquals(5, ((Number) JsonPath.read(sales.body(), "$.totalOrderCount")).intValue());
        assertEquals(12500, ((Number) JsonPath.read(sales.body(), "$.totalGrossMinor")).intValue());
        assertEquals(2, ((List<?>) JsonPath.read(sales.body(), "$.days")).size());
        assertEquals("2026-12-14", JsonPath.read(sales.body(), "$.days[0].day"));
        assertEquals(7500, ((Number) JsonPath.read(sales.body(), "$.days[1].grossMinor")).intValue());
        assertEquals("USD", JsonPath.read(sales.body(), "$.currency"));

        HttpResponse<String> eurSales = get(
                "/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=EUR");
        assertEquals(200, eurSales.statusCode(), eurSales.body());
        assertEquals(1, ((Number) JsonPath.read(eurSales.body(), "$.totalOrderCount")).intValue());
        assertEquals(1000, ((Number) JsonPath.read(eurSales.body(), "$.totalGrossMinor")).intValue());

        HttpResponse<String> rate = get(
                "/v1/analytics/order-rate?from=2026-12-15T12:00:00Z&to=2026-12-15T12:01:00Z");
        assertEquals(200, rate.statusCode(), rate.body());
        assertEquals(3, ((Number) JsonPath.read(rate.body(), "$.totalOrderCount")).intValue());
        assertEquals(2, ((List<?>) JsonPath.read(rate.body(), "$.buckets")).size());
        assertEquals(2, ((Number) JsonPath.read(rate.body(), "$.buckets[1].orderCount")).intValue());

        HttpResponse<String> failures = get(
                "/v1/analytics/failures?from=2026-12-14&to=2026-12-15");
        assertEquals(200, failures.statusCode(), failures.body());
        assertEquals(4, ((Number) JsonPath.read(failures.body(), "$.totalFailures")).intValue());
        assertEquals(3, ((List<?>) JsonPath.read(failures.body(), "$.signals")).size());

        HttpResponse<String> paymentFailures = get(
                "/v1/analytics/failures?from=2026-12-14&to=2026-12-15&source=payment");
        assertEquals(200, paymentFailures.statusCode(), paymentFailures.body());
        assertEquals(3, ((Number) JsonPath.read(paymentFailures.body(), "$.totalFailures")).intValue());
        assertEquals("PAYMENT", JsonPath.read(paymentFailures.body(), "$.source"));
    }

    @Test
    void emptyReadModelsReturnZeroTotals() throws Exception {
        jdbcTemplate.update("DELETE FROM sales_daily");
        HttpResponse<String> sales = get(
                "/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=GBP");
        assertEquals(200, sales.statusCode(), sales.body());
        assertEquals(0, ((Number) JsonPath.read(sales.body(), "$.totalOrderCount")).intValue());
        assertEquals(0, ((Number) JsonPath.read(sales.body(), "$.totalGrossMinor")).intValue());
        assertEquals(0, ((List<?>) JsonPath.read(sales.body(), "$.days")).size());
    }

    @Test
    void validationNoWriteEndpointsAndHealthContractsWork() throws Exception {
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/sales-summary?from=bad&to=2026-12-15&currency=USD").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-14&currency=USD").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=usd").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/failures?from=2026-12-15&to=2026-12-15&source=UNKNOWN").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/order-rate?from=2026-12-01T00:00:00Z&to=2026-12-15T00:00:00Z").body(),
                "$.code"));
        HttpResponse<String> missingParam = get("/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15");
        assertEquals(400, missingParam.statusCode(), missingParam.body());
        assertEquals("MISSING_PARAMETER", JsonPath.read(missingParam.body(), "$.code"));

        for (String method : List.of("POST", "PUT", "DELETE")) {
            HttpRequest.Builder builder = HttpRequest.newBuilder()
                    .uri(URI.create("http://localhost:" + port + "/v1/analytics/sales-summary"))
                    .header("Content-Type", "application/json")
                    .timeout(Duration.ofSeconds(5));
            if ("POST".equals(method)) {
                builder.POST(HttpRequest.BodyPublishers.ofString("{}"));
            } else if ("PUT".equals(method)) {
                builder.PUT(HttpRequest.BodyPublishers.ofString("{}"));
            } else {
                builder.DELETE();
            }
            HttpResponse<String> response = client.send(builder.build(), HttpResponse.BodyHandlers.ofString());
            assertEquals(405, response.statusCode(), method + " body=" + response.body());
        }

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("analytics-service"));
        assertNotNull(live.headers().firstValue("X-Correlation-Id").orElse(null));
    }

    private HttpResponse<String> get(String path) throws Exception {
        return client.send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build(), HttpResponse.BodyHandlers.ofString());
    }
}
