"""Test della pipeline che non richiedono Whareformer né dati: configurazione, regole delle sezioni, valutazione.

Uso: python -m unittest discover -s pipeline/tests -t .
"""
import json
import tempfile
import unittest
import numpy as np
from pathlib import Path
from types import SimpleNamespace

from pipeline import config as C
from pipeline import run as R
from pipeline.sections.valutazione import identity_evidence


def base(**extra):
    cfg = C.load(overrides=['run.nome=t', 'video.id=P01_01', 'video.frame_finale=100'])
    for k, v in extra.items():
        cfg = C.merge(cfg, C.parse_override(f'{k}={v}'))
    return C.validate(cfg)


class Configurazione(unittest.TestCase):
    def test_predefiniti_e_interruttori(self):
        cfg = base(**{'sezioni.tavole': 'on', 'sezioni.valutazione': 'off'})
        self.assertTrue(cfg['sezioni']['tavole']); self.assertFalse(cfg['sezioni']['valutazione'])
        self.assertTrue(cfg['sezioni']['whareformer']); self.assertTrue(cfg['sezioni']['memoria'])
        self.assertFalse(cfg['sezioni']['tracking'])
        self.assertEqual((cfg['memoria']['uscita'], cfg['memoria']['accettazione']), ('banco_viste', 'leggera'))
        with self.assertRaises(ValueError):          # la forma fusa richiede la memoria a punti completa
            base(**{'memoria.uscita': 'memoria'})

    def test_chiave_sconosciuta(self):
        with self.assertRaises(ValueError):
            base(**{'sezioni.inesistente': 'on'})

    def test_variante_e_parametri(self):
        cfg = base(**{'memoria.variante': 'tau_0.95_frame_oggetto_y60'})
        self.assertEqual(C.memory_parameters(cfg), dict(tau=0.95, clock='object_frames', decay_rate=1 / 60,
                                                        confirm_after=180.0))
        cfg = base(**{'memoria.variante': 'tau_0.95', 'memoria.parametri': '{mu: 5}'})
        self.assertEqual(C.memory_parameters(cfg), dict(tau=0.95, mu=5))
        with self.assertRaises(ValueError):
            base(**{'memoria.variante': 'pippo'})
        with self.assertRaises(ValueError):
            base(**{'memoria.uscita': 'pippo'})

    def test_diagnostica_senza_peso(self):
        with self.assertRaises(ValueError):
            base(**{'tracking.peso': '1.0'})
        base(**{'tracking.modalita': 'attiva', 'tracking.peso': '1.0'})

    def test_un_solo_limite_temporale(self):
        with self.assertRaises(ValueError):
            base(**{'video.orizzonte_valutazione': '99135'})

    def test_le_varianti_coincidono_col_replay(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'integration_prototype'))
        try:
            import replay_memory_variants as RV
        except Exception:
            self.skipTest('integration_prototype non disponibile')
        for name, (params, _) in RV.VARIANTS.items():
            if name in C.MEMORY_PRESETS:
                self.assertEqual(C.MEMORY_PRESETS[name], params, name)


