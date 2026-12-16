package com.example.ecommerce.invoice.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.AwsCredentialsProvider;
import software.amazon.awssdk.auth.credentials.DefaultCredentialsProvider;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3ClientBuilder;
import software.amazon.awssdk.services.s3.S3Configuration;
import software.amazon.awssdk.services.s3.presigner.S3Presigner;
import software.amazon.awssdk.services.s3.presigner.S3Presigner.Builder;

import java.net.URI;

@Configuration
@EnableConfigurationProperties(InvoiceStorageProperties.class)
public class ObjectStorageConfig {
    @Bean
    S3Client s3Client(InvoiceStorageProperties properties) {
        S3ClientBuilder builder = S3Client.builder()
                .region(Region.of(properties.getRegion()))
                .credentialsProvider(credentials(properties))
                .serviceConfiguration(s3Configuration(properties));
        if (hasText(properties.getEndpoint())) {
            builder.endpointOverride(URI.create(properties.getEndpoint()));
        }
        return builder.build();
    }

    @Bean
    S3Presigner s3Presigner(InvoiceStorageProperties properties) {
        Builder builder = S3Presigner.builder()
                .region(Region.of(properties.getRegion()))
                .credentialsProvider(credentials(properties))
                .serviceConfiguration(s3Configuration(properties));
        if (hasText(properties.getEndpoint())) {
            builder.endpointOverride(URI.create(properties.getEndpoint()));
        }
        return builder.build();
    }

    private static S3Configuration s3Configuration(InvoiceStorageProperties properties) {
        return S3Configuration.builder()
                .pathStyleAccessEnabled(isLocalEndpoint(properties.getEndpoint()))
                .build();
    }

    private static AwsCredentialsProvider credentials(InvoiceStorageProperties properties) {
        if (!hasText(properties.getAccessKey()) || !hasText(properties.getSecretKey())) {
            return DefaultCredentialsProvider.builder().build();
        }
        return StaticCredentialsProvider.create(
                AwsBasicCredentials.create(properties.getAccessKey(), properties.getSecretKey()));
    }

    private static boolean isLocalEndpoint(String endpoint) {
        return hasText(endpoint)
                && (endpoint.contains("localhost") || endpoint.contains("127.0.0.1") || endpoint.contains(":9000"));
    }

    private static boolean hasText(String value) {
        return value != null && !value.isBlank();
    }
}
