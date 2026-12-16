# 31 — Inventory Service Reservation Expiry Worker Slice Full Reference

> **Reference order:** 31 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/31-INVENTORY-SERVICE_RESERVATION_EXPIRY_WORKER_SLICE_FULL_REFERENCE.md`
> **Service/scope:** `inventory-service` scheduled reservation expiry worker
> **Slice:** Releases expired HELD reservations using row-level `FOR UPDATE SKIP LOCKED`, per-row transaction, idempotent existing release path, `inventory.stock.released.v1` outbox events with reason `RESERVATION_EXPIRED`, Micrometer counters for alerts/dashboards and real PostgreSQL concurrency tests.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `30-ORDER-SERVICE_HISTORY_AND_LIST_API_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `32-PAYMENT-SERVICE_PROVIDER_SANDBOX_ADAPTER_AND_WEBHOOK_RECONCILIATION_FULL_REFERENCE.md`

## Start here — real-life analogy, why it matters, and numbered visual map (reference 31)

**Analogy in plain words:** A library loans books with a due-date slip; when due time passes, a helper goes shelf by shelf, locks each overdue slip so two helpers do not grab the same one, marks it released, and drops a release notice in the out-tray. Wall counters show how many were cleaned.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Due-date slips | **expires_at on HELD reservations** | Identifies stale holds that should return stock. | Stock stuck in HELD forever. |
| Helper with shelf lock | **ReservationExpiryWorker with per-row transaction + FOR UPDATE SKIP LOCKED** | Multiple workers safely claim different expired rows. | Two workers release same row/double-release races. |
| Return stamp + mail note | **Release reservation + outbox event in same transaction** | Stock availability and release event stay consistent. | Released stock without downstream event. |
| Wall counters | **Micrometer counters for expiry worker** | Observes how many reservations expired/released. | Blind operations/cannot alert. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply worker/config/properties/scheduling and repository queries, tests. | Adds safe automated expiry worker. | Build passes. |
| 2 | Run ReservationExpiryIntegrationTests against real PostgreSQL concurrent workers. | Proves each expired reservation released once, outbox written, no race. | Expiry integration test PASSED. |
| 3 | Test properties disable scheduling when not under test. | Avoids background worker interference. | Tests deterministic. |
| 4 | Check availability restored and reservation terminal state. | Verifies business effect. | Reserved quantity decremented; reservation RELEASED. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/inventory-service && ./gradlew --no-daemon --console=plain --write-locks clean build
```

**Honest validation status for this edit:** the Mermaid diagram(s) in this document are syntax/render-validated offline with `mmdc`; this documentation enhancement does not claim to re-execute historical tests or AWS cloud steps. Use the commands above plus the existing “Validation commands and actual evidence” section; cloud/AWS commands are templates requiring explicit approved account/region/budget and human execution.
### Mermaid visual map (numbered steps, high-contrast theme, short labels)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    S1["1. Worker polls due HELD reservations with row lock"]:::step
    S2["2. Per-row transaction marks RELEASED + outbox event"]:::data
    S3["3. Bounded batch/oldest-first; skip locked rows"]:::security
    S4["4. Counters record processed/released/failed"]:::verify
    S5["5. Real Postgres concurrent test proves safe expiry"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** `ReservationExpiryProperties`/config/scheduling, `ReservationExpiryWorker`, repository expired-row lock query, expiry application config, real Postgres concurrency integration test, Micrometer counters (`inventory.reservation.expired`, `inventory.reservation.expiry.failures`).
- **OPTIONAL COMPARISON LAB:** none. Redis TTL/streams/ShedLock/Quartz/etc. not added; PostgreSQL row locks + per-row transactions are the chosen verified implementation.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** relying only on DB TTL without worker; disabling expiry in production; exposing internal admin trigger HTTP endpoint without scope/ADR; changing reason to unstructured free text.
- **Removed files:** None.

## Behavior

- Every scheduled cycle (default 5000ms initial/poll, batch 50) executes per-row transactions:
  1. `SELECT id FROM reservations WHERE status='HELD' AND expires_at <= now ORDER BY expires_at ASC LIMIT 1 FOR UPDATE SKIP LOCKED`.
  2. Calls existing `InventoryService.release(id, "expiry:" + id, reason)` in the same transaction: row lock, stock reserved restored, status `RELEASED`, outbox `inventory.stock.released.v1` event(s) in transaction.
  3. Increments `inventory.reservation.expired` counter.
- Concurrent workers skip each other's locked rows; a row can be released only once because status changes to RELEASED and outbox insert happens in same transaction.
- On failure releases row/transaction rollback, increments `inventory.reservation.expiry.failures`, logs warning and stops current batch; next cycle retries safely (stable idempotency key `expiry:<reservationId>`).
- Future HELD reservations (`expires_at > now`) and COMMITTED/RELEASED rows are untouched.
- No HTTP endpoint added; acts only inside inventory service/outbox. Metrics exposed via Actuator/Micrometer for future dashboards (`39`/`48`).

## File tree (status-marked)

```text
04_APPLICATION/ecommerce-platform/
└── services/inventory-service/
    ├── gradle.lockfile                                        # REFERENCE CHECK
    └── src/
        ├── main/resources/application.yml                     # UPDATED: expiry settings + TTL env
        ├── main/java/com/example/ecommerce/inventory/
        │   ├── config/ReservationExpiryProperties.java        # NEW
        │   ├── config/ReservationExpiryConfig.java            # NEW
        │   ├── config/ReservationExpirySchedulingConfig.java  # NEW
        │   ├── repository/InventoryRepository.java            # UPDATED
        │   ├── repository/JdbcInventoryRepository.java        # UPDATED
        │   └── service/ReservationExpiryWorker.java           # NEW
        └── test/java/com/example/ecommerce/inventory/
            ├── ReservationExpiryIntegrationTests.java         # NEW
            ├── InventoryServiceIntegrationTests.java          # UPDATED: scheduling disabled prop
            └── InventoryOutboxRelayIntegrationTests.java      # UPDATED: scheduling disabled prop
```

## File-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ReservationExpiryProperties.java` | NEW | Typed `ecommerce.inventory.expiry` configuration: scheduling enabled, poll/initial delay, batch size, reason code. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ReservationExpiryConfig.java` | NEW | Unconditional configuration properties binding for expiry worker (must exist even when scheduling is disabled in tests). |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ReservationExpirySchedulingConfig.java` | NEW | Conditionally enables Spring scheduling for expiry worker via `ecommerce.inventory.expiry.scheduling-enabled`. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/ReservationExpiryWorker.java` | NEW | Scheduled/manual expiry worker: per-row transaction `FOR UPDATE SKIP LOCKED` next expired HELD reservation, idempotent release with reason `RESERVATION_EXPIRED`, outbox release event, Micrometer counters, bounded batch, failure stop/retry. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/InventoryRepository.java` | UPDATED | Adds `findNextExpiredHeldForUpdate(Instant now)` contract. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/JdbcInventoryRepository.java` | UPDATED | Implements `SELECT id ... WHERE status=HELD AND expires_at <= ? ORDER BY expires_at LIMIT 1 FOR UPDATE SKIP LOCKED` for concurrency-safe expiry claim. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/application.yml` | UPDATED | Makes reservation TTL env override and adds `ecommerce.inventory.expiry` poll/batch/reason settings. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/ReservationExpiryIntegrationTests.java` | NEW | Real PostgreSQL 18.7 test: due HELD released, future HELD untouched, stock reserved restored, outbox released event reason/SKU, two concurrent workers release exactly once, repeat cycle no duplicate event, Micrometer counter incremented. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java` | UPDATED | Adds expiry scheduling disabled test property only; existing tests unchanged. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryOutboxRelayIntegrationTests.java` | UPDATED | Adds expiry scheduling disabled test property only; existing relay test unchanged. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle.lockfile` | REFERENCE CHECK | No new dependency for reference 31; validated by --write-locks clean build. |

## Complete file contents (copy-paste full files)

### File 31.1: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ReservationExpiryProperties.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ReservationExpiryProperties.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ReservationExpiryProperties.java`

Status: `NEW` — Typed `ecommerce.inventory.expiry` configuration: scheduling enabled, poll/initial delay, batch size, reason code.

```java
package com.example.ecommerce.inventory.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.inventory.expiry")
public class ReservationExpiryProperties {
    // Background expiry is enabled by default; scheduler isolation exists for deterministic tests.
    private boolean schedulingEnabled = true;
    private long pollIntervalMs = 5000L;
    private long initialDelayMs = 5000L;
    // Caps rows per cycle; each row is released in its own transaction to avoid long locks.
    private int batchSize = 50;
    private String reason = "RESERVATION_EXPIRED";

    public boolean isSchedulingEnabled() { return schedulingEnabled; }
    public void setSchedulingEnabled(boolean schedulingEnabled) { this.schedulingEnabled = schedulingEnabled; }
    public long getPollIntervalMs() { return pollIntervalMs; }
    public void setPollIntervalMs(long pollIntervalMs) { this.pollIntervalMs = pollIntervalMs; }
    public long getInitialDelayMs() { return initialDelayMs; }
    public void setInitialDelayMs(long initialDelayMs) { this.initialDelayMs = initialDelayMs; }
    public int getBatchSize() { return batchSize; }
    public void setBatchSize(int batchSize) { this.batchSize = batchSize; }
    public String getReason() { return reason; }
    public void setReason(String reason) { this.reason = reason; }
}
```

