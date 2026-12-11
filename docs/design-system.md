# CARBONE Notes — Design system

CARBONE Notes shares the visual identity of the CARBONE studio. The publication keeps its own editorial voice and reading architecture, but must not look like an unrelated brand.

## Brand reference

The canonical direction is **CRYSTALLINE STRUCTURE**, documented in the CARBONE studio repository. It describes a digital studio built around the idea that complexity takes form. Notes translates the same visual vocabulary into an editorial interface.

| Token | Value | Application |
|---|---:|---|
| Graphite | `#111714` | Dark theme background |
| Basalt | `#18211B` | Dark surfaces, footer |
| Rock | `#303B33` | Facets and borders |
| Quartz | `#F0F2EB` | Dark theme foreground |
| Mineral | `#AAB5AA` | Secondary text |
| Mineral green | `#B8E56A` | Dark theme accent |
| Warm paper | `#F7F6F2` | Light theme background |
| Ink | `#292D28` | Light theme foreground |
| Muted forest | `#53634F` | Light theme accent |

## Typography

- **Space Grotesk** for display headings, page titles, and short statements.
- **Inter** for body copy and reading.
- System monospace for navigation labels, dates, categories, metadata, and indexes.

## Composition

- Architectural and editorial rather than a generic collection of cards.
- Thin mineral borders, clear alignments, restrained square geometry, and carefully spaced annotations.
- Faceted forms may appear where they communicate the brand's material / structural metaphor; they are not ornamental wallpaper.
- The green accent is functional and sparse. Do not use broad neon gradients or glowing outlines.
- The light and dark themes are two expressions of the same design system.

## Editorial distinction

CARBONE Notes is a publication within the CARBONE ecosystem. It shares the studio's identity but retains an independent editorial purpose, evidence standards, source transparency, and reader-first navigation. Do not frame CARBONE as a cybersecurity service provider; cybersecurity remains one editorial subject among four.

## Review checklist

- The visual language matches the main CARBONE studio: palette, type, geometry, controls, and spacing.
- Body text remains readable and calm; metadata is visibly secondary.
- Keyboard focus, reduced motion, contrast, responsive navigation, and dark theme are preserved.
- No sample articles, invented authors, fabricated citations, or placeholder editorial claims are added.


## Editorial redesign (2026-12-11)

The publication interface follows the conventions of established
editorial blogs — Anthropic's newsroom is the reference — while
keeping the CARBONE identity above:

- **One token file, one component file.** `assets/css/brand.css`
  holds only tokens (palette and type shared with carbone-site);
  `assets/css/site.css` holds every component rule. There is no
  second, competing visual system.
- **Typography carries the design.** Newsreader (serif) for
  headlines, summaries, and article body; Inter for interface
  text; Space Grotesk only for the wordmark. No monospace
  micro-labels, no numbered section markers.
- **The writing is the interface.** Home = short statement of
  purpose, subject links, the most recent article featured, then
  a hairline list (subject · date · reading time, title, summary).
  No decorative geometry, hero illustration, or card grid.
- **Article page** is a single centred reading column
  (42rem measure, 19px serif, 1.75 line-height) with an automatic
  table of contents when the article has at least three sections,
  a quiet byline, and sources set as a simple numbered list.
- Accent colour stays the CARBONE muted forest (`#53634f` light,
  `#b7c6b0` dark); it is used for links and labels only.
