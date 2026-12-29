#!/usr/bin/env python3
"""Build CARBONE Notes as a static, source-backed editorial publication."""
from __future__ import annotations

import argparse
import html
import json
import math
import re
import shutil
import sys
import tomllib
from datetime import datetime, timezone
from email.utils import format_datetime
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content" / "articles"
ASSETS = ROOT / "assets"
SITE_URL = "https://blog.carbone-tech.online"
SITE_NAME = "CARBONE Notes"
SITE_DESCRIPTION = "Le blog de CARBONE, studio de développement à Conakry : création de sites web, applications, cybersécurité et conseils concrets pour entreprises et particuliers en Guinée."
AUTHOR = "CARBONE Notes"
WORDS_PER_MINUTE = 220
CATEGORIES = {
    "technology": {
        "label": "Technology",
        "description": "The systems, tools, and technical decisions changing how we live and work.",
    },
    "cybersecurity": {
        "label": "Cybersecurity",
        "description": "Security, privacy, digital infrastructure, and the people affected by risk.",
    },
    "science": {
        "label": "Science",
        "description": "Research and discoveries, explained with attention to evidence and uncertainty.",
    },
    "health": {
        "label": "Health",
        "description": "The science, systems, and technologies shaping health and care.",
    },
}
CATEGORY_SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRENCH_MONTHS = ("janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc.")
MARKDOWN = MarkdownIt("commonmark", {"html": False, "linkify": False, "typographer": True})


class BuildError(ValueError):
    """Raised when content cannot safely be published."""