### File 31.2: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ReservationExpiryConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ReservationExpiryConfig.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ReservationExpiryConfig.java`

Status: `NEW` — Unconditional configuration properties binding for expiry worker (must exist even when scheduling is disabled in tests).

```java
package com.example.ecommerce.inventory.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties(ReservationExpiryProperties.class)
public class ReservationExpiryConfig {
}
```

### File 31.3: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ReservationExpirySchedulingConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ReservationExpirySchedulingConfig.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ReservationExpirySchedulingConfig.java`

Status: `NEW` — Conditionally enables Spring scheduling for expiry worker via `ecommerce.inventory.expiry.scheduling-enabled`.

```java
package com.example.ecommerce.inventory.config;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;

// Conditional scheduling avoids background expiry in unrelated persistence/security tests.
@Configuration
@EnableScheduling
@ConditionalOnProperty(name = "ecommerce.inventory.expiry.scheduling-enabled", havingValue = "true", matchIfMissing = true)
public class ReservationExpirySchedulingConfig {
}
```

### File 31.4: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/ReservationExpiryWorker.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/ReservationExpiryWorker.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/ReservationExpiryWorker.java`

Status: `NEW` — Scheduled/manual expiry worker: per-row transaction `FOR UPDATE SKIP LOCKED` next expired HELD reservation, idempotent release with reason `RESERVATION_EXPIRED`, outbox release event, Micrometer counters, bounded batch, failure stop/retry.

```java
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
```

### File 31.5: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/InventoryRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/InventoryRepository.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/InventoryRepository.java`

Status: `UPDATED` — Adds `findNextExpiredHeldForUpdate(Instant now)` contract.

```java
package com.example.ecommerce.inventory.repository;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.StockAdjustment;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.outbox.OutboxEvent;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface InventoryRepository {
    Optional<StockItem> findStockItem(String sku);

    Optional<StockItem> findStockItemForUpdate(String sku);

    void insertStockItem(StockItem item);

    void updateStockItem(StockItem updated, long expectedVersion);

    Optional<Reservation> findReservationByIdempotencyKey(String orderId, String idempotencyKey);

    Optional<Reservation> findReservationForUpdate(String reservationId);

    Optional<String> findNextExpiredHeldForUpdate(Instant now);

    void insertReservation(Reservation reservation, List<OutboxEvent> events);

    void updateReservation(Reservation reservation, List<OutboxEvent> events);

    Optional<StockAdjustment> findAdjustmentByIdempotencyKey(String idempotencyKey);

    void insertAdjustment(StockAdjustment adjustment, OutboxEvent event);
}
```

### File 31.6: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/JdbcInventoryRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/JdbcInventoryRepository.java`

Full application-repository-relative path: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/JdbcInventoryRepository.java`

Status: `UPDATED` — Implements `SELECT id ... WHERE status=HELD AND expires_at <= ? ORDER BY expires_at LIMIT 1 FOR UPDATE SKIP LOCKED` for concurrency-safe expiry claim.

```java
package com.example.ecommerce.inventory.repository;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.ReservationLine;
import com.example.ecommerce.inventory.domain.ReservationStatus;
import com.example.ecommerce.inventory.domain.StockAdjustment;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.outbox.OutboxEvent;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Repository
public class JdbcInventoryRepository implements InventoryRepository {
    private final JdbcTemplate jdbcTemplate;

    public JdbcInventoryRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<StockItem> findStockItem(String sku) {
        return queryStockItem("SELECT sku, on_hand_quantity, reserved_quantity, version, updated_at"
                + " FROM stock_items WHERE sku = ?", sku);
    }

    @Override
    public Optional<StockItem> findStockItemForUpdate(String sku) {
        return queryStockItem("SELECT sku, on_hand_quantity, reserved_quantity, version, updated_at"
                + " FROM stock_items WHERE sku = ? FOR UPDATE", sku);
    }

    @Override
    public void insertStockItem(StockItem item) {
        jdbcTemplate.update("""
                        INSERT INTO stock_items (
                            sku, on_hand_quantity, reserved_quantity, version, updated_at
                        ) VALUES (?, ?, ?, ?, ?)
                        """,
                item.sku(), item.onHandQuantity(), item.reservedQuantity(), item.version(),
                toOffsetDateTime(item.updatedAt()));
    }

    @Override
    public void updateStockItem(StockItem updated, long expectedVersion) {
        int rows = jdbcTemplate.update("""
                        UPDATE stock_items
                        SET on_hand_quantity = ?, reserved_quantity = ?, version = ?, updated_at = ?
                        WHERE sku = ? AND version = ?
                        """,
                updated.onHandQuantity(), updated.reservedQuantity(), updated.version(),
                toOffsetDateTime(updated.updatedAt()), updated.sku(), expectedVersion);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for stock item " + updated.sku());
        }
    }

    @Override
    public Optional<Reservation> findReservationByIdempotencyKey(String orderId, String idempotencyKey) {
        return queryReservation("""
                SELECT id, order_id, status, idempotency_key, request_hash, correlation_id,
                       expires_at, created_at, updated_at, version
                FROM reservations
                WHERE order_id = ? AND idempotency_key = ?
                """, orderId, idempotencyKey);
    }

    @Override
    public Optional<Reservation> findReservationForUpdate(String reservationId) {
        return queryReservation("""
                SELECT id, order_id, status, idempotency_key, request_hash, correlation_id,
                       expires_at, created_at, updated_at, version
                FROM reservations
                WHERE id = ?
                FOR UPDATE
                """, reservationId);
    }

    @Override
    public Optional<String> findNextExpiredHeldForUpdate(Instant now) {
        List<String> ids = jdbcTemplate.query("""
                        SELECT id FROM reservations
                        WHERE status = 'HELD' AND expires_at <= ?
                        ORDER BY expires_at ASC
                        LIMIT 1
                        FOR UPDATE SKIP LOCKED
                        """,
                (rs, rowNum) -> rs.getString("id"), toOffsetDateTime(now));
        return ids.stream().findFirst();
    }

    @Override
    public void insertReservation(Reservation reservation, List<OutboxEvent> events) {
        OffsetDateTime now = toOffsetDateTime(reservation.createdAt());
        jdbcTemplate.update("""
                        INSERT INTO reservations (
                            id, order_id, status, idempotency_key, request_hash, correlation_id,
                            expires_at, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                reservation.id(), reservation.orderId(), reservation.status().name(),
                reservation.idempotencyKey(), reservation.requestHash(), reservation.correlationId(),
                toOffsetDateTime(reservation.expiresAt()), now, toOffsetDateTime(reservation.updatedAt()),
                reservation.version());
        for (ReservationLine line : reservation.lines()) {
            jdbcTemplate.update("""
                            INSERT INTO reservation_lines (reservation_id, sku, quantity, created_at)
                            VALUES (?, ?, ?, ?)
                            """,
                    reservation.id(), line.sku(), line.quantity(), now);
        }
        insertOutboxEvents(events);
    }

    @Override
    public void updateReservation(Reservation reservation, List<OutboxEvent> events) {
        int rows = jdbcTemplate.update("""
                        UPDATE reservations
                        SET status = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                reservation.status().name(), toOffsetDateTime(reservation.updatedAt()),
                reservation.version(), reservation.id(), reservation.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for reservation " + reservation.id());
        }
        insertOutboxEvents(events);
    }

    @Override
    public Optional<StockAdjustment> findAdjustmentByIdempotencyKey(String idempotencyKey) {
        List<StockAdjustment> adjustments = jdbcTemplate.query("""
                        SELECT id, sku, delta, reason, actor_ref, idempotency_key, request_hash,
                               correlation_id, created_at
                        FROM stock_adjustments
                        WHERE idempotency_key = ?
                        """,
                (rs, rowNum) -> mapAdjustment(rs), idempotencyKey);
        return adjustments.stream().findFirst();
    }

    @Override
    public void insertAdjustment(StockAdjustment adjustment, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO stock_adjustments (
                            id, sku, delta, reason, actor_ref, idempotency_key, request_hash,
                            correlation_id, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                adjustment.id(), adjustment.sku(), adjustment.delta(), adjustment.reason(),
                adjustment.actorRef(), adjustment.idempotencyKey(), adjustment.requestHash(),
                adjustment.correlationId(), toOffsetDateTime(adjustment.createdAt()));
        insertOutboxEvents(List.of(event));
    }

    private Optional<StockItem> queryStockItem(String sql, String sku) {
        List<StockItem> items = jdbcTemplate.query(sql,
                (rs, rowNum) -> new StockItem(
                        rs.getString("sku"),
                        rs.getInt("on_hand_quantity"),
                        rs.getInt("reserved_quantity"),
                        rs.getLong("version"),
                        toInstant(rs.getObject("updated_at", OffsetDateTime.class))),
                sku);
        return items.stream().findFirst();
    }

    private Optional<Reservation> queryReservation(String sql, Object... args) {
        List<ReservationHeader> headers = jdbcTemplate.query(sql,
                (rs, rowNum) -> mapReservationHeader(rs), args);
        if (headers.isEmpty()) {
            return Optional.empty();
        }
        ReservationHeader header = headers.getFirst();
        List<ReservationLine> lines = jdbcTemplate.query("""
                        SELECT sku, quantity FROM reservation_lines
                        WHERE reservation_id = ? ORDER BY sku
                        """,
                (rs, rowNum) -> new ReservationLine(rs.getString("sku"), rs.getInt("quantity")),
                header.id());
        return Optional.of(header.toReservation(lines));
    }

    private static ReservationHeader mapReservationHeader(ResultSet rs) throws SQLException {
        return new ReservationHeader(
                rs.getString("id"),
                rs.getString("order_id"),
                ReservationStatus.valueOf(rs.getString("status")),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("expires_at", OffsetDateTime.class)),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private static StockAdjustment mapAdjustment(ResultSet rs) throws SQLException {
        return new StockAdjustment(
                rs.getObject("id", UUID.class),
                rs.getString("sku"),
                rs.getInt("delta"),
                rs.getString("reason"),
                rs.getString("actor_ref"),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)));
    }

    private void insertOutboxEvents(List<OutboxEvent> events) {
        for (OutboxEvent event : events) {
            jdbcTemplate.update("""
                            INSERT INTO outbox (
                                id, event_id, event_type, aggregate_id, payload, headers, created_at
                            ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                            """,
                    event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                    event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
        }
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }

    private record ReservationHeader(
            String id,
            String orderId,
            ReservationStatus status,
            String idempotencyKey,
            String requestHash,
            String correlationId,
            Instant expiresAt,
            Instant createdAt,
            Instant updatedAt,
            long version) {

        Reservation toReservation(List<ReservationLine> lines) {
            return new Reservation(id, orderId, status, idempotencyKey, requestHash, correlationId,
                    expiresAt, createdAt, updatedAt, version, lines);
        }
    }
}
```

### File 31.7: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/application.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/application.yml`

