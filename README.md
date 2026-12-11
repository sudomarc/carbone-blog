# CARBONE Notes

A quiet, carefully edited publication about the technologies, scientific ideas, and security questions shaping everyday life.

**Production URL:** <https://blog.carbone-tech.online>
**Editorial identity:** CARBONE Notes
**Publishing model:** reviewed Markdown articles, generated into a static site.

## What this repository contains

- A responsive publication homepage, archive, four category pages, an About page, and generated article pages.
- The shared CARBONE studio visual identity: mineral palette, Space Grotesk / Inter typography, crystalline geometry, and consistent light / dark themes.
- One source of truth for article metadata: TOML front matter in `content/articles/*.md`.
- Combined archive search, category filtering, and chronological sorting.
- Light, dark, and system theme modes with a persisted reader preference.
- Generated RSS, XML sitemap, robots file, canonical metadata, Open Graph/Twitter metadata, and JSON-LD.
- A build validator for article metadata, local images, generated routes, internal links, RSS, sitemap, and page metadata.

There are no seeded or invented articles. Empty archives and category pages are intentional until reviewed material is published.

## Requirements

- Python 3.12 or newer
- pip
- Node.js 20 or newer (only for the small browser-logic unit tests)

Install the Python dependency:

```bash
python -m pip install -r requirements.txt
```

Build and validate:

```bash
make test
python scripts/build.py --output dist
python scripts/validate_site.py dist
python -m http.server 8000 --directory dist
```

Then open <http://localhost:8000>.

## Publishing an article

1. Create a UTF-8 Markdown file in `content/articles/`.
2. Add the TOML front matter defined in [`docs/content-model.md`](docs/content-model.md).
3. Write the article in Markdown and list the primary sources explicitly.
4. Add local artwork only when it materially helps the reader. Place it under `assets/images/`, provide alt text, and declare its path in front matter.
5. Run `make test`, build, and validation.
6. Open a pull request. CI verifies the generated publication before merge.

The generated output is not committed. `render.yaml` defines the new Render build command. The existing Render service currently has automatic deploys from `main`, but its account-level build command was still the old copy-based command when inspected; that external setting has not been changed. Confirm it matches `render.yaml` before treating the Render release as healthy. Cloudflare Pages remains the manually released primary host; its external build configuration was not changed or independently verified.

## Project structure

```text
.
├── .github/workflows/ci.yml
├── assets/
│   ├── brand/favicon.svg
│   ├── css/site.css
│   ├── images/
│   └── js/
├── content/articles/
├── docs/
├── scripts/build.py
├── scripts/validate_site.py
├── tests/
├── tests-js/
├── AGENTS.md
├── Makefile
├── README.md
├── render.yaml
└── requirements.txt
```

## Routes

- `/` — latest publications and subject areas
- `/archive/` — searchable and filterable archive
- `/technology/`, `/cybersecurity/`, `/science/`, `/health/` — category indexes
- `/articles/<slug>/` — individual article
- `/about/` — mission and editorial standards
- `/feed.xml` — RSS 2.0 feed
- `/sitemap.xml` — canonical URL inventory

## Hosting

The public hostname remains `blog.carbone-tech.online`. The existing Cloudflare Pages project remains the primary host and is still manually released; Render remains the secondary static host with automatic deploys from `main`. The application build output remains `dist/`. Provider account settings have not been changed; see [`docs/hosting.md`](docs/hosting.md) for the verified Render build-command caveat.

Repository secrets and external hosting configuration are intentionally outside this codebase and are not changed by this reconstruction.
