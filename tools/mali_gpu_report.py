#!/usr/bin/env python3
"""Read-only Android graphics inventory for Winlator Mali (no root required)."""
from __future__ import annotations
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

PROPERTY_KEYS = (
    "ro.product.manufacturer", "ro.product.model", "ro.board.platform",
    "ro.soc.manufacturer", "ro.soc.model", "ro.hardware", "ro.hardware.egl",
    "ro.hardware.vulkan", "ro.opengles.version", "ro.vendor.gpu.version",
    "ro.vendor.mali.version",
)
DRIVER_DIRECTORIES = (
    "vendor/lib64/hw", "vendor/lib64/egl", "system/lib64/hw",
    "odm/lib64/hw", "vendor/lib/hw", "vendor/lib/egl",
)

def run_read_only(command: list[str]) -> str:
    try:
        result = subprocess.run(command, check=False, capture_output=True, text=True, timeout=3)
    except (OSError, subprocess.SubprocessError):
        return ""
    return result.stdout or ""

def parse_getprop(output: str) -> dict[str, str]:
    properties: dict[str, str] = {}
    for line in output.splitlines():
        match = re.match(r"^\s*\[([^]]+)\]:\s*\[(.*)\]\s*$", line)
        if match:
            properties[match.group(1)] = match.group(2)
    return properties

def parse_gles_line(output: str) -> dict[str, str]:
    for line in output.splitlines():
        match = re.search(r"\bGLES:\s*(.*)", line, flags=re.IGNORECASE)
        if not match:
            continue
        parts = [part.strip() for part in match.group(1).split(",", 2)]
        if len(parts) == 3:
            return {"vendor": parts[0], "renderer": parts[1], "version": parts[2]}
        return {"raw": match.group(1).strip()}
    return {}

def identify_gpu(properties: dict[str, str], gles: dict[str, str]) -> str | None:
    property_values = [
        value for key, value in properties.items()
        if key.startswith(("ro.hardware", "ro.vendor.gpu", "ro.vendor.mali"))
    ]
    haystack = " ".join([gles.get("renderer", ""), gles.get("vendor", "")] + property_values)
    match = re.search(r"\b(Mali-[A-Za-z0-9-]+)\b", haystack, flags=re.IGNORECASE)
    return match.group(1) if match else None

def find_driver_candidates(root: str = "/") -> list[str]:
    found: set[str] = set()
    base = Path(root)
    for relative in DRIVER_DIRECTORIES:
        directory = base / relative
        try:
            for entry in directory.iterdir():
                name = entry.name.lower()
                if "vulkan" in name or "mali" in name:
                    found.add("/" + (Path(relative) / entry.name).as_posix())
        except OSError:
            continue
    return sorted(found)

def collect_report(getprop_output: str | None = None,
                   surfaceflinger_output: str | None = None,
                   root: str = "/") -> dict[str, object]:
    if getprop_output is None:
        getprop_output = run_read_only(["getprop"])
    if surfaceflinger_output is None:
        surfaceflinger_output = run_read_only(["dumpsys", "SurfaceFlinger"])
    all_properties = parse_getprop(getprop_output)
    props = {key: all_properties.get(key, "") for key in PROPERTY_KEYS}
    gles = parse_gles_line(surfaceflinger_output)
    return {
        "schemaVersion": 1,
        "device": {
            "manufacturer": props["ro.product.manufacturer"],
            "model": props["ro.product.model"],
            "socManufacturer": props["ro.soc.manufacturer"],
            "socModel": props["ro.soc.model"],
            "platform": props["ro.board.platform"],
            "hardware": props["ro.hardware"],
        },
        "graphics": {
            "gpu": identify_gpu(props, gles),
            "gles": gles,
            "eglImplementation": props["ro.hardware.egl"],
            "vulkanImplementation": props["ro.hardware.vulkan"],
            "openGLESVersionCode": props["ro.opengles.version"],
            "vendorGpuVersion": props["ro.vendor.gpu.version"],
            "vendorMaliVersion": props["ro.vendor.mali.version"],
        },
        "visibleDriverCandidates": find_driver_candidates(root),
        "limitations": [
            "Read-only inventory only; this is not a Vulkan capability or conformance test.",
            "A missing library may be hidden by Android linker namespaces or filesystem permissions.",
            "Driver availability does not prove compatibility with Wine, DXVK, or VKD3D."
        ],
    }


def save_report(report: dict[str, object], destination: str | Path) -> Path:
    """Write a JSON report atomically so an interrupted export cannot leave a partial file."""
    output = Path(destination).expanduser()
    output.parent.mkdir(parents=True, exist_ok=True)
    temp_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\\n",
            prefix=f".{output.name}.", suffix=".tmp",
            dir=output.parent, delete=False,
        ) as stream:
            temp_name = stream.name
            json.dump(report, stream, indent=2, sort_keys=True)
            stream.write("\\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, output)
        temp_name = None
        return output
    finally:
        if temp_name is not None:
            try:
                os.unlink(temp_name)
            except OSError:
                pass

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="/", help="filesystem root to inspect (for tests)")
    parser.add_argument("--text", action="store_true", help="print a compact text report")
    parser.add_argument("--output", type=Path, help="atomically save the full JSON report to this file")
    args = parser.parse_args()
    report = collect_report(root=args.root)
    if args.output:
        saved = save_report(report, args.output)
        print(f"saved JSON report: {saved}", file=sys.stderr)
    if args.text:
        print("Winlator Mali graphics inventory")
        for section in ("device", "graphics"):
            print(f"\n[{section}]")
            for key, value in report[section].items():
                print(f"{key}: {value}")
        print("\n[visible driver candidates]")
        for item in report["visibleDriverCandidates"]:
            print(item)
        print("\n[limitations]")
        for item in report["limitations"]:
            print(f"- {item}")
    else:
        print(json.dumps(report, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
