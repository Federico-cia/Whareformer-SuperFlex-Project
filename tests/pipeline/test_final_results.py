"""Le tabelle devono conservare fonti e protocollo dei confronti finali."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from tools.reproduce_results import FINAL, build_tables, verify_sources


class FinalResults(unittest.TestCase):
    def test_tables_match_original_summaries(self):
        for name, text in build_tables().items():
            self.assertEqual((FINAL / 'tables' / name).read_bytes(), text.encode('utf-8'))

    def test_altered_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'final'
            shutil.copytree(FINAL, target)
            manifest = json.loads((target / 'manifest.json').read_text(encoding='utf-8'))
            path = target / manifest['files'][0]['path']
            path.write_bytes(path.read_bytes() + b' ')
            with self.assertRaisesRegex(ValueError, 'Checksum'):
                verify_sources(target)
