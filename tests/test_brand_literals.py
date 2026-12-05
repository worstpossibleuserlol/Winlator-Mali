import importlib.util
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "brand_literals", Path(__file__).parents[1] / "scripts" / "brand_literals.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class BrandLiteralTests(unittest.TestCase):
    def test_only_display_string_literals_are_rebranded(self):
        source = '''
val title = "Welcome to Bannerlator"
val extraBannerlatorFolders = listOf("Downloads")
val namespace = "bannerlator"
val sourceUrl = "https://github.com/The412Banner/Bannerlator"
val savePath = "Download/Bannerlator/game saves"
 // Bannerlator source attribution remains in a code comment.
'''
        result, changed = MODULE.rebrand_source_text(source)
        self.assertIn('"Welcome to Winlator Mali"', result)
        self.assertIn("extraBannerlatorFolders", result)
        self.assertIn('"bannerlator"', result)
        self.assertIn('"https://github.com/The412Banner/Bannerlator"', result)
        self.assertIn('"Download/Bannerlator/game saves"', result)
        self.assertIn("// Bannerlator source attribution", result)
        self.assertEqual(changed, 1)

    def test_preserves_legacy_file_manager_folder_value(self):
        source = 'Triple("Winlator Mali", HomeIcons.folder, File(internal, "Bannerlator"))'
        result, changed = MODULE.rebrand_source_text(source, preserve_legacy_storage=True)
        self.assertEqual(result, source)
        self.assertEqual(changed, 0)

    def test_rebrands_exact_brand_and_possessive_copy(self):
        source = 'val a = "Bannerlator"\nval b = "Bannerlator\\'s Steam library"'
        result, changed = MODULE.rebrand_source_text(source)
        self.assertEqual(changed, 2)
        self.assertIn('"Winlator Mali"', result)
        self.assertIn('"Winlator Mali\\'s Steam library"', result)

    def test_audit_ignores_urls_and_paths_but_detects_visible_copy(self):
        source = 'val title = "Bannerlator"\nval path = "Download/Bannerlator"\nval url = "https://x/Bannerlator"'
        self.assertEqual(MODULE.find_unbranded_literals(source), ["Bannerlator"])

    def test_triple_quoted_text_is_supported(self):
        result, changed = MODULE.rebrand_source_text('val text = """Welcome to Bannerlator"""')
        self.assertEqual(changed, 1)
        self.assertIn('"""Welcome to Winlator Mali"""', result)


if __name__ == "__main__":
    unittest.main()
