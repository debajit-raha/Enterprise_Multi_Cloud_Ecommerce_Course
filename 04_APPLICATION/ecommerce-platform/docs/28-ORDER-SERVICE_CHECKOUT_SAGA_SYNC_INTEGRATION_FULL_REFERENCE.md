# 28 — Order Service Checkout Saga Sync Integration Full Reference

> **Reference order:** 28 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/28-ORDER-SERVICE_CHECKOUT_SAGA_SYNC_INTEGRATION_FULL_REFERENCE.md`
> **Service/scope:** `order-service` orchestrator calling real `inventory-service` and `payment-service` over secured HTTP with OAuth2 client credentials
> **Slice:** Synchronous checkout saga orchestration: order placed outbox -> reserve inventory -> authorize/capture payment -> commit reservation -> confirm order + outbox confirmed; payment decline/nonretryable failure releases reservation and writes order failed outbox + 409; insufficient stock fails at inventory + order failed outbox + 409; bounded retry/backoff, stable idempotency keys, simple circuit breaker, idempotent replay and real full HTTP flow validation.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — implemented directly in actual repo and validated on 2026-12-16
> **Predecessor references:** `27-NOTIFICATION-SERVICE_KAFKA_CONSUMER_SLICE_FULL_REFERENCE.md`; saga state ownership blueprint ADR-0003 / D-012
> **Successor in follow-up queue:** `29-ORDER-SERVICE_INTERNAL_REFERENCE_AND_COMPENSATION_ENDPOINTS_FULL_REFERENCE.md`
> **Immutability rule:** after apply, create a new numbered `.md` for any later behavior change; update only map tracking/evidence.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 28)

**Analogy in plain words:** A trip planner books a table (reserve inventory) then a taxi (authorize payment); if taxi is declined, the planner cancels the table (release reservation). It uses a trip notebook (saga table) with stable booking refs (idempotency) and explicit compensation.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Trip planner | **CheckoutSagaOrchestrator in order-service** | Coordinates order, inventory reserve, payment authorize, inventory commit/payment capture. | Orders confirmed without stock/payment or orphan holds. |
| Trip notebook + booking refs | **checkout_sagas table + stable Idempotency-Key per step** | Tracks saga state/ids so retries/recovery are safe. | Double reservations/charges after crashes. |
| Backup plan | **Compensation release/refund + FAILED/COMPENSATING states** | Releases stock and refunds if later step fails; controlled recovery. | Leaked stock holds or customer money. |
| Bounded retry + circuit breaker | **Retry/backoff and circuit breaker on downstream HTTP calls** | Avoids endless calls during outage and handles transient blips. | Cascading failure/hammering a sick service. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply order saga migration/config/orchestrator/client/token provider/tests. | Implements real synchronous checkout orchestration. | Build passes; saga migration exists. |
| 2 | Run order tests with real Keycloak/Postgres/Inventory/Payment containers. | Proves success, decline compensation and insufficient-stock flows. | Order/saga tests PASSED. |
| 3 | Run real full-HTTP verify-checkout-saga.sh script. | Confirms success CONFIRMED, declined compensation, insufficient stock with cleanup. | OK: real HTTP checkout saga success, payment-declined compensation and insufficient-stock flows passed. |
| 4 | Inspect outbox/idempotency DB rows. | Proves no duplicate order/reservation/payment on replay. | Exactly one order/reservation/payment; outbox matches state. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd 04_APPLICATION/ecommerce-platform && ./scripts/verify-checkout-saga.sh
SAGA_SKIP_BUILD=1 ./scripts/verify-checkout-saga.sh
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
    S1["1. Create order PENDING_PAYMENT"]:::step
    S2["2. Reserve inventory HELD via OAuth2 client credentials"]:::data
    S3["3. Authorize+capture payment via client credentials"]:::data
    S4["4. Commit reservation; mark order CONFIRMED; outbox confirmed"]:::verify
    S5["5. On decline/stock failure compensate release/refund + FAILED outbox"]:::warn
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification (required distinction)

- **IMPLEMENTED IN THIS SLICE:** synchronous checkout saga in `order-service`, migration V2 saga table, real HTTP adapters to inventory/payment with OAuth2 client credentials, stable idempotency keys, bounded retry/backoff, simple circuit breaker, compensation (release reservation/refund captured payment when applicable), order confirmed/failed outbox events, 409 ProblemDetails mapping, full real HTTP flow verification scripts and CI gate.
- **OPTIONAL COMPARISON LAB:** none added. Cloud MSK/IAM/SASL/TLS, managed service mesh/mTLS, Terraform, Vault secrets, real payment provider sandbox and Flink are future slices (`32`, `41`, `43`–`62`). Do not deploy them from this slice.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** OpenShift runtime, Nomad/Consul/Boundary, alternate database/broker, provider card data in service, unapproved cloud APIs/resources. No cloud account/credential/spend used; all validation local Docker only.
- **Removed files in this slice:** None.

## Slice purpose and implemented scope

The orchestrator keeps the synchronous critical path from blueprint sequence `04-checkout-sequence` while each service owns its own database and outbox. `order-service` persists the saga state and order transitions atomically with outbox events; terminal HTTP failure still leaves the order persisted as `FAILED` with an `orders.order.failed.v1` outbox event. No distributed transaction/2PC is used.

Implemented:
- Migration `V2__add_checkout_saga.sql` with `checkout_sagas`.
- Saga domain/state/repository/orchestrator/client/token/circuit-breaker classes.
- Order confirmed/failed outbox events matching contracts from `19`.
- Controller orchestration and 409 RFC 9457 `CHECKOUT_FAILED` with `reasonCode`/`failedStep`.
- Stable idempotency keys `saga:<orderId>:reserve|payment|commit|release|refund`.
- Bounded retries (`max-attempts`, backoff) and per-downstream circuit breaker.
- Real local validation scripts + CI step and complete documentation.

Deferred / not in this slice:
- `/internal/v1/orders/{orderId}/compensate` and `/reference` controlled recovery endpoints (reference `29`). `COMPENSATING` state is persisted for later recovery if compensation cleanup itself fails.
- Reservation expiry worker (`31`); expired HELD reservations are the safety net for an ambiguous inventory reservation after total dependency failure.
- Real payment provider sandbox, provider webhook reconciliation and refund timing/query-by-order reconciliation (`32`).
- Acceptance of payment instrument token from browser/BFF (`40`); this slice uses configurable synthetic adapter token `tok_saga_approved` / `tok_declined` for deterministic local flows.
- Kafka publishing during saga script: outbox rows are verified in PostgreSQL; Kafka relay behavior for order events was already validated in `21` and for inventory/payment in `22`/`23`. The saga script disables relay background network traffic with huge initial delay, not a production setting.
- Vault/dynamic secrets, mTLS/service mesh, observability metrics/traces (`41`/`43`/`39`). Secrets in local script are explicitly synthetic/local-only.

## Absolute base path

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
```

All relative paths below are from `$APP_ROOT` unless prefixed with `04_APPLICATION/ecommerce-platform/`.

## File tree for this slice (status-marked)

Status legend: `NEW`, `UPDATED`, `REFERENCE CHECK` unchanged.

```text
04_APPLICATION/ecommerce-platform/
├── .github/workflows/ci.yml                                    # UPDATED: checkout saga full HTTP flow gate
├── scripts/
│   ├── verify-checkout-saga.sh                                # NEW: containers + 3 real services + success/decline/insufficient flows + cleanup
│   └── verify_checkout_saga.py                                # NEW: Keycloak config + HTTP + PostgreSQL/outbox assertions
└── services/order-service/
    ├── build.gradle                                           # REFERENCE CHECK: no new deps
    ├── gradle.lockfile                                        # REFERENCE CHECK: validated by --write-locks
    └── src/
        ├── main/resources/application.yml                     # UPDATED: outbox moved under ecommerce + checkout.saga config
        ├── main/resources/db/migration/
        │   └── V2__add_checkout_saga.sql                      # NEW
        ├── main/java/com/example/ecommerce/order/
        │   ├── api/OrderController.java                       # UPDATED
        │   ├── api/ProblemDetailsExceptionHandler.java        # UPDATED
        │   ├── outbox/OrderEventFactory.java                  # UPDATED: confirmed/failed events
        │   ├── repository/OrderRepository.java                # UPDATED
        │   ├── repository/JdbcOrderRepository.java            # UPDATED
        │   └── saga/
        │       ├── CheckoutConflictException.java             # NEW
        │       ├── CheckoutDependencyException.java           # NEW
        │       ├── CheckoutSaga.java                          # NEW
        │       ├── CheckoutSagaConfig.java                    # NEW
        │       ├── CheckoutSagaOrchestrator.java              # NEW
        │       ├── CheckoutSagaProperties.java                # NEW
        │       ├── CheckoutSagaRepository.java                # NEW
        │       ├── CheckoutSagaStateService.java              # NEW
        │       ├── CheckoutSagaStatus.java                    # NEW
        │       ├── InventoryPaymentClient.java                # NEW
        │       ├── OAuth2ClientCredentialsProvider.java       # NEW
        │       └── SimpleCircuitBreaker.java                  # NEW
        └── test/java/com/example/ecommerce/order/
            ├── OrderOutboxRelayIntegrationTests.java          # UPDATED: saga disabled property
            └── OrderServiceIntegrationTests.java              # UPDATED: saga disabled property
Inventory-service and payment-service source/config are REFERENCE CHECK unchanged; they participate over their existing secured HTTP APIs and outbox tables.
```

Removed files: None.

## Complete file-purpose table

| Full relative path from workspace root | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/.github/workflows/ci.yml` | UPDATED | Adds real checkout saga full-HTTP flow verification step after wrapper/build/contracts gates; uses `SAGA_SKIP_BUILD=1` because `build-all.sh` already produced service jars. |
| `04_APPLICATION/ecommerce-platform/scripts/verify-checkout-saga.sh` | NEW | Starts pinned Keycloak 26.8.2 + PostgreSQL 18.7 containers and real inventory/payment/order service jars, seeds deterministic stock, runs success flow, restarts order-service with declined synthetic payment token for compensation flow, runs insufficient-stock flow, tears down processes/containers via trap. |
| `04_APPLICATION/ecommerce-platform/scripts/verify_checkout_saga.py` | NEW | Configures real Keycloak realm/client scopes/audience mappers/service-account clients/users and drives real HTTP flows; asserts HTTP 201/409 codes, statuses, Keycloak auth, PostgreSQL order/saga/inventory/payment/outbox state and idempotent replay. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/application.yml` | UPDATED | Moves the outbox Kafka block from incorrect placement under `info` into the `ecommerce` block and adds `ecommerce.checkout.saga` env-overridable settings (enabled, downstream URLs, token URI/client credentials/scopes, synthetic payment token, timeouts, retry/backoff, circuit breaker). |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/db/migration/V2__add_checkout_saga.sql` | NEW | Adds checkout_sagas table owned by order-service with status constraints, reservation/payment IDs, failure reason/step, last_error, timestamps, optimistic version and status/updated index. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaProperties.java` | NEW | Typed `ecommerce.checkout.saga` properties with inline comments for security/operation/retry/circuit-breaker settings; feature switch for non-saga tests only. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaConfig.java` | NEW | Enables `CheckoutSagaProperties` configuration binding. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStatus.java` | NEW | Saga state enum: STARTED, INVENTORY_RESERVED, PAYMENT_AUTHORIZED, COMPLETED, COMPENSATING, COMPENSATED, FAILED with terminal-state helper. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSaga.java` | NEW | Immutable saga projection record persisted/reloaded by repository. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutConflictException.java` | NEW | Saga/checkout business failure carrying reasonCode + failedStep, mapped to HTTP 409 CHECKOUT_FAILED ProblemDetail. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutDependencyException.java` | NEW | Downstream/network/auth/validation failure carrying step, reasonCode and retryable flag for bounded retry/circuit breaker. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaRepository.java` | NEW | JdbcTemplate saga persistence with insert-if-absent idempotency, load, optimistic update and error truncation boundary. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/SimpleCircuitBreaker.java` | NEW | Per-downstream in-memory failure threshold/open-duration circuit breaker with synchronized state updates. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/OAuth2ClientCredentialsProvider.java` | NEW | Real OAuth2 client-credentials token fetch via HTTP Basic/form using Java HttpClient, caches token with expiry safety margin, maps token errors to retryable/non-retryable dependency exceptions without logging secrets. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/InventoryPaymentClient.java` | NEW | Real HTTP client for inventory reserve/commit/release and payment authorize/refund with stable idempotency keys `saga:<orderId>:<operation>`, correlation id propagation, bearer token, JSON parsing, bounded retries/backoff and circuit breaker; allow-listed provider `synthetic` and no card data. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java` | NEW | Transactional state transitions and atomic order+outbox+saga updates for complete confirmation, failure, compensation and idempotent status changes. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaOrchestrator.java` | NEW | Synchronous checkout saga coordinator: begin -> reserve -> authorize/capture -> commit reservation -> confirm order; compensation release/refund on decline/payment dependency/commit failure; terminal replay behavior and COMPENSATING fallback for recovery endpoint slice 29. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java` | UPDATED | Calls CheckoutSagaOrchestrator.orchestrateIfEnabled after order persistence; returns confirmed/failed-saga result; existing GET/cancel unchanged. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java` | UPDATED | Maps CheckoutConflictException to RFC 9457 409 with code CHECKOUT_FAILED plus reasonCode and failedStep properties; existing handlers unchanged. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/outbox/OrderEventFactory.java` | UPDATED | Adds orders.order.confirmed.v1 and orders.order.failed.v1 outbox events matching frozen JSON contracts from reference 19. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java` | UPDATED | Adds updateConfirmation and updateFailure methods for atomic order state + outbox event writes. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java` | UPDATED | Implements optimistic status updates + outbox insert for confirmation/failure using existing outbox path. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java` | UPDATED | Disables checkout saga only for existing persistence/security tests via test property; existing assertions unchanged. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderOutboxRelayIntegrationTests.java` | UPDATED | Disables checkout saga only for outbox relay test context; existing test unchanged. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradle.lockfile` | REFERENCE CHECK | Dependency lock unchanged by reference 28 (no new libraries; JDK HttpClient/ObjectMapper already present); validated by `--write-locks clean build`. |

## Complete file contents (copy-paste full files)

### File 28.1: `04_APPLICATION/ecommerce-platform/.github/workflows/ci.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/.github/workflows/ci.yml`

Full application-repository-relative path: `.github/workflows/ci.yml`

Status: `UPDATED` — Adds real checkout saga full-HTTP flow verification step after wrapper/build/contracts gates; uses `SAGA_SKIP_BUILD=1` because `build-all.sh` already produced service jars.

```yaml
name: ci
on:
  push:
  pull_request:
