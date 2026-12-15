#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
found=0

for wrapper in "$ROOT_DIR"/services/*/gradlew; do
  [[ -x "$wrapper" ]] || continue
  found=1
  service_dir="$(dirname "$wrapper")"
  echo "==> Building $(basename "$service_dir")"
  (cd "$service_dir" && ./gradlew --no-daemon --console=plain clean build)
done

if [[ "$found" -eq 0 ]]; then
  echo "No services found under services/*/gradlew" >&2
  exit 1
fi