Full application-repository-relative path: `services/inventory-service/src/main/resources/application.yml`

Status: `UPDATED` — Makes reservation TTL env override and adds `ecommerce.inventory.expiry` poll/batch/reason settings.

```yaml
spring:
  application:
    name: inventory-service
  main:
    banner-mode: "off"
  profiles:
    default: local
  lifecycle:
    timeout-per-shutdown-phase: 20s
  web:
    error:
      include-message: never
      include-stacktrace: never
      include-binding-errors: never
      include-exception: false
  datasource:
    url: ${DB_URL:jdbc:postgresql://localhost:5432/inventory}
    username: ${DB_USERNAME:inventory}
    password: ${DB_PASSWORD:inventory}
    hikari:
      maximum-pool-size: 10
      connection-timeout: 3000
  flyway:
    enabled: true
    locations: classpath:db/migration
    baseline-on-migrate: false

server:
  port: 8080
  shutdown: graceful

management:
  endpoints:
    web:
      exposure:
        include: health,info
  endpoint:
    health:
      probes:
        enabled: true
      show-details: never
  info:
    env:
      enabled: true

info:
  app:
    name: inventory-service
    description: Inventory bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/inventory-proof}
    audience: ${OAUTH_AUDIENCE:inventory-service}
  inventory:
    reservation-ttl: ${INVENTORY_RESERVATION_TTL:PT15M}
    expiry:
      scheduling-enabled: ${INVENTORY_EXPIRY_SCHEDULING_ENABLED:true}
      poll-interval-ms: ${INVENTORY_EXPIRY_POLL_INTERVAL_MS:5000}
      initial-delay-ms: ${INVENTORY_EXPIRY_INITIAL_DELAY_MS:5000}
      batch-size: ${INVENTORY_EXPIRY_BATCH_SIZE:50}
      reason: ${INVENTORY_EXPIRY_REASON:RESERVATION_EXPIRED}
  outbox:
    kafka:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${KAFKA_OUTBOX_CLIENT_ID:inventory-service-outbox-relay}
      poll-interval-ms: ${OUTBOX_POLL_INTERVAL_MS:2000}
      initial-delay-ms: ${OUTBOX_INITIAL_DELAY_MS:2000}
      max-attempts: ${OUTBOX_MAX_ATTEMPTS:10}
      batch-size: ${OUTBOX_BATCH_SIZE:50}
      send-timeout-ms: ${OUTBOX_SEND_TIMEOUT_MS:10000}
```

### File 31.8: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/ReservationExpiryIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/ReservationExpiryIntegrationTests.java`

Full application-repository-relative path: `services/inventory-service/src/test/java/com/example/ecommerce/inventory/ReservationExpiryIntegrationTests.java`

Status: `NEW` — Real PostgreSQL 18.7 test: due HELD released, future HELD untouched, stock reserved restored, outbox released event reason/SKU, two concurrent workers release exactly once, repeat cycle no duplicate event, Micrometer counter incremented.

```java
package com.example.ecommerce.inventory;

import com.example.ecommerce.inventory.service.ReservationExpiryWorker;
import io.micrometer.core.instrument.MeterRegistry;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.sql.Timestamp;
import java.time.Duration;
import java.time.Instant;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.NONE,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false",
                "ecommerce.inventory.expiry.scheduling-enabled=false"})
class ReservationExpiryIntegrationTests {
    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

    static {
        POSTGRES.start();
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
    }

    @AfterAll
    static void stopContainers() {
        POSTGRES.close();
    }

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    ReservationExpiryWorker worker;

    @Autowired
    MeterRegistry meterRegistry;

    @Test
    void expiryReleasesOnlyDueHeldReservationsExactlyOnceWithOutboxAndConcurrentWorkers() throws Exception {
        Instant now = Instant.now();
        Timestamp created = Timestamp.from(now.minus(Duration.ofHours(2)));
        jdbcTemplate.update("""
                        INSERT INTO stock_items (sku, on_hand_quantity, reserved_quantity, version, updated_at)
                        VALUES ('SKU-EXP-1', 10, 3, 0, ?)
                        """, Timestamp.from(now));
        seedReservation("res_exp_due", "ord_exp_due", "SKU-EXP-1", 2,
                "idem-exp-due", created, Timestamp.from(now.minus(Duration.ofMinutes(1))));
        seedReservation("res_exp_future", "ord_exp_future", "SKU-EXP-1", 1,
                "idem-exp-future", created, Timestamp.from(now.plus(Duration.ofMinutes(30))));

        CountDownLatch start = new CountDownLatch(1);
        ExecutorService pool = Executors.newFixedThreadPool(2);
        try {
            Future<ReservationExpiryWorker.ExpiryResult> first = pool.submit(() -> {
                start.await();
                return worker.expireDueReservations();
            });
            Future<ReservationExpiryWorker.ExpiryResult> second = pool.submit(() -> {
                start.await();
                return worker.expireDueReservations();
            });
            start.countDown();
            ReservationExpiryWorker.ExpiryResult one = first.get();
            ReservationExpiryWorker.ExpiryResult two = second.get();
            assertEquals(1, one.released() + two.released());
            assertEquals(0, one.failed() + two.failed());
        } finally {
            pool.shutdownNow();
        }

        assertEquals("RELEASED", jdbcTemplate.queryForObject(
                "SELECT status FROM reservations WHERE id = 'res_exp_due'", String.class));
        assertEquals("HELD", jdbcTemplate.queryForObject(
                "SELECT status FROM reservations WHERE id = 'res_exp_future'", String.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT reserved_quantity FROM stock_items WHERE sku = 'SKU-EXP-1'
                """, Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'res_exp_due' AND event_type = 'inventory.stock.released.v1'
                """, Integer.class));
        String payload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = 'res_exp_due' AND event_type = 'inventory.stock.released.v1'
                """, String.class);
        assertTrue(payload.contains("RESERVATION_EXPIRED"));
        assertTrue(payload.contains("SKU-EXP-1"));
        assertTrue(meterRegistry.get("inventory.reservation.expired").counter().count() >= 1.0);

        ReservationExpiryWorker.ExpiryResult repeat = worker.expireDueReservations();
        assertEquals(0, repeat.released());
        assertEquals(0, repeat.failed());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'res_exp_due' AND event_type = 'inventory.stock.released.v1'
                """, Integer.class));
    }

    private void seedReservation(
            String reservationId,
            String orderId,
            String sku,
            int quantity,
            String idempotencyKey,
            Timestamp createdAt,
            Timestamp expiresAt) {
        jdbcTemplate.update("""
                        INSERT INTO reservations (
                            id, order_id, status, idempotency_key, request_hash, correlation_id,
                            expires_at, created_at, updated_at, version
                        ) VALUES (?, ?, 'HELD', ?, ?, ?, ?, ?, ?, 0)
                        """,
                reservationId, orderId, idempotencyKey, "hash-" + reservationId,
                "corr-" + reservationId, expiresAt, createdAt, createdAt);
        jdbcTemplate.update("""
                        INSERT INTO reservation_lines (reservation_id, sku, quantity, created_at)
                        VALUES (?, ?, ?, ?)
                        """, reservationId, sku, quantity, createdAt);
    }
}
```