jobs:
  build:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v7.0.1
      - uses: actions/setup-java@v6.3.0
        with:
          distribution: temurin
          java-version: '21'
      - name: Verify wrapper checksums
        run: ./scripts/verify-wrappers.sh
      - name: Build and test all services
        run: ./scripts/build-all.sh
      - name: Validate API/event contracts
        run: |
          python3 -m venv .venv-contracts
          . .venv-contracts/bin/activate
          python -m pip install --disable-pip-version-check -r contracts/requirements.txt
          ./scripts/verify-contracts.sh --with-schema-registry
      - name: Verify checkout saga full HTTP flow
        env:
          SAGA_SKIP_BUILD: '1'
        run: ./scripts/verify-checkout-saga.sh
```

### File 28.2: `04_APPLICATION/ecommerce-platform/scripts/verify-checkout-saga.sh`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify-checkout-saga.sh`

Full application-repository-relative path: `scripts/verify-checkout-saga.sh`

Status: `NEW` — Starts pinned Keycloak 26.8.2 + PostgreSQL 18.7 containers and real inventory/payment/order service jars, seeds deterministic stock, runs success flow, restarts order-service with declined synthetic payment token for compensation flow, runs insufficient-stock flow, tears down processes/containers via trap.

```bash
#!/usr/bin/env bash
set -euo pipefail

# Real local full-HTTP checkout saga verification (reference 28).
# Starts pinned Keycloak + PostgreSQL 18.7 + three real service jars, runs success and
# compensation flows over HTTP, asserts PostgreSQL/outbox state, then tears down everything.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
KEYCLOAK_IMAGE="quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406"
POSTGRES_IMAGE="postgres:18.7"
WORK_DIR="$(mktemp -d)"
ORDER_PID=""
INV_PID=""
PAY_PID=""

cleanup() {
  set +e
  for pid in "$ORDER_PID" "$INV_PID" "$PAY_PID"; do
    [[ -n "$pid" ]] && kill "$pid" 2>/dev/null
  done
  sleep 1
  for pid in "$ORDER_PID" "$INV_PID" "$PAY_PID"; do
    [[ -n "$pid" ]] && kill -9 "$pid" 2>/dev/null
  done
  if [[ "${SAGA_DEBUG:-0}" == "1" && -d "$WORK_DIR" ]]; then
    for log in "$WORK_DIR"/*.log; do echo "===== $log"; tail -80 "$log"; done
  fi
  docker rm -f ecom-saga-keycloak ecom-saga-postgres >/dev/null 2>&1
  rm -rf "$WORK_DIR"
}
trap cleanup EXIT

wait_http() {
  local name="$1" url="$2" attempts="${3:-120}"
  for ((i=1; i<=attempts; i++)); do
    if curl -fsS "$url" >/dev/null 2>&1; then return 0; fi
    sleep 1
  done
  echo "Timed out waiting for $name at $url" >&2
  return 1
}

start_service() {
  local service="$1" port="$2" log="$3"; shift 3
  local jar
  jar="$(find "$ROOT_DIR/services/$service/build/libs" -maxdepth 1 -name '*.jar' ! -name '*-plain.jar' | head -1)"
  if [[ -z "$jar" ]]; then echo "Missing jar for $service; run build first" >&2; exit 1; fi
  env SERVER_PORT="$port" OUTBOX_INITIAL_DELAY_MS=3600000 "$@" \
    java -jar "$jar" >"$log" 2>&1 &
  echo $!
}

if [[ "${SAGA_SKIP_BUILD:-0}" != "1" ]]; then
  for svc in inventory-service payment-service order-service; do
    (cd "$ROOT_DIR/services/$svc" && ./gradlew --no-daemon --console=plain bootJar >/dev/null)
  done
fi

docker rm -f ecom-saga-keycloak ecom-saga-postgres >/dev/null 2>&1 || true
docker run -d --name ecom-saga-keycloak -p 127.0.0.1:18081:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  "$KEYCLOAK_IMAGE" start-dev >/dev/null
docker run -d --name ecom-saga-postgres -p 127.0.0.1:15432:5432 \
  -e POSTGRES_USER=ecom -e POSTGRES_PASSWORD=ecom -e POSTGRES_DB=ecom \
  "$POSTGRES_IMAGE" >/dev/null

for ((i=1; i<=120; i++)); do
  if docker exec ecom-saga-postgres pg_isready -U ecom >/dev/null 2>&1; then break; fi
  sleep 1
done
for db in orders inventory payments; do
  docker exec -e PGPASSWORD=ecom ecom-saga-postgres \
    psql -U ecom -d ecom -c "CREATE DATABASE $db" >/dev/null
done
wait_http "Keycloak" "http://127.0.0.1:18081/realms/master" 120

OAUTH_ISSUER="http://127.0.0.1:18081/realms/ecommerce"
INV_PID=$(start_service inventory-service 18091 "$WORK_DIR/inventory.log" \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/inventory DB_USERNAME=ecom DB_PASSWORD=ecom \
  OAUTH_ISSUER_URI="$OAUTH_ISSUER" OAUTH_AUDIENCE=inventory-service)
PAY_PID=$(start_service payment-service 18092 "$WORK_DIR/payment.log" \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/payments DB_USERNAME=ecom DB_PASSWORD=ecom \
  OAUTH_ISSUER_URI="$OAUTH_ISSUER" OAUTH_AUDIENCE=payment-service \
  PAYMENT_WEBHOOK_SECRET=local-synthetic-webhook-secret)

wait_http "inventory-service" "http://127.0.0.1:18091/health/ready" 180
wait_http "payment-service" "http://127.0.0.1:18092/health/ready" 180

# Seed deterministic stock for the saga test after Flyway migrations exist.
docker exec -e PGPASSWORD=ecom ecom-saga-postgres psql -U ecom -d inventory -v ON_ERROR_STOP=1 -c \
  "INSERT INTO stock_items (sku, on_hand_quantity, reserved_quantity, version, updated_at) VALUES ('SKU-SAGA-1', 10, 0, 0, now()) ON CONFLICT (sku) DO UPDATE SET on_hand_quantity=10, reserved_quantity=0, version=0" >/dev/null

ORDER_COMMON=(
  DB_URL=jdbc:postgresql://127.0.0.1:15432/orders DB_USERNAME=ecom DB_PASSWORD=ecom
  OAUTH_ISSUER_URI="$OAUTH_ISSUER" OAUTH_AUDIENCE=order-service
  CHECKOUT_SAGA_ENABLED=true
  INVENTORY_BASE_URL=http://127.0.0.1:18091
  PAYMENT_BASE_URL=http://127.0.0.1:18092
  SAGA_TOKEN_URI="$OAUTH_ISSUER/protocol/openid-connect/token"
  SAGA_INVENTORY_CLIENT_ID=order-inventory-client
  SAGA_INVENTORY_CLIENT_SECRET=local-inventory-secret
  SAGA_INVENTORY_SCOPE="inventory.write aud-inventory-service"
  SAGA_PAYMENT_CLIENT_ID=order-payment-client
  SAGA_PAYMENT_CLIENT_SECRET=local-payment-secret
  SAGA_PAYMENT_SCOPE="payments.write aud-payment-service"
)
ORDER_PID=$(start_service order-service 18093 "$WORK_DIR/order-success.log" \
  "${ORDER_COMMON[@]}" CHECKOUT_PAYMENT_METHOD_TOKEN=tok_saga_approved)
wait_http "order-service success" "http://127.0.0.1:18093/health/ready" 180
python3 "$ROOT_DIR/scripts/verify_checkout_saga.py" \
  http://127.0.0.1:18081 http://127.0.0.1:18093 http://127.0.0.1:18091 http://127.0.0.1:18092 ecom-saga-postgres >"$WORK_DIR/success.log"
cat "$WORK_DIR/success.log"

# Restart only order-service with deterministic declined synthetic token to test compensation.
kill "$ORDER_PID"; wait "$ORDER_PID" 2>/dev/null || true; ORDER_PID=""
ORDER_PID=$(start_service order-service 18093 "$WORK_DIR/order-decline.log" "${ORDER_COMMON[@]}" CHECKOUT_PAYMENT_METHOD_TOKEN=tok_declined)
wait_http "order-service decline" "http://127.0.0.1:18093/health/ready" 180
# Keycloak configuration is idempotent (409 accepted for existing realm/client/scope/user).
python3 - "$ROOT_DIR" <<'PY'
import importlib.util, sys
from pathlib import Path
root = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("saga_verify", root / "scripts/verify_checkout_saga.py")
mod = importlib.util.module_from_spec(spec)
sys.argv = [str(root / "scripts/verify_checkout_saga.py")]
spec.loader.exec_module(mod)
mod.configure_keycloak()
token = mod.customer_token()
mod.decline_flow(token)
mod.insufficient_flow(token)
PY
echo "OK: real HTTP checkout saga success, payment-declined compensation and insufficient-stock flows passed"
```

### File 28.3: `04_APPLICATION/ecommerce-platform/scripts/verify_checkout_saga.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify_checkout_saga.py`

Full application-repository-relative path: `scripts/verify_checkout_saga.py`

Status: `NEW` — Configures real Keycloak realm/client scopes/audience mappers/service-account clients/users and drives real HTTP flows; asserts HTTP 201/409 codes, statuses, Keycloak auth, PostgreSQL order/saga/inventory/payment/outbox state and idempotent replay.

