# Article content model

Each published article is a UTF-8 Markdown file at `content/articles/<slug>.md`. The TOML front matter is the canonical metadata record; the build derives article HTML, archive data, category indexes, RSS, and sitemap from it.

## Required fields

```toml
+++
slug = "measured-technology-example"
title = "A precise, reader-first headline"
summary = "A factual synopsis of the article, written in one or two sentences."
category = "technology" # technology | cybersecurity | science | health
published_at = "2026-12-11T09:00:00Z"
author = "CARBONE Notes"

[[sources]]
title = "Primary source title"
url = "https://example.org/primary-source"

[[sources]]
title = "Independent corroborating source"
url = "https://example.net/report"
+++

## First section

Write the article in Markdown. Raw HTML is not enabled.
```

## Optional image fields

```toml
hero_image = "assets/images/illustration.webp"
hero_image_alt = "A factual description of the image."
```

Images must be local files inside `assets/images/`. Do not add stock imagery solely to fill a card or article header. Both image fields are required when `hero_image` is present.

## Validation rules

- The file name and `slug` must match; slugs are lowercase, hyphen-separated, and unique.
- `title`, `summary`, `category`, `published_at`, `author`, and at least one `sources` entry are required.
- `published_at` must be a valid timezone-aware ISO-8601 timestamp and must not be in the future.
- The article body must contain substantive text (at least 80 words).
- Source URLs must be absolute HTTPS URLs with a host.
- Unknown categories, duplicate slugs, missing images, malformed TOML, unsafe URLs, and broken local links fail the build.
- Reading time is calculated from the body at 220 words per minute; it is not manually entered.

Add an article only when its facts and sources are ready for publication. Unknown front matter fields are rejected by the build (a `draft = true` flag, for example, fails loudly instead of being ignored and published anyway); there is no draft state — an article file in `content/articles/` is published by the next build.
