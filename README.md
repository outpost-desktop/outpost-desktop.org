# outpost-desktop.org

Outpost's enterprise Linux desktop website. Plain HTML, CSS, and a small progressive enhancement for mobile navigation. No build dependencies, external fonts, analytics, or third-party runtime requests.

## Preview

```sh
python3 -m http.server 8080 --directory site --bind 127.0.0.1
```

Open http://127.0.0.1:8080. Only `site/` is public. Design mockups and review notes are not included in the published artifact.

## Check

```sh
python3 scripts/check.py
node --check site/site.js
```

The checker validates local links, section anchors, HTML nesting, image metadata, CSS assets, sitemap, and the custom domain. Also review desktop and narrow-screen layouts, keyboard navigation, mobile menu dismissal, reduced motion, and the evaluation disclosure when changing the interface. GitHub Actions runs these checks on pushes and pull requests.

## Verification

Local Chrome checks passed at 320, 390, 768, 1024, and 1440px without horizontal overflow. Verified skip navigation, menu dismissal and Escape focus, section links, evaluation disclosure, reduced motion, the 404 return link, and navigation without JavaScript. No browser errors or failed local assets were observed. Desktop and mobile captures were visually inspected. All seven unique public GitHub links returned HTTP 200. This is browser verification, not a formal accessibility audit.

## Publish, when authorized

The site has not been published. The Pages workflow is manual and only deploys `main`.

1. Review and merge the approved implementation into `main`.
2. Set the repository's **Settings → Pages → Build and deployment → Source** to **GitHub Actions**.
3. Configure the custom domain `outpost-desktop.org` in Pages, then configure and verify the domain's DNS using GitHub's current instructions. Enable HTTPS when available. `site/CNAME` records the intended domain; it does not configure DNS or the repository setting.
4. Run **Publish GitHub Pages** from `main`. Subsequent releases also require an explicit manual run.

See [GitHub's custom workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) and [custom domain documentation](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site).

## Content and assets

The approved enterprise wave direction is in `mockups/04-enterprise-waves.png`. Implementation adds separation between sections, responsive layouts, original product captures, accessible navigation, documentation links, and evaluation information.

Product copy is based on the local Outpost README, Using Outpost, Managing Outpost, and packaging documentation, reviewed against checkout `55129fb`. Update release status, prerequisites, repository links, and tested-environment claims from those sources as the desktop evolves. Hardened-environment compatibility must not be described as deployment certification. Agent support means bounded execution through Workspaces, not a bundled AI assistant. The Workspace illustration is conceptual.

Assets copied without image modification from `../outpost`:

| Website asset | Original |
| --- | --- |
| `site/assets/overview.png` | `docs/images/outpost-overview.png` |
| `site/assets/applications.png` | `docs/images/outpost-applications.png` |
| `site/assets/teal-waves.png` | `design/backgrounds/summary-wallpaper.png` |
| `site/assets/graphite-waves.png` | `design/backgrounds/graphite-current.png` |

CSS clips the screenshot's outer VM frame for presentation. Following a screenshot link opens the complete original capture. The Applications screenshot predates the newer Flatpak management interface and is labeled as the launcher. Screenshots are static product captures; the desktop's Overview itself is live.

Outpost's original artwork and documentation are Apache-2.0 licensed; the license is preserved in `site/LICENSE.txt`. Mockup prompts are retained alongside the review images.