```python
#!/usr/bin/env python3
"""Real full-HTTP checkout saga verification for reference 28.

Configures Keycloak over HTTP, runs success/decline/insufficient-stock HTTP flows
against three real running services, and checks PostgreSQL state/outbox directly.
"""
from pathlib import Path
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import subprocess

KEYCLOAK = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:18081"
ORDER = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:18093"
INVENTORY = sys.argv[3] if len(sys.argv) > 3 else "http://127.0.0.1:18091"
PAYMENT = sys.argv[4] if len(sys.argv) > 4 else "http://127.0.0.1:18092"
PG_CONTAINER = sys.argv[5] if len(sys.argv) > 5 else "ecom-saga-postgres"
REALM = "ecommerce"


def request(method, url, body=None, headers=None, expected=None):
    data = None
    if body is not None:
        if isinstance(body, (dict, list)):
            data = json.dumps(body).encode()
        else:
            data = body.encode() if isinstance(body, str) else body
    req_headers = dict(headers or {})
    req = urllib.request.Request(url, data=data, method=method, headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status = resp.status
            text = resp.read().decode()
    except urllib.error.HTTPError as exc:
        status = exc.code
        text = exc.read().decode()
    if expected is not None and status not in expected:
        raise AssertionError(f"{method} {url} -> {status}, expected {expected}: {text}")
    return status, text


def json_call(method, url, body=None, headers=None, expected=(200, 201)):
    status, text = request(method, url, body=body, headers=headers, expected=expected)
    return status, (json.loads(text) if text.strip() else {})


def form(url, values, headers=None, expected=(200,)):
    data = urllib.parse.urlencode(values).encode()
    return request("POST", url, body=data, headers={**(headers or {}),
                   "Content-Type": "application/x-www-form-urlencoded"}, expected=expected)


def psql(db, sql):
    result = subprocess.run(
        ["docker", "exec", "-e", "PGPASSWORD=ecom", PG_CONTAINER,
         "psql", "-U", "ecom", "-d", db, "-t", "-A", "-c", sql],
        check=True, capture_output=True, text=True)
    return result.stdout.strip()


def wait_keycloak():
    deadline = time.time() + 120
    while time.time() < deadline:
        try:
            status, _ = request("GET", KEYCLOAK + "/realms/master")
            if status == 200:
                return
        except Exception:
            pass
        time.sleep(2)
    raise AssertionError("Keycloak did not become ready")


def configure_keycloak():
    wait_keycloak()
    status, body = form(KEYCLOAK + "/realms/master/protocol/openid-connect/token", {
        "grant_type": "password", "client_id": "admin-cli",
        "username": "admin", "password": "admin"})
    admin = json.loads(body)["access_token"]
    auth = {"Authorization": "Bearer " + admin, "Content-Type": "application/json"}
    request("POST", KEYCLOAK + "/admin/realms", body={"realm": REALM, "enabled": True},
            headers=auth, expected=(201, 409))
    for scope in ["orders.write", "orders.read.own", "orders.read.all",
                  "inventory.write", "payments.write"]:
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", body={
            "name": scope, "protocol": "openid-connect",
            "attributes": {"include.in.token.scope": "true", "display.on.consent.screen": "false"}},
            headers=auth, expected=(201, 409))
    for audience in ["order-service", "inventory-service", "payment-service"]:
        # Client-scope audience mappers are evaluated for both password and service-account tokens.
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", body={
            "name": "aud-" + audience, "protocol": "openid-connect",
            "attributes": {"include.in.token.scope": "false", "display.on.consent.screen": "false"}},
            headers=auth, expected=(201, 409))
        _, scopes_text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes",
                                 headers=auth, expected=(200,))
        scope_uuid = next(s["id"] for s in json.loads(scopes_text) if s["name"] == "aud-" + audience)
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes/{scope_uuid}/protocol-mappers/models",
                body={"name": "aud-" + audience, "protocol": "openid-connect",
                      "protocolMapper": "oidc-audience-mapper",
                      "config": {"included.client.audience": audience,
                                 "access.token.claim": "true", "id.token.claim": "false"}},
                headers=auth, expected=(201, 409))

    def create_client(client_id, public, secret, audience, scopes, service_account=False):
        client_mappers = []
        if client_id == "order-service":
            client_mappers.append({
                "name": "customer-id", "protocol": "openid-connect",
                "protocolMapper": "oidc-usermodel-property-mapper",
                "config": {"user.attribute": "username", "claim.name": "customer_id",
                           "jsonType.label": "String", "access.token.claim": "true",
                           "id.token.claim": "false"}})
        body = {
            "clientId": client_id, "enabled": True, "publicClient": public,
            "directAccessGrantsEnabled": not service_account,
            "serviceAccountsEnabled": service_account,
            "standardFlowEnabled": False, "protocol": "openid-connect",
            "optionalClientScopes": scopes, "defaultClientScopes": ["aud-" + audience],
            "protocolMappers": client_mappers, "fullScopeAllowed": True,
        }
        if secret is not None:
            body["secret"] = secret
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/clients", body=body,
                headers=auth, expected=(201, 409))

    create_client("order-service", True, None, "order-service",
                  ["orders.write", "orders.read.own", "orders.read.all"])
    create_client("order-inventory-client", False, "local-inventory-secret", "inventory-service",
                  ["inventory.write"], service_account=True)
    create_client("order-payment-client", False, "local-payment-secret", "payment-service",
                  ["payments.write"], service_account=True)
    # Audience mappers resolve included.client.audience against a real Keycloak client.
    for audience in ["inventory-service", "payment-service"]:
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/clients", body={
            "clientId": audience, "enabled": True, "publicClient": False,
            "standardFlowEnabled": False, "directAccessGrantsEnabled": False,
            "serviceAccountsEnabled": False, "protocol": "openid-connect"},
            headers=auth, expected=(201, 409))

    def assign_scope(client_id, scope_name, endpoint):
        req = urllib.request.Request(f"{KEYCLOAK}/admin/realms/{REALM}/clients?clientId="
                                     + urllib.parse.quote(client_id), headers=auth)
        with urllib.request.urlopen(req, timeout=15) as resp:
            client_uuid = json.loads(resp.read())[0]["id"]
        req = urllib.request.Request(f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", headers=auth)
        with urllib.request.urlopen(req, timeout=15) as resp:
            scopes = json.loads(resp.read())
        scope_uuid = next(s["id"] for s in scopes if s["name"] == scope_name)
        request("PUT", f"{KEYCLOAK}/admin/realms/{REALM}/clients/{client_uuid}/{endpoint}/{scope_uuid}",
                headers=auth, expected=(204, 200, 400, 409))

    assign_scope("order-service", "aud-order-service", "default-client-scopes")
    for scope in ["orders.write", "orders.read.own", "orders.read.all"]:
        assign_scope("order-service", scope, "optional-client-scopes")
    assign_scope("order-inventory-client", "aud-inventory-service", "default-client-scopes")
    assign_scope("order-inventory-client", "inventory.write", "default-client-scopes")
    assign_scope("order-payment-client", "aud-payment-service", "default-client-scopes")
    assign_scope("order-payment-client", "payments.write", "default-client-scopes")
    request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/users", body={
        "username": "cust_saga", "enabled": True, "email": "cust_saga@example.invalid",
        "firstName": "Saga", "lastName": "Customer", "emailVerified": True,
        "credentials": [{"type": "password", "value": "customer-pass", "temporary": False}]},
        headers=auth, expected=(201, 409))


def customer_token():
    _, body = form(f"{KEYCLOAK}/realms/{REALM}/protocol/openid-connect/token", {
        "grant_type": "password", "client_id": "order-service",
        "username": "cust_saga", "password": "customer-pass",
        "scope": "openid orders.write orders.read.own orders.read.all"})
    return json.loads(body)["access_token"]


def post_order(token, idem, correlation, sku, qty, price=1299):
    return json_call("POST", ORDER + "/v1/orders", body={
        "customerRef": "cust_saga", "currency": "USD",
        "lines": [{"sku": sku, "quantity": qty, "unitPriceMinor": price}]},
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + token,
                 "Idempotency-Key": idem, "X-Correlation-Id": correlation},
        expected=(201, 409))


def main():
    configure_keycloak()
    token = customer_token()
    # success flow
    status, order = post_order(token, "saga-success-1", "corr-saga-success-1", "SKU-SAGA-1", 2)
    assert status == 201, order
    assert order["status"] == "CONFIRMED", order
    order_id = order["orderId"]
    assert order["version"] >= 1
    get_status, fetched = json_call("GET", ORDER + "/v1/orders/" + order_id,
                                    headers={"Authorization": "Bearer " + token})
    assert get_status == 200 and fetched["status"] == "CONFIRMED", fetched
    saga = psql("orders", "SELECT status || '|' || COALESCE(reservation_id,'') || '|' || COALESCE(payment_id,'') FROM checkout_sagas WHERE order_id='" + order_id + "'")
    parts = saga.split("|")
    assert parts[0] == "COMPLETED" and len(parts[1]) > 0 and len(parts[2]) > 0, saga
    outbox_types = psql("orders", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id='" + order_id + "'")
    assert "orders.order.placed.v1" in outbox_types and "orders.order.confirmed.v1" in outbox_types, outbox_types
    order_status = psql("orders", "SELECT status FROM orders WHERE id='" + order_id + "'")
    assert order_status == "CONFIRMED", order_status
    inv = psql("inventory", "SELECT status FROM reservations WHERE order_id='" + order_id + "'")
    assert inv == "COMMITTED", inv
    stock = psql("inventory", "SELECT on_hand_quantity || '|' || reserved_quantity || '|' || (on_hand_quantity - reserved_quantity) FROM stock_items WHERE sku='SKU-SAGA-1'")
    assert stock == "8|0|8", stock
    inv_outbox = psql("inventory", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id IN (SELECT id FROM reservations WHERE order_id='" + order_id + "')")
    assert "inventory.stock.reserved.v1" in inv_outbox, inv_outbox
    pay = psql("payments", "SELECT status || '|' || amount_minor FROM payment_transactions WHERE order_id='" + order_id + "'")
    assert pay == "CAPTURED|2598", pay
    pay_outbox = psql("payments", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id IN (SELECT id FROM payment_transactions WHERE order_id='" + order_id + "')")
    assert "payments.payment.authorized.v1" in pay_outbox and "payments.payment.captured.v1" in pay_outbox, pay_outbox
    # idempotent replay must not create second order/reservation/payment
    replay_status, replay = post_order(token, "saga-success-1", "corr-saga-replay-1", "SKU-SAGA-1", 2)
    assert replay_status == 201 and replay["orderId"] == order_id and replay["status"] == "CONFIRMED", replay
    assert psql("orders", "SELECT count(*) FROM orders WHERE customer_ref='cust_saga' AND idempotency_key='saga-success-1'") == "1"
    assert psql("inventory", "SELECT count(*) FROM reservations WHERE order_id='" + order_id + "'") == "1"
    assert psql("payments", "SELECT count(*) FROM payment_transactions WHERE order_id='" + order_id + "'") == "1"
    print("OK: success flow CONFIRMED with committed reservation, captured payment and placed+confirmed outbox")
    return order_id, token


def decline_flow(token):
    status, body = post_order(token, "saga-decline-1", "corr-saga-decline-1", "SKU-SAGA-1", 1)
    assert status == 409, (status, body)
    assert body.get("code") == "CHECKOUT_FAILED" and body.get("reasonCode") == "PROVIDER_DECLINED" and body.get("failedStep") == "PAYMENT", body
    order_id = psql("orders", "SELECT id FROM orders WHERE idempotency_key='saga-decline-1'")
    assert order_id.startswith("ord_"), order_id
    assert psql("orders", "SELECT status FROM orders WHERE id='" + order_id + "'") == "FAILED"
    outbox_types = psql("orders", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id='" + order_id + "'")
    assert "orders.order.placed.v1" in outbox_types and "orders.order.failed.v1" in outbox_types and "confirmed" not in outbox_types, outbox_types
    saga = psql("orders", "SELECT status || '|' || failure_reason || '|' || failed_step FROM checkout_sagas WHERE order_id='" + order_id + "'")
    assert saga == "COMPENSATED|PROVIDER_DECLINED|PAYMENT", saga
    inv = psql("inventory", "SELECT status FROM reservations WHERE order_id='" + order_id + "'")
    assert inv == "RELEASED", inv
    stock = psql("inventory", "SELECT on_hand_quantity || '|' || reserved_quantity || '|' || (on_hand_quantity - reserved_quantity) FROM stock_items WHERE sku='SKU-SAGA-1'")
    assert stock == "8|0|8", stock
    pay = psql("payments", "SELECT status FROM payment_transactions WHERE order_id='" + order_id + "'")
    assert pay == "FAILED", pay
    print("OK: declined payment compensated reservation RELEASED, order FAILED, failed outbox, HTTP 409")


def insufficient_flow(token):
    status, body = post_order(token, "saga-insufficient-1", "corr-saga-insufficient-1", "SKU-SAGA-1", 100)
    assert status == 409, (status, body)
    assert body.get("code") == "CHECKOUT_FAILED" and body.get("reasonCode") == "INSUFFICIENT_STOCK" and body.get("failedStep") == "INVENTORY", body
    order_id = psql("orders", "SELECT id FROM orders WHERE idempotency_key='saga-insufficient-1'")
    assert psql("orders", "SELECT status FROM orders WHERE id='" + order_id + "'") == "FAILED"
    assert psql("inventory", "SELECT count(*) FROM reservations WHERE order_id='" + order_id + "'") == "0"
    assert psql("payments", "SELECT count(*) FROM payment_transactions WHERE order_id='" + order_id + "'") == "0"
    saga = psql("orders", "SELECT status || '|' || failure_reason || '|' || failed_step FROM checkout_sagas WHERE order_id='" + order_id + "'")
    assert saga == "FAILED|INSUFFICIENT_STOCK|INVENTORY", saga
    outbox_types = psql("orders", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id='" + order_id + "'")
    assert "orders.order.failed.v1" in outbox_types, outbox_types
    print("OK: insufficient stock failed at INVENTORY without reservation/payment, order FAILED + failed outbox")


if __name__ == "__main__":
    _, tok = main()
    if len(sys.argv) > 6 and sys.argv[6] == "decline":
        decline_flow(tok)
    if len(sys.argv) > 6 and sys.argv[6] == "insufficient":
        insufficient_flow(tok)
```

### File 28.4: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/application.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/application.yml`

Full application-repository-relative path: `services/order-service/src/main/resources/application.yml`

Status: `UPDATED` — Moves the outbox Kafka block from incorrect placement under `info` into the `ecommerce` block and adds `ecommerce.checkout.saga` env-overridable settings (enabled, downstream URLs, token URI/client credentials/scopes, synthetic payment token, timeouts, retry/backoff, circuit breaker).

```yaml
spring:
  application:
    name: order-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/orders}
    username: ${DB_USERNAME:orders}
    password: ${DB_PASSWORD:orders}
    hikari:
      maximum-pool-size: 10
      connection-timeout: 3000
  flyway:
    enabled: true
    locations: classpath:db/migration
    baseline-on-migrate: false

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/orders-proof}
    audience: ${OAUTH_AUDIENCE:order-service}
  checkout:
    saga:
      enabled: ${CHECKOUT_SAGA_ENABLED:true}
      inventory-base-url: ${INVENTORY_BASE_URL:http://127.0.0.1:8081}
      payment-base-url: ${PAYMENT_BASE_URL:http://127.0.0.1:8082}
      token-uri: ${SAGA_TOKEN_URI:http://127.0.0.1:18080/realms/ecommerce/protocol/openid-connect/token}
      inventory-client-id: ${SAGA_INVENTORY_CLIENT_ID:order-inventory-client}
      inventory-client-secret: ${SAGA_INVENTORY_CLIENT_SECRET:local-inventory-secret}
      inventory-scope: ${SAGA_INVENTORY_SCOPE:inventory.write}
      payment-client-id: ${SAGA_PAYMENT_CLIENT_ID:order-payment-client}
      payment-client-secret: ${SAGA_PAYMENT_CLIENT_SECRET:local-payment-secret}
      payment-scope: ${SAGA_PAYMENT_SCOPE:payments.write}
      payment-method-token: ${CHECKOUT_PAYMENT_METHOD_TOKEN:tok_saga_approved}
      connect-timeout-ms: ${SAGA_CONNECT_TIMEOUT_MS:2000}
      request-timeout-ms: ${SAGA_REQUEST_TIMEOUT_MS:5000}
      max-attempts: ${SAGA_MAX_ATTEMPTS:3}
      retry-backoff-ms: ${SAGA_RETRY_BACKOFF_MS:200}
      circuit-failure-threshold: ${SAGA_CIRCUIT_FAILURE_THRESHOLD:5}
      circuit-open-ms: ${SAGA_CIRCUIT_OPEN_MS:10000}

  outbox:
    kafka:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${KAFKA_OUTBOX_CLIENT_ID:order-service-outbox-relay}
      poll-interval-ms: ${OUTBOX_POLL_INTERVAL_MS:2000}
      initial-delay-ms: ${OUTBOX_INITIAL_DELAY_MS:2000}
      max-attempts: ${OUTBOX_MAX_ATTEMPTS:10}
      batch-size: ${OUTBOX_BATCH_SIZE:50}
      send-timeout-ms: ${OUTBOX_SEND_TIMEOUT_MS:10000}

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
    name: order-service
    description: Ordering bounded context service
    version: 0.1.0-SNAPSHOT
```

### File 28.5: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/db/migration/V2__add_checkout_saga.sql`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/db/migration/V2__add_checkout_saga.sql`

Full application-repository-relative path: `services/order-service/src/main/resources/db/migration/V2__add_checkout_saga.sql`

Status: `NEW` — Adds checkout_sagas table owned by order-service with status constraints, reservation/payment IDs, failure reason/step, last_error, timestamps, optimistic version and status/updated index.

```sql
-- Checkout saga state is owned by order-service. Each row tracks the synchronous
-- orchestrator's progress and enough identifiers to resume/compensate safely.
CREATE TABLE checkout_sagas (
    order_id VARCHAR(64) PRIMARY KEY REFERENCES orders (id) ON DELETE CASCADE,
    status VARCHAR(32) NOT NULL,
    reservation_id VARCHAR(128),
    payment_id VARCHAR(128),
    failure_reason VARCHAR(128),
    failed_step VARCHAR(64),
    last_error VARCHAR(1000),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT ck_checkout_saga_status CHECK (
        status IN ('STARTED', 'INVENTORY_RESERVED', 'PAYMENT_AUTHORIZED', 'COMPLETED',
                   'COMPENSATING', 'COMPENSATED', 'FAILED')
    )
);

CREATE INDEX idx_checkout_sagas_status_updated ON checkout_sagas (status, updated_at);
```

### File 28.6: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaProperties.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaProperties.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaProperties.java`

Status: `NEW` — Typed `ecommerce.checkout.saga` properties with inline comments for security/operation/retry/circuit-breaker settings; feature switch for non-saga tests only.

