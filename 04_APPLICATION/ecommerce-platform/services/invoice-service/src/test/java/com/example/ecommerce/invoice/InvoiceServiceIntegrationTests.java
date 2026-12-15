package com.example.ecommerce.invoice;

import com.example.ecommerce.invoice.service.FileValidation;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class InvoiceServiceIntegrationTests {
    static final String MINIO_IMAGE =
            "cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a";
    static final String BUCKET = "invoice-documents";

    private static final class MinioContainer extends GenericContainer<MinioContainer> {
        MinioContainer(DockerImageName image) {
            super(image);
            addEnv("MINIO_ROOT_USER", "minioadmin");
            addEnv("MINIO_ROOT_PASSWORD", "minioadmin");
            setCommand("server", "/tmp/data", "--address", ":9000", "--console-address", ":9001");
            addExposedPort(9000);
            setWaitStrategy(Wait.forHttp("/minio/health/live").forPort(9000)
                    .withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));
    static final MinioContainer MINIO = new MinioContainer(DockerImageName.parse(MINIO_IMAGE));

    static {
        POSTGRES.start();
        MINIO.start();
    }

    @DynamicPropertySource
    static void externalProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.invoices.storage.endpoint",
                () -> "http://127.0.0.1:" + MINIO.getMappedPort(9000));
        registry.add("ecommerce.invoices.storage.region", () -> "us-east-1");
        registry.add("ecommerce.invoices.storage.access-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.secret-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.bucket", () -> BUCKET);
        registry.add("ecommerce.invoices.storage.presign-ttl", () -> "PT10M");
        registry.add("ecommerce.invoices.storage.max-size-bytes", () -> "10485760");
    }

    @AfterAll
    static void stopContainers() {
        MINIO.close();
        POSTGRES.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void uploadRequestCompleteDownloadLifecycleAndIdempotencyWork() throws Exception {
        byte[] bytes = "%PDF-1.4 synthetic invoice proof".getBytes(StandardCharsets.US_ASCII);
        String sha256 = FileValidation.sha256Hex(bytes);
        String requestBody = uploadBody("ord_inv_1", "invoice.pdf", "application/pdf", bytes.length, sha256);

        HttpResponse<String> uploadRequest = post("/v1/invoices/upload-requests", "up-inv-1", "corr-inv-1", requestBody);
        assertEquals(201, uploadRequest.statusCode(), uploadRequest.body());
        String invoiceId = JsonPath.read(uploadRequest.body(), "$.invoiceId");
        String objectKey = JsonPath.read(uploadRequest.body(), "$.objectKey");
        String uploadUrl = JsonPath.read(uploadRequest.body(), "$.uploadUrl");
        assertTrue(invoiceId.startsWith("inv_"));
        assertEquals("UPLOAD_REQUESTED", JsonPath.read(uploadRequest.body(), "$.status"));
        assertTrue(objectKey.startsWith("uploads/" + invoiceId + "/"));
        assertNotNull(uploadUrl);
        assertEquals("corr-inv-1", uploadRequest.headers().firstValue("X-Correlation-Id").orElse(null));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.upload_requested.v1'
                """, Integer.class, invoiceId));

        HttpResponse<String> replay = post("/v1/invoices/upload-requests", "up-inv-1", "corr-inv-2", requestBody);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(invoiceId, JsonPath.read(replay.body(), "$.invoiceId"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM invoices WHERE order_id = 'ord_inv_1'", Integer.class));

        HttpResponse<String> conflict = post("/v1/invoices/upload-requests", "up-inv-1", "corr-inv-3",
                uploadBody("ord_inv_1", "invoice.pdf", "application/pdf", bytes.length, "0".repeat(64)));
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));

        HttpResponse<String> putResponse = putPresigned(uploadUrl, bytes, "application/pdf");
        assertEquals(200, putResponse.statusCode(), putResponse.body());

        HttpResponse<String> complete = postNoBody("/v1/invoices/" + invoiceId + "/complete",
                "complete-inv-1", "corr-inv-4");
        assertEquals(200, complete.statusCode(), complete.body());
        assertEquals("PROCESSED", JsonPath.read(complete.body(), "$.status"));
        assertNotNull(JsonPath.read(complete.body(), "$.processedAt"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = ?", Integer.class, invoiceId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.processed.v1'
                """, Integer.class, invoiceId));

        HttpResponse<String> completeReplay = postNoBody("/v1/invoices/" + invoiceId + "/complete",
                "complete-inv-2", "corr-inv-5");
        assertEquals(200, completeReplay.statusCode(), completeReplay.body());
        assertEquals("PROCESSED", JsonPath.read(completeReplay.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = ?", Integer.class, invoiceId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.processed.v1'
                """, Integer.class, invoiceId));

        HttpResponse<String> fetched = get("/v1/invoices/" + invoiceId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals("PROCESSED", JsonPath.read(fetched.body(), "$.status"));
        assertEquals("invoice.pdf", JsonPath.read(fetched.body(), "$.fileName"));

        HttpResponse<String> download = get("/v1/invoices/" + invoiceId + "/download-url");
        assertEquals(200, download.statusCode(), download.body());
        String downloadUrl = JsonPath.read(download.body(), "$.downloadUrl");
        HttpResponse<byte[]> downloaded = client.send(
                HttpRequest.newBuilder(URI.create(downloadUrl)).timeout(Duration.ofSeconds(10)).GET().build(),
                HttpResponse.BodyHandlers.ofByteArray());
        assertEquals(200, downloaded.statusCode());
        assertEquals(sha256, FileValidation.sha256Hex(downloaded.body()));
    }

    @Test
    void invalidMagicBytesAndChecksumMoveObjectToQuarantine() throws Exception {
        byte[] notPdf = "this is not a pdf".getBytes(StandardCharsets.US_ASCII);
        String badMagicSha = FileValidation.sha256Hex(notPdf);
        HttpResponse<String> badMagicRequest = post("/v1/invoices/upload-requests", "up-quar-1", "corr-quar-1",
                uploadBody("ord_inv_quar_1", "bad.pdf", "application/pdf", notPdf.length, badMagicSha));
        assertEquals(201, badMagicRequest.statusCode(), badMagicRequest.body());
        String badMagicId = JsonPath.read(badMagicRequest.body(), "$.invoiceId");
        String badMagicUrl = JsonPath.read(badMagicRequest.body(), "$.uploadUrl");
        assertEquals(200, putPresigned(badMagicUrl, notPdf, "application/pdf").statusCode());
        HttpResponse<String> badMagicComplete = postNoBody("/v1/invoices/" + badMagicId + "/complete",
                "complete-quar-1", "corr-quar-2");
        assertEquals(200, badMagicComplete.statusCode(), badMagicComplete.body());
        assertEquals("QUARANTINED", JsonPath.read(badMagicComplete.body(), "$.status"));
        assertEquals("MAGIC_BYTES_MISMATCH", JsonPath.read(badMagicComplete.body(), "$.failureReason"));
        String quarantinedKey = JsonPath.read(badMagicComplete.body(), "$.objectKey");
        assertTrue(quarantinedKey.startsWith("quarantine/"));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = ?", Integer.class, badMagicId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.failed.v1'
                """, Integer.class, badMagicId));
        String failedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'invoices.invoice.failed.v1'
                """, String.class, badMagicId);
        assertTrue(failedPayload.contains("MAGIC_BYTES_MISMATCH"));
        assertTrue(failedPayload.contains("quarantine/"));

        HttpResponse<String> downloadNotReady = get("/v1/invoices/" + badMagicId + "/download-url");
        assertEquals(409, downloadNotReady.statusCode(), downloadNotReady.body());
        assertEquals("INVOICE_NOT_READY", JsonPath.read(downloadNotReady.body(), "$.code"));

        byte[] goodPdf = "%PDF-1.7 valid bytes".getBytes(StandardCharsets.US_ASCII);
        HttpResponse<String> checksumRequest = post("/v1/invoices/upload-requests", "up-quar-2", "corr-quar-3",
                uploadBody("ord_inv_quar_2", "wrong-sha.pdf", "application/pdf", goodPdf.length, "a".repeat(64)));
        assertEquals(201, checksumRequest.statusCode(), checksumRequest.body());
        String checksumId = JsonPath.read(checksumRequest.body(), "$.invoiceId");
        String checksumUrl = JsonPath.read(checksumRequest.body(), "$.uploadUrl");
        assertEquals(200, putPresigned(checksumUrl, goodPdf, "application/pdf").statusCode());
        HttpResponse<String> checksumComplete = postNoBody("/v1/invoices/" + checksumId + "/complete",
                "complete-quar-2", "corr-quar-4");
        assertEquals(200, checksumComplete.statusCode(), checksumComplete.body());
        assertEquals("QUARANTINED", JsonPath.read(checksumComplete.body(), "$.status"));
        assertEquals("CHECKSUM_MISMATCH", JsonPath.read(checksumComplete.body(), "$.failureReason"));
    }

    @Test
    void missingUploadValidationNotFoundAndHealthContractsWork() throws Exception {
        byte[] bytes = "%PDF-1.4 missing upload".getBytes(StandardCharsets.US_ASCII);
        String sha256 = FileValidation.sha256Hex(bytes);
        HttpResponse<String> uploadRequest = post("/v1/invoices/upload-requests", "up-missing-1", "corr-missing-1",
                uploadBody("ord_inv_missing_1", "missing.pdf", "application/pdf", bytes.length, sha256));
        assertEquals(201, uploadRequest.statusCode(), uploadRequest.body());
        String invoiceId = JsonPath.read(uploadRequest.body(), "$.invoiceId");
        HttpResponse<String> complete = postNoBody("/v1/invoices/" + invoiceId + "/complete",
                "complete-missing-1", "corr-missing-2");
        assertEquals(409, complete.statusCode(), complete.body());
        assertEquals("INVOICE_UPLOAD_NOT_READY", JsonPath.read(complete.body(), "$.code"));

        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/invoices/upload-requests"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString(uploadBody(
                        "ord_x", "x.pdf", "application/pdf", bytes.length, sha256)))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));

        HttpResponse<String> invalid = post("/v1/invoices/upload-requests", "up-invalid-1", "corr-invalid-1", """
                {"orderId":"","fileName":"bad name","contentType":"text/plain","sizeBytes":0,"sha256":"short"}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> unsupportedType = post("/v1/invoices/upload-requests", "up-invalid-2", "corr-invalid-2",
                uploadBody("ord_inv_x", "file.txt", "text/plain", 5, "b".repeat(64)));
        assertEquals(400, unsupportedType.statusCode(), unsupportedType.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(unsupportedType.body(), "$.code"));

        HttpResponse<String> notFound = get("/v1/invoices/inv_missing");
        assertEquals(404, notFound.statusCode(), notFound.body());
        assertEquals("INVOICE_NOT_FOUND", JsonPath.read(notFound.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("invoice-service"));
    }

    private static String uploadBody(String orderId, String fileName, String contentType, long size, String sha256) {
        return """
                {"orderId":"%s","fileName":"%s","contentType":"%s","sizeBytes":%d,"sha256":"%s"}
                """.formatted(orderId, fileName, contentType, size, sha256);
    }

    private HttpResponse<String> putPresigned(String url, byte[] bytes, String contentType) throws Exception {
        HttpRequest request = HttpRequest.newBuilder(URI.create(url))
                .header("Content-Type", contentType)
                .timeout(Duration.ofSeconds(10))
                .PUT(HttpRequest.BodyPublishers.ofByteArray(bytes))
                .build();
        return client.send(request, HttpResponse.BodyHandlers.ofString());
    }

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> postNoBody(String path, String idempotencyKey, String correlationId)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.noBody())
                .build());
    }

    private HttpResponse<String> get(String path) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
    }

    private HttpResponse<String> send(HttpRequest request) throws Exception {
        return client.send(request, HttpResponse.BodyHandlers.ofString());
    }
}
