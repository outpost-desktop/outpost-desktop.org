import gzip
import hashlib
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('release', Path(__file__).resolve().parents[1]/'scripts/update-release.py')
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)

class ReleaseTests(unittest.TestCase):
    def metadata(self, checksum_ok=True, arch='x86_64'):
        packages = ''.join(f'<package><name>outpost</name><arch>{arch}</arch><version epoch="0" ver="0.1.0" rel="{n}"/><time build="{n}" file="{n}"/><location href="Packages/outpost-{n}.{arch}.rpm"/></package>' for n in (10, 20))
        raw = gzip.compress(('<metadata xmlns="http://linux.duke.edu/metadata/common">'+packages+'</metadata>').encode())
        digest = hashlib.sha256(raw).hexdigest() if checksum_ok else 'bad'
        index = f'<repomd xmlns="http://linux.duke.edu/metadata/repo"><data type="primary"><checksum type="sha256">{digest}</checksum><location href="repodata/primary.xml.gz"/><timestamp>30</timestamp></data></repomd>'.encode()
        return [index, raw]

    def test_latest_build_and_repository_time_are_distinct(self):
        with patch.object(release, 'fetch', side_effect=self.metadata()):
            p = release.package('x86_64')
        self.assertEqual(p['version'], '0.1.0-20')
        self.assertEqual(p['downloadUrl'], release.BASE + 'x86_64/Packages/outpost-20.x86_64.rpm')
        self.assertEqual(p['builtAt'], '1970-01-01T00:00:20Z')
        self.assertEqual(p['repositoryUpdatedAt'], '1970-01-01T00:00:30Z')

    def test_bad_checksum_is_rejected(self):
        with patch.object(release, 'fetch', side_effect=self.metadata(False)):
            with self.assertRaisesRegex(ValueError, 'checksum'):
                release.package('x86_64')

    def test_missing_architecture_does_not_mislabel_a_package(self):
        with patch.object(release, 'fetch', side_effect=self.metadata(arch='aarch64')):
            with self.assertRaisesRegex(ValueError, 'No Outpost'):
                release.package('x86_64')
