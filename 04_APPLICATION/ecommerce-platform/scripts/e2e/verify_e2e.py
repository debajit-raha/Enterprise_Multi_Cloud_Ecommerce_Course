#!/usr/bin/env python3
"""Reference 38 full-stack black-box E2E test across all eight services.

Runs against real service processes and real local PostgreSQL, Kafka, Keycloak,
MinIO and DynamoDB Local started by verify-e2e.sh. No mocks, no cloud calls.
"""
import hashlib
import json
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

CATALOG, ORDER, INVENTORY, PAYMENT, INVOICE, AUDIT, NOTIFICATION, ANALYTICS = sys.argv[1:9]
KEYCLOAK = sys.argv[9]
PG_CONTAINER = sys.argv[10]
ROOT_DIR = Path(sys.argv[11])
REALM = "ecommerce"
SERVICES = ["catalog-service", "order-service", "inventory-service", "payment-service",
            "invoice-service", "audit-service", "notification-service", "analytics-service"]
USER_SCOPES = [
    "catalog.read", "catalog.write", "orders.write", "orders.read.own",
    "inventory.read", "inventory.write", "payments.write", "payments.read",
    "invoices.write", "invoices.read.own", "audit.read", "notifications.read",
    "analytics.read",
]
SERVICE_SCOPES = [
    "catalog.read", "catalog.write", "orders.write", "orders.read.own", "orders.read.all",
    "orders.internal.reference", "orders.internal.compensate",
    "inventory.read", "inventory.write", "payments.write", "payments.read",
    "invoices.write", "invoices.read.own", "invoices.read.all",
    "audit.read", "notifications.read", "analytics.read",
]
checks = []


def ok(name):
    checks.append(name)
    print(f"  PASS  {name}")


def request(method, url, body=None, headers=None, expected=None):
    data = None
    if body is not None:
        if isinstance(body, (dict, list)):
            data = json.dumps(body).encode()
        elif isinstance(body, str):
            data = body.encode()
        else:
            data = body
    req = urllib.request.Request(url, data=data, method=method, headers=dict(headers or {}))
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            status, text = resp.status, resp.read().decode(errors="replace")
    except urllib.error.HTTPError as exc:
        status, text = exc.code, exc.read().decode(errors="replace")
    if expected is not None and status not in expected:
        raise AssertionError(f"{method} {url} -> {status}, expected {expected}: {text[:500]}")
    return status, text


def jcall(method, url, body=None, headers=None, expected=(200, 201)):
    status, text = request(method, url, body=body, headers=headers, expected=expected)
    return status, (json.loads(text) if text.strip() else {})


def form(url, values, headers=None, expected=(200,)):
    data = urllib.parse.urlencode(values).encode()
    return request("POST", url, body=data,
                   headers={**(headers or {}), "Content-Type": "application/x-www-form-urlencoded"},
                   expected=expected)


def auth(token):
    return {"Authorization": "Bearer " + token}


def psql(db, sql):
    out = subprocess.run(
        ["docker", "exec", "-e", "PGPASSWORD=ecom", PG_CONTAINER,
         "psql", "-U", "ecom", "-d", db, "-t", "-A", "-c", sql],
        check=True, capture_output=True, text=True)
    return out.stdout.strip()


def wait_until(name, fn, timeout=90):
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        try:
            value = fn()
            if value:
                ok(name)
                return value
            last = value
        except AssertionError as exc:
            last = str(exc)
        time.sleep(1)
    raise AssertionError(f"Timed out waiting for {name}; last={last}")


