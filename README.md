# outpost-desktop.org

Outpost's enterprise Linux desktop website. Plain HTML, CSS, and a small progressive enhancement for mobile navigation. No build dependencies, external fonts, analytics, or third-party runtime requests.

## Pages

- `site/index.html`: concise product overview and links to the major topics.
- `site/desktop.html`: screenshot-led desktop tour, native Flatpak management, personalization, and professional capabilities.
- `site/management.html`: enterprise machine policy, operational lifecycle, login branding, and evaluation guidance.
- `site/security.html`: SELinux, enterprise policy, STIG testing, and evidence limits.
- `site/workspaces.html`: isolation profiles, sharing, and agentic workloads.
- `site/docs.html`: installation, user, administrator, build, and contribution guides.
- `site/install.html`: Rocky Linux RPM installation and updates.

Each topic has its own title, description, canonical URL, and sitemap entry. Every public page has a clearly marked hero (`data-page-hero`) with one main heading, a short purpose statement, and a primary next action. Topic heroes use the shared `.page-hero` layout; screenshots, the policy overview, Workspace illustration, and role-based guide links provide page-specific context. Desktop and mobile navigation use page links, with the current topic highlighted. Shared styles live in `site/styles.css`; keep the static header/footer navigation consistent when adding pages.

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

The checker validates local links, section anchors, HTML nesting, image metadata, CSS assets, sitemap coverage, and the custom domain. Also review desktop and narrow-screen layouts, keyboard navigation, mobile menu dismissal, reduced motion, and the evaluation disclosure when changing the interface. GitHub Actions runs these checks on pushes and pull requests.

## Verification

Local Chrome checks passed on all six public pages at 320, 390, 768, 1024, and 1440px without horizontal overflow. Verified page-to-page navigation, current-topic states, canonical URLs, homepage-to-topic journeys, documentation-to-install navigation, home links, skip navigation, mobile menu dismissal and Escape focus, and navigation without JavaScript. Earlier checks also covered installation disclosures, reduced motion, and the 404 return link. No browser errors or failed local assets were observed. Desktop and mobile captures were visually inspected. The original seven public GitHub links and the newly added QEMU and Rocky Linux repository documentation links returned HTTP 200. The hero refinement was checked across all six public pages: one hero and main heading per page, working primary actions, the Agentic sandboxes link, four Desktop screenshots, installation and Flatpak disclosures, and navigation without JavaScript. This is browser verification, not a formal accessibility audit.

## Publish

The Pages workflow automatically validates and deploys every push to `main`. Failed validation prevents deployment. Other branches do not deploy.

1. Review and merge the approved implementation into `main`.
2. Set the repository's **Settings → Pages → Build and deployment → Source** to **GitHub Actions**.
3. Configure the custom domain `outpost-desktop.org` in Pages and follow the [domain verification and DNS setup guide](DEPLOYMENT.md). Enable HTTPS when available. GitHub Actions ignores `site/CNAME`; the Pages setting configures the domain. `site/` is the published root, so no repository-root CNAME is needed.
4. Push to `main` to publish. To redeploy manually, run **Publish GitHub Pages** from `main` in Actions.

