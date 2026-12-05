#!/usr/bin/env python3
"""Validate runtime metadata without downloading or executing packages."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

KINDS = {"wine", "proton", "box64", "box86", "dxvk", "vkd3d", "wrapper", "driver"}
ARCHES = {"arm64", "arm64ec", "x86", "x86_64", "universal"}
STATUSES = {"metadata-only", "checksum-present", "blocked"}
SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")
FIELDS = ("id", "name", "kind", "version", "architecture", "sourceUrl", "license", "status")


def validate_document(document: Any) -> list[str]:
    if not isinstance(document, dict) or document.get("schemaVersion") != 1:
        return ["document must be an object with schemaVersion 1"]
    packages = document.get("packages")
    if not isinstance(packages, list):
        return ["packages must be a list"]
    errors: list[str] = []
    seen: set[str] = set()
    for index, package in enumerate(packages):
        prefix = f"packages[{index}]"
        if not isinstance(package, dict):
            errors.append(f"{prefix} must be an object")
            continue
        for field in FIELDS:
            if field not in package:
                errors.append(f"{prefix}.{field} is required")
        for field in ("id", "name", "version", "license"):
            if not isinstance(package.get(field), str) or not package[field].strip():
                errors.append(f"{prefix}.{field} must be a non-empty string")
        package_id = package.get("id")
        if isinstance(package_id, str):
            if package_id in seen:
                errors.append(f"{prefix}.id duplicates '{package_id}'")
            seen.add(package_id)
        kind = package.get("kind")
        if not isinstance(kind, str) or kind not in KINDS:
            errors.append(f"{prefix}.kind is unsupported")
        architecture = package.get("architecture")
        if not isinstance(architecture, str) or architecture not in ARCHES:
            errors.append(f"{prefix}.architecture is unsupported")
        status = package.get("status")
        if not isinstance(status, str) or status not in STATUSES:
            errors.append(f"{prefix}.status is unsupported")
        source = package.get("sourceUrl")
        parsed = urlparse(source) if isinstance(source, str) else None
        if not parsed or parsed.scheme != "https" or not parsed.netloc:
            errors.append(f"{prefix}.sourceUrl must be an HTTPS URL")
        checksum = package.get("sha256")
        if status == "checksum-present" and (not isinstance(checksum, str) or not SHA256.fullmatch(checksum)):
            errors.append(f"{prefix}.sha256 must contain exactly 64 hexadecimal characters")
        if status != "checksum-present" and checksum not in (None, ""):
            errors.append(f"{prefix}.sha256 is only allowed when status is checksum-present")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default="data/runtime-catalog.json")
    args = parser.parse_args()
    try:
        document = json.loads(Path(args.path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"invalid: {exc}")
        return 2
    errors = validate_document(document)
    if errors:
        print("runtime catalog validation failed:")
        for error in errors:
            print("- " + error)
        return 1
    print(f"valid: {len(document['packages'])} runtime metadata record(s); no packages were downloaded or executed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
