#!/usr/bin/env python3
"""Validate built routes, metadata, article inventory, and internal references."""
from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

SITE_URL = "https://blog.carbone-tech.online"
STATIC_ROUTES = {"/", "/archive/", "/about/", "/technology/", "/cybersecurity/", "/science/", "/health/"}


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.description = ""
        self.meta: dict[str, str] = {}
        self.label_targets: set[str] = set()
        self.canonical = ""
        self.lang = ""
        self.h1_count = 0
        self.main_count = 0
        self.links: list[str] = []
        self.images: list[tuple[str, str | None]] = []
        self.scripts: list[str] = []
        self.inputs: list[tuple[str, str, str]] = []
        self.buttons: list[tuple[str, str]] = []
        self.json_ld: list[str] = []
        self._in_title = False
        self._in_h1 = False
        self._in_jsonld = False
        self._jsonld_value = ""
        self._button_text = ""
        self._button_label = ""
        self._main_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "html":
            self.lang = values.get("lang", "") or ""
        elif tag == "title":
            self._in_title = True
        elif tag == "h1":
            self.h1_count += 1
            self._in_h1 = True
        elif tag == "main":
            self.main_count += 1
            self._main_depth += 1
        elif tag == "meta":
            key = values.get("name") or values.get("property")
            if key:
                self.meta[key] = values.get("content", "") or ""
            if values.get("name") == "description":
                self.description = values.get("content", "") or ""
        elif tag == "label" and values.get("for"):
            self.label_targets.add(values["for"] or "")
        elif tag == "link" and values.get("rel") == "canonical":
            self.canonical = values.get("href", "") or ""
        elif tag == "a" and values.get("href"):
            self.links.append(values["href"] or "")
        elif tag == "img":
            self.images.append((values.get("src", "") or "", values.get("alt")))
        elif tag == "script":
            if values.get("src"):
                self.scripts.append(values["src"] or "")
            if values.get("type") == "application/ld+json":
                self._in_jsonld = True
                self._jsonld_value = ""
        elif tag in {"input", "select", "textarea"}:
            self.inputs.append((tag, values.get("id", "") or "", values.get("aria-label", "") or ""))
        elif tag == "button":
            self._button_text = ""
            self._button_label = values.get("aria-label", "") or ""
            self.buttons.append((self._button_label, ""))

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag == "h1":
            self._in_h1 = False
        elif tag == "main":
            self._main_depth = max(0, self._main_depth - 1)
        elif tag == "script" and self._in_jsonld:
            self.json_ld.append(self._jsonld_value)
            self._in_jsonld = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        if self._in_jsonld:
            self._jsonld_value += data
        if self.buttons and not self._button_label:
            # The button's accessible name is also checked via the built source's text/ARIA basics.
            pass


def fail(message: str) -> None:
    raise ValueError(message)


def route_to_file(root: Path, route: str) -> Path:
    parsed = urlparse(route)
    path = parsed.path
    if not path or path == "/":
        return root / "index.html"
    if path.endswith("/"):
        return root / path.lstrip("/") / "index.html"
    return root / path.lstrip("/")