```java
package com.example.ecommerce.order.saga;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.checkout.saga")
public class CheckoutSagaProperties {
    // Feature switch exists so persistence/security-only tests do not call downstream HTTP services.
    // Production default is true; never disable it in a deployed checkout path.
    private boolean enabled = true;
    private String inventoryBaseUrl = "http://127.0.0.1:8081";
    private String paymentBaseUrl = "http://127.0.0.1:8082";
    private String tokenUri = "http://127.0.0.1:18080/realms/ecommerce/protocol/openid-connect/token";
    private String inventoryClientId = "order-inventory-client";
    private String inventoryClientSecret = "local-inventory-secret";
    private String inventoryScope = "inventory.write";
    private String paymentClientId = "order-payment-client";
    private String paymentClientSecret = "local-payment-secret";
    private String paymentScope = "payments.write";
    // Synthetic local adapter token; production replaces with tokenized instrument reference from BFF.
    private String paymentMethodToken = "tok_saga_approved";
    private long connectTimeoutMs = 2000L;
    private long requestTimeoutMs = 5000L;
    // Bounded retries use stable idempotency keys so a retry cannot create a second reservation or charge.
    private int maxAttempts = 3;
    private long retryBackoffMs = 200L;
    // Simple per-downstream circuit breaker prevents hammering a failing service from every request.
    private int circuitFailureThreshold = 5;
    private long circuitOpenMs = 10000L;

    public boolean isEnabled() { return enabled; }
    public void setEnabled(boolean enabled) { this.enabled = enabled; }
    public String getInventoryBaseUrl() { return inventoryBaseUrl; }
    public void setInventoryBaseUrl(String inventoryBaseUrl) { this.inventoryBaseUrl = inventoryBaseUrl; }
    public String getPaymentBaseUrl() { return paymentBaseUrl; }
    public void setPaymentBaseUrl(String paymentBaseUrl) { this.paymentBaseUrl = paymentBaseUrl; }
    public String getTokenUri() { return tokenUri; }
    public void setTokenUri(String tokenUri) { this.tokenUri = tokenUri; }
    public String getInventoryClientId() { return inventoryClientId; }
    public void setInventoryClientId(String inventoryClientId) { this.inventoryClientId = inventoryClientId; }
    public String getInventoryClientSecret() { return inventoryClientSecret; }
    public void setInventoryClientSecret(String inventoryClientSecret) { this.inventoryClientSecret = inventoryClientSecret; }
    public String getInventoryScope() { return inventoryScope; }
    public void setInventoryScope(String inventoryScope) { this.inventoryScope = inventoryScope; }
    public String getPaymentClientId() { return paymentClientId; }
    public void setPaymentClientId(String paymentClientId) { this.paymentClientId = paymentClientId; }
    public String getPaymentClientSecret() { return paymentClientSecret; }
    public void setPaymentClientSecret(String paymentClientSecret) { this.paymentClientSecret = paymentClientSecret; }
    public String getPaymentScope() { return paymentScope; }
    public void setPaymentScope(String paymentScope) { this.paymentScope = paymentScope; }
    public String getPaymentMethodToken() { return paymentMethodToken; }
    public void setPaymentMethodToken(String paymentMethodToken) { this.paymentMethodToken = paymentMethodToken; }
    public long getConnectTimeoutMs() { return connectTimeoutMs; }
    public void setConnectTimeoutMs(long connectTimeoutMs) { this.connectTimeoutMs = connectTimeoutMs; }
    public long getRequestTimeoutMs() { return requestTimeoutMs; }
    public void setRequestTimeoutMs(long requestTimeoutMs) { this.requestTimeoutMs = requestTimeoutMs; }
    public int getMaxAttempts() { return maxAttempts; }
    public void setMaxAttempts(int maxAttempts) { this.maxAttempts = maxAttempts; }
    public long getRetryBackoffMs() { return retryBackoffMs; }
    public void setRetryBackoffMs(long retryBackoffMs) { this.retryBackoffMs = retryBackoffMs; }
    public int getCircuitFailureThreshold() { return circuitFailureThreshold; }
    public void setCircuitFailureThreshold(int circuitFailureThreshold) { this.circuitFailureThreshold = circuitFailureThreshold; }
    public long getCircuitOpenMs() { return circuitOpenMs; }
    public void setCircuitOpenMs(long circuitOpenMs) { this.circuitOpenMs = circuitOpenMs; }
}
```

### File 28.7: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaConfig.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaConfig.java`

Status: `NEW` — Enables `CheckoutSagaProperties` configuration binding.

```java
package com.example.ecommerce.order.saga;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties(CheckoutSagaProperties.class)
public class CheckoutSagaConfig {
}
```

### File 28.8: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStatus.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStatus.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStatus.java`

Status: `NEW` — Saga state enum: STARTED, INVENTORY_RESERVED, PAYMENT_AUTHORIZED, COMPLETED, COMPENSATING, COMPENSATED, FAILED with terminal-state helper.

```java
package com.example.ecommerce.order.saga;

public enum CheckoutSagaStatus {
    STARTED,
    INVENTORY_RESERVED,
    PAYMENT_AUTHORIZED,
    COMPLETED,
    COMPENSATING,
    COMPENSATED,
    FAILED;

    public boolean isTerminal() {
        return this == COMPLETED || this == COMPENSATED || this == FAILED;
    }
}
```

### File 28.9: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSaga.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSaga.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSaga.java`

Status: `NEW` — Immutable saga projection record persisted/reloaded by repository.

```java
package com.example.ecommerce.order.saga;

import java.time.Instant;

public record CheckoutSaga(
        String orderId,
        CheckoutSagaStatus status,
        String reservationId,
        String paymentId,
        String failureReason,
        String failedStep,
        String lastError,
        Instant createdAt,
        Instant updatedAt,
        long version) {
}
```

### File 28.10: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutConflictException.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutConflictException.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutConflictException.java`

Status: `NEW` — Saga/checkout business failure carrying reasonCode + failedStep, mapped to HTTP 409 CHECKOUT_FAILED ProblemDetail.

```java
package com.example.ecommerce.order.saga;

public class CheckoutConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    private final String reasonCode;
    private final String failedStep;

    public CheckoutConflictException(String reasonCode, String failedStep, String message) {
        super(message);
        this.reasonCode = reasonCode;
        this.failedStep = failedStep;
    }

    public CheckoutConflictException(String reasonCode, String failedStep, String message, Throwable cause) {
        super(message, cause);
        this.reasonCode = reasonCode;
        this.failedStep = failedStep;
    }

    public String reasonCode() {
        return reasonCode;
    }

    public String failedStep() {
        return failedStep;
    }
}
```

### File 28.11: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutDependencyException.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutDependencyException.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutDependencyException.java`

Status: `NEW` — Downstream/network/auth/validation failure carrying step, reasonCode and retryable flag for bounded retry/circuit breaker.

```java
package com.example.ecommerce.order.saga;

public class CheckoutDependencyException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    private final String step;
    private final String reasonCode;
    private final boolean retryable;

    public CheckoutDependencyException(String step, String reasonCode, String message, boolean retryable) {
        super(message);
        this.step = step;
        this.reasonCode = reasonCode;
        this.retryable = retryable;
    }

    public CheckoutDependencyException(
            String step, String reasonCode, String message, boolean retryable, Throwable cause) {
        super(message, cause);
        this.step = step;
        this.reasonCode = reasonCode;
        this.retryable = retryable;
    }

    public String step() {
        return step;
    }

    public String reasonCode() {
        return reasonCode;
    }

    public boolean retryable() {
        return retryable;
    }
}
```

### File 28.12: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaRepository.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaRepository.java`

Status: `NEW` — JdbcTemplate saga persistence with insert-if-absent idempotency, load, optimistic update and error truncation boundary.

```java
package com.example.ecommerce.order.saga;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Optional;

@Repository
public class CheckoutSagaRepository {
    private static final String COLUMNS = """
            order_id, status, reservation_id, payment_id, failure_reason, failed_step, last_error,
            created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public CheckoutSagaRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public void insertIfAbsent(String orderId, Instant now) {
        OffsetDateTime timestamp = toOffsetDateTime(now);
        // ON CONFLICT makes idempotent POST /v1/orders replay safe without creating a second saga.
        jdbcTemplate.update("""
                        INSERT INTO checkout_sagas (
                            order_id, status, created_at, updated_at, version
                        ) VALUES (?, 'STARTED', ?, ?, 0)
                        ON CONFLICT (order_id) DO NOTHING
                        """,
                orderId, timestamp, timestamp);
    }

    public Optional<CheckoutSaga> find(String orderId) {
        List<CheckoutSaga> rows = jdbcTemplate.query(
                "SELECT " + COLUMNS + " FROM checkout_sagas WHERE order_id = ?",
                (rs, rowNum) -> map(rs), orderId);
        return rows.stream().findFirst();
    }

    public void update(CheckoutSaga saga, long expectedVersion) {
        int updated = jdbcTemplate.update("""
                        UPDATE checkout_sagas
                        SET status = ?, reservation_id = ?, payment_id = ?, failure_reason = ?,
                            failed_step = ?, last_error = ?, updated_at = ?, version = ?
                        WHERE order_id = ? AND version = ?
                        """,
                saga.status().name(), saga.reservationId(), saga.paymentId(), saga.failureReason(),
                saga.failedStep(), saga.lastError(), toOffsetDateTime(saga.updatedAt()), saga.version(),
                saga.orderId(), expectedVersion);
        if (updated != 1) {
            throw new IllegalStateException("Concurrent modification detected for checkout saga "
                    + saga.orderId());
        }
    }

    private static CheckoutSaga map(ResultSet rs) throws SQLException {
        return new CheckoutSaga(
                rs.getString("order_id"),
                CheckoutSagaStatus.valueOf(rs.getString("status")),
                rs.getString("reservation_id"),
                rs.getString("payment_id"),
                rs.getString("failure_reason"),
                rs.getString("failed_step"),
                rs.getString("last_error"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
```

### File 28.13: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/SimpleCircuitBreaker.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/SimpleCircuitBreaker.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/SimpleCircuitBreaker.java`

Status: `NEW` — Per-downstream in-memory failure threshold/open-duration circuit breaker with synchronized state updates.

```java
package com.example.ecommerce.order.saga;

import org.springframework.stereotype.Component;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Component
public class SimpleCircuitBreaker {
    private final CheckoutSagaProperties properties;
    private final Map<String, State> states = new ConcurrentHashMap<>();

    public SimpleCircuitBreaker(CheckoutSagaProperties properties) {
        this.properties = properties;
    }

    public void beforeCall(String downstream) {
        State state = states.computeIfAbsent(downstream, ignored -> new State());
        synchronized (state) {
            if (state.openUntilMillis > System.currentTimeMillis()) {
                throw new CheckoutDependencyException(downstream, "CIRCUIT_OPEN",
                        "Circuit breaker is open for " + downstream, true);
            }
        }
    }

    public void onSuccess(String downstream) {
        State state = states.computeIfAbsent(downstream, ignored -> new State());
        synchronized (state) {
            state.failures = 0;
            state.openUntilMillis = 0L;
        }
    }

    public void onFailure(String downstream) {
        State state = states.computeIfAbsent(downstream, ignored -> new State());
        synchronized (state) {
            state.failures++;
            if (state.failures >= properties.getCircuitFailureThreshold()) {
                state.openUntilMillis = System.currentTimeMillis() + properties.getCircuitOpenMs();
                state.failures = 0;
            }
        }
    }

    private static final class State {
        private int failures;
        private long openUntilMillis;
    }
}
```

### File 28.14: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/OAuth2ClientCredentialsProvider.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/OAuth2ClientCredentialsProvider.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/OAuth2ClientCredentialsProvider.java`

Status: `NEW` — Real OAuth2 client-credentials token fetch via HTTP Basic/form using Java HttpClient, caches token with expiry safety margin, maps token errors to retryable/non-retryable dependency exceptions without logging secrets.

```java
package com.example.ecommerce.order.saga;

import org.springframework.stereotype.Component;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.Base64;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Component
public class OAuth2ClientCredentialsProvider {
    private final CheckoutSagaProperties properties;
    private final ObjectMapper objectMapper;
    private final HttpClient httpClient;
    private final Map<String, CachedToken> tokens = new ConcurrentHashMap<>();

    public OAuth2ClientCredentialsProvider(CheckoutSagaProperties properties, ObjectMapper objectMapper) {
        this.properties = properties;
        this.objectMapper = objectMapper;
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofMillis(properties.getConnectTimeoutMs()))
                .build();
    }

    public String token(String downstream, String clientId, String clientSecret, String scope) {
        String cacheKey = clientId + "|" + scope;
        long now = System.currentTimeMillis();
        CachedToken cached = tokens.get(cacheKey);
        if (cached != null && cached.expiresAtMillis() > now + 10_000L) {
            return cached.value();
        }
        synchronized (tokens) {
            cached = tokens.get(cacheKey);
            if (cached != null && cached.expiresAtMillis() > System.currentTimeMillis() + 10_000L) {
                return cached.value();
            }
            CachedToken fetched = fetchToken(downstream, clientId, clientSecret, scope);
            tokens.put(cacheKey, fetched);
            return fetched.value();
        }
    }

    private CachedToken fetchToken(String downstream, String clientId, String clientSecret, String scope) {
        String basic = Base64.getEncoder().encodeToString(
                (clientId + ":" + clientSecret).getBytes(StandardCharsets.UTF_8));
        String form = "grant_type=client_credentials&scope="
                + URLEncoder.encode(scope, StandardCharsets.UTF_8);
        HttpRequest request = HttpRequest.newBuilder(URI.create(properties.getTokenUri()))
                .timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))
                .header("Authorization", "Basic " + basic)
                .header("Content-Type", "application/x-www-form-urlencoded")
                .header("Accept", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                boolean retryable = response.statusCode() >= 500 || response.statusCode() == 429;
                throw new CheckoutDependencyException(downstream, "TOKEN_ERROR",
                        "Token endpoint returned HTTP " + response.statusCode(), retryable);
            }
            JsonNode body = objectMapper.readTree(response.body());
            String accessToken = body.path("access_token").asString("");
            if (accessToken.isBlank()) {
                throw new CheckoutDependencyException(downstream, "TOKEN_ERROR",
                        "Token endpoint response did not include access_token", true);
            }
            long expiresIn = body.path("expires_in").asLong(60L);
            return new CachedToken(accessToken, System.currentTimeMillis() + expiresIn * 1000L);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new CheckoutDependencyException(downstream, "TOKEN_ERROR",
                    "Interrupted while requesting service token", true, ex);
        } catch (java.io.IOException ex) {
            throw new CheckoutDependencyException(downstream, "TOKEN_UNAVAILABLE",
                    "Token endpoint request failed: " + ex.getClass().getSimpleName(), true, ex);
        }
    }

    private record CachedToken(String value, long expiresAtMillis) {
    }
}
```

### File 28.15: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/InventoryPaymentClient.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/InventoryPaymentClient.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/InventoryPaymentClient.java`

Status: `NEW` — Real HTTP client for inventory reserve/commit/release and payment authorize/refund with stable idempotency keys `saga:<orderId>:<operation>`, correlation id propagation, bearer token, JSON parsing, bounded retries/backoff and circuit breaker; allow-listed provider `synthetic` and no card data.

