package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.IdempotencyConflictException;
import com.example.ecommerce.invoice.domain.InvoiceAccessDeniedException;
import com.example.ecommerce.invoice.domain.InvoiceNotFoundException;
import com.example.ecommerce.invoice.domain.InvoiceNotReadyException;
import com.example.ecommerce.invoice.domain.InvoiceUploadNotReadyException;
import com.example.ecommerce.invoice.domain.OrderReferenceRejectedException;
import com.example.ecommerce.invoice.web.CorrelationIdFilter;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingRequestHeaderException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.net.URI;
import java.util.List;
import java.util.Map;

@RestControllerAdvice
public class ProblemDetailsExceptionHandler {
    @ExceptionHandler(InvoiceNotFoundException.class)
    ProblemDetail handleNotFound(InvoiceNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Invoice not found", "INVOICE_NOT_FOUND",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InvoiceAccessDeniedException.class)
    ProblemDetail handleAccessDenied(InvoiceAccessDeniedException ex, HttpServletRequest request) {
        return problem(HttpStatus.FORBIDDEN, "Forbidden", "FORBIDDEN", ex.getMessage(), request);
    }

    @ExceptionHandler(InvoiceUploadNotReadyException.class)
    ProblemDetail handleUploadNotReady(InvoiceUploadNotReadyException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Upload not found", "INVOICE_UPLOAD_NOT_READY",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InvoiceNotReadyException.class)
    ProblemDetail handleNotReady(InvoiceNotReadyException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Invoice not ready", "INVOICE_NOT_READY",
                ex.getMessage(), request);
    }

    @ExceptionHandler(IdempotencyConflictException.class)
    ProblemDetail handleIdempotencyConflict(IdempotencyConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Idempotency conflict", "IDEMPOTENCY_KEY_REUSED",
                ex.getMessage(), request);
    }

    @ExceptionHandler(OrderReferenceRejectedException.class)
    ProblemDetail handleOrderReference(OrderReferenceRejectedException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Order reference invalid", "ORDER_REFERENCE_INVALID",
                ex.getMessage(), request);
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    ProblemDetail handleValidation(MethodArgumentNotValidException ex, HttpServletRequest request) {
        ProblemDetail detail = problem(HttpStatus.BAD_REQUEST, "Request validation failed",
                "VALIDATION_ERROR", "One or more fields are invalid.", request);
        List<Map<String, String>> errors = ex.getBindingResult().getFieldErrors().stream()
                .map(error -> Map.of(
                        "field", error.getField(),
                        "reason", error.getDefaultMessage() == null ? "INVALID" : error.getDefaultMessage()))
                .toList();
        detail.setProperty("errors", errors);
        return detail;
    }

    @ExceptionHandler(MissingRequestHeaderException.class)
    ProblemDetail handleMissingHeader(MissingRequestHeaderException ex, HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Missing required header", "MISSING_HEADER",
                ex.getMessage(), request);
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    ProblemDetail handleUnreadableBody(HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Invalid request body", "INVALID_REQUEST_BODY",
                "Request body could not be parsed.", request);
    }

    @ExceptionHandler(IllegalArgumentException.class)
    ProblemDetail handleIllegalArgument(IllegalArgumentException ex, HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Invalid request", "INVALID_REQUEST",
                ex.getMessage(), request);
    }

    private static ProblemDetail problem(
            HttpStatus status, String title, String code, String detail, HttpServletRequest request) {
        ProblemDetail problemDetail = ProblemDetail.forStatusAndDetail(status, detail);
        problemDetail.setTitle(title);
        problemDetail.setInstance(URI.create(request.getRequestURI()));
        problemDetail.setProperty("code", code);
        problemDetail.setProperty("correlationId", CorrelationIdFilter.currentCorrelationId());
        return problemDetail;
    }
}
