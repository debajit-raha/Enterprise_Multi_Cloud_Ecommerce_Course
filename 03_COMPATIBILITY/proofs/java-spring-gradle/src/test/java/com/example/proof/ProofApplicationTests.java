package com.example.proof;

import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;

import static org.junit.jupiter.api.Assertions.assertEquals;

@SpringBootTest
class ProofApplicationTests {
    @Test
    void contextLoadsOnJava21() {
        assertEquals(21, Runtime.version().feature());
    }
}
