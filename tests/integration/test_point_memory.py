"""Tests for point_memory.py (T20, D16/D17). Run with python tools/run_tests.py --suite integration.

The FrameCoordinator integration test needs shape_tools on PYTHONPATH
(e.g. PYTHONPATH=../shared_exports/p01_01_correction_v1); it is skipped otherwise.
"""
from dataclasses import replace
import importlib.util
import math
import os
from pathlib import Path
import tempfile
import unittest

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

from point_memory import (PointMemoryConfig, PointObservation, PointShapeMemory, PointStream,
                          PointMemoryUpdater, icp, kabsch, median_spacing, overlap, voxelize)

DENSTREAM = (Path(os.environ.get('WHAREFORMER_SRC', Path(__file__).resolve().parents[2] / 'Whareformer-repo' / 'src')) / 'tracking'
             / 'tracker' / 'memory' / 'denstream.py')


def whareformer_denstream():
    spec = importlib.util.spec_from_file_location('whareformer_denstream', DENSTREAM)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.FeatureDenStream


# ------------------------------------------------------------------ synthetic object

def object_surface(n, seed):
    """Asymmetric object: box + handle bar + knob, sampled uniformly by area."""
    rng = np.random.default_rng(seed)
    parts = []
    # Box 1.0 x 0.6 x 0.3 (six faces, area-weighted).
    dims = np.array([1.0, 0.6, 0.3])
    faces = [(0, 1, 2), (0, 2, 1), (1, 2, 0)]
    areas = [dims[a] * dims[b] for a, b, _ in faces]
    total_box = 2 * sum(areas)
    handle_area = 2 * math.pi * 0.05 * 0.5
    knob_area = 4 * math.pi * 0.1 ** 2
    total = total_box + handle_area + knob_area
    n_box, n_handle = int(n * total_box / total), int(n * handle_area / total)
    n_knob = n - n_box - n_handle
    for (a, b, c), area in zip(faces, areas):
        for side in (0.0, 1.0):
            k = int(n_box * area / total_box)
            p = np.zeros((k, 3))
            p[:, a] = rng.uniform(0, dims[a], k)
            p[:, b] = rng.uniform(0, dims[b], k)
            p[:, c] = side * dims[c]
            parts.append(p)
    u, th = rng.uniform(0, 0.5, n_handle), rng.uniform(0, 2 * math.pi, n_handle)
    parts.append(np.c_[1.0 + u, 0.3 + 0.05 * np.cos(th), 0.15 + 0.05 * np.sin(th)])
    v = rng.normal(size=(n_knob, 3))
    parts.append(np.array([0.2, 0.45, 0.4]) + 0.1 * v / np.linalg.norm(v, axis=1, keepdims=True))
    return np.vstack(parts)


def view(direction_deg, pose=(np.eye(3), np.zeros(3)), n=12000, seed=0, noise=0.002):
    """Partial view: fresh sampling (new pixels each frame), half-space crop, noise,
    then placed in the scene with x_scene = x_obj @ R + t."""
    p = object_surface(n, seed)
    a = math.radians(direction_deg)
    d = np.array([math.cos(a), math.sin(a), 0.4])
    keep = (p - p.mean(0)) @ d > -0.15
    p = p[keep] + np.random.default_rng(seed + 7).normal(scale=noise, size=(keep.sum(), 3))
    return p @ pose[0] + pose[1]


def obs(i, points, **kw):
    return PointObservation(f'k{i}', i, i / 60.0, points, **kw)


# --------------------------------------------------------------------------- tests