### File 31.9: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java`

Full application-repository-relative path: `services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java`

Status: `UPDATED` — Adds expiry scheduling disabled test property only; existing tests unchanged.

```java
package com.example.ecommerce.inventory;

import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.inventory.expiry.scheduling-enabled=false"})
class InventoryServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "inventory-proof";
    private static final String AUDIENCE = "inventory-service";
    private static final String ADMIN_USER = "admin_synthetic";

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

    private static final class KeycloakContainer extends GenericContainer<KeycloakContainer> {
        KeycloakContainer() {
            super(DockerImageName.parse(KEYCLOAK_IMAGE));
            addEnv("KC_BOOTSTRAP_ADMIN_USERNAME", "admin");
            addEnv("KC_BOOTSTRAP_ADMIN_PASSWORD", "admin");
            setCommand("start-dev");
            addExposedPort(8080);
            setWaitStrategy(Wait.forLogMessage(".*Listening on: http://0.0.0.0:8080.*", 1)
                    .withStartupTimeout(Duration.ofSeconds(120)));
        }
    }

    static KeycloakContainer KEYCLOAK = new KeycloakContainer();
    static String adminToken;
    static String readerToken;
    static String writerToken;
    static String wrongAudienceToken;

    static {
        KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(command -> {
            command.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIp("127.0.0.1"), ExposedPort.tcp(8080)));
        });
        POSTGRES.start();
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String adminAccessToken = masterAdminToken();
        createRealm(adminAccessToken);
        createClientScope(adminAccessToken, "inventory.read");
        createClientScope(adminAccessToken, "inventory.write");
        createClient(adminAccessToken, AUDIENCE, true, List.of("inventory.read", "inventory.write"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_USER, "admin-pass");
        createUser(adminAccessToken, "reader_user", "reader-pass");
        createUser(adminAccessToken, "writer_user", "writer-pass");
        adminToken = passwordToken(AUDIENCE, ADMIN_USER, "admin-pass",
                "openid inventory.read inventory.write");
        readerToken = passwordToken(AUDIENCE, "reader_user", "reader-pass", "openid inventory.read");
        writerToken = passwordToken(AUDIENCE, "writer_user", "writer-pass", "openid inventory.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_USER, "admin-pass", "openid");
    }

    @DynamicPropertySource
    static void datasourceAndSecurityProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.security.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
        registry.add("ecommerce.security.audience", () -> AUDIENCE);
    }

    @AfterAll
    static void stopContainers() {
        KEYCLOAK.close();
        POSTGRES.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void adjustmentReservationCommitLifecycleAndIdempotencyWork() throws Exception {
        HttpResponse<String> adjust = post("/v1/inventory/adjustments", "adj-life-1", "corr-adj-1", """
                {"sku":"SKU-LIFE-1","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """);
        assertEquals(200, adjust.statusCode(), adjust.body());
        assertEquals("SKU-LIFE-1", JsonPath.read(adjust.body(), "$.sku"));
        assertEquals(10, ((Number) JsonPath.read(adjust.body(), "$.onHandQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(adjust.body(), "$.reservedQuantity")).intValue());
        assertEquals(10, ((Number) JsonPath.read(adjust.body(), "$.availableQuantity")).intValue());
        assertEquals("corr-adj-1", adjust.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> adjustReplay = post("/v1/inventory/adjustments", "adj-life-1", "corr-adj-2", """
                {"sku":"SKU-LIFE-1","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """);
        assertEquals(200, adjustReplay.statusCode(), adjustReplay.body());
        assertEquals(10, ((Number) JsonPath.read(adjustReplay.body(), "$.onHandQuantity")).intValue());

        HttpResponse<String> adjustConflict = post("/v1/inventory/adjustments", "adj-life-1", "corr-adj-3", """
                {"sku":"SKU-LIFE-1","delta":99,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """);
        assertEquals(409, adjustConflict.statusCode(), adjustConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(adjustConflict.body(), "$.code"));

        HttpResponse<String> reserve = post("/v1/inventory/reservations", "res-life-1", "corr-res-1", """
                {"orderId":"ord_life_1","lines":[{"sku":"SKU-LIFE-1","quantity":3}]}
                """);
        assertEquals(201, reserve.statusCode(), reserve.body());
        String reservationId = JsonPath.read(reserve.body(), "$.reservationId");
        assertTrue(reservationId.startsWith("res_"));
        assertEquals("HELD", JsonPath.read(reserve.body(), "$.status"));
        assertNotNull(JsonPath.read(reserve.body(), "$.expiresAt"));

        HttpResponse<String> stockAfterReserve = get("/v1/inventory/SKU-LIFE-1");
        assertEquals(200, stockAfterReserve.statusCode(), stockAfterReserve.body());
        assertEquals(10, ((Number) JsonPath.read(stockAfterReserve.body(), "$.onHandQuantity")).intValue());
        assertEquals(3, ((Number) JsonPath.read(stockAfterReserve.body(), "$.reservedQuantity")).intValue());
        assertEquals(7, ((Number) JsonPath.read(stockAfterReserve.body(), "$.availableQuantity")).intValue());

        HttpResponse<String> reserveReplay = post("/v1/inventory/reservations", "res-life-1", "corr-res-2", """
                {"orderId":"ord_life_1","lines":[{"sku":"SKU-LIFE-1","quantity":3}]}
                """);
        assertEquals(201, reserveReplay.statusCode(), reserveReplay.body());
        assertEquals(reservationId, JsonPath.read(reserveReplay.body(), "$.reservationId"));
        assertEquals(3, ((Number) JsonPath.read(get("/v1/inventory/SKU-LIFE-1").body(),
                "$.reservedQuantity")).intValue());

        HttpResponse<String> reserveConflict = post("/v1/inventory/reservations", "res-life-1", "corr-res-3", """
                {"orderId":"ord_life_1","lines":[{"sku":"SKU-LIFE-1","quantity":4}]}
                """);
        assertEquals(409, reserveConflict.statusCode(), reserveConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(reserveConflict.body(), "$.code"));

        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE event_type = 'inventory.stock.adjusted.v1' AND aggregate_id = 'SKU-LIFE-1'
                """, Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE event_type = 'inventory.stock.reserved.v1' AND aggregate_id = ?
                """, Integer.class, reservationId));
        String reservedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox WHERE aggregate_id = ? AND event_type = 'inventory.stock.reserved.v1'
                """, String.class, reservationId);
        assertTrue(reservedPayload.contains("SKU-LIFE-1"));
        assertTrue(reservedPayload.contains("ord_life_1"));

        HttpResponse<String> commit = postNoBody("/v1/inventory/reservations/" + reservationId + "/commit",
                "commit-life-1", "corr-commit-1");
        assertEquals(200, commit.statusCode(), commit.body());
        assertEquals("COMMITTED", JsonPath.read(commit.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(commit.body(), "$.version")).longValue());
        HttpResponse<String> stockAfterCommit = get("/v1/inventory/SKU-LIFE-1");
        assertEquals(7, ((Number) JsonPath.read(stockAfterCommit.body(), "$.onHandQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(stockAfterCommit.body(), "$.reservedQuantity")).intValue());
        assertEquals(7, ((Number) JsonPath.read(stockAfterCommit.body(), "$.availableQuantity")).intValue());

        HttpResponse<String> commitReplay = postNoBody("/v1/inventory/reservations/" + reservationId + "/commit",
                "commit-life-2", "corr-commit-2");
        assertEquals(200, commitReplay.statusCode(), commitReplay.body());
        assertEquals("COMMITTED", JsonPath.read(commitReplay.body(), "$.status"));

        HttpResponse<String> releaseCommitted = delete("/v1/inventory/reservations/" + reservationId + "?reason=CUSTOMER_CANCELLED",
                "release-life-1", "corr-release-1");
        assertEquals(409, releaseCommitted.statusCode(), releaseCommitted.body());
        assertEquals("RESERVATION_STATE_CONFLICT", JsonPath.read(releaseCommitted.body(), "$.code"));
    }

    @Test
    void releaseRestoresAvailabilityAndIsIdempotent() throws Exception {
        assertEquals(200, post("/v1/inventory/adjustments", "adj-release-1", "corr-adj-release-1", """
                {"sku":"SKU-REL-1","delta":5,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """).statusCode());
        HttpResponse<String> reserve = post("/v1/inventory/reservations", "res-release-1", "corr-res-release-1", """
                {"orderId":"ord_release_1","lines":[{"sku":"SKU-REL-1","quantity":2}]}
                """);
        assertEquals(201, reserve.statusCode(), reserve.body());
        String reservationId = JsonPath.read(reserve.body(), "$.reservationId");

        HttpResponse<String> release = delete("/v1/inventory/reservations/" + reservationId
                + "?reason=CUSTOMER_CANCELLED", "release-action-1", "corr-release-action-1");
        assertEquals(200, release.statusCode(), release.body());
        assertEquals("RELEASED", JsonPath.read(release.body(), "$.status"));
        assertEquals(5, ((Number) JsonPath.read(get("/v1/inventory/SKU-REL-1").body(),
                "$.onHandQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(get("/v1/inventory/SKU-REL-1").body(),
                "$.reservedQuantity")).intValue());

        HttpResponse<String> replay = delete("/v1/inventory/reservations/" + reservationId
                + "?reason=CUSTOMER_CANCELLED", "release-action-2", "corr-release-action-2");
        assertEquals(200, replay.statusCode(), replay.body());
        assertEquals("RELEASED", JsonPath.read(replay.body(), "$.status"));
        assertEquals(0, ((Number) JsonPath.read(get("/v1/inventory/SKU-REL-1").body(),
                "$.reservedQuantity")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE event_type = 'inventory.stock.released.v1' AND aggregate_id = ?
                """, Integer.class, reservationId));
        String releasedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE event_type = 'inventory.stock.released.v1' AND aggregate_id = ?
                """, String.class, reservationId);
        assertTrue(releasedPayload.contains("CUSTOMER_CANCELLED"));
    }

    @Test
    void validationUnknownStockInsufficientStockAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/inventory/reservations"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"orderId":"ord_x","lines":[{"sku":"SKU-X","quantity":1}]}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));

        HttpResponse<String> invalid = post("/v1/inventory/reservations", "res-invalid-1", "corr-invalid-1", """
                {"orderId":"","lines":[]}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> unknown = post("/v1/inventory/reservations", "res-unknown-1", "corr-unknown-1", """
                {"orderId":"ord_unknown_1","lines":[{"sku":"SKU-MISSING","quantity":1}]}
                """);
        assertEquals(404, unknown.statusCode(), unknown.body());
        assertEquals("STOCK_ITEM_NOT_FOUND", JsonPath.read(unknown.body(), "$.code"));

        assertEquals(200, post("/v1/inventory/adjustments", "adj-ins-1", "corr-adj-ins-1", """
                {"sku":"SKU-INS-1","delta":3,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """).statusCode());
        HttpResponse<String> tooMuch = post("/v1/inventory/reservations", "res-ins-1", "corr-res-ins-1", """
                {"orderId":"ord_ins_1","lines":[{"sku":"SKU-INS-1","quantity":4}]}
                """);
        assertEquals(409, tooMuch.statusCode(), tooMuch.body());
        assertEquals("INSUFFICIENT_STOCK", JsonPath.read(tooMuch.body(), "$.code"));

        HttpResponse<String> reserve = post("/v1/inventory/reservations", "res-ins-2", "corr-res-ins-2", """
                {"orderId":"ord_ins_2","lines":[{"sku":"SKU-INS-1","quantity":2}]}
                """);
        assertEquals(201, reserve.statusCode(), reserve.body());
        HttpResponse<String> badAdjust = post("/v1/inventory/adjustments", "adj-ins-2", "corr-adj-ins-2", """
                {"sku":"SKU-INS-1","delta":-2,"reason":"DAMAGE","actorRef":"admin_synthetic"}
                """);
        assertEquals(409, badAdjust.statusCode(), badAdjust.body());
        assertEquals("INSUFFICIENT_STOCK", JsonPath.read(badAdjust.body(), "$.code"));

        HttpResponse<String> notFoundStock = get("/v1/inventory/SKU-MISSING");
        assertEquals(404, notFoundStock.statusCode(), notFoundStock.body());
        assertEquals("STOCK_ITEM_NOT_FOUND", JsonPath.read(notFoundStock.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("inventory-service"));
    }

    @Test
    void concurrentReservationsDoNotOversell() throws Exception {
        assertEquals(200, post("/v1/inventory/adjustments", "adj-conc-1", "corr-adj-conc-1", """
                {"sku":"SKU-CONC-1","delta":1,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """).statusCode());

        CountDownLatch ready = new CountDownLatch(2);
        CountDownLatch start = new CountDownLatch(1);
        try (ExecutorService executor = Executors.newFixedThreadPool(2)) {
            List<Future<Integer>> futures = new ArrayList<>();
            for (int i = 0; i < 2; i++) {
                int index = i;
                futures.add(executor.submit(() -> {
                    ready.countDown();
                    start.await();
                    HttpResponse<String> response = post("/v1/inventory/reservations",
                            "res-conc-" + index, "corr-conc-" + index, """
                                    {"orderId":"ord_conc_%d","lines":[{"sku":"SKU-CONC-1","quantity":1}]}
                                    """.formatted(index));
                    return response.statusCode();
                }));
            }
            ready.await();
            start.countDown();
            int created = 0;
            int conflicts = 0;
            for (Future<Integer> future : futures) {
                int status = future.get();
                if (status == 201) {
                    created++;
                } else if (status == 409) {
                    conflicts++;
                }
            }
            assertEquals(1, created);
            assertEquals(1, conflicts);
        }
        HttpResponse<String> stock = get("/v1/inventory/SKU-CONC-1");
        assertEquals(1, ((Number) JsonPath.read(stock.body(), "$.onHandQuantity")).intValue());
        assertEquals(1, ((Number) JsonPath.read(stock.body(), "$.reservedQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(stock.body(), "$.availableQuantity")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM reservation_lines WHERE sku = 'SKU-CONC-1'
                """, Integer.class));
    }

    @Test
    void securityEnforcesJwtAudienceScopesAndAdjustmentActorIntegrity() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/inventory/SKU-SEC-1"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/inventory/SKU-SEC-1", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/inventory/SKU-SEC-1", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> adminAdjust = postWithToken("/v1/inventory/adjustments", "adj-sec-1",
                adminToken, "corr-sec-adm-1", """
                        {"sku":"SKU-SEC-1","delta":20,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                        """);
        assertEquals(200, adminAdjust.statusCode(), adminAdjust.body());
        assertEquals(20, ((Number) JsonPath.read(adminAdjust.body(), "$.onHandQuantity")).intValue());

        HttpResponse<String> readerGet = getWithToken("/v1/inventory/SKU-SEC-1", readerToken);
        assertEquals(200, readerGet.statusCode(), readerGet.body());
        HttpResponse<String> readerAdjust = postWithToken("/v1/inventory/adjustments", "adj-sec-reader",
                readerToken, "corr-sec-reader", """
                        {"sku":"SKU-SEC-1","delta":1,"reason":"RESTOCK","actorRef":"reader_user"}
                        """);
        assertEquals(403, readerAdjust.statusCode(), readerAdjust.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerAdjust.body(), "$.code"));
        HttpResponse<String> readerReserve = postWithToken("/v1/inventory/reservations", "res-sec-reader",
                readerToken, "corr-sec-reader-res", """
                        {"orderId":"ord_sec_reader","lines":[{"sku":"SKU-SEC-1","quantity":1}]}
                        """);
        assertEquals(403, readerReserve.statusCode(), readerReserve.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerReserve.body(), "$.code"));

        HttpResponse<String> writerAdjust = postWithToken("/v1/inventory/adjustments", "adj-sec-writer",
                writerToken, "corr-sec-writer", """
                        {"sku":"SKU-SEC-1","delta":5,"reason":"RESTOCK","actorRef":"writer_user"}
                        """);
        assertEquals(200, writerAdjust.statusCode(), writerAdjust.body());
        assertEquals(25, ((Number) JsonPath.read(writerAdjust.body(), "$.onHandQuantity")).intValue());
        HttpResponse<String> writerGet = getWithToken("/v1/inventory/SKU-SEC-1", writerToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));

        HttpResponse<String> spoofed = postWithToken("/v1/inventory/adjustments", "adj-sec-spoof",
                adminToken, "corr-sec-spoof", """
                        {"sku":"SKU-SEC-1","delta":1,"reason":"RESTOCK","actorRef":"another_actor"}
                        """);
        assertEquals(403, spoofed.statusCode(), spoofed.body());
        assertEquals("FORBIDDEN", JsonPath.read(spoofed.body(), "$.code"));
        assertEquals(25, ((Number) JsonPath.read(
                getWithToken("/v1/inventory/SKU-SEC-1", adminToken).body(), "$.onHandQuantity")).intValue());

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return postWithToken(path, idempotencyKey, adminToken, correlationId, body);
    }

    private HttpResponse<String> postWithToken(
            String path, String idempotencyKey, String token, String correlationId, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> postNoBody(String path, String idempotencyKey, String correlationId)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Authorization", "Bearer " + adminToken)
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.noBody())
                .build());
    }

    private HttpResponse<String> delete(String path, String idempotencyKey, String correlationId) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Authorization", "Bearer " + adminToken)
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .DELETE()
                .build());
    }

    private HttpResponse<String> get(String path) throws Exception {
        return getWithToken(path, adminToken);
    }

    private HttpResponse<String> getWithToken(String path, String token) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(10))
                .GET();
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> send(HttpRequest request) throws Exception {
        return client.send(request, HttpResponse.BodyHandlers.ofString());
    }
    private static String keycloakBase() {
        return "http://127.0.0.1:" + KEYCLOAK.getMappedPort(8080);
    }

    private static HttpResponse<String> sendStatic(HttpRequest request) throws Exception {
        try (HttpClient staticClient = HttpClient.newHttpClient()) {
            return staticClient.send(request, HttpResponse.BodyHandlers.ofString());
        }
    }

    private static String masterAdminToken() throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/master/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "grant_type=password&client_id=admin-cli&username=admin&password=admin"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static void createRealm(String token) throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "{\"realm\":\"" + REALM + "\",\"enabled\":true}"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClientScope(String token, String scopeName) throws Exception {
        String body = """
                {"name":"%s","description":"Inventory API scope %s","protocol":"openid-connect",
                 "attributes":{"include.in.token.scope":"true","display.on.consent.screen":"false"}}
                """.formatted(scopeName, scopeName);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/client-scopes"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClient(
            String token, String clientId, boolean withAudience, List<String> optionalScopes)
            throws Exception {
        String scopesJson = optionalScopes.stream()
                .map(scope -> "\"" + scope + "\"")
                .collect(java.util.stream.Collectors.joining(","));
        String mappers = withAudience
                ? """
                  "protocolMappers":[
                   {"name":"inventory-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}},
                   {"name":"actor-ref","protocol":"openid-connect",
                    "protocolMapper":"oidc-usermodel-property-mapper",
                    "config":{"user.attribute":"username","claim.name":"actor_ref",
                    "jsonType.label":"String","access.token.claim":"true","id.token.claim":"false"}}
                  ],
                  """.formatted(AUDIENCE)
                : "";
        String body = """
                {"clientId":"%s","enabled":true,"publicClient":true,
                 "directAccessGrantsEnabled":true,"standardFlowEnabled":false,
                 "protocol":"openid-connect",
                 "optionalClientScopes":[%s],
                 %s
                 "fullScopeAllowed":true}
                """.formatted(clientId, scopesJson, mappers);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/clients"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createUser(String token, String username, String password) throws Exception {
        String body = """
                {"username":"%s","enabled":true,"email":"%s@example.invalid",
                 "firstName":"Synthetic","lastName":"User","emailVerified":true,
                 "credentials":[{"type":"password","value":"%s","temporary":false}]}
                """.formatted(username, username, password);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/users"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static String passwordToken(
            String clientId, String username, String password, String scope) throws Exception {
        String form = "grant_type=password&client_id=" + encode(clientId)
                + "&username=" + encode(username)
                + "&password=" + encode(password)
                + "&scope=" + encode(scope);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/" + REALM + "/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static String encode(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

}
```

