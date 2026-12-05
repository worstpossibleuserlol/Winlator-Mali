#!/usr/bin/env python3
"""Validate an externally supplied WCP catalogue without downloading packages."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

REQUIRED_FIELDS = ("type", "verName", "verCode", "remoteUrl")


def _non_empty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _valid_release_url(value: str) -> bool:
    try:
        parsed = urlparse(value)
        port = parsed.port
    except ValueError:
        return False
    if parsed.scheme.lower() != "https" or parsed.hostname != "github.com":
        return False
    if parsed.username is not None or parsed.password is not None or port is not None:
        return False
    if parsed.query or parsed.fragment:
        return False
    parts = [unquote(part) for part in parsed.path.split("/") if part]
    if len(parts) != 6:
        return False
    owner, repository, releases, download, tag, asset = parts
    if releases != "releases" or download != "download":
        return False
    if any(part in {"", ".", ".."} or "/" in part or chr(92) in part for part in parts):
        return False
    return bool(owner and repository and tag and asset)


def validate_catalog(entries: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(entries, list):
        return ["catalog root must be a JSON array"]
    seen: set[tuple[str, str, str]] = set()
    for index, entry in enumerate(entries):
        prefix = f"entry[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{prefix}: must be an object")
            continue
        for field in REQUIRED_FIELDS:
            if field not in entry:
                errors.append(f"{prefix}: missing {field}")
        kind = entry.get("type")
        version = entry.get("verName")
        version_code = entry.get("verCode")
        remote_url = entry.get("remoteUrl")
        if not _non_empty(kind):
            errors.append(f"{prefix}: type must be a non-empty string")
        if not _non_empty(version):
            errors.append(f"{prefix}: verName must be a non-empty string")
        if isinstance(version_code, bool) or not isinstance(version_code, (str, int)):
            errors.append(f"{prefix}: verCode must be a string or integer (not boolean)")
        elif isinstance(version_code, str) and not version_code.strip():
            errors.append(f"{prefix}: verCode must not be empty")
        if not isinstance(remote_url, str) or not _valid_release_url(remote_url):
            errors.append(f"{prefix}: remoteUrl must be a direct HTTPS github.com release asset URL")
        if _non_empty(kind) and _non_empty(version) and isinstance(remote_url, str):
            key = (kind, version, remote_url)
            if key in seen:
                errors.append(f"{prefix}: duplicate package record")
            seen.add(key)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path, help="path to an already-downloaded pack.json file")
    args = parser.parse_args()
    try:
        data = json.loads(args.catalog.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"invalid catalogue: {exc}")
        return 2
    errors = validate_catalog(data)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"valid: {len(data)} WCP catalogue entries")
    print("validation does not download, authenticate, or install any package")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