```java
package com.example.ecommerce.order.saga;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import org.springframework.stereotype.Component;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Component
public class InventoryPaymentClient {
    private final CheckoutSagaProperties properties;
    private final ObjectMapper objectMapper;
    private final OAuth2ClientCredentialsProvider tokenProvider;
    private final SimpleCircuitBreaker circuitBreaker;
    private final HttpClient httpClient;

    public InventoryPaymentClient(
            CheckoutSagaProperties properties,
            ObjectMapper objectMapper,
            OAuth2ClientCredentialsProvider tokenProvider,
            SimpleCircuitBreaker circuitBreaker) {
        this.properties = properties;
        this.objectMapper = objectMapper;
        this.tokenProvider = tokenProvider;
        this.circuitBreaker = circuitBreaker;
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofMillis(properties.getConnectTimeoutMs()))
                .build();
    }

    public Reservation reserveInventory(Order order) {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("orderId", order.id());
        List<Map<String, Object>> lines = new ArrayList<>();
        for (OrderLine line : order.lines()) {
            lines.add(Map.of("sku", line.sku(), "quantity", line.quantity()));
        }
        body.put("lines", lines);
        JsonNode response = withRetry("inventory", () -> sendJson(
                "inventory", "POST", properties.getInventoryBaseUrl(),
                "/v1/inventory/reservations", order, "reserve", body));
        String reservationId = response.path("reservationId").asString("");
        String status = response.path("status").asString("");
        if (reservationId.isBlank() || !"HELD".equals(status)) {
            throw new CheckoutDependencyException("INVENTORY", "INVALID_RESPONSE",
                    "Inventory reservation response missing HELD reservation", false);
        }
        return new Reservation(reservationId, status);
    }

    public void commitReservation(String reservationId, String orderId, String correlationId) {
        JsonNode response = withRetry("inventory", () -> sendJson(
                "inventory", "POST", properties.getInventoryBaseUrl(),
                "/v1/inventory/reservations/" + reservationId + "/commit",
                orderId, correlationId, "commit", null));
        String status = response.path("status").asString("");
        if (!"COMMITTED".equals(status)) {
            throw new CheckoutDependencyException("INVENTORY", "COMMIT_FAILED",
                    "Inventory reservation did not reach COMMITTED", false);
        }
    }

    public void releaseReservation(String reservationId, String orderId, String correlationId, String reason) {
        String encodedReason = URLEncoder.encode(reason, StandardCharsets.UTF_8);
        withRetry("inventory", () -> sendJson(
                "inventory", "DELETE", properties.getInventoryBaseUrl(),
                "/v1/inventory/reservations/" + reservationId + "?reason=" + encodedReason,
                orderId, correlationId, "release", null));
    }

    public Payment authorizePayment(Order order) {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("orderId", order.id());
        body.put("amountMinor", order.totalAmountMinor());
        body.put("currency", order.currency());
        body.put("provider", "synthetic");
        body.put("paymentMethodToken", properties.getPaymentMethodToken());
        body.put("capture", true);
        JsonNode response = withRetry("payment", () -> sendJson(
                "payment", "POST", properties.getPaymentBaseUrl(),
                "/v1/payments/authorize", order, "payment", body));
        String paymentId = response.path("paymentId").asString("");
        String status = response.path("status").asString("");
        String failureReason = response.path("failureReason").isNull()
                ? "" : response.path("failureReason").asString("");
        if (paymentId.isBlank() || status.isBlank()) {
            throw new CheckoutDependencyException("PAYMENT", "INVALID_RESPONSE",
                    "Payment response missing paymentId/status", false);
        }
        return new Payment(paymentId, status, failureReason);
    }

    public void refundPayment(String paymentId, Order order, String reason) {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("amountMinor", order.totalAmountMinor());
        body.put("reason", reason);
        withRetry("payment", () -> sendJson(
                "payment", "POST", properties.getPaymentBaseUrl(),
                "/v1/payments/" + paymentId + "/refund",
                order, "refund", body));
    }

    private JsonNode withRetry(String downstream, DownstreamCall call) {
        int attempts = Math.max(1, properties.getMaxAttempts());
        CheckoutDependencyException last = null;
        for (int attempt = 1; attempt <= attempts; attempt++) {
            circuitBreaker.beforeCall(downstream);
            try {
                JsonNode result = call.execute();
                circuitBreaker.onSuccess(downstream);
                return result;
            } catch (CheckoutDependencyException ex) {
                circuitBreaker.onFailure(downstream);
                last = ex;
                if (!ex.retryable() || attempt == attempts) {
                    throw ex;
                }
                sleepBackoff(attempt, ex);
            }
        }
        throw last == null
                ? new CheckoutDependencyException(downstream, "UNKNOWN", "Downstream call failed", true)
                : last;
    }

    private void sleepBackoff(int attempt, CheckoutDependencyException cause) {
        try {
            Thread.sleep(properties.getRetryBackoffMs() * attempt);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new CheckoutDependencyException(cause.step(), cause.reasonCode(),
                    "Interrupted during retry backoff", true, ex);
        }
    }

    private JsonNode sendJson(
            String downstream,
            String method,
            String baseUrl,
            String path,
            Order order,
            String operation,
            Object body) {
        return sendJson(downstream, method, baseUrl, path, order.id(), order.correlationId(),
                operation, body);
    }

    private JsonNode sendJson(
            String downstream,
            String method,
            String baseUrl,
            String path,
            String orderId,
            String correlationId,
            String operation,
            Object body) {
        String clientId = "inventory".equals(downstream)
                ? properties.getInventoryClientId() : properties.getPaymentClientId();
        String clientSecret = "inventory".equals(downstream)
                ? properties.getInventoryClientSecret() : properties.getPaymentClientSecret();
        String scope = "inventory".equals(downstream)
                ? properties.getInventoryScope() : properties.getPaymentScope();
        String token = tokenProvider.token(downstream, clientId, clientSecret, scope);
        String idempotencyKey = "saga:" + orderId + ":" + operation;
        HttpRequest.Builder builder = HttpRequest.newBuilder(URI.create(baseUrl + path))
                .timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))
                .header("Authorization", "Bearer " + token)
                .header("Accept", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId);
        String payload;
        try {
            payload = body == null ? null : objectMapper.writeValueAsString(body);
        } catch (RuntimeException ex) {
            throw new CheckoutDependencyException(downstream, "SERIALIZATION_ERROR",
                    "Failed to serialize downstream request", false, ex);
        }
        if (payload != null) {
            builder.header("Content-Type", "application/json");
        }
        switch (method) {
            case "POST" -> builder.POST(HttpRequest.BodyPublishers.ofString(payload == null ? "" : payload));
            case "DELETE" -> builder.DELETE();
            default -> throw new IllegalArgumentException("Unsupported downstream method " + method);
        }
        HttpResponse<String> response;
        try {
            response = httpClient.send(builder.build(), HttpResponse.BodyHandlers.ofString());
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new CheckoutDependencyException(downstream, "NETWORK_ERROR",
                    "Interrupted calling downstream " + downstream, true, ex);
        } catch (IOException ex) {
            throw new CheckoutDependencyException(downstream, "NETWORK_ERROR",
                    "Network error calling downstream " + downstream + ": "
                            + ex.getClass().getSimpleName(), true, ex);
        }
        int status = response.statusCode();
        if (status >= 200 && status < 300) {
            try {
                return response.body() == null || response.body().isBlank()
                        ? objectMapper.readTree("{}") : objectMapper.readTree(response.body());
            } catch (RuntimeException ex) {
                throw new CheckoutDependencyException(downstream, "INVALID_RESPONSE",
                        "Downstream " + downstream + " returned invalid JSON", false, ex);
            }
        }
        boolean retryable = status >= 500 || status == 408 || status == 429;
        String code = extractProblemCode(response.body(), "DOWNSTREAM_" + status);
        throw new CheckoutDependencyException(downstream, code,
                "Downstream " + downstream + " returned HTTP " + status + " code " + code, retryable);
    }

    private String extractProblemCode(String body, String fallback) {
        if (body == null || body.isBlank()) {
            return fallback;
        }
        try {
            JsonNode node = objectMapper.readTree(body);
            String code = node.path("code").asString("");
            return code.isBlank() ? fallback : code;
        } catch (RuntimeException ex) {
            return fallback;
        }
    }

    @FunctionalInterface
    private interface DownstreamCall {
        JsonNode execute();
    }

    public record Reservation(String reservationId, String status) {
    }

    public record Payment(String paymentId, String status, String failureReason) {
    }
}
```

### File 28.16: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java`

Status: `NEW` — Transactional state transitions and atomic order+outbox+saga updates for complete confirmation, failure, compensation and idempotent status changes.

```java
package com.example.ecommerce.order.saga;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.outbox.OrderEventFactory;
import com.example.ecommerce.order.outbox.OutboxEvent;
import com.example.ecommerce.order.repository.OrderRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Clock;
import java.time.Instant;

@Service
public class CheckoutSagaStateService {
    private final CheckoutSagaRepository sagaRepository;
    private final OrderRepository orderRepository;
    private final OrderEventFactory eventFactory;
    private final Clock clock;

    public CheckoutSagaStateService(
            CheckoutSagaRepository sagaRepository,
            OrderRepository orderRepository,
            OrderEventFactory eventFactory,
            Clock clock) {
        this.sagaRepository = sagaRepository;
        this.orderRepository = orderRepository;
        this.eventFactory = eventFactory;
        this.clock = clock;
    }

    @Transactional
    public CheckoutSaga begin(String orderId) {
        sagaRepository.insertIfAbsent(orderId, clock.instant());
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga was not created for " + orderId));
    }

    @Transactional(readOnly = true)
    public CheckoutSaga get(String orderId) {
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga not found for " + orderId));
    }

    @Transactional
    public CheckoutSaga markInventoryReserved(String orderId, String reservationId) {
        CheckoutSaga saga = require(orderId);
        if (saga.reservationId() != null && saga.reservationId().equals(reservationId)
                && saga.status() != CheckoutSagaStatus.STARTED) {
            return saga;
        }
        return save(saga, CheckoutSagaStatus.INVENTORY_RESERVED, reservationId, saga.paymentId(),
                null, null, null);
    }

    @Transactional
    public CheckoutSaga markPaymentAuthorized(String orderId, String paymentId) {
        CheckoutSaga saga = require(orderId);
        if (paymentId.equals(saga.paymentId())
                && (saga.status() == CheckoutSagaStatus.PAYMENT_AUTHORIZED
                    || saga.status() == CheckoutSagaStatus.COMPLETED)) {
            return saga;
        }
        return save(saga, CheckoutSagaStatus.PAYMENT_AUTHORIZED, saga.reservationId(), paymentId,
                null, null, null);
    }

    @Transactional
    public Order completeConfirmed(String orderId, String paymentId) {
        CheckoutSaga saga = require(orderId);
        Instant now = clock.instant();
        Order current = orderRepository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new IllegalStateException("Order not found during saga completion " + orderId));
        Order result = current;
        if (current.status() == OrderStatus.PENDING_PAYMENT) {
            Order confirmed = new Order(
                    current.id(), current.customerRef(), OrderStatus.CONFIRMED,
                    current.totalAmountMinor(), current.currency(), current.idempotencyKey(),
                    current.requestHash(), current.correlationId(), current.cancelIdempotencyKey(),
                    current.createdAt(), now, current.version() + 1, current.lines());
            OutboxEvent event = eventFactory.orderConfirmed(confirmed, paymentId);
            orderRepository.updateConfirmation(confirmed, event);
            result = confirmed;
        } else if (current.status() != OrderStatus.CONFIRMED) {
            throw new CheckoutConflictException("ORDER_STATE_CONFLICT", "CONFIRM",
                    "Order " + orderId + " cannot be confirmed from state " + current.status());
        }
        if (saga.status() != CheckoutSagaStatus.COMPLETED) {
            save(saga, CheckoutSagaStatus.COMPLETED, saga.reservationId(), paymentId,
                    null, null, null);
        }
        return result;
    }

    @Transactional
    public Order failCompensated(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.COMPENSATED, reasonCode, failedStep, error);
    }

    @Transactional
    public Order failCompensating(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.COMPENSATING, reasonCode, failedStep, error);
    }

    @Transactional
    public Order failWithoutReservation(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.FAILED, reasonCode, failedStep, error);
    }

    private Order failInternal(
            String orderId, CheckoutSagaStatus targetSagaStatus,
            String reasonCode, String failedStep, String error) {
        CheckoutSaga saga = require(orderId);
        Instant now = clock.instant();
        Order current = orderRepository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new IllegalStateException("Order not found during saga failure " + orderId));
        Order result = current;
        if (current.status() == OrderStatus.PENDING_PAYMENT) {
            Order failed = new Order(
                    current.id(), current.customerRef(), OrderStatus.FAILED,
                    current.totalAmountMinor(), current.currency(), current.idempotencyKey(),
                    current.requestHash(), current.correlationId(), current.cancelIdempotencyKey(),
                    current.createdAt(), now, current.version() + 1, current.lines());
            OutboxEvent event = eventFactory.orderFailed(failed, reasonCode, failedStep);
            orderRepository.updateFailure(failed, event);
            result = failed;
        } else if (current.status() != OrderStatus.FAILED && current.status() != OrderStatus.CANCELLED) {
            throw new CheckoutConflictException("ORDER_STATE_CONFLICT", failedStep,
                    "Order " + orderId + " cannot be failed from state " + current.status());
        }
        save(saga, targetSagaStatus, saga.reservationId(), saga.paymentId(),
                reasonCode, failedStep, truncate(error));
        return result;
    }

    private CheckoutSaga require(String orderId) {
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga not found for " + orderId));
    }

    private CheckoutSaga save(
            CheckoutSaga saga,
            CheckoutSagaStatus status,
            String reservationId,
            String paymentId,
            String failureReason,
            String failedStep,
            String lastError) {
        CheckoutSaga updated = new CheckoutSaga(
                saga.orderId(), status, reservationId, paymentId, failureReason, failedStep,
                lastError, saga.createdAt(), clock.instant(), saga.version() + 1);
        sagaRepository.update(updated, saga.version());
        return updated;
    }

    private static String truncate(String value) {
        if (value == null) {
            return null;
        }
        return value.length() <= 1000 ? value : value.substring(0, 1000);
    }
}
```

### File 28.17: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaOrchestrator.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaOrchestrator.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaOrchestrator.java`

Status: `NEW` — Synchronous checkout saga coordinator: begin -> reserve -> authorize/capture -> commit reservation -> confirm order; compensation release/refund on decline/payment dependency/commit failure; terminal replay behavior and COMPENSATING fallback for recovery endpoint slice 29.

