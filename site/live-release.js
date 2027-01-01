// DNF metadata is the source of truth; the generated HTML is a no-network fallback.
(() => {
  const root = document.querySelector('[data-live-builds]');
  if (!root) return;
  const base = 'https://gmkurtzer.github.io/outpost/repo/rocky/10/';
  const repoNS = 'http://linux.duke.edu/metadata/repo';
  const pkgNS = 'http://linux.duke.edu/metadata/common';
  const child = (node, ns, name) => node.getElementsByTagNameNS(ns, name)[0];
  const xml = text => {
    const doc = new DOMParser().parseFromString(text, 'application/xml');
    if (doc.querySelector('parsererror')) throw new Error('Invalid repository XML');
    return doc;
  };
  const iso = value => {
    if (!/^\d+$/.test(value)) throw new Error('Invalid repository timestamp');
    return new Date(Number(value) * 1000).toISOString();
  };
  async function fetchBytes(url) {
    const response = await fetch(url, {cache:'no-cache', credentials:'omit', signal:AbortSignal.timeout(15000)});
    if (!response.ok) throw new Error(`Repository HTTP ${response.status}`);
    return new Uint8Array(await response.arrayBuffer());
  }
  async function readPackage(architecture) {
    const prefix = base + architecture + '/';
    const index = xml(new TextDecoder().decode(await fetchBytes(prefix + 'repodata/repomd.xml')));
    const primary = [...index.getElementsByTagNameNS(repoNS, 'data')].find(n => n.getAttribute('type') === 'primary');
    if (!primary) throw new Error('Missing primary metadata');
    const location = new URL(child(primary, repoNS, 'location').getAttribute('href'), prefix).href;
    if (!location.startsWith(prefix + 'repodata/')) throw new Error('Unexpected metadata location');
    const raw = await fetchBytes(location);
    const checksum = child(primary, repoNS, 'checksum');
    const algorithms = {sha256:'SHA-256', sha512:'SHA-512'};
    const algorithm = algorithms[checksum.getAttribute('type')];
    if (!algorithm) throw new Error('Unsupported metadata checksum');
    const digest = [...new Uint8Array(await crypto.subtle.digest(algorithm, raw))].map(b => b.toString(16).padStart(2,'0')).join('');
    if (digest !== checksum.textContent.trim()) throw new Error('Metadata checksum mismatch');
    let decoded = raw;
    if (location.endsWith('.zst')) decoded = fzstd.decompress(raw);
    else if (location.endsWith('.gz')) decoded = new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    const metadata = xml(new TextDecoder().decode(decoded));
    const packages = [...metadata.getElementsByTagNameNS(pkgNS, 'package')].filter(p => child(p,pkgNS,'name').textContent === 'outpost' && child(p,pkgNS,'arch').textContent === architecture);
    packages.sort((a,b) => Number(child(b,pkgNS,'time').getAttribute('build')) - Number(child(a,pkgNS,'time').getAttribute('build')) || Number(child(b,pkgNS,'time').getAttribute('file')) - Number(child(a,pkgNS,'time').getAttribute('file')));
    const p = packages[0];
    if (!p) throw new Error('Missing Outpost package');
    const v = child(p,pkgNS,'version');
    const version = (v.getAttribute('epoch') && v.getAttribute('epoch') !== '0' ? v.getAttribute('epoch') + ':' : '') + v.getAttribute('ver') + '-' + v.getAttribute('rel');
    const downloadUrl = new URL(child(p,pkgNS,'location').getAttribute('href'), prefix).href;
    if (!downloadUrl.startsWith(prefix) || !downloadUrl.endsWith('.rpm')) throw new Error('Unexpected RPM location');
    return {architecture, version, downloadUrl, repositoryUpdatedAt:iso(child(primary,repoNS,'timestamp').textContent.trim())};
  }
  function element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function timestamp(date) {
    const time = element('time', '', date);
    time.dateTime = date;
    time.dataset.relativeTime = '';
    return time;
  }
  function render(packages) {
    const fragment = document.createDocumentFragment();
    if (root.dataset.liveBuilds === 'install') {
      const groups = new Map();
      for (const p of packages) groups.set(p.version, [...(groups.get(p.version) || []), p]);
      for (const [version, group] of groups) {
        const card = element('div','current-build');
        const heading = element('div','build-heading');
        heading.append(element('h3','',groups.size === 1 ? 'Current build' : group.map(p=>p.architecture).join(' / ') + ' build'),element('span','development-badge','Development'));
        const updated = element('p','build-updated','Updated ');
        updated.append(timestamp(group.map(p=>p.repositoryUpdatedAt).sort().at(-1)));
        card.append(heading,element('p','build-version',version.split('-')[0]),element('code','build-identifier',version),updated);
        fragment.append(card);
      }
    } else {
      const aside = element('aside','published-builds');
      aside.setAttribute('aria-label','Latest published development builds');
      const list = element('ul');
      for (const p of packages) {
        const item = element('li');
        const updated = element('span','','Repository updated ');
        updated.append(timestamp(p.repositoryUpdatedAt));
        item.append(element('span','',p.architecture === 'aarch64' ? 'ARM64 (aarch64)' : 'Intel / AMD (x86_64)'),element('strong','',p.version),updated);
        list.append(item);
      }
      const source = element('p','build-source','Unsigned development channel · ');
      const link = element('a','','RPM repository'); link.href = 'https://gmkurtzer.github.io/outpost/repo/outpost.repo'; source.append(link);
      aside.append(element('p','eyebrow','Latest development builds'),list,source);
      fragment.append(aside);
    }
    root.replaceChildren(fragment);
    for (const p of packages) {
      const link = document.querySelector(`[data-rpm-arch="${p.architecture}"]`);
      if (link) link.href = p.downloadUrl;
    }
    updateReleaseTimes();
  }
  let pending = false;
  async function refresh() {
    if (pending || document.hidden) return;
    pending = true;
    try {
      const packages = await Promise.all(['x86_64','aarch64'].map(readPackage));
      render(packages);
      root.dataset.releaseStatus = 'live';
      document.querySelector('.release-fetch-note')?.remove();
    } catch (error) {
      root.dataset.releaseStatus = 'fallback';
      if (!document.querySelector('.release-fetch-note')) root.append(element('p','release-fetch-note','Live build information is unavailable. Showing the last available snapshot.'));
      console.warn('Outpost metadata refresh failed:', error);
    } finally { pending = false; }
  }
  refresh();
  setInterval(refresh, 5 * 60 * 1000);
  document.addEventListener('visibilitychange', refresh);
})();
