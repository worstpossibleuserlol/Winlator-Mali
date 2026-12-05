from __future__ import annotations
import unittest
from tools.validate_wcp_catalog import validate_catalog


def entry(**updates):
    value = {
        "type": "DXVK",
        "verName": "3.2",
        "verCode": "0",
        "remoteUrl": "https://github.com/example/project/releases/download/v3.2/dxvk.wcp",
    }
    value.update(updates)
    return value


class WcpCatalogTests(unittest.TestCase):
    def test_accepts_direct_release_asset(self):
        self.assertEqual(validate_catalog([entry()]), [])

    def test_rejects_non_github_url(self):
        self.assertTrue(validate_catalog([entry(remoteUrl="https://example.org/dxvk.wcp")]))

    def test_rejects_credentials_and_lookalike_host(self):
        self.assertTrue(validate_catalog([entry(remoteUrl="https://github.com@evil.example/x/y/releases/download/v1/pkg.wcp")]))
        self.assertTrue(validate_catalog([entry(remoteUrl="https://github.com.evil.example/x/y/releases/download/v1/pkg.wcp")]))

    def test_rejects_query_fragment_and_port(self):
        urls = [
            "https://github.com/example/project/releases/download/v1/pkg.wcp?download=1",
            "https://github.com/example/project/releases/download/v1/pkg.wcp#mirror",
            "https://github.com:8443/example/project/releases/download/v1/pkg.wcp",
            "https://github.com:abc/example/project/releases/download/v1/pkg.wcp",
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertTrue(validate_catalog([entry(remoteUrl=url)]))

    def test_rejects_non_release_asset_paths(self):
        self.assertTrue(validate_catalog([entry(remoteUrl="https://github.com/example/project/archive/refs/heads/main.zip")]))
        self.assertTrue(validate_catalog([entry(remoteUrl="https://github.com/example/project/releases/download/v1/../pkg.wcp")]))

    def test_rejects_boolean_version_code(self):
        self.assertTrue(any("not boolean" in e for e in validate_catalog([entry(verCode=True)])))

    def test_rejects_duplicate_records(self):
        item = entry(type="FEXCore", verName="2612", remoteUrl="https://github.com/example/project/releases/download/2612/fex.wcp")
        self.assertTrue(any("duplicate" in e for e in validate_catalog([item, item])))

    def test_rejects_non_array_root_and_malformed_items(self):
        self.assertTrue(validate_catalog({"type": "DXVK"}))
        self.assertTrue(validate_catalog([None, {}]))


if __name__ == "__main__":
    unittest.main()
