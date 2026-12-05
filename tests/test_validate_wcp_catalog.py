import importlib.util
import unittest
from pathlib import Path
SPEC = importlib.util.spec_from_file_location(
    "validate_wcp_catalog", Path(__file__).parents[1] / "tools" / "validate_wcp_catalog.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class WcpCatalogTests(unittest.TestCase):
    def test_accepts_valid_release_asset(self):
        entries = [{"type":"DXVK","verName":"3.2","verCode":"0",
          "remoteUrl":"https://github.com/example/project/releases/download/v3.2/dxvk.wcp"}]
        self.assertEqual(MODULE.validate_catalog(entries), [])
    def test_rejects_non_github_url(self):
        entries = [{"type":"DXVK","verName":"3.2","verCode":"0",
          "remoteUrl":"http://example.org/dxvk.wcp"}]
        self.assertTrue(any("https://github.com/" in e for e in MODULE.validate_catalog(entries)))
    def test_rejects_duplicate_records(self):
        item = {"type":"FEXCore","verName":"2612","verCode":"0",
          "remoteUrl":"https://github.com/example/project/releases/download/2612/fex.wcp"}
        self.assertTrue(any("duplicate" in e for e in MODULE.validate_catalog([item,item])))
    def test_rejects_non_array_root(self):
        self.assertTrue(MODULE.validate_catalog({"type":"DXVK"}))

if __name__ == "__main__":
    unittest.main()
