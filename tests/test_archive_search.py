from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import generate


class ArchiveExcerptSearchTests(unittest.TestCase):
    def test_archive_rows_include_escaped_excerpt_for_search(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / "archive.html"
            archive.write_text('<ul class="archive-month"></ul></section>', encoding="utf-8")
            post = {
                "slug": "post-99",
                "published_at": "2026-12-11T05:00:00+00:00",
                "title": "A searchable editorial note",
                "category": "technology",
                "excerpt": "An excerpt with <markup> & a useful detail.",
            }

            with patch.object(generate, "BASE_DIR", root):
                generate.write_archive_topics([post])

            rendered = archive.read_text(encoding="utf-8")
            self.assertIn(
                '<span class="archive-search-content" aria-hidden="true">'
                'An excerpt with &lt;markup&gt; &amp; a useful detail.</span>',
                rendered,
            )


if __name__ == "__main__":
    unittest.main()
