package com.example.ecommerce.bff;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.bind.MissingRequestCookieException;
import org.springframework.web.bind.MissingServletRequestParameterException;

@RestControllerAdvice
public class BffExceptionHandler {
    @ExceptionHandler(BffException.class)
    ResponseEntity<BffErrorResponse> handleBff(BffException ex) {
        return ResponseEntity.status(ex.status()).body(new BffErrorResponse(ex.code(), ex.getMessage()));
    }

    @ExceptionHandler(OidcClient.OidcClientException.class)
    ResponseEntity<BffErrorResponse> handleOidc(OidcClient.OidcClientException ex) {
        return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                .body(new BffErrorResponse("OIDC_UPSTREAM_REJECTED",
                        "Identity provider request was rejected (HTTP " + ex.status() + ")"));
    }

    @ExceptionHandler({MissingServletRequestParameterException.class, MissingRequestCookieException.class})
    ResponseEntity<BffErrorResponse> handleMissing(Exception ex) {
        return ResponseEntity.badRequest().body(new BffErrorResponse("INVALID_REQUEST",
                "Required request input is missing (" + ex.getClass().getSimpleName() + ")"));
    }
}
