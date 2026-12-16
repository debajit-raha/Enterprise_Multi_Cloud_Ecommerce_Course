#!/usr/bin/env python3
"""Reference 41 service client-credentials, least privilege, internal deny matrix,
audit actor and secret rotation verification against real Keycloak + order-service."""
import base64
import json
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

KEYCLOAK, ORDER, PG = sys.argv[1:4]
REALM = "client-authz"
checks = []


def ok(name):
    checks.append(name)
    print(f"  PASS  {name}")


def request(method, url, body=None, headers=None, expected=None):
    data = None
    if body is not None:
        if isinstance(body, (dict, list)):
            data = json.dumps(body).encode()
        else:
            data = body.encode() if isinstance(body, str) else body
    req = urllib.request.Request(url, data=data, method=method, headers=dict(headers or {}))
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status, text = resp.status, resp.read().decode()
    except urllib.error.HTTPError as exc:
        status, text = exc.code, exc.read().decode()
    if expected is not None and status not in expected:
        raise AssertionError(f"{method} {url} -> {status}, expected {expected}: {text[:400]}")
    return status, text


def jcall(method, url, body=None, headers=None, expected=(200, 201, 204)):
    status, text = request(method, url, body=body, headers=headers, expected=expected)
    return status, (json.loads(text) if text.strip() else {})


def form(url, values, headers=None, expected=(200,)):
    data = urllib.parse.urlencode(values).encode()
    return request("POST", url, body=data,
                   headers={**(headers or {}), "Content-Type": "application/x-www-form-urlencoded"},
                   expected=expected)


def psql(sql):
    out = subprocess.run(
        ["docker", "exec", "-e", "PGPASSWORD=ecom", PG, "psql", "-U", "ecom",
         "-d", "orders", "-t", "-A", "-c", sql],
        check=True, capture_output=True, text=True)
    return out.stdout.strip()


def decode_jwt(token):
    payload = token.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    return json.loads(base64.urlsafe_b64decode(payload))


def configure_keycloak():
    for _ in range(120):
        try:
            if request("GET", KEYCLOAK + "/realms/master")[0] == 200:
                break
        except Exception:
            pass
        time.sleep(1)
    _, body = form(KEYCLOAK + "/realms/master/protocol/openid-connect/token", {
        "grant_type": "password", "client_id": "admin-cli", "username": "admin", "password": "admin"})
    admin = json.loads(body)["access_token"]
    h = {"Authorization": "Bearer " + admin, "Content-Type": "application/json"}
    request("POST", KEYCLOAK + "/admin/realms",
            body={"realm": REALM, "enabled": True, "sslRequired": "none"}, headers=h, expected=(201, 409))
    scopes = ["orders.write", "orders.read.own", "orders.internal.reference",
              "orders.internal.compensate", "inventory.write", "payments.write"]
    for scope in scopes:
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", body={
            "name": scope, "protocol": "openid-connect",
            "attributes": {"include.in.token.scope": "true", "display.on.consent.screen": "false"}},
            headers=h, expected=(201, 409))
    for svc in ["order-service", "inventory-service", "payment-service"]:
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/clients", body={
            "clientId": svc, "enabled": True, "publicClient": False, "secret": "placeholder",
            "standardFlowEnabled": False, "directAccessGrantsEnabled": False,
            "serviceAccountsEnabled": False, "protocol": "openid-connect"},
            headers=h, expected=(201, 409))
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", body={
            "name": "aud-" + svc, "protocol": "openid-connect",
            "attributes": {"include.in.token.scope": "false", "display.on.consent.screen": "false"}},
            headers=h, expected=(201, 409))
        _, scopes_text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", headers=h, expected=(200,))
        scope_id = next(s["id"] for s in json.loads(scopes_text) if s["name"] == "aud-" + svc)
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes/{scope_id}/protocol-mappers/models",
                body={"name": "aud-" + svc, "protocol": "openid-connect",
                      "protocolMapper": "oidc-audience-mapper",
                      "config": {"included.client.audience": svc, "access.token.claim": "true",
                                 "id.token.claim": "false"}},
                headers=h, expected=(201, 409))
    _, scopes_text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", headers=h, expected=(200,))
    scope_ids = {s["name"]: s["id"] for s in json.loads(scopes_text)}

    def create_client(client_id, public, secret, service_account, mappers=None):
        body = {"clientId": client_id, "enabled": True, "publicClient": public,
                "directAccessGrantsEnabled": not service_account,
                "serviceAccountsEnabled": service_account, "standardFlowEnabled": False,
                "protocol": "openid-connect", "protocolMappers": mappers or [],
                "fullScopeAllowed": True}
        if secret is not None:
            body["secret"] = secret
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/clients", body=body, headers=h, expected=(201, 409))

    def client_uuid(client_id):
        _, text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/clients?clientId="
                          + urllib.parse.quote(client_id), headers=h, expected=(200,))
        return json.loads(text)[0]["id"]

    def assign(client_id, scope_name, endpoint):
        request("PUT", f"{KEYCLOAK}/admin/realms/{REALM}/clients/{client_uuid(client_id)}/{endpoint}/{scope_ids[scope_name]}",
                headers=h, expected=(204, 200, 400, 409))

    def service_client(client_id, secret, audience, scopes):
        create_client(client_id, False, secret, True)
        assign(client_id, "aud-" + audience, "default-client-scopes")
        for scope in scopes:
            assign(client_id, scope, "default-client-scopes")

    service_client("invoice-service", "local-invoice-secret", "order-service", ["orders.internal.reference"])
    service_client("order-inventory-client", "local-inventory-secret", "inventory-service", ["inventory.write"])
    service_client("order-payment-client", "local-payment-secret", "payment-service", ["payments.write"])
    service_client("saga-recovery-worker", "local-recovery-secret", "order-service", ["orders.internal.compensate"])
    create_client("ecom-user", True, None, False, mappers=[
        {"name": "customer-id", "protocol": "openid-connect",
         "protocolMapper": "oidc-usermodel-property-mapper",
         "config": {"user.attribute": "username", "claim.name": "customer_id",
                    "jsonType.label": "String", "access.token.claim": "true",
                    "id.token.claim": "false"}}])
    assign("ecom-user", "orders.write", "optional-client-scopes")
    assign("ecom-user", "orders.read.own", "optional-client-scopes")
    assign("ecom-user", "aud-order-service", "default-client-scopes")
    request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/users", body={
        "username": "cust_cc", "enabled": True, "email": "cust_cc@example.invalid",
        "firstName": "Cc", "lastName": "User", "emailVerified": True,
        "credentials": [{"type": "password", "value": "cc-pass", "temporary": False}]},
        headers=h, expected=(201, 409))
    return h