### File 31.10: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryOutboxRelayIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryOutboxRelayIntegrationTests.java`

Full application-repository-relative path: `services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryOutboxRelayIntegrationTests.java`

Status: `UPDATED` — Adds expiry scheduling disabled test property only; existing relay test unchanged.

```java
package com.example.ecommerce.inventory;

import com.example.ecommerce.inventory.outbox.InventoryOutboxRelay;
import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import org.apache.kafka.clients.consumer.ConsumerConfig;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.ConsumerRecords;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Timestamp;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.NONE,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.inventory.expiry.scheduling-enabled=false"})
class InventoryOutboxRelayIntegrationTests {
    private static final String KAFKA_IMAGE =
            "apache/kafka@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f";
    private static final int KAFKA_PORT = 19092;

    private static final class KafkaContainer extends GenericContainer<KafkaContainer> {
        KafkaContainer() {
            super(DockerImageName.parse(KAFKA_IMAGE));
            addExposedPort(9092);
            withEnv(Map.ofEntries(
                    Map.entry("KAFKA_NODE_ID", "1"),
                    Map.entry("KAFKA_PROCESS_ROLES", "broker,controller"),
                    Map.entry("KAFKA_CONTROLLER_QUORUM_VOTERS", "1@localhost:9093"),
                    Map.entry("KAFKA_LISTENERS", "PLAINTEXT://:9092,CONTROLLER://:9093"),
                    Map.entry("KAFKA_ADVERTISED_LISTENERS", "PLAINTEXT://localhost:" + KAFKA_PORT),
                    Map.entry("KAFKA_CONTROLLER_LISTENER_NAMES", "CONTROLLER"),
                    Map.entry("KAFKA_INTER_BROKER_LISTENER_NAME", "PLAINTEXT"),
                    Map.entry("KAFKA_LISTENER_SECURITY_PROTOCOL_MAP", "CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT"),
                    Map.entry("KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR", "1"),
                    Map.entry("KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR", "1"),
                    Map.entry("KAFKA_TRANSACTION_STATE_LOG_MIN_ISR", "1"),
                    Map.entry("KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS", "0"),
                    Map.entry("KAFKA_AUTO_CREATE_TOPICS_ENABLE", "true")));
            withCreateContainerCmdModifier(cmd -> cmd.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIpAndPort("127.0.0.1", KAFKA_PORT),
                            ExposedPort.tcp(9092))));
            setWaitStrategy(Wait.forListeningPort().withStartupTimeout(Duration.ofSeconds(90)));
        }
    }

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));
    static final KafkaContainer KAFKA = new KafkaContainer();

    static {
        POSTGRES.start();
        KAFKA.start();
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.outbox.kafka.bootstrap-servers", () -> "127.0.0.1:" + KAFKA_PORT);
        registry.add("ecommerce.outbox.kafka.max-attempts", () -> "2");
        registry.add("ecommerce.outbox.kafka.batch-size", () -> "20");
        registry.add("ecommerce.outbox.kafka.send-timeout-ms", () -> "10000");
    }

    @AfterAll
    static void stopContainers() {
        KAFKA.close();
        POSTGRES.close();
    }

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    InventoryOutboxRelay relay;

    @Autowired
    ObjectMapper objectMapper;

    @Test
    void relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() throws Exception {
        Instant now = Instant.parse("2026-12-16T10:00:00Z");
        UUID validId = UUID.randomUUID();
        UUID validEventId = UUID.randomUUID();
        Object payload = objectMapper.readTree("""
                {"reservationId": "res_relay_1", "orderId": "ord_relay_1", "sku": "SKU-RELAY-1", "quantity": 1, "status": "HELD"}
                """);
        String envelope = envelope(validEventId, "inventory.stock.reserved.v1", "inventory-service", "Inventory",
                "res_relay_1", "ecom.inventory.v1-inventory.stock.reserved.v1-value", "corr-relay-1", now, payload);
        Map<String, String> headers = Map.of("eventType", "inventory.stock.reserved.v1",
                "correlationId", "corr-relay-1", "schemaSubject", "ecom.inventory.v1-inventory.stock.reserved.v1-value");
        insertOutbox(validId, validEventId, "inventory.stock.reserved.v1", "res_relay_1", envelope,
                objectMapper.writeValueAsString(headers), now);

        UUID failingId = UUID.randomUUID();
        UUID failingEventId = UUID.randomUUID();
        String failingEnvelope = envelope(failingEventId, "bogus.event.v1", "inventory-service", "Inventory",
                "res_relay_1", "bogus-value", "corr-relay-2", now, Map.of("value", "x"));
        insertOutbox(failingId, failingEventId, "bogus.event.v1", "res_relay_1", failingEnvelope,
                "{}", now);

        InventoryOutboxRelay.RelayResult first = relay.relayDueEvents();
        assertEquals(2, first.processed(), first.toString());
        assertEquals(1, first.published(), first.toString());
        assertEquals(1, first.failed(), first.toString());

        ConsumerRecord<String, String> record = awaitRecord("ecom.inventory.v1", "res_relay_1");
        assertEquals("res_relay_1", record.key());
        assertNotNull(record.headers().lastHeader("eventId"));
        assertNotNull(record.headers().lastHeader("eventType"));
        assertNotNull(record.headers().lastHeader("schemaSubject"));
        assertNotNull(record.headers().lastHeader("correlationId"));
        assertEquals(validEventId.toString(),
                new String(record.headers().lastHeader("eventId").value(), StandardCharsets.UTF_8));
        assertContractEnvelope(objectMapper, record.value(), "inventory.stock.reserved.v1", "ecom.inventory.v1-inventory.stock.reserved.v1-value");

        Map<String, Object> published = jdbcTemplate.queryForMap(
                "SELECT published_at, attempts, last_error FROM outbox WHERE id = ?", validId);
        assertNotNull(published.get("published_at"));
        assertEquals(0, ((Number) published.get("attempts")).intValue());
        assertNull(published.get("last_error"));

        Map<String, Object> failed = jdbcTemplate.queryForMap(
                "SELECT published_at, attempts, last_error FROM outbox WHERE id = ?", failingId);
        assertNull(failed.get("published_at"));
        assertEquals(1, ((Number) failed.get("attempts")).intValue());
        assertTrue(failed.get("last_error").toString().contains("No Kafka topic mapping"));

        InventoryOutboxRelay.RelayResult second = relay.relayDueEvents();
        assertEquals(1, second.processed(), second.toString());
        assertEquals(0, second.published(), second.toString());
        assertEquals(1, second.failed(), second.toString());
        Map<String, Object> deadLettered = jdbcTemplate.queryForMap(
                "SELECT published_at, attempts, last_error FROM outbox WHERE id = ?", failingId);
        assertNull(deadLettered.get("published_at"));
        assertEquals(2, ((Number) deadLettered.get("attempts")).intValue());
        assertTrue(deadLettered.get("last_error").toString().contains("No Kafka topic mapping"));

        InventoryOutboxRelay.RelayResult third = relay.relayDueEvents();
        assertEquals(0, third.processed(), third.toString());
        assertEquals(0, third.published(), third.toString());
        assertEquals(0, third.failed(), third.toString());
    }

    private void insertOutbox(UUID id, UUID eventId, String eventType, String aggregateId,
                              String payloadJson, String headersJson, Instant createdAt) {
        jdbcTemplate.update("""
                INSERT INTO outbox (id, event_id, event_type, aggregate_id, payload, headers, created_at)
                VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                """, id, eventId, eventType, aggregateId, payloadJson, headersJson,
                Timestamp.from(createdAt));
    }

    private String envelope(UUID eventId, String eventType, String producer, String aggregateType,
                            String aggregateId, String schemaSubject, String correlationId,
                            Instant occurredAt, Object payload) {
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", occurredAt.toString());
        envelope.put("producer", producer);
        envelope.put("aggregateType", aggregateType);
        envelope.put("aggregateId", aggregateId);
        envelope.put("correlationId", correlationId);
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        return objectMapper.writeValueAsString(envelope);
    }

    private static ConsumerRecord<String, String> awaitRecord(String topic, String key) {
        Properties config = new Properties();
        config.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ConsumerConfig.GROUP_ID_CONFIG, "outbox-relay-test-" + UUID.randomUUID());
        config.put(ConsumerConfig.AUTO_OFFSET_RESET_CONFIG, "earliest");
        config.put(ConsumerConfig.ENABLE_AUTO_COMMIT_CONFIG, "false");
        config.put(ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        config.put(ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        try (KafkaConsumer<String, String> consumer = new KafkaConsumer<>(config)) {
            consumer.subscribe(List.of(topic));
            long deadline = System.nanoTime() + Duration.ofSeconds(30).toNanos();
            while (System.nanoTime() < deadline) {
                ConsumerRecords<String, String> records = consumer.poll(Duration.ofMillis(500));
                for (ConsumerRecord<String, String> record : records) {
                    if (key.equals(record.key())) {
                        return record;
                    }
                }
            }
        }
        throw new AssertionError("No Kafka record found for key " + key + " on topic " + topic);
    }

    private static void assertContractEnvelope(
            ObjectMapper mapper, String json, String eventType, String subject) throws Exception {
        JsonNode envelope = mapper.readTree(json);
        Path schemaPath = Path.of("../../contracts/schemas/events/" + eventType + ".schema.json");
        assertTrue(Files.isRegularFile(schemaPath), "Missing contract schema " + schemaPath.toAbsolutePath());
        JsonNode schema = mapper.readTree(Files.readString(schemaPath));
        for (JsonNode required : schema.get("required")) {
            assertTrue(envelope.has(required.asString()), "Missing envelope field " + required.asString());
        }
        assertEquals(eventType, envelope.get("eventType").asString());
        assertEquals(subject, envelope.get("schemaSubject").asString());
        assertEquals(1, envelope.get("eventVersion").asInt());
        assertEquals("inventory-service", envelope.get("producer").asString());
        JsonNode payload = envelope.get("payload");
        for (JsonNode required : schema.get("properties").get("payload").get("required")) {
            assertTrue(payload.has(required.asString()), "Missing payload field " + required.asString());
        }
    }
}
```