def validate_site(root: Path) -> dict:
    if not root.is_dir():
        fail(f"build output directory does not exist: {root}")
    html_files = sorted(path for path in root.rglob("*.html") if path.name != "google859555ab88913159.html")
    if not html_files:
        fail("no HTML pages were generated")
    titles: set[str] = set()
    canonical_urls: set[str] = set()
    descriptions: set[str] = set()
    pages: dict[Path, PageInspector] = {}
    internal_targets: list[tuple[Path, str]] = []

    for path in html_files:
        relative = path.relative_to(root).as_posix()
        if relative in {"archive.html", "about.html", "topics.html"} or relative.startswith("posts/"):
            fail(f"legacy route or implementation remains in build output: {relative}")
        text = path.read_text(encoding="utf-8")
        if not text.lstrip().lower().startswith("<!doctype html>"):
            fail(f"{relative}: missing HTML5 doctype")
        if re.search(r"\son[a-z]+\s*=|javascript:", text, re.I):
            fail(f"{relative}: inline event handler or javascript: URL detected")
        inspector = PageInspector()
        inspector.feed(text)
        pages[path] = inspector
        if inspector.lang != "fr":
            fail(f"{relative}: missing or invalid document language")
        if inspector.h1_count != 1:
            fail(f"{relative}: expected one primary heading, found {inspector.h1_count}")
        if inspector.main_count != 1:
            fail(f"{relative}: expected one main landmark, found {inspector.main_count}")
        if not inspector.title.strip() or not inspector.description.strip():
            fail(f"{relative}: title or meta description is missing")
        if inspector.title in titles:
            fail(f"duplicate page title: {inspector.title}")
        titles.add(inspector.title)
        if inspector.description in descriptions:
            fail(f"duplicate page description: {relative}")
        descriptions.add(inspector.description)
        relative_path = Path(relative)
        canonical_path = "/" if relative == "index.html" else "/" + relative_path.parent.as_posix().strip(".").strip("/") + "/"
        expected_canonical = SITE_URL + canonical_path
        if inspector.canonical != expected_canonical:
            fail(f"{relative}: canonical URL mismatch (expected {expected_canonical})")
        if inspector.meta.get("og:url") != inspector.canonical:
            fail(f"{relative}: Open Graph URL must match the canonical URL")
        if inspector.meta.get("og:title") != inspector.title or inspector.meta.get("twitter:title") != inspector.title:
            fail(f"{relative}: social title metadata must match the page title")
        if inspector.canonical in canonical_urls:
            fail(f"duplicate canonical URL: {inspector.canonical}")
        canonical_urls.add(inspector.canonical)
        required_meta = ("og:site_name", "og:type", "og:title", "og:description", "og:url", "twitter:card", "twitter:title", "twitter:description")
        missing_meta = [key for key in required_meta if not inspector.meta.get(key)]
        if missing_meta:
            fail(f"{relative}: missing social metadata: {', '.join(missing_meta)}")
        for tag, control_id, aria_label in inspector.inputs:
            if not control_id or (control_id not in inspector.label_targets and not aria_label):
                fail(f"{relative}: {tag} needs an associated label or aria-label")
        for aria_label, _ in inspector.buttons:
            if not aria_label:
                fail(f"{relative}: button needs an accessible name")
        if not inspector.json_ld:
            fail(f"{relative}: JSON-LD structured data is missing")
        for block in inspector.json_ld:
            try:
                json.loads(block)
            except json.JSONDecodeError as exc:
                fail(f"{relative}: invalid JSON-LD: {exc}")
        for source in inspector.scripts:
            internal_targets.append((path, source))
        for href in inspector.links:
            if not urlparse(href).scheme and not href.startswith("#"):
                internal_targets.append((path, href))
        for src, alt in inspector.images:
            if not src:
                fail(f"{relative}: image source is empty")
            if alt is None:
                fail(f"{relative}: image is missing alt text")
            internal_targets.append((path, src))

    for source_page, target in internal_targets:
        parsed = urlparse(target)
        if parsed.scheme:
            if parsed.scheme not in {"https", "mailto"}:
                fail(f"{source_page.relative_to(root)}: unsupported URL scheme in {target}")
            continue
        target_path = route_to_file(root, target)
        if not target_path.is_file():
            fail(f"{source_page.relative_to(root)}: broken internal reference {target}")

    expected_routes = STATIC_ROUTES
    expected_files = {route_to_file(root, path).resolve() for path in expected_routes}
    generated_static = {path.resolve() for path in html_files if path.relative_to(root).as_posix() not in {"google859555ab88913159.html"}}
    for expected in expected_files:
        if expected not in generated_static:
            fail(f"required route is missing: {expected.relative_to(root)}")

    try:
        public_index = json.loads((root / "articles.json").read_text(encoding="utf-8"))
        feed = ET.parse(root / "feed.xml").getroot()
        sitemap = ET.parse(root / "sitemap.xml").getroot()
    except (OSError, json.JSONDecodeError, ET.ParseError) as exc:
        fail(f"invalid generated index, RSS, or sitemap: {exc}")
    if not isinstance(public_index, list):
        fail("articles.json must contain a JSON array")
    article_slugs = [entry.get("slug") for entry in public_index]
    if any(not isinstance(slug, str) for slug in article_slugs) or len(article_slugs) != len(set(article_slugs)):
        fail("articles.json contains missing or duplicate slugs")
    rss_items = feed.findall("./channel/item")
    expected_article_urls = {SITE_URL + f"/articles/{slug}/" for slug in article_slugs}
    # The feed intentionally carries only the 30 most recent articles
    # (articles.json is sorted newest first); expecting every article here
    # made validation fail as soon as a 31st article was published.
    expected_rss_urls = [SITE_URL + f"/articles/{slug}/" for slug in article_slugs[:30]]
    rss_urls = [item.findtext("link") for item in rss_items]
    if rss_urls != expected_rss_urls:
        fail("RSS article inventory does not match the 30 most recent articles in articles.json")
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    sitemap_urls = {node.findtext("sm:loc", namespaces=ns) for node in sitemap.findall("sm:url", ns)}
    expected_urls = {SITE_URL + route for route in STATIC_ROUTES} | expected_article_urls
    if sitemap_urls != expected_urls:
        fail("sitemap URL inventory does not match the generated route inventory")
    robots = (root / "robots.txt").read_text(encoding="utf-8")
    if f"Sitemap: {SITE_URL}/sitemap.xml" not in robots:
        fail("robots.txt does not identify the canonical sitemap")
    if "Disallow: /articles/" in robots:
        fail("robots.txt must not block published article routes")
    if (root / "google859555ab88913159.html").read_text(encoding="utf-8").strip() != "google-site-verification: google859555ab88913159.html":
        fail("Google Search Console verification file is missing or altered")
    return {"html_pages": len(html_files), "articles": len(public_index), "rss_items": len(rss_items), "sitemap_urls": len(sitemap_urls), "internal_references": len(internal_targets)}


def main() -> int:
    if len(sys.argv) > 2:
        print("Usage: python scripts/validate_site.py [dist]", file=sys.stderr)
        return 2
    root = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else Path(__file__).resolve().parents[1] / "dist"
    try:
        result = validate_site(root)
    except (ValueError, OSError) as exc:
        print(f"VALIDATION ERROR: {exc}", file=sys.stderr)
        return 1
    print("VALIDATION OK: " + ", ".join(f"{key}={value}" for key, value in result.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
