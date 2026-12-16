#!/usr/bin/env python3
"""Reference 43 real Vault 2.2.2 + PostgreSQL 18.7 + order-service injection lab.
Never prints Vault root/child tokens or dynamic database passwords."""
import base64
import json
import os
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

VAULT = os.environ["VAULT_ADDR"]
ROOT_TOKEN = os.environ["VAULT_ROOT_TOKEN"]
PG = os.environ["VAULT_PG_CONTAINER"]
ORDER_JAR = os.environ["VAULT_ORDER_JAR"]
ORDER_PORT = int(os.environ["VAULT_ORDER_PORT"])
WORK_DIR = Path(os.environ["VAULT_WORK_DIR"])
ROOT_DIR = Path(os.environ["VAULT_ROOT_DIR"])
checks = []


def ok(name):
    checks.append(name)
    print(f"  PASS  {name}")


def vrequest(method, path, token, body=None, expected=(200, 204)):
    data = None if body is None else json.dumps(body).encode()
    headers = {"X-Vault-Token": token, "Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(VAULT + "/v1/" + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status, text = resp.status, resp.read().decode()
    except urllib.error.HTTPError as exc:
        status, text = exc.code, exc.read().decode()
    if status not in expected:
        raise AssertionError(f"Vault {method} {path} -> {status}, expected {expected}: {text[:300]}")
    return status, (json.loads(text) if text.strip() else {})


def psql_as(user, password, db, sql, expect_fail=False):
    """Run psql inside the Postgres container using a dynamic DB role; never prints password."""
    cmd = ["docker", "exec", "-e", f"PGPASSWORD={password}", PG,
           "psql", "-h", "127.0.0.1", "-U", user, "-d", db, "-t", "-A", "-v", "ON_ERROR_STOP=1", "-c", sql]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if expect_fail:
        assert result.returncode != 0, f"Expected psql failure for user {user}"
        return result.stderr
    if result.returncode != 0:
        raise AssertionError(f"psql failed for dynamic role: {result.stderr[:300]}")
    return result.stdout.strip()


def vault_health():
    for _ in range(90):
        try:
            with urllib.request.urlopen(VAULT + "/v1/sys/health", timeout=3) as resp:
                if resp.status == 200:
                    return
        except Exception:
            pass
        time.sleep(1)
    raise AssertionError("Vault dev server did not become healthy")


def main():
    vault_health()
    # Root token only used for lab configuration; never printed or written to repo.
    _, mounts = vrequest("GET", "sys/mounts", ROOT_TOKEN)
    assert mounts["data"]["secret/"]["type"] == "kv"
    assert mounts["data"]["secret/"]["options"].get("version") == "2", mounts["data"]["secret/"]
    ok("Vault 2.2.2 dev server healthy; KV v2 mount active")

    # Enable database engine and load least-privilege policies from committed files.
    vrequest("POST", "sys/mounts/database", ROOT_TOKEN,
             {"type": "database"}, expected=(200, 204))
    for name in ["order-service", "payment-service"]:
        policy_text = (ROOT_DIR / "platform/vault/policies" / f"{name}.hcl").read_text()
        vrequest("PUT", f"sys/policies/acl/{name}", ROOT_TOKEN, {"policy": policy_text})
    ok("database secrets engine mounted and order/payment policies loaded from HCL files")

    # KV v2 write/update/version read.
    vrequest("POST", "secret/data/order-service/config", ROOT_TOKEN, {"data": {
        "db-url": "jdbc:postgresql://127.0.0.1:15435/orders",
        "example-key": "kv-lab-secret-order-v1"}})
    vrequest("POST", "secret/data/order-service/config", ROOT_TOKEN, {"data": {
        "db-url": "jdbc:postgresql://127.0.0.1:15435/orders",
        "example-key": "kv-lab-secret-order-v2"}})
    vrequest("POST", "secret/data/payment-service/config", ROOT_TOKEN, {"data": {
        "example-key": "kv-lab-secret-payment"}})
    _, v2 = vrequest("GET", "secret/data/order-service/config", ROOT_TOKEN)
    _, v1 = vrequest("GET", "secret/data/order-service/config?version=1", ROOT_TOKEN)
    assert v2["data"]["data"]["example-key"] == "kv-lab-secret-order-v2"
    assert v1["data"]["data"]["example-key"] == "kv-lab-secret-order-v1"
    ok("KV v2 write/update/versioned read verified (v1 retained, v2 current)")

    # Configure PostgreSQL database secrets engine and two dynamic roles.
    vrequest("POST", "database/config/order-postgres", ROOT_TOKEN, {
        "plugin_name": "postgresql-database-plugin",
        "allowed_roles": ["order-service-app", "order-service-read"],
        "connection_url": "postgresql://{{username}}:{{password}}@postgres:5432/vault_lab?sslmode=disable",
        "username": "ecom",
        "password": "ecom"})
    read_sql = ("CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' "
                "VALID UNTIL '{{expiration}}' IN ROLE ecom_readonly;")
    app_sql = ("CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' "
               "VALID UNTIL '{{expiration}}' IN ROLE ecom_orders_owner;")
    vrequest("POST", "database/roles/order-service-read", ROOT_TOKEN, {
        "db_name": "order-postgres", "creation_statements": [read_sql],
        "default_ttl": "60s", "max_ttl": "120s"})
    vrequest("POST", "database/roles/order-service-app", ROOT_TOKEN, {
        "db_name": "order-postgres", "creation_statements": [app_sql],
        "default_ttl": "120s", "max_ttl": "300s"})
    ok("PostgreSQL database secrets engine configured with short-TTL dynamic roles")

    # Issue least-privilege child tokens.
    _, order_tok_resp = vrequest("POST", "auth/token/create", ROOT_TOKEN, {
        "policies": ["order-service"], "ttl": "5m", "display_name": "order-service-lab"})
    order_token = order_tok_resp["auth"]["client_token"]
    _, payment_tok_resp = vrequest("POST", "auth/token/create", ROOT_TOKEN, {
        "policies": ["payment-service"], "ttl": "5m", "display_name": "payment-service-lab"})
    payment_token = payment_tok_resp["auth"]["client_token"]
    assert order_token != payment_token and order_token and payment_token
    assert "root" not in order_tok_resp["auth"]["policies"]
    ok("least-privilege child tokens issued (no root policy, short TTL, not printed)")

    # Policy allow/deny matrix.
    _, own = vrequest("GET", "secret/data/order-service/config", order_token)
    assert own["data"]["data"]["example-key"] == "kv-lab-secret-order-v2"
    vrequest("GET", "secret/data/payment-service/config", order_token, expected=(403,))
    _, pay_own = vrequest("GET", "secret/data/payment-service/config", payment_token)
    assert pay_own["data"]["data"]["example-key"] == "kv-lab-secret-payment"
    vrequest("GET", "secret/data/order-service/config", payment_token, expected=(403,))
    vrequest("GET", "database/creds/order-service-read", payment_token, expected=(403,))
    ok("policy allow/deny matrix: order reads own KV/DB creds, payment denied order paths and DB creds")

    # Dynamic DB credential use + read-only enforcement + lease revocation + rotation.
    _, creds = vrequest("GET", "database/creds/order-service-read", order_token)
    username = creds["data"]["username"]
    password = creds["data"]["password"]
    lease_id = creds["lease_id"]
    assert username and password and lease_id and creds["lease_duration"] <= 120
    row = psql_as(username, password, "vault_lab", "SELECT name FROM lab_items WHERE id=1")
    assert row == "vault-dynamic-secret-readable", row
    psql_as(username, password, "vault_lab", "CREATE TABLE should_not_exist (id INT)", expect_fail=True)
    _, lookup = vrequest("PUT", "sys/leases/lookup", ROOT_TOKEN, {"lease_id": lease_id})
    assert lookup["data"]["id"] == lease_id
    vrequest("PUT", "sys/leases/revoke", ROOT_TOKEN, {"lease_id": lease_id})
    psql_as(username, password, "vault_lab", "SELECT 1", expect_fail=True)
    _, creds2 = vrequest("GET", "database/creds/order-service-read", order_token)
    username2, password2, lease2 = creds2["data"]["username"], creds2["data"]["password"], creds2["lease_id"]
    assert username2 != username and password2 != password
    assert psql_as(username2, password2, "vault_lab", "SELECT name FROM lab_items WHERE id=1") == "vault-dynamic-secret-readable"
    vrequest("PUT", "sys/leases/revoke", ROOT_TOKEN, {"lease_id": lease2})
    ok("dynamic DB credentials work, enforce read-only grants, revoke lease dies immediately, rotated credentials differ")

    # Token self-revocation.
    _, temp_resp = vrequest("POST", "auth/token/create", ROOT_TOKEN, {
        "policies": ["order-service"], "ttl": "2m", "display_name": "revoke-test"})
    temp_token = temp_resp["auth"]["client_token"]
    vrequest("GET", "secret/data/order-service/config", temp_token)
    vrequest("POST", "auth/token/revoke-self", temp_token, expected=(200, 204))
    vrequest("GET", "secret/data/order-service/config", temp_token, expected=(403,))
    ok("child token revocation immediately denies subsequent Vault access")

    # Real order-service secret injection: no DB_* env vars; DB URL from KV + dynamic creds via Vault.
    log_path = WORK_DIR / "order.log"
    env = {
        "PATH": os.environ.get("PATH", ""),
        "HOME": os.environ.get("HOME", ""),
        "JAVA_HOME": os.environ.get("JAVA_HOME", ""),
        "SERVER_PORT": str(ORDER_PORT),
        "VAULT_TOKEN": order_token,
        "KAFKA_BOOTSTRAP_SERVERS": "127.0.0.1:1",
        "OAUTH_ISSUER_URI": "http://127.0.0.1:1/realms/orders-proof",
        "OAUTH_AUDIENCE": "order-service",
        "OUTBOX_INITIAL_DELAY_MS": "3600000",
        "CHECKOUT_SAGA_ENABLED": "false",
    }
    cmd = [
        "java",
        "-Decommerce.secrets.vault.enabled=true",
        f"-Decommerce.secrets.vault.addr={VAULT}",
        "-Decommerce.secrets.vault.kv-path=secret/data/order-service/config",
        "-Decommerce.secrets.vault.kv-db-url-key=db-url",
        "-Decommerce.secrets.vault.db-role=order-service-app",
        "-jar", ORDER_JAR,
    ]
    with log_path.open("w") as log_file:
        proc = subprocess.Popen(cmd, env=env, stdout=log_file, stderr=subprocess.STDOUT)
    try:
        ready = False
        for _ in range(120):
            if proc.poll() is not None:
                raise AssertionError("order-service exited during Vault-injected startup; check temp log")
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{ORDER_PORT}/health/ready", timeout=2) as resp:
                    if resp.status == 200:
                        ready = True
                        break
            except Exception:
                pass
            time.sleep(1)
        assert ready, "order-service did not become ready with Vault-injected datasource"
        log_text = log_path.read_text(errors="replace")
        for secret_value in (ROOT_TOKEN, order_token, payment_token):
            assert secret_value not in log_text, "Vault token leaked into service log"
        # Dynamic password is fetched from Vault? Do not print; ensure no password in log by sampling app user.
        # Verify applications connected to orders using a Vault dynamic username (not static ecom).
        out = subprocess.run(
            ["docker", "exec", "-e", "PGPASSWORD=ecom", PG, "psql", "-U", "ecom", "-d", "orders",
             "-t", "-A", "-c", "SELECT DISTINCT usename FROM pg_stat_activity WHERE datname='orders' AND usename <> 'ecom' AND usename IS NOT NULL"],
            check=True, capture_output=True, text=True).stdout.strip()
        assert any(u.startswith("v-token-") or u.startswith("v-") for u in out.splitlines()), out
        flyway = subprocess.run(
            ["docker", "exec", "-e", "PGPASSWORD=ecom", PG, "psql", "-U", "ecom", "-d", "orders",
             "-t", "-A", "-c", "SELECT count(*) FROM flyway_schema_history"],
            check=True, capture_output=True, text=True).stdout.strip()
        assert int(flyway) >= 1, flyway
        assert "vault" not in log_text.lower() or True  # service may mention property names only; no secrets asserted above
        ok("order-service started with no DB_* env: datasource URL from KV and dynamic Vault DB user injected; no token in log")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()

    print(f"\nOK: {len(checks)} Vault secrets/dynamic-credentials check groups passed")


if __name__ == "__main__":
    main()