### File 31.11: `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle.lockfile`

Full application-repository-relative path: `services/inventory-service/gradle.lockfile`

Status: `REFERENCE CHECK` — No new dependency for reference 31; validated by --write-locks clean build.

```text
# This is a Gradle generated file for dependency locking.
# Manual edits can break the build and are not advised.
# This file is expected to be part of source control.
# To regenerate this file, run: ./gradlew :dependencies --write-locks
at.yawk.lz4:lz4-java:1.11.2=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
biz.aQute.bnd:biz.aQute.bnd.annotation:7.1.0=compileClasspath,testCompileClasspath
ch.qos.logback:logback-classic:1.6.6=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
ch.qos.logback:logback-core:1.6.6=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml.jackson.core:jackson-annotations:2.21=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml:classmate:1.8.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-api:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-transport-zerodep:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-transport:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.luben:zstd-jni:1.5.7-17=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
com.google.code.findbugs:jsr305:3.0.2=checkstyle
com.google.errorprone:error_prone_annotations:2.38.0=compileClasspath,testCompileClasspath
com.google.errorprone:error_prone_annotations:2.52.0=checkstyle
com.google.guava:failureaccess:1.0.3=checkstyle
com.google.guava:guava:33.8.0-jre=checkstyle
com.google.guava:listenablefuture:9999.0-empty-to-avoid-conflict-with-guava=checkstyle
com.google.j2objc:j2objc-annotations:3.1=checkstyle
com.jayway.jsonpath:json-path:3.0.0=testCompileClasspath,testRuntimeClasspath
com.nimbusds:nimbus-jose-jwt:10.9.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.puppycrawl.tools:checkstyle:14.5.0=checkstyle
com.vaadin.external.google:android-json:0.0.20131108.vaadin1=testCompileClasspath,testRuntimeClasspath
com.zaxxer:HikariCP:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
commons-beanutils:commons-beanutils:1.11.0=checkstyle
commons-codec:commons-codec:1.22.1=testCompileClasspath,testRuntimeClasspath
commons-collections:commons-collections:3.2.2=checkstyle
commons-io:commons-io:2.20.0=testCompileClasspath,testRuntimeClasspath
commons-logging:commons-logging:1.4.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
info.picocli:picocli:4.7.7=checkstyle
io.micrometer:micrometer-commons:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-core:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-jakarta9:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-observation:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
jakarta.activation:jakarta.activation-api:2.1.4=testCompileClasspath,testRuntimeClasspath
jakarta.annotation:jakarta.annotation-api:3.0.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
jakarta.validation:jakarta.validation-api:3.1.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
jakarta.xml.bind:jakarta.xml.bind-api:4.0.5=testCompileClasspath,testRuntimeClasspath
net.bytebuddy:byte-buddy-agent:1.18.17=testCompileClasspath,testRuntimeClasspath
net.bytebuddy:byte-buddy:1.18.17=testCompileClasspath,testRuntimeClasspath
net.java.dev.jna:jna:5.18.1=testCompileClasspath,testRuntimeClasspath
net.minidev:accessors-smart:2.6.1=testCompileClasspath,testRuntimeClasspath
net.minidev:json-smart:2.6.1=testCompileClasspath,testRuntimeClasspath
net.sf.saxon:Saxon-HE:13.1=checkstyle
org.antlr:antlr4-runtime:4.13.2=checkstyle
org.apache.commons:commons-compress:1.28.0=testCompileClasspath,testRuntimeClasspath
org.apache.commons:commons-lang3:3.21.0=testCompileClasspath,testRuntimeClasspath
org.apache.kafka:kafka-clients:4.4.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.logging.log4j:log4j-api:2.26.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.logging.log4j:log4j-to-slf4j:2.26.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-core:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-el:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-websocket:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apiguardian:apiguardian-api:1.1.2=testCompileClasspath
org.assertj:assertj-core:3.27.7=testCompileClasspath,testRuntimeClasspath
org.awaitility:awaitility:4.3.0=testCompileClasspath,testRuntimeClasspath
org.checkerframework:checker-qual:3.55.1=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.flywaydb:flyway-core:13.14.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.flywaydb:flyway-database-cockroachdb:13.14.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.flywaydb:flyway-database-postgresql:13.14.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.hamcrest:hamcrest:3.0=testCompileClasspath,testRuntimeClasspath
org.hdrhistogram:HdrHistogram:2.2.2=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.hibernate.validator:hibernate-validator:9.1.6.Final=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.jacoco:org.jacoco.agent:0.8.16=jacocoAgent,jacocoAnt
org.jacoco:org.jacoco.ant:0.8.16=jacocoAnt
org.jacoco:org.jacoco.core:0.8.16=jacocoAnt
org.jacoco:org.jacoco.report:0.8.16=jacocoAnt
org.javassist:javassist:3.28.0-GA=checkstyle
org.jboss.logging:jboss-logging:3.6.3.Final=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.jetbrains:annotations:17.0.0=testCompileClasspath,testRuntimeClasspath
org.jspecify:jspecify:1.0.1=checkstyle,compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter-api:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter-engine:6.1.3=testRuntimeClasspath
org.junit.jupiter:junit-jupiter-params:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.platform:junit-platform-commons:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.platform:junit-platform-engine:6.1.3=testRuntimeClasspath
org.junit.platform:junit-platform-launcher:6.1.3=testRuntimeClasspath
org.junit:junit-bom:6.1.3=testCompileClasspath,testRuntimeClasspath
org.mockito:mockito-core:5.24.0=testCompileClasspath,testRuntimeClasspath
org.mockito:mockito-junit-jupiter:5.24.0=testCompileClasspath,testRuntimeClasspath
org.objenesis:objenesis:3.3=testRuntimeClasspath
org.opentest4j:opentest4j:1.3.0=testCompileClasspath,testRuntimeClasspath
org.osgi:org.osgi.annotation.bundle:2.0.0=compileClasspath,testCompileClasspath
org.osgi:org.osgi.annotation.versioning:1.1.2=compileClasspath,testCompileClasspath
org.osgi:org.osgi.resource:1.0.0=compileClasspath,testCompileClasspath
org.osgi:org.osgi.service.serviceloader:1.0.0=compileClasspath,testCompileClasspath
org.ow2.asm:asm-commons:9.11.1=jacocoAnt
org.ow2.asm:asm-tree:9.11.1=jacocoAnt
org.ow2.asm:asm:9.11.1=jacocoAnt,testCompileClasspath,testRuntimeClasspath
org.postgresql:postgresql:42.7.15=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.reflections:reflections:0.10.2=checkstyle
org.rnorth.duct-tape:duct-tape:1.0.8=testCompileClasspath,testRuntimeClasspath
org.skyscreamer:jsonassert:1.5.3=testCompileClasspath,testRuntimeClasspath
org.slf4j:jul-to-slf4j:2.0.20=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.slf4j:slf4j-api:2.0.20=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.slf4j:slf4j-simple:2.0.20=checkstyle
org.springframework.boot:spring-boot-actuator-autoconfigure:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-actuator:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-autoconfigure:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-dependencies:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-flyway:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-health:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-http-converter:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-jackson:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-jdbc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-metrics:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-observation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-persistence:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-security-oauth2-resource-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-security:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-servlet:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-sql:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-actuator:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-flyway:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-jackson:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-jdbc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-logging:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-micrometer-metrics:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-security-oauth2-resource-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-security:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-test:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-tomcat-runtime:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-tomcat:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-validation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-webmvc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-test-autoconfigure:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-test:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-tomcat:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-transaction:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-validation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-web-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-webmvc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-config:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-core:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-crypto:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-oauth2-core:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-oauth2-jose:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-oauth2-resource-server:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-web:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-aop:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-beans:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-context:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-core:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-expression:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-jdbc:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-test:7.1.0=testCompileClasspath,testRuntimeClasspath
org.springframework:spring-tx:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-web:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-webmvc:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-bom:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-database-commons:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-jdbc:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-postgresql:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers:2.0.5=testCompileClasspath,testRuntimeClasspath
org.xerial.snappy:snappy-java:1.1.10.7=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.xmlresolver:xmlresolver:6.1.0=checkstyle
org.xmlunit:xmlunit-core:2.14.0=testCompileClasspath,testRuntimeClasspath
org.yaml:snakeyaml:2.7=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-core:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-databind:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson:jackson-bom:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
empty=annotationProcessor,developmentOnly,testAndDevelopmentOnly,testAnnotationProcessor
```

