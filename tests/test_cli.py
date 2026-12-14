import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from altforge.cli import main


class CliTests(unittest.TestCase):
    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_scan_with_issue_exits_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "post.md").write_text("# Hi\n\n![](x.png)\n")
            code, out, _ = self.run_cli(["scan", tmp])
            self.assertEqual(code, 1)
            self.assertIn("score 0/100", out)

    def test_clean_scan_exits_0_and_fail_under(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "post.md").write_text("![A cat asleep on a keyboard](cat.jpg)\n")
            self.assertEqual(self.run_cli(["scan", tmp])[0], 0)
            self.assertEqual(self.run_cli(["scan", tmp, "--fail-under", "101"])[0], 1)

    def test_ai_without_key_falls_back_offline(self):
        import os
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "post.md").write_text("![](team-photo.jpg)\n")
            with mock.patch.dict(os.environ, {}, clear=True):
                code, out, err = self.run_cli(["scan", tmp, "--ai"])
            self.assertEqual(code, 1)
            self.assertIn("using offline suggestions", err)
            self.assertIn("team photo", out)


if __name__ == "__main__":
    unittest.main()
