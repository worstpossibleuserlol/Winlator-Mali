import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "mali_gpu_report", Path(__file__).parents[1] / "tools" / "mali_gpu_report.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class MaliGpuReportTests(unittest.TestCase):
    def test_parse_getprop(self):
        props = MODULE.parse_getprop("[ro.product.model]: [Example Phone]\n[ro.board.platform]: [mt-example]\n")
        self.assertEqual(props["ro.product.model"], "Example Phone")
        self.assertEqual(props["ro.board.platform"], "mt-example")

    def test_parse_gles(self):
        info = MODULE.parse_gles_line("GLES: ARM, Mali-G610, OpenGL ES 3.2 v1.r44p0\n")
        self.assertEqual(info["vendor"], "ARM")
        self.assertEqual(info["renderer"], "Mali-G610")
        self.assertIn("3.2", info["version"])

    def test_identify_gpu(self):
        self.assertEqual(MODULE.identify_gpu({}, {"renderer": "Mali-G610"}), "Mali-G610")

    def test_empty_report_does_not_fail(self):
        with tempfile.TemporaryDirectory() as root:
            report = MODULE.collect_report("", "", root)
        self.assertEqual(report["schemaVersion"], 1)
        self.assertIsNone(report["graphics"]["gpu"])
        self.assertEqual(report["visibleDriverCandidates"], [])
        self.assertTrue(report["limitations"])


    def test_save_report_writes_valid_json(self):
        with tempfile.TemporaryDirectory() as root:
            output = Path(root) / "reports" / "mali-report.json"
            report = MODULE.collect_report("", "", root)
            saved = MODULE.save_report(report, output)
            self.assertEqual(saved, output)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), report)
            self.assertEqual(list(output.parent.glob("*.tmp")), [])

    def test_save_report_replaces_previous_file(self):
        with tempfile.TemporaryDirectory() as root:
            output = Path(root) / "report.json"
            output.write_text('{"old": true}', encoding="utf-8")
            MODULE.save_report({"new": True}, output)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), {"new": True})

if __name__ == "__main__":
    unittest.main()
