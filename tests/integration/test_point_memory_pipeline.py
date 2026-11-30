"""Tests for point_memory_pipeline.py and run_point_memory_tracking.run (D18).

Needs shape_tools on PYTHONPATH (e.g. PYTHONPATH=../shared_exports/p01_01_correction_v1);
skipped otherwise. Run from integration_prototype/.
"""
from types import SimpleNamespace
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

try:
    from tests.integration import test_frame_coordinator as harness
    from point_memory_pipeline import PointMemoryLogitAdapter, PointMemoryPipeline, d2_distance, shape_feature
    from shape_adapter import FusionConfig
    from shape_tools.memory import MemoryConfig, ShapeMemory
    AVAILABLE = None
except ImportError as error:          # pragma: no cover - environment dependent
    AVAILABLE = str(error)

from point_memory import PointObservation
from tests.integration.test_point_memory import view


@unittest.skipIf(AVAILABLE, f'shape_tools/harness unavailable: {AVAILABLE}')
class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.fa, self.fb = shape_feature(view(0, seed=1)), shape_feature(view(90, seed=2))

    def test_distance_equals_existing_d2_path(self):
        memory = ShapeMemory('V', MemoryConfig('da_raw_points', 1, 'd2', 'minimum'))
        memory.score('V', 0, {'o0': self.fb}, [])
        memory.commit({'o0': 't'})
        reference = memory.score('V', 1, {'o1': self.fa}, ['t'])['distances'][0, 0]
        self.assertAlmostEqual(d2_distance(self.fa[1], self.fb[1]), reference, places=12)

    def test_only_published_tracks_are_scored_and_new_track_column_untouched(self):
        a = PointMemoryLogitAdapter('V', FusionConfig(weight=2.0, neutral_distance=0.1))
        logits = np.array([[0.5, 1.0, -1.0]], np.float32)
        out = a.score(0, ['k0'], {'k0': self.fa}, ['t1', 't2'], logits)
        self.assertFalse(out['valid'].any())
        np.testing.assert_array_equal(out['logits'], logits)
        a.commit({'k0': 't1'})
        with self.assertRaises(ValueError):
            a.publish(5, {'t1': ('v', self.fb)})               # not the committed frame
        a.publish(0, {'t1': ('t1@1', self.fb)})
        out = a.score(1, ['k1', 'k2'], {'k1': self.fa, 'k2': None}, ['t1', 't2'], np.zeros((2, 3), np.float32))
        np.testing.assert_array_equal(out['valid'], [[True, False], [False, False]])
        d = d2_distance(self.fa[1], self.fb[1])
        self.assertAlmostEqual(float(out['logits'][0, 1]), 2.0 * (0.1 - d), places=5)
        self.assertEqual(float(out['logits'][0, 0]), 0.0)    # New Track
        self.assertEqual(float(out['logits'][1, 1]), 0.0)    # detection without cloud
        with self.assertRaises(RuntimeError):
            a.publish(1, {})                                   # before commit
        a.abort()
        with self.assertRaises(ValueError):
            a.score(0, ['k3'], {'k3': None}, [], np.zeros((1, 1), np.float32))   # non-causal

    def test_zero_weight_leaves_logits_bitwise_identical(self):
        a = PointMemoryLogitAdapter('V')
        a.score(0, ['k0'], {'k0': self.fa}, [], np.zeros((1, 1), np.float32))
        a.commit({'k0': 't'})
        a.publish(0, {'t': ('t@1', self.fb)})
        logits = np.array([[0.3, 2.5]], np.float32)
        out = a.score(1, ['k1'], {'k1': self.fa}, ['t'], logits)
        self.assertTrue(out['valid'][0, 0])
        self.assertEqual(out['logits'].tobytes(), logits.tobytes())


