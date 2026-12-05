#!/usr/bin/env python3
"""Validate declarative per-game settings; arbitrary shell commands are not accepted."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

STATUSES = {"draft", "reported", "tested"}
RENDERERS = {"system", "virgl", "zink", "panvk", "unknown"}
TRANSLATORS = {"none", "dxvk", "vkd3d", "dxvk-vkd3d"}
BOX64_PRESETS = {"default", "compatibility", "performance"}
ALLOWED_SETTINGS = {"renderer", "translationLayer", "resolutionScale", "frameLimit", "box64Preset"}


def validate_document(document: Any) -> list[str]:
    if not isinstance(document, dict) or document.get("schemaVersion") != 1:
        return ["document must be an object with schemaVersion 1"]
    profiles = document.get("profiles")
    if not isinstance(profiles, list):
        return ["profiles must be a list"]
    errors: list[str] = []
    seen: set[str] = set()
    for index, profile in enumerate(profiles):
        prefix = f"profiles[{index}]"
        if not isinstance(profile, dict):
            errors.append(f"{prefix} must be an object")
            continue
        for field in ("id", "name", "executable", "status", "settings", "evidence"):
            if field not in profile:
                errors.append(f"{prefix}.{field} is required")
        profile_id = profile.get("id")
        if not isinstance(profile_id, str) or not profile_id.strip():
            errors.append(f"{prefix}.id must be a non-empty string")
        elif profile_id in seen:
            errors.append(f"{prefix}.id duplicates '{profile_id}'")
        else:
            seen.add(profile_id)
        for field in ("name", "executable"):
            if not isinstance(profile.get(field), str) or not profile[field].strip():
                errors.append(f"{prefix}.{field} must be a non-empty string")
        status = profile.get("status")
        if not isinstance(status, str) or status not in STATUSES:
            errors.append(f"{prefix}.status is unsupported")
        settings = profile.get("settings")
        if not isinstance(settings, dict):
            errors.append(f"{prefix}.settings must be an object")
        else:
            unknown = sorted(set(settings) - ALLOWED_SETTINGS)
            if unknown:
                errors.append(f"{prefix}.settings contains unsupported keys: {', '.join(unknown)}")
            if "renderer" in settings and (not isinstance(settings["renderer"], str) or settings["renderer"] not in RENDERERS):
                errors.append(f"{prefix}.settings.renderer is unsupported")
            if "translationLayer" in settings and (not isinstance(settings["translationLayer"], str) or settings["translationLayer"] not in TRANSLATORS):
                errors.append(f"{prefix}.settings.translationLayer is unsupported")
            scale = settings.get("resolutionScale")
            if scale is not None and (isinstance(scale, bool) or not isinstance(scale, (int, float)) or not 0.5 <= scale <= 2.0):
                errors.append(f"{prefix}.settings.resolutionScale must be between 0.5 and 2.0")
            limit = settings.get("frameLimit")
            if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or not 0 <= limit <= 240):
                errors.append(f"{prefix}.settings.frameLimit must be an integer from 0 to 240")
            if "box64Preset" in settings and (not isinstance(settings["box64Preset"], str) or settings["box64Preset"] not in BOX64_PRESETS):
                errors.append(f"{prefix}.settings.box64Preset is unsupported")
        evidence = profile.get("evidence")
        if not isinstance(evidence, list):
            errors.append(f"{prefix}.evidence must be a list")
            continue
        valid_evidence = False
        for evidence_index, item in enumerate(evidence):
            ep = f"{prefix}.evidence[{evidence_index}]"
            if not isinstance(item, dict):
                errors.append(f"{ep} must be an object")
                continue
            url = item.get("url")
            parsed = urlparse(url) if isinstance(url, str) else None
            if not parsed or parsed.scheme != "https" or not parsed.netloc:
                errors.append(f"{ep}.url must be an HTTPS URL")
            else:
                valid_evidence = True
            if not isinstance(item.get("scope"), str) or not item["scope"].strip():
                errors.append(f"{ep}.scope is required")
        if status == "tested" and not valid_evidence:
            errors.append(f"{prefix}: tested profiles require HTTPS evidence")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default="data/game-profiles.json")
    args = parser.parse_args()
    try:
        document = json.loads(Path(args.path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"invalid: {exc}")
        return 2
    errors = validate_document(document)
    if errors:
        print("game profile validation failed:")
        for error in errors:
            print("- " + error)
        return 1
    print(f"valid: {len(document['profiles'])} profile(s); settings are declarative and non-executable")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
