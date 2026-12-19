#!/usr/bin/env bash
# If the repository publishes a CNAME, require a non-empty hostname.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"

if [[ ! -f CNAME ]]; then
  echo "No CNAME file present; skipping."
  exit 0
fi

# Strip UTF-8 BOM and surrounding whitespace.
content="$(python3 - <<'PY'
from pathlib import Path
text = Path("CNAME").read_text(encoding="utf-8-sig")
print(text.strip())
PY
)"

if [[ -z "$content" ]]; then
  echo "CNAME exists but is empty." >&2
  exit 1
fi

if [[ "$content" == *$'\n'* ]]; then
  echo "CNAME must contain a single hostname." >&2
  exit 1
fi

echo "CNAME is present and non-empty: ${content}"
