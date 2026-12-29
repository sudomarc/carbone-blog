from __future__ import annotations

import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build  # noqa: E402
import validate_site  # noqa: E402

VALID_BODY = """A technical subject deserves an explanation that begins with the evidence and stays close to what the sources establish. This paragraph sets out the central development, the people or systems involved, and the context a reader needs before considering the implications. It avoids unsupported certainty and distinguishes what is known from what remains unclear.

## What the evidence shows

A second section gives the reader enough detail to understand the subject without turning the article into a list of claims. It explains the mechanism, names the relevant limitations, and connects the finding to its real-world context. A final passage identifies the questions that still need a reliable answer and explains why those uncertainties matter."""


def article_text(slug: str = "measured-technology-example", category: str = "technology", date: str = "2026-11-01T09:00:00Z") -> str:
    return f'''+++
slug = "{slug}"
title = "A precise, reader-first headline"
summary = "A factual synopsis of the article, written in one or two sentences."
category = "{category}"
published_at = "{date}"
author = "CARBONE Notes"

[[sources]]
title = "Primary source title"
url = "https://example.org/primary-source"
+++

{VALID_BODY}
'''


class ArticleSchemaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.content = Path(self.temp.name) / "articles"
        self.content.mkdir()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def add(self, filename: str, content: str) -> Path:
        path = self.content / filename
        path.write_text(content, encoding="utf-8")
        return path

    def test_accepts_valid_source_backed_article(self) -> None:
        path = self.add("measured-technology-example.md", article_text())
        article = build.parse_article(path)
        self.assertEqual(article["slug"], "measured-technology-example")
        self.assertEqual(article["category"], "technology")
        self.assertGreaterEqual(article["reading_time"], 1)
        self.assertEqual(len(article["sources"]), 1)

    def test_rejects_missing_front_matter(self) -> None:
        path = self.add("bad.md", "Plain text without structured metadata")
        with self.assertRaisesRegex(build.BuildError, "front matter"):
            build.parse_article(path)

    def test_rejects_unknown_category(self) -> None:
        path = self.add("measured-technology-example.md", article_text(category="business"))
        with self.assertRaisesRegex(build.BuildError, "unsupported category"):
            build.parse_article(path)

    def test_rejects_naive_timestamp(self) -> None:
        path = self.add("measured-technology-example.md", article_text(date="2026-11-01T09:00:00"))
        with self.assertRaisesRegex(build.BuildError, "timezone"):
            build.parse_article(path)

    def test_rejects_unsafe_source_url(self) -> None:
        raw = article_text().replace("https://example.org/primary-source", "javascript:alert(1)")
        path = self.add("measured-technology-example.md", raw)
        with self.assertRaisesRegex(build.BuildError, "HTTPS"):
            build.parse_article(path)

    def test_rejects_future_update_timestamp(self) -> None:
        raw = article_text().replace('author = "CARBONE Notes"', 'author = "CARBONE Notes"\nupdated_at = "2099-01-01T09:00:00Z"')
        path = self.add("measured-technology-example.md", raw)
        with self.assertRaisesRegex(build.BuildError, "updated_at cannot be in the future"):
            build.parse_article(path)

    def test_rejects_relative_internal_article_links(self) -> None:
        raw = article_text() + "\n\n[An internal page](archive/)\n"
        path = self.add("measured-technology-example.md", raw)
        with self.assertRaisesRegex(build.BuildError, "root-relative"):
            build.parse_article(path)

    def test_rejects_missing_markdown_images(self) -> None:
        raw = article_text() + "\n\n![A clear description](/assets/images/not-present.webp)\n"
        path = self.add("measured-technology-example.md", raw)
        with self.assertRaisesRegex(build.BuildError, "does not exist"):
            build.parse_article(path)

    def test_rejects_markdown_images_without_alt_text(self) -> None:
        raw = article_text() + "\n\n![](/assets/images/not-present.webp)\n"
        path = self.add("measured-technology-example.md", raw)
        with self.assertRaisesRegex(build.BuildError, "alt text"):
            build.parse_article(path)

    def test_rejects_slug_that_does_not_match_filename(self) -> None:
        path = self.add("another-filename.md", article_text())
        with self.assertRaisesRegex(build.BuildError, "filename must be"):
            build.parse_article(path)

    def test_rejects_duplicate_slugs_from_loaded_records(self) -> None:
        first = {"slug": "same-slug", "title": "First title", "published": build.parse_timestamp("2026-11-01T09:00:00Z", self.content / "one.md")}
        second = dict(first)
        self.add("one.md", article_text(slug="one"))
        self.add("two.md", article_text(slug="two"))
        with patch.object(build, "parse_article", side_effect=[first, second]):
            with self.assertRaisesRegex(build.BuildError, "duplicate article slug"):
                build.load_articles(self.content)

    def test_rejects_protocol_relative_article_links(self) -> None:
        raw = article_text() + "\n\n[click](//evil.example/phish)\n"
        path = self.add("measured-technology-example.md", raw)
        with self.assertRaisesRegex(build.BuildError, "protocol-relative"):
            build.parse_article(path)

    def test_rejects_unknown_front_matter_fields(self) -> None:
        # A draft flag must never be silently ignored and published anyway.
        raw = article_text().replace('author = "CARBONE Notes"', 'author = "CARBONE Notes"\ndraft = true')
        path = self.add("measured-technology-example.md", raw)
        with self.assertRaisesRegex(build.BuildError, "unknown front matter"):
            build.parse_article(path)

    def test_rejects_level_one_heading_in_body(self) -> None:
        raw = article_text() + "\n\n# A second title\n"
        path = self.add("measured-technology-example.md", raw)
        with self.assertRaisesRegex(build.BuildError, "level-1 heading"):
            build.parse_article(path)

    def test_refuses_unsafe_output_directory(self) -> None:
        with self.assertRaisesRegex(build.BuildError, "unsafe output"):
            build.build_site(ROOT, self.content)

    def test_builds_valid_empty_publication(self) -> None:
        output = Path(self.temp.name) / "dist-empty"
        build.build_site(output, self.content)
        result = validate_site.validate_site(output)
        self.assertEqual(result["articles"], 0)
        self.assertEqual(result["rss_items"], 0)
        self.assertEqual(result["sitemap_urls"], 7)

    def test_builds_article_route_rss_and_sitemap_from_one_record(self) -> None:
        self.add("measured-technology-example.md", article_text())
        output = Path(self.temp.name) / "dist-article"
        build.build_site(output, self.content)
        result = validate_site.validate_site(output)
        self.assertEqual(result["articles"], 1)
        self.assertTrue((output / "articles/measured-technology-example/index.html").is_file())
        article_html = (output / "articles/measured-technology-example/index.html").read_text(encoding="utf-8")
        self.assertIn("https://www.google.com/preferences/source?q=blog.carbone-tech.online", article_html)
        self.assertEqual(result["rss_items"], 1)
        self.assertEqual(result["sitemap_urls"], 8)


    def test_feed_validation_holds_beyond_thirty_articles(self) -> None:
        # Regression: the feed caps at 30 items; validation used to demand
        # every article in RSS and failed from the 31st article onward.
        for index in range(31):
            raw = article_text(slug=f"article-{index:02d}")
            raw = raw.replace("A precise, reader-first headline", f"Headline {index}")
            raw = raw.replace("A factual synopsis of the article, written in one or two sentences.", f"Summary number {index}.")
            self.add(f"article-{index:02d}.md", raw)
        output = Path(self.temp.name) / "dist-many"
        build.build_site(output, self.content)
        result = validate_site.validate_site(output)
        self.assertEqual(result["articles"], 31)
        self.assertEqual(result["rss_items"], 30)

    def test_date_label_is_french_and_portable(self) -> None:
        path = self.add("measured-technology-example.md", article_text(date="2026-12-26T09:37:00Z"))
        self.assertEqual(build.parse_article(path)["date_label"], "26 déc. 2026")


if __name__ == "__main__":
    unittest.main()
