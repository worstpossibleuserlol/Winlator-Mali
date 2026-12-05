#!/usr/bin/env python3
"""Validate a Winlator WCP Hub pack.json catalog without downloading packages."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from urllib.parse import urlparse
from typing import Any

REQUIRED_FIELDS = ("type", "verName", "verCode", "remoteUrl")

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
        kind, version = entry.get("type"), entry.get("verName")
        version_code, remote_url = entry.get("verCode"), entry.get("remoteUrl")
        if not isinstance(kind, str) or not kind.strip():
            errors.append(f"{prefix}: type must be a non-empty string")
        if not isinstance(version, str) or not version.strip():
            errors.append(f"{prefix}: verName must be a non-empty string")
        if not isinstance(version_code, (str, int)):
            errors.append(f"{prefix}: verCode must be a string or integer")
        if not isinstance(remote_url, str):
            errors.append(f"{prefix}: remoteUrl must be a string")
            continue
        parsed = urlparse(remote_url)
        if parsed.scheme != "https" or parsed.hostname != "github.com":
            errors.append(f"{prefix}: remoteUrl must use https://github.com/")
        elif "/releases/download/" not in parsed.path:
            errors.append(f"{prefix}: remoteUrl must point to a GitHub release asset")
        if isinstance(kind, str) and isinstance(version, str):
            key = (kind, version, remote_url)
            if key in seen:
                errors.append(f"{prefix}: duplicate package record")
            seen.add(key)
    return errors

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path, help="path to upstream pack.json")
    args = parser.parse_args()
    try:
        data = json.loads(args.catalog.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        parser.error(f"cannot read catalog: {exc}")
    errors = validate_catalog(data)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"OK: validated {len(data)} WCP package entries")
    print("Note: validation does not verify package contents, signatures, ABI, or safety.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
