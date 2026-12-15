package com.example.proof;

import org.junit.jupiter.api.Test;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class TestcontainersProofTests {
    private static final class ProofPostgresContainer extends GenericContainer<ProofPostgresContainer> {
        ProofPostgresContainer() {
            super("postgres:18.7");
            addEnv("POSTGRES_HOST_AUTH_METHOD", "trust");
            addExposedPort(5432);
            setWaitStrategy(Wait.forLogMessage(
                    ".*database system is ready to accept connections.*\\s", 2));
        }
    }

    @Test
    void startsRealPostgres18Container() {
        try (ProofPostgresContainer pg = new ProofPostgresContainer()) {
            pg.start();
            assertTrue(pg.isRunning());
            assertEquals("postgres:18.7", pg.getDockerImageName());
        }
    }
}
