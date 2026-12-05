#!/usr/bin/env python3
"""Compare two read-only Winlator Mali GPU inventory JSON reports."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any

FIELDS = {
    "device": ("manufacturer", "model", "socManufacturer", "socModel", "platform", "hardware"),
    "graphics": ("gpu", "gles", "eglImplementation", "vulkanImplementation",
                 "openGLESVersionCode", "vendorGpuVersion", "vendorMaliVersion"),
}


def load_report(path: str | Path) -> dict[str, Any]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read report {path}: {exc}") from exc
    if not isinstance(data, dict) or data.get("schemaVersion") != 1:
        raise ValueError(f"{path}: expected report schemaVersion 1")
    for section in ("device", "graphics"):
        if not isinstance(data.get(section), dict):
            raise ValueError(f"{path}: missing object section '{section}'")
    candidates = data.get("visibleDriverCandidates", [])
    if not isinstance(candidates, list) or not all(isinstance(item, str) for item in candidates):
        raise ValueError(f"{path}: visibleDriverCandidates must be a list of strings")
    return data


def compare_reports(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    changes: dict[str, dict[str, Any]] = {}
    for section, keys in FIELDS.items():
        for key in keys:
            old, new = before[section].get(key), after[section].get(key)
            if old != new:
                changes[f"{section}.{key}"] = {"before": old, "after": new}
    old_drivers = sorted(set(before.get("visibleDriverCandidates", [])))
    new_drivers = sorted(set(after.get("visibleDriverCandidates", [])))
    if old_drivers != new_drivers:
        changes["visibleDriverCandidates"] = {
            "before": old_drivers, "after": new_drivers,
            "added": sorted(set(new_drivers) - set(old_drivers)),
            "removed": sorted(set(old_drivers) - set(new_drivers)),
        }
    return {"schemaVersion": 1, "changed": bool(changes), "changes": changes,
            "limitations": [
                "A report difference does not prove a performance or compatibility change.",
                "The inventory is read-only and is not a Vulkan conformance test.",
            ]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", required=True, help="previous inventory JSON")
    parser.add_argument("--after", required=True, help="new inventory JSON")
    parser.add_argument("--text", action="store_true", help="print a compact text summary")
    args = parser.parse_args()
    try:
        result = compare_reports(load_report(args.before), load_report(args.after))
    except ValueError as exc:
        parser.error(str(exc))
    if args.text:
        print("GPU inventory comparison: " + ("changes found" if result["changed"] else "no changes"))
        for key, change in result["changes"].items():
            print(f"{key}: {change['before']!r} -> {change['after']!r}")
        for note in result["limitations"]:
            print("- " + note)
    else:
        print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
