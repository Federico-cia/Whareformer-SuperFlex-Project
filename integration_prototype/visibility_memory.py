"""3D point memory with visibility evidence (reconstruction branch, 26 November 2026).

Extends PointShapeMemory (all fusion and DenStream rules unchanged) with two
counters per point:
  seen      frames in which the point was consistent with what the camera saw;
  expected  frames in which, given the camera, the point should have been visible.
A point is RELIABLE when expected >= minimum_expected and seen / expected >= ratio.
Reliable points form the 3D reconstruction; they are also the alignment target
once there are enough of them. DenStream pruning still runs as before.

For every existing memory point, with the pose of the current view:
  project into the camera -> pixel (rounded, same convention as the clouds) and
  depth z_p; compare with the observed scene depth z_o at that pixel
  (z_o = alpha * d_DA + beta, full frame), tolerance t = max(k_r * r, k_rel * z_o):
    outside the image / behind the camera / no depth      -> not counted
    z_p > z_o + t   (behind the observed surface: hidden) -> not counted
    otherwise the point should be visible:
      variant 'depth': consistent (|z_p - z_o| <= t) -> seen + expected;
                       in front (z_p < z_o - t)      -> expected only
      variant 'mask':  as 'depth', but a consistent point counts as seen only if
                       the pixel is inside the object's own silhouette; inside
                       another annotated object's mask it is not counted (that
                       object may hide it); on background it is expected only.
Points created by this view start with seen = expected = 1.

Known limits (see DISCUSSIONE): flat objects on a support are only handled by
'mask'; hands are not in the annotated masks, so with 'mask' a hand on the
object can erase true points; the tolerance absorbs per-frame depth jumps (C14).
"""
from dataclasses import dataclass, field
import math

import numpy as np

from point_memory import PointMemoryConfig, PointObservation, PointShapeMemory, frozen


@dataclass(frozen=True)
class VisibilityConfig:
    variant: str = 'depth'              # 'depth' or 'mask'
    ratio: float = 0.5                  # seen / expected needed (Marco, 26 Nov)
    minimum_expected: int = 10
    tolerance_radius: float = 2.0       # x r
    tolerance_relative: float = 0.05    # x observed depth (per-frame depth jumps, C14)
    align_on_reliable: bool = True

    def __post_init__(self):
        if (self.variant not in ('depth', 'mask') or not 0 < self.ratio <= 1
                or type(self.minimum_expected) is not int or self.minimum_expected < 1
                or not self.tolerance_radius > 0 or not self.tolerance_relative >= 0
                or type(self.align_on_reliable) is not bool):
            raise ValueError('Invalid visibility configuration')


@dataclass(frozen=True)
class VisibilityObservation(PointObservation):
    """camera: dict(world_to_camera 4x4, intrinsics [fx, fy, cx, cy]);
    depth: HxW scene depth of the full frame (NaN/<=0 where unknown);
    other_objects: HxW bool, masks of the other annotated objects of the frame
    (needed by the 'mask' variant). The own silhouette is the projection of
    world_points (full-resolution clouds contain every valid mask pixel)."""
    camera: dict = field(default_factory=dict)
    depth: object = None
    other_objects: object = None


def project(points_scene, camera):
    w2c = np.asarray(camera['world_to_camera'], float)
    fx, fy, cx, cy = (float(v) for v in camera['intrinsics'])
    c = points_scene @ w2c[:3, :3].T + w2c[:3, 3]
    z = c[:, 2]
    with np.errstate(divide='ignore', invalid='ignore'):
        u = np.rint(fx * c[:, 0] / z + cx)
        v = np.rint(fy * c[:, 1] / z + cy)
    return u, v, z


class VisibilityPointMemory(PointShapeMemory):

    def __init__(self, video, track_id, config=PointMemoryConfig(), visibility=VisibilityConfig()):
        super().__init__(video, track_id, config)
        if not isinstance(visibility, VisibilityConfig):
            raise TypeError('VisibilityConfig required')
        self.visibility = visibility

    def _new_stream(self, timestamp):
        s = super()._new_stream(timestamp)
        s.add_extra('seen', 1.0)
        s.add_extra('expected', 1.0)
        return s

    def reliable_mask(self):
        if not self.initialized:
            return np.empty(0, bool)
        seen, expected = self.stream.extras['seen'], self.stream.extras['expected']
        return (expected >= self.visibility.minimum_expected) & (seen >= self.visibility.ratio * expected)

    def reconstruction_points(self, frame='object'):
        if not self.initialized:
            return np.empty((0, 3))
        p = self.stream.centers[self.reliable_mask()]
        return p if frame == 'object' else self.to_scene(p)

    def _alignment_points(self):
        if self.visibility.align_on_reliable:
            mask = self.reliable_mask()
            if mask.sum() >= self.config.minimum_cells:
                return self.stream.centers[mask]
        return self.stream.centers

    def _before_fuse(self, cells_object, observation, diagnostics):
        if not len(self.stream):
            return
        camera = getattr(observation, 'camera', None)
        depth = getattr(observation, 'depth', None)
        if not camera or depth is None:
            raise ValueError('Visibility memory needs camera and full-frame depth')
        depth = np.asarray(depth, float)
        h, w = depth.shape
        u, v, z = project(self.to_scene(self.stream.centers), camera)
        inside = np.isfinite(u) & np.isfinite(v) & (z > 1e-9) & (u >= 0) & (u < w) & (v >= 0) & (v < h)
        ui, vi = np.zeros(len(u), int), np.zeros(len(v), int)
        ui[inside], vi[inside] = u[inside].astype(int), v[inside].astype(int)
        z_obs = np.full(len(z), np.nan)
        z_obs[inside] = depth[vi[inside], ui[inside]]
        known = inside & np.isfinite(z_obs) & (z_obs > 0)
        tol = np.maximum(self.visibility.tolerance_radius * self.radius,
                         self.visibility.tolerance_relative * np.nan_to_num(z_obs))
        behind = known & (z > z_obs + tol)
        consistent = known & (np.abs(z - z_obs) <= tol)
        in_front = known & (z < z_obs - tol)
        if self.visibility.variant == 'depth':
            seen_now, expected_now = consistent, consistent | in_front
        else:
            own = np.zeros((h, w), bool)
            ou, ov, oz = project(np.asarray(observation.world_points, float), camera)
            ok = np.isfinite(ou) & np.isfinite(ov) & (oz > 0) & (ou >= 0) & (ou < w) & (ov >= 0) & (ov < h)
            own[ov[ok].astype(int), ou[ok].astype(int)] = True
            others = observation.other_objects
            if others is None or np.asarray(others).shape != (h, w):
                raise ValueError("Variant 'mask' needs the other objects' masks")
            others = np.asarray(others, bool) & ~own
            in_own = np.zeros(len(z), bool)
            in_other = np.zeros(len(z), bool)
            in_own[known] = own[vi[known], ui[known]]
            in_other[known] = others[vi[known], ui[known]]
            seen_now = consistent & in_own
            # Inside another object's mask: possibly hidden by it -> not counted.
            expected_now = (consistent | in_front) & ~(in_other & ~in_own)
        s = self.stream
        s.set_extra('seen', s.extras['seen'] + seen_now)
        s.set_extra('expected', s.extras['expected'] + expected_now)
        diagnostics.update(visibility=dict(projected=int(inside.sum()), known=int(known.sum()),
                                           hidden=int(behind.sum()), seen=int(seen_now.sum()),
                                           missing=int((expected_now & ~seen_now).sum())),
                           reliable=int(self.reliable_mask().sum()))
