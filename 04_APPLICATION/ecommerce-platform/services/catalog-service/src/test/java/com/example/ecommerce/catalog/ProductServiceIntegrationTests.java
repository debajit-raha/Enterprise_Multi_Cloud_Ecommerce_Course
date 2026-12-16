package com.example.ecommerce.catalog;

import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.utility.DockerImageName;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeValue;
import software.amazon.awssdk.services.dynamodb.model.ScanRequest;
import software.amazon.awssdk.services.dynamodb.model.ScanResponse;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.URLEncoder;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = "ecommerce.outbox.kafka.scheduling-enabled=false")
class ProductServiceIntegrationTests {
    private static final String DYNAMODB_IMAGE =
            "amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86";
    private static final String TABLE_NAME = "ecom-catalog-test";
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "catalog-proof";
    private static final String AUDIENCE = "catalog-service";
    private static final String ADMIN_USER = "admin-user";
    private static final String ADMIN_PASSWORD = "admin-pass";
    private static final String READER_USER = "reader-user";
    private static final String READER_PASSWORD = "reader-pass";
    private static final String WRITER_USER = "writer-user";
    private static final String WRITER_PASSWORD = "writer-pass";

    private static final class DynamoDbLocalContainer extends GenericContainer<DynamoDbLocalContainer> {
        DynamoDbLocalContainer() {
            super(DockerImageName.parse(DYNAMODB_IMAGE));
            addExposedPort(8000);
            setCommand("-jar", "DynamoDBLocal.jar", "-inMemory", "-sharedDb");
            setWaitStrategy(Wait.forListeningPort().withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

    private static final class KeycloakContainer extends GenericContainer<KeycloakContainer> {
        KeycloakContainer() {
            super(DockerImageName.parse(KEYCLOAK_IMAGE));
            addEnv("KC_BOOTSTRAP_ADMIN_USERNAME", "admin");
            addEnv("KC_BOOTSTRAP_ADMIN_PASSWORD", "admin");
            setCommand("start-dev");
            addExposedPort(8080);
            setWaitStrategy(Wait.forLogMessage(".*Listening on: http://0.0.0.0:8080.*", 1)
                    .withStartupTimeout(Duration.ofSeconds(120)));
        }
    }

    static final DynamoDbLocalContainer DYNAMODB = new DynamoDbLocalContainer();
    static KeycloakContainer KEYCLOAK = new KeycloakContainer();
    static String adminToken;
    static String readerToken;
    static String writerToken;
    static String wrongAudienceToken;

    static {
        KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(command -> {
            command.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIp("127.0.0.1"), ExposedPort.tcp(8080)));
        });
        DYNAMODB.start();
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String adminAccessToken = masterAdminToken();
        createRealm(adminAccessToken);
        createClientScope(adminAccessToken, "catalog.read");
        createClientScope(adminAccessToken, "catalog.write");
        createClient(adminAccessToken, AUDIENCE, true,
                List.of("catalog.read", "catalog.write"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_USER, ADMIN_PASSWORD);
        createUser(adminAccessToken, READER_USER, READER_PASSWORD);
        createUser(adminAccessToken, WRITER_USER, WRITER_PASSWORD);
        adminToken = passwordToken(AUDIENCE, ADMIN_USER, ADMIN_PASSWORD,
                "openid catalog.read catalog.write");
        readerToken = passwordToken(AUDIENCE, READER_USER, READER_PASSWORD, "openid catalog.read");
        writerToken = passwordToken(AUDIENCE, WRITER_USER, WRITER_PASSWORD, "openid catalog.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_USER, ADMIN_PASSWORD, "openid");
    }

    @DynamicPropertySource
    static void dynamoProperties(DynamicPropertyRegistry registry) {
        registry.add("ecommerce.catalog.endpoint",
                () -> "http://127.0.0.1:" + DYNAMODB.getMappedPort(8000));
        registry.add("ecommerce.catalog.region", () -> "us-east-1");
        registry.add("ecommerce.catalog.access-key", () -> "local");
        registry.add("ecommerce.catalog.secret-key", () -> "local");
        registry.add("ecommerce.catalog.table-name", () -> TABLE_NAME);
        registry.add("ecommerce.catalog.auto-create-table", () -> "true");
        registry.add("ecommerce.security.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
        registry.add("ecommerce.security.audience", () -> AUDIENCE);
    }

    @AfterAll
    static void stopContainers() {
        KEYCLOAK.close();
        DYNAMODB.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    private DynamoDbClient dynamoDbClient;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void createProductIsIdempotentEnforcesSkuUniquenessAndWritesOutbox() throws Exception {
        String body = productBody("SKU-CREATE-1", "Test Product One", 1299, "USD", "books");
        HttpResponse<String> created = post("/v1/products", "create-idem-1", "corr-create-1", body);
        assertEquals(201, created.statusCode(), created.body());
        String productId = JsonPath.read(created.body(), "$.productId");
        assertTrue(productId.startsWith("prd_"));
        assertEquals("SKU-CREATE-1", JsonPath.read(created.body(), "$.sku"));
        assertEquals("ACTIVE", JsonPath.read(created.body(), "$.status"));
        assertEquals(0L, ((Number) JsonPath.read(created.body(), "$.version")).longValue());
        assertEquals("corr-create-1", created.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> fetched = get("/v1/products/" + productId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals("Test Product One", JsonPath.read(fetched.body(), "$.title"));
        HttpResponse<String> bySku = get("/v1/products/by-sku/SKU-CREATE-1");
        assertEquals(200, bySku.statusCode(), bySku.body());
        assertEquals(productId, JsonPath.read(bySku.body(), "$.productId"));

        HttpResponse<String> replay = post("/v1/products", "create-idem-1", "corr-create-2", body);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(productId, JsonPath.read(replay.body(), "$.productId"));
        assertEquals(1, countProductItems("SKU#SKU-CREATE-1"));

        HttpResponse<String> idemConflict = post("/v1/products", "create-idem-1", "corr-create-3",
                productBody("SKU-CREATE-1", "Different Title", 1299, "USD", "books"));
        assertEquals(409, idemConflict.statusCode(), idemConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(idemConflict.body(), "$.code"));

        HttpResponse<String> duplicateSku = post("/v1/products", "create-idem-2", "corr-create-4",
                productBody("SKU-CREATE-1", "Another Product", 500, "USD", "books"));
        assertEquals(409, duplicateSku.statusCode(), duplicateSku.body());
        assertEquals("SKU_ALREADY_EXISTS", JsonPath.read(duplicateSku.body(), "$.code"));

        List<Map<String, AttributeValue>> outbox = outboxItems(productId);
        assertEquals(1, outbox.size());
        assertEquals("catalog.product.created.v1", outbox.get(0).get("EVENT_TYPE").s());
        assertTrue(outbox.get(0).get("PAYLOAD").s().contains(productId));
        assertTrue(outbox.get(0).get("PAYLOAD").s().contains("SKU-CREATE-1"));
    }

    @Test
    void updatePatchVersionConflictsAndArchiveFlowWork() throws Exception {
        HttpResponse<String> created = post("/v1/products", "update-idem-1", "corr-update-1",
                productBody("SKU-UPD-1", "Initial Product", 1000, "USD", "books"));
        assertEquals(201, created.statusCode(), created.body());
        String productId = JsonPath.read(created.body(), "$.productId");

        HttpResponse<String> put = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-1", "Updated Product", 1500, "USD", "books", "ACTIVE", 0));
        assertEquals(200, put.statusCode(), put.body());
        assertEquals("Updated Product", JsonPath.read(put.body(), "$.title"));
        assertEquals(1L, ((Number) JsonPath.read(put.body(), "$.version")).longValue());

        HttpResponse<String> stalePut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-1", "Stale Update", 1600, "USD", "books", "ACTIVE", 0));
        assertEquals(409, stalePut.statusCode(), stalePut.body());
        assertEquals("PRODUCT_VERSION_CONFLICT", JsonPath.read(stalePut.body(), "$.code"));

        HttpResponse<String> patch = patch("/v1/products/" + productId, """
                {"title":"Patched Product","category":"electronics","version":1}
                """);
        assertEquals(200, patch.statusCode(), patch.body());
        assertEquals("Patched Product", JsonPath.read(patch.body(), "$.title"));
        assertEquals("electronics", JsonPath.read(patch.body(), "$.category"));
        assertEquals(2L, ((Number) JsonPath.read(patch.body(), "$.version")).longValue());

        HttpResponse<String> stalePatch = patch("/v1/products/" + productId, """
                {"title":"Stale Patch","version":1}
                """);
        assertEquals(409, stalePatch.statusCode(), stalePatch.body());
        assertEquals("PRODUCT_VERSION_CONFLICT", JsonPath.read(stalePatch.body(), "$.code"));

        HttpResponse<String> other = post("/v1/products", "update-idem-2", "corr-update-2",
                productBody("SKU-UPD-EXISTING", "Existing SKU", 700, "USD", "toys"));
        assertEquals(201, other.statusCode(), other.body());
        HttpResponse<String> skuConflictPut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-EXISTING", "Patched Product", 1500, "USD", "electronics", "ACTIVE", 2));
        assertEquals(409, skuConflictPut.statusCode(), skuConflictPut.body());
        assertEquals("SKU_ALREADY_EXISTS", JsonPath.read(skuConflictPut.body(), "$.code"));

        HttpResponse<String> skuChangePut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-NEW", "Patched Product", 1500, "USD", "electronics", "ACTIVE", 2));
        assertEquals(200, skuChangePut.statusCode(), skuChangePut.body());
        assertEquals("SKU-UPD-NEW", JsonPath.read(skuChangePut.body(), "$.sku"));
        assertEquals(404, get("/v1/products/by-sku/SKU-UPD-1").statusCode());
        assertEquals(200, get("/v1/products/by-sku/SKU-UPD-NEW").statusCode());

        HttpResponse<String> archive = delete("/v1/products/" + productId + "?reason=OBSOLETE", "3");
        assertEquals(200, archive.statusCode(), archive.body());
        assertEquals("ARCHIVED", JsonPath.read(archive.body(), "$.status"));
        assertEquals(4L, ((Number) JsonPath.read(archive.body(), "$.version")).longValue());

        HttpResponse<String> archiveReplay = delete("/v1/products/" + productId + "?reason=OBSOLETE", "3");
        assertEquals(200, archiveReplay.statusCode(), archiveReplay.body());
        assertEquals("ARCHIVED", JsonPath.read(archiveReplay.body(), "$.status"));

        List<String> eventTypes = outboxItems(productId).stream()
                .map(item -> item.get("EVENT_TYPE").s())
                .toList();
        assertEquals(1, eventTypes.stream().filter("catalog.product.created.v1"::equals).count());
        assertEquals(3, eventTypes.stream().filter("catalog.product.updated.v1"::equals).count());
        assertEquals(1, eventTypes.stream().filter("catalog.product.archived.v1"::equals).count());
    }

    @Test
    void listFilteringCursorPaginationValidationAndHealthContractsWork() throws Exception {
        for (int i = 1; i <= 3; i++) {
            HttpResponse<String> created = post("/v1/products", "list-idem-" + i, "corr-list-" + i,
                    productBody("SKU-LIST-" + i, "List Product " + i, 100L * i, "USD", "garden"));
            assertEquals(201, created.statusCode(), created.body());
        }
        HttpResponse<String> firstPage = get("/v1/products?status=ACTIVE&category=garden&limit=2");
        assertEquals(200, firstPage.statusCode(), firstPage.body());
        assertEquals(2, ((List<?>) JsonPath.read(firstPage.body(), "$.products")).size());
        String cursor = JsonPath.read(firstPage.body(), "$.nextCursor");
        assertNotNull(cursor);
        HttpResponse<String> secondPage = get(
                "/v1/products?status=ACTIVE&category=garden&limit=2&cursor=" + cursor);
        assertEquals(200, secondPage.statusCode(), secondPage.body());
        assertEquals(1, ((List<?>) JsonPath.read(secondPage.body(), "$.products")).size());
        assertNull(JsonPath.read(secondPage.body(), "$.nextCursor"));

        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?status=UNKNOWN").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?limit=0").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?cursor=bm90LWEtY3Vyc29y").body(), "$.code"));
        assertEquals(404, get("/v1/products/prd_missing").statusCode());
        assertEquals(404, get("/v1/products/by-sku/NO-SUCH-SKU").statusCode());
        assertEquals(400, post("/v1/products", "bad-validation", "corr-validation",
                "{\"sku\":\"\",\"title\":\"\",\"priceAmountMinor\":-1,\"currency\":\"usd\",\"category\":\"\"}")
                .statusCode());
        assertEquals(400, postNoHeader("/v1/products", """
                {"sku":"SKU-NO-HEADER","title":"No Header","priceAmountMinor":1,"currency":"USD","category":"books"}
                """).statusCode());
        HttpResponse<String> archiveNoHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/products/prd_missing"))
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .DELETE()
                .build());
        assertEquals(400, archiveNoHeader.statusCode(), archiveNoHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(archiveNoHeader.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("catalog-service"));
    }

    @Test
    void concurrentCreatesWithSameSkuProduceExactlyOneSuccess() throws Exception {
        CountDownLatch ready = new CountDownLatch(2);
        CountDownLatch start = new CountDownLatch(1);
        try (ExecutorService executor = Executors.newFixedThreadPool(2)) {
            List<Future<Integer>> futures = new ArrayList<>();
            for (int i = 0; i < 2; i++) {
                int index = i;
                futures.add(executor.submit(() -> {
                    ready.countDown();
                    start.await();
                    return post("/v1/products", "concurrent-idem-" + index, "corr-concurrent-" + index,
                            productBody("SKU-CONCURRENT-1", "Concurrent Product " + index, 250, "USD", "toys"))
                            .statusCode();
                }));
            }
            ready.await();
            start.countDown();
            int created = 0;
            int conflicts = 0;
            for (Future<Integer> future : futures) {
                int status = future.get();
                if (status == 201) {
                    created++;
                } else if (status == 409) {
                    conflicts++;
                }
            }
            assertEquals(1, created);
            assertEquals(1, conflicts);
        }
        assertEquals(1, countProductItems("SKU#SKU-CONCURRENT-1"));
    }

    private List<Map<String, AttributeValue>> outboxItems(String aggregateId) {
        ScanResponse response = dynamoDbClient.scan(ScanRequest.builder()
                .tableName(TABLE_NAME)
                .filterExpression("begins_with(PK, :prefix) AND AGGREGATE_ID = :aggregateId")
                .expressionAttributeValues(Map.of(
                        ":prefix", AttributeValue.builder().s("OUTBOX#").build(),
                        ":aggregateId", AttributeValue.builder().s(aggregateId).build()))
                .build());
        return response.items();
    }

    private int countProductItems(String pk) {
        ScanResponse response = dynamoDbClient.scan(ScanRequest.builder()
                .tableName(TABLE_NAME)
                .filterExpression("PK = :pk")
                .expressionAttributeValues(Map.of(
                        ":pk", AttributeValue.builder().s(pk).build()))
                .build());
        return response.count() == null ? response.items().size() : response.count();
    }

    private static String productBody(
            String sku, String title, long priceAmountMinor, String currency, String category) {
        return """
                {"sku":"%s","title":"%s","priceAmountMinor":%d,"currency":"%s","category":"%s"}
                """.formatted(sku, title, priceAmountMinor, currency, category);
    }

    private static String updateBody(
            String sku, String title, long priceAmountMinor, String currency,
            String category, String status, long version) {
        return """
                {"sku":"%s","title":"%s","priceAmountMinor":%d,"currency":"%s","category":"%s","status":"%s","version":%d}
                """.formatted(sku, title, priceAmountMinor, currency, category, status, version);
    }

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> postNoHeader(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> put(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(10))
                .PUT(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> patch(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(10))
                .method("PATCH", HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> delete(String path, String ifMatch) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Authorization", "Bearer " + adminToken)
                .header("If-Match", ifMatch)
                .timeout(Duration.ofSeconds(10))
                .DELETE()
                .build());
    }

    private HttpResponse<String> get(String path) throws Exception {
        return getWithToken(path, adminToken);
    }

    private HttpResponse<String> getWithToken(String path, String token) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(5))
                .GET();
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> postWithToken(
            String path, String idempotencyKey, String token, String body) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> send(HttpRequest request) throws Exception {
        return client.send(request, HttpResponse.BodyHandlers.ofString());
    }
    @Test
    void securityEnforcesJwtAudienceAndScopesWithProblemDetails() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/products"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/products", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/products", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> readerGet = getWithToken("/v1/products?limit=5", readerToken);
        assertEquals(200, readerGet.statusCode(), readerGet.body());
        HttpResponse<String> readerPost = postWithToken("/v1/products", "security-idem-reader",
                readerToken, productBody("SKU-SEC-READER", "Reader Forbidden", 100, "USD", "books"));
        assertEquals(403, readerPost.statusCode(), readerPost.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerPost.body(), "$.code"));

        HttpResponse<String> writerGet = getWithToken("/v1/products?limit=5", writerToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));
        HttpResponse<String> writerPost = postWithToken("/v1/products", "security-idem-writer",
                writerToken, productBody("SKU-SEC-WRITER", "Writer Allowed", 200, "USD", "books"));
        assertEquals(201, writerPost.statusCode(), writerPost.body());
        assertEquals("SKU-SEC-WRITER", JsonPath.read(writerPost.body(), "$.sku"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private static String keycloakBase() {
        return "http://127.0.0.1:" + KEYCLOAK.getMappedPort(8080);
    }

    private static HttpResponse<String> sendStatic(HttpRequest request) throws Exception {
        try (HttpClient staticClient = HttpClient.newHttpClient()) {
            return staticClient.send(request, HttpResponse.BodyHandlers.ofString());
        }
    }

    private static String masterAdminToken() throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/master/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "grant_type=password&client_id=admin-cli&username=admin&password=admin"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static void createRealm(String token) throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "{\"realm\":\"" + REALM + "\",\"enabled\":true}"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClientScope(String token, String scopeName) throws Exception {
        String body = """
                {"name":"%s","description":"Catalog API scope %s","protocol":"openid-connect",
                 "attributes":{"include.in.token.scope":"true","display.on.consent.screen":"false"}}
                """.formatted(scopeName, scopeName);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/client-scopes"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClient(
            String token, String clientId, boolean withAudience, List<String> optionalScopes)
            throws Exception {
        String scopesJson = optionalScopes.stream()
                .map(scope -> "\"" + scope + "\"")
                .collect(java.util.stream.Collectors.joining(","));
        String mapper = withAudience
                ? """
                  "protocolMappers":[{"name":"catalog-audience","protocol":"openid-connect",
                   "protocolMapper":"oidc-audience-mapper",
                   "config":{"included.client.audience":"%s","access.token.claim":"true",
                   "id.token.claim":"false"}}],
                  """.formatted(AUDIENCE)
                : "";
        String body = """
                {"clientId":"%s","enabled":true,"publicClient":true,
                 "directAccessGrantsEnabled":true,"standardFlowEnabled":false,
                 "protocol":"openid-connect",
                 "optionalClientScopes":[%s],
                 %s
                 "fullScopeAllowed":true}
                """.formatted(clientId, scopesJson, mapper);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/clients"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createUser(String token, String username, String password) throws Exception {
        String body = """
                {"username":"%s","enabled":true,"email":"%s@example.invalid",
                 "firstName":"Synthetic","lastName":"User","emailVerified":true,
                 "credentials":[{"type":"password","value":"%s","temporary":false}]}
                """.formatted(username, username, password);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/users"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static String passwordToken(
            String clientId, String username, String password, String scope) throws Exception {
        String form = "grant_type=password&client_id=" + encode(clientId)
                + "&username=" + encode(username)
                + "&password=" + encode(password)
                + "&scope=" + encode(scope);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/" + REALM + "/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static String encode(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

}
