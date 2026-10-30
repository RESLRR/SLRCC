#!/usr/bin/env python3
"""Embed local HTML images as data URIs and validate a self-contained report."""

from __future__ import annotations

import argparse
import base64
import mimetypes
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

from validate_report import validate_report


IMG_RE = re.compile(r'(<img\b[^>]*?\bsrc=["\'])([^"\']+)(["\'])', re.IGNORECASE)
EXTERNAL_RE = re.compile(
    r'<(?:link|script|img|source|video|audio)\b[^>]+(?:src|href)=["\'](?:https?:)?//'
    r'|@import\s+url\(|url\(["\']?(?:https?:)?//',
    re.IGNORECASE,
)


def data_uri(path: Path) -> str:
    mime, _ = mimetypes.guess_type(path.name)
    mime = mime or "application/octet-stream"
    payload = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{payload}"


def resolve_local(src: str, html_dir: Path) -> Path | None:
    if src.startswith(("data:", "http://", "https://", "//", "#")):
        return None
    parsed = urlparse(src)
    if parsed.scheme == "file":
        return Path(unquote(parsed.path.lstrip("/")))
    if parsed.scheme:
        return None
    return (html_dir / unquote(parsed.path)).resolve()


def embed_images(html: str, html_dir: Path) -> tuple[str, list[str]]:
    missing: list[str] = []

    def replace(match: re.Match[str]) -> str:
        prefix, src, quote = match.groups()
        local = resolve_local(src, html_dir)
        if local is None:
            return match.group(0)
        if not local.is_file():
            missing.append(src)
            return match.group(0)
        return f"{prefix}{data_uri(local)}{quote}"

    return IMG_RE.sub(replace, html), missing


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Embed local images and validate a self-contained HTML paper report."
    )
    parser.add_argument("input", type=Path, help="Draft HTML containing local image paths")
    parser.add_argument("output", type=Path, help="Final self-contained HTML")
    parser.add_argument(
        "--manifest",
        required=True,
        type=Path,
        help="Temporary report manifest JSON; finalization stops if validation fails",
    )
    parser.add_argument(
        "--ledger",
        required=True,
        type=Path,
        help="Markdown methods and workload ledger; finalization stops if validation fails",
    )
    args = parser.parse_args()

    source = args.input.resolve()
    destination = args.output.resolve()
    manifest = args.manifest.resolve()
    ledger = args.ledger.resolve()

    validation_errors = validate_report(manifest, source, ledger)
    if validation_errors:
        print("Report validation failed before finalization:", file=sys.stderr)
        for error in validation_errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    html = source.read_text(encoding="utf-8")
    html, missing = embed_images(html, source.parent)

    if missing:
        joined = "\n".join(f"- {item}" for item in missing)
        raise SystemExit(f"Missing local report images:\n{joined}")
    if EXTERNAL_RE.search(html):
        raise SystemExit("External asset src/CSS URL detected; report is not self-contained")
    if re.search(r'<img\b[^>]*?\bsrc=["\'](?!data:)', html, re.IGNORECASE):
        raise SystemExit("A non-embedded image remains in the report")

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(html, encoding="utf-8", newline="\n")
    print(f"Wrote self-contained report: {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
