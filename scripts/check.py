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
        self.feed(path.read_text())
        self.close()
        if self.stack:
            errors.append(f'{path.name}: unclosed elements {self.stack}')
        if self.headings != 1 or self.mains != 1 or not self.has_title:
            errors.append(f'{path.name}: expected one h1, one main, and a title')

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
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
if errors:
    print('\n'.join(errors), file=sys.stderr)
    sys.exit(1)
print(f'PASS: {len(pages)} pages; local links, anchors, nesting, image metadata, CSS assets, sitemap, and domain.')
