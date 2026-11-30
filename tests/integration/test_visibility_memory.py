"""Tests for visibility_memory.py with a small z-buffer renderer (synthetic scenes)."""
import math
import unittest

import numpy as np

from point_memory import PointShapeMemory, PointObservation
from visibility_memory import VisibilityConfig, VisibilityObservation, VisibilityPointMemory
from tests.integration.test_point_memory import object_surface

INTR = [220.0, 220.0, 228.0, 128.0]
W, H = 456, 256
OBJECT = object_surface(250000, 5) - np.array([0.5, 0.3, 0.15])      # centred, ~1 x 0.6 x 0.3


def look_at(eye, target=np.zeros(3)):
    f = target - eye; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r)
    d = np.cross(f, r)
    R = np.stack([r, d, f])                     # rows: camera axes in world (x right, y down, z forward)
    w2c = np.eye(4); w2c[:3, :3] = R; w2c[:3, 3] = -R @ eye
    return w2c


def render(w2c, objects, background_depth=6.0):
    """z-buffer of dense samples. objects: list of (points, label). Returns depth, label image."""
    depth = np.full((H, W), background_depth); label = np.zeros((H, W), int)
    fx, fy, cx, cy = INTR
    for points, lab in objects:
        c = points @ w2c[:3, :3].T + w2c[:3, 3]
        z = c[:, 2]; ok = z > 0.1
        u = np.rint(fx * c[ok, 0] / z[ok] + cx).astype(int); v = np.rint(fy * c[ok, 1] / z[ok] + cy).astype(int); z = z[ok]
        inb = (u >= 0) & (u < W) & (v >= 0) & (v < H)
        u, v, z = u[inb], v[inb], z[inb]
        order = np.argsort(-z)                   # far first, near overwrite
        u, v, z = u[order], v[order], z[order]
        closer = z < depth[v, u]
        depth[v[closer], u[closer]] = z[closer]; label[v[closer], u[closer]] = lab
    return depth, label


def observe(i, eye, variant_objects, own_label=1, noise=0.0):
    w2c = look_at(np.asarray(eye, float))
    depth, label = render(w2c, variant_objects)
    vs, us = np.nonzero(label == own_label)
    fx, fy, cx, cy = INTR
    z = depth[vs, us] + noise
    cam = np.stack([(us - cx) / fx * z, (vs - cy) / fy * z, z], -1)
    c2w = np.linalg.inv(w2c)
    world = cam @ c2w[:3, :3].T + c2w[:3, 3]
    others = (label != own_label) & (label != 0)
    return VisibilityObservation(f'k{i}', i, i / 60.0, world, camera=dict(world_to_camera=w2c, intrinsics=INTR),
                                 depth=depth, other_objects=others)


def orbit(i, start=0.0, step=4.0, radius=2.2, height=1.2):
    a = math.radians(start + step * i)
    return [radius * math.cos(a), radius * math.sin(a), height]


