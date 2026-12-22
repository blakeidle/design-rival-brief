#!/usr/bin/env python3
"""Fail if common API keys, private keys, or tokens appear in tracked files."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__"}
SKIP_SUFFIXES = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".ico",
    ".pdf",
    ".zip",
    ".gz",
    ".woff",
    ".woff2",
    ".ttf",
    ".eot",
    ".mp4",
    ".mp3",
    ".wasm",
}
SELF = Path(__file__).resolve()

# Patterns are written so this scanner source does not match itself.
PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("AWS access key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("GitHub personal access token", re.compile(r"gh[pousr]_[A-Za-z0-9]{36}")),
    ("GitHub fine-grained PAT", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("Slack token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    ("Google API key", re.compile(r"AIza[0-9A-Za-z\-_]{35}")),
    ("Stripe live secret", re.compile(r"[sr]k_live_[A-Za-z0-9]{16,}")),
    ("OpenAI-style secret", re.compile(r"sk-(?:proj-)?[A-Za-z0-9_\-]{20,}")),
    ("npm token", re.compile(r"npm_[A-Za-z0-9]{36}")),
    (
        "private key block",
        re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----"),
    ),
    (
        "generic assigned secret",
        re.compile(
            r"""(?i)(?:api[_-]?key|secret|token|password)\s*[:=]\s*['"][A-Za-z0-9_\-/=+]{16,}['"]"""
        ),
    ),
]


def iter_files() -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [name for name in dirnames if name not in SKIP_DIRS]
        for filename in filenames:
            path = Path(dirpath) / filename
            if path.resolve() == SELF:
                continue
            if path.suffix.lower() in SKIP_SUFFIXES:
                continue
            files.append(path)
    return files


def scan_file(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []

    findings: list[str] = []
    rel = path.relative_to(ROOT)
    for label, pattern in PATTERNS:
        for match in pattern.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            findings.append(f"{rel}:{line}: {label}")
    return findings


def main() -> int:
    findings: list[str] = []
    scanned = 0
    for path in iter_files():
        scanned += 1
        findings.extend(scan_file(path))

    if findings:
        print("Potential secrets found:", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1

    print(f"Secret scan clean across {scanned} file(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
