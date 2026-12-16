package com.example.ecommerce.inventory.service;

import com.example.ecommerce.inventory.config.ReservationExpiryProperties;
import com.example.ecommerce.inventory.repository.InventoryRepository;
import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;

import java.time.Clock;
import java.util.Optional;

@Component
public class ReservationExpiryWorker {
    private static final Logger log = LoggerFactory.getLogger(ReservationExpiryWorker.class);

    private final InventoryRepository repository;
    private final InventoryService inventoryService;
    private final TransactionTemplate transactionTemplate;
    private final ReservationExpiryProperties properties;
    private final Clock clock;
    private final Counter expiredCounter;
    private final Counter failureCounter;

    public ReservationExpiryWorker(
            InventoryRepository repository,
            InventoryService inventoryService,
            PlatformTransactionManager transactionManager,
            ReservationExpiryProperties properties,
            Clock clock,
            MeterRegistry meterRegistry) {
        this.repository = repository;
        this.inventoryService = inventoryService;
        this.transactionTemplate = new TransactionTemplate(transactionManager);
        this.properties = properties;
        this.clock = clock;
        // Counters are exported through Micrometer/Actuator for SLO alerts and dashboards.
        this.expiredCounter = Counter.builder("inventory.reservation.expired")
                .description("Expired HELD reservations released by the expiry worker")
                .register(meterRegistry);
        this.failureCounter = Counter.builder("inventory.reservation.expiry.failures")
                .description("Reservation expiry worker failures")
                .register(meterRegistry);
    }

    @Scheduled(
            fixedDelayString = "${ecommerce.inventory.expiry.poll-interval-ms:5000}",
            initialDelayString = "${ecommerce.inventory.expiry.initial-delay-ms:5000}")
    public void scheduledExpiry() {
        try {
            ExpiryResult result = expireDueReservations();
            if (result.released() > 0 || result.failed() > 0) {
                log.info("Reservation expiry cycle released={} failed={}",
                        result.released(), result.failed());
            }
        } catch (RuntimeException ex) {
            log.error("Reservation expiry cycle failed", ex);
        }
    }

    public ExpiryResult expireDueReservations() {
        int released = 0;
        int failed = 0;
        for (int i = 0; i < properties.getBatchSize(); i++) {
            ExpiryOutcome outcome = transactionTemplate.execute(status -> expireNext());
            if (outcome == null || outcome == ExpiryOutcome.NONE) {
                break;
            }
            if (outcome == ExpiryOutcome.RELEASED) {
                released++;
                expiredCounter.increment();
            } else {
                failed++;
                failureCounter.increment();
                // Stop the cycle on first failure; next scheduled cycle retries safely.
                break;
            }
        }
        return new ExpiryResult(released, failed);
    }

    private ExpiryOutcome expireNext() {
        Optional<String> reservationId = repository.findNextExpiredHeldForUpdate(clock.instant());
        if (reservationId.isEmpty()) {
            return ExpiryOutcome.NONE;
        }
        String id = reservationId.get();
        try {
            // Stable idempotency key + in-transaction row lock makes concurrent workers safe.
            inventoryService.release(id, "expiry:" + id, properties.getReason());
            log.info("Expired reservation released reservationId={} reason={}", id, properties.getReason());
            return ExpiryOutcome.RELEASED;
        } catch (RuntimeException ex) {
            log.warn("Failed to release expired reservation reservationId={}", id, ex);
            return ExpiryOutcome.FAILED;
        }
    }

    private enum ExpiryOutcome {
        NONE,
        RELEASED,
        FAILED
    }

    public record ExpiryResult(int released, int failed) {
    }
}
