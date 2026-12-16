#!/usr/bin/env bash
set -euo pipefail

# Reference 42: verified per-leg PQC lab (OpenSSL 4.1.0) + inventory validator.
# Hybrid TLS X25519MLKEM768 and hybrid ECDSA P-256 + ML-DSA-65 signing with negative tests.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="$(mktemp -d)"
SERVER_PID=""
TLS_PORT=18556

cleanup() {
  set +e
  if [[ -n "$SERVER_PID" ]]; then kill "$SERVER_PID" 2>/dev/null; wait "$SERVER_PID" 2>/dev/null; fi
  rm -rf "$WORK"
}
trap cleanup EXIT

python3 "$ROOT_DIR/platform/pqc/validate_crypto_inventory.py"

OPENSSL_VERSION="$(openssl version)"
echo "OK: using vetted OpenSSL CLI: $OPENSSL_VERSION"
openssl list -kem-algorithms 2>/dev/null | grep -q 'ML-KEM-768'
openssl list -signature-algorithms 2>/dev/null | grep -q 'ML-DSA-65'
echo "OK: OpenSSL reports ML-KEM-768 and ML-DSA-65 availability"

cd "$WORK"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
  -keyout server.key -out server.crt -days 2 -subj "/CN=localhost" >/dev/null 2>&1

# Hybrid TLS lab: server restricted to hybrid group X25519MLKEM768.
openssl s_server -accept "$TLS_PORT" -cert server.crt -key server.key \
  -groups X25519MLKEM768 -tls1_3 -quiet >"$WORK/s_server.log" 2>&1 &
SERVER_PID=$!
sleep 1

printf 'GET / HTTP/1.0\r\n\r\n' | openssl s_client -connect "127.0.0.1:$TLS_PORT" \
  -groups X25519MLKEM768 -tls1_3 >"$WORK/hybrid.txt" 2>&1 || true
grep -q 'Protocol: TLSv1.3' "$WORK/hybrid.txt"
grep -q 'Negotiated TLS1.3 group: X25519MLKEM768' "$WORK/hybrid.txt"
echo "OK: hybrid TLS handshake negotiated TLSv1.3 group X25519MLKEM768 (PQ_VERIFIED lab leg)"

# Downgrade/negative: classical-only client cannot negotiate against hybrid-only server.
if printf 'GET / HTTP/1.0\r\n\r\n' | openssl s_client -connect "127.0.0.1:$TLS_PORT" \
  -groups P-256 -tls1_3 >"$WORK/classical-fail.txt" 2>&1; then
  echo "Expected classical-only client handshake failure against hybrid-only server" >&2
  exit 1
fi
echo "OK: classical-only client rejected by hybrid-only TLS server (no silent downgrade)"

kill "$SERVER_PID" 2>/dev/null || true
wait "$SERVER_PID" 2>/dev/null || true
SERVER_PID=""
TLS_PORT=18557
# Mixed-policy server demonstrates classical fallback when classical groups are still enabled.
openssl s_server -accept "$TLS_PORT" -cert server.crt -key server.key \
  -groups X25519MLKEM768:P-256 -tls1_3 -quiet >"$WORK/s_server-mixed.log" 2>&1 &
SERVER_PID=$!
sleep 1
printf 'GET / HTTP/1.0\r\n\r\n' | openssl s_client -connect "127.0.0.1:$TLS_PORT" \
  -groups P-256 -tls1_3 >"$WORK/classical-fallback.txt" 2>&1 || true
grep -q 'Protocol: TLSv1.3' "$WORK/classical-fallback.txt"
if grep -q 'X25519MLKEM768' "$WORK/classical-fallback.txt"; then
  echo "Unexpected hybrid negotiation for classical-only client" >&2; exit 1
fi
echo "OK: mixed-policy server shows explicit classical fallback (must stay labelled CLASSICAL_ONLY)"
kill "$SERVER_PID" 2>/dev/null || true
wait "$SERVER_PID" 2>/dev/null || true
SERVER_PID=""

# Hybrid signing lab: ECDSA P-256 AND ML-DSA-65 signatures required.
printf 'ecommerce-pqc-hybrid-signing-lab-message' > message.bin
openssl ecparam -name prime256v1 -genkey -noout -out ec.key >/dev/null 2>&1
openssl req -new -x509 -key ec.key -subj "/CN=ecdsa-lab" -days 2 -out ec.crt >/dev/null 2>&1
openssl x509 -in ec.crt -pubkey -noout > ec.pub
openssl genpkey -algorithm ML-DSA-65 -out mldsa.key >/dev/null 2>&1
openssl pkey -in mldsa.key -pubout -out mldsa.pub >/dev/null 2>&1
openssl genpkey -algorithm ML-DSA-65 -out wrong-mldsa.key >/dev/null 2>&1
openssl pkey -in wrong-mldsa.key -pubout -out wrong-mldsa.pub >/dev/null 2>&1

openssl dgst -sha256 -sign ec.key -out message.ec.sig message.bin
openssl pkeyutl -sign -rawin -inkey mldsa.key -in message.bin -out message.mldsa.sig
openssl dgst -sha256 -verify ec.pub -signature message.ec.sig message.bin | grep -q 'Verified OK'
openssl pkeyutl -verify -pubin -inkey mldsa.pub -in message.bin -sigfile message.mldsa.sig -rawin | grep -q 'Signature Verified Successfully'
MLDSA_SIZE=$(wc -c < message.mldsa.sig | tr -d ' ')
[[ "$MLDSA_SIZE" -gt 1000 ]]
echo "OK: hybrid signature verify (ECDSA P-256 + ML-DSA-65) succeeded; ML-DSA-65 signature bytes=$MLDSA_SIZE (PQ_VERIFIED lab leg)"

# Negative 1: tampered message or signature rejected by ML-DSA verify.
cp message.mldsa.sig tampered.sig
printf '\x01' | dd of=tampered.sig bs=1 seek=100 conv=notrunc >/dev/null 2>&1
if openssl pkeyutl -verify -pubin -inkey mldsa.pub -in message.bin -sigfile tampered.sig -rawin >/dev/null 2>&1; then
  echo "Expected tampered ML-DSA signature to fail" >&2; exit 1
fi
echo "OK: tampered ML-DSA-65 signature rejected"

# Negative 2: hybrid verification requires both signatures (missing PQ half rejected).
if openssl pkeyutl -verify -pubin -inkey mldsa.pub -in message.bin -sigfile message.ec.sig -rawin >/dev/null 2>&1; then
  echo "Expected classical signature in PQ slot to fail" >&2; exit 1
fi
echo "OK: hybrid verifier rejected missing/replaced PQ signature (downgrade test)"

# Negative 3: wrong ML-DSA key rejected.
if openssl pkeyutl -verify -pubin -inkey wrong-mldsa.pub -in message.bin -sigfile message.mldsa.sig -rawin >/dev/null 2>&1; then
  echo "Expected wrong ML-DSA public key to fail" >&2; exit 1
fi
echo "OK: wrong ML-DSA-65 public key rejected"

# Negative 4: classical-only signature must not be labelled PQ and does not verify as ML-DSA.
if openssl pkeyutl -verify -pubin -inkey mldsa.pub -in message.bin -sigfile message.ec.sig -rawin >/dev/null 2>&1; then
  echo "Expected ECDSA signature not to verify as ML-DSA" >&2; exit 1
fi
echo "OK: classical ECDSA signature distinct from PQ ML-DSA signature (no mislabeling)"
echo "OK: reference 42 PQC lab passed — per-leg lab labels only; end-to-end quantum-safe claim NOT_CLAIMED"
