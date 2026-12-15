package com.example.proof;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class ProofController {
    @GetMapping("/hello")
    public String hello() {
        return "hello-observability";
    }
}
