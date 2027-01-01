#!/usr/bin/env python3
"""Snapshot the published development RPMs and render no-JS release summaries."""
import gzip
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
from datetime import datetime, timezone
from urllib.request import urlopen
from urllib.parse import urljoin
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://gmkurtzer.github.io/outpost/repo/rocky/10/'
NS = {'r': 'http://linux.duke.edu/metadata/repo', 'p': 'http://linux.duke.edu/metadata/common'}

def iso(timestamp):
    return datetime.fromtimestamp(int(timestamp), timezone.utc).isoformat().replace('+00:00', 'Z')

def fetch(url):
    with urlopen(url, timeout=30) as response:
        return response.read()

def package(arch):
    base = BASE + arch + '/'
    index = ET.fromstring(fetch(base + 'repodata/repomd.xml'))
    primary = index.find("r:data[@type='primary']", NS)
    href = primary.find('r:location', NS).attrib['href']
    url = urljoin(base, href)
    if not url.startswith(base + 'repodata/'):
        raise ValueError('Unexpected metadata location')
    raw = fetch(url)
    checksum = primary.find('r:checksum', NS)
    if hashlib.new(checksum.attrib['type'], raw).hexdigest() != checksum.text:
        raise ValueError('Metadata checksum mismatch')
    if href.endswith('.zst'):
        raw = subprocess.run(['zstd', '-dc'], input=raw, stdout=subprocess.PIPE, check=True).stdout
    elif href.endswith('.gz'):
        raw = gzip.decompress(raw)
    matches = [p for p in ET.fromstring(raw).findall('p:package', NS)
               if p.findtext('p:name', namespaces=NS) == 'outpost'
               and p.findtext('p:arch', namespaces=NS) == arch]
    if not matches:
        raise ValueError('No Outpost package for ' + arch)
    # This is the most recently built published package, not a stable-release tag.
    p = max(matches, key=lambda p: (int(p.find('p:time', NS).attrib['build']), int(p.find('p:time', NS).attrib['file'])))
    v = p.find('p:version', NS).attrib
    version = (v['epoch'] + ':' if v.get('epoch', '0') != '0' else '') + v['ver'] + '-' + v['rel']
    download = urljoin(base, p.find('p:location', NS).attrib['href'])
    if not download.startswith(base) or not download.endswith('.rpm'):
        raise ValueError('Unexpected RPM location')
    return {'architecture': arch, 'version': version, 'downloadUrl': download,
            'builtAt': iso(p.find('p:time', NS).attrib['build']),
            'repositoryUpdatedAt': iso(primary.findtext('r:timestamp', namespaces=NS)),
            'source': base + 'repodata/repomd.xml'}

def render(data):
    rows = []
    for item in data['packages']:
        arch = 'ARM64 (aarch64)' if item['architecture'] == 'aarch64' else 'Intel / AMD (x86_64)'
        date = item['repositoryUpdatedAt']
        readable = date.replace('T', ' ').replace('Z', ' UTC')
        rows.append(f'<li><span>{arch}</span><strong>{html.escape(item["version"])}</strong><span>Repository updated <time data-relative-time datetime="{date}" title="{readable}">{readable}</time></span></li>')
    checked = data['checkedAt']
    return '<aside class="published-builds" aria-label="Latest published development builds"><p class="eyebrow">Latest development builds</p><ul>' + ''.join(rows) + '</ul><p class="build-source">Unsigned development channel · <a href="https://gmkurtzer.github.io/outpost/repo/outpost.repo">RPM repository</a><br>Last checked <time data-relative-time datetime="' + checked + '">' + checked.replace('T', ' ').replace('Z', ' UTC') + '</time>. Checked hourly; repository time is not a release announcement date.</p></aside>'

def render_downloads(data):
    links = []
    for item in data['packages']:
        label = 'ARM64 (aarch64)' if item['architecture'] == 'aarch64' else 'x86_64 (Intel / AMD)'
        links.append('<a class="button" href="' + html.escape(item['downloadUrl'], quote=True) + '">Download ' + label + ' RPM <span aria-hidden="true">↓</span></a>')
    return '<div class="rpm-downloads"><p class="eyebrow">Direct RPM downloads</p><div class="actions">' + ''.join(links) + '</div><p class="step-note">Rocky Linux 10 · Unsigned development builds. Use the repository instructions below for updates through DNF.</p></div>'

def main():
    data = {'channel': 'development', 'checkedAt': datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z'),
            'packages': [package(a) for a in ('x86_64', 'aarch64')]}
    block = '<!-- published-builds:start -->' + render(data) + '<!-- published-builds:end -->'
    pages = {}
    for name in ('index.html', 'install.html'):
        path = ROOT / 'site' / name
        content, count = re.subn(r'<!-- published-builds:start -->.*?<!-- published-builds:end -->', lambda _: block, path.read_text(), flags=re.S)
        if count != 1:
            raise ValueError('Expected one build summary in ' + name)
        if name == 'install.html':
            content, count = re.subn(r'<!-- rpm-downloads:start -->.*?<!-- rpm-downloads:end -->', lambda _: '<!-- rpm-downloads:start -->' + render_downloads(data) + '<!-- rpm-downloads:end -->', content, flags=re.S)
            if count != 1:
                raise ValueError('Expected one RPM download section')
        pages[path] = content
    (ROOT/'site/data/release.json').write_text(json.dumps(data, indent=2)+'\n')
    for path, content in pages.items():
        path.write_text(content)
    print(json.dumps(data, indent=2))

if __name__ == '__main__':
    main()
