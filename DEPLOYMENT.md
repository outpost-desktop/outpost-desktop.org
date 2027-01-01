# GitHub Pages setup

The primary address is `https://outpost-desktop.org/`; `www.outpost-desktop.org` redirects there.

## Publishing source and CNAME

The Pages workflow uploads **only `site/`**. That directory becomes the published website root, not the repository root. `site/CNAME` contains the single primary domain, `outpost-desktop.org`.

For this custom Actions deployment, GitHub ignores the CNAME file: configure the domain in repository **Settings → Pages**. The file records our intended domain; duplicating it at the Git root or adding `www` to it is unnecessary.

## GitHub setup

1. In the `outpost-desktop` organization's **Settings → Pages**, add and verify `outpost-desktop.org`. Add the exact TXT name/value GitHub provides to DNS and keep it after verification. See [domain verification](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages).
2. Once the implementation is approved for `main`, merge it there.
3. In [repository Pages settings](https://github.com/outpost-desktop/outpost-desktop.org/settings/pages), choose **GitHub Actions** as the source and save **outpost-desktop.org** as the custom domain before setting the serving DNS records below.
4. Run **Actions → Publish GitHub Pages → Run workflow** on `main`.
5. Enable **Enforce HTTPS** once available. Allow up to 24 hours for DNS and certificate setup.

Every push to `main` automatically refreshes published RPM metadata, validates, and publishes the site. An hourly schedule also refreshes the version summaries; GitHub may delay scheduled runs. The manual workflow remains available for redeployment. Failed validation prevents deployment.

## DNS records

`@` means the bare domain. Use these records at your DNS provider:

| Type | Name | Value |
| --- | --- | --- |
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | outpost-desktop.github.io |

Optional IPv6 records, alongside the A records:

| Type | Name | Value |
| --- | --- | --- |
| AAAA | @ | 2606:50c0:8000::153 |
| AAAA | @ | 2606:50c0:8001::153 |
| AAAA | @ | 2606:50c0:8002::153 |
| AAAA | @ | 2606:50c0:8003::153 |

Replace conflicting web-hosting records for `@` and `www`; preserve unrelated mail and TXT records. The `www` target has no protocol or repository path. GitHub automatically redirects `www` to the configured primary domain. See [GitHub's custom-domain instructions](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site).

## Verify after deployment

```sh
dig +short outpost-desktop.org A
dig +short www.outpost-desktop.org CNAME
curl -I https://outpost-desktop.org/
curl -I https://www.outpost-desktop.org/
```

Expect the configured DNS values, a successful homepage response, and a redirect from `www` to the primary domain. Check a topic page and an unknown URL to confirm navigation and the custom 404 page.
