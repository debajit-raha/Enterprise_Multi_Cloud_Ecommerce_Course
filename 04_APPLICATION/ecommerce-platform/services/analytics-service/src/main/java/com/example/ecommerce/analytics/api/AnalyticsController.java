package com.example.ecommerce.analytics.api;

import com.example.ecommerce.analytics.service.AnalyticsQueryService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/analytics")
public class AnalyticsController {
    private final AnalyticsQueryService queryService;

    public AnalyticsController(AnalyticsQueryService queryService) {
        this.queryService = queryService;
    }

    @GetMapping("/sales-summary")
    public SalesSummaryResponse salesSummary(
            @RequestParam("from") String from,
            @RequestParam("to") String to,
            @RequestParam("currency") String currency) {
        return queryService.salesSummary(from, to, currency);
    }

    @GetMapping("/order-rate")
    public OrderRateResponse orderRate(
            @RequestParam("from") String from,
            @RequestParam("to") String to) {
        return queryService.orderRate(from, to);
    }

    @GetMapping("/failures")
    public FailuresResponse failures(
            @RequestParam("from") String from,
            @RequestParam("to") String to,
            @RequestParam(value = "source", required = false) String source) {
        return queryService.failures(from, to, source);
    }
}
