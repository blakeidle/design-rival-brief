#!/usr/bin/env bash
# Run whatever tests, linters, or builds the repository already defines.
# Missing tooling is treated as a skip, not a failure.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"

ran=0

run_npm_script() {
  local script="$1"
  if node -e "const p=require('./package.json'); process.exit(p.scripts && p.scripts['${script}'] ? 0 : 1)"; then
    echo "Running npm run ${script}"
    npm run "${script}"
    ran=1
  fi
}

if [[ -f package.json ]]; then
  if [[ -f package-lock.json ]]; then
    npm ci
  elif [[ -f yarn.lock ]]; then
    yarn install --frozen-lockfile
  elif [[ -f pnpm-lock.yaml ]]; then
    pnpm install --frozen-lockfile
  else
    npm install
  fi
  run_npm_script lint
  run_npm_script test
  run_npm_script build
fi

if [[ -f pyproject.toml || -f pytest.ini || -f setup.cfg || -d tests ]]; then
  if python3 -c "import pytest" >/dev/null 2>&1; then
    echo "Running pytest"
    python3 -m pytest
    ran=1
  elif [[ -d tests ]]; then
    echo "Running unittest discovery in tests/"
    python3 -m unittest discover -s tests
    ran=1
  fi
fi

if [[ -f Makefile ]] && grep -Eq '^(test|lint|check):' Makefile; then
  if grep -Eq '^test:' Makefile; then
    echo "Running make test"
    make test
    ran=1
  elif grep -Eq '^lint:' Makefile; then
    echo "Running make lint"
    make lint
    ran=1
  elif grep -Eq '^check:' Makefile; then
    echo "Running make check"
    make check
    ran=1
  fi
fi

if [[ "$ran" -eq 0 ]]; then
  echo "No existing tests, linters, or builds found; skipping."
fi