class GeometryHelpers(unittest.TestCase):
    def test_prune_interval_matches_whareformer(self):
        self.assertEqual(PointMemoryConfig().prune_interval, 106)
        self.assertEqual(PointMemoryConfig().prune_interval,
                         whareformer_denstream()(0.0).prune_interval)

    def test_voxelize_makes_cell_count_independent_of_density(self):
        rng = np.random.default_rng(1)
        plane = lambda n: np.c_[rng.uniform(0, 1, n), rng.uniform(0, 1, n), np.zeros(n)]
        near, far = voxelize(plane(40000), 0.02), voxelize(plane(10000), 0.02)   # 4x density ratio
        self.assertLess(abs(len(near) - len(far)) / len(near), 0.05)
        self.assertLessEqual(len(near), (1 / 0.02 + 1) ** 2)

    def test_kabsch_and_icp_recover_small_motion(self):
        p = object_surface(4000, 3)
        rot = Rotation.from_euler('xyz', [4, -3, 5], degrees=True).as_matrix()
        q = p @ rot + np.array([0.02, -0.01, 0.015])
        r, t = kabsch(p, q)
        np.testing.assert_allclose(p @ r + t, q, atol=1e-9)
        tree = cKDTree(q)
        r, t = icp(p, q, tree, np.eye(3), np.zeros(3), [0.1, 0.05], 30)
        self.assertLess(np.abs(p @ r + t - q).max(), 1e-6)

    def test_median_spacing_of_regular_grid(self):
        g = np.stack(np.meshgrid(np.arange(50), np.arange(50), [0], indexing='ij'), -1).reshape(-1, 3) * 0.01
        self.assertAlmostEqual(median_spacing(g.astype(float), 1000, 0), 0.01, places=9)


class FusionRules(unittest.TestCase):
    def stream(self, centers):
        s = PointStream(PointMemoryConfig(), 0.0)
        s.fuse(np.asarray(centers, float), 0.0, 0.1)
        return s

    def test_pair_discard_spawn(self):
        s = self.stream([[0, 0, 0], [1, 0, 0]])
        out = s.fuse(np.array([[0.01, 0, 0], [0.05, 0, 0], [0.5, 0.5, 0]]), 1.0, 0.1)
        self.assertEqual((out['paired'], out['discarded'], out['spawned']), (1, 1, 1))
        self.assertEqual(len(s), 3)
        w_old = 2.0 ** (-1e-3)
        self.assertAlmostEqual(s.weights[0], w_old + 1)
        np.testing.assert_allclose(s.centers[0], [0.01 / (w_old + 1), 0, 0])
        self.assertEqual(s.weights[1], 1.0)          # the far memory point is untouched
        self.assertEqual(s.last_update[1], 0.0)

    def test_one_view_gives_at_most_plus_one(self):
        s = self.stream([[0, 0, 0]])
        cloud = np.random.default_rng(0).normal(scale=0.02, size=(40, 3))
        out = s.fuse(cloud, 1.0, 0.1)
        self.assertEqual(out['paired'], 1)
        self.assertEqual(out['spawned'], 0)
        self.assertLess(s.weights[0], 2.0 + 1e-12)

    def test_confirmation_threshold_as_whareformer(self):
        """Weight >= mu with continuous decay: 10 updates 1/60 s apart sum to just
        under 10, so the 11th confirms (identical behaviour in FeatureDenStream)."""
        s = self.stream([[0, 0, 0]])
        for k in range(1, 10):
            s.fuse(np.array([[0.0, 0, 0]]), k / 60, 0.1)
        self.assertFalse(s.confirmed[0])
        self.assertAlmostEqual(s.weights[0], 10.0, places=2)
        s.fuse(np.array([[0.0, 0, 0]]), 10 / 60, 0.1)
        self.assertTrue(s.confirmed[0])

    def test_temporal_rules_match_whareformer_denstream(self):
        """Same schedule in both: weights, confirmation and pruning coincide."""
        FeatureDenStream = whareformer_denstream()
        a, b, c = np.zeros(3), np.array([10.0, 0, 0]), np.array([0, 10.0, 0])
        ref = FeatureDenStream(0.0, max_radius=0.25, mu=10.0, decay_rate=1e-3)
        ours = PointStream(PointMemoryConfig(), 0.0)
        schedule = [(0.0, [a, b])] + [(float(t), [a]) for t in range(1, 16)] + [(120.0, [c]), (2000.0, [c])]
        for t, items in schedule:
            for x in items:
                ref.update(x.astype(np.float32), t)
            ours.fuse(np.array(items), t, 1.0)
            ref_centers = ref.get_clusters()
            self.assertEqual(len(ours), ref.active_count, f't={t}')
            for i, center in enumerate(ours.centers):
                j = int(np.argmin(np.linalg.norm(ref_centers - center, axis=1)))
                self.assertLess(np.linalg.norm(ref_centers[j] - center), 1e-5)
                self.assertAlmostEqual(ours.weights[i], float(ref.weights[j]), places=4)
                self.assertEqual(bool(ours.confirmed[i]), bool(ref.is_p_cluster[j]))
        # b (never reinforced) pruned at the first check; a confirmed, then pruned once
        # its decayed weight fell below mu; only c survives.
        self.assertEqual(len(ours), 1)
        np.testing.assert_allclose(ours.centers[0], c)