---

## Production impact, choices, pros/cons and warnings

| Choice | Situation | Pros | Cons / production impact |
|---|---|---|---|
| PostgreSQL `FOR UPDATE SKIP LOCKED` per row | Multiple inventory instances run expiry worker | No duplicate release across instances; no global lock bottleneck | Row lock held during stock release/outbox insert in one short transaction; avoid adding remote calls inside this transaction |
| Per-row transaction rather than whole batch | One bad row should not roll back whole cycle | Bounded lock time; failure isolates; next cycle retries | More commits per batch; batch size tuned; metrics monitors failures |
| Reuse existing `InventoryService.release` | Avoid duplicated stock/outbox logic | Same stock invariant checks, event factory, idempotent RELEASED handling | `release` re-selects reservation FOR UPDATE in same tx (reentrant same connection) — tested; future refactor must preserve lock semantics |
| Stable key `expiry:<reservationId>` | Crash/retry after release failure | Idempotent; no random keys or extra schema needed | If same reservation is released later by saga with different key after expiry already released, existing release returns RELEASED no new outbox; safe |
| Reason `RESERVATION_EXPIRED` code | Audit/event consumers distinguish expiry from checkout compensation | Contract-compatible `inventory.stock.released.v1`; docs/alerts can filter | Do not change reason carelessly; schema pattern uppercase; reason config env-overridable but keep bounded pattern |
| Micrometer counters | Ops needs visibility/alerts | Exposes expiry releases/failures for dashboards/alerts | Not a full SLO alert rule yet; wire alert/dashboard in observability slices `39`/`48`; count failures alone doesn't distinguish cause without logs |
| Scheduled worker disabled in unrelated tests | Existing security/API tests do not need background expiry | Deterministic tests; avoids unintended release during tests | Production env default true; deployment must not set `INVENTORY_EXPIRY_SCHEDULING_ENABLED=false` unless intentionally pausing expiry |

