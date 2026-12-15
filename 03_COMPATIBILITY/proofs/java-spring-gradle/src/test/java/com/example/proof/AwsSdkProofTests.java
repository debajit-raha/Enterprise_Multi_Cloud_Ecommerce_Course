package com.example.proof;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;

class AwsSdkProofTests {
    @Test
    void sdkClientsResolveOnJava21() throws Exception {
        assertEquals(21, Runtime.version().feature());
        assertNotNull(Class.forName("software.amazon.awssdk.services.dynamodb.DynamoDbClient"));
        assertNotNull(Class.forName("software.amazon.awssdk.services.s3.S3Client"));
        assertNotNull(Class.forName("software.amazon.awssdk.services.sqs.SqsClient"));
        assertNotNull(Class.forName("software.amazon.awssdk.services.sns.SnsClient"));
    }
}
