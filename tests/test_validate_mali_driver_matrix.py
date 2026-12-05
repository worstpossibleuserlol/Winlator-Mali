from __future__ import annotations
import copy
import json
import unittest
from pathlib import Path
from tools.validate_mali_driver_matrix import validate_documents

ROOT = Path(__file__).parents[1]
MATRIX = json.loads((ROOT / "mali/driver-matrix.json").read_text(encoding="utf-8"))
PANVK = json.loads((ROOT / "mali/panvk-capabilities.json").read_text(encoding="utf-8"))
PROFILE = json.loads((ROOT / "mali/device-profiles/infinix-x6887-g610-mc2.json").read_text(encoding="utf-8"))


class MaliDriverMatrixTests(unittest.TestCase):
    def test_checked_in_policy_is_valid(self):
        self.assertEqual(validate_documents(copy.deepcopy(MATRIX), copy.deepcopy(PANVK), copy.deepcopy(PROFILE)), [])

    def test_experimental_driver_cannot_be_default(self):
        matrix = copy.deepcopy(MATRIX)
        matrix["policy"]["defaultDriver"] = "panvk"
        self.assertTrue(any("defaultDriver must remain oem" in e for e in validate_documents(matrix, PANVK, PROFILE)))

    def test_g610_cannot_be_marked_tested_without_evidence(self):
        matrix = copy.deepcopy(MATRIX)
        matrix["devices"][0]["panvk"]["deviceTestStatus"] = "tested"
        errors = validate_documents(matrix, PANVK, PROFILE)
        self.assertTrue(any("must remain untested" in e for e in errors))
        self.assertTrue(any("require evidence" in e for e in errors))

    def test_profile_cannot_autoload_custom_driver(self):
        profile = copy.deepcopy(PROFILE)
        profile["graphicsDefaults"]["customDriverAutoload"] = True
        self.assertTrue(any("autoload must remain disabled" in e for e in validate_documents(MATRIX, PANVK, profile)))

    def test_panvk_must_not_auto_enable_g610(self):
        panvk = copy.deepcopy(PANVK)
        panvk["policy"]["g610AutoEnable"] = True
        self.assertTrue(any("auto-enable must be false" in e for e in validate_documents(MATRIX, panvk, PROFILE)))

    def test_unhashable_status_does_not_crash(self):
        matrix = copy.deepcopy(MATRIX)
        matrix["devices"][0]["panvk"]["deviceTestStatus"] = []
        self.assertTrue(validate_documents(matrix, PANVK, PROFILE))


if __name__ == "__main__":
    unittest.main()
