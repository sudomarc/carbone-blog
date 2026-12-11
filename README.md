# carbone-blog

A modern, lightweight HTML blog built with Carbone.

## Overview

**Carbone Notes** is the editorial publication within the CARBONE ecosystem. Its editorial identity remains distinct from the people who maintain its technology. The site is a lightweight static HTML publication with a Python-based article generation and validation workflow.

## Production hosting

- Public URL: https://blog.carbone-tech.online
- Primary host: Cloudflare Pages project `carbone-blog`, published to `blog.carbone-tech.online`.
- Cloudflare Pages is connected to `main`, but automatic production and preview deployments are disabled; releases are triggered manually.
- Backup host: Render Static Site, connected to `main` with automatic deploys enabled.
- Build output: `dist/`, assembled from the public HTML, CSS, image and article assets.
- Cloudflare manages DNS, proxying and HTTPS for the public domain.
- The scheduled publishing workflow commits new articles to `main`; Render updates automatically. Deploy Cloudflare Pages manually after a publication when the primary site should be refreshed.
- Canonical URLs, RSS links, sitemap and `robots.txt` use `https://blog.carbone-tech.online`.

## Features

- 📝 Clean, semantic HTML structure
- 🎨 Minimal and responsive design
- ⚡ Fast loading and performance
- 📱 Mobile-friendly layout
- 🔍 SEO-optimized markup
- 📚 Easy to customize and extend

## Getting Started

### Prerequisites

- A web server or local development environment
- A modern web browser

### Installation

1. Clone the repository:
```bash
git clone https://github.com/sudomarc/carbone-blog.git
```

2. Navigate to the project directory:
```bash
cd carbone-blog
```

3. Open `index.html` in your browser or serve the files with a local server:
```bash
# Using Python 3
python -m http.server 8000

# Using Node.js
npx http-server
```

## Project Structure

```
carbone-blog/
├── index.html          # Main landing page
├── posts/              # Blog post files
├── css/                # Stylesheets
├── js/                 # JavaScript files
├── img/                # Images and assets
└── README.md          # This file
```

## AI Article Generation

The publishing workflow uses **NVIDIA NIM by default**.

1. Add the repository secret `NVIDIA_API_KEY` in GitHub → Settings → Secrets and variables → Actions.
2. Keep `NEWS_API_KEY` configured for source retrieval.
3. Optionally set the repository variable `NVIDIA_MODEL` (default: `nvidia/nemotron-3.5-lightning-30b-a3b`) and `NVIDIA_MAX_TOKENS` (default: `4096`).

NVIDIA NIM uses the OpenAI-compatible `/v1/chat/completions` endpoint at `https://integrate.api.nvidia.com/v1`.

**OpenRouter is retained as a legacy provider**, not the default. To use it deliberately, set the repository variable `AI_PROVIDER=openrouter` and provide the `OPENROUTER_API_KEY` secret. Its model and fallback settings remain available through `OPENROUTER_MODEL` and `OPENROUTER_FALLBACK_MODELS`.

## Creating Blog Posts

1. Create a new HTML file in the `posts/` directory
2. Follow the template structure from existing posts
3. Add the post to the index/archive page
4. Customize styling as needed

## Customization

- Modify CSS files in the `css/` directory for styling changes
- Update the site title and metadata in the `<head>` section of HTML files
- Add JavaScript functionality in the `js/` directory

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Feel free to submit issues or pull requests to help improve the blog.

## Author

**Carbone Notes** is the publication identity. Technical maintenance: [Sudomarc](https://github.com/sudomarc).

## Contact

For questions or suggestions, please open an issue on this repository.

---

*Last updated: December 11, 2026*