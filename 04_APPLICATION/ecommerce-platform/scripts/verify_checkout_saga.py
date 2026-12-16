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
