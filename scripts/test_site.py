"""Focused tests for the generated-site link check."""

import tempfile
import unittest
from pathlib import Path

from check_site import check_site


class SiteLinkTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "lesson").mkdir()
        (self.root / "lesson" / "index.html").write_text(
            '<h1 id="next">Next</h1>', encoding="utf-8"
        )
        (self.root / "image.png").write_bytes(b"image")

    def test_existing_page_fragment_and_asset(self):
        (self.root / "index.html").write_text(
            '<a href="/RAG_Tutorial/lesson/#next">Next</a><img src="/RAG_Tutorial/image.png">',
            encoding="utf-8",
        )
        self.assertEqual(check_site(self.root), [])

    def test_missing_fragment_and_asset_are_reported(self):
        (self.root / "index.html").write_text(
            '<a href="lesson/#missing">Next</a><img src="/RAG_Tutorial/missing.png">',
            encoding="utf-8",
        )
        errors = check_site(self.root)
        self.assertTrue(any("fragment not found" in error for error in errors))
        self.assertTrue(any("target not found" in error for error in errors))

    def test_missing_build_is_reported(self):
        self.assertTrue(check_site(self.root / "missing"))


if __name__ == "__main__":
    unittest.main()