class TrackMemory(unittest.TestCase):
    def test_initialization_rules(self):
        m = PointShapeMemory('V', 7)
        p = view(0)
        ok, d = m.update(obs(1, p))
        self.assertTrue(ok)
        self.assertEqual(d['path'], 'init')
        self.assertAlmostEqual(m.radius, 3 * median_spacing(p, 20000, 1311))
        np.testing.assert_allclose(m.translation, -p.mean(0))
        np.testing.assert_allclose(m.rotation, np.eye(3))
        self.assertEqual(m.stream.confirmed.sum(), 0)
        self.assertEqual(d['spawned'], d['cells'])
        self.assertEqual(m.gate(), 0)

    def test_rejections_and_errors_leave_memory_unchanged(self):
        m = PointShapeMemory('V', 1)
        m.update(obs(1, view(0)))
        before = m.snapshot()
        ok, d = m.update(obs(2, view(0)[:20]))
        self.assertFalse(ok)
        self.assertEqual(d['reason'], 'too_few_cells')
        ok, d = m.update(obs(3, view(0), alignment_valid=False))
        self.assertEqual(d['reason'], 'alignment_invalid')
        bad = view(0)
        bad[0, 0] = np.nan
        with self.assertRaises(ValueError):
            m.update(obs(4, bad))
        with self.assertRaises(ValueError):              # non-causal frame
            m.update(obs(1, view(0)))
        with self.assertRaises(ValueError):              # repeated key
            m.update(PointObservation('k1', 9, 9.0, view(0)))
        self.assertEqual(m.snapshot(), before)

    def test_static_object_keeps_camera_path_and_confirms(self):
        m = PointShapeMemory('V', 1)
        paths, fs = [], []
        for i in range(1, 16):
            ok, d = m.update(obs(i, view(3 * i, seed=i)))
            self.assertTrue(ok)
            paths.append(d['path'])
            fs.append(d['f'])
        self.assertEqual(paths[0], 'init')
        self.assertEqual(set(paths[1:]), {'camera'})
        self.assertGreater(min(fs[1:]), 0.5)
        self.assertGreater(m.stream.confirmed.sum(), 0)
        self.assertEqual(m.gate(), 1)
        out = m.output()
        self.assertEqual(out['selection'], 'confirmed')
        self.assertTrue(out['confirmed'].all())
        # Static object: the scene->object transform stays the initial one.
        np.testing.assert_allclose(m.rotation, np.eye(3), atol=0.02)

    def test_moved_object_triggers_global_search_and_realigns(self):
        m = PointShapeMemory('V', 1)
        for i in range(1, 8):
            m.update(obs(i, view(5 * i, seed=i)))
        moved = (Rotation.from_euler('zyx', [70, 20, -10], degrees=True).as_matrix(), np.array([0.8, -0.4, 0.2]))
        p = view(40, pose=moved, seed=50)
        ok, d = m.update(obs(8, p))
        self.assertTrue(ok)
        self.assertEqual(d['path'], 'global')
        self.assertEqual(d['chosen'], 'global')
        self.assertLess(d['f_camera'], 0.5)
        self.assertGreater(d['f'], 0.8)
        # Ground truth: object point x maps to scene x @ R_m + t_m; the memory frame
        # maps the initial scene to object by (I, t0). Expected scene->object transform:
        expected_rot = moved[0].T
        angle = np.degrees(np.arccos(np.clip((np.trace(expected_rot.T @ m.rotation) - 1) / 2, -1, 1)))
        self.assertLess(angle, 3.0)
        # Next view of the moved object returns to the cheap camera path.
        ok, d = m.update(obs(9, view(45, pose=moved, seed=51)))
        self.assertEqual(d['path'], 'camera')

    def test_static_view_after_gap_keeps_camera_candidate_on_ties(self):
        m = PointShapeMemory('V', 1)
        m.update(obs(1, view(0, seed=1)))
        ok, d = m.update(obs(2, view(0, seed=2)))
        self.assertEqual(d['path'], 'camera')
        cfg = replace(PointMemoryConfig(), tau=1.0)        # force the global branch
        m2 = PointShapeMemory('V', 2, cfg)
        m2.update(obs(1, view(0, seed=1)))
        ok, d = m2.update(obs(2, view(0, seed=2)))
        self.assertEqual(d['path'], 'global')
        self.assertLess(d['rotation_change_deg'], 3.0)    # no spurious jump on a static object

    def test_output_frames_and_export(self):
        m = PointShapeMemory('V', 1)
        m.update(obs(1, view(0)))
        self.assertEqual(m.output()['selection'], 'all_active')
        p = m.output_points()
        homog = np.c_[p, np.ones(len(p))] @ m.object_to_scene().T
        np.testing.assert_allclose(homog[:, :3], m.output_points('scene'), atol=1e-12)
        np.testing.assert_allclose(m.to_scene(m.stream.centers @ np.eye(3)), m.stream.centers - m.translation)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'memory.npz'
            m.export(path)
            with self.assertRaises(FileExistsError):
                m.export(path)
            with np.load(path) as data:
                self.assertEqual(data['points_object'].shape, p.shape)