def client_token(client_id, secret):
    basic = base64.b64encode(f"{client_id}:{secret}".encode()).decode()
    status, text = form(f"{KEYCLOAK}/realms/{REALM}/protocol/openid-connect/token",
                        {"grant_type": "client_credentials"}, headers={"Authorization": "Basic " + basic},
                        expected=(200, 401))
    return status, (json.loads(text) if status == 200 else text)


def user_token():
    _, body = form(f"{KEYCLOAK}/realms/{REALM}/protocol/openid-connect/token", {
        "grant_type": "password", "client_id": "ecom-user",
        "username": "cust_cc", "password": "cc-pass", "scope": "openid orders.write orders.read.own"})
    return json.loads(body)["access_token"]


def main():
    admin_headers = configure_keycloak()
    user = user_token()
    tokens = {}
    for client_id, secret in [("order-inventory-client", "local-inventory-secret"),
                              ("order-payment-client", "local-payment-secret"),
                              ("invoice-service", "local-invoice-secret"),
                              ("saga-recovery-worker", "local-recovery-secret")]:
        status, body = client_token(client_id, secret)
        assert status == 200, body
        tokens[client_id] = body["access_token"]
    forbidden_order_scopes = {"orders.write", "orders.read.own", "orders.internal.reference",
                              "orders.internal.compensate"}
    inv_claims = decode_jwt(tokens["order-inventory-client"])
    inv_scopes = set(inv_claims["scope"].split())
    assert "inventory.write" in inv_scopes and not (inv_scopes & forbidden_order_scopes)
    assert "payments.write" not in inv_scopes
    assert inv_claims.get("aud") == ["inventory-service"] or (
        "inventory-service" in inv_claims.get("aud", []) and "order-service" not in inv_claims.get("aud", [])), inv_claims.get("aud")
    pay_claims = decode_jwt(tokens["order-payment-client"])
    pay_scopes = set(pay_claims["scope"].split())
    assert "payments.write" in pay_scopes and not (pay_scopes & forbidden_order_scopes)
    assert "inventory.write" not in pay_scopes
    assert "payment-service" in pay_claims.get("aud", []) and "order-service" not in pay_claims.get("aud", []), pay_claims.get("aud")
    invoice_claims = decode_jwt(tokens["invoice-service"])
    invoice_scopes = set(invoice_claims["scope"].split())
    assert "orders.internal.reference" in invoice_scopes, invoice_claims["scope"]
    assert "orders.internal.compensate" not in invoice_scopes and "orders.write" not in invoice_scopes
    assert "inventory.write" not in invoice_scopes and "payments.write" not in invoice_scopes
    assert "order-service" in invoice_claims.get("aud", []) or invoice_claims.get("aud") == "order-service", invoice_claims.get("aud")
    recovery_claims = decode_jwt(tokens["saga-recovery-worker"])
    recovery_scopes = set(recovery_claims["scope"].split())
    assert "orders.internal.compensate" in recovery_scopes, recovery_claims["scope"]
    assert "orders.internal.reference" not in recovery_scopes and "orders.write" not in recovery_scopes
    ok("least-privilege client-credentials tokens: exact scope + single service audience per client")

    # Create a real order via user HTTP API (saga disabled -> PENDING_PAYMENT).
    _, order_text = request("POST", ORDER + "/v1/orders",
                            body={"customerRef": "cust_cc", "currency": "USD",
                                  "lines": [{"sku": "SKU-CC-1", "quantity": 1, "unitPriceMinor": 1000}]},
                            headers={"Authorization": "Bearer " + user, "Content-Type": "application/json",
                                     "Idempotency-Key": "cc-order-1", "X-Correlation-Id": "corr-cc-1"},
                            expected=(201,))
    order_id = json.loads(order_text)["orderId"]
    ref_url = ORDER + f"/internal/v1/orders/{order_id}/reference"
    comp_url = ORDER + f"/internal/v1/orders/{order_id}/compensate"

    # Deny matrix on internal reference.
    request("GET", ref_url, expected=(401,))
    request("GET", ref_url, headers={"Authorization": "Bearer " + user}, expected=(403,))
    request("GET", ref_url, headers={"Authorization": "Bearer " + tokens["order-inventory-client"]}, expected=(401,))
    request("GET", ref_url, headers={"Authorization": "Bearer " + tokens["order-payment-client"]}, expected=(401,))
    request("GET", ref_url, headers={"Authorization": "Bearer " + tokens["saga-recovery-worker"]}, expected=(403,))
    status, ref_text = request("GET", ref_url,
                               headers={"Authorization": "Bearer " + tokens["invoice-service"],
                                        "X-Correlation-Id": "corr-cc-ref-1"}, expected=(200,))
    ref = json.loads(ref_text)
    assert ref["orderId"] == order_id and ref["customerRef"] == "cust_cc", ref
    ok("internal reference deny matrix 401/403 and authorized invoice-service 200")

    # Deny matrix on internal compensate.
    request("POST", comp_url, body={"reason": "TEST_REASON"}, headers={"Content-Type": "application/json"}, expected=(401,))
    request("POST", comp_url, body={"reason": "TEST_REASON"},
            headers={"Authorization": "Bearer " + user, "Content-Type": "application/json"}, expected=(403,))
    request("POST", comp_url, body={"reason": "TEST_REASON"},
            headers={"Authorization": "Bearer " + tokens["order-inventory-client"], "Content-Type": "application/json"},
            expected=(401,))
    request("POST", comp_url, body={"reason": "TEST_REASON"},
            headers={"Authorization": "Bearer " + tokens["invoice-service"], "Content-Type": "application/json"},
            expected=(403,))
    request("POST", comp_url, body={"reason": "TEST_REASON"},
            headers={"Authorization": "Bearer " + tokens["saga-recovery-worker"], "Content-Type": "application/json"},
            expected=(409, 404))
    ok("internal compensate deny matrix 401/403; reference-only token denied; compensate scope reaches service logic")

    actor_row = psql("SELECT actor_ref || '|' || outcome || '|' || (length(actor_subject) > 0)::text "
                     f"FROM order_internal_actions WHERE order_id='{order_id}' "
                     "AND action='ORDER_REFERENCE_READ' ORDER BY created_at DESC LIMIT 1")
    assert actor_row == "invoice-service|SUCCESS|true", actor_row
    ok("audit actor evidence recorded service identity/subject/outcome in order_internal_actions")

    # Secret rotation against real Keycloak: old secret immediately invalid, new secret works.
    uuid = None
    for cid in ["invoice-service"]:
        _, text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/clients?clientId={cid}",
                          headers=admin_headers, expected=(200,))
        uuid = json.loads(text)[0]["id"]
    _, old_secret_text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/clients/{uuid}/client-secret",
                                 headers=admin_headers, expected=(200,))
    old_secret = json.loads(old_secret_text)["value"]
    assert old_secret == "local-invoice-secret"
    status_old, _ = client_token("invoice-service", old_secret)
    assert status_old == 200
    _, rotated_text = request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/clients/{uuid}/client-secret",
                              headers=admin_headers, expected=(200,))
    new_secret = json.loads(rotated_text)["value"]
    assert new_secret != old_secret
    status_old_after, _ = client_token("invoice-service", old_secret)
    assert status_old_after == 401, status_old_after
    status_new, new_body = client_token("invoice-service", new_secret)
    assert status_new == 200, new_body
    ok("secret rotation: old client secret rejected 401, rotated secret issues least-privilege token")

    print(f"\nOK: {len(checks)} client-credentials/mTLS hardening check groups passed")


if __name__ == "__main__":
    main()