```java
package com.example.ecommerce.order.saga;

import com.example.ecommerce.order.domain.Order;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

@Service
public class CheckoutSagaOrchestrator {
    private static final Logger log = LoggerFactory.getLogger(CheckoutSagaOrchestrator.class);

    private final CheckoutSagaProperties properties;
    private final CheckoutSagaStateService state;
    private final InventoryPaymentClient client;

    public CheckoutSagaOrchestrator(
            CheckoutSagaProperties properties,
            CheckoutSagaStateService state,
            InventoryPaymentClient client) {
        this.properties = properties;
        this.state = state;
        this.client = client;
    }

    public Order orchestrateIfEnabled(Order order) {
        if (!properties.isEnabled()) {
            return order;
        }
        return orchestrate(order);
    }

    public Order orchestrate(Order order) {
        // Saga state is persisted before any remote call so a crash always leaves a recoverable record.
        CheckoutSaga saga = state.begin(order.id());
        if (saga.status() == CheckoutSagaStatus.COMPLETED) {
            return order;
        }
        if (saga.status() == CheckoutSagaStatus.COMPENSATED || saga.status() == CheckoutSagaStatus.FAILED) {
            throw new CheckoutConflictException(
                    saga.failureReason() == null ? "CHECKOUT_FAILED" : saga.failureReason(),
                    saga.failedStep() == null ? "CHECKOUT" : saga.failedStep(),
                    "Checkout already failed for order " + order.id() + " with reason " + saga.failureReason());
        }
        if (saga.status() == CheckoutSagaStatus.COMPENSATING) {
            boolean cleaned = cleanup(order, saga.reservationId(), saga.paymentId());
            if (cleaned) {
                state.failCompensated(order.id(),
                        saga.failureReason() == null ? "CHECKOUT_FAILED" : saga.failureReason(),
                        saga.failedStep() == null ? "RECOVERY" : saga.failedStep(), saga.lastError());
            }
            throw new CheckoutConflictException(
                    saga.failureReason() == null ? "CHECKOUT_FAILED" : saga.failureReason(),
                    saga.failedStep() == null ? "RECOVERY" : saga.failedStep(),
                    "Checkout compensation requires recovery for order " + order.id());
        }

        String reservationId = saga.reservationId();
        if (reservationId == null) {
            try {
                InventoryPaymentClient.Reservation reservation = client.reserveInventory(order);
                reservationId = reservation.reservationId();
                saga = state.markInventoryReserved(order.id(), reservationId);
            } catch (CheckoutDependencyException ex) {
                log.warn("Checkout inventory reservation failed order={} reason={}", order.id(), ex.reasonCode());
                state.failWithoutReservation(order.id(), ex.reasonCode(), "INVENTORY", ex.getMessage());
                throw new CheckoutConflictException(ex.reasonCode(), "INVENTORY",
                        "Checkout failed at INVENTORY (" + ex.reasonCode() + ")", ex);
            }
        }

        String paymentId = saga.paymentId();
        if (paymentId == null) {
            try {
                InventoryPaymentClient.Payment payment = client.authorizePayment(order);
                if (!"CAPTURED".equals(payment.status()) && !"AUTHORIZED".equals(payment.status())) {
                    String reason = payment.failureReason().isBlank()
                            ? "PAYMENT_FAILED" : payment.failureReason();
                    // A declined payment has no captured funds to refund; only release the held stock.
                    compensateAndThrow(order, reason, "PAYMENT", reservationId, null,
                            "Payment status " + payment.status());
                }
                paymentId = payment.paymentId();
                saga = state.markPaymentAuthorized(order.id(), paymentId);
            } catch (CheckoutDependencyException ex) {
                log.warn("Checkout payment call failed order={} reason={}", order.id(), ex.reasonCode());
                compensateAndThrow(order, ex.reasonCode(), "PAYMENT", reservationId, null, ex.getMessage());
            }
        }

        try {
            client.commitReservation(reservationId, order.id(), order.correlationId());
        } catch (CheckoutDependencyException ex) {
            log.warn("Checkout inventory commit failed order={} reason={}", order.id(), ex.reasonCode());
            compensateAndThrow(order, ex.reasonCode(), "INVENTORY_COMMIT",
                    reservationId, paymentId, ex.getMessage());
        }

        Order confirmed = state.completeConfirmed(order.id(), paymentId);
        log.info("Checkout saga completed order={} reservation={} payment={}",
                order.id(), reservationId, paymentId);
        return confirmed;
    }

    private void compensateAndThrow(
            Order order,
            String reasonCode,
            String failedStep,
            String reservationId,
            String paymentToRefund,
            String error) {
        boolean cleaned = true;
        String cleanupError = null;
        if (paymentToRefund != null) {
            try {
                client.refundPayment(paymentToRefund, order, "SAGA_COMPENSATION");
            } catch (RuntimeException ex) {
                cleaned = false;
                cleanupError = "refund failed: " + ex.getMessage();
            }
        }
        if (reservationId != null) {
            try {
                client.releaseReservation(reservationId, order.id(), order.correlationId(), "SAGA_COMPENSATION");
            } catch (RuntimeException ex) {
                cleaned = false;
                cleanupError = (cleanupError == null ? "" : cleanupError + "; ")
                        + "release failed: " + ex.getMessage();
            }
        }
        String recordedError = cleanupError == null ? error : cleanupError;
        if (cleaned) {
            state.failCompensated(order.id(), reasonCode, failedStep, recordedError);
        } else {
            // Keep COMPENSATING for the controlled recovery/compensation endpoint in the next slice.
            state.failCompensating(order.id(), reasonCode, failedStep, recordedError);
        }
        throw new CheckoutConflictException(reasonCode, failedStep,
                "Checkout failed at " + failedStep + " (" + reasonCode + ")");
    }

    private boolean cleanup(Order order, String reservationId, String paymentId) {
        boolean cleaned = true;
        if (paymentId != null) {
            try {
                client.refundPayment(paymentId, order, "SAGA_COMPENSATION");
            } catch (RuntimeException ex) {
                cleaned = false;
            }
        }
        if (reservationId != null) {
            try {
                client.releaseReservation(reservationId, order.id(), order.correlationId(), "SAGA_COMPENSATION");
            } catch (RuntimeException ex) {
                cleaned = false;
            }
        }
        return cleaned;
    }
}
```

### File 28.18: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java`

Status: `UPDATED` — Calls CheckoutSagaOrchestrator.orchestrateIfEnabled after order persistence; returns confirmed/failed-saga result; existing GET/cancel unchanged.

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.saga.CheckoutSagaOrchestrator;
import com.example.ecommerce.order.security.OrderActor;
import com.example.ecommerce.order.service.OrderService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/orders")
public class OrderController {
    private final OrderService orderService;
    private final CheckoutSagaOrchestrator checkoutSagaOrchestrator;

    public OrderController(OrderService orderService, CheckoutSagaOrchestrator checkoutSagaOrchestrator) {
        this.orderService = orderService;
        this.checkoutSagaOrchestrator = checkoutSagaOrchestrator;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public OrderResponse createOrder(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CreateOrderRequest request,
            JwtAuthenticationToken authentication) {
        Order order = orderService.createOrder(request, idempotencyKey, OrderActor.from(authentication));
        Order result = checkoutSagaOrchestrator.orchestrateIfEnabled(order);
        return OrderResponse.from(result);
    }

    @GetMapping("/{orderId}")
    public OrderResponse getOrder(
            @PathVariable("orderId") String orderId,
            JwtAuthenticationToken authentication) {
        return OrderResponse.from(orderService.getOrder(orderId, OrderActor.from(authentication)));
    }

    @PostMapping("/{orderId}/cancel")
    public OrderResponse cancelOrder(
            @PathVariable("orderId") String orderId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CancelOrderRequest request,
            JwtAuthenticationToken authentication) {
        Order order = orderService.cancelOrder(orderId, idempotencyKey, request, OrderActor.from(authentication));
        return OrderResponse.from(order);
    }
}
```

### File 28.19: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java`

Status: `UPDATED` — Maps CheckoutConflictException to RFC 9457 409 with code CHECKOUT_FAILED plus reasonCode and failedStep properties; existing handlers unchanged.

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.IdempotencyConflictException;
import com.example.ecommerce.order.domain.OrderAccessDeniedException;
import com.example.ecommerce.order.domain.OrderNotFoundException;
import com.example.ecommerce.order.domain.OrderStateConflictException;
import com.example.ecommerce.order.saga.CheckoutConflictException;
import com.example.ecommerce.order.web.CorrelationIdFilter;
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
    @ExceptionHandler(OrderNotFoundException.class)
    ProblemDetail handleNotFound(OrderNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Order not found", "ORDER_NOT_FOUND", ex.getMessage(), request);
    }

    @ExceptionHandler(OrderAccessDeniedException.class)
    ProblemDetail handleAccessDenied(OrderAccessDeniedException ex, HttpServletRequest request) {
        return problem(HttpStatus.FORBIDDEN, "Forbidden", "FORBIDDEN", ex.getMessage(), request);
    }

