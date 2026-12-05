#!/usr/bin/env python3
"""Validate Mali compatibility test records and evidence consistency."""
from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path
from typing import Any

STATUSES = {"not-run", "passed", "failed", "blocked", "not-applicable"}
REQUIRED_TEST_FIELDS = ("id", "area", "objective", "passCriteria", "status", "evidence", "notes")
REQUIRED_EVIDENCE_FIELDS = (
    "deviceProfileId", "date", "androidBuild", "gpuRenderer",
    "driverVersion", "winlatorVersion", "result", "logReference", "summary",
)


def _non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_document(document: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(document, dict) or document.get("schemaVersion") != 1:
        return ["document must be an object with schemaVersion 1"]

    profile_id = document.get("targetDeviceProfile")
    if not _non_empty_string(profile_id):
        errors.append("targetDeviceProfile must be a non-empty string")

    tests = document.get("tests")
    if not isinstance(tests, list) or not tests:
        return errors + ["tests must be a non-empty list"]

    seen: set[str] = set()
    for index, test in enumerate(tests):
        prefix = f"tests[{index}]"
        if not isinstance(test, dict):
            errors.append(f"{prefix} must be an object")
            continue

        for field in REQUIRED_TEST_FIELDS:
            if field not in test:
                errors.append(f"{prefix}.{field} is required")

        for field in ("id", "area", "objective", "passCriteria", "notes"):
            if not _non_empty_string(test.get(field)):
                errors.append(f"{prefix}.{field} must be a non-empty string")

        test_id = test.get("id")
        if isinstance(test_id, str):
            if test_id in seen:
                errors.append(f"{prefix}.id duplicates '{test_id}'")
            seen.add(test_id)

        status = test.get("status")
        valid_status = isinstance(status, str) and status in STATUSES
        if not valid_status:
            errors.append(f"{prefix}.status must be one of {', '.join(sorted(STATUSES))}")

        evidence = test.get("evidence")
        if not isinstance(evidence, list):
            errors.append(f"{prefix}.evidence must be a list")
            continue

        if valid_status and status in {"passed", "failed"} and not evidence:
            errors.append(f"{prefix}: status '{status}' requires device evidence")

        for evidence_index, item in enumerate(evidence):
            ep = f"{prefix}.evidence[{evidence_index}]"
            if not isinstance(item, dict):
                errors.append(f"{ep} must be an object")
                continue

            for field in REQUIRED_EVIDENCE_FIELDS:
                if not _non_empty_string(item.get(field)):
                    errors.append(f"{ep}.{field} must be a non-empty string")

            evidence_device = item.get("deviceProfileId")
            if (_non_empty_string(evidence_device) and _non_empty_string(profile_id)
                    and evidence_device != profile_id):
                errors.append(f"{ep}.deviceProfileId must match targetDeviceProfile")

            evidence_result = item.get("result")
            valid_result = isinstance(evidence_result, str) and evidence_result in {"passed", "failed"}
            if not valid_result:
                errors.append(f"{ep}.result must be passed or failed")
            elif valid_status and status in {"passed", "failed"} and evidence_result != status:
                errors.append(f"{ep}.result must match the test status")

            evidence_date = item.get("date")
            if _non_empty_string(evidence_date):
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", evidence_date):
                    errors.append(f"{ep}.date must use YYYY-MM-DD format")
                else:
                    try:
                        date.fromisoformat(evidence_date)
                    except ValueError:
                        errors.append(f"{ep}.date must be a real calendar date")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default="mali/compatibility/g610-test-matrix.json")
    args = parser.parse_args()
    try:
        document = json.loads(Path(args.path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"invalid: {exc}")
        return 2

    errors = validate_document(document)
    if errors:
        print("Mali compatibility matrix validation failed:")
        for error in errors:
            print("- " + error)
        return 1

    print(f"valid: {len(document['tests'])} Mali compatibility test record(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