def configure_keycloak():
    for _ in range(120):
        try:
            status, _ = request("GET", KEYCLOAK + "/realms/master")
            if status == 200:
                break
        except Exception:
            pass
        time.sleep(1)
    else:
        raise AssertionError("Keycloak not ready")
    _, body = form(KEYCLOAK + "/realms/master/protocol/openid-connect/token", {
        "grant_type": "password", "client_id": "admin-cli",
        "username": "admin", "password": "admin"})
    admin = json.loads(body)["access_token"]
    h = {"Authorization": "Bearer " + admin, "Content-Type": "application/json"}
    request("POST", KEYCLOAK + "/admin/realms",
            body={"realm": REALM, "enabled": True}, headers=h, expected=(201, 409))
    for scope in SERVICE_SCOPES:
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", body={
            "name": scope, "protocol": "openid-connect",
            "attributes": {"include.in.token.scope": "true", "display.on.consent.screen": "false"}},
            headers=h, expected=(201, 409))
    _, scopes_text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", headers=h, expected=(200,))
    scope_ids = {s["name"]: s["id"] for s in json.loads(scopes_text)}

    for audience in SERVICES:
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", body={
            "name": "aud-" + audience, "protocol": "openid-connect",
            "attributes": {"include.in.token.scope": "false", "display.on.consent.screen": "false"}},
            headers=h, expected=(201, 409))
        _, scopes_text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", headers=h, expected=(200,))
        scope_id = next(s["id"] for s in json.loads(scopes_text) if s["name"] == "aud-" + audience)
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes/{scope_id}/protocol-mappers/models",
                body={"name": "aud-" + audience, "protocol": "openid-connect",
                      "protocolMapper": "oidc-audience-mapper",
                      "config": {"included.client.audience": audience,
                                 "access.token.claim": "true", "id.token.claim": "false"}},
                headers=h, expected=(201, 409))

    _, scopes_text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", headers=h, expected=(200,))
    scope_ids = {s["name"]: s["id"] for s in json.loads(scopes_text)}

    def create_client(client_id, public, secret, service_account, mappers=None):
        body = {
            "clientId": client_id, "enabled": True, "publicClient": public,
            "directAccessGrantsEnabled": not service_account,
            "serviceAccountsEnabled": service_account,
            "standardFlowEnabled": False, "protocol": "openid-connect",
            "protocolMappers": mappers or [], "fullScopeAllowed": True,
        }
        if secret is not None:
            body["secret"] = secret
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/clients", body=body,
                headers=h, expected=(201, 409))

    # Audience placeholder clients (invoice-service is a real confidential service-account client).
    for svc in SERVICES:
        if svc == "invoice-service":
            continue
        create_client(svc, False, "audience-placeholder", False)
    create_client("invoice-service", False, "local-invoice-secret", True)
    create_client("order-inventory-client", False, "local-inventory-secret", True)
    create_client("order-payment-client", False, "local-payment-secret", True)
    customer_mapper = [{
        "name": "customer-id", "protocol": "openid-connect",
        "protocolMapper": "oidc-usermodel-property-mapper",
        "config": {"user.attribute": "username", "claim.name": "customer_id",
                   "jsonType.label": "String", "access.token.claim": "true",
                   "id.token.claim": "false"}},
        {"name": "actor-ref", "protocol": "openid-connect",
         "protocolMapper": "oidc-usermodel-property-mapper",
         "config": {"user.attribute": "username", "claim.name": "actor_ref",
                    "jsonType.label": "String", "access.token.claim": "true",
                    "id.token.claim": "false"}}]
    create_client("ecom-user", True, None, False, mappers=customer_mapper)
    create_client("limited-client", True, None, False, mappers=customer_mapper)
    create_client("other-client", True, None, False)

    def client_uuid(client_id):
        req = urllib.request.Request(
            f"{KEYCLOAK}/admin/realms/{REALM}/clients?clientId=" + urllib.parse.quote(client_id),
            headers=h)
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())[0]["id"]

    def assign(client_id, scope_name, endpoint):
        request("PUT",
                f"{KEYCLOAK}/admin/realms/{REALM}/clients/{client_uuid(client_id)}/{endpoint}/{scope_ids[scope_name]}",
                headers=h, expected=(204, 200, 400, 409))

    for scope in USER_SCOPES:
        assign("ecom-user", scope, "optional-client-scopes")
    for svc in SERVICES:
        assign("ecom-user", "aud-" + svc, "default-client-scopes")
    assign("limited-client", "catalog.read", "default-client-scopes")
    for svc in SERVICES:
        assign("limited-client", "aud-" + svc, "default-client-scopes")

    def grant_service(client_id, audience, scopes):
        assign(client_id, "aud-" + audience, "default-client-scopes")
        for scope in scopes:
            assign(client_id, scope, "default-client-scopes")

    grant_service("order-inventory-client", "inventory-service", ["inventory.write"])
    grant_service("order-payment-client", "payment-service", ["payments.write"])
    grant_service("invoice-service", "order-service", ["orders.internal.reference"])

    for username, password in [("cust_e2e", "customer-pass"), ("cust_other", "other-pass")]:
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/users", body={
            "username": username, "enabled": True,
            "email": username + "@example.invalid", "firstName": "E2E", "lastName": "User",
            "emailVerified": True,
            "credentials": [{"type": "password", "value": password, "temporary": False}]},
            headers=h, expected=(201, 409))


