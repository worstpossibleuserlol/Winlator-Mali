from __future__ import annotations
import unittest
from tools.compare_gpu_reports import compare_reports
from tools.validate_device_matrix import validate_document as validate_devices
from tools.validate_runtime_catalog import validate_document as validate_runtimes
from tools.validate_game_profiles import validate_document as validate_profiles


class CompareGpuReportsTests(unittest.TestCase):
    def report(self, gpu="Mali-G610", candidates=None):
        return {"schemaVersion": 1, "device": {"model": "Example"},
                "graphics": {"gpu": gpu, "vulkanImplementation": "vulkan.default"},
                "visibleDriverCandidates": candidates or []}

    def test_detects_gpu_and_driver_changes(self):
        result = compare_reports(self.report(), self.report("Mali-G610 MC2", ["/vendor/lib64/hw/vulkan.mali.so"]))
        self.assertTrue(result["changed"])
        self.assertIn("graphics.gpu", result["changes"])
        self.assertEqual(result["changes"]["visibleDriverCandidates"]["added"], ["/vendor/lib64/hw/vulkan.mali.so"])

    def test_identical_reports_are_unchanged(self):
        self.assertFalse(compare_reports(self.report(), self.report())["changed"])


class DeviceMatrixTests(unittest.TestCase):
    def test_target_device_is_honestly_unverified(self):
        doc = {"schemaVersion": 1, "devices": [{"id": "target", "name": "Target",
               "soc": "SoC", "gpu": "Mali", "android": "Android", "status": "untested",
               "evidence": [], "notes": "No device test recorded."}]}
        self.assertEqual(validate_devices(doc), [])

    def test_tested_requires_device_test_evidence(self):
        doc = {"schemaVersion": 1, "devices": [{"id": "target", "name": "Target",
               "soc": "SoC", "gpu": "Mali", "android": "Android", "status": "tested",
               "evidence": [], "notes": "Claims tested without evidence."}]}
        self.assertTrue(any("requires device-test evidence" in e for e in validate_devices(doc)))

    def test_malformed_status_does_not_crash(self):
        doc = {"schemaVersion": 1, "devices": [{"id": "target", "name": "Target",
               "soc": "SoC", "gpu": "Mali", "android": "Android", "status": [],
               "evidence": [], "notes": "Malformed status."}]}
        self.assertTrue(validate_devices(doc))


class RuntimeCatalogTests(unittest.TestCase):
    def test_empty_metadata_catalog_is_valid(self):
        self.assertEqual(validate_runtimes({"schemaVersion": 1, "packages": []}), [])

    def test_checksum_status_requires_sha256(self):
        package = {"id": "runtime", "name": "Runtime", "kind": "box64", "version": "1",
                   "architecture": "arm64", "sourceUrl": "https://example.com/runtime",
                   "license": "MIT", "status": "checksum-present", "sha256": "bad"}
        errors = validate_runtimes({"schemaVersion": 1, "packages": [package]})
        self.assertTrue(any("64 hexadecimal" in e for e in errors))

    def test_malformed_enum_types_do_not_crash(self):
        package = {"id": "runtime", "name": "Runtime", "kind": [], "version": "1",
                   "architecture": {}, "sourceUrl": "https://example.com/runtime",
                   "license": "MIT", "status": []}
        self.assertTrue(validate_runtimes({"schemaVersion": 1, "packages": [package]}))


class GameProfileTests(unittest.TestCase):
    def test_empty_profile_catalog_is_valid(self):
        self.assertEqual(validate_profiles({"schemaVersion": 1, "profiles": []}), [])

    def test_rejects_arbitrary_command_setting(self):
        profile = {"id": "p1", "name": "Draft", "executable": "game.exe", "status": "draft",
                   "settings": {"shellCommand": "unsafe"}, "evidence": []}
        errors = validate_profiles({"schemaVersion": 1, "profiles": [profile]})
        self.assertTrue(any("unsupported keys" in e for e in errors))

    def test_tested_profile_requires_evidence(self):
        profile = {"id": "p1", "name": "Tested", "executable": "game.exe", "status": "tested",
                   "settings": {"renderer": "system", "frameLimit": 60}, "evidence": []}
        errors = validate_profiles({"schemaVersion": 1, "profiles": [profile]})
        self.assertTrue(any("require HTTPS evidence" in e for e in errors))

    def test_malformed_enum_values_do_not_crash(self):
        profile = {"id": "p2", "name": "Malformed", "executable": "game.exe", "status": [],
                   "settings": {"renderer": [], "translationLayer": {}, "box64Preset": []}, "evidence": []}
        self.assertTrue(validate_profiles({"schemaVersion": 1, "profiles": [profile]}))


if __name__ == "__main__":
    unittest.main()
