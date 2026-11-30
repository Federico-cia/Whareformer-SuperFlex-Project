"""Regressioni scientifiche della revisione: nessuna inferenza neurale richiesta."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

from pipeline import config as C, run as R
from pipeline.sections.correzione import esegui as calibrate
from pipeline.sections.valutazione import identity_evidence
from pipeline.util import use_prototype

use_prototype()
from tracking_evaluation import EvaluationPolicy, OriginalTrackingEvaluator
from point_memory_pipeline import PointMemoryLogitAdapter
from shape_adapter import FusionConfig


def config():
    return C.load(overrides=['run.nome=t', 'video.id=P01_01', 'video.frame_finale=600'])


def save_rows(path, rows):
    path.write_text(''.join(json.dumps(r) + '\n' for r in rows), encoding='utf-8')


class SplitAndMetrics(unittest.TestCase):
    def test_test_annotations_cannot_change_fit_targets_or_parameters(self):
        cfg = config(); cfg['valutazione']['frame_inizio_test'] = 300
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp); (d/'whareformer').mkdir(); (d/'memoria').mkdir()
            train = [dict(frame_index=i, evaluation_observations=[dict(obj_name='knife', track_id='a')]) for i in (0,60)]
            future = [dict(frame_index=i,evaluation_observations=[dict(obj_name='knife',track_id='b'),dict(obj_name='board',track_id='a')]) for i in (300,360,420)]
            export = [dict(frame_index=i, keys=[f'k{i}'], names=['knife'],track_ids=['a','b'],original_logits=[[0.,1.,0.]],distances=[[.1,.5]],assignments={f'k{i}':'a'}) for i in (60,120,300)]
            save_rows(d/'memoria/export_pm.jsonl', export)
            records=[]
            for label, data in [('before',train), ('after',train+future)]:
                save_rows(d/'whareformer/W0.jsonl',data); out=d/label;out.mkdir()
                calibrate(cfg,d,out)
                records.append(((out/'esempi_addestramento.jsonl').read_bytes(),json.loads((out/'parametri_bw.json').read_text())))
            self.assertEqual(*[r[0] for r in records]);self.assertEqual(*[r[1] for r in records])

    def evaluator(self):
        src = Path(os.environ.get('WHAREFORMER_SRC',Path(__file__).resolve().parents[2]/'Whareformer-repo/src'))
        if not src.is_dir():
            self.skipTest('Impostare WHAREFORMER_SRC al sorgente ufficiale per i test delle metriche')
        return OriginalTrackingEvaluator(src, EvaluationPolicy(60,1200,'full_video'))

    def test_pcl_test_preserves_history_and_excludes_development_targets(self):
        # Storia pre-test diversa dalla prima posizione di test: tagliarla darebbe un risultato diverso.
        rows={f'frame_{fr:010d}':dict(track_ids=[tid],track_obj_names=['board'],track_bboxes=[[0,0,10,10]],track_3d_locs=[xyz])
              for fr,tid,xyz in [(0,0,[0.,0.,1.]),(300,1,[2.,0.,1.]),(600,0,[0.,0.,1.]),(900,0,[0.,0.,1.]),(1200,0,[0.,0.,1.])]}
        ev=self.evaluator(); result=ev.score(rows,require_idf1=False,first_frame=600)
        self.assertEqual(result['frames'],3)
        self.assertEqual(result['policy']['scope'],'temporal_test')
        # 0, 5 e 10 s: i target prima di 600 o dopo 1200 sono esclusi.
        self.assertEqual(result['supported_timescales'],2)
        self.assertTrue(all(r['total']==0 for r in result['pcl_rows'][2:]))
        self.assertEqual(ev.pcl(rows),ev.pcl(rows,first_frame=0))

    def test_no_test_is_not_a_successful_score(self):
        rows={'frame_0000000000':dict(track_ids=[0],track_obj_names=['x'],track_bboxes=[[0,0,1,1]],track_3d_locs=[[0.,0.,1.]])}
        with self.assertRaises(ValueError):
            self.evaluator().score(rows,require_idf1=False,first_frame=600)

    def test_pcl_uses_the_last_state_from_before_test(self):
        rows={f'frame_{fr:010d}':dict(track_ids=[0],track_obj_names=[name],track_bboxes=[[0,0,1,1]],track_3d_locs=[[x,0.,1.]])
              for fr,name,x in [(0,'board',0.),(600,'knife',2.),(900,'board',2.),(1200,'board',2.)]}
        ev=self.evaluator()
        full=ev.pcl(rows,first_frame=600)['rows'][2]
        cut=ev.pcl({k:v for k,v in rows.items() if k!='frame_0000000000'},first_frame=600)['rows'][2]
        self.assertEqual((full['correct'],full['total']),(1,2))
        self.assertEqual((cut['correct'],cut['total']),(2,2))

    def test_real_idf1_scores_only_test_assignments(self):
        import importlib.util
        if importlib.util.find_spec('motmetrics') is None:
            self.skipTest('Richiede motmetrics')
        rows={f'frame_{fr:010d}':dict(track_ids=[tid],track_obj_names=['x'],track_bboxes=[[0,0,1,1]],track_3d_locs=[[0.,0.,1.]])
              for fr,tid in [(0,0),(300,1),(600,2),(900,2),(1200,2)]}
        ev=self.evaluator()
        self.assertLess(ev.score(rows)['idf1_percent'],100)
        self.assertEqual(ev.score(rows,first_frame=600)['idf1_percent'],100)


class RankingAndCorrection(unittest.TestCase):
    def evidence(self, distance, frame_min=None):
        rows=[dict(frame_index=0,timestamp=0.,keys=['k0'],names=['x'],has_geometry=[True],track_ids=[],distances=[[]],assignments={'k0':'a'}),
              dict(frame_index=360,timestamp=6.,keys=['k1'],names=['x'],has_geometry=[True],track_ids=['a','b'],distances=[distance],assignments={'k1':'a'})]
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'e.jsonl';save_rows(p,rows)
            return identity_evidence(p,{'x':'a'},n_boot=20,frame_min=frame_min)

    def test_ties_receive_fractional_credit(self):
        e=self.evidence([.1,.1])
        self.assertEqual(e['tutte']['top1'],.5)
        self.assertEqual(e['tutte']['auc'],.5)

    def test_no_fake_zero_confidence_interval(self):
        e=self.evidence([.1,.2],frame_min=360)
        self.assertEqual(e['ri_identificazione']['top1'],1.)
        self.assertEqual(e['ri_identificazione']['top1_ic95'],[None,None])
        self.assertEqual(e['ri_identificazione']['tratti_eleggibili'],1)

    def test_bias_only_changes_only_valid_existing_pairs(self):
        a=PointMemoryLogitAdapter('v',FusionConfig(weight=0.,bias=-2.))
        a._tracks={'a':dict(version='1',d2=np.array([.1]),frame=0)}
        result=a.score(1,['k'],{'k':(None,np.array([.2]))},['a','b'],np.array([[1.,3.,4.]]))
        np.testing.assert_array_equal(result['logits'],[[1.,1.,4.]])

    def test_figures_accept_undefined_ci_without_turning_it_into_zero(self):
        from pipeline.sections.figure import esegui
        cfg=config();cfg['valutazione']['frame_inizio_test']=360
        e=self.evidence([.1,.2],frame_min=360)
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);(d/'valutazione').mkdir();(d/'figure').mkdir()
            (d/'valutazione/valutazione.json').write_text(json.dumps(dict(memoria=cfg['memoria'],evidenza_identita_test=e)))
            produced=esegui(cfg,d,d/'figure')
            self.assertTrue(all((d/'figure'/f).is_file() for f in produced))
            out=json.loads((d/'figure/riepilogo_figure.json').read_text())
            self.assertEqual(out['dati']['banco di viste']['reid']['top1_ic95'],[None,None])


class Reuse(unittest.TestCase):
    def module(self, deps=()):
        return SimpleNamespace(config_part=lambda cfg:{},code_hashes=lambda:{},RICHIEDE=deps)

    def record(self, d, name, mod, cfg, deps=()):
        out=d/name;out.mkdir();(out/'x').write_text('a')
        rec=dict(schema=2,configurazione_sha256=C.digest({}),prodotti={'x':R.hash_file(out/'x')},
                 codice=R.code_signature(mod),versioni=R.versions(),
                 dipende_da={n:R.hash_file(d/n/'FATTO.json') for n in deps},
                 sorgenti_dipendenze={n:str(d/n) for n in deps})
        (out/'FATTO.json').write_text(json.dumps(rec));return rec

    def test_code_change_invalidates_cache(self):
        cfg=config();mod=self.module()
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);rec=self.record(d,'tracking',mod,cfg)
            rec['codice']={'old':'hash'};(d/'tracking/FATTO.json').write_text(json.dumps(rec))
            with self.assertRaises(SystemExit):R.verify_done(d,'tracking',cfg,mod)

    def test_recursive_check_including_reused_sections(self):
        cfg=config();a=self.module();b=self.module(('ingressi',))
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);self.record(d,'ingressi',a,cfg);self.record(d,'whareformer',b,cfg,('ingressi',))
            cfg['run']['riusa']={'whareformer':str(d)}
            (d/'ingressi/x').write_text('alterato')
            with patch.object(R,'load_section',return_value=a):
                with self.assertRaises(SystemExit):R.verify_done(d/'new','whareformer',cfg,b)

    def test_dry_run_plans_dependencies_without_writing(self):
        cfg=config();cfg['sezioni']={s:s in ('ingressi','whareformer') for s in C.SECTIONS}
        with tempfile.TemporaryDirectory() as tmp:
            cfg['run']['cartella']=tmp
            R.run(cfg,solo_controllo=True)
            self.assertEqual(list(Path(tmp).iterdir()),[])

    def test_changed_npz_fingerprint_and_auto_split(self):
        from pipeline.provenance import block_source
        from pipeline.split import resolve_split
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);block=d/'0119';block.mkdir()
            save_rows(block/'per_observation.jsonl',[dict(key='k',status='ok',frame=600)])
            np.savez(block/'world_clouds_aligned_fullres.npz',k=np.ones((64,3)))
            np.savez(block/'campioni.npz',k__campione=np.ones((64,3)))
            old=block_source(d)
            cfg=config();cfg['ingressi']['nuvole_blocchi']=str(d);cfg['valutazione']['blocco_inizio_test']=119
            self.assertEqual(resolve_split(cfg)['valutazione']['frame_inizio_test'],600)
            np.savez(block/'campioni.npz',k__campione=np.zeros((64,3)))
            self.assertNotEqual(old,block_source(d))

    def test_tar_stream_matches_folder_and_releases_files(self):
        import tarfile
        from pipeline.clouds import BlockStream
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);(d/'folders/0000').mkdir(parents=True);(d/'tars').mkdir()
            folder=d/'folders/0000'
            save_rows(folder/'per_observation.jsonl',[dict(key='v/k',status='ok',frame=10)])
            np.savez(folder/'world_clouds_aligned_fullres.npz',v__k=np.ones((64,3)))
            np.savez(folder/'campioni.npz',v__k__campione=np.ones((64,3)))
            with tarfile.open(d/'tars/0000.tar','w') as tar:tar.add(folder,arcname='0000')
            a,b=BlockStream(d/'folders'),BlockStream(d/'tars')
            try:
                a.advance(10);b.advance(10)
                np.testing.assert_array_equal(a.points('v/k'),b.points('v/k'))
                self.assertEqual(a.hashes,b.hashes)
            finally:a.close();b.close()
