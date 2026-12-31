#!/usr/bin/env python3
"""Check deployable HTML, local links, image metadata, and CSS assets."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re
import struct
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / 'site'
errors = []


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path, self.ids, self.links, self.stack = path, set(), [], []
        self.headings = 0
        self.mains = 0
        self.has_title = False
        self.metadata = {}
        self.canonical = []
        self.feed(path.read_text())
        self.close()
        if self.stack:
            errors.append(f'{path.name}: unclosed elements {self.stack}')
        if self.headings != 1 or self.mains != 1 or not self.has_title:
            errors.append(f'{path.name}: expected one h1, one main, and a title')

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == 'meta':
            key = attrs.get('name') or attrs.get('property')
            if key:
                if key in self.metadata: errors.append(f'{self.path.name}: duplicate metadata {key}')
                self.metadata[key] = attrs.get('content', '')
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonical.append(attrs.get('href', ''))
        if tag not in {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}:
            self.stack.append(tag)
        if tag == 'h1': self.headings += 1
        if tag == 'main': self.mains += 1
        if tag == 'title': self.has_title = True
        if tag == 'html' and attrs.get('lang') != 'en': errors.append(f'{self.path.name}: missing language')
        if 'id' in attrs:
            if attrs['id'] in self.ids: errors.append(f'{self.path.name}: duplicate id {attrs["id"]}')
            self.ids.add(attrs['id'])
        for key in ('src', 'href'):
            if key in attrs: self.links.append(attrs[key])
        if tag == 'img':
            for candidate in attrs.get('srcset', '').split(','):
                if candidate.strip(): self.links.append(candidate.strip().split()[0])
            if not attrs.get('alt'): errors.append(f'{self.path.name}: image needs descriptive alt')
            target = ROOT / attrs.get('src', '')
            if target.suffix == '.png' and target.is_file():
                width, height = struct.unpack('>II', target.read_bytes()[16:24])
                if (attrs.get('width'), attrs.get('height')) != (str(width), str(height)):
                    errors.append(f'{self.path.name}: incorrect dimensions for {target.name}: {width}x{height}')

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            errors.append(f'{self.path.name}: incorrectly nested closing {tag}')
        else:
            self.stack.pop()


pages = {path.resolve(): Page(path) for path in ROOT.rglob('*.html')}
for path, page in pages.items():
    if path.name == '404.html':
        if page.metadata.get('robots') != 'noindex': errors.append('404 page must be excluded from search indexing')
    else:
        relative = path.relative_to(ROOT).as_posix()
        canonical = 'https://outpost-desktop.org/' + ('' if relative == 'index.html' else relative)
        if page.canonical != [canonical]: errors.append(f'{path.name}: incorrect canonical URL')
        if page.metadata.get('og:url') != canonical: errors.append(f'{path.name}: incorrect Open Graph URL')
        for key in ('description', 'og:title', 'og:description', 'og:image:alt', 'twitter:title', 'twitter:description', 'twitter:image:alt'):
            if not page.metadata.get(key): errors.append(f'{path.name}: missing {key}')
        if page.metadata.get('og:site_name') != 'Outpost': errors.append(f'{path.name}: incorrect site name')
        if page.metadata.get('twitter:card') != 'summary_large_image': errors.append(f'{path.name}: incorrect social card type')
        image_url = urlsplit(page.metadata.get('og:image', ''))
        image_path = (ROOT / unquote(image_url.path).lstrip('/')).resolve()
        if image_url.scheme != 'https' or image_url.netloc != 'outpost-desktop.org' or not image_path.is_relative_to(ROOT) or not image_path.is_file():
            errors.append(f'{path.name}: social preview must reference a local asset on the canonical HTTPS domain')
        elif image_path.suffix == '.png':
            width, height = struct.unpack('>II', image_path.read_bytes()[16:24])
            if (page.metadata.get('og:image:width'), page.metadata.get('og:image:height')) != (str(width), str(height)):
                errors.append(f'{path.name}: incorrect social preview dimensions')
        if page.metadata.get('twitter:image') != page.metadata.get('og:image'):
            errors.append(f'{path.name}: inconsistent social preview images')
    for link in page.links:
        parts = urlsplit(link)
        if parts.scheme or parts.netloc: continue
        if not link or link == '#':
            errors.append(f'{path.name}: placeholder link')
            continue
        target = ((ROOT / unquote(parts.path).lstrip('/')) if parts.path.startswith('/') else (path.parent / unquote(parts.path))).resolve() if parts.path else path
        if target.is_dir(): target /= 'index.html'
        if not target.is_relative_to(ROOT): errors.append(f'{path.name}: link escapes site: {link}')
        elif not target.is_file(): errors.append(f'{path.name}: missing local target {link}')
        elif parts.fragment and target in pages and unquote(parts.fragment) not in pages[target].ids:
            errors.append(f'{path.name}: missing anchor {link}')
for css in ROOT.rglob('*.css'):
    for asset in re.findall(r'url\([\'\"]?([^\)\'\"]+)', css.read_text()):
        if not urlsplit(asset).scheme and not (css.parent / asset).is_file(): errors.append(f'{css.name}: missing {asset}')
sitemap = ET.parse(ROOT / 'sitemap.xml')
sitemap_pages = set()
for location in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc'):
    url = urlsplit(location.text or '')
    if url.scheme != 'https' or url.netloc != 'outpost-desktop.org':
        errors.append(f'Unexpected sitemap URL: {location.text}')
    target = (ROOT / url.path.lstrip('/')).resolve()
    if target.is_dir(): target /= 'index.html'
    if target not in pages: errors.append(f'Sitemap target is not a page: {location.text}')
    if target in sitemap_pages: errors.append(f'Duplicate sitemap URL: {location.text}')
    sitemap_pages.add(target)
for path in pages:
    if path.name != '404.html' and path not in sitemap_pages:
        errors.append(f'{path.name}: missing from sitemap')
if (ROOT / 'CNAME').read_text().strip() != 'outpost-desktop.org': errors.append('Unexpected custom domain')
if not (ROOT / '.nojekyll').is_file(): errors.append('Missing .nojekyll marker')
if 'Sitemap: https://outpost-desktop.org/sitemap.xml' not in (ROOT / 'robots.txt').read_text():
    errors.append('robots.txt must reference the canonical sitemap')
if errors:
    print('\n'.join(errors), file=sys.stderr)
    sys.exit(1)
print(f'PASS: {len(pages)} pages; links, HTML, assets, canonical/social metadata, sitemap, robots, and domain.')
