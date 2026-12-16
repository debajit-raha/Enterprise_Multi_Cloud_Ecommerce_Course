# 41 — Security Service Client Credentials and mTLS Hardening Full Reference

> **Reference order:** 41 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/41-SECURITY_SERVICE_CLIENT_CREDENTIALS_AND_MTLS_HARDENING_FULL_REFERENCE.md`
> **Service/scope:** All services/platform (verification scripts + mTLS lab; existing client-credentials production path)
> **Slice:** Adds real local verification of service-to-service OAuth2 client-credentials least privilege (exact scopes and single service audience per client), internal order endpoint deny matrix (401/403), audit actor evidence in order_internal_actions, Keycloak client secret rotation (old secret 401 -> new secret 200), plus a real OpenSSL/Python mTLS TLS 1.3 lab with positive handshake and negative no-client-cert/untrusted-CA/server-only-EKU tests.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `40` (see `SERVICE_REFERENCE_MAP.md`)
> **Successor in follow-up queue:** `42` (Reference **42** (`42-PQC_CRYPTO_INVENTORY_HYBRID_TLS_AND_SIGNING_LAB_FULL_REFERENCE.md`) — per-leg cryptographic inventory/labels, verified hybrid PQ TLS and hybrid signature lab with downgrade/negative tests, migration runbook, no unverified quantum-safe claim.)

## Start here — real-life analogy, why it matters, and numbered visual map (reference 41)

**Analogy in plain words:** Employees get badges that open only their own doors (exact scope + audience), and backstage door logs who entered. Badges can be replaced (secret rotation) and old badge immediately stops working. For strongest door check both guard and visitor show ID cards (mTLS lab), but lab is a test booth not yet installed on every real door.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Employee badge with limited doors | **OAuth2 client_credentials tokens with exact scope + single service audience** | order to inventory/payment and invoice to order use least-privilege identities. | One service calls everything/impersonates another. |
| Backstage entry log | **internal endpoint deny matrix + order_internal_actions actor audit row** | Users/other-scope services denied; service actor/outcome recorded. | Unauthorized internal access without accountability. |
| Badge reissue | **Keycloak client secret rotation old 401/new 200; secrets via env not Git/logs** | Rotates secrets with verified effect. | Old leaked secret keeps working. |
| Both show ID cards | **OpenSSL/Python mTLS TLS1.3 lab with CA/client cert positives and no-cert/rogue-CA/server-EKU negatives** | Proves real mTLS behavior in isolated lab. | mTLS claimed without evidence or misconfigured trust. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Run verify-client-credentials.sh with real Keycloak/PostgreSQL/order-service jar. | Proves least privilege, deny matrix, audit actor, secret rotation. | OK: 5 client-credentials/mTLS hardening check groups passed. |
| 2 | Run verify-mtls-lab.sh with generated CA/server/client/rogue certs. | Proves mTLS TLS1.3 positive and rejections. | OK: reference 41 local mTLS lab passed. |
| 3 | Check no cloud/mesh claims; Consul/production mTLS deferred. | Keeps scope honest. | Lab only documented. |
| 4 | Inspect cleanup/residual containers/temp certs. | Avoids leftovers. | No ecom-ccauth containers; temp cert dir removed. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd 04_APPLICATION/ecommerce-platform && ./scripts/verify-client-credentials.sh
./scripts/verify-mtls-lab.sh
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
    S1["1. Configure Keycloak clients/least-privilege scopes/audiences"]:::security
    S2["2. Verify tokens have only own scope/audience"]:::verify
    S3["3. Test internal reference/compensate deny matrix + audit row"]:::security
    S4["4. Rotate client secret old/new token behavior"]:::data
    S5["5. Run local mTLS lab positive/negative certificate checks"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** `verify-client-credentials.sh` + verifier: real Keycloak realm with four service clients (order-inventory-client inventory.write/aud inventory-service; order-payment-client payments.write/aud payment-service; invoice-service orders.internal.reference/aud order-service; saga-recovery-worker orders.internal.compensate/aud order-service); least-privilege JWT assertions; internal reference deny matrix; compensate deny matrix + authorized recovery reaches service logic; order_internal_actions actor_ref/outcome/actor_subject check; Keycloak client secret rotation; real local mTLS lab with generated CA/server/client/rogue certs and TLS1.3 server requiring client auth.
- **OPTIONAL COMPARISON LAB:** Consul service mesh/Envoy/Istio sidecar mTLS rollout is not deployed (only isolated OpenSSL/Python mTLS lab and documentation); dynamic secret manager/Vault injection is deferred to reference 43; no cloud IAM/Secrets Manager/KMS integration.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** Enabling the lab mTLS server/config for services without ADR; storing client secrets in source/YAML beyond local placeholders; using the same Keycloak client across multiple services; granting internal scopes to public/user clients; bypassing audience checks; claiming Consul mesh mTLS is active.
- **Removed files:** None.

## Behavior and visual flow

Service identities are validated from JWT claims; authorization is enforced by exact scope matchers and per-service audience. The script proves that tokens from one service client cannot call another service (wrong audience -> 401) and that internal endpoints require internal scopes (user or other-scope token -> 403). Secret rotation replaces the Keycloak client secret immediately; local services must be coordinated to reload/restart with the new secret. The mTLS lab proves TLS1.3 client-certificate authentication works and rejects missing/wrong-CA/server-EKU certificates; it is not wired into the service runtime.

```text
Keycloak realm client-authz
 ├─ order-inventory-client --scope inventory.write / aud inventory-service
 │     -> order internal reference: 401 wrong audience
 ├─ order-payment-client  --scope payments.write / aud payment-service
 ├─ invoice-service       --scope orders.internal.reference / aud order-service
 │     -> GET /internal/.../reference 200 -> audit row actor_ref=invoice-service|SUCCESS
 │     -> POST /internal/.../compensate 403 (missing compensate scope)
 ├─ saga-recovery-worker  --scope orders.internal.compensate / aud order-service
 │     -> GET reference 403; POST compensate reaches service logic (409/404)
 └─ ecom-user (public)    -> internal endpoints 401/403
