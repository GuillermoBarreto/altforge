import json
import unittest

from altforge.report import render_json, render_markdown, render_text, summarize
from altforge.scanner import scan_text

TEXT = "# Post\n\n![A red bicycle by a wall](bike.jpg)\n![](chart.png)\n"


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.refs = scan_text(TEXT, "post.md")

    def test_summary_score(self):
        s = summarize(self.refs)
        self.assertEqual((s["total"], s["ok"], s["empty"], s["score"]), (2, 1, 1, 50))

    def test_empty_scan_scores_100(self):
        self.assertEqual(summarize([])["score"], 100)

    def test_text_report_lists_issue_with_suggestion(self):
        out = render_text(self.refs)
        self.assertIn("post.md:4 [empty] chart.png", out)
        self.assertIn("suggested alt: chart (Post)", out)

    def test_markdown_and_json_reports(self):
        self.assertIn("| post.md | 4 | empty |", render_markdown(self.refs))
        data = json.loads(render_json(self.refs))
        self.assertEqual(data["summary"]["score"], 50)
        self.assertEqual(data["images"][1]["suggested_alt"], "chart (Post)")


if __name__ == "__main__":
    unittest.main()
