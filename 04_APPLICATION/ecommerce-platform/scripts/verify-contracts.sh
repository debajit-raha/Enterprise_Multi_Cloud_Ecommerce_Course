#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python3 "$ROOT_DIR/contracts/scripts/validate_contracts.py"
if [[ "${1:-}" == "--with-schema-registry" ]]; then
  "$ROOT_DIR/contracts/scripts/verify-schema-registry.sh"
fi