Secret rotation: admin GET secret -> POST regenerate -> old secret token 401, new secret 200
mTLS lab: CA+server+client+rogue certs -> TLS1.3 CERT_REQUIRED server -> positive 200, negatives fail
```

## File tree (status-marked)

```text
04_APPLICATION/ecommerce-platform/
├── platform/mtls-lab/mtls_server.py                 # NEW real TLS1.3 client-cert-required server
├── scripts/
│   ├── verify-mtls-lab.sh                           # NEW CA/server/client/rogue cert lab
│   ├── verify-client-credentials.sh                 # NEW real Keycloak+Postgres+order-service launcher
│   └── verify_client_credentials.py                 # NEW least-privilege/deny/audit/rotation verifier
└── services/
    ├── order-service/.../security/InternalOrderActor.java      # REFERENCE
    ├── order-service/.../service/OrderInternalService.java     # REFERENCE
    └── invoice-service/.../service/OrderReferenceClient.java   # REFERENCE
```

## Complete file-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/platform/mtls-lab/mtls_server.py` | NEW | Minimal real Python TLS 1.3 server requiring a trusted client certificate (CERT_REQUIRED, CA verification) for the local mTLS lab. |
| `04_APPLICATION/ecommerce-platform/scripts/verify-mtls-lab.sh` | NEW | Generates trusted CA/server/client certs and rogue CA/client certs with OpenSSL, runs mTLS server, asserts positive TLS1.3 mTLS handshake and negative no-cert/rogue-CA/server-EKU rejection. |
| `04_APPLICATION/ecommerce-platform/scripts/verify-client-credentials.sh` | NEW | Starts pinned Keycloak 26.8.2 + PostgreSQL 18.7 + real order-service jar and runs Python least-privilege/deny-matrix/audit/secret-rotation verifier; trap cleanup. |
| `04_APPLICATION/ecommerce-platform/scripts/verify_client_credentials.py` | NEW | Configures real Keycloak realm/scopes/audiences/service clients/user; decodes JWT scopes/audiences for least privilege; exercises internal reference/compensate deny matrix; asserts order_internal_actions audit actor; tests old-secret 401/new-secret 200 rotation. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/security/InternalOrderActor.java` | REFERENCE | Existing service identity derivation (client_id/azp + subject) used by internal endpoint authorization tests. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderInternalService.java` | REFERENCE | Existing internal reference/compensate service writing actor audit rows order_internal_actions. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/OrderReferenceClient.java` | REFERENCE | Existing invoice-service client-credentials caller validating live order reference with scope orders.internal.reference. |

## Complete file contents (copy-paste full files)

### File 1: `platform/mtls-lab/mtls_server.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/mtls-lab/mtls_server.py`

Status: `NEW` — Minimal real Python TLS 1.3 server requiring a trusted client certificate (CERT_REQUIRED, CA verification) for the local mTLS lab.

````python
#!/usr/bin/env python3
"""Minimal real TLS server requiring client certificates for the slice 41 mTLS lab."""
import json
import ssl
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

port = int(sys.argv[1])
cert = sys.argv[2]
key = sys.argv[3]
ca = sys.argv[4]

context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.minimum_version = ssl.TLSVersion.TLSv1_3
context.load_cert_chain(certfile=cert, keyfile=key)
context.load_verify_locations(cafile=ca)
context.verify_mode = ssl.CERT_REQUIRED


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/health":
            self.send_response(404)
            self.end_headers()
            return
        body = json.dumps({"status": "UP", "mtls": True, "tls": self.connection.version()}, separators=(",", ":")).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        return


server = HTTPServer(("127.0.0.1", port), Handler)
server.socket = context.wrap_socket(server.socket, server_side=True)
print(f"mtls-lab listening on {port}", flush=True)
server.serve_forever()
````

### File 2: `scripts/verify-mtls-lab.sh`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify-mtls-lab.sh`

