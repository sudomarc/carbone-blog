# CARBONE Notes — Design system

CARBONE Notes shares the visual identity of the CARBONE studio. The publication keeps its own editorial voice and reading architecture, but must not look like an unrelated brand.

## Brand reference

The canonical direction is **CRYSTALLINE STRUCTURE**, documented in the CARBONE studio repository. It describes a digital studio built around the idea that complexity takes form. Notes translates the same visual vocabulary into an editorial interface.

| Token | Value | Application |
|---|---:|---|
| Graphite | `#171814` | Dark theme background |
| Ink | `#161613` | Borders, shadows, light theme foreground |
| Warm paper | `#F4EFE3` | Light theme background |
| Forest | `#1E5C3A` | Light theme accent |
| Mineral green | `#B8E56A` | Dark theme accent |
| Pop | `#FFD23F` | Highlights, hover states, selection |

## Typography

- **Space Grotesk** for display headings, page titles, navigation, and short statements.
- **Newsreader** (serif) for article body and summaries — reading comfort first.
- **Inter** for interface text.
- System monospace for dates, categories, metadata, and labels.

## Neo-brutalist interface (2026-12-11)

At the owner's request, the interface is neo-brutalist, clean and deliberate:

- **One token file, one component file.** `assets/css/brand.css` holds only tokens; `assets/css/site.css` holds every component rule. No second visual system.
- **Hard geometry.** 3px ink borders, square corners, hard offset shadows (`6px 6px 0`), no blur, no soft gradients, no glassmorphism.
- **Flat frank colour.** Warm paper, hard ink, forest accent, one pop yellow used for highlights and hover. Dark theme keeps the same geometry with mineral green accent.
- **The writing sits in bordered blocks.** Featured article, article rows, intro lede, table of contents, sources, and footer are bordered panels with hard shadows; hover states shift or fill with pop colour.
- **Reading is unchanged.** Single centred column (42rem measure, 19px serif, 1.75 line-height), automatic table of contents, byline, numbered sources. Articles, URLs, RSS, logo, and footer contact stay intact.
- Contrast, keyboard focus (3px outline), reduced motion, mobile layout, and both themes are preserved. Shadows shrink on small screens so nothing overflows.

## Editorial distinction

CARBONE Notes is a publication within the CARBONE ecosystem. It shares the studio's identity but retains an independent editorial purpose, evidence standards, source transparency, and reader-first navigation. Do not frame CARBONE as a cybersecurity service provider; cybersecurity remains one editorial subject among four.

## Review checklist

- Thick borders, hard shadows, flat colour — no soft gradients or generic AI-template look.
- Body text remains readable and calm; metadata is visibly secondary.
- Keyboard focus, reduced motion, contrast, responsive navigation, and dark theme are preserved.
- No sample articles, invented authors, fabricated citations, or placeholder editorial claims are added.
