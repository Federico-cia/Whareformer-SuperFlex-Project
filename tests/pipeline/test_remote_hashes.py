"""Regressione del primo job finale: rclone usa la chiave minuscola md5."""
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from pipeline import config
from pipeline.provenance import block_source
from pipeline.sections.nuvole import input_signature


class RemoteHashes(unittest.TestCase):
    def test_cloud_blocks_accept_both_key_spellings_and_reject_missing_hash(self):
        for key in ('md5', 'MD5'):
            row = dict(Name='0000.tar', Size=12, Hashes={key: 'ABCDEF'})
            with self.subTest(key=key), patch('pipeline.provenance.subprocess.run',
                    return_value=SimpleNamespace(stdout=json.dumps([row]))):
                self.assertEqual(block_source('drive:blocks'), {'0000': dict(size=12, md5='abcdef')})
        with patch('pipeline.provenance.subprocess.run', return_value=SimpleNamespace(
                stdout=json.dumps([dict(Name='0000.tar', Size=12, Hashes=None)]))):
            with self.assertRaises(SystemExit):
                block_source('drive:blocks')

    def test_depth_archives_use_the_same_hash_contract(self):
        cfg = config.load(overrides=['run.nome=test', 'video.id=P01_01', 'video.frame_finale=100'])
        with tempfile.TemporaryDirectory() as tmp:
            cfg['produzione'].update(task=tmp, drive_base='drive:depth')
            for hashes in ({'md5': 'abcdef'}, {'MD5': 'abcdef'}, None):
                row = dict(Name='0000.tar', Size=12, Hashes=hashes)
                with self.subTest(hashes=hashes), patch('pipeline.sections.nuvole.subprocess.run',
                        return_value=SimpleNamespace(stdout=json.dumps([row]))):
                    if hashes is None:
                        with self.assertRaises(SystemExit):
                            input_signature(cfg, Path(tmp))
                    else:
                        self.assertEqual(input_signature(cfg, Path(tmp))['drive']['0000.tar']['md5'], 'abcdef')