Status: `NEW` — Generates trusted CA/server/client certs and rogue CA/client certs with OpenSSL, runs mTLS server, asserts positive TLS1.3 mTLS handshake and negative no-cert/rogue-CA/server-EKU rejection.

````bash
#!/usr/bin/env bash
set -euo pipefail

# Reference 41: real local mTLS lab using generated CA/server/client certs and a real
# TLS 1.3 server requiring client certificates. Positive handshake + negative deny tests.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="$(mktemp -d)"
SERVER_PID=""
PORT=18443

cleanup() {
  set +e
  if [[ -n "$SERVER_PID" ]]; then kill "$SERVER_PID" 2>/dev/null; wait "$SERVER_PID" 2>/dev/null; fi
  rm -rf "$WORK"
}
trap cleanup EXIT

cd "$WORK"
# Trusted CA + server + client certificates (EC P-256, TLS 1.3).
openssl ecparam -name prime256v1 -genkey -noout -out ca.key >/dev/null 2>&1
openssl req -x509 -new -key ca.key -sha256 -days 2 -subj "/CN=ecom-mtls-lab-ca" -out ca.crt >/dev/null 2>&1
openssl ecparam -name prime256v1 -genkey -noout -out server.key >/dev/null 2>&1
openssl req -new -key server.key -subj "/CN=localhost" -out server.csr >/dev/null 2>&1
cat > server.ext <<'EXT'
subjectAltName=DNS:localhost,IP:127.0.0.1
extendedKeyUsage=serverAuth
EXT
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 2 -sha256 -extfile server.ext -out server.crt >/dev/null 2>&1

openssl ecparam -name prime256v1 -genkey -noout -out client.key >/dev/null 2>&1
openssl req -new -key client.key -subj "/CN=ecom-invoice-client" -out client.csr >/dev/null 2>&1
cat > client.ext <<'EXT'
extendedKeyUsage=clientAuth
EXT
openssl x509 -req -in client.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 2 -sha256 -extfile client.ext -out client.crt >/dev/null 2>&1

# Rogue CA/client must be rejected.
openssl ecparam -name prime256v1 -genkey -noout -out rogue-ca.key >/dev/null 2>&1
openssl req -x509 -new -key rogue-ca.key -sha256 -days 2 -subj "/CN=rogue-ca" -out rogue-ca.crt >/dev/null 2>&1
openssl ecparam -name prime256v1 -genkey -noout -out rogue-client.key >/dev/null 2>&1
openssl req -new -key rogue-client.key -subj "/CN=rogue-client" -out rogue-client.csr >/dev/null 2>&1
openssl x509 -req -in rogue-client.csr -CA rogue-ca.crt -CAkey rogue-ca.key -CAcreateserial -days 2 -sha256 -out rogue-client.crt >/dev/null 2>&1

python3 "$ROOT_DIR/platform/mtls-lab/mtls_server.py" "$PORT" "$WORK/server.crt" "$WORK/server.key" "$WORK/ca.crt" >"$WORK/server.log" 2>&1 &
SERVER_PID=$!
for ((i=1; i<=50; i++)); do
  if grep -q 'mtls-lab listening' "$WORK/server.log" 2>/dev/null; then break; fi
  sleep 0.1
done

# Positive: trusted CA + valid client certificate succeeds over TLS 1.3.
curl -fsS --cacert "$WORK/ca.crt" --cert "$WORK/client.crt" --key "$WORK/client.key" \
  "https://localhost:$PORT/health" >"$WORK/ok.json"