class VisibilityTests(unittest.TestCase):
    def run_orbit(self, variant, frames, step=4.0, extra=()):
        m = VisibilityPointMemory('V', 1, visibility=VisibilityConfig(variant=variant))
        for i in range(1, frames + 1):
            ok, d = m.update(observe(i, orbit(i, step=step), [(OBJECT, 1), *extra]))
            self.assertTrue(ok)
        return m

    def test_static_object_becomes_reliable(self):
        m = self.run_orbit('depth', 14)
        rel = m.reliable_mask()
        self.assertGreater(rel.mean(), 0.6)

    def test_sides_left_behind_are_not_penalised(self):
        """Camera orbits 180 degrees: early sides become hidden, they must stay reliable."""
        m = VisibilityPointMemory('V', 1, visibility=VisibilityConfig(variant='depth'))
        for i in range(1, 15):
            m.update(observe(i, orbit(i, step=1.0), [(OBJECT, 1)]))
        early = m.reliable_mask().copy()
        early_points = m.stream.centers[early].copy()
        for i in range(15, 60):
            m.update(observe(i, orbit(i, start=0.0, step=4.0), [(OBJECT, 1)]))
        # Surfaces reliable early (centroids move a little when reinforced) must remain reliable.
        from scipy.spatial import cKDTree
        d, idx = cKDTree(m.stream.centers).query(early_points)
        kept = d < m.radius
        self.assertGreater(kept.mean(), 0.8)
        self.assertGreater(m.reliable_mask()[idx[kept]].mean(), 0.9)

    def inject_ghost(self, m, ghost_object_frame):
        s = m.stream
        n0 = len(s)
        s.fuse(ghost_object_frame, m.last_timestamp, 1e-6)        # spawn (radius tiny: no pairing)
        idx = np.arange(n0, len(s))
        seen = s.extras['seen'].copy(); exp = s.extras['expected'].copy()
        seen[idx] = 20; exp[idx] = 20                              # a confirmed, reliable ghost
        s.set_extra('seen', seen); s.set_extra('expected', exp)
        return idx

    def test_ghost_in_front_is_removed_by_depth_variant(self):
        m = self.run_orbit('depth', 12, step=1.0)
        cam_dir = np.asarray(orbit(13, step=1.0)) / np.linalg.norm(orbit(13, step=1.0))
        ghost_world = OBJECT[::500] + 0.6 * cam_dir               # floating between camera and object
        idx = self.inject_ghost(m, ghost_world @ m.rotation + m.translation)
        self.assertTrue(m.reliable_mask()[idx].all())
        for i in range(13, 40):
            m.update(observe(i, orbit(i, step=1.0), [(OBJECT, 1)]))
        survivors = [j for j in idx if j < len(m.stream)]
        # The ghost is either pruned or no longer reliable.
        self.assertLess(m.reliable_mask()[survivors].mean() if survivors else 0.0, 0.2)

    def test_ghost_lying_on_the_support_needs_the_mask_variant(self):
        support = np.c_[np.random.default_rng(3).uniform(-1.5, 1.5, (120000, 2)), np.full(120000, -0.17)]
        ghost_world = np.c_[np.random.default_rng(4).uniform(0.55, 0.8, (300, 2)), np.full(300, -0.16)]
        results = {}
        for variant in ('depth', 'mask'):
            m = VisibilityPointMemory('V', 1, visibility=VisibilityConfig(variant=variant))
            for i in range(1, 13):
                m.update(observe(i, orbit(i, step=1.0), [(OBJECT, 1), (support, 2)]))
            idx = self.inject_ghost(m, ghost_world @ m.rotation + m.translation)
            for i in range(13, 40):
                m.update(observe(i, orbit(i, step=1.0), [(OBJECT, 1), (support, 0)]))   # support unannotated
            survivors = [j for j in idx if j < len(m.stream)]
            results[variant] = m.reliable_mask()[survivors].mean() if survivors else 0.0
        self.assertGreater(results['depth'], 0.8)   # documented limit: depth alone keeps it
        self.assertLess(results['mask'], 0.2)

    def test_annotated_occluder_does_not_erase_points_in_mask_variant(self):
        bar = np.c_[np.random.default_rng(6).uniform(-0.6, 0.6, 60000), np.random.default_rng(7).uniform(-0.12, 0.12, 60000), np.zeros(60000)]
        m = VisibilityPointMemory('V', 1, visibility=VisibilityConfig(variant='mask'))
        for i in range(1, 13):
            m.update(observe(i, orbit(i, step=1.0), [(OBJECT, 1)]))
        before = m.reliable_mask().copy()
        eye = np.asarray(orbit(13, step=1.0))
        occluder = bar + 0.45 * eye / np.linalg.norm(eye)          # annotated object in front
        for i in range(13, 40):
            m.update(observe(i, orbit(i, step=1.0), [(OBJECT, 1), (occluder, 2)]))
        self.assertGreater(m.reliable_mask()[:len(before)][before].mean(), 0.85)

    def test_requires_camera_and_depth(self):
        m = VisibilityPointMemory('V', 1)
        m.update(observe(1, orbit(1), [(OBJECT, 1)]))
        with self.assertRaises(ValueError):
            m.update(PointObservation('k2', 2, 2 / 60, observe(2, orbit(2), [(OBJECT, 1)]).world_points))

    def test_base_memory_unchanged_by_hooks(self):
        """Same views: plain PointShapeMemory and the visibility subclass fuse identically."""
        a, b = PointShapeMemory('V', 1), VisibilityPointMemory('V', 1, visibility=VisibilityConfig(align_on_reliable=False))
        for i in range(1, 8):
            o = observe(i, orbit(i), [(OBJECT, 1)])
            a.update(PointObservation(o.key, o.frame, o.timestamp, o.world_points))
            b.update(o)
        np.testing.assert_array_equal(a.stream.centers, b.stream.centers)
        np.testing.assert_array_equal(a.stream.weights, b.stream.weights)


if __name__ == '__main__':
    unittest.main()
