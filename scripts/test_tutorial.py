"""Focused examples for the read-only tutorial navigation check."""

import tempfile
import unittest
from pathlib import Path

from check_tutorial import check_sequence


class TutorialNavigationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.docs = Path(self.temporary.name)
        self.pages = ["module/README.md", "module/one.md", "module/two.md"]
        (self.docs / "module").mkdir()
        (self.docs / self.pages[0]).write_text("# Overview\n", encoding="utf-8")
        (self.docs / self.pages[1]).write_text(
            "# A different title\n\n[Module index](README.md) | Next: [Short label](two.md)\n",
            encoding="utf-8",
        )
        (self.docs / self.pages[2]).write_text(
            "# Two\n\n[Module index](README.md) | Previous: [First](one.md)\n",
            encoding="utf-8",
        )

    def test_valid_sequence_allows_short_labels(self):
        self.assertEqual(check_sequence(self.docs, self.pages), [])

    def test_wrong_target_is_reported(self):
        (self.docs / self.pages[1]).write_text(
            "[Module index](README.md) | Next: [Wrong](README.md)\n", encoding="utf-8"
        )
        self.assertIn("module/one.md: Next link should target module/two.md",
                      check_sequence(self.docs, self.pages))

    def test_missing_previous_is_reported(self):
        (self.docs / self.pages[2]).write_text("[Module index](README.md)\n", encoding="utf-8")
        self.assertIn("module/two.md: expected one Previous link",
                      check_sequence(self.docs, self.pages))

    def test_missing_page_is_reported(self):
        (self.docs / self.pages[2]).unlink()
        self.assertIn("module/two.md: page does not exist",
                      check_sequence(self.docs, self.pages))

    def test_missing_overview_is_reported(self):
        (self.docs / self.pages[0]).unlink()
        self.assertIn("module/README.md: page does not exist",
                      check_sequence(self.docs, self.pages))

    def test_module_name_is_used_for_duplicate_navigation(self):
        errors = check_sequence(self.docs, [self.pages[0], self.pages[0]], "Module 1")
        self.assertIn("Module 1 navigation contains duplicate pages.", errors)


if __name__ == "__main__":
    unittest.main()