class RegoleSezioni(unittest.TestCase):
    def make(self, d, cfg, product='x.txt', text='a'):
        mod = SimpleNamespace(config_part=lambda c: dict(memoria=c['memoria']), code_hashes=lambda: {}, RICHIEDE=())
        (d / 'tracking').mkdir(parents=True)
        (d / 'tracking' / product).write_text(text)
        rec = dict(schema=2, codice=R.code_signature(mod), versioni=R.versions(),
                   configurazione_sha256=C.digest(mod.config_part(cfg)),
                   prodotti={product: R.hash_file(d / 'tracking' / product)})
        (d / 'tracking' / 'FATTO.json').write_text(json.dumps(rec))
        return mod

    def test_prodotti_verificati(self):
        cfg = base()
        with tempfile.TemporaryDirectory() as t:
            d = Path(t); mod = self.make(d, cfg)
            R.verify_done(d, 'tracking', cfg, mod)
            (d / 'tracking' / 'x.txt').write_text('modificato')
            with self.assertRaises(SystemExit):
                R.verify_done(d, 'tracking', cfg, mod)

    def test_configurazione_cambiata(self):
        cfg = base()
        with tempfile.TemporaryDirectory() as t:
            d = Path(t); mod = self.make(d, cfg)
            with self.assertRaises(SystemExit):
                R.verify_done(d, 'tracking', base(**{'memoria.variante': 'tau_0.95'}), mod)

    def test_sezione_mancante(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(SystemExit):
                R.verify_done(Path(t), 'tracking', base(), SimpleNamespace(config_part=lambda c: {}))


class Valutazione(unittest.TestCase):
    def test_ri_identificazione_e_rango(self):
        # track 'a' = coltello, 'b' = tagliere. Il coltello torna dopo 5 s: ri-identificazione.
        rows = [
            dict(frame_index=0, timestamp=0.0, keys=['k0', 'k1'], names=['knife', 'board'], has_geometry=[True, True],
                 track_ids=[], distances=[[], []], assignments={'k0': 'a', 'k1': 'b'}),
            dict(frame_index=60, timestamp=1.0, keys=['k2'], names=['board'], has_geometry=[True],
                 track_ids=['a', 'b'], distances=[[0.5, 0.1]], assignments={'k2': 'b'}),
            dict(frame_index=360, timestamp=6.0, keys=['k3'], names=['knife'], has_geometry=[True],
                 track_ids=['a', 'b'], distances=[[0.4, 0.2]], assignments={'k3': 'a'}),
        ]
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / 'e.jsonl'
            p.write_text(''.join(json.dumps(r) + '\n' for r in rows))
            e = identity_evidence(p, {'knife': 'a', 'board': 'b'}, 2.0, n_boot=50, seed=0)
        self.assertEqual(e['tutte']['detection'], 2)
        self.assertEqual(e['tutte']['top1'], 0.5)                 # tagliere giusto, coltello sbagliato
        self.assertEqual(e['ri_identificazione']['detection'], 1)  # solo il coltello (assente 6 s)
        self.assertEqual(e['ri_identificazione']['top1'], 0.0)


    def test_doppione_di_track_non_e_ri_identificazione(self):
        # il coltello resta visibile su un doppione (track c): la track abbinata a e' assente, l'oggetto no
        rows = [
            dict(frame_index=0, timestamp=0.0, keys=['k0', 'k1'], names=['knife', 'board'], has_geometry=[True, True],
                 track_ids=[], distances=[[], []], assignments={'k0': 'a', 'k1': 'b'}),
            dict(frame_index=60, timestamp=1.0, keys=['k2'], names=['knife'], has_geometry=[True],
                 track_ids=['a', 'b'], distances=[[0.1, 0.5]], assignments={'k2': 'a'}),
            dict(frame_index=240, timestamp=4.0, keys=['k3'], names=['knife'], has_geometry=[True],
                 track_ids=['a', 'b'], distances=[[0.6, 0.5]], assignments={'k3': 'c'}),
            dict(frame_index=300, timestamp=5.0, keys=['k4'], names=['knife'], has_geometry=[True],
                 track_ids=['a', 'b'], distances=[[0.3, 0.5]], assignments={'k4': 'c'}),
        ]
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / 'e.jsonl'
            p.write_text(''.join(json.dumps(r) + '\n' for r in rows))
            e = identity_evidence(p, {'knife': 'a', 'board': 'b'}, 2.0, n_boot=50, seed=0)
        self.assertEqual(e['ri_identificazione']['detection'], 1)            # solo k3: coltello non visto da 3 s
        self.assertEqual(e['ri_identificazione_track_assente']['detection'], 2)  # k3 e k4 (k4: doppione)


class AccettazioneLeggera(unittest.TestCase):
    def test_stesse_decisioni_della_memoria_a_punti(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'integration_prototype'))
        try:
            from point_memory import PointMemoryConfig, PointObservation, PointShapeMemory
        except Exception:
            self.skipTest('integration_prototype non disponibile')
        from pipeline.memoria_leggera import LightMemory
        rng = np.random.default_rng(3)
        cfg = PointMemoryConfig()
        full, light = PointShapeMemory('v', 't', cfg), LightMemory('v', 't', cfg)
        clouds = [rng.normal(size=(400, 3)) * 0.05, rng.normal(size=(30, 3)), rng.normal(size=(500, 3)) * 0.05,
                  np.repeat(rng.normal(size=(2, 3)), 200, 0), rng.normal(size=(600, 3)) * 0.05]
        for i, (pts, valid) in enumerate(zip(clouds, [True, True, False, True, True])):
            o = PointObservation(f'k{i}', i + 1, float(i + 1), pts, valid)
            a, _ = full.update(o); b, _ = light.update(o)
            self.assertEqual(a, b, i)
        self.assertEqual(full.valid_updates, light.valid_updates)


if __name__ == '__main__':
    unittest.main()
