"""Sorgenti delle nuvole DA allineate alla scena e dei campioni per il D2.

- FolderClouds: cartelle con per_observation.jsonl + world_clouds_aligned_fullres.npz (v2, build_aligned_blocks,
  produzione_nuvole); con chiavi ripetute vince la prima cartella. Campioni: calcolati dalla nuvola.
- BlockStream: blocchi prodotti da produzione_nuvole.py (NNNN.tar o cartelle NNNN/), su Drive (rclone) o in
  una cartella locale. I blocchi sono in ordine di frame e contigui: vengono caricati uno alla volta quando il
  frame corrente li raggiunge e scartati quando è passato oltre (niente su disco oltre al blocco corrente).
  Campioni: letti da campioni.npz (stesso calcolo, ricalcolo del D2 esatto).
Interfaccia comune: advance(frame), rows (chiave -> riga), points(chiave), feature(chiave), hashes.
"""
import io
import json
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

import numpy as np

from .util import resolve, hash_file, use_prototype


def feature_from_sample(sample):
    """Stesso descrittore di point_memory_pipeline.shape_feature, partendo dal campione FPS normalizzato."""
    use_prototype()
    from shape_tools.metrics import descriptors
    sample = np.asarray(sample, float)
    return (sample, *descriptors(sample))


class FolderClouds:
    def __init__(self, folders):
        self.rows, self._where, self._npz, self._open, self.hashes = {}, {}, {}, {}, {}
        for i, folder in enumerate(map(Path, folders)):
            obs = folder / 'per_observation.jsonl'
            if not obs.exists():
                raise SystemExit(f'STOP: {obs} non trovato')
            self.hashes[str(folder)] = hash_file(obs)
            for line in obs.read_text().splitlines():
                r = json.loads(line)
                if r.get('status') == 'ok' and r['key'] not in self.rows:
                    self.rows[r['key']], self._where[r['key']] = r, i
            self._npz[i] = folder / 'world_clouds_aligned_fullres.npz'

    def advance(self, frame):
        pass

    def points(self, key):
        i = self._where[key]
        if i not in self._open:
            self._open[i] = np.load(self._npz[i], allow_pickle=False)
        return self._open[i][key.replace('/', '__')].astype(float)

    def feature(self, key):
        from point_memory_pipeline import shape_feature
        return shape_feature(self.points(key))


    def close(self):
        pass


class EmptyClouds(FolderClouds):
    """Nessuna nuvola: Whareformer da solo (sezione whareformer)."""
    def __init__(self):
        self.rows, self.hashes = {}, {}


class BlockStream:
    def __init__(self, source, rclone=None, first_block=0):
        self.source, self.rclone = str(source), rclone
        self.remote = ':' in self.source and not Path(self.source).exists()
        self.blocks = self._list()
        self.next, self.loaded, self.rows, self.hashes = 0, {}, {}, {}
        self.blocks = [b for b in self.blocks if int(b) >= first_block]
        self.max_frame = -1
        self.tmp = Path(tempfile.mkdtemp(prefix='blocchi_'))

    def _list(self):
        if self.remote:
            out = subprocess.run([str(self.rclone), 'lsf', self.source, '--include', '*.tar'], capture_output=True,
                                 text=True, check=True).stdout.split()
            names = [n[:-4] for n in out]
        else:
            p = Path(self.source)
            names = [q.stem for q in p.glob('*.tar')] + [q.name for q in p.iterdir() if q.is_dir() and q.name.isdigit()]
        return sorted({n for n in names if n.isdigit()})

    def _load(self, B):
        folder = self.tmp / B
        local = Path(self.source) / B
        if not self.remote and local.is_dir():
            folder = local
        else:
            if self.remote:
                proc = subprocess.Popen([str(self.rclone), 'cat', f'{self.source}/{B}.tar', '--retries', '3'],
                                        stdout=subprocess.PIPE)
                stream = proc.stdout
            else:
                proc, stream = None, open(Path(self.source) / f'{B}.tar', 'rb')
            with tarfile.open(fileobj=stream, mode='r|') as tar:
                tar.extractall(self.tmp, filter='data') if hasattr(tarfile, 'data_filter') else tar.extractall(self.tmp)
            stream.close()
            if proc is not None and proc.wait() != 0:
                raise SystemExit(f'STOP: blocco {B} non scaricato da {self.source}')
        rows = [json.loads(l) for l in (folder / 'per_observation.jsonl').read_text().splitlines()]
        ok = {r['key']: r for r in rows if r.get('status') == 'ok'}
        frames = [r['frame'] for r in rows if 'frame' in r]
        self.loaded[B] = dict(folder=folder, keys=set(ok), max_frame=max(frames) if frames else -1,
                              clouds=np.load(folder / 'world_clouds_aligned_fullres.npz', allow_pickle=False),
                              samples=np.load(folder / 'campioni.npz', allow_pickle=False), temporary=folder != local)
        self.rows.update(ok)
        self.hashes[B] = hash_file(folder / 'per_observation.jsonl')
        self.max_frame = max(self.max_frame, self.loaded[B]['max_frame'])

    def advance(self, frame):
        """Carica i blocchi fino a coprire il frame; scarta quelli interamente passati."""
        while self.max_frame <= frame and self.next < len(self.blocks):   # <=: un frame può stare in due blocchi
            self._load(self.blocks[self.next]); self.next += 1
        for B in [b for b, e in self.loaded.items() if e['max_frame'] < frame]:
            e = self.loaded.pop(B)
            for k in e['keys']:
                self.rows.pop(k, None)
            if e['temporary']:
                shutil.rmtree(e['folder'], ignore_errors=True)

    def close(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _entry(self, key):
        for e in self.loaded.values():
            if key in e['keys']:
                return e
        raise KeyError(key)

    def points(self, key):
        return self._entry(key)['clouds'][key.replace('/', '__')].astype(float)

    def feature(self, key):
        return feature_from_sample(self._entry(key)['samples'][key.replace('/', '__') + '__campione'])


def open_clouds(cfg, run_dir=None):
    i = cfg['ingressi']
    if not i.get('nuvole_blocchi') and not i['nuvole_allineate'] and run_dir is not None:
        from .util import section_dir
        local = section_dir(cfg, run_dir, 'nuvole') / 'blocchi'      # prodotti dalla sezione «nuvole» di questa run
        if local.is_dir():
            return BlockStream(local)
    if i.get('nuvole_blocchi'):
        return BlockStream(i['nuvole_blocchi'] if ':' in str(i['nuvole_blocchi']) and not resolve(i['nuvole_blocchi']).exists()
                           else resolve(i['nuvole_blocchi']),
                           rclone=resolve(i['rclone']) if any(c in str(i.get('rclone')) for c in '/$~') else i.get('rclone'))
    folders = [resolve(p) for p in i['nuvole_allineate']]
    if not folders:
        raise SystemExit('STOP: nessuna sorgente di nuvole (ingressi.nuvole_blocchi o ingressi.nuvole_allineate)')
    return FolderClouds(folders)
