#!/usr/bin/env python3
"""Validate Mali driver policy and profile/matrix consistency."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any

ALLOWED_STATUSES = {"untested", "tested", "blocked", "experimental"}


def validate_documents(driver_matrix: Any, panvk: Any, profile: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(driver_matrix, dict) or driver_matrix.get("schemaVersion") != 1:
        return ["driver matrix must be an object with schemaVersion 1"]
    if not isinstance(panvk, dict) or panvk.get("schemaVersion") != 1:
        return ["PanVK capabilities must be an object with schemaVersion 1"]
    if not isinstance(profile, dict) or profile.get("schemaVersion") != 1:
        return ["device profile must be an object with schemaVersion 1"]

    policy = driver_matrix.get("policy")
    if not isinstance(policy, dict):
        errors.append("driver matrix policy must be an object")
    else:
        if policy.get("defaultDriver") != "oem":
            errors.append("defaultDriver must remain oem")
        if policy.get("experimentalDriversRequireExplicitOptIn") is not True:
            errors.append("experimental drivers must require explicit opt-in")
        if policy.get("neverAutoSwitchDrivers") is not True:
            errors.append("automatic driver switching must remain disabled")
        if policy.get("requireRuntimeVulkanProbe") is not True:
            errors.append("runtime Vulkan probing must be required")

    devices = driver_matrix.get("devices")
    if not isinstance(devices, list) or not devices:
        errors.append("driver matrix devices must be a non-empty list")
        devices = []
    seen: set[str] = set()
    for index, item in enumerate(devices):
        prefix = f"devices[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix} must be an object")
            continue
        gpu = item.get("gpu")
        if not isinstance(gpu, str) or not gpu.strip():
            errors.append(f"{prefix}.gpu must be a non-empty string")
            continue
        if gpu in seen:
            errors.append(f"{prefix}.gpu duplicates {gpu}")
        seen.add(gpu)
        panvk_entry = item.get("panvk")
        if panvk_entry is None:
            continue
        if not isinstance(panvk_entry, dict):
            errors.append(f"{prefix}.panvk must be an object")
            continue
        status = panvk_entry.get("deviceTestStatus")
        if not isinstance(status, str) or status not in ALLOWED_STATUSES:
            errors.append(f"{prefix}.panvk.deviceTestStatus is invalid")
        evidence = panvk_entry.get("deviceTestEvidence")
        if not isinstance(evidence, list):
            errors.append(f"{prefix}.panvk.deviceTestEvidence must be a list")
            evidence = []
        if status == "tested" and not evidence:
            errors.append(f"{prefix}: tested PanVK devices require evidence")
        if panvk_entry.get("enableByDefault") is not False:
            errors.append(f"{prefix}: PanVK must not be enabled by default")
        source = panvk_entry.get("source")
        if not isinstance(source, str) or not source.startswith("https://"):
            errors.append(f"{prefix}.panvk.source must be an HTTPS source URL")
        if gpu == "Mali-G610":
            if status != "untested":
                errors.append("Mali-G610 PanVK deviceTestStatus must remain untested")
            if item.get("recommendedDriver") != "oem":
                errors.append("Mali-G610 recommendedDriver must remain oem")

    panvk_policy = panvk.get("policy")
    if not isinstance(panvk_policy, dict):
        errors.append("PanVK policy must be an object")
    else:
        for key in ("oemDriverRemainsDefault", "panvkIsExperimental", "requiresPerDeviceValidation"):
            if panvk_policy.get(key) is not True:
                errors.append(f"PanVK policy {key} must be true")
        if panvk_policy.get("g610AutoEnable") is not False:
            errors.append("PanVK G610 auto-enable must be false")

    architecture_rows = panvk.get("architectureRows")
    if not isinstance(architecture_rows, list):
        errors.append("PanVK architectureRows must be a list")
        architecture_rows = []
    g610_listed = any(
        isinstance(row, dict) and isinstance(row.get("examples"), list) and "Mali-G610" in row["examples"]
        for row in architecture_rows
    )
    if not g610_listed:
        errors.append("PanVK architecture rows must record the Mali-G610 source listing")

    graphics = profile.get("graphicsDefaults")
    if not isinstance(graphics, dict):
        errors.append("device profile graphicsDefaults must be an object")
    else:
        if graphics.get("driver") != "oem-system":
            errors.append("Infinix device profile must keep oem-system as default")
        if graphics.get("customDriverAutoload") is not False:
            errors.append("custom-driver autoload must remain disabled")
        if graphics.get("automaticDriverSwitching") is not False:
            errors.append("automatic driver switching must remain disabled")
        if graphics.get("requireRuntimeVulkanProbe") is not True:
            errors.append("device profile must require runtime Vulkan probing")

    validation = profile.get("validation")
    if not isinstance(validation, dict) or validation.get("status") != "untested":
        errors.append("Infinix Mali-G610 device profile must remain untested until evidence exists")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", type=Path, default=Path("mali/driver-matrix.json"))
    parser.add_argument("--panvk", type=Path, default=Path("mali/panvk-capabilities.json"))
    parser.add_argument("--profile", type=Path, default=Path("mali/device-profiles/infinix-x6887-g610-mc2.json"))
    args = parser.parse_args()
    try:
        matrix = json.loads(args.matrix.read_text(encoding="utf-8"))
        panvk = json.loads(args.panvk.read_text(encoding="utf-8"))
        profile = json.loads(args.profile.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"invalid: {exc}")
        return 2
    errors = validate_documents(matrix, panvk, profile)
    if errors:
        print("Mali driver matrix validation failed:")
        for error in errors:
            print("- " + error)
        return 1
    print("valid: OEM-default Mali policy, PanVK capability metadata and Infinix device profile")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
