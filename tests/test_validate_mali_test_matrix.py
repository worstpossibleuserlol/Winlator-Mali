from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from tools.validate_mali_test_matrix import validate_document


MATRIX_PATH = Path(__file__).parents[1] / "mali" / "compatibility" / "g610-test-matrix.json"
BASE = json.loads(MATRIX_PATH.read_text(encoding="utf-8")) if MATRIX_PATH.exists() else {
    "schemaVersion": 1,
    "targetDeviceProfile": "infinix-x6887-dimensity-7100-mali-g610-mc2",
    "tests": [{
        "id": "vulkan-smoke", "area": "vulkan", "objective": "Probe Vulkan.",
        "passCriteria": "Probe completes.", "status": "not-run", "evidence": [],
        "notes": "No device test recorded."
    }]
}


class MaliTestMatrixTests(unittest.TestCase):
    def test_unrun_matrix_is_valid(self):
        self.assertEqual(validate_document(copy.deepcopy(BASE)), [])

    def test_pass_requires_device_evidence(self):
        document = copy.deepcopy(BASE)
        document["tests"][0]["status"] = "passed"
        errors = validate_document(document)
        self.assertTrue(any("requires device evidence" in error for error in errors))

    def test_evidence_must_match_target_device_and_status(self):
        document = copy.deepcopy(BASE)
        test = document["tests"][0]
        test["status"] = "passed"
        test["evidence"] = [{
            "deviceProfileId": "different-device",
            "date": "2026-12-05",
            "androidBuild": "Android test build",
            "gpuRenderer": "Mali-G610",
            "driverVersion": "OEM driver",
            "winlatorVersion": "dev build",
            "result": "failed",
            "logReference": "logs/vulkan.txt",
            "summary": "Example test evidence."
        }]
        errors = validate_document(document)
        self.assertTrue(any("must match targetDeviceProfile" in error for error in errors))
        self.assertTrue(any("must match the test status" in error for error in errors))

    def test_invalid_date_is_rejected(self):
        document = copy.deepcopy(BASE)
        test = document["tests"][0]
        test["status"] = "failed"
        test["evidence"] = [{
            "deviceProfileId": document["targetDeviceProfile"],
            "date": "not-a-date",
            "androidBuild": "Android test build",
            "gpuRenderer": "Mali-G610",
            "driverVersion": "OEM driver",
            "winlatorVersion": "dev build",
            "result": "failed",
            "logReference": "logs/vulkan.txt",
            "summary": "Example failed test."
        }]
        self.assertTrue(any(".date must use YYYY-MM-DD" in error
                            for error in validate_document(document)))

    def test_compact_date_is_rejected(self):
        document = copy.deepcopy(BASE)
        test = document["tests"][0]
        test["status"] = "passed"
        test["evidence"] = [{
            "deviceProfileId": document["targetDeviceProfile"],
            "date": "20261205",
            "androidBuild": "Android test build",
            "gpuRenderer": "Mali-G610",
            "driverVersion": "OEM driver",
            "winlatorVersion": "dev build",
            "result": "passed",
            "logReference": "logs/vulkan.txt",
            "summary": "Example test evidence."
        }]
        self.assertTrue(any(".date must use YYYY-MM-DD" in error
                            for error in validate_document(document)))

    def test_duplicate_test_ids_are_rejected(self):
        document = copy.deepcopy(BASE)
        document["tests"].append(copy.deepcopy(document["tests"][0]))
        self.assertTrue(any("duplicates" in error for error in validate_document(document)))

    def test_malformed_status_does_not_crash(self):
        document = copy.deepcopy(BASE)
        document["tests"][0]["status"] = []
        self.assertTrue(validate_document(document))


if __name__ == "__main__":
    unittest.main()
