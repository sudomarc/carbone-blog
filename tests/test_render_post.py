from __future__ import annotations

import unittest

import generate


class RenderPostEditorialImageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.meta = {
            "id": 99,
            "slug": "post-99",
            "title": "A carefully sourced editorial test article",
            "excerpt": "A test excerpt used to verify the generated article template.",
            "category": "technology",
            "published_at": "2026-12-11T05:00:00+00:00",
            "updated_at": "2026-12-11T05:00:00+00:00",
            "author": "Carbone Notes",
            "image": "https://images.unsplash.com/photo-1518770660439-4636190af475",
            "image_alt": "Generic category image",
        }
        self.body = "<p>This is a generated article body.</p>"
        self.source = {
            "source": "Example publication",
            "title": "Source article title",
            "url": "https://example.com/source",
        }

    def test_generic_category_image_is_not_rendered_as_an_article_cover(self) -> None:
        rendered = generate.render_post(self.meta, self.body, self.source)

        self.assertNotIn('property="og:image"', rendered)
        self.assertNotIn('name="twitter:image"', rendered)
        self.assertIn('<meta name="twitter:card" content="summary">', rendered)
        self.assertNotIn('class="article-hero"', rendered)
        self.assertIn(self.body, rendered)
        self.assertIn("CARBONE_META", rendered)
        self.assertNotRegex(rendered, r"\{\{[A-Z0-9_]+\}\}")

    def test_editorially_supplied_image_keeps_its_cover_and_social_metadata(self) -> None:
        self.meta["image"] = "https://blog.carbone-tech.online/img/test-cover.jpg"
        self.meta["image_alt"] = "A documented laboratory instrument"

        rendered = generate.render_post(self.meta, self.body, self.source)

        self.assertIn('property="og:image"', rendered)
        self.assertIn('name="twitter:image"', rendered)
        self.assertIn('content="https://blog.carbone-tech.online/img/test-cover.jpg"', rendered)
        self.assertIn('<figure class="article-hero">', rendered)
        self.assertIn('alt="A documented laboratory instrument"', rendered)
        self.assertIn("<figcaption>A documented laboratory instrument</figcaption>", rendered)
        self.assertEqual(rendered.count('<figure class="article-hero">'), 1)
        self.assertNotRegex(rendered, r"\{\{[A-Z0-9_]+\}\}")


if __name__ == "__main__":
    unittest.main()
