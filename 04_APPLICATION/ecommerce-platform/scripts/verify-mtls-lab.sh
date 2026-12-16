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