class ArticleBodyInspector(HTMLParser):
    """Collect links and images from rendered Markdown for strict validation."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[str] = []
        self.images: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "a" and values.get("href"):
            self.links.append(values["href"] or "")
        elif tag == "img":
            self.images.append((values.get("src", "") or "", values.get("alt", "") or ""))


def e(value: object) -> str:
    return html.escape(str(value), quote=True)


def parse_timestamp(value: object, source: Path, field: str = "published_at") -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise BuildError(f"{source}: {field} must be a non-empty ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise BuildError(f"{source}: invalid {field} timestamp {value!r}") from exc
    if parsed.tzinfo is None:
        raise BuildError(f"{source}: {field} must include a timezone")
    parsed = parsed.astimezone(timezone.utc)
    if parsed > datetime.now(timezone.utc):
        raise BuildError(f"{source}: {field} cannot be in the future")
    return parsed


def words(text: str) -> list[str]:
    return re.findall(r"[\w]+(?:['’][\w]+)?", text, flags=re.UNICODE)


def parse_article(path: Path) -> dict:
    if path.suffix.lower() != ".md":
        raise BuildError(f"{path}: article files must use the .md extension")
    raw = path.read_text(encoding="utf-8")
    if not raw.startswith("+++\n"):
        raise BuildError(f"{path}: missing TOML front matter opener (+++)")
    parts = raw.split("\n+++\n", maxsplit=1)
    if len(parts) != 2:
        raise BuildError(f"{path}: missing TOML front matter closing +++")
    try:
        meta = tomllib.loads(parts[0][4:])
    except tomllib.TOMLDecodeError as exc:
        raise BuildError(f"{path}: invalid TOML front matter: {exc}") from exc
    body = parts[1].strip()
    if not isinstance(meta, dict):
        raise BuildError(f"{path}: front matter must be a TOML table")

    required = ("slug", "title", "summary", "category", "published_at", "author", "sources")
    missing = [field for field in required if field not in meta]
    if missing:
        raise BuildError(f"{path}: missing required fields: {', '.join(missing)}")
    # Reject unknown fields instead of silently ignoring them: a typo such as
    # ``draft = true`` must never result in the article being published anyway.
    allowed = set(required) | {"updated_at", "hero_image", "hero_image_alt"}
    unknown = sorted(set(meta) - allowed)
    if unknown:
        raise BuildError(f"{path}: unknown front matter fields: {', '.join(unknown)}")

    slug = meta["slug"]
    if not isinstance(slug, str) or not CATEGORY_SLUG.fullmatch(slug):
        raise BuildError(f"{path}: slug must be lowercase kebab-case")
    if path.stem != slug:
        raise BuildError(f"{path}: filename must be {slug}.md to match slug")

    for field, max_len in (("title", 100), ("summary", 320), ("author", 100)):
        value = meta[field]
        if not isinstance(value, str) or not value.strip():
            raise BuildError(f"{path}: {field} must be a non-empty string")
        if len(value.strip()) > max_len:
            raise BuildError(f"{path}: {field} must be at most {max_len} characters")
        meta[field] = value.strip()

    category = meta["category"]
    if category not in CATEGORIES:
        raise BuildError(f"{path}: unsupported category {category!r}")

    published = parse_timestamp(meta["published_at"], path)
    updated = parse_timestamp(meta["updated_at"], path, "updated_at") if meta.get("updated_at") else None
    if updated and updated < published:
        raise BuildError(f"{path}: updated_at cannot be earlier than published_at")

    body_words = words(body)
    if len(body_words) < 80:
        raise BuildError(f"{path}: article body needs at least 80 words (found {len(body_words)})")
    rendered = MARKDOWN.render(body)
    toc: list[dict] = []
    used_ids: set[str] = set()

    def _anchor(match: re.Match) -> str:
        text = re.sub(r"<[^>]+>", "", match.group(1)).strip()
        base = re.sub(r"[^a-z0-9]+", "-", text.casefold()).strip("-") or "section"
        anchor, suffix = base, 2
        while anchor in used_ids:
            anchor = f"{base}-{suffix}"
            suffix += 1
        used_ids.add(anchor)
        toc.append({"id": anchor, "label": html.unescape(text)})
        return f'<h2 id="{anchor}">{match.group(1)}</h2>'

    rendered = re.sub(r"<h2>(.*?)</h2>", _anchor, rendered, flags=re.S)
    if not re.search(r"<p>\s*\S", rendered):
        raise BuildError(f"{path}: article body did not render readable text")
    if "<h1" in rendered:
        raise BuildError(f"{path}: article body must not contain a level-1 heading; the title is the page H1, start sections at ##")
    body_inspector = ArticleBodyInspector()
    body_inspector.feed(rendered)
    for href in body_inspector.links:
        parsed_href = urlparse(href)
        if href.startswith("#"):
            continue
        if href.startswith("//") or href.startswith("/\\"):
            raise BuildError(f"{path}: protocol-relative article links are not allowed; use absolute HTTPS")
        if parsed_href.scheme:
            if parsed_href.scheme != "https" or not parsed_href.netloc:
                raise BuildError(f"{path}: article links must use HTTPS")
        elif not href.startswith("/"):
            raise BuildError(f"{path}: internal article links must use root-relative paths")
    for src, alt in body_inspector.images:
        parsed_src = urlparse(src)
        if parsed_src.scheme or not src.startswith("/assets/images/"):
            raise BuildError(f"{path}: Markdown images must use local /assets/images/ paths")
        if not alt.strip():
            raise BuildError(f"{path}: Markdown images require meaningful alt text")
        image_path = (ROOT / src.lstrip("/")).resolve()
        image_root = (ASSETS / "images").resolve()
        if image_root not in image_path.parents or not image_path.is_file():
            raise BuildError(f"{path}: Markdown image does not exist: {src}")

    sources = meta["sources"]
    if not isinstance(sources, list) or not sources:
        raise BuildError(f"{path}: at least one [[sources]] entry is required")
    normalized_sources = []
    for index, source in enumerate(sources, start=1):
        if not isinstance(source, dict):
            raise BuildError(f"{path}: source {index} must be a TOML table")
        title = source.get("title")
        url = source.get("url")
        parsed_url = urlparse(url if isinstance(url, str) else "")
        if not isinstance(title, str) or not title.strip():
            raise BuildError(f"{path}: source {index} needs a title")
        if parsed_url.scheme != "https" or not parsed_url.netloc:
            raise BuildError(f"{path}: source {index} URL must be absolute HTTPS")
        normalized_sources.append({"title": title.strip(), "url": url.strip()})

    hero_image = meta.get("hero_image")
    hero_alt = meta.get("hero_image_alt")
    if hero_image:
        if not isinstance(hero_image, str) or not hero_image.startswith("assets/images/"):
            raise BuildError(f"{path}: hero_image must be a local path inside assets/images/")
        image_path = (ROOT / hero_image).resolve()
        images_root = (ASSETS / "images").resolve()
        if images_root not in image_path.parents or not image_path.is_file():
            raise BuildError(f"{path}: declared hero image does not exist inside assets/images/")
        if image_path.suffix.lower() not in {".avif", ".gif", ".jpg", ".jpeg", ".png", ".svg", ".webp"}:
            raise BuildError(f"{path}: unsupported hero image format")
        if not isinstance(hero_alt, str) or not hero_alt.strip():
            raise BuildError(f"{path}: hero_image_alt is required when hero_image is set")
    elif hero_alt:
        raise BuildError(f"{path}: hero_image_alt cannot be set without hero_image")

    return {
        "slug": slug,
        "title": meta["title"],
        "summary": meta["summary"],
        "category": category,
        "category_label": CATEGORIES[category]["label"],
        "published": published,
        "updated": updated,
        "published_at": published.isoformat().replace("+00:00", "Z"),
        "updated_at": updated.isoformat().replace("+00:00", "Z") if updated else None,
        "date_label": f"{published.day} {FRENCH_MONTHS[published.month - 1]} {published.year}",
        "author": meta["author"],
        "word_count": len(body_words),
        "reading_time": max(1, math.ceil(len(body_words) / WORDS_PER_MINUTE)),
        "body_html": rendered,
        "toc": toc,
        "sources": normalized_sources,
        "hero_image": "/" + hero_image if hero_image else None,
        "hero_image_alt": hero_alt.strip() if hero_alt else None,
        "url_path": f"/articles/{slug}/",
        "source_file": path.name,
    }


def load_articles(content_dir: Path = CONTENT) -> list[dict]:
    articles = [parse_article(path) for path in sorted(content_dir.glob("*.md")) if path.is_file()]
    seen: set[str] = set()
    titles: set[str] = set()
    for article in articles:
        slug = article["slug"]
        if slug in seen:
            raise BuildError(f"duplicate article slug: {slug}")
        seen.add(slug)
        title_key = article["title"].casefold()
        if title_key in titles:
            raise BuildError(f"duplicate article title: {article['title']}")
        titles.add(title_key)
    return sorted(articles, key=lambda item: item["published"], reverse=True)


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def head(title: str, description: str, path: str, kind: str = "website", json_ld: dict | None = None) -> str:
    canonical = SITE_URL + path
    graph = json.dumps(json_ld or {"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "url": SITE_URL + "/"}, ensure_ascii=False).replace("<", "\\u003c")
    return f'''<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="canonical" href="{e(canonical)}">
  <link rel="icon" type="image/svg+xml" href="/assets/brand/carbone-mark.svg">
  <link rel="alternate" type="application/rss+xml" title="CARBONE Notes RSS" href="/feed.xml">
  <meta property="og:site_name" content="CARBONE Notes">
  <meta property="og:type" content="{e(kind)}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{e(canonical)}">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:image" content="https://carbone-tech.online/icon-512.png">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="https://carbone-tech.online/icon-512.png">
  <script>try{{const t=localStorage.getItem('carbone-notes-theme');if(t==='light'||t==='dark')document.documentElement.dataset.theme=t;else document.documentElement.dataset.theme=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}}catch{{}}</script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400;1,6..72,500&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/css/brand.css">
  <link rel="stylesheet" href="/assets/css/site.css">
  <script src="/assets/js/theme.js" defer></script>
  <script type="application/ld+json">{graph}</script>
</head>'''


def header(active: str = "") -> str:
    items = [("Archive", "/archive/", "archive"), ("Technology", "/technology/", "technology"), ("Cybersecurity", "/cybersecurity/", "cybersecurity"), ("Science", "/science/", "science"), ("Health", "/health/", "health"), ("About", "/about/", "about")]
    links = "".join(
        f'<a href="{url}"' + (' aria-current="page"' if active == key else "") + f'>{label}</a>'
        for label, url, key in items
    )
    return f'''<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="site-header__inner">
    <a class="wordmark" href="/" aria-label="CARBONE Notes home"><span class="wordmark__mark"><img src="/assets/brand/carbone-mark.svg" alt=""></span><span class="wordmark__name">CARBONE <em>Notes</em></span></a>
    <nav class="desktop-nav" aria-label="Publication navigation">{links}<a class="brand-nav-link" href="https://carbone-tech.online/" rel="noopener noreferrer">CARBONE Studio ↗</a></nav>
    <div class="header-tools"><button class="theme-toggle" type="button" data-theme-toggle aria-label="Switch color theme" aria-pressed="false"><span aria-hidden="true" class="theme-toggle__icon">◐</span><span class="theme-toggle__label">Theme</span></button>
      <details class="mobile-nav"><summary>Menu <span aria-hidden="true">＋</span></summary><nav aria-label="Mobile navigation">{links}<a href="https://carbone-tech.online/" rel="noopener noreferrer">CARBONE Studio ↗</a></nav></details>
    </div>
  </div>
</header>'''
def footer() -> str:
    subjects = "".join(f'<a href="/{slug}/">{e(data["label"])}</a>' for slug, data in CATEGORIES.items())
    return f'''<footer class="site-footer">
  <div class="site-footer__inner">
    <div class="site-footer__top">
      <div class="site-footer__brand">
        <a class="footer-wordmark" href="/">CARBONE <em>Notes</em></a>
        <p>Carefully sourced writing on technology, cybersecurity, science, and health.</p>
        <p><a class="text-link" href="mailto:contact@carbone-tech.online">contact@carbone-tech.online</a></p>
      </div>
      <div class="site-footer__col"><p>Subjects</p><nav aria-label="Subjects">{subjects}</nav></div>
      <div class="site-footer__col"><p>Publication</p><nav aria-label="Footer navigation"><a href="/archive/">Archive</a><a href="/about/">About</a><a href="/feed.xml">RSS</a><a href="https://carbone-tech.online/" rel="noopener noreferrer">CARBONE Studio <span aria-hidden="true">→</span></a></nav></div>
    </div>
    <div class="site-footer__bottom"><span>© {datetime.now(timezone.utc).year} CARBONE Notes</span><span>An editorial publication of the CARBONE studio.</span></div>
  </div>
</footer>
<script src="/assets/js/archive-core.js" defer></script>'''


def shell(title: str, description: str, path: str, content: str, active: str = "", kind: str = "website", json_ld: dict | None = None, extra_scripts: tuple[str, ...] = ()) -> str:
    scripts = "".join(f'<script src="{e(src)}" defer></script>' for src in extra_scripts)
    return f'''{head(title, description, path, kind, json_ld)}
<body>
{header(active)}
<main id="main" class="page-shell">{content}</main>
{footer()}{scripts}
</body>
</html>
'''


def article_list(articles: list[dict], empty_title: str = "Nothing published here yet", empty_copy: str = "The archive will grow as articles are reviewed and published.") -> str:
    if not articles:
        return f'''<div class="empty-state"><h3>{e(empty_title)}</h3><p>{e(empty_copy)}</p><a class="text-link" href="/about/">Read our editorial standards <span aria-hidden="true">→</span></a></div>'''
    rows = []
    for article in articles:
        rows.append(f'''<article class="article-row">
  <div class="article-row__meta"><a class="category-label" href="/{e(article['category'])}/">{e(article['category_label'])}</a><time datetime="{e(article['published_at'])}">{e(article['date_label'])}</time><span>{article['reading_time']} min read</span></div>
  <div class="article-row__copy"><h3><a href="{e(article['url_path'])}">{e(article['title'])}</a></h3><p>{e(article['summary'])}</p></div>
</article>''')
    return '<div class="article-list">' + "\n".join(rows) + "</div>"


def featured_article(article: dict) -> str:
    media = ""
    if article["hero_image"]:
        media = f'<div class="featured-article__media"><a href="{e(article["url_path"])}" tabindex="-1" aria-hidden="true"><img src="{e(article["hero_image"])}" alt="" loading="eager" decoding="async"></a></div>'
    layout = "featured-article" if media else "featured-article featured-article--text"
    return f'''<article class="{layout}">
  <div>
    <div class="featured-article__meta"><a class="category-label" href="/{e(article['category'])}/">{e(article['category_label'])}</a><time datetime="{e(article['published_at'])}">{e(article['date_label'])}</time><span>{article['reading_time']} min read</span></div>
    <h3><a href="{e(article['url_path'])}">{e(article['title'])}</a></h3>
    <p class="featured-article__summary">{e(article['summary'])}</p>
    <a class="text-link" href="{e(article['url_path'])}">Read the article <span aria-hidden="true">→</span></a>
  </div>
  {media}
</article>'''


def page_jsonld(articles: list[dict]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE_NAME,
        "url": SITE_URL + "/",
        "description": SITE_DESCRIPTION,
        "publisher": {"@type": "Organization", "name": "CARBONE", "url": "https://carbone-tech.online/"},
        "inLanguage": "fr",
    }


def build_home(articles: list[dict]) -> str:
    subjects = "".join(f'<a href="/{slug}/">{e(data["label"])}</a>' for slug, data in CATEGORIES.items())
    if articles:
        latest_block = featured_article(articles[0])
        if len(articles) > 1:
            latest_block += article_list(articles[1:7])
    else:
        latest_block = article_list([], "The first notes are being prepared", "No articles have been published yet. New work will appear here after editorial review.")
    content = f'''<section class="home-intro" aria-labelledby="home-title">
  <h1 id="home-title">Ideas in motion.<br><em>Systems in perspective.</em></h1>
  <p class="home-intro__lede">CARBONE Notes is a publication about technology, cybersecurity, science, and health — understood through evidence, context, and the structures behind the headlines.</p>
  <div class="home-intro__actions"><a class="text-link" href="/archive/">Explore the archive <span aria-hidden="true">→</span></a><a class="text-link" href="/about/">Our editorial approach <span aria-hidden="true">→</span></a></div>
</section>
<nav class="subjects" aria-label="Explore by subject"><span class="subjects__label">Subjects</span>{subjects}</nav>
<section class="latest-section" aria-labelledby="latest-title">
  <div class="section-heading"><h2 id="latest-title">Recent notes</h2><a class="text-link" href="/archive/">Browse the archive <span aria-hidden="true">→</span></a></div>
  {latest_block}
</section>
<section class="home-about">
  <div><p class="eyebrow">The editorial principle</p><p class="home-about__statement">Go beyond the surface: the evidence, the systems, and the human consequences behind the signal.</p></div>
  <a class="text-link" href="/about/">How we work <span aria-hidden="true">→</span></a>
</section>'''
    return shell("CARBONE Notes — Ideas in motion, systems in perspective", SITE_DESCRIPTION, "/", content, json_ld=page_jsonld(articles))


def build_archive(articles: list[dict]) -> str:
    content = f'''<section class="page-intro"><h1>The <em>archive</em></h1><p>Find a note by subject or search for a question, a technology, or an idea.</p></section>
<section class="archive-controls" data-archive aria-label="Search and filter the archive">
  <div class="archive-controls__bar"><div class="archive-controls__search"><label for="archive-search">Search the archive</label><input id="archive-search" type="search" name="q" placeholder="Search titles and summaries" autocomplete="off"></div>
  <div class="archive-controls__filters"><div><label for="archive-category">Subject</label><select id="archive-category"><option value="all">All subjects</option>{''.join(f'<option value="{slug}">{e(data["label"])}</option>' for slug, data in CATEGORIES.items())}</select></div><div><label for="archive-sort">Order</label><select id="archive-sort"><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select></div></div></div>
  <p class="archive-count" data-archive-count aria-live="polite">{len(articles)} {"articles" if len(articles) != 1 else "article"}</p>
  <div class="archive-results" data-archive-results>{article_list(articles, "The archive is taking shape", "There are no published notes yet. Check back when the first article is ready.")}</div>
  <p class="archive-no-results" data-archive-empty hidden>No notes match this search. Try another term or clear the subject filter.</p>
  <noscript><p class="noscript-note">Search and filtering require JavaScript. The published article list remains available above.</p></noscript>
</section>'''
    return shell("Archive — CARBONE Notes", "Search and explore the CARBONE Notes editorial archive.", "/archive/", content, "archive", extra_scripts=("/assets/js/archive.js",))


def build_category(slug: str, articles: list[dict]) -> str:
    category = CATEGORIES[slug]
    selected = [article for article in articles if article["category"] == slug]
    content = f'''<section class="page-intro page-intro--category"><h1>{e(category['label'])}</h1><p>{e(category['description'])}</p></section>
<section class="category-articles" aria-labelledby="category-list-title"><div class="section-heading"><h2 id="category-list-title">{len(selected)} {"note" if len(selected) == 1 else "notes"}</h2><a class="text-link" href="/archive/">All subjects <span aria-hidden="true">→</span></a></div>{article_list(selected, f"No {category['label'].lower()} notes yet", "This subject will appear here when an article is ready for publication.")}</section>'''
    jsonld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": category["label"] + " — CARBONE Notes", "url": SITE_URL + f"/{slug}/", "description": category["description"], "isPartOf": SITE_URL + "/"}
    return shell(f"{category['label']} — CARBONE Notes", category["description"], f"/{slug}/", content, slug, json_ld=jsonld)


def build_about() -> str:
    content = '''<section class="page-intro page-intro--about"><p class="eyebrow">About the publication</p><h1>Clarity is a form of <em>care</em></h1><p>CARBONE Notes is an independent editorial publication for readers who want more than the headline.</p></section>
<section class="about-grid"><div class="about-grid__label"><p class="eyebrow">Our mission</p></div><div class="about-grid__copy"><h2>Understand the story behind the signal.</h2><p>We examine the technologies, scientific work, security questions, and health systems that shape daily life. Our aim is to make complex subjects legible without flattening their nuance.</p></div>
<div class="about-grid__label"><p class="eyebrow">Our fields</p></div><div class="about-grid__copy"><div class="about-fields"><a href="/technology/">Technology</a><a href="/cybersecurity/">Cybersecurity</a><a href="/science/">Science</a><a href="/health/">Health</a></div></div>
<div class="about-grid__label"><p class="eyebrow">Our principles</p></div><div class="about-grid__copy"><h2>Evidence before certainty.</h2><p>We identify our sources, distinguish fact from interpretation, explain uncertainty, and correct material errors. We do not publish invented sources, quotations, or claims.</p><a class="text-link" href="/archive/">Read the publication <span aria-hidden="true">→</span></a></div>
<div class="about-grid__label"><p class="eyebrow">Our place</p></div><div class="about-grid__copy"><h2>One CARBONE identity. An editorial point of view.</h2><p>CARBONE Notes shares the visual language of the CARBONE studio while keeping its own editorial purpose, source standards, and reader-first approach. It is a publication — not a product catalogue or a sales channel.</p><a class="text-link" href="https://carbone-tech.online/" rel="noopener noreferrer">Visit CARBONE <span aria-hidden="true">→</span></a></div></section>'''
    jsonld = {"@context": "https://schema.org", "@type": "AboutPage", "name": "About CARBONE Notes", "url": SITE_URL + "/about/", "isPartOf": SITE_URL + "/"}
    return shell("About — CARBONE Notes", "The mission, subject areas, and editorial principles of CARBONE Notes.", "/about/", content, "about", json_ld=jsonld)


def build_article(article: dict, all_articles: list[dict]) -> str:
    meta = {"@context": "https://schema.org", "@type": "Article", "headline": article["title"], "description": article["summary"], "datePublished": article["published_at"], "dateModified": article["updated_at"] or article["published_at"], "author": {"@type": "Organization", "name": article["author"]}, "publisher": {"@type": "Organization", "name": SITE_NAME, "url": SITE_URL + "/"}, "mainEntityOfPage": SITE_URL + article["url_path"], "articleSection": article["category_label"], "wordCount": article["word_count"], "inLanguage": "fr"}
    hero = f'<figure class="article-hero"><img src="{e(article["hero_image"])}" alt="{e(article["hero_image_alt"])}" loading="eager" decoding="async"><figcaption>{e(article["hero_image_alt"])}</figcaption></figure>' if article["hero_image"] else ""
    sources = "".join(f'<li><a href="{e(source["url"])}" rel="noopener noreferrer">{e(source["title"])} <span aria-hidden="true">→</span></a></li>' for source in article["sources"])
    related = [item for item in all_articles if item["slug"] != article["slug"] and item["category"] == article["category"]][:3]
    related_block = f'<section class="related-reading"><h2>More in {e(article["category_label"])}</h2>{article_list(related)}</section>' if related else ""
    toc_block = ""
    if len(article["toc"]) >= 3:
        items = "".join(f'<li><a href="#{e(item["id"])}">{e(item["label"])}</a></li>' for item in article["toc"])
        toc_block = f'<nav class="article-toc" aria-label="In this article"><p>In this article</p><ol>{items}</ol></nav>'
    content = f'''<div class="reading-progress" aria-hidden="true"><span data-reading-progress></span></div>
<article class="article-page" data-article-reading>
  <header class="article-header"><a class="category-label" href="/{e(article['category'])}/">{e(article['category_label'])}</a><h1>{e(article['title'])}</h1><p class="article-deck">{e(article['summary'])}</p>
  <div class="article-byline"><span>By <strong>{e(article['author'])}</strong></span><span><time datetime="{e(article['published_at'])}">{e(article['date_label'])}</time> · {article['reading_time']} min read</span></div></header>
  {hero}
  {toc_block}
  <div class="article-body">{article['body_html']}</div>
  <section class="article-sources"><h2>Sources and further reading</h2><ol>{sources}</ol></section>
  <section class="preferred-source"><h2>Retrouver CARBONE Notes sur Google</h2><p>Tu lis ces notes régulièrement ? Ajoute le blog comme source préférée : Google te montrera nos prochains articles plus facilement.</p><a class="text-link" href="https://www.google.com/preferences/source?q=blog.carbone-tech.online" rel="noopener noreferrer">Ajouter comme source préférée <span aria-hidden="true">→</span></a></section>
  {related_block}
</article>'''
    return shell(f"{article['title']} — CARBONE Notes", article["summary"], article["url_path"], content, article["category"], "article", meta, ("/assets/js/reading.js",))


def build_feed(articles: list[dict]) -> str:
    last_build = f"    <lastBuildDate>{e(format_datetime(articles[0]['published'], usegmt=True))}</lastBuildDate>\n" if articles else ""
    items = []
    for article in articles[:30]:
        link = SITE_URL + article["url_path"]
        published = format_datetime(article["published"], usegmt=True)
        items.append(f'''    <item>
      <title>{e(article['title'])}</title>
      <link>{e(link)}</link>
      <guid isPermaLink="true">{e(link)}</guid>
      <description>{e(article['summary'])}</description>
      <category>{e(article['category_label'])}</category>
      <pubDate>{e(published)}</pubDate>
    </item>''')
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>{SITE_NAME}</title>
    <link>{SITE_URL}/</link>
    <description>{e(SITE_DESCRIPTION)}</description>
    <language>fr</language>
{last_build}{chr(10).join(items)}
  </channel>
</rss>
'''


def build_sitemap(articles: list[dict]) -> str:
    urls = ["/", "/archive/", "/about/", *[f"/{slug}/" for slug in CATEGORIES]]
    entries = [f"  <url><loc>{e(SITE_URL + path)}</loc></url>" for path in urls]
    for article in articles:
        lastmod = article["updated"] or article["published"]
        entries.append(f"  <url><loc>{e(SITE_URL + article['url_path'])}</loc><lastmod>{lastmod.date().isoformat()}</lastmod></url>")
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(entries) + "\n</urlset>\n"


def build_site(output: Path, content_dir: Path = CONTENT) -> dict:
    articles = load_articles(content_dir)
    output = output.resolve()
    # The output directory is deleted before generation, so refuse targets
    # whose loss would be catastrophic (filesystem root, home, this repo,
    # or any ancestor of it) instead of trusting the caller.
    if output.parent == output or output == Path.home() or ROOT == output or ROOT.is_relative_to(output):
        raise BuildError(f"refusing to delete unsafe output directory: {output}")
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True, exist_ok=True)

    write_file(output / "index.html", build_home(articles))
    write_file(output / "archive" / "index.html", build_archive(articles))
    write_file(output / "about" / "index.html", build_about())
    for slug in CATEGORIES:
        write_file(output / slug / "index.html", build_category(slug, articles))
    for article in articles:
        write_file(output / "articles" / article["slug"] / "index.html", build_article(article, articles))

    public_index = [{key: article[key] for key in ("slug", "title", "summary", "category", "category_label", "published_at", "date_label", "author", "reading_time", "url_path")} for article in articles]
    write_file(output / "articles.json", json.dumps(public_index, ensure_ascii=False, indent=2) + "\n")
    write_file(output / "feed.xml", build_feed(articles))
    write_file(output / "sitemap.xml", build_sitemap(articles))
    robots = (
        "# CARBONE Notes — moteurs de recherche et assistants IA\n"
        "# Recherche / récupération à la demande : autorisés.\n"
        "# Robots dédiés à l'entraînement de modèles : refusés (même politique que carbone-tech.online).\n\n"
        "User-agent: *\nAllow: /\n\n"
        "User-agent: Googlebot\nAllow: /\n\n"
        "User-agent: OAI-SearchBot\nAllow: /\n\n"
        "User-agent: ChatGPT-User\nAllow: /\n\n"
        "User-agent: Claude-SearchBot\nAllow: /\n\n"
        "User-agent: Claude-User\nAllow: /\n\n"
        "User-agent: PerplexityBot\nAllow: /\n\n"
        "User-agent: Perplexity-User\nAllow: /\n\n"
        "User-agent: Google-Extended\nDisallow: /\n\n"
        "User-agent: GPTBot\nDisallow: /\n\n"
        "User-agent: ClaudeBot\nDisallow: /\n\n"
        "Sitemap: " + SITE_URL + "/sitemap.xml\n"
    )
    write_file(output / "robots.txt", robots)

    shutil.copytree(ASSETS, output / "assets", dirs_exist_ok=True, ignore=shutil.ignore_patterns(".gitkeep"))
    verification = ROOT / "google859555ab88913159.html"
    if verification.is_file():
        shutil.copy2(verification, output / verification.name)
    return {"articles": len(articles), "pages": 3 + len(CATEGORIES) + len(articles), "output": str(output)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    output = args.output.resolve()
    try:
        result = build_site(output)
    except (BuildError, OSError) as exc:
        print(f"BUILD ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"BUILD OK: {result['articles']} articles, {result['pages']} generated HTML pages -> {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