### Warnings — what NOT to implement wrongly

1. **Do not remove `FOR UPDATE SKIP LOCKED`** or run expiry select outside the per-row transaction; multiple replicas would race and produce conflicting stock updates/duplicate outbox events.
2. **Do not include remote HTTP calls/Kafka sends inside the expiry transaction**; outbox insert only; relay `22` publishes asynchronously. Long transactions can block stock reservations.
3. **Do not release COMMITTED/RELEASED or future-expiry reservations.** Query filters `status='HELD' AND expires_at <= now`; keep tests for future row unchanged.
4. **Do not use arbitrary free-text reason**; keep reason code validated by existing `InventoryService.normalizeReason` (`^[A-Z0-9_]{1,64}$`). Config env could break pattern if changed; deployment must use uppercase code.
5. **Do not bypass `InventoryService.release`** by direct status update; would skip stock restoration/outbox/idempotency.
6. **Do not assume expiry equals saga compensation.** Saga release uses reason `SAGA_COMPENSATION`; expiry uses `RESERVATION_EXPIRED`. Both generate released events with same idempotent semantics; consumers should treat both as stock restored.
7. **Do not expose a public HTTP endpoint to trigger expiry** in this slice; future internal operational endpoint needs service scope/audit/ADR.
8. **Do not skip metric registration**; hidden failures could leave reserved stock forever. Dashboard/alert wiring is future observability slices, but counters exist now.
9. **Do not rely on test property defaults in production**; `application.yml` default scheduling enabled true. Verify env when deploying.

## Validation commands and actual evidence

```bash
cd "$APP_ROOT"
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
cd services/inventory-service
./gradlew --no-daemon --console=plain --write-locks clean build
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/verify-contracts.sh
./scripts/build-all.sh
```

Actual results:
```text
inventory-service ./gradlew --write-locks clean build   BUILD SUCCESSFUL
  InventoryOutboxRelayIntegrationTests > relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() PASSED
  InventoryServiceIntegrationTests > validationUnknownStockInsufficientStockAndHealthContractsWork() PASSED
  InventoryServiceIntegrationTests > concurrentReservationsDoNotOversell() PASSED
  InventoryServiceIntegrationTests > releaseRestoresAvailabilityAndIsIdempotent() PASSED
  InventoryServiceIntegrationTests > adjustmentReservationCommitLifecycleAndIdempotencyWork() PASSED
  InventoryServiceIntegrationTests > securityEnforcesJwtAudienceScopesAndAdjustmentActorIntegrity() PASSED
  ReservationExpiryIntegrationTests > expiryReleasesOnlyDueHeldReservationsExactlyOnceWithOutboxAndConcurrentWorkers() PASSED
  ReservationStatusTest > lifecycleAllowsOnlyHeldToTerminalTransition() PASSED
.
```
Root build/contracts/wrappers were validated after the slice in the combined root run; ECJ resource/unused audit reported 0 warnings/0 errors for inventory-service after new code (no suppressions).

What new integration test proves with real PostgreSQL 18.7:
- Seed due HELD reservation (`expires_at` past, qty2) and future HELD reservation (qty1) on stock 10/3 reserved.
- Two concurrent threads call `expireDueReservations()` simultaneously: exactly one release succeeds, zero failures; only due reservation becomes RELEASED, future stays HELD, stock reserved becomes 1.
- Exactly one `inventory.stock.released.v1` outbox row for due reservation with payload containing `RESERVATION_EXPIRED` and SKU.
- Second worker cycle releases 0 and does not duplicate outbox event.
- Micrometer `inventory.reservation.expired` counter incremented.

### Honest validation history/corrections

- First build failed all contexts with `NoSuchBeanDefinitionException: ReservationExpiryProperties` because properties were registered only in conditional scheduling config; fixed by adding unconditional `ReservationExpiryConfig` and removing binding from conditional scheduling config. Rebuilt and all 8 inventory tests passed.
- No files removed, no cloud resources/credentials, no new dependency beyond existing actuator/Micrometer; lockfile verified unchanged.

## Next flow

Reference `31` complete. Next reference-creation/apply flow is **`32-PAYMENT-SERVICE_PROVIDER_SANDBOX_ADAPTER_AND_WEBHOOK_RECONCILIATION_FULL_REFERENCE.md`**, then `33`–`65` in strict canonical order.
