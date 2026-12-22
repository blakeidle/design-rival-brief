#!/usr/bin/env bash
# Validate JavaScript/ESM syntax and JSON files when any are present.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"

js_count=0
json_count=0
status=0

while IFS= read -r -d '' file; do
  js_count=$((js_count + 1))
  echo "node --check ${file}"
  if ! node --check "$file"; then
    status=1
  fi
done < <(find . \
  \( -path './.git' -o -path './node_modules' -o -path './.venv' -o -path './venv' \) -prune -o \
  -type f \( -name '*.js' -o -name '*.mjs' \) -print0)

while IFS= read -r -d '' file; do
  json_count=$((json_count + 1))
  echo "JSON ${file}"
  if ! python3 -c 'import json,sys; json.load(open(sys.argv[1], encoding="utf-8"))' "$file"; then
    echo "Invalid JSON: ${file}" >&2
    status=1
  fi
done < <(find . \
  \( -path './.git' -o -path './node_modules' -o -path './.venv' -o -path './venv' \) -prune -o \
  -type f -name '*.json' -print0)

if [[ "$js_count" -eq 0 ]]; then
  echo "No .js or .mjs files found; skipping JavaScript syntax check."
else
  echo "Checked ${js_count} JavaScript/ESM file(s)."
fi

if [[ "$json_count" -eq 0 ]]; then
  echo "No .json files found; skipping JSON validity check."
else
  echo "Checked ${json_count} JSON file(s)."
fi

exit "$status"
