package com.example.ecommerce.catalog.api;

import com.example.ecommerce.catalog.domain.Product;
import com.example.ecommerce.catalog.domain.ProductPage;
import com.example.ecommerce.catalog.service.ProductService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/products")
public class ProductController {
    private final ProductService productService;

    public ProductController(ProductService productService) {
        this.productService = productService;
    }

    @GetMapping
    public ProductPageResponse list(
            @RequestParam(value = "category", required = false) String category,
            @RequestParam(value = "status", defaultValue = "ACTIVE") String status,
            @RequestParam(value = "limit", defaultValue = "20") int limit,
            @RequestParam(value = "cursor", required = false) String cursor) {
        ProductPage page = productService.list(category, status, limit, cursor);
        return new ProductPageResponse(
                page.products().stream().map(ProductResponse::from).toList(),
                page.nextCursor());
    }

    @GetMapping("/by-sku/{sku}")
    public ProductResponse getBySku(@PathVariable("sku") String sku) {
        return ProductResponse.from(productService.getBySku(sku));
    }

    @GetMapping("/{productId}")
    public ProductResponse getById(@PathVariable("productId") String productId) {
        return ProductResponse.from(productService.getById(productId));
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public ProductResponse create(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CreateProductRequest request) {
        Product product = productService.create(idempotencyKey, request);
        return ProductResponse.from(product);
    }

    @PutMapping("/{productId}")
    public ProductResponse replace(
            @PathVariable("productId") String productId,
            @Valid @RequestBody UpdateProductRequest request) {
        return ProductResponse.from(productService.replace(productId, request));
    }

    @PatchMapping("/{productId}")
    public ProductResponse patch(
            @PathVariable("productId") String productId,
            @Valid @RequestBody PatchProductRequest request) {
        return ProductResponse.from(productService.patch(productId, request));
    }

    @DeleteMapping("/{productId}")
    public ProductResponse archive(
            @PathVariable("productId") String productId,
            @RequestHeader("If-Match") String ifMatch,
            @RequestParam(value = "reason", defaultValue = "ARCHIVED") String reason) {
        return ProductResponse.from(productService.archive(productId, ifMatch, reason));
    }
}
