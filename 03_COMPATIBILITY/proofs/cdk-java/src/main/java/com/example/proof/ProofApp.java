package com.example.proof;

import software.amazon.awscdk.App;
import software.amazon.awscdk.Stack;
import software.amazon.awscdk.services.s3.Bucket;

public class ProofApp {
    public static void main(String[] args) {
        App app = new App();
        Stack stack = new Stack(app, "ProofStack");
        Bucket.Builder.create(stack, "ProofBucket").build();
        app.synth();
        System.out.println("CDK_JAVA_SYNTH_OK");
    }
}
