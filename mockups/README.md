# Website design proposal

Revision 3: `04-enterprise-waves.png` was approved for implementation with more separation between sections. The working site is in `../site/`. Revision 2 was too spacious. This direction leads with Enterprise Linux Desktop, balances security and user experience, and incorporates the actual `summary-wallpaper.png` and `graphite-current.png` wave backgrounds. Content emphasizes SELinux, documented STIG-profile lifecycle tests, explicit administrator policy, bounded agentic workloads, and daily desktop features. The agent-workspace illustration is conceptual, not a product screenshot or an integrated agent feature. Exact built-in image generation prompt: `04-enterprise-waves-prompt.txt`. Implementation must use original screenshot assets and retain the distinction between tested compatibility and deployment certification.

Revision 2: `03-minimal-homepage.png` is an earlier exploration, superseded by revision 3. The initial designs were rejected as too busy. This revision uses spacious typography, one dominant screenshot, minimal navigation, and supporting pages for detailed features. Generated with the built-in image tool; its exact prompt is in `03-minimal-homepage-prompt.txt`.

Design history for outpost-desktop.org. The implementation and a manual GitHub Pages workflow are now prepared; nothing has been published.

## Direction

Match the actual desktop screenshots: charcoal surfaces, warm white text, amber accents, thin borders, and softly rounded panels. Use product screenshots rather than standalone scene artwork. The generated mockups approximate screenshot inserts; implementation should use the original PNGs directly.

- `01-homepage.png`: product introduction, screenshot-led features, Workspace profiles, applications, customization, evaluation status, and documentation links.
- `02-workspaces-mobile.png`: Workspace comparison page and responsive homepage concept.

## Proposed site coverage

- Home and features: live Overview, tiled/floating windows, native applications, Flatpak management, appearance, and accessibility.
- Workspaces: Host Access, Ephemeral, and Sandboxed; persistence, networking, and explicit folder shares.
- Security and management: SELinux, administrator defaults versus explicit restrictions, documented test evidence, and limitations. Do not present hardened-environment compatibility as deployment certification.
- Get Outpost: current release availability, supported evaluation environment, build prerequisites, development RPM and QEMU instructions. Current README says public signed packages are being prepared.
- Documentation: user, administrator, developer, and packaging guides.
- Community: contribution guidance, GitHub, issue reporting, and Apache 2.0 licensing.

The eventual site should support narrow screens, keyboard navigation, visible focus, readable contrast, reduced motion, meaningful image alternatives, descriptive page metadata, and a useful 404 page. GitHub Pages and domain setup follow design approval.

## Source review

Reviewed the local `../outpost` checkout at `55129fb`, branch `fix/screensaver-default-and-random-selection`. Existing uncommitted desktop edits were left untouched. Product statements are grounded in the current local documentation, not independent runtime verification.

Sources: `README.md`, `docs/USING-OUTPOST.md`, `docs/MANAGING-OUTPOST.md`, `docs/SETTINGS-SCOPE.md`, `design/README.md`, and `crates/outpost-tokens/src/lib.rs`.

Screenshot references: `docs/images/outpost-overview.png`, `docs/images/outpost-applications.png`, and `docs/images/outpost-global-settings.png`. These captures predate some documented features, including the newer Flatpak UI; refresh relevant captures before publication.

## Generation

Created with the built-in image generation tool. Exact prompts are retained in `prompts.json`. These images are proposals for visual review, not functional pages or final screenshot assets.