def password_token(client_id, username, password, scopes):
    _, body = form(f"{KEYCLOAK}/realms/{REALM}/protocol/openid-connect/token", {
        "grant_type": "password", "client_id": client_id,
        "username": username, "password": password, "scope": scopes})
    return json.loads(body)["access_token"]


def main():
    configure_keycloak()
    full_scope = "openid " + " ".join(USER_SCOPES)
    customer = password_token("ecom-user", "cust_e2e", "customer-pass", full_scope)
    other = password_token("ecom-user", "cust_other", "other-pass", full_scope)
    limited = password_token("limited-client", "cust_e2e", "customer-pass", "openid catalog.read")
    wrong_audience = password_token("other-client", "cust_e2e", "customer-pass", "openid")
    print("Keycloak realm configured with per-service audiences, scopes, users and service clients")
    ok("keycloak realm/scopes/audiences/users/service-clients configured")

    # --- health and unauthenticated boundary across all services ---
    for name, base in [("catalog", CATALOG), ("order", ORDER), ("inventory", INVENTORY),
                       ("payment", PAYMENT), ("invoice", INVOICE), ("audit", AUDIT),
                       ("notification", NOTIFICATION), ("analytics", ANALYTICS)]:
        status, body = request("GET", base + "/health/live", expected=(200,))
        assert '"UP"' in body, (name, body)
        status, body = request("GET", base + "/health/ready", expected=(200,))
        assert '"UP"' in body, (name, body)
        request("GET", base + "/actuator/info", expected=(200,))
        request("GET", base + "/v1/unknown-boundary", expected=(401, 403, 404, 405))
    ok("all 8 services health/live + health/ready + actuator/info UP")

    # --- security negatives shared across services ---
    protected = [
        (CATALOG + "/v1/products/by-sku/SKU-MISSING", "catalog.read"),
        (ORDER + "/v1/orders?limit=1", "orders.read.own"),
        (INVENTORY + "/v1/inventory/SKU-MISSING", "inventory.read"),
        (PAYMENT + "/v1/payments/pay_missing", "payments.read"),
        (INVOICE + "/v1/invoices?limit=1", "invoices.read.own"),
        (AUDIT + "/v1/audit/records?limit=1", "audit.read"),
        (NOTIFICATION + "/v1/notifications?limit=1", "notifications.read"),
        (ANALYTICS + "/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=USD", "analytics.read"),
    ]
    for url, _ in protected:
        request("GET", url, expected=(401,))
        request("GET", url, headers=auth(wrong_audience), expected=(401,))
        request("GET", url, headers=auth(limited), expected=(403, 404, 401))
    ok("401 unauthenticated + 401 wrong audience + 403 missing scope on all service boundaries")

    # --- catalog ---
    product_body = {
        "sku": "SKU-E2E-1", "title": "E2E Product", "priceAmountMinor": 2500,
        "currency": "USD", "category": "e2e",
    }
    status, product = jcall("POST", CATALOG + "/v1/products", body=product_body,
                            headers={**auth(customer), "Content-Type": "application/json",
                                     "Idempotency-Key": "e2e-product-1"}, expected=(201,))
    product_id = product["productId"]
    _, replay = jcall("POST", CATALOG + "/v1/products", body=product_body,
                      headers={**auth(customer), "Content-Type": "application/json",
                               "Idempotency-Key": "e2e-product-1"}, expected=(201,))
    assert replay["productId"] == product_id, replay
    request("POST", CATALOG + "/v1/products", body={**product_body, "title": "Changed"},
            headers={**auth(customer), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-product-1"}, expected=(409,))
    _, fetched = jcall("GET", CATALOG + "/v1/products/" + product_id, headers=auth(customer))
    assert fetched["sku"] == "SKU-E2E-1" and fetched["title"] == "E2E Product", fetched
    _, by_sku = jcall("GET", CATALOG + "/v1/products/by-sku/SKU-E2E-1", headers=auth(limited))
    assert by_sku["productId"] == product_id, by_sku
    request("POST", CATALOG + "/v1/products", body={**product_body, "sku": "SKU-E2E-X"},
            headers={**auth(limited), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-product-limited"}, expected=(403,))
    ok("catalog create/replay/conflict/get/by-sku/read-own + scope denial")

    # --- inventory ---
    adjust_body = {"sku": "SKU-E2E-1", "delta": 10, "reason": "E2E_RECEIVE", "actorRef": "cust_e2e"}
    _, stock = jcall("POST", INVENTORY + "/v1/inventory/adjustments", body=adjust_body,
                     headers={**auth(customer), "Content-Type": "application/json",
                              "Idempotency-Key": "e2e-stock-adjust-1"})
    assert stock["availableQuantity"] == 10 and stock["onHandQuantity"] == 10, stock
    _, stock_replay = jcall("POST", INVENTORY + "/v1/inventory/adjustments", body=adjust_body,
                            headers={**auth(customer), "Content-Type": "application/json",
                                     "Idempotency-Key": "e2e-stock-adjust-1"})
    assert stock_replay["availableQuantity"] == 10, stock_replay
    _, stock_get = jcall("GET", INVENTORY + "/v1/inventory/SKU-E2E-1", headers=auth(customer))
    assert stock_get["availableQuantity"] == 10, stock_get
    request("POST", INVENTORY + "/v1/inventory/adjustments", body=adjust_body,
            headers={**auth(limited), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-stock-adjust-limited"}, expected=(403,))
    ok("inventory adjust/replay/get + insufficient scope denial")

    # --- order + checkout saga (inventory/payment synchronous collaboration) ---
    order_body = {"customerRef": "cust_e2e", "currency": "USD",
                  "lines": [{"sku": "SKU-E2E-1", "quantity": 2, "unitPriceMinor": 2500}]}
    _, order = jcall("POST", ORDER + "/v1/orders", body=order_body,
                     headers={**auth(customer), "Content-Type": "application/json",
                              "Idempotency-Key": "e2e-order-1",
                              "X-Correlation-Id": "corr-e2e-order-1"}, expected=(201,))
    order_id = order["orderId"]
    assert order["status"] == "CONFIRMED" and order["totalAmountMinor"] == 5000, order
    _, order_replay = jcall("POST", ORDER + "/v1/orders", body=order_body,
                            headers={**auth(customer), "Content-Type": "application/json",
                                     "Idempotency-Key": "e2e-order-1"}, expected=(201,))
    assert order_replay["orderId"] == order_id and order_replay["status"] == "CONFIRMED", order_replay
    request("POST", ORDER + "/v1/orders", body=order_body,
            headers={**auth(limited), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-order-limited"}, expected=(403,))
    _, order_fetched = jcall("GET", ORDER + "/v1/orders/" + order_id, headers=auth(customer))
    assert order_fetched["status"] == "CONFIRMED", order_fetched
    request("GET", ORDER + "/v1/orders/" + order_id, headers=auth(other), expected=(403,))
    _, history = jcall("GET", ORDER + "/v1/orders/" + order_id + "/history", headers=auth(customer))
    assert len(history) >= 2, history
    _, page = jcall("GET", ORDER + "/v1/orders?customerRef=cust_e2e&status=CONFIRMED&limit=10",
                    headers=auth(customer))
    assert any(o["orderId"] == order_id for o in page["orders"]), page
    # insufficient stock path
    request("POST", ORDER + "/v1/orders", body={
        "customerRef": "cust_e2e", "currency": "USD",
        "lines": [{"sku": "SKU-E2E-1", "quantity": 100, "unitPriceMinor": 2500}]},
            headers={**auth(customer), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-order-insufficient"}, expected=(409,))
    failed_order_id = psql("orders", "SELECT id FROM orders WHERE idempotency_key='e2e-order-insufficient'")
    assert failed_order_id.startswith("ord_"), failed_order_id
    assert psql("orders", f"SELECT status FROM orders WHERE id='{failed_order_id}'") == "FAILED"
    assert psql("inventory", "SELECT count(*) FROM reservations WHERE order_id='%s'" % failed_order_id) == "0"
    assert psql("payments", "SELECT count(*) FROM payment_transactions WHERE order_id='%s'" % failed_order_id) == "0"
    request("POST", ORDER + "/v1/orders/" + failed_order_id + "/cancel",
            body={"reason": "E2E_CANCEL"}, headers={
                **auth(customer), "Content-Type": "application/json",
                "Idempotency-Key": "e2e-cancel-failed"}, expected=(409,))
    payment_id = psql("orders", f"SELECT payment_id FROM checkout_sagas WHERE order_id='{order_id}'")
    reservation_id = psql("orders", f"SELECT reservation_id FROM checkout_sagas WHERE order_id='{order_id}'")
    assert payment_id.startswith("pay_") and reservation_id.startswith("res_"), (payment_id, reservation_id)
    assert psql("inventory", f"SELECT status FROM reservations WHERE id='{reservation_id}'") == "COMMITTED"
    assert psql("payments", f"SELECT status FROM payment_transactions WHERE id='{payment_id}'") == "CAPTURED"
    ok("order checkout CONFIRMED + replay + history/list + IDOR 403 + state 409 + insufficient compensation")

    # --- payment read API ---
    _, payment = jcall("GET", PAYMENT + "/v1/payments/" + payment_id, headers=auth(customer))
    assert payment["status"] == "CAPTURED" and payment["amountMinor"] == 5000, payment
    request("GET", PAYMENT + "/v1/payments/" + payment_id, headers=auth(limited), expected=(403,))
    ok("payment CAPTURED query + scope denial")

    # --- invoice live order-service internal reference call + MinIO upload + malware/quarantine ---
    pdf_bytes = b"%PDF-1.7\n% E2E synthetic invoice\n%%EOF\n"
    pdf_sha = hashlib.sha256(pdf_bytes).hexdigest()
    upload_body = {
        "orderId": order_id, "fileName": "invoice-e2e.pdf", "contentType": "application/pdf",
        "sizeBytes": len(pdf_bytes), "sha256": pdf_sha,
    }
    _, upload = jcall("POST", INVOICE + "/v1/invoices/upload-requests", body=upload_body,
                      headers={**auth(customer), "Content-Type": "application/json",
                               "Idempotency-Key": "e2e-invoice-1"}, expected=(201,))
    invoice_id = upload["invoiceId"]
    assert upload["status"] == "UPLOAD_REQUESTED", upload
    _, upload_replay = jcall("POST", INVOICE + "/v1/invoices/upload-requests", body=upload_body,
                             headers={**auth(customer), "Content-Type": "application/json",
                                      "Idempotency-Key": "e2e-invoice-1"}, expected=(201,))
    assert upload_replay["invoiceId"] == invoice_id, upload_replay
    # Live rejection from real order-service internal endpoint via invoice-service client credentials.
    request("POST", INVOICE + "/v1/invoices/upload-requests", body={
        "orderId": "ord_missing_e2e", "fileName": "bad.pdf", "contentType": "application/pdf",
        "sizeBytes": len(pdf_bytes), "sha256": pdf_sha},
            headers={**auth(customer), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-invoice-bad-order"}, expected=(409,))
    request("POST", INVOICE + "/v1/invoices/upload-requests", body={
        "orderId": failed_order_id, "fileName": "bad.pdf", "contentType": "application/pdf",
        "sizeBytes": len(pdf_bytes), "sha256": pdf_sha},
            headers={**auth(customer), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-invoice-failed-order"}, expected=(409,))
    request("POST", INVOICE + "/v1/invoices/upload-requests", body={
        "orderId": order_id, "fileName": "other.pdf", "contentType": "application/pdf",
        "sizeBytes": len(pdf_bytes), "sha256": pdf_sha},
            headers={**auth(other), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-invoice-owner-mismatch"}, expected=(409,))
    request("PUT", upload["uploadUrl"], body=pdf_bytes,
            headers={"Content-Type": "application/pdf"}, expected=(200,))
    _, completed = jcall("POST", INVOICE + f"/v1/invoices/{invoice_id}/complete",
                         headers={**auth(customer), "Idempotency-Key": "e2e-invoice-complete-1"})
    assert completed["status"] == "PROCESSED", completed
    _, completed_replay = jcall("POST", INVOICE + f"/v1/invoices/{invoice_id}/complete",
                                headers={**auth(customer), "Idempotency-Key": "e2e-invoice-complete-1"})
    assert completed_replay["status"] == "PROCESSED", completed_replay
    _, invoice_get = jcall("GET", INVOICE + "/v1/invoices/" + invoice_id, headers=auth(customer))
    assert invoice_get["status"] == "PROCESSED", invoice_get
    request("GET", INVOICE + "/v1/invoices/" + invoice_id, headers=auth(other), expected=(403,))
    _, invoice_page = jcall("GET", INVOICE + "/v1/invoices?orderId=" + order_id, headers=auth(customer))
    assert any(i["invoiceId"] == invoice_id for i in invoice_page["invoices"]), invoice_page
    _, download = jcall("GET", INVOICE + f"/v1/invoices/{invoice_id}/download-url", headers=auth(customer))
    assert download["downloadUrl"].startswith("http"), download
    # Quarantine edge: valid size/sha but wrong magic bytes.
    bad_bytes = b"NOT-A-PDF-PAYLOAD"
    bad_sha = hashlib.sha256(bad_bytes).hexdigest()
    _, bad_upload = jcall("POST", INVOICE + "/v1/invoices/upload-requests", body={
        "orderId": order_id, "fileName": "bad.pdf", "contentType": "application/pdf",
        "sizeBytes": len(bad_bytes), "sha256": bad_sha},
        headers={**auth(customer), "Content-Type": "application/json",
                 "Idempotency-Key": "e2e-invoice-bad"})
    request("PUT", bad_upload["uploadUrl"], body=bad_bytes,
            headers={"Content-Type": "application/pdf"}, expected=(200,))
    _, quarantined = jcall("POST", INVOICE + f"/v1/invoices/{bad_upload['invoiceId']}/complete",
                           headers={**auth(customer), "Idempotency-Key": "e2e-invoice-bad-complete"})
    assert quarantined["status"] == "QUARANTINED" and quarantined["failureReason"] == "MAGIC_BYTES_MISMATCH", quarantined
    ok("invoice live order-ref accept/reject/owner-mismatch + MinIO upload/process + quarantine + IDOR")

    # --- wait for Kafka outbox relays + audit/notification consumers ---
    wait_until("order outbox placed+confirmed+failed published",
               lambda: psql("orders", "SELECT count(*) FROM outbox WHERE published_at IS NULL") == "0")
    wait_until("inventory outbox published",
               lambda: psql("inventory", "SELECT count(*) FROM outbox WHERE published_at IS NULL") == "0")
    wait_until("payment outbox published",
               lambda: psql("payments", "SELECT count(*) FROM outbox WHERE published_at IS NULL") == "0")
    wait_until("invoice outbox published",
               lambda: psql("invoices", "SELECT count(*) FROM outbox WHERE published_at IS NULL") == "0")
    wait_until("notification outbox published",
               lambda: psql("notifications", "SELECT count(*) FROM outbox WHERE published_at IS NULL") == "0")

    _, records_page = jcall("GET", AUDIT + "/v1/audit/records?limit=200", headers=auth(customer))
    observed_types = set()

    def audit_has(aggregate_id, event_type):
        _, page = jcall("GET", AUDIT + f"/v1/audit/records?aggregateId={aggregate_id}&limit=100",
                        headers=auth(customer))
        return any(r["eventType"] == event_type for r in page["records"])

    wait_until("audit consumed catalog.product.created.v1",
               lambda: audit_has(product_id, "catalog.product.created.v1"))
    wait_until("audit consumed inventory.stock.adjusted.v1",
               lambda: audit_has("SKU-E2E-1", "inventory.stock.adjusted.v1"))
    wait_until("audit consumed inventory.stock.reserved.v1",
               lambda: audit_has(reservation_id, "inventory.stock.reserved.v1"))
    wait_until("audit consumed orders.order.placed.v1",
               lambda: audit_has(order_id, "orders.order.placed.v1"))
    wait_until("audit consumed orders.order.confirmed.v1",
               lambda: audit_has(order_id, "orders.order.confirmed.v1"))
    wait_until("audit consumed orders.order.failed.v1",
               lambda: audit_has(failed_order_id, "orders.order.failed.v1"))
    wait_until("audit consumed payments.payment.authorized.v1",
               lambda: audit_has(payment_id, "payments.payment.authorized.v1"))
    wait_until("audit consumed payments.payment.captured.v1",
               lambda: audit_has(payment_id, "payments.payment.captured.v1"))
    wait_until("audit consumed invoices.invoice.upload_requested.v1",
               lambda: audit_has(invoice_id, "invoices.invoice.upload_requested.v1"))
    wait_until("audit consumed invoices.invoice.processed.v1",
               lambda: audit_has(invoice_id, "invoices.invoice.processed.v1"))
    wait_until("audit consumed invoices.invoice.failed.v1",
               lambda: audit_has(bad_upload["invoiceId"], "invoices.invoice.failed.v1"))
    wait_until("audit consumed notifications.notification.sent.v1",
               lambda: any(r["eventType"] == "notifications.notification.sent.v1"
                           for r in jcall("GET", AUDIT + "/v1/audit/records?eventType=notifications.notification.sent.v1&limit=50",
                                          headers=auth(customer))[1]["records"]))
    ok("outbox relays published and audit consumer ingested all business event types")

    # --- notification ---
    def notification_ready():
        _, page = jcall("GET", NOTIFICATION + "/v1/notifications?limit=100", headers=auth(customer))
        return next((n for n in page["notifications"]
                     if n["eventType"] == "orders.order.confirmed.v1"
                     and n["aggregateId"] == order_id and n["status"] == "SENT"), None)

    notification = wait_until("notification consumer sent ORDER_CONFIRMED", notification_ready)
    _, raw_notifications = request("GET", NOTIFICATION + "/v1/notifications?limit=100",
                                   headers=auth(customer), expected=(200,))
    assert "@example.invalid" not in raw_notifications, "raw email leaked in notification response"
    _, one = jcall("GET", NOTIFICATION + "/v1/notifications/" + notification["notificationId"],
                   headers=auth(customer))
    assert one["templateRef"] == "ORDER_CONFIRMED", one
    request("GET", NOTIFICATION + "/v1/notifications/" + notification["notificationId"],
            headers=auth(limited), expected=(403,))
    ok("notification ORDER_CONFIRMED SENT via consumer + detail + no raw email/PII + scope denial")

    # --- audit detail + read-only boundary ---
    _, audit_detail = jcall("GET", AUDIT + "/v1/audit/records/" +
                            jcall("GET", AUDIT + "/v1/audit/records?eventType=orders.order.confirmed.v1&aggregateId="
                                  + order_id, headers=auth(customer))[1]["records"][0]["recordId"],
                            headers=auth(customer))
    assert audit_detail["aggregateId"] == order_id, audit_detail
    request("POST", AUDIT + "/v1/audit/records", body={"x": 1},
            headers={**auth(customer), "Content-Type": "application/json"}, expected=(403,))
    ok("audit detail read + read-only HTTP write denial")

    # --- event envelope schema compatibility validation from committed contracts ---
    subjects_doc = json.loads((ROOT_DIR / "contracts/subjects.json").read_text())
    by_event = {s["eventType"]: s for s in subjects_doc["subjects"]}
    schemas = {}
    for event_type, entry in by_event.items():
        schemas[event_type] = json.loads((ROOT_DIR / "contracts" / entry["schemaFile"]).read_text())

    def validate(instance, schema, path="$"):
        if "const" in schema and instance != schema["const"]:
            raise AssertionError(f"{path}: expected const {schema['const']!r}, got {instance!r}")
        if "enum" in schema and instance not in schema["enum"]:
            raise AssertionError(f"{path}: not in enum {schema['enum']}")
        expected_type = schema.get("type")
        if expected_type:
            types = expected_type if isinstance(expected_type, list) else [expected_type]
            matches = False
            for t in types:
                if t == "object" and isinstance(instance, dict):
                    matches = True
                elif t == "array" and isinstance(instance, list):
                    matches = True
                elif t == "string" and isinstance(instance, str):
                    matches = True
                elif t == "integer" and isinstance(instance, int) and not isinstance(instance, bool):
                    matches = True
                elif t == "number" and isinstance(instance, (int, float)) and not isinstance(instance, bool):
                    matches = True
                elif t == "boolean" and isinstance(instance, bool):
                    matches = True
                elif t == "null" and instance is None:
                    matches = True
            if not matches and not (set(types) <= {"string", "null"} and instance is None):
                raise AssertionError(f"{path}: expected type {types}, got {type(instance).__name__}")
        if isinstance(instance, dict):
            for field in schema.get("required", []):
                if field not in instance:
                    raise AssertionError(f"{path}: missing required field {field}")
            for field, subschema in schema.get("properties", {}).items():
                if field in instance:
                    validate(instance[field], subschema, f"{path}.{field}")
        if isinstance(instance, list) and "items" in schema:
            for idx, item in enumerate(instance):
                validate(item, schema["items"], f"{path}[{idx}]")

    _, all_records_page = jcall("GET", AUDIT + "/v1/audit/records?limit=200", headers=auth(customer))
    for record in all_records_page["records"]:
        event_type = record["eventType"]
        assert event_type in schemas, f"unknown eventType in audit: {event_type}"
        envelope = {
            "eventId": record["eventId"], "eventType": event_type,
            "eventVersion": record["eventVersion"], "occurredAt": record["occurredAt"],
            "producer": record["producer"], "aggregateType": record["aggregateType"],
            "aggregateId": record["aggregateId"], "correlationId": record["correlationId"],
            "causationId": record["causationId"], "traceparent": record["traceparent"],
            "schemaSubject": record["schemaSubject"], "payload": record["payload"],
        }
        validate(envelope, schemas[event_type], event_type)
        observed_types.add(event_type)
    required_types = {
        "catalog.product.created.v1", "inventory.stock.adjusted.v1", "inventory.stock.reserved.v1",
        "orders.order.placed.v1", "orders.order.confirmed.v1", "orders.order.failed.v1",
        "payments.payment.authorized.v1", "payments.payment.captured.v1",
        "invoices.invoice.upload_requested.v1", "invoices.invoice.processed.v1",
        "invoices.invoice.failed.v1", "notifications.notification.sent.v1",
    }
    assert required_types <= observed_types, required_types - observed_types
    ok(f"audit event envelopes validated against committed JSON Schemas ({len(observed_types)} event types)")

    # --- analytics read-only API ---
    _, sales = jcall("GET", ANALYTICS + "/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=USD",
                     headers=auth(customer))
    assert sales["totalOrderCount"] == 4 and sales["totalGrossMinor"] == 9900, sales
    _, rate = jcall("GET", ANALYTICS + "/v1/analytics/order-rate?from=2026-12-15T12:00:00Z&to=2026-12-15T12:01:00Z",
                    headers=auth(customer))
    assert rate["totalOrderCount"] == 3, rate
    _, failures = jcall("GET", ANALYTICS + "/v1/analytics/failures?from=2026-12-15&to=2026-12-15&source=payment",
                        headers=auth(customer))
    assert failures["totalFailures"] == 2, failures
    request("GET", ANALYTICS + "/v1/analytics/sales-summary?from=bad&to=2026-12-15&currency=USD",
            headers=auth(customer), expected=(400,))
    request("POST", ANALYTICS + "/v1/analytics/sales-summary", body={},
            headers={**auth(customer), "Content-Type": "application/json"}, expected=(403,))
    ok("analytics read-only queries + validation 400 + write denial 403")

    # --- contract validator ---
    subprocess.run([str(ROOT_DIR / "scripts/verify-contracts.sh")], check=True)
    ok("contracts validator passed (8 OpenAPI / 21 JSON schemas / 8 AsyncAPI)")

    print(f"\nOK: {len(checks)} E2E check groups passed across all eight services")


if __name__ == "__main__":
    main()