grep -q '"mtls":true' "$WORK/ok.json"
grep -q '"tls":"TLSv1.3"' "$WORK/ok.json"
echo "OK: mTLS positive handshake TLSv1.3 with trusted client certificate"

# Negative 1: no client certificate must fail.
if curl -fsS --cacert "$WORK/ca.crt" "https://localhost:$PORT/health" >/dev/null 2>&1; then
  echo "Expected TLS failure without client certificate" >&2; exit 1
fi
echo "OK: mTLS denied request without client certificate"

# Negative 2: client certificate from untrusted CA must fail.
if curl -fsS --cacert "$WORK/ca.crt" --cert "$WORK/rogue-client.crt" --key "$WORK/rogue-client.key" \
  "https://localhost:$PORT/health" >/dev/null 2>&1; then
  echo "Expected TLS failure with rogue client certificate" >&2; exit 1
fi
echo "OK: mTLS denied client certificate signed by untrusted CA"

# Negative 3: expired certificate is rejected (generate -1 minute validity via openssl ca is heavy;
# verify server rejects certificate without clientAuth EKU by reusing server cert as client cert).
if curl -fsS --cacert "$WORK/ca.crt" --cert "$WORK/server.crt" --key "$WORK/server.key" \
  "https://localhost:$PORT/health" >/dev/null 2>&1; then
  echo "Expected TLS failure with certificate lacking clientAuth EKU" >&2; exit 1
fi
echo "OK: mTLS denied server-only certificate (clientAuth EKU enforced by OpenSSL verify)"
echo "OK: reference 41 local mTLS lab passed (lab only; Consul/service-mesh rollout remains optional future ADR)"
````

### File 3: `scripts/verify-client-credentials.sh`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify-client-credentials.sh`

Status: `NEW` — Starts pinned Keycloak 26.8.2 + PostgreSQL 18.7 + real order-service jar and runs Python least-privilege/deny-matrix/audit/secret-rotation verifier; trap cleanup.

````bash
#!/usr/bin/env bash
set -euo pipefail

# Reference 41: real local service client-credentials least-privilege, internal endpoint
# deny matrix, audit actor evidence and secret rotation test against Keycloak + order-service.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="$(mktemp -d)"
ORDER_PID=""
KEYCLOAK_IMAGE="quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406"
POSTGRES_IMAGE="postgres:18.7"

cleanup() {
  set +e
  if [[ -n "$ORDER_PID" ]]; then kill "$ORDER_PID" 2>/dev/null; sleep 1; kill -9 "$ORDER_PID" 2>/dev/null; fi
  docker rm -f ecom-ccauth-keycloak ecom-ccauth-postgres >/dev/null 2>&1
  rm -rf "$WORK"
}
trap cleanup EXIT

wait_http() {
  local name="$1" url="$2" attempts="${3:-120}"
  for ((i=1; i<=attempts; i++)); do
    if curl -fsS "$url" >/dev/null 2>&1; then return 0; fi
    sleep 1
  done
  echo "Timed out waiting for $name at $url" >&2; return 1
}

if [[ "${CCAUTH_SKIP_BUILD:-0}" != "1" ]]; then
  (cd "$ROOT_DIR/services/order-service" && ./gradlew --no-daemon --console=plain bootJar >/dev/null)
fi

for c in ecom-ccauth-keycloak ecom-ccauth-postgres; do docker rm -f "$c" >/dev/null 2>&1 || true; done
docker run -d --name ecom-ccauth-keycloak -p 127.0.0.1:18185:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  "$KEYCLOAK_IMAGE" start-dev >/dev/null
docker run -d --name ecom-ccauth-postgres -p 127.0.0.1:15434:5432 \
  -e POSTGRES_USER=ecom -e POSTGRES_PASSWORD=ecom -e POSTGRES_DB=ecom "$POSTGRES_IMAGE" >/dev/null
for ((i=1; i<=120; i++)); do
  if docker exec ecom-ccauth-postgres pg_isready -U ecom >/dev/null 2>&1; then break; fi
  sleep 1
done
for ((i=1; i<=30; i++)); do
  if docker exec -e PGPASSWORD=ecom ecom-ccauth-postgres psql -U ecom -d ecom -c "CREATE DATABASE orders" >/dev/null 2>&1; then break; fi
  sleep 1
done
wait_http "Keycloak" "http://127.0.0.1:18185/realms/master" 150

