import unittest

from altforge.scanner import ImageRef
from altforge.suggest import humanize_filename, suggest_alt


def ref(src, context=""):
    return ImageRef("post.md", 1, src, "", "markdown", context, "empty")


class HumanizeTests(unittest.TestCase):
    def test_strips_noise_and_dates(self):
        self.assertEqual(humanize_filename("images/IMG_team-at-whiteboard_2026.jpg"),
                         "team at whiteboard")

    def test_camel_case(self):
        self.assertEqual(humanize_filename("serverRackDiagram.png"),
                         "server rack diagram")


class SuggestTests(unittest.TestCase):
    def test_filename_plus_heading(self):
        self.assertEqual(suggest_alt(ref("team-whiteboard.jpg", "Planning")),
                         "team whiteboard (Planning)")

    def test_heading_only_for_generic_filename(self):
        self.assertEqual(suggest_alt(ref("IMG_2041.jpg", "Planning")),
                         "Illustration for: Planning")

    def test_fallback_prompt(self):
        self.assertIn("Describe this image", suggest_alt(ref("IMG_2041.jpg")))


if __name__ == "__main__":
    unittest.main()