@unittest.skipIf(AVAILABLE, f'shape_tools/harness unavailable: {AVAILABLE}')
class PipelineTests(unittest.TestCase):
    def frame(self, frame, points):
        args = harness.inputs(frame)
        key = args['observation_keys'][0]
        feats = {key: shape_feature(points)}
        scene = {key: PointObservation(key, frame, float(frame), points)}
        return args, feats, scene, key

    def test_diagnostic_gate_causality_and_unchanged_associations(self):
        from geometry_matcher import GeometryConfig
        tracker = harness.tracker('diagnostic')
        pipeline = PointMemoryPipeline(tracker, 'V', GeometryConfig('diagnostic', 'da_raw_points'))
        first_valid, published_at = None, None
        for frame in range(13):
            args, feats, scene, key = self.frame(frame, view(2 * frame, seed=frame))
            result = pipeline.step(args['detections'], args['metadata'], args['observation_keys'], feats, scene)
            self.assertEqual(result['assignments'][key], '40')
            score = result['matcher_score']
            if score['track_ids'] and score['valid'].any() and first_valid is None:
                first_valid = frame
                np.testing.assert_array_equal(score['logits'], result['original_logits'])
            if result['published'] and published_at is None:
                published_at = frame
        # Gate opens after the 10th valid update (frame 9); its descriptor is read from frame 10.
        self.assertEqual(published_at, 9)
        self.assertEqual(first_valid, 10)

    def test_degenerate_output_does_not_stop_the_run(self):
        from geometry_matcher import GeometryConfig
        import point_memory_pipeline as module
        tracker = harness.tracker('diagnostic')
        pipeline = PointMemoryPipeline(tracker, 'V', GeometryConfig('diagnostic', 'da_raw_points'))
        original = module.shape_feature
        def failing(points):
            raise ValueError('Degenerate cloud')
        try:
            module.shape_feature = failing
            for frame in range(12):
                args, feats, scene, key = self.frame(frame, view(2 * frame, seed=frame))
                feats = {key: original(scene[key].world_points)}
                result = pipeline.step(args['detections'], args['metadata'], args['observation_keys'], feats, scene)
        finally:
            module.shape_feature = original
        self.assertEqual(result['published'], [])
        self.assertIn('40', result['unpublished'])

    def test_runner_diagnostic_matches_w0_and_exports(self):
        from run_point_memory_tracking import run
        clouds = {}
        frames = []
        for frame in range(14):
            args = harness.inputs(frame)
            key = args['observation_keys'][0]
            clouds[key] = view(2 * frame, seed=frame)
            frames.append(dict(detections=args['detections'], metadata=args['metadata'],
                               keys=args['observation_keys'], names=['box']))
        aligned = SimpleNamespace(points=lambda k: clouds[k],
                                  rows={k: dict(align_valid=True, alpha_beta_source='test') for k in clouds})
        queries = {k: shape_feature(p) for k, p in clouds.items()}

        def factory():
            t = harness.tracker('diagnostic')
            t.matcher = t.matcher.baseline          # the real factory returns the raw matcher
            return t
        with tempfile.TemporaryDirectory() as tmp:
            export = Path(tmp) / 'export.jsonl'
            w0, _ = run(frames, factory, 'V', aligned, queries, 'disabled', 0.0, 0.0, None, progress=False)
            pm, summary = run(frames, factory, 'V', aligned, queries, 'diagnostic', 0.0, 0.0, export, progress=False)
            rows = [json.loads(line) for line in export.read_text().splitlines()]
        self.assertEqual([r['assignments'] for r in w0], [r['assignments'] for r in pm])
        self.assertEqual(summary['tracks_gate_open'], 1)
        self.assertEqual(len(rows), 14)
        self.assertEqual(rows[10]['track_gate'], [1])
        self.assertEqual(rows[9]['track_gate'], [0])
        self.assertIsNotNone(rows[10]['distances'][0][0])
        self.assertIsNone(rows[9]['distances'][0][0])
        self.assertEqual(rows[10]['labels_same_name'], [[1]])
        self.assertEqual(rows[0]['track_ids'], [])


if __name__ == '__main__':
    unittest.main()