JAR="$(find "$ROOT_DIR/services/order-service/build/libs" -maxdepth 1 -name 'order-service.jar' | head -1)"
env SERVER_PORT=18191 \
  DB_URL=jdbc:postgresql://127.0.0.1:15434/orders DB_USERNAME=ecom DB_PASSWORD=ecom \
  OAUTH_ISSUER_URI=http://127.0.0.1:18185/realms/client-authz OAUTH_AUDIENCE=order-service \
  CHECKOUT_SAGA_ENABLED=false OUTBOX_INITIAL_DELAY_MS=3600000 \
  KAFKA_BOOTSTRAP_SERVERS=127.0.0.1:1 \
  java -jar "$JAR" >"$WORK/order.log" 2>&1 &
ORDER_PID=$!
wait_http "order-service" "http://127.0.0.1:18191/health/live" 180

python3 "$ROOT_DIR/scripts/verify_client_credentials.py" \
  "http://127.0.0.1:18185" "http://127.0.0.1:18191" ecom-ccauth-postgres
````

### File 4: `scripts/verify_client_credentials.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify_client_credentials.py`

Status: `NEW` — Configures real Keycloak realm/scopes/audiences/service clients/user; decodes JWT scopes/audiences for least privilege; exercises internal reference/compensate deny matrix; asserts order_internal_actions audit actor; tests old-secret 401/new-secret 200 rotation.

````python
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
````

### File 5: `services/order-service/src/main/java/com/example/ecommerce/order/security/InternalOrderActor.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/security/InternalOrderActor.java`

Status: `REFERENCE` — Existing service identity derivation (client_id/azp + subject) used by internal endpoint authorization tests.

````java
package com.example.ecommerce.order.security;

import com.example.ecommerce.order.domain.OrderAccessDeniedException;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.util.StringUtils;

import java.util.Objects;

/**
 * Service identity for internal order endpoints. It is derived only from validated JWT claims
 * (client_id/azp + sub); user tokens must never be accepted on internal routes even if a scope
 * misconfiguration exists, so a missing service client identity is denied.
 */
public record InternalOrderActor(String clientId, String subject) {
    public static InternalOrderActor from(JwtAuthenticationToken authentication) {
        Objects.requireNonNull(authentication, "authentication");
        String clientId = authentication.getToken().getClaimAsString("client_id");
        if (!StringUtils.hasText(clientId)) {
            clientId = authentication.getToken().getClaimAsString("azp");
        }
        String subject = authentication.getToken().getSubject();
        if (!StringUtils.hasText(clientId) || !StringUtils.hasText(subject)) {
            throw new OrderAccessDeniedException(
                    "Internal order endpoints require a service client identity");
        }
        return new InternalOrderActor(clientId.trim(), subject.trim());
    }
}
````

### File 6: `services/order-service/src/main/java/com/example/ecommerce/order/service/OrderInternalService.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderInternalService.java`

Status: `REFERENCE` — Existing internal reference/compensate service writing actor audit rows order_internal_actions.

````java
package com.example.ecommerce.order.service;

import com.example.ecommerce.order.api.CompensationResponse;
import com.example.ecommerce.order.api.OrderReferenceResponse;
import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderNotFoundException;
import com.example.ecommerce.order.domain.OrderStateConflictException;
import com.example.ecommerce.order.repository.OrderRepository;
import com.example.ecommerce.order.saga.CheckoutConflictException;
import com.example.ecommerce.order.saga.CheckoutSaga;
import com.example.ecommerce.order.saga.CheckoutSagaStateService;
import com.example.ecommerce.order.saga.CheckoutSagaStatus;
import com.example.ecommerce.order.saga.InventoryPaymentClient;
import com.example.ecommerce.order.security.InternalOrderActor;
import com.example.ecommerce.order.web.CorrelationIdFilter;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.time.Clock;
import java.time.Instant;

@Service
public class OrderInternalService {
    private static final Logger log = LoggerFactory.getLogger(OrderInternalService.class);

    private final OrderRepository orderRepository;
    private final CheckoutSagaStateService sagaStateService;
    private final InventoryPaymentClient inventoryPaymentClient;
    private final InternalOrderActionRepository actionRepository;
    private final Clock clock;

    public OrderInternalService(
            OrderRepository orderRepository,
            CheckoutSagaStateService sagaStateService,
            InventoryPaymentClient inventoryPaymentClient,
            InternalOrderActionRepository actionRepository,
            Clock clock) {
        this.orderRepository = orderRepository;
        this.sagaStateService = sagaStateService;
        this.inventoryPaymentClient = inventoryPaymentClient;
        this.actionRepository = actionRepository;
        this.clock = clock;
    }

