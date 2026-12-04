"""Integrity failures must be explicit, including same-size corruption."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import verify_external_data as module


class ExternalDataTests(unittest.TestCase):
    def test_parameter_rounding_does_not_relax_metric_comparison(self):
        from tools.reevaluate_results import comparison
        self.assertTrue(comparison('fit.b', -.6195134104970228, -.6195130291416245)['passed'])
        self.assertFalse(comparison('idf1', -.6195134104970228, -.6195130291416245)['passed'])
        self.assertFalse(comparison('fit.b', -.61952, -.6195130291416245)['passed'])

    def test_hash_corruption_missing_and_exact_subset(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'item.jsonl'
            source.write_bytes(b'original')
            manifest = root / 'manifest.json'
            manifest.write_text(json.dumps({'collections': {'runs': {'files': [
                {'path': 'item.jsonl', 'bytes': 8, 'sha256': hashlib.sha256(b'original').hexdigest()}
            ]}}}), encoding='utf-8')
            with patch.object(module, 'MANIFEST', manifest):
                self.assertEqual(module.verify(root, 'runs')['errors'], [])
                source.write_bytes(b'modified')
                self.assertIn('SHA-256 mismatch', module.verify(root, 'runs')['errors'][0])
                source.unlink()
                self.assertIn('Missing', module.verify(root, 'runs')['errors'][0])
                with self.assertRaisesRegex(ValueError, 'absent from manifest'):
                    module.verify(root, 'runs', ['unknown'])


if __name__ == '__main__':
    unittest.main()
