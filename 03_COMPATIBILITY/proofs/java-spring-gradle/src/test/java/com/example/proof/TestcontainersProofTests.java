package com.example.proof;

import org.junit.jupiter.api.Test;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class TestcontainersProofTests {
    @Test
    void startsRealPostgres18Container() {
        try (GenericContainer<?> pg = new GenericContainer<>("postgres:18.7")
                .withEnv("POSTGRES_HOST_AUTH_METHOD", "trust")
                .withExposedPorts(5432)
                .waitingFor(Wait.forLogMessage(".*database system is ready to accept connections.*\\s", 2))) {
            pg.start();
            assertTrue(pg.isRunning());
            assertEquals("postgres:18.7", pg.getDockerImageName());
        }
    }
}
