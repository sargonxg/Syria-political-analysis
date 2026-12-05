#!/usr/bin/env bash
# Ensure the offline policy-case exists, then print the local http.server command.
# Usage: bash scripts/demo_policy_case.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PORT="${PORT:-8768}"
OUTPUT="${OUTPUT:-output/policy-case}"

echo "=== Syria policy-case demo ==="
echo "repository: $ROOT"
echo "output: $OUTPUT"
echo "port: $PORT"
echo

if [[ -d .venv ]]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

python3 scripts/ensure_policy_case.py --output "$OUTPUT" --port "$PORT"
echo
echo "=== serve command (copy/paste) ==="
echo "python3 -m http.server ${PORT} --bind 127.0.0.1 --directory ${OUTPUT}"
echo "Then open http://127.0.0.1:${PORT}/"
echo
echo "Smoke check (optional): python3 scripts/smoke_policy_case.py --output /tmp/policy-case-smoke"
exit 0