class LastSeenAndSelection(unittest.TestCase):
    def test_last_seen_survives_pruning_and_drives_selection(self):
        from point_memory import strength_recency_selection
        s = PointStream(PointMemoryConfig(), 0.0)
        s.fuse(np.array([[0.0, 0, 0], [5.0, 0, 0], [9.0, 0, 0]]), 0.0, 0.5)
        for t in range(1, 15):                                      # a strong and recent
            s.fuse(np.array([[0.0, 0, 0]]), float(t), 0.5)
        s.fuse(np.array([[5.0, 0, 0]]), 20.0, 0.5)                  # b weak but recent
        s.fuse(np.array([[0.0, 0, 0], [5.0, 0, 0], [20.0, 0, 0]]), 120.0, 0.5)   # pruning runs here
        np.testing.assert_allclose(s.last_seen[:2], [120.0, 120.0])
        self.assertTrue(np.all(s.last_update == 120.0))
        m = PointShapeMemory('V', 1)
        m.stream, m.last_timestamp = s, 120.0
        mask = strength_recency_selection(m, 0.5)
        self.assertEqual(mask.sum(), int(np.ceil(len(s) / 2)))
        self.assertTrue(mask[0])                                    # strongest and most recent


class OutputRule(unittest.TestCase):
    def test_few_confirmed_points_fall_back_to_all_active(self):
        m = PointShapeMemory('V', 1)
        m.update(obs(1, view(0)))
        s = m.stream
        confirmed = np.zeros(len(s), bool); confirmed[:3] = True
        s.confirmed = confirmed                       # only three confirmed points
        self.assertEqual(len(m.output_points()), len(s))
        self.assertEqual(m.output()['selection'], 'all_active')
        confirmed[:] = True
        s.confirmed = confirmed
        self.assertEqual(m.output()['selection'], 'confirmed')


class SnapshotSafety(unittest.TestCase):
    def test_deepcopy_is_cheap_and_versions_never_change(self):
        from copy import deepcopy
        m = PointShapeMemory('V', 1)
        m.update(obs(1, view(0, seed=1)))
        old = deepcopy(m)
        self.assertIs(old.stream.centers, m.stream.centers)          # shared, not copied
        before = (old.stream.centers.copy(), old.stream.weights.copy(), old.version)
        m.update(obs(2, view(3, seed=2)))
        np.testing.assert_array_equal(old.stream.centers, before[0])  # earlier version intact
        np.testing.assert_array_equal(old.stream.weights, before[1])
        self.assertEqual(old.version, before[2])
        self.assertIsNot(old.stream.centers, m.stream.centers)
        with self.assertRaises(ValueError):
            m.stream.centers[0, 0] = 1.0                               # read-only: no silent corruption
        with self.assertRaises(ValueError):
            m.rotation[0, 0] = 2.0