See [GitHub's custom workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) and [custom domain documentation](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site).

## Content and assets

The approved enterprise wave direction is in `mockups/04-enterprise-waves.png`. Implementation adds separation between sections, responsive layouts, original product captures, accessible navigation, documentation links, and evaluation information.

Product copy is based on the local Outpost README, Using Outpost, Managing Outpost, and packaging documentation, originally reviewed against checkout `55129fb`. The enterprise capability additions were checked against the current local user guide. Installation information was checked against the live repository configuration, RPM metadata for both architectures, and upstream packaging documentation. Update release status, prerequisites, repository links, and tested-environment claims from those sources as the desktop evolves. Hardened-environment compatibility must not be described as deployment certification. Agent support means bounded execution through Workspaces, not a bundled AI assistant. The Workspace illustration is conceptual.

### Installation information

`site/install.html` documents the Rocky Linux 10 development channel for `aarch64` and `x86_64`. Both published `outpost` RPMs and their repository metadata were verified available. The current configuration at [outpost.repo](https://gmkurtzer.github.io/outpost/repo/outpost.repo) enables HTTPS verification and disables package/repository GPG checking. The site labels these packages as unsigned development builds; it no longer says that all public packages are unavailable.

DNF repository setup follows the [Rocky Linux repository guide](https://docs.rockylinux.org/teams/rel_eng/repo/). Login-manager switching behavior follows the [Outpost packaging guide](https://github.com/gmkurtzer/outpost/blob/main/packaging/README.md). Shell snippets passed syntax checking; installation itself was not executed on this macOS host. Recheck repository trust settings and packaging behavior when publishing installation changes. When hosting moves to the `outpost-desktop` organization, update both repository references in `site/install.html` and this note after verifying the new URL.

Assets copied without image modification from `../outpost`:

| Website asset | Original |
| --- | --- |
| `site/assets/overview.png` | `docs/images/outpost-overview.png` |
| `site/assets/applications.png` | `docs/images/outpost-applications.png` |
| `site/assets/workspace-overview.png` | `docs/images/outpost-workspace-overview.png` |
| `site/assets/global-settings.png` | `docs/images/outpost-global-settings.png` |
| `site/assets/teal-waves.png` | `design/backgrounds/summary-wallpaper.png` |
| `site/assets/graphite-waves.png` | `design/backgrounds/graphite-current.png` |

CSS clips the screenshot's outer VM frame for presentation. Screenshots are static, non-clickable images. The Desktop page uses four real captures: Applications, Overview, selected Workspace, and Global Settings. The Applications screenshot predates the newer Flatpak management interface and is labeled as the launcher. Flatpak behavior and its current limitations are described from `docs/USING-OUTPOST.md`; design mockups are not presented as runtime screenshots. Screenshots are static product captures; the desktop's Overview itself is live.

Outpost's original artwork and documentation are Apache-2.0 licensed; the license is preserved in `site/LICENSE.txt`. Mockup prompts are retained alongside the review images.

The additional Display settings capture (`site/assets/display-settings.png`) was supplied by the user. Its original pixels are preserved; `.display-settings-capture` crops the page presentation to the Global Settings dialog, hiding the QEMU frame and outer margins.

The four-square brand mark (`site/assets/outpost-logo.png`) is copied unchanged from `../outpost/crates/outpost-greeter/assets/login-animation/01.png`, the native greeter's default frame with the top-right tile emphasized. It appears in site headers, footers, and the homepage introduction. The source asset instructions prohibit independent redrawing; refresh it from the native export when branding changes.

The user supplied `four-workspaces.png` and `login-screen.png`. The homepage hero uses the updated four-Workspace Overview with a browser and terminal running; the Desktop tour includes the login screen. Both retain their original pixels, with `.native-capture` hiding the QEMU frame in the page layout. Branding follows the greeter's `.brand-name` styling in `crates/outpost-greeter/src/main.rs`: uppercase sans serif, weight 500, and wide letter spacing, scaled to fit website navigation.

The homepage hero uses `site/assets/hero-moss-glass.png`, original generated artwork with dark architectural glass forms in the desktop screenshot’s moss-green and gold palette. Its composition is distinct from the desktop wallpaper. A dark overlay preserves text contrast and fades into the next section.

The user-provided `focused-desktop.png` appears directly below the homepage hero, moving from the four-Workspace Overview into a single desktop with a running terminal. The original screenshot is preserved, with the shared `.native-capture` layout hiding the QEMU frame.

Management page content was reviewed against Outpost checkout `b74b7f8`: `docs/MANAGING-OUTPOST.md`, `docs/USING-OUTPOST.md`, `crates/outpost-platform/src/lib.rs` (MachinePolicy and trusted loading), compositor idle-policy integration, greeter branding, and `packaging/outpost.spec` configuration preservation. It describes workstation controls, not a central fleet-management service.

The favicon is a small-size adaptation of the four-square mark: solid cream tiles with the top-right tile in gold, filling a 32px SVG canvas. This keeps the silhouette visible at 16px; full-size branding retains the native artwork.

## Image delivery

Screenshots use quality-86 WebP at 800px and 1600px with responsive `srcset`; backgrounds use quality-80 WebP capped at 1600px. Below-the-fold captures retain lazy loading. The PNG originals are retained for regeneration and the existing social preview; the browser does not request them for displayed screenshots or backgrounds. Screenshot links and hover brightening are removed.

Regenerate with `node scripts/optimize-images.cjs` (requires `sharp`). The script leaves originals untouched.

## Published build information

`scripts/update-release.py` reads the development RPM repository for x86_64 and aarch64, checks each primary metadata checksum, and selects the most recently built published `outpost` package for each architecture. It stores the snapshot in `site/data/release.json` and renders the same summary on the home and install pages. Run with Python 3 and `zstd`. This is the fallback for JavaScript-disabled or offline visitors.

GitHub Actions only validates and publishes the site; it does not fetch release metadata. The existing static HTML is a fallback snapshot. The home and install pages fetch DNF metadata directly in the browser on load, every five minutes while visible, and when returning to the tab. Both architectures must succeed before build details and download links update. Failed requests retain the previous values with a fallback notice. Repository CDN caching may delay newly published metadata.

“Repository updated” comes from the primary metadata timestamp, not the website build time or an assumed release date. This repository currently publishes development builds, not stable releases. JavaScript formats timestamps as minutes, hours, days, or weeks ago and updates them every minute; without JavaScript, absolute UTC dates remain visible. The exact date is also available on hover. Update the repository base URL in the script when hosting moves.

The install hero includes direct RPM downloads for both architectures. Their URLs come from the selected package’s primary metadata location and refresh alongside the version summaries.

Browser metadata decoding uses vendored [fzstd 0.1.1](https://github.com/101arrowz/fzstd) (MIT; license in `site/vendor/fzstd-LICENSE.txt`). Metadata checksums are verified before decompression.