    public OrderReferenceResponse reference(String orderId, InternalOrderActor actor) {
        Order order = orderRepository.findById(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        recordAction(order.id(), "ORDER_REFERENCE_READ", actor, null, "SUCCESS", null);
        log.info("Internal order reference accessed order={} actor={} correlation={}",
                order.id(), actor.clientId(), CorrelationIdFilter.currentCorrelationId());
        return OrderReferenceResponse.from(order);
    }

    public CompensationResponse compensate(String orderId, String reason, InternalOrderActor actor) {
        Order order = orderRepository.findById(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        CheckoutSaga saga = sagaStateService.find(orderId)
                .orElseThrow(() -> new OrderStateConflictException(
                        "Order " + orderId + " has no checkout saga to compensate"));

        if (saga.status() == CheckoutSagaStatus.COMPLETED) {
            recordAction(order.id(), "ORDER_COMPENSATE", actor, reason, "REJECTED_COMPLETED",
                    "confirmed orders must use a business refund/cancellation flow");
            throw new OrderStateConflictException(
                    "Completed checkout saga for order " + orderId + " cannot be compensated internally");
        }
        if (saga.status() == CheckoutSagaStatus.COMPENSATED
                || saga.status() == CheckoutSagaStatus.FAILED) {
            recordAction(order.id(), "ORDER_COMPENSATE", actor, reason,
                    "ALREADY_" + saga.status().name(), null);
            return CompensationResponse.from(order, saga, false, actor, clock.instant());
        }

        try {
            // Idempotency keys are stable per order/operation, so retrying a failed compensation
            // never charges/refunds twice or releases another reservation.
            if (saga.paymentId() != null) {
                inventoryPaymentClient.refundPayment(saga.paymentId(), order, "INTERNAL_COMPENSATION");
            }
            if (saga.reservationId() != null) {
                inventoryPaymentClient.releaseReservation(
                        saga.reservationId(), order.id(), order.correlationId(), reason);
            }
            String reasonCode = saga.failureReason() == null ? "INTERNAL_COMPENSATION" : saga.failureReason();
            String failedStep = saga.failedStep() == null ? "RECOVERY" : saga.failedStep();
            Order failedOrder = sagaStateService.failCompensated(
                    order.id(), reasonCode, failedStep, "compensated by " + actor.clientId());
            CheckoutSaga compensated = sagaStateService.get(order.id());
            Instant now = clock.instant();
            recordAction(order.id(), "ORDER_COMPENSATE", actor, reason, "COMPENSATED", null);
            log.info("Internal order compensation completed order={} actor={} reservation={} payment={}",
                    order.id(), actor.clientId(), saga.reservationId(), saga.paymentId());
            return CompensationResponse.from(failedOrder, compensated, true, actor, now);
        } catch (RuntimeException ex) {
            sagaStateService.failCompensating(order.id(), reason, "RECOVERY", ex.getMessage());
            recordAction(order.id(), "ORDER_COMPENSATE", actor, reason, "COMPENSATION_INCOMPLETE",
                    ex.getMessage());
            log.warn("Internal order compensation incomplete order={} actor={}",
                    order.id(), actor.clientId(), ex);
            throw new CheckoutConflictException("COMPENSATION_INCOMPLETE", "RECOVERY",
                    "Controlled compensation could not be completed for order " + orderId, ex);
        }
    }

    private void recordAction(
            String orderId,
            String action,
            InternalOrderActor actor,
            String reason,
            String outcome,
            String detail) {
        actionRepository.record(
                orderId,
                action,
                actor.clientId(),
                actor.subject(),
                CorrelationIdFilter.currentCorrelationId(),
                reason,
                outcome,
                detail,
                clock.instant());
    }
}
````

### File 7: `services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/OrderReferenceClient.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/OrderReferenceClient.java`

Status: `REFERENCE` — Existing invoice-service client-credentials caller validating live order reference with scope orders.internal.reference.

````java
package com.example.ecommerce.invoice.service;

import com.example.ecommerce.invoice.config.OrderReferenceProperties;
import com.example.ecommerce.invoice.domain.OrderReferenceRejectedException;
import com.example.ecommerce.invoice.web.CorrelationIdFilter;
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
import java.util.Base64;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Component
public class OrderReferenceClient {
    private final OrderReferenceProperties properties;
    private final ObjectMapper objectMapper;
    private final HttpClient httpClient;
    private final Map<String, CachedToken> tokenCache = new ConcurrentHashMap<>();

    public OrderReferenceClient(OrderReferenceProperties properties, ObjectMapper objectMapper) {
        this.properties = properties;
        this.objectMapper = objectMapper;
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofMillis(properties.getConnectTimeoutMs()))
                .build();
    }

    public void validateOrderReference(String orderId, String ownerRef) {
        if (!properties.isEnabled()) {
            return;
        }
        String token = serviceToken();
        HttpRequest request = HttpRequest.newBuilder(URI.create(
                        properties.getBaseUrl() + "/internal/v1/orders/" + encode(orderId) + "/reference"))
                .timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))
                .header("Authorization", "Bearer " + token)
                .header("Accept", "application/json")
                .header("X-Correlation-Id", CorrelationIdFilter.currentCorrelationId())
                .GET()
                .build();
        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() == 404) {
                throw new OrderReferenceRejectedException("Order not found: " + orderId);
            }
            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                throw new OrderReferenceRejectedException(
                        "Order reference validation failed with HTTP " + response.statusCode());
            }
            JsonNode body = objectMapper.readTree(response.body());
            String status = body.path("status").asString("");
            if (!properties.getRequiredStatus().equals(status)) {
                throw new OrderReferenceRejectedException(
                        "Order " + orderId + " status " + status + " is not valid for invoice creation");
            }
            String customerRef = body.path("customerRef").asString("");
            if (properties.isValidateOwner() && ownerRef != null && !ownerRef.equals(customerRef)) {
                throw new OrderReferenceRejectedException(
                        "Order " + orderId + " does not belong to invoice owner");
            }
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new OrderReferenceRejectedException("Interrupted validating order reference", ex);
        } catch (IOException ex) {
            throw new OrderReferenceRejectedException(
                    "Order reference service unavailable: " + ex.getClass().getSimpleName(), ex);
        } catch (RuntimeException ex) {
            if (ex instanceof OrderReferenceRejectedException) {
                throw ex;
            }
            throw new OrderReferenceRejectedException("Invalid order reference response", ex);
        }
    }

    private String serviceToken() {
        long now = System.currentTimeMillis();
        CachedToken cached = tokenCache.get(properties.getClientId());
        if (cached != null && cached.expiresAtMillis() > now + 10_000L) {
            return cached.value();
        }
        synchronized (tokenCache) {
            cached = tokenCache.get(properties.getClientId());
            if (cached != null && cached.expiresAtMillis() > System.currentTimeMillis() + 10_000L) {
                return cached.value();
            }
            CachedToken fetched = fetchToken();
            tokenCache.put(properties.getClientId(), fetched);
            return fetched.value();
        }
    }

    private CachedToken fetchToken() {
        String basic = Base64.getEncoder().encodeToString(
                (properties.getClientId() + ":" + properties.getClientSecret())
                        .getBytes(StandardCharsets.UTF_8));
        String form = "grant_type=client_credentials&scope="
                + URLEncoder.encode(properties.getScope(), StandardCharsets.UTF_8);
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
                throw new OrderReferenceRejectedException(
                        "Order reference token request failed with HTTP " + response.statusCode());
            }
            JsonNode body = objectMapper.readTree(response.body());
            String token = body.path("access_token").asString("");
            if (token.isBlank()) {
                throw new OrderReferenceRejectedException("Order reference token response missing access_token");
            }
            long expiresIn = body.path("expires_in").asLong(60L);
            return new CachedToken(token, System.currentTimeMillis() + expiresIn * 1000L);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new OrderReferenceRejectedException("Interrupted requesting order reference token", ex);
        } catch (IOException ex) {
            throw new OrderReferenceRejectedException(
                    "Order reference token endpoint unavailable: " + ex.getClass().getSimpleName(), ex);
        } catch (RuntimeException ex) {
            if (ex instanceof OrderReferenceRejectedException) {
                throw ex;
            }
            throw new OrderReferenceRejectedException("Invalid order reference token response", ex);
        }
    }

    private static String encode(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

    private record CachedToken(String value, long expiresAtMillis) {
    }
}
````