class VariantSwitches(unittest.TestCase):
    """Switches added on 27 Nov 2026 (weight cap, confirmation age, object-frame clock).
    Defaults keep the original rules: every other test runs with them."""

    def stream(self, **kw):
        s = PointStream(PointMemoryConfig(**kw), 0.0)
        s.fuse(np.zeros((1, 3)), 0.0, 0.1)
        return s

    def test_defaults_are_the_original_rules(self):
        c = PointMemoryConfig()
        self.assertEqual((c.clock, c.confirm_after, c.weight_cap), ('video', 0.0, None))

    def test_invalid_switches_rejected(self):
        for kw in (dict(clock='seconds'), dict(confirm_after=-1.0), dict(weight_cap=5.0),
                   dict(weight_cap=float('inf'))):
            with self.assertRaises(ValueError):
                PointMemoryConfig(**kw)

    def test_weight_cap_bounds_weight_but_not_confirmation(self):
        s = self.stream(weight_cap=12.0)
        for k in range(1, 40):
            s.fuse(np.zeros((1, 3)), k / 60, 0.1)
        self.assertAlmostEqual(s.weights[0], 12.0)
        self.assertTrue(s.confirmed[0])
        # The centre is still the running mean of all observations.
        s.fuse(np.array([[0.05, 0, 0]]), 1.0, 0.1)
        self.assertLess(s.centers[0, 0], 0.05 / 12 + 1e-9)

    def test_confirmation_waits_for_minimum_age(self):
        s = self.stream(confirm_after=3.0)
        for k in range(1, 170):                    # weight >> mu within 2.8 s, still too young
            s.fuse(np.zeros((1, 3)), k / 60, 0.1)
        self.assertGreater(s.weights[0], 10)
        self.assertFalse(s.confirmed[0])
        s.fuse(np.zeros((1, 3)), 3.0, 0.1)
        self.assertTrue(s.confirmed[0])

    def test_object_frame_clock_ignores_absence(self):
        def run(clock, gap):
            cfg = PointMemoryConfig(clock=clock, decay_rate=1 / 60 if clock == 'object_frames' else 1e-2)
            m = PointShapeMemory('V', 1, cfg)
            for i in range(1, 25):
                t = i / 60 + (gap if i > 12 else 0.0)
                ok, _ = m.update(PointObservation(f'k{i}', i, t, view(3 * i, seed=i)))
                self.assertTrue(ok)
            return m
        a, b = run('object_frames', 0.0), run('object_frames', 600.0)
        np.testing.assert_allclose(a.stream.weights, b.stream.weights)
        self.assertEqual(a.last_clock, 23.0)
        c, d = run('video', 0.0), run('video', 600.0)
        self.assertFalse(np.allclose(c.stream.weights.sum(), d.stream.weights.sum()))

    def test_object_frame_clock_forgets_unreinforced_points_per_frame(self):
        cfg = PointMemoryConfig(clock='object_frames', decay_rate=1 / 60)    # half-life 60 frames
        s = PointStream(cfg, 0.0)
        both, one = np.array([[0.0, 0, 0], [1.0, 0, 0]]), np.array([[0.0, 0, 0]])
        for k in range(15):                        # both points seen: the second gets confirmed (~13.3)
            s.fuse(both, float(k), 0.1)
        self.assertTrue(s.confirmed.all())
        for k in range(15, 35):                    # 20 frames without it: ~10.6 >= mu, kept
            s.fuse(one, float(k), 0.1)
        self.assertEqual(len(s), 2)
        for k in range(35, 90):                    # past one half-life without it: < mu, pruned
            s.fuse(one, float(k), 0.1)
        self.assertEqual(len(s), 1)


class CoordinatorIntegration(unittest.TestCase):
    def setUp(self):
        try:
            from tests.integration import test_frame_coordinator as harness
        except ImportError as error:
            self.skipTest(f'FrameCoordinator harness unavailable: {error}')
        self.harness = harness

    def test_diagnostic_run_updates_memory_without_changing_assignments(self):
        from frame_coordinator import FrameCoordinator
        h = self.harness
        c = FrameCoordinator(h.tracker('diagnostic'), PointMemoryUpdater())
        statuses, assignments = [], []
        for frame in range(4):
            args = h.inputs(frame)
            key = args['observation_keys'][0]
            points = view(0, seed=frame) if frame != 2 else view(0, seed=frame)[:10]
            args['geometry_inputs'] = {key: PointObservation(key, frame, float(frame), points)}
            result = c.step(**args)
            statuses.append(result['updates'][0]['status'])
            assignments.append(result['assignments'][key])
        self.assertEqual(statuses, ['accepted', 'accepted', 'rejected', 'accepted'])
        self.assertEqual(set(assignments), {'40'})
        entry = c.snapshot()['geometry']['40']
        self.assertEqual(entry['version'], 3)
        self.assertIsInstance(entry['value'], PointShapeMemory)
        self.assertEqual(entry['value'].version, 3)


if __name__ == '__main__':
    unittest.main()
