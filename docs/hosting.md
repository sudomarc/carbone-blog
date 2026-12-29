# Hosting and release boundaries

## Known production arrangement

The existing deployment notes identify `https://blog.carbone-tech.online` as the canonical public URL. Cloudflare Pages project `carbone-blog` is the primary host, connected to `main` with automatic releases disabled. Render is the secondary static host, connected to `main` with automatic deploys enabled. Both publish the `dist/` directory.

This reconstruction retains the hostname, static-output model, Render service name/domain, Cloudflare project, DNS, and manual-primary/automatic-backup release split. `render.yaml` declares the new build command and keeps the existing static publishing target.

## GitHub Pages workflow (checked 2026-12-29)

`.github/workflows/pages.yml` builds, validates, and deploys `dist/` to GitHub Pages on every push to `main`, and the repository Pages configuration names `blog.carbone-tech.online` as its custom domain. Both this workflow and the CI workflow were `disabled_manually` when checked on 2026-12-29 (account billing blocked), so neither currently runs. Re-enabling the Pages workflow would make every merge to `main` an automatic production deployment, which conflicts with the manual-release model above; decide deliberately before re-enabling it.

## Deployment caveat verified on 2026-12-11

The connected Render account currently reports the `carbone-blog` static service on `main` with automatic deploys enabled. Its live service configuration still reports the old copy-based build command (`cp index.html archive.html about.html topics.html ...`), which references files removed by this reconstruction. The new `render.yaml` is committed in the repository, but no Render service setting or Blueprint sync was applied from this task. Do not assume the account-level service command has changed merely because this file changed; align and verify it before relying on a Render deployment. A merge to `main` may trigger an automatic deployment against that old command.

The Cloudflare Pages account configuration was not queried, changed, or deployed. Its current build command and release output therefore remain unverified from the provider account.

## Boundaries

- No Cloudflare project, custom-domain, DNS, API-token, or production setting is changed by this repository change.
- No Render service is created, deleted, renamed, or reconfigured in the Render account. The repository `render.yaml` describes the same static service and domain, but the live service build command must be independently aligned.
- The existing GitHub Actions secrets and variables are not accessed or modified.
- The previous scheduled NVIDIA NIM / NewsAPI auto-authoring job is retired. It depended on a large legacy HTML writer and could create articles directly on `main`; the new publication model requires source-backed Markdown and a reviewed pull request. Existing secret values remain in repository settings but are no longer consumed by this repository.
- A merge to `main` may trigger Render's existing automatic deployment. Cloudflare Pages still requires its existing manual release action. Verify each provider's release state independently; a successful repository build is not proof of a production deployment.