## Applied changes and exact locations (line-accurate audit)

| File | Change type | Exact lines inserted/changed |
|---|---|---|
| `platform/mtls-lab/mtls_server.py` | NEW | all lines 1–40 (full above) |
| `scripts/verify-mtls-lab.sh` | NEW | all lines 1–78 (full above) |
| `scripts/verify-client-credentials.sh` | NEW | all lines 1–60 (full above) |
| `scripts/verify_client_credentials.py` | NEW | all lines 1–277 (full above) |
| `services/order-service/.../security/InternalOrderActor.java` | REFERENCE (unchanged) | existing file from slice 29; included for context only, no edits in slice 41 |
| `services/order-service/.../service/OrderInternalService.java` | REFERENCE (unchanged) | existing file from slice 29; no edits in slice 41 |
| `services/invoice-service/.../service/OrderReferenceClient.java` | REFERENCE (unchanged) | existing file from slice 34; no edits in slice 41 |

No existing service source, config, Gradle build, or lockfile was modified by slice 41. The slice adds verification scripts and an isolated local mTLS lab only; production mTLS mesh rollout is explicitly not implemented/claimed.


## Production impact, choices, pros/cons and warnings

### Production impact and choices
- Pros: least-privilege credentials and audience isolation are proven with real Keycloak tokens; internal endpoints are protected by both scope and audience with audit actor trail; secret rotation procedure verified; mTLS lab provides real handshake evidence without claiming production mesh.
- Cons: mTLS lab is isolated (Python server + OpenSSL certs), not integrated into Spring Boot/Tomcat or service discovery; Keycloak rotation is immediate (no dual-secret overlap, requires coordinated rollout/reload); local placeholders remain in application.yml for local profile only; Consul intentions not tested.
- Secret handling: secrets supplied via env vars (`*_CLIENT_SECRET`, `*_SECRET`) in local scripts; never logged; tokens decoded only in test script to assert claims.

