package com.example.proof;

import org.junit.jupiter.api.Test;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.utility.DockerImageName;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3Configuration;
import software.amazon.awssdk.services.s3.model.GetObjectRequest;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;
import software.amazon.awssdk.services.s3.presigner.S3Presigner;
import software.amazon.awssdk.services.s3.presigner.model.GetObjectPresignRequest;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class MinioS3ProofTests {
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

    @Test
    void s3PutGetAndPresignedUrlAgainstMinio() throws Exception {
        DockerImageName image = DockerImageName.parse(
                "cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a");
        try (MinioContainer minio = new MinioContainer(image)) {
            minio.start();
            String endpoint = "http://127.0.0.1:" + minio.getMappedPort(9000);
            StaticCredentialsProvider creds = StaticCredentialsProvider.create(
                    AwsBasicCredentials.create("minioadmin", "minioadmin"));
            S3Configuration serviceConfig = S3Configuration.builder().pathStyleAccessEnabled(true).build();
            try (S3Client s3 = S3Client.builder()
                    .endpointOverride(URI.create(endpoint))
                    .region(Region.US_EAST_1)
                    .credentialsProvider(creds)
                    .serviceConfiguration(serviceConfig)
                    .build()) {
                s3.createBucket(b -> b.bucket("proof-bucket"));
                s3.putObject(PutObjectRequest.builder().bucket("proof-bucket").key("hello.txt").build(),
                        RequestBody.fromString("hello-minio"));
                String body = s3.getObjectAsBytes(GetObjectRequest.builder()
                        .bucket("proof-bucket").key("hello.txt").build()).asUtf8String();
                assertEquals("hello-minio", body);
                assertTrue(s3.listBuckets().buckets().stream().anyMatch(b -> b.name().equals("proof-bucket")));
                try (S3Presigner presigner = S3Presigner.builder()
                        .endpointOverride(URI.create(endpoint))
                        .region(Region.US_EAST_1)
                        .credentialsProvider(creds)
                        .serviceConfiguration(serviceConfig)
                        .build()) {
                    String url = presigner.presignGetObject(GetObjectPresignRequest.builder()
                            .signatureDuration(Duration.ofMinutes(2))
                            .getObjectRequest(GetObjectRequest.builder()
                                    .bucket("proof-bucket").key("hello.txt").build())
                            .build()).url().toString();
                    try (HttpClient httpClient = HttpClient.newHttpClient()) {
                        HttpResponse<String> response = httpClient.send(
                                HttpRequest.newBuilder(URI.create(url)).GET().build(),
                                HttpResponse.BodyHandlers.ofString());
                        assertEquals(200, response.statusCode());
                        assertEquals("hello-minio", response.body());
                    }
                }
            }
        }
    }
}
