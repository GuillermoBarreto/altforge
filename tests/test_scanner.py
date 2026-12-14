import tempfile
import unittest
from pathlib import Path

from altforge.scanner import classify, scan_path, scan_text


class ClassifyTests(unittest.TestCase):
    def test_missing_attribute(self):
        self.assertEqual(classify(None, "a.png", "html"), "missing")

    def test_empty_html_alt_is_decorative(self):
        self.assertEqual(classify("", "a.png", "html"), "decorative")

    def test_empty_markdown_alt_is_flagged(self):
        self.assertEqual(classify("", "a.png", "markdown"), "empty")

    def test_generic_alt_is_weak(self):
        self.assertEqual(classify("image", "a.png", "markdown"), "weak")
        self.assertEqual(classify("image of a dog", "a.png", "markdown"), "weak")

    def test_filename_as_alt_is_weak(self):
        self.assertEqual(classify("team-photo", "img/team-photo.jpg", "markdown"), "weak")

    def test_descriptive_alt_is_ok(self):
        self.assertEqual(
            classify("Two engineers reviewing a rack diagram", "a.png", "markdown"), "ok")


class ScanTextTests(unittest.TestCase):
    def test_markdown_and_html_with_heading_context(self):
        text = ("# Launch day\n\n![Rocket on the pad](pad.png)\n"
                "<img src=\"crew.jpg\">\n<img src=\"divider.svg\" alt=\"\">\n")
        refs = scan_text(text, "post.md")
        self.assertEqual([r.status for r in refs], ["ok", "missing", "decorative"])
        self.assertEqual(refs[0].context, "Launch day")
        self.assertEqual(refs[1].line, 4)

    def test_scan_path_skips_vendored_dirs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("![](x.png)\n")
            (root / "node_modules").mkdir()
            (root / "node_modules" / "b.md").write_text("![](y.png)\n")
            refs = scan_path(root)
            self.assertEqual(len(refs), 1)
            self.assertEqual(refs[0].path, "a.md")


if __name__ == "__main__":
    unittest.main()