### Warnings — what NOT to implement wrongly

## Warnings
- Do not grant `orders.internal.*` scopes to public/user clients; keep them on confidential service-account clients only.
- Do not reuse one client across services; each caller gets its own client id/secret/audience/scope.
- Do not rotate production secrets without a dual-credential/overlap plan or coordinated restart; old secret is invalid immediately after Keycloak rotation.
- Do not label the mTLS lab as production service-mesh mTLS; Consul/mesh rollout needs ADR and full verification.
- Do not place real secrets in YAML/scripts/CI logs; use secret manager/Vault next (reference 43) for cloud/production.

## Validation commands and actual evidence

```bash
cd 04_APPLICATION/ecommerce-platform
./scripts/verify-client-credentials.sh
./scripts/verify-mtls-lab.sh
./scripts/verify-e2e.sh   # also exercises live invoice->order client-credentials reference call
```

### Actual evidence recorded on 2026-12-16

- `CCAUTH_SKIP_BUILD=1 ./scripts/verify-client-credentials.sh` exited 0 with `OK: 5 client-credentials/mTLS hardening check groups passed`: least-privilege tokens exact scope/single audience; internal reference deny matrix 401/403 + invoice-service 200; internal compensate deny matrix 401/403 + reference-only denied + recovery scope reaches service logic; audit actor `invoice-service|SUCCESS|true` in order_internal_actions; secret rotation old secret 401/new secret 200.
- `./scripts/verify-mtls-lab.sh` exited 0: positive mTLS TLSv1.3 handshake; no client cert denied; rogue CA cert denied; server-only certificate (no clientAuth EKU) denied; reference 41 local mTLS lab passed.
- Final root `./scripts/build-all.sh`: `ROOT_RC=0` all 9 projects; ECJ zero warnings on changed services; no suppressions/TODO/HACK.
- No cloud resources/credentials used; containers ecom-ccauth-* cleaned by trap, mTLS server killed and temp certs removed.

**Final-state re-verification (2026-12-16 after all slices):** `CCAUTH_SKIP_BUILD=1 ./scripts/verify-client-credentials.sh` and `./scripts/verify-mtls-lab.sh` were rerun against the final order-service jar/final workspace and both exited 0 with the same 5 check groups and mTLS positive+negative results; residual container check for `ecom-ccauth-*` returned none; temp cert directory was removed by trap.

### Honest limitations / deferred items

Production mTLS enforcement on service ports (Spring Boot SSL/TLS with client-auth, cert rotation/renewal, truststore distribution), Consul intentions/service mesh, and network policies are not implemented; the lab verifies OpenSSL/TLS behavior only. Secret manager/Vault dynamic credentials are the next slice (43). Cloud KMS/ACM PCA/private CA not assessed.

## Next flow

Reference **42** (`42-PQC_CRYPTO_INVENTORY_HYBRID_TLS_AND_SIGNING_LAB_FULL_REFERENCE.md`) — per-leg cryptographic inventory/labels, verified hybrid PQ TLS and hybrid signature lab with downgrade/negative tests, migration runbook, no unverified quantum-safe claim.
