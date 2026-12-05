#!/usr/bin/env python3
"""Safely rebrand Kotlin/Java string literals without renaming code or storage identifiers."""
from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable

_LITERAL = re.compile(r'"""[\s\S]*?"""|"(?:\\.|[^"\\])*"')
_BRAND = re.compile(r"\bBannerlator\b")
_SOURCE_SUFFIXES = {".kt", ".java"}


def _literal_parts(literal: str) -> tuple[int, str]:
    width = 3 if literal.startswith('"""') else 1
    return width, literal[width:-width]


def _is_path_or_url(value: str) -> bool:
    return "://" in value or "/" in value or chr(92) in value


def rebrand_source_text(source: str, *, preserve_legacy_storage: bool = False) -> tuple[str, int]:
    """Replace the product name only inside non-path, non-URL string literals."""
    changed = 0

    def replace_literal(match: re.Match[str]) -> str:
        nonlocal changed
        literal = match.group(0)
        width, body = _literal_parts(literal)
        if _is_path_or_url(body):
            return literal
        if preserve_legacy_storage and body == "Bannerlator":
            return literal
        updated, count = _BRAND.subn("Winlator Mali", body)
        if count:
            changed += count
            return literal[:width] + updated + literal[-width:]
        return literal

    return _LITERAL.sub(replace_literal, source), changed


def find_unbranded_literals(source: str, *, preserve_legacy_storage: bool = False) -> list[str]:
    """Return old-brand string literals that appear to be UI/data text, not paths or URLs."""
    found: list[str] = []
    for match in _LITERAL.finditer(source):
        _, body = _literal_parts(match.group(0))
        if _is_path_or_url(body):
            continue
        if preserve_legacy_storage and body == "Bannerlator":
            continue
        if _BRAND.search(body):
            found.append(body)
    return found


def _source_files(paths: Iterable[str | Path]) -> list[Path]:
    files: set[Path] = set()
    for raw in paths:
        path = Path(raw)
        if path.is_file() and path.suffix in _SOURCE_SUFFIXES:
            files.add(path)
        elif path.is_dir():
            files.update(item for item in path.rglob("*") if item.is_file() and item.suffix in _SOURCE_SUFFIXES)
        elif not path.exists():
            raise FileNotFoundError(f"branding audit path does not exist: {path}")
    return sorted(files)


def apply_branding(paths: Iterable[str | Path]) -> tuple[int, int]:
    changed_files = changed_literals = 0
    for path in _source_files(paths):
        original = path.read_text(encoding="utf-8")
        updated, count = rebrand_source_text(
            original,
            preserve_legacy_storage=path.name == "FmOps.kt",
        )
        if count:
            path.write_text(updated, encoding="utf-8")
            changed_files += 1
            changed_literals += count
    return changed_files, changed_literals


def audit_branding(paths: Iterable[str | Path]) -> list[str]:
    findings: list[str] = []
    for path in _source_files(paths):
        source = path.read_text(encoding="utf-8")
        old_literals = find_unbranded_literals(
            source,
            preserve_legacy_storage=path.name == "FmOps.kt",
        )
        if old_literals:
            findings.append(f"{path}: {old_literals[:3]}")
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("apply", "verify"))
    parser.add_argument("paths", nargs="+", help="Kotlin/Java files or directories")
    args = parser.parse_args()
    if args.action == "apply":
        files, literals = apply_branding(args.paths)
        print(f"updated {literals} display-text literal(s) in {files} source file(s)")
        return 0
    findings = audit_branding(args.paths)
    if findings:
        print("old product-name string literals remain:")
        for finding in findings:
            print(f"- {finding}")
        return 1
    print("verified: no old product-name literals in the checked source")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
