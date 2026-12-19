#!/usr/bin/env python3
"""Verify local/relative links in HTML files resolve inside the repository."""

from __future__ import annotations

import html.parser
import os
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[2]
SKIP_SCHEMES = {
    "http",
    "https",
    "mailto",
    "tel",
    "javascript",
    "data",
    "blob",
    "about",
}
INDEX_NAMES = ("index.html", "index.htm")
LINK_ATTRS = {"href", "src", "poster", "action", "cite", "data"}


class LinkCollector(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {name.lower(): value for name, value in attrs if value is not None}
        for name in LINK_ATTRS:
            if name in attr_map:
                self.links.append((name, attr_map[name]))
        if "srcset" in attr_map:
            for candidate in attr_map["srcset"].split(","):
                url = candidate.strip().split(" ", 1)[0]
                if url:
                    self.links.append(("srcset", url))


def is_placeholder(value: str) -> bool:
    stripped = value.strip()
    if not stripped:
        return True
    markers = ("{{", "}}", "{%", "%}", "${", "<%", "%>")
    return any(marker in stripped for marker in markers)


def should_skip(raw: str) -> bool:
    value = raw.strip()
    if not value or value.startswith("#") or value.startswith("?"):
        return True
    if is_placeholder(value):
        return True
    if value.startswith("//"):
        return True
    parsed = urlparse(value)
    if parsed.scheme.lower() in SKIP_SCHEMES:
        return True
    return False


def candidate_paths(base: Path, link_path: str) -> list[Path]:
    if link_path.startswith("/"):
        target = (ROOT / link_path.lstrip("/")).resolve()
    else:
        target = (base / link_path).resolve()

    candidates = [target]
    if target.suffix == "":
        candidates.append(target.with_suffix(".html"))
        candidates.append(target.with_suffix(".htm"))
    if link_path.endswith("/") or target.suffix == "":
        for index_name in INDEX_NAMES:
            candidates.append(target / index_name)
    return candidates


def resolves(html_file: Path, raw: str) -> bool:
    parsed = urlparse(raw.strip())
    link_path = unquote(parsed.path)
    if not link_path:
        return True

    for candidate in candidate_paths(html_file.parent, link_path):
        try:
            candidate.relative_to(ROOT)
        except ValueError:
            continue
        if candidate.is_file():
            return True
        if candidate.is_dir():
            for index_name in INDEX_NAMES:
                index_file = candidate / index_name
                if index_file.is_file():
                    return True
    return False


def iter_html_files() -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [
            name
            for name in dirnames
            if name not in {".git", "node_modules", ".venv", "venv"}
        ]
        for filename in filenames:
            if filename.lower().endswith((".html", ".htm")):
                files.append(Path(dirpath) / filename)
    return sorted(files)


def main() -> int:
    html_files = iter_html_files()
    if not html_files:
        print("No HTML files found; skipping local link check.")
        return 0

    failures: list[str] = []
    checked = 0

    for html_file in html_files:
        collector = LinkCollector()
        collector.feed(html_file.read_text(encoding="utf-8"))
        rel = html_file.relative_to(ROOT)
        for attr, raw in collector.links:
            if should_skip(raw):
                continue
            checked += 1
            if not resolves(html_file, raw):
                failures.append(f"{rel}: {attr}={raw!r} does not resolve")

    if failures:
        print("Broken local HTML links:", file=sys.stderr)
        for failure in failures:
            print(f"  {failure}", file=sys.stderr)
        return 1

    print(
        f"Checked {checked} local/relative link(s) across {len(html_files)} HTML file(s)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
