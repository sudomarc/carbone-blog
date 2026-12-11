# CARBONE Notes — engineering and editorial governance

## Product identity
- CARBONE Notes is an independent editorial publication within the CARBONE ecosystem. It shares the current CARBONE studio visual identity; its editorial voice, purpose, and reading experience remain distinct.
- The publication covers Technology, Cybersecurity, Science, and Health.
- Prefer clarity, source transparency, reading quality, accessibility, and maintainability over feature count.

## Content integrity
- Never invent authors, sources, dates, quotations, claims, or article content.
- Every published article must have valid front matter, a timezone-aware publication date, a supported category, a unique slug, substantive Markdown content, and at least one identified source.
- Only local article images may be used. Every declared image must exist in `assets/images/` and have meaningful alternative text.
- Raw HTML is disabled in Markdown. External source links must use HTTPS.
- Empty content collections are a valid production state. Do not add sample or placeholder articles to make pages look populated.

## Architecture
- Keep the site statically generated with Python 3.12+ and a small, explicit dependency set.
- The Markdown front matter is TOML and is the sole source of truth for article metadata.
- Generated output belongs in `dist/`; never hand-edit generated pages, RSS, sitemap, or the article index.
- Keep browser JavaScript small, progressively enhanced, and free of third-party runtime dependencies.

## Workflow and safety
- Work on a task branch and open a pull request into `main`; never push directly to `main`.
- Never read, print, alter, or commit repository secrets or production credentials.
- Do not change GitHub repository settings, Cloudflare configuration, DNS, or hosting resources as part of an application change.
- Before merging, run `make test`, `python scripts/build.py --output dist`, `python scripts/validate_site.py dist`, and `git diff --check` (or the CI equivalents).
- Review the complete diff, generated URL inventory, accessibility basics, and responsive behavior before merging.
- Report exactly what was tested and distinguish local verification from production deployment verification.

- Follow `docs/design-system.md` for the canonical palette, typography, geometry, and interface treatment. Do not invent a separate visual identity for Notes.
