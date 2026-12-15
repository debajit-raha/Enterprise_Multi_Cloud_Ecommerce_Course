#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
found=0

for props in "$ROOT_DIR"/services/*/gradle/wrapper/gradle-wrapper.properties; do
  [[ -f "$props" ]] || continue
  found=1
  if ! grep -q '^distributionSha256Sum=[0-9a-f]\{64\}$' "$props"; then
    echo "Missing or invalid distributionSha256Sum in $props" >&2
    exit 1
  fi
  if grep -q 'distributionUrl=.*latest' "$props"; then
    echo "distributionUrl must pin an exact Gradle version in $props" >&2
    exit 1
  fi
  echo "OK: $props"
done

if [[ "$found" -eq 0 ]]; then
  echo "No service wrapper properties found" >&2
  exit 1
fi
