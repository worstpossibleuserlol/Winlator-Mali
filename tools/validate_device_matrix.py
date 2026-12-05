#!/usr/bin/env python3
"""Validate device compatibility records and the evidence behind their status."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

STATUSES = {"tested", "partial", "untested", "reference-only", "blocked"}
REQUIRED = ("id", "name", "soc", "gpu", "android", "status", "evidence", "notes")


def is_https_url(value: Any) -> bool:
    parsed = urlparse(value) if isinstance(value, str) else None
    return bool(parsed and parsed.scheme == "https" and parsed.netloc)


def validate_document(document: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(document, dict) or document.get("schemaVersion") != 1:
        return ["document must be an object with schemaVersion 1"]
    devices = document.get("devices")
    if not isinstance(devices, list):
        return ["devices must be a list"]
    seen: set[str] = set()
    for index, device in enumerate(devices):
        prefix = f"devices[{index}]"
        if not isinstance(device, dict):
            errors.append(f"{prefix} must be an object")
            continue
        for field in REQUIRED:
            if field not in device:
                errors.append(f"{prefix}.{field} is required")
        if any(not isinstance(device.get(field), str) or not device[field].strip()
               for field in ("id", "name", "soc", "gpu", "android", "notes")):
            errors.append(f"{prefix} identity and notes fields must be non-empty strings")
        device_id = device.get("id")
        if isinstance(device_id, str):
            if device_id in seen:
                errors.append(f"{prefix}.id duplicates '{device_id}'")
            seen.add(device_id)
        status = device.get("status")
        if not isinstance(status, str) or status not in STATUSES:
            errors.append(f"{prefix}.status must be one of {', '.join(sorted(STATUSES))}")
        evidence = device.get("evidence")
        if not isinstance(evidence, list):
            errors.append(f"{prefix}.evidence must be a list")
            continue
        device_test = False
        for evidence_index, item in enumerate(evidence):
            ep = f"{prefix}.evidence[{evidence_index}]"
            if not isinstance(item, dict):
                errors.append(f"{ep} must be an object")
                continue
            if not isinstance(item.get("kind"), str) or not item["kind"].strip():
                errors.append(f"{ep}.kind is required")
            if not is_https_url(item.get("url")):
                errors.append(f"{ep}.url must be an HTTPS URL")
            if not isinstance(item.get("scope"), str) or not item["scope"].strip():
                errors.append(f"{ep}.scope is required")
            if item.get("kind") == "device-test":
                device_test = True
                if not isinstance(item.get("date"), str) or not item["date"].strip():
                    errors.append(f"{ep}.date is required for device-test evidence")
        if status == "tested" and not device_test:
            errors.append(f"{prefix}: status 'tested' requires device-test evidence")
        if isinstance(status, str) and status in {"untested", "reference-only"} and device_test:
            errors.append(f"{prefix}: {status} cannot include device-test evidence")
        if status == "partial" and not evidence:
            errors.append(f"{prefix}: status 'partial' requires at least one evidence item")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default="data/device-compatibility.json")
    args = parser.parse_args()
    try:
        document = json.loads(Path(args.path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"invalid: {exc}")
        return 2
    errors = validate_document(document)
    if errors:
        print("device matrix validation failed:")
        for error in errors:
            print("- " + error)
        return 1
    print(f"valid: {len(document['devices'])} device record(s); status claims are evidence-checked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