    @ExceptionHandler(IdempotencyConflictException.class)
    ProblemDetail handleIdempotencyConflict(IdempotencyConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Idempotency conflict", "IDEMPOTENCY_KEY_REUSED",
                ex.getMessage(), request);
    }

    @ExceptionHandler(OrderStateConflictException.class)
    ProblemDetail handleStateConflict(OrderStateConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Order state conflict", "ORDER_STATE_CONFLICT",
                ex.getMessage(), request);
    }

    @ExceptionHandler(CheckoutConflictException.class)
    ProblemDetail handleCheckoutConflict(CheckoutConflictException ex, HttpServletRequest request) {
        ProblemDetail detail = problem(HttpStatus.CONFLICT, "Checkout failed", "CHECKOUT_FAILED",
                ex.getMessage(), request);
        detail.setProperty("reasonCode", ex.reasonCode());
        detail.setProperty("failedStep", ex.failedStep());
        return detail;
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
```

### File 28.20: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/outbox/OrderEventFactory.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/outbox/OrderEventFactory.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/outbox/OrderEventFactory.java`

Status: `UPDATED` — Adds orders.order.confirmed.v1 and orders.order.failed.v1 outbox events matching frozen JSON contracts from reference 19.

```java
package com.example.ecommerce.order.outbox;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Component
public class OrderEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public OrderEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public OutboxEvent orderPlaced(Order order) {
        Map<String, Object> payload = basePayload(order);
        payload.put("placedAt", order.createdAt().toString());
        return build(order, "orders.order.placed.v1", "ecom.orders.v1-orders.order.placed.v1-value", payload);
    }

    public OutboxEvent orderCancelled(Order order, String reason) {
        Map<String, Object> payload = basePayload(order);
        payload.put("reason", reason);
        payload.put("cancelledAt", order.updatedAt().toString());
        return build(order, "orders.order.cancelled.v1", "ecom.orders.v1-orders.order.cancelled.v1-value", payload);
    }

    public OutboxEvent orderConfirmed(Order order, String paymentId) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("orderId", order.id());
        payload.put("paymentId", paymentId);
        payload.put("customerRef", order.customerRef());
        payload.put("status", order.status().name());
        payload.put("confirmedAt", order.updatedAt().toString());
        return build(order, "orders.order.confirmed.v1",
                "ecom.orders.v1-orders.order.confirmed.v1-value", payload);
    }

    public OutboxEvent orderFailed(Order order, String reasonCode, String failedStep) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("orderId", order.id());
        payload.put("customerRef", order.customerRef());
        payload.put("status", order.status().name());
        payload.put("reasonCode", reasonCode);
        payload.put("failedStep", failedStep);
        payload.put("failedAt", order.updatedAt().toString());
        return build(order, "orders.order.failed.v1",
                "ecom.orders.v1-orders.order.failed.v1-value", payload);
    }

    private Map<String, Object> basePayload(Order order) {
        List<Map<String, Object>> lines = new ArrayList<>();
        for (OrderLine line : order.lines()) {
            Map<String, Object> lineMap = new LinkedHashMap<>();
            lineMap.put("sku", line.sku());
            lineMap.put("quantity", line.quantity());
            lineMap.put("unitPriceMinor", line.unitPriceMinor());
            lineMap.put("lineTotalMinor", line.lineTotalMinor());
            lines.add(lineMap);
        }
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("orderId", order.id());
        payload.put("customerRef", order.customerRef());
        payload.put("status", order.status().name());
        payload.put("lines", lines);
        payload.put("total", Map.of("amountMinor", order.totalAmountMinor(), "currency", order.currency()));
        payload.put("currency", order.currency());
        return payload;
    }

    private OutboxEvent build(Order order, String eventType, String schemaSubject, Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "order-service");
        envelope.put("aggregateType", "Order");
        envelope.put("aggregateId", order.id());
        envelope.put("correlationId", order.correlationId());
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", order.correlationId());
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, order.id(), payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize outbox event", ex);
        }
    }
}
```

### File 28.21: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java`

Status: `UPDATED` — Adds updateConfirmation and updateFailure methods for atomic order state + outbox event writes.

```java
package com.example.ecommerce.order.repository;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.outbox.OutboxEvent;

import java.util.Optional;

public interface OrderRepository {
    Optional<Order> findById(String orderId);

    Optional<Order> findByIdForUpdate(String orderId);

    Optional<Order> findByCustomerRefAndIdempotencyKey(String customerRef, String idempotencyKey);

    void insert(Order order, OutboxEvent event);

    void updateCancellation(Order order, OutboxEvent event);

    void updateConfirmation(Order order, OutboxEvent event);

    void updateFailure(Order order, OutboxEvent event);
}
```

### File 28.22: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java`

Status: `UPDATED` — Implements optimistic status updates + outbox insert for confirmation/failure using existing outbox path.

```java
package com.example.ecommerce.order.repository;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.outbox.OutboxEvent;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Optional;

@Repository
public class JdbcOrderRepository implements OrderRepository {
    private static final String ORDER_COLUMNS = """
            id, customer_ref, status, total_amount_minor, currency, idempotency_key, request_hash,
            correlation_id, cancel_idempotency_key, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcOrderRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<Order> findById(String orderId) {
        return findOne("SELECT " + ORDER_COLUMNS + " FROM orders WHERE id = ?", orderId);
    }

    @Override
    public Optional<Order> findByIdForUpdate(String orderId) {
        return findOne("SELECT " + ORDER_COLUMNS + " FROM orders WHERE id = ? FOR UPDATE", orderId);
    }

    @Override
    public Optional<Order> findByCustomerRefAndIdempotencyKey(String customerRef, String idempotencyKey) {
        return findOne("SELECT " + ORDER_COLUMNS
                + " FROM orders WHERE customer_ref = ? AND idempotency_key = ?", customerRef, idempotencyKey);
    }

    @Override
    public void insert(Order order, OutboxEvent event) {
        OffsetDateTime now = toOffsetDateTime(order.createdAt());
        jdbcTemplate.update("""
                        INSERT INTO orders (
                            id, customer_ref, status, total_amount_minor, currency, idempotency_key,
                            request_hash, correlation_id, cancel_idempotency_key, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                order.id(), order.customerRef(), order.status().name(), order.totalAmountMinor(),
                order.currency(), order.idempotencyKey(), order.requestHash(), order.correlationId(),
                order.cancelIdempotencyKey(), now, toOffsetDateTime(order.updatedAt()), order.version());
        for (OrderLine line : order.lines()) {
            jdbcTemplate.update("""
                            INSERT INTO order_lines (
                                order_id, sku, quantity, unit_price_minor, currency, line_total_minor, created_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?)
                            """,
                    order.id(), line.sku(), line.quantity(), line.unitPriceMinor(), order.currency(),
                    line.lineTotalMinor(), now);
        }
        insertOutbox(event);
    }

    @Override
    public void updateCancellation(Order order, OutboxEvent event) {
        int updated = jdbcTemplate.update("""
                        UPDATE orders
                        SET status = ?, cancel_idempotency_key = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                order.status().name(), order.cancelIdempotencyKey(), toOffsetDateTime(order.updatedAt()),
                order.version(), order.id(), order.version() - 1);
        if (updated != 1) {
            throw new IllegalStateException("Concurrent modification detected for order " + order.id());
        }
        insertOutbox(event);
    }

    @Override
    public void updateConfirmation(Order order, OutboxEvent event) {
        updateStatus(order, event);
    }

    @Override
    public void updateFailure(Order order, OutboxEvent event) {
        updateStatus(order, event);
    }

    private void updateStatus(Order order, OutboxEvent event) {
        int updated = jdbcTemplate.update("""
                        UPDATE orders
                        SET status = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                order.status().name(), toOffsetDateTime(order.updatedAt()),
                order.version(), order.id(), order.version() - 1);
        if (updated != 1) {
            throw new IllegalStateException("Concurrent modification detected for order " + order.id());
        }
        insertOutbox(event);
    }

    private Optional<Order> findOne(String sql, Object... args) {
        List<OrderHeader> headers = jdbcTemplate.query(sql, (rs, rowNum) -> mapHeader(rs), args);
        if (headers.isEmpty()) {
            return Optional.empty();
        }
        OrderHeader header = headers.getFirst();
        List<OrderLine> lines = jdbcTemplate.query("""
                        SELECT sku, quantity, unit_price_minor, line_total_minor
                        FROM order_lines
                        WHERE order_id = ?
                        ORDER BY id
                        """,
                (rs, rowNum) -> new OrderLine(
                        rs.getString("sku"),
                        rs.getInt("quantity"),
                        rs.getLong("unit_price_minor"),
                        rs.getLong("line_total_minor")),
                header.id());
        return Optional.of(header.toOrder(lines));
    }

    private static OrderHeader mapHeader(ResultSet rs) throws SQLException {
        return new OrderHeader(
                rs.getString("id"),
                rs.getString("customer_ref"),
                OrderStatus.valueOf(rs.getString("status")),
                rs.getLong("total_amount_minor"),
                rs.getString("currency"),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                rs.getString("cancel_idempotency_key"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private void insertOutbox(OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO outbox (
                            id, event_id, event_type, aggregate_id, payload, headers, created_at
                        ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                        """,
                event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }

    private record OrderHeader(
            String id,
            String customerRef,
            OrderStatus status,
            long totalAmountMinor,
            String currency,
            String idempotencyKey,
            String requestHash,
            String correlationId,
            String cancelIdempotencyKey,
            Instant createdAt,
            Instant updatedAt,
            long version) {

        Order toOrder(List<OrderLine> lines) {
            return new Order(id, customerRef, status, totalAmountMinor, currency, idempotencyKey,
                    requestHash, correlationId, cancelIdempotencyKey, createdAt, updatedAt, version, lines);
        }
    }
}
```

### File 28.23: `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

Full application-repository-relative path: `services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

Status: `UPDATED` — Disables checkout saga only for existing persistence/security tests via test property; existing assertions unchanged.

```java
package com.example.ecommerce.order;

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
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.checkout.saga.enabled=false"})
class OrderServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "orders-proof";
    private static final String AUDIENCE = "order-service";
    private static final String ADMIN_CUSTOMER_REF = "cust_admin_001";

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
    static String customerAToken;
    static String customerBToken;
    static String auditorToken;
    static String writerOnlyToken;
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
        createClientScope(adminAccessToken, "orders.write");
        createClientScope(adminAccessToken, "orders.read.own");
        createClientScope(adminAccessToken, "orders.read.all");
        createClient(adminAccessToken, AUDIENCE, true,
                List.of("orders.write", "orders.read.own", "orders.read.all"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_CUSTOMER_REF, "admin-pass");
        createUser(adminAccessToken, "cust_security_a", "customer-a-pass");
        createUser(adminAccessToken, "cust_security_b", "customer-b-pass");
        createUser(adminAccessToken, "cust_auditor", "auditor-pass");
        createUser(adminAccessToken, "cust_writer", "writer-pass");
        adminToken = passwordToken(AUDIENCE, ADMIN_CUSTOMER_REF, "admin-pass",
                "openid orders.write orders.read.own orders.read.all");
        customerAToken = passwordToken(AUDIENCE, "cust_security_a", "customer-a-pass",
                "openid orders.write orders.read.own");
        customerBToken = passwordToken(AUDIENCE, "cust_security_b", "customer-b-pass",
                "openid orders.write orders.read.own");
        auditorToken = passwordToken(AUDIENCE, "cust_auditor", "auditor-pass", "openid orders.read.all");
        writerOnlyToken = passwordToken(AUDIENCE, "cust_writer", "writer-pass", "openid orders.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_CUSTOMER_REF, "admin-pass", "openid");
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
    void createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent() throws Exception {
        String payload = """
                {
                  "customerRef": "cust_admin_001",
                  "currency": "USD",
                  "lines": [
                    {"sku": "SKU-001", "quantity": 2, "unitPriceMinor": 1299},
                    {"sku": "SKU-002", "quantity": 1, "unitPriceMinor": 500}
                  ]
                }
                """;
        HttpResponse<String> first = post("/v1/orders", "idem-create-1", "corr-create-1", payload);
        assertEquals(201, first.statusCode(), first.body());
        assertEquals("corr-create-1", first.headers().firstValue("X-Correlation-Id").orElse(null));
        String orderId = JsonPath.read(first.body(), "$.orderId");
        assertTrue(orderId.startsWith("ord_"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(first.body(), "$.status"));
        assertEquals(3098, ((Number) JsonPath.read(first.body(), "$.totalAmountMinor")).intValue());
        assertEquals("USD", JsonPath.read(first.body(), "$.currency"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM orders WHERE id = ?", Integer.class, orderId));
        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM order_lines WHERE order_id = ?", Integer.class, orderId));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'orders.order.placed.v1'",
                Integer.class, orderId));
        String outboxPayload = jdbcTemplate.queryForObject(
                "SELECT payload::text FROM outbox WHERE aggregate_id = ?", String.class, orderId);
        assertTrue(outboxPayload.contains("orders.order.placed.v1"));
        assertTrue(outboxPayload.contains(orderId));
        assertNotNull(jdbcTemplate.queryForObject(
                "SELECT JSONB_TYPEOF(payload) FROM outbox WHERE aggregate_id = ?", String.class, orderId));

        HttpResponse<String> replay = post("/v1/orders", "idem-create-1", "corr-replay-1", payload);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(orderId, JsonPath.read(replay.body(), "$.orderId"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM orders WHERE customer_ref = 'cust_admin_001'", Integer.class));

        HttpResponse<String> conflict = post("/v1/orders", "idem-create-1", "corr-conflict-1", """
                {
                  "customerRef": "cust_admin_001",
                  "currency": "USD",
                  "lines": [{"sku": "SKU-999", "quantity": 1, "unitPriceMinor": 1}]
                }
                """);
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void getOrderAndCancelOrderWriteOutboxEventAndRespectState() throws Exception {
        HttpResponse<String> created = postWithToken("/v1/orders", "idem-cancel-1", customerAToken,
                "corr-cancel-1", """
                {
                  "customerRef": "cust_security_a",
                  "currency": "EUR",
                  "lines": [{"sku": "SKU-003", "quantity": 1, "unitPriceMinor": 1500}]
                }
                """);
        assertEquals(201, created.statusCode(), created.body());
        String orderId = JsonPath.read(created.body(), "$.orderId");

        HttpResponse<String> fetched = getWithToken("/v1/orders/" + orderId, customerAToken);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals(orderId, JsonPath.read(fetched.body(), "$.orderId"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(fetched.body(), "$.status"));

        HttpResponse<String> cancelled = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-1", customerAToken, "corr-cancel-action",
                "{\"reason\":\"CUSTOMER_REQUEST\"}");
        assertEquals(200, cancelled.statusCode(), cancelled.body());
        assertEquals("CANCELLED", JsonPath.read(cancelled.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(cancelled.body(), "$.version")).longValue());

        HttpResponse<String> replay = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-1", customerAToken, "corr-cancel-action",
                "{\"reason\":\"CUSTOMER_REQUEST\"}");
        assertEquals(200, replay.statusCode(), replay.body());
        assertEquals("CANCELLED", JsonPath.read(replay.body(), "$.status"));

        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ?", Integer.class, orderId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = ? AND event_type = 'orders.order.cancelled.v1'
                """, Integer.class, orderId));
        String cancelPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'orders.order.cancelled.v1'
                """, String.class, orderId);
        assertTrue(cancelPayload.contains("CUSTOMER_REQUEST"));

        HttpResponse<String> conflict = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-2", customerAToken, "corr-cancel-action",
                "{\"reason\":\"OTHER\"}");
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("ORDER_STATE_CONFLICT", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void validationNotFoundAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/orders"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"customerRef":"cust_admin_001","currency":"USD",
                         "lines":[{"sku":"S","quantity":1,"unitPriceMinor":1}]}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));
        assertNotNull(JsonPath.read(missingHeader.body(), "$.correlationId"));

        HttpResponse<String> invalid = post("/v1/orders", "idem-validation-1", "corr-validation-1", """
                {"customerRef":"cust_admin_001","currency":"usd","lines":[]}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> notFound = get("/v1/orders/ord_missing");
        assertEquals(404, notFound.statusCode(), notFound.body());
        assertEquals("ORDER_NOT_FOUND", JsonPath.read(notFound.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));

        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));

        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("order-service"));
    }

    @Test
    void securityEnforcesJwtAudienceScopesAndOrderOwnership() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/orders/ord_missing"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/orders/ord_missing", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/orders/ord_missing", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> customerACreated = postWithToken("/v1/orders", "secure-cust-a-1",
                customerAToken, "corr-secure-a-1", """
                        {"customerRef":"cust_security_a","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-A","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(201, customerACreated.statusCode(), customerACreated.body());
        String orderId = JsonPath.read(customerACreated.body(), "$.orderId");

        HttpResponse<String> customerAGet = getWithToken("/v1/orders/" + orderId, customerAToken);
        assertEquals(200, customerAGet.statusCode(), customerAGet.body());
        assertEquals("cust_security_a", JsonPath.read(customerAGet.body(), "$.customerRef"));

        HttpResponse<String> customerBGet = getWithToken("/v1/orders/" + orderId, customerBToken);
        assertEquals(403, customerBGet.statusCode(), customerBGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBGet.body(), "$.code"));

        HttpResponse<String> customerBCancel = postWithToken("/v1/orders/" + orderId + "/cancel",
                "secure-cust-b-cancel", customerBToken, "corr-secure-b-cancel", """
                        {"reason":"IDOR_ATTEMPT"}
                        """);
        assertEquals(403, customerBCancel.statusCode(), customerBCancel.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBCancel.body(), "$.code"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(
                getWithToken("/v1/orders/" + orderId, adminToken).body(), "$.status"));

        HttpResponse<String> customerACreateOther = postWithToken("/v1/orders", "secure-cust-a-other",
                customerAToken, "corr-secure-a-other", """
                        {"customerRef":"cust_security_b","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-OTHER","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(403, customerACreateOther.statusCode(), customerACreateOther.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerACreateOther.body(), "$.code"));

        HttpResponse<String> auditorGet = getWithToken("/v1/orders/" + orderId, auditorToken);
        assertEquals(200, auditorGet.statusCode(), auditorGet.body());
        HttpResponse<String> auditorCreate = postWithToken("/v1/orders", "secure-auditor-create",
                auditorToken, "corr-secure-auditor", """
                        {"customerRef":"cust_auditor","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-AUD","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(403, auditorCreate.statusCode(), auditorCreate.body());
        assertEquals("FORBIDDEN", JsonPath.read(auditorCreate.body(), "$.code"));

        HttpResponse<String> writerCreate = postWithToken("/v1/orders", "secure-writer-create",
                writerOnlyToken, "corr-secure-writer", """
                        {"customerRef":"cust_writer","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-WRITER","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(201, writerCreate.statusCode(), writerCreate.body());
        String writerOrderId = JsonPath.read(writerCreate.body(), "$.orderId");
        HttpResponse<String> writerGet = getWithToken("/v1/orders/" + writerOrderId, writerOnlyToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));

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
                {"name":"%s","description":"Order API scope %s","protocol":"openid-connect",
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
                   {"name":"order-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}},
                   {"name":"customer-id","protocol":"openid-connect",
                    "protocolMapper":"oidc-usermodel-property-mapper",
                    "config":{"user.attribute":"username","claim.name":"customer_id",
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

### File 28.24: `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderOutboxRelayIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderOutboxRelayIntegrationTests.java`

Full application-repository-relative path: `services/order-service/src/test/java/com/example/ecommerce/order/OrderOutboxRelayIntegrationTests.java`

Status: `UPDATED` — Disables checkout saga only for outbox relay test context; existing test unchanged.

```java
package com.example.ecommerce.order;

import com.example.ecommerce.order.outbox.OrderOutboxRelay;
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
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.checkout.saga.enabled=false"})
class OrderOutboxRelayIntegrationTests {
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
    OrderOutboxRelay relay;

    @Autowired
    ObjectMapper objectMapper;

    @Test
    void relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() throws Exception {
        Instant now = Instant.parse("2026-12-16T10:00:00Z");
        UUID validId = UUID.randomUUID();
        UUID validEventId = UUID.randomUUID();
        Object payload = objectMapper.readTree("""
                {"orderId": "ord_relay_1", "customerRef": "cust_relay_1", "status": "PENDING_PAYMENT", "lines": [{"sku": "SKU-RELAY-1", "quantity": 1, "unitPriceMinor": 1299, "lineTotalMinor": 1299}], "total": {"amountMinor": 1299, "currency": "USD"}, "currency": "USD", "placedAt": "2026-12-16T10:00:00Z"}
                """);
        String envelope = envelope(validEventId, "orders.order.placed.v1", "order-service", "Order",
                "ord_relay_1", "ecom.orders.v1-orders.order.placed.v1-value", "corr-relay-1", now, payload);
        Map<String, String> headers = Map.of("eventType", "orders.order.placed.v1",
                "correlationId", "corr-relay-1", "schemaSubject", "ecom.orders.v1-orders.order.placed.v1-value");
        insertOutbox(validId, validEventId, "orders.order.placed.v1", "ord_relay_1", envelope,
                objectMapper.writeValueAsString(headers), now);

        UUID failingId = UUID.randomUUID();
        UUID failingEventId = UUID.randomUUID();
        String failingEnvelope = envelope(failingEventId, "bogus.event.v1", "order-service", "Order",
                "ord_relay_1", "bogus-value", "corr-relay-2", now, Map.of("value", "x"));
        insertOutbox(failingId, failingEventId, "bogus.event.v1", "ord_relay_1", failingEnvelope,
                "{}", now);

        OrderOutboxRelay.RelayResult first = relay.relayDueEvents();
        assertEquals(2, first.processed(), first.toString());
        assertEquals(1, first.published(), first.toString());
        assertEquals(1, first.failed(), first.toString());

        ConsumerRecord<String, String> record = awaitRecord("ecom.orders.v1", "ord_relay_1");
        assertEquals("ord_relay_1", record.key());
        assertNotNull(record.headers().lastHeader("eventId"));
        assertNotNull(record.headers().lastHeader("eventType"));
        assertNotNull(record.headers().lastHeader("schemaSubject"));
        assertNotNull(record.headers().lastHeader("correlationId"));
        assertEquals(validEventId.toString(),
                new String(record.headers().lastHeader("eventId").value(), StandardCharsets.UTF_8));
        assertContractEnvelope(objectMapper, record.value(), "orders.order.placed.v1", "ecom.orders.v1-orders.order.placed.v1-value");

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

        OrderOutboxRelay.RelayResult second = relay.relayDueEvents();
        assertEquals(1, second.processed(), second.toString());
        assertEquals(0, second.published(), second.toString());
        assertEquals(1, second.failed(), second.toString());
        Map<String, Object> deadLettered = jdbcTemplate.queryForMap(
                "SELECT published_at, attempts, last_error FROM outbox WHERE id = ?", failingId);
        assertNull(deadLettered.get("published_at"));
        assertEquals(2, ((Number) deadLettered.get("attempts")).intValue());
        assertTrue(deadLettered.get("last_error").toString().contains("No Kafka topic mapping"));

        OrderOutboxRelay.RelayResult third = relay.relayDueEvents();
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
        assertEquals("order-service", envelope.get("producer").asString());
        JsonNode payload = envelope.get("payload");
        for (JsonNode required : schema.get("properties").get("payload").get("required")) {
            assertTrue(payload.has(required.asString()), "Missing payload field " + required.asString());
        }
    }
}
```

### File 28.25: `04_APPLICATION/ecommerce-platform/services/order-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/gradle.lockfile`

Full application-repository-relative path: `services/order-service/gradle.lockfile`

Status: `REFERENCE CHECK` — Dependency lock unchanged by reference 28 (no new libraries; JDK HttpClient/ObjectMapper already present); validated by `--write-locks clean build`.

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

## Production impact, situation-based choices, pros/cons and warnings

| Choice | Situation | Pros | Cons / production impact |
|---|---|---|---|
| Synchronous orchestrated saga in order-service | Shopper waits for immediate checkout confirmation/rejection | Simple user flow; explicit order state ownership; no shared DB transaction; aligns with ADR-0003/D-012 | Request latency equals inventory+payment latency; downstream outage returns 409/error after bounded retries; long-term async recovery still needed for COMPENSATING |
| Per-service OAuth2 client credentials with per-target audience/scopes | Least-privilege service-to-service calls | Order gets only `inventory.write` or `payments.write`, tokens short-lived and cached with expiry margin; audience/issuer/scope enforced by target services | Keycloak/IdP client IDs, audience mappers and secrets must be provisioned per environment; missing mapper returns 401 UNAUTHENTICATED; production secrets move to Vault/secret manager (slice 43) |
| Stable saga idempotency keys per operation | Network timeout ambiguity could otherwise reserve twice or charge twice | Retrying reserve/payment/commit/release/refund is safe; idempotent services return original result | Idempotency keys/rows accumulate; service must honor idempotency for all saga operations (existing inventory/payment implementations do with request hash) |
| Bounded retry with backoff + simple circuit breaker | Downstream 5xx/429/408/network hiccup vs persistent outage | Transient faults recover automatically; circuit prevents every checkout hammering a failing dependency; bounded request latency | In-memory breaker is per order-service instance and resets on restart; production should use resilience library/metrics or shared adaptive policy in new slice; no jitter yet |
| `FOR UPDATE` / optimistic saga version updates | Concurrent saga progress or duplicate replay | Atomic order status + outbox + saga update; stale version fails fast | Concurrent replay/requests can conflict; global idempotency on order create helps replay; async recovery must use optimistic retry |
| Decline after reservation releases stock | Payment declined after inventory held | No stock leak; order FAILED + failed outbox; HTTP 409 | Release itself can fail if inventory outage; then saga is COMPENSATING and requires recovery endpoint `29` + expiry worker `31` |
| Decline payment has no refund call | Synthetic provider returns FAILED transaction with no captured funds | Avoids invalid refund of FAILED payment; records payment FAILED/outbox failed | If a real provider charged despite error, provider reconciliation slice `32` must detect/resolve; stable payment idempotency key prevents double charge on retry |
| Commit failure after captured payment | Inventory commit fails after payment captured | Orchestrator attempts refund + release; order FAILED/outbox failed; no confirmed order | If refund/release fail, state remains COMPENSATING rather than falsely COMPENSATED; recovery endpoint required |
| Secret/config via env | Local validation uses synthetic credentials and synthetic provider | No secrets in Git; same property names map to production secret injection | Local script secrets are not production; TLS/SASL/HTTPS enforcement and secret rotation are future hardening slices |
| Test saga disabled property | Existing persistence/security tests do not run downstream services | Existing tests remain fast/isolated; new full HTTP script validates end-to-end real services | Accidentally disabling saga in production would skip orchestration; application.yml default is `true` and deployment config review must assert it |

### Warnings — what NOT to implement wrongly

1. **Do not wrap the whole saga in one database transaction or use XA/2PC.** Order-service owns only its DB; HTTP calls must happen outside DB transactions (StateService uses short transactions per state change).
2. **Do not publish events directly from controller/client.** Order confirmed/failed events must go through the same transactional outbox write in `JdbcOrderRepository.updateStatus` + `OrderEventFactory`; relay `21` publishes.
3. **Do not make idempotency keys random per attempt.** They must be stable per `orderId` + operation; otherwise retry can reserve stock twice or capture payment twice.
4. **Do not blindly retry non-retryable 4xx errors** such as `INSUFFICIENT_STOCK`, `PROVIDER_DECLINED` or `PAYMENT_STATE_CONFLICT`. Only 408/429/5xx/network failures are retryable.
5. **Do not call refund on a FAILED payment transaction**; it is not refundable. For ambiguous payment timeout after max retries, do not assume success or failure—release reservation, mark order failed, and rely on provider reconciliation slice `32`/idempotency query before any manual refund.
6. **Do not swallow compensation failure as success.** If refund/release fails, saga must stay `COMPENSATING` with `last_error`; claiming `COMPENSATED` would leak stock/money. Controlled recovery endpoint is reference `29`.
7. **Do not weaken service audience validation** to make a local test pass. In this slice the Keycloak test realm was configured with real audience mappers/target clients; production IdP must be configured equivalently.
8. **Do not put card data, raw payment instrument, secrets or tokens in logs/events/ProblemDetails.** Use synthetic payment token config local-only; production BFF/provider adapter supplies tokenized reference (slice `32`/`40`).
9. **Do not skip inventory commit.** Without commit, paid order still leaves HELD reservation that would expire/release later; sequence step 7 commits before CONFIRMED.
10. **Do not assume exact-once semantics across crash points.** DB outbox + consumer idempotency + operation idempotency keys + recovery endpoints are required together.
11. **Do not configure production saga URLs/credentials via committed local defaults.** Use environment/secret manager and TLS; local script values are synthetic.

## Validation commands, tests and actual evidence

### Tooling / real dependencies

- OpenJDK 21.0.13.1, Gradle wrapper 9.9.4, Spring Boot 4.2.0.
- Real pinned Keycloak 26.8.2 image `quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406`.
- Real PostgreSQL 18.7 container (`postgres:18.7`) with separate `orders`, `inventory`, `payments` databases.
- Real built service jars for `inventory-service`, `payment-service`, `order-service` (no mocked downstream, no WireMock).
- Contracts gate `19` confirms OpenAPI/JSON Schema conformance; new confirmed/failed events use existing contracts `orders.order.confirmed.v1`/`orders.order.failed.v1`.

### Full HTTP checkout saga command actually run

```bash
cd "$APP_ROOT"
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
# In a clean checkout script builds the three jars; when run after build-all use SAGA_SKIP_BUILD=1.
SAGA_SKIP_BUILD=1 ./scripts/verify-checkout-saga.sh
```

Actual result:

```text
OK: success flow CONFIRMED with committed reservation, captured payment and placed+confirmed outbox
OK: declined payment compensated reservation RELEASED, order FAILED, failed outbox, HTTP 409
OK: insufficient stock failed at INVENTORY without reservation/payment, order FAILED + failed outbox
OK: real HTTP checkout saga success, payment-declined compensation and insufficient-stock flows passed
SAGA_RC=0
```

The script proves over real HTTP/real DB:
- Success: `POST /v1/orders` -> `201`, status `CONFIRMED`, version incremented; `GET` returns `CONFIRMED`; `checkout_sagas` COMPLETED with reservation/payment IDs; order outbox contains `orders.order.placed.v1` + `orders.order.confirmed.v1`; inventory reservation `COMMITTED`, stock `10 -> 8` on-hand/reserved `0`, inventory outbox `inventory.stock.reserved.v1`; payment `CAPTURED` amount `2598`, payment outbox `authorized`+`captured`; replay same `Idempotency-Key` returns same order with exactly one order/reservation/payment.
- Payment decline: restart order-service with `CHECKOUT_PAYMENT_METHOD_TOKEN=tok_declined`; `POST /v1/orders` -> `409` `CHECKOUT_FAILED` with `reasonCode=PROVIDER_DECLINED`, `failedStep=PAYMENT`; order `FAILED`; order outbox placed+failed (no confirmed); saga `COMPENSATED|PROVIDER_DECLINED|PAYMENT`; inventory reservation `RELEASED`, stock remains `8|0|8`; payment transaction `FAILED`.
- Insufficient stock: qty 100 -> `409` `CHECKOUT_FAILED` `reasonCode=INSUFFICIENT_STOCK`, `failedStep=INVENTORY`; order `FAILED`; no reservation/payment rows for order; saga `FAILED|INSUFFICIENT_STOCK|INVENTORY`; order failed outbox present.
- Cleanup: script trap kills service processes and removes `ecom-saga-keycloak`/`ecom-saga-postgres`; verified no `ecom-saga-*` containers remain. No cloud resources used.

### Service build and regression tests actually run

```bash
cd "$APP_ROOT/services/order-service"
./gradlew --no-daemon --console=plain --write-locks clean build

cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/verify-contracts.sh
./scripts/build-all.sh
```

Actual result:
- `order-service` BUILD SUCCESSFUL: `OrderOutboxRelayIntegrationTests` PASSED, `OrderServiceIntegrationTests` 4 PASSED (existing persistence/security/ownership/cancel), `OrderStatusTest` PASSED.
- Root build all 8 services BUILD SUCCESSFUL (`ROOT_RC=0`): analytics 4, audit 5, catalog 9, inventory 7, invoice 6, notification 7, order 6, payment 8 tests passed.
- Contracts: `OK: 8 OpenAPI 3.1 contracts, 20 JSON schemas, 7 AsyncAPI channels/subjects validated`.
- Wrappers: all 8 wrapper checksum checks OK.

### Explicit ECJ audit actually run

```bash
ECJ='/Users/debajitraha/.vscode/extensions/redhat.java-1.59.0-darwin-arm64/server/plugins/org.eclipse.jdt.core.compiler.batch_3.47.100.v20261201-0841.jar'
cd "$APP_ROOT/services/order-service"
CP=$(./gradlew -q --no-daemon -I /tmp/print-cp.gradle printTestRuntimeClasspath | grep '^ECJ_CP=' | sed 's/^ECJ_CP=//')
java -jar "$ECJ" -21 -proc:none -cp "$CP" -d /tmp/ecj-order   -warn:+resource,+unused $(find src/main/java src/test/java -name '*.java' | sort)
```

Actual result:

```text
ECJ_ORDER_RC=0
ecj_warnings=0 ecj_errors=0
```

No `@SuppressWarnings` was added in order-service saga code. Gradle compiles with `-Xlint:all -Werror` and Checkstyle `maxWarnings=0`. No files removed.

### Honest validation history / corrections made during reference 28

1. **Order application.yml hierarchy correction:** the outbox Kafka block from earlier slices had been appended after `info:` with two-space indentation, putting it under `info` instead of `ecommerce`. While adding `ecommerce.checkout.saga`, it was moved into the `ecommerce` block and the reference `21` document code block was synchronized. Java defaults had masked this in prior tests; this is an honest config correction recorded in the map maintenance log.
2. **Order test JWT claim:** first full-flow attempt returned 403 `FORBIDDEN` because the test Keycloak `order-service` client lacked the `customer_id` mapper required by existing `OrderActor`. Added the mapper to the realm setup; authentication then worked.
3. **Service-to-service audience:** first saga call to inventory returned 401 `UNAUTHENTICATED`. Root cause was test Keycloak audience mapper configuration for client-credentials clients (target audience clients did not exist and audience scope/client-scope mappers were not applied to service-account tokens until configured as real client-scope mappers + explicit audience scope request). Fixed the test realm script by creating real `inventory-service`/`payment-service` Keycloak clients, client-scope audience mappers, default/optional scope assignment and requesting the audience scope alongside the API scope. Production IdP must configure equivalent audience mappers; service JWT validation was **not** weakened.
4. **Inventory commit assertion:** first assertion expected reserved quantity 2 after commit; actual inventory commit semantics decrement `on_hand_quantity` (`10 -> 8`) and leave `reserved_quantity=0`. This was a test expectation correction, not a code defect; decline compensation then restores reserved quantity to 0 and leaves on-hand at 8.
5. **Local test background noise:** script sets `OUTBOX_INITIAL_DELAY_MS=3600000` so service outbox relays do not attempt Kafka connections when the saga script does not start Kafka. Outbox rows are still written and asserted; Kafka relay behavior is covered by references `20`–`25`.
6. **First ECJ compile under Gradle:** `-Xlint:all -Werror` flagged missing `serialVersionUID` on new exception classes; added `serialVersionUID = 1L` in both, then build/ECJ clean. No warning suppression used.

### Cleanup / residual local resources

```bash
docker ps -a --format '{{.Names}}' | grep ecom-saga || echo 'no ecom-saga containers'
```

Actual after validation: no `ecom-saga-*` containers remain (trap removes containers and service processes). Local images remain in Docker cache only; no cloud resources/cost. Test repository process checks are local-only and not a cloud billing proof.

## Manual local operation (no cloud)

1. Build jars:
   ```bash
   cd "$APP_ROOT"
   for svc in inventory-service payment-service order-service; do
     (cd "services/$svc" && ./gradlew --no-daemon --console=plain bootJar)
   done
   ```
2. Run the full script without `SAGA_SKIP_BUILD=1` if you want it to build jars automatically:
   ```bash
   ./scripts/verify-checkout-saga.sh
   ```
3. Or run services manually with the env vars in `scripts/verify-checkout-saga.sh`; production requires HTTPS URLs, TLS/issuer/audience, secret-manager credentials, and Kafka brokers instead of local defaults. Never reuse local synthetic secrets.

## Next flow

This slice is `28`. Next reference-creation/apply flow is **`29-ORDER-SERVICE_INTERNAL_REFERENCE_AND_COMPENSATION_ENDPOINTS_FULL_REFERENCE.md`**: implement controlled internal `/internal/v1/orders/{{orderId}}/reference` and `/internal/v1/orders/{{orderId}}/compensate` for service callers, audit actor recording, and recovery of `COMPENSATING` sagas; then continue `30`–`57` in exact order without modifying applied numbered references in place. Deployment remains blocked until all mandatory feature/deployment-report gates pass; no cloud deployment approved here.
