"""Point-based geometric memory for one predicted track (T20, decisions D16/D17).

Written from scratch on 25 November 2026; no interface, threshold or routine of
the earlier option-A code is reused. Every rule below is a decision recorded in
DISCUSSIONE_FUSIONE_MEMORIA_20261125.md; values are explicit development choices,
not calibrated optima.

Conventions
-----------
* Row vectors. A rigid transform (R, t) maps scene -> object: x_obj = x_scene @ R + t.
* Scene coordinates are EPIC-Fields units (not certified metres).
* Time is the tracker timestamp in seconds (frame / fps), as in Whareformer.

Rules
-----
1. One memory per track, in the object frame fixed by the first valid view
   (origin at its centroid, scene axes). Output is a point cloud (no SuperFlex).
2. Updated at EVERY frame in which the track is associated with a valid cloud,
   exactly like Whareformer's appearance DenStream (one update per association).
3. r = 3 x median nearest-neighbour spacing of the first valid view, fixed per
   track. Every view is voxelised on a grid of side r/2 (one centroid per cell),
   so the number of points per surface patch does not depend on camera distance.
   A view with fewer than 64 cells is not used.
4. Alignment: the previous scene->object transform (the camera pose is already
   folded into scene coordinates) refined by local ICP. f = fraction of view
   cells within r of a memory point. If f >= tau (0.5) the camera path is kept;
   otherwise a global search over 60 rotations runs, with the camera candidate
   included and preferred on ties. Alignment uses ALL active points and never
   rejects a view: the best pose found is always fused.
5. Fusion: a view cell p and a memory point q pair only if they are mutual nearest
   neighbours within r; q gets +1 and a decayed weighted centroid update. Cells
   within r but unpaired are discarded; cells farther than r from every memory
   point become new weak points of weight 1.
6. Temporal bookkeeping copies Whareformer's FeatureDenStream: decay 2^(-lambda dt),
   lambda = 1e-3 /s, confirmation at weight >= mu = 10 (never demoted), pruning
   every Tp = ceil((1/lambda) ln(mu/(mu-1))) s checked only on update, confirmed
   removed below mu, weak removed below xi, points updated at that instant immune.
7. Gate: m = 1 once the track has been updated with a valid cloud in at least 10
   frames. Output points: confirmed points if any exist, else all active points.
"""
from copy import deepcopy
from dataclasses import asdict, dataclass, field
import hashlib
import json
import math
from typing import Optional
import time

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation


# --------------------------------------------------------------------------- config

@dataclass(frozen=True)
class PointMemoryConfig:
    # Temporal rules: Whareformer config/epic/whareformer_config.yaml (denstream_params).
    decay_rate: float = 1e-3          # lambda, per second
    mu: float = 10.0                  # confirmation weight
    # Spatial rules (Marco, 23-25 Nov 2026).
    radius_multiplier: float = 3.0    # r = multiplier x median NN spacing of first valid view
    cell_fraction: float = 0.5        # voxel side = cell_fraction x r
    minimum_cells: int = 64           # a view below this is not used
    tau: float = 0.5                  # overlap fraction keeping the camera path
    gate_frames: int = 10             # valid updates before m = 1
    # Variant switches (27 Nov 2026, Marco); the defaults keep the rules above unchanged.
    # clock 'object_frames': the stream time advances by 1 per fused update of this track (frames in
    # which the object is associated), so nothing decays while the object is absent; decay_rate is
    # then per object-frame (half-life y frames <=> decay_rate = 1/y). Our adaptation, not Whareformer.
    clock: str = 'video'
    confirm_after: float = 0.0        # a point is confirmed only if also at least this old (clock units)
    weight_cap: Optional[float] = None    # optional maximum weight (>= mu); None = no cap
    # Registration (development choices, expressed in units of r).
    local_correspondence: float = 2.0     # local ICP correspondence distance, x r
    icp_iterations: int = 30
    global_rotations: str = 'I'           # scipy rotation group: 60 icosahedral rotations
    global_coarse_cells: int = 256
    global_refine_top: int = 3
    spacing_queries: int = 20000          # query points for the first-view spacing
    seed: int = 1311
    provenance: str = 'D16/D17, DISCUSSIONE_FUSIONE_MEMORIA_20261125.md; development values'

    def __post_init__(self):
        positive = (self.decay_rate, self.radius_multiplier, self.cell_fraction, self.local_correspondence)
        integers = (self.minimum_cells, self.gate_frames, self.icp_iterations,
                    self.global_coarse_cells, self.global_refine_top, self.spacing_queries)
        if (not all(isinstance(v, (int, float)) and math.isfinite(v) and v > 0 for v in positive)
                or not all(type(v) is int and v >= 1 for v in integers)
                or not (isinstance(self.mu, (int, float)) and self.mu > 1)
                or not 0 < self.tau <= 1 or self.cell_fraction > 1
                or self.minimum_cells < 6 or self.global_coarse_cells < 16
                or self.global_rotations not in ('T', 'O', 'I') or not self.provenance
                or self.clock not in ('video', 'object_frames')
                or not (isinstance(self.confirm_after, (int, float)) and math.isfinite(self.confirm_after)
                        and self.confirm_after >= 0)
                or not (self.weight_cap is None or (isinstance(self.weight_cap, (int, float))
                                                    and math.isfinite(self.weight_cap) and self.weight_cap >= self.mu))):
            raise ValueError('Invalid point-memory configuration')

    @property
    def prune_interval(self):
        """Whareformer: ceil((1/lambda) * ln(mu / (mu - 1))) = 106 s for the defaults."""
        return math.ceil((1.0 / self.decay_rate) * math.log(self.mu / (self.mu - 1.0)))


@dataclass(frozen=True)
class PointObservation:
    """Minimal input; any object exposing these attributes is accepted."""
    key: str
    frame: int
    timestamp: float
    world_points: object
    alignment_valid: bool = True
    source: str = 'da_aligned'
    provenance: dict = field(default_factory=dict)


# --------------------------------------------------------------------- geometry

def as_cloud(points):
    p = np.asarray(points, dtype=np.float64)
    if p.ndim != 2 or p.shape[1] != 3:
        raise ValueError('Cloud must have shape (n, 3)')
    return p


def median_spacing(points, queries, seed):
    """Median distance to the nearest distinct point (exact nearest neighbour)."""
    tree = cKDTree(points)
    ids = np.arange(len(points))
    if len(ids) > queries:
        ids = np.sort(np.random.default_rng(seed).choice(len(points), queries, replace=False))
    d, _ = tree.query(points[ids], k=2)
    d = d[:, 1]
    d = d[np.isfinite(d) & (d > 0)]
    return float(np.median(d)) if len(d) else float('nan')


def voxelize(points, side):
    """One centroid per cubic cell of the given side (grid anchored at the origin)."""
    keys = np.floor(points / side).astype(np.int64)
    _, inverse, counts = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
    inverse = inverse.reshape(-1)
    sums = np.zeros((len(counts), 3))
    np.add.at(sums, inverse, points)
    return sums / counts[:, None]


def kabsch(a, b):
    """Rotation R and translation t minimising ||a @ R + t - b|| (row vectors)."""
    ca, cb = a.mean(0), b.mean(0)
    u, _, vt = np.linalg.svd((a - ca).T @ (b - cb))
    d = np.eye(3)
    d[-1, -1] = np.sign(np.linalg.det(u @ vt)) or 1.0
    rot = u @ d @ vt
    return rot, cb - ca @ rot


def icp(source, target, tree, rot, trans, thresholds, iterations):
    """Point-to-point ICP; correspondences beyond the current threshold are ignored.

    thresholds is a decreasing schedule; each level iterates to convergence.
    Returns the refined transform (never worse-defined than the start: a level
    with fewer than 6 correspondences or a degenerate set leaves it unchanged).
    """
    rot, trans = rot.copy(), trans.copy()
    for threshold in thresholds:
        previous = None
        for _ in range(iterations):
            moved = source @ rot + trans
            d, idx = tree.query(moved, distance_upper_bound=threshold)
            keep = np.isfinite(d)
            if keep.sum() < 6 or np.linalg.matrix_rank(moved[keep] - moved[keep].mean(0), tol=1e-9) < 2:
                break
            pairs = (frozenset(np.flatnonzero(keep)), tuple(idx[keep]))
            if pairs == previous:
                break
            previous = pairs
            dr, dt = kabsch(moved[keep], target[idx[keep]])
            rot, trans = rot @ dr, trans @ dr + dt
    return rot, trans


def overlap(points, tree, radius):
    """f: fraction of points within radius of the target, and RMS of those distances."""
    d, _ = tree.query(points, distance_upper_bound=radius)
    inside = np.isfinite(d)
    rms = float(np.sqrt(np.mean(d[inside] ** 2))) if inside.any() else float('inf')
    return float(inside.mean()), rms


# ----------------------------------------------------------------- point stream

def frozen(array):
    """Read-only array: state is copy-on-write, so snapshots can share it safely."""
    array.setflags(write=False)
    return array


class PointStream:
    """DenStream over 3D points, temporal rules copied from Whareformer's
    FeatureDenStream (src/tracking/tracker/memory/denstream.py). Insertion is
    replaced by the decided one-to-one mutual-nearest-neighbour rule.

    Arrays are read-only and replaced, never modified in place: deepcopy shares
    them (cheap snapshots in FrameCoordinator), while any accidental in-place
    write raises instead of corrupting an earlier version."""

    ARRAYS = ('centers', 'weights', 'last_update', 'creation', 'confirmed', 'last_seen')

    def __init__(self, config, creation_timestamp):
        self.config = config
        self.centers = frozen(np.empty((0, 3)))
        self.weights = frozen(np.empty(0))
        self.last_update = frozen(np.empty(0))
        self.creation = frozen(np.empty(0))
        self.confirmed = frozen(np.empty(0, bool))
        # Time of the last real reinforcement (or creation). Unlike last_update, which follows
        # Whareformer and is reset for every survivor at each pruning, this is never reset.
        self.last_seen = frozen(np.empty(0))
        self.last_prune_time = float(creation_timestamp)
        self.extras, self.extra_defaults = {}, {}

    def add_extra(self, name, default):
        """Per-point array carried through fusion (value for new points) and pruning."""
        if len(self.weights):
            raise ValueError('Register extra arrays before the first fusion')
        self.extras = {**self.extras, name: frozen(np.empty(0))}
        self.extra_defaults = {**self.extra_defaults, name: float(default)}

    def set_extra(self, name, values):
        values = np.asarray(values, float)
        if name not in self.extras or values.shape != self.weights.shape:
            raise ValueError('Unknown extra array or wrong length')
        self.extras = {**self.extras, name: frozen(values.copy())}

    def __deepcopy__(self, memo):
        clone = PointStream.__new__(PointStream)
        clone.__dict__.update(self.__dict__)     # frozen arrays, dicts replaced (never mutated), frozen config
        return clone

    def __len__(self):
        return len(self.weights)

    def decayed_weights(self, timestamp):
        return self.weights * np.exp2(-self.config.decay_rate * np.maximum(0.0, timestamp - self.last_update))

    def fuse(self, cells, timestamp, radius):
        """Fuse object-frame cells observed at one instant; returns counters."""
        n = len(self.weights)
        paired = np.zeros(len(cells), bool)
        near = np.zeros(len(cells), bool)
        centers, weights = self.centers.copy(), self.weights.copy()
        last_update, confirmed = self.last_update.copy(), self.confirmed.copy()
        last_seen = self.last_seen.copy()
        if n:
            d_new, nearest_old = cKDTree(centers).query(cells)
            _, nearest_new = cKDTree(cells).query(centers)
            near = d_new <= radius
            paired = near & (nearest_new[nearest_old] == np.arange(len(cells)))
            p_ids, q_ids = np.flatnonzero(paired), nearest_old[paired]
            # Mutuality makes q_ids unique: each memory point receives at most +1.
            decay = np.exp2(-self.config.decay_rate * np.maximum(0.0, timestamp - last_update[q_ids]))
            old = weights[q_ids] * decay
            total = old + 1.0
            centers[q_ids] = (centers[q_ids] * old[:, None] + cells[p_ids]) / total[:, None]
            cap = self.config.weight_cap
            new = total if cap is None else np.minimum(total, cap)
            weights[q_ids] = new
            last_update[q_ids] = timestamp
            last_seen[q_ids] = timestamp
            old_enough = (timestamp - self.creation[q_ids]) >= self.config.confirm_after
            confirmed[q_ids] |= (new >= self.config.mu) & old_enough
        spawn = ~near
        k = int(spawn.sum())
        self.centers = frozen(np.vstack([centers, cells[spawn]]))
        self.weights = frozen(np.concatenate([weights, np.ones(k)]))
        self.last_update = frozen(np.concatenate([last_update, np.full(k, float(timestamp))]))
        self.creation = frozen(np.concatenate([self.creation, np.full(k, float(timestamp))]))
        self.confirmed = frozen(np.concatenate([confirmed, np.zeros(k, bool)]))
        self.last_seen = frozen(np.concatenate([last_seen, np.full(k, float(timestamp))]))
        self.extras = {name: frozen(np.concatenate([values, np.full(k, self.extra_defaults[name])]))
                       for name, values in self.extras.items()}
        pruned = self._check_prune(timestamp)
        return dict(paired=int(paired.sum()), discarded=int((near & ~paired).sum()), spawned=k, **pruned)

    def _check_prune(self, timestamp):
        if timestamp - self.last_prune_time < self.config.prune_interval:
            return dict(pruned_confirmed=0, pruned_weak=0, pruning_checked=False)
        out = self._prune(timestamp)
        self.last_prune_time = float(timestamp)
        return dict(out, pruning_checked=True)

    def _prune(self, timestamp):
        lam, mu, tp = self.config.decay_rate, self.config.mu, self.config.prune_interval
        deltas = np.maximum(0.0, timestamp - self.last_update)
        weights = self.weights * np.exp2(-lam * deltas)
        immune = deltas == 0.0
        xi = (np.exp2(-lam * (timestamp - self.creation + tp)) - 1.0) / (np.exp2(-lam * tp) - 1.0)
        keep = np.where(self.confirmed, weights >= mu, weights >= xi) | immune
        counts = dict(pruned_confirmed=int((self.confirmed & ~keep).sum()),
                      pruned_weak=int((~self.confirmed & ~keep).sum()))
        self.weights = frozen(weights[keep])
        for name in ('centers', 'creation', 'confirmed', 'last_seen'):
            setattr(self, name, frozen(getattr(self, name)[keep]))
        self.extras = {name: frozen(values[keep]) for name, values in self.extras.items()}
        # As in Whareformer: after decaying, every survivor is stamped with the current time.
        self.last_update = frozen(np.full(int(keep.sum()), float(timestamp)))
        return counts


# ---------------------------------------------------------------- track memory

class PointShapeMemory:
    """Geometric memory of one predicted track. Call update() only after association."""

    def __init__(self, video, track_id, config=PointMemoryConfig()):
        if not video or track_id is None or str(track_id) == '':
            raise ValueError('Video and track scope required')
        if not isinstance(config, PointMemoryConfig):
            raise TypeError('PointMemoryConfig required')
        self.video, self.track_id, self.config = video, str(track_id), config
        self.stream = None
        self.radius = None
        self.rotation = frozen(np.eye(3))          # scene -> object
        self.translation = frozen(np.zeros(3))
        self.valid_updates = 0
        self.version = 0
        self.last_frame = -1
        self.last_timestamp = -math.inf
        self.last_clock = -math.inf        # stream time of the last fusion (= last_timestamp for clock 'video')
        self.seen = frozenset()
        self.first_key = None

    def __deepcopy__(self, memo):
        """Every field is immutable (frozen arrays, frozenset, scalars, frozen config)
        except the stream object, which gets its own cheap copy."""
        clone = type(self).__new__(type(self))
        clone.__dict__.update(self.__dict__)
        if self.stream is not None:
            clone.stream = deepcopy(self.stream, memo)
        return clone

    # ---- read side (used by the matcher BEFORE the frame's updates)
    @property
    def initialized(self):
        return self.stream is not None

    def gate(self):
        """m = 1 after at least gate_frames valid updates, else 0."""
        return int(self.valid_updates >= self.config.gate_frames)

    def output_mask(self):
        """Confirmed points if there are enough of them (>= minimum_cells), else all active.

        The minimum (added 26 Nov after job 794008) avoids a degenerate output cloud
        when only a handful of points are confirmed."""
        if not self.initialized:
            return np.empty(0, bool)
        c = self.stream.confirmed
        return c.copy() if c.sum() >= self.config.minimum_cells else np.ones(len(c), bool)

    def output_points(self, frame='object'):
        """Confirmed points if any exist, else all active points."""
        if not self.initialized:
            return np.empty((0, 3))
        p = self.stream.centers[self.output_mask()]
        return p if frame == 'object' else self.to_scene(p)

    def to_scene(self, object_points):
        return (np.asarray(object_points, float) - self.translation) @ self.rotation.T

    def object_to_scene(self):
        """4x4 column-vector matrix: x_scene = M @ [x_obj, 1]."""
        m = np.eye(4)
        m[:3, :3] = self.rotation              # (x - t) @ R.T  ==  R @ (x - t)
        m[:3, 3] = -self.rotation @ self.translation
        return m

    def output(self, timestamp=None):
        """Interface for point 2: object-frame points with weights/flags + placement."""
        if not self.initialized:
            return dict(initialized=False, gate=0, version=self.version)
        t = self.stream.last_prune_time if timestamp is None else timestamp
        mask = self.output_mask()
        return dict(initialized=True, gate=self.gate(), version=self.version, radius=self.radius,
                    points_object=self.stream.centers[mask].copy(),
                    weights=self.stream.decayed_weights(t)[mask],
                    confirmed=self.stream.confirmed[mask].copy(),
                    object_to_scene=self.object_to_scene(),
                    selection='confirmed' if self.stream.confirmed.sum() >= self.config.minimum_cells else 'all_active')

    def snapshot(self):
        base = dict(video=self.video, track_id=self.track_id, version=self.version,
                    valid_updates=self.valid_updates, gate=self.gate(), radius=self.radius,
                    config=asdict(self.config))
        if self.initialized:
            c = self.stream.centers
            base.update(active=len(self.stream), confirmed=int(self.stream.confirmed.sum()),
                        cloud_sha256=hashlib.sha256(np.ascontiguousarray(c, '<f8').tobytes()).hexdigest())
        return base

    def export(self, path):
        """Write-once NPZ of the current output (no overwrite)."""
        out = self.output()
        if not out['initialized']:
            raise ValueError('Memory not initialized')
        with open(path, 'xb') as f:
            np.savez_compressed(f, points_object=out['points_object'], weights=out['weights'],
                                confirmed=out['confirmed'], object_to_scene=out['object_to_scene'],
                                snapshot_json=json.dumps(self.snapshot(), allow_nan=False))

    # ---- write side
    def update(self, observation):
        """Atomic: on any exception or rejection the memory is unchanged.

        Returns (accepted, diagnostics). Rejections are input problems only
        (invalid alignment flag, too few cells, degenerate spacing); a valid view
        is always fused with the best pose found.
        """
        o = observation
        key, frame, ts = getattr(o, 'key', None), getattr(o, 'frame', None), getattr(o, 'timestamp', None)
        if (not isinstance(key, str) or not key or key in self.seen or type(frame) is not int
                or frame <= self.last_frame or not isinstance(ts, (int, float)) or not math.isfinite(ts)
                or ts <= self.last_timestamp or getattr(o, 'source', 'da_aligned') != 'da_aligned'):
            raise ValueError('Causal, unique, scene-aligned observation required')
        if getattr(o, 'alignment_valid', True) is not True:
            return False, dict(status='rejected', reason='alignment_invalid')
        points = as_cloud(o.world_points)
        if not np.isfinite(points).all():
            raise ValueError('Non-finite scene points')
        work = deepcopy(self)
        started = time.perf_counter()
        accepted, diagnostics = work._update(key, frame, float(ts), points, o)
        diagnostics['seconds'] = round(time.perf_counter() - started, 4)
        if accepted:
            self.__dict__.update(work.__dict__)
        return accepted, diagnostics

    # Hooks for subclasses (no effect here).
    def _new_stream(self, timestamp):
        return PointStream(self.config, timestamp)

    def _before_fuse(self, cells_object, observation, diagnostics):
        """Called after the pose of this view is fixed, before fusion."""

    def _alignment_points(self):
        return self.stream.centers

    def _update(self, key, frame, ts, points, observation=None):
        cfg = self.config
        clock = ts if cfg.clock == 'video' else float(self.valid_updates)
        if not self.initialized:
            if len(points) < cfg.minimum_cells:
                return False, dict(status='rejected', reason='too_few_cells', cells=0)
            spacing = median_spacing(points, cfg.spacing_queries, cfg.seed)
            if not math.isfinite(spacing) or spacing <= 0:
                return False, dict(status='rejected', reason='degenerate_spacing')
            radius = cfg.radius_multiplier * spacing
            cells_scene = voxelize(points, cfg.cell_fraction * radius)
            if len(cells_scene) < cfg.minimum_cells:
                return False, dict(status='rejected', reason='too_few_cells', cells=len(cells_scene))
            self.radius, self.translation = radius, frozen(-points.mean(0))
            self.stream = self._new_stream(clock)
            self.first_key = key
            cells = cells_scene @ self.rotation + self.translation
            diag = dict(path='init', spacing=spacing, radius=radius, cells=len(cells), f_camera=None, f=None)
        else:
            cells_scene = voxelize(points, cfg.cell_fraction * self.radius)
            if len(cells_scene) < cfg.minimum_cells:
                return False, dict(status='rejected', reason='too_few_cells', cells=len(cells_scene))
            rot, trans, diag = self._align(cells_scene, frame)
            self.rotation, self.translation = frozen(np.array(rot)), frozen(np.array(trans))
            cells = cells_scene @ rot + trans
            diag['cells'] = len(cells)
        self._before_fuse(cells, observation, diag)
        diag.update(self.stream.fuse(cells, clock, self.radius))
        self.valid_updates += 1
        self.version += 1
        self.last_frame, self.last_timestamp, self.last_clock = frame, ts, clock
        self.seen = self.seen | {key}
        diag.update(status='accepted', active=len(self.stream), confirmed=int(self.stream.confirmed.sum()),
                    gate=self.gate())
        return True, diag

    def _align(self, cells_scene, frame):
        cfg, r = self.config, self.radius
        memory = self._alignment_points()
        tree = cKDTree(memory)
        local = [cfg.local_correspondence * r]
        # 1) Camera path: previous scene->object transform, refined locally.
        rot, trans = icp(cells_scene, memory, tree, self.rotation, self.translation, local, cfg.icp_iterations)
        f_cam, rms_cam = overlap(cells_scene @ rot + trans, tree, r)
        diag = dict(f_camera=f_cam, rms_camera=rms_cam)
        if f_cam >= cfg.tau:
            diag.update(path='camera', f=f_cam, rms=rms_cam)
            return rot, trans, diag
        # 2) Global search; the camera candidate competes and wins ties.
        rng = np.random.default_rng((cfg.seed, frame))
        coarse = cells_scene
        if len(coarse) > cfg.global_coarse_cells:
            coarse = cells_scene[np.sort(rng.choice(len(cells_scene), cfg.global_coarse_cells, replace=False))]
        center_m = memory.mean(0)
        spread = float(np.sqrt(np.mean(np.sum((memory - center_m) ** 2, 1))))
        schedule, level = [], max(spread, 4 * cfg.local_correspondence * r)
        while level > cfg.local_correspondence * r:
            schedule.append(level)
            level /= 2
        schedule.append(cfg.local_correspondence * r)
        center_v = coarse.mean(0)
        candidates = []
        for g in Rotation.create_group(cfg.global_rotations).as_matrix():
            g = g.T  # row-vector convention; the group is closed under transposition
            t0 = center_m - center_v @ g
            gr, gt = icp(coarse, memory, tree, g, t0, schedule, max(5, cfg.icp_iterations // 3))
            f, rms = overlap(coarse @ gr + gt, tree, r)
            candidates.append((f, -rms, gr, gt))
        candidates.sort(key=lambda c: (c[0], c[1]), reverse=True)
        best = (f_cam, -rms_cam, rot, trans, 'camera')
        for f0, _, gr, gt in candidates[:cfg.global_refine_top]:
            gr, gt = icp(cells_scene, memory, tree, gr, gt, local, cfg.icp_iterations)
            f, rms = overlap(cells_scene @ gr + gt, tree, r)
            if (f, -rms) > (best[0], best[1]):   # strict: the camera candidate wins ties
                best = (f, -rms, gr, gt, 'global')
        f, neg_rms, rot, trans, chosen = best
        angle = float(np.degrees(np.arccos(np.clip((np.trace(self.rotation.T @ rot) - 1) / 2, -1, 1))))
        diag.update(path='global', chosen=chosen, f=f, rms=-neg_rms, rotation_change_deg=angle,
                    candidates=len(candidates))
        return rot, trans, diag


def strength_recency_selection(memory, fraction=0.5, timestamp=None):
    """Points in the top `fraction` of: rank(decayed weight) + rank(recency).

    Recency = -(time since the point was last reinforced). Ranks (percentiles) make
    weight and time commensurable. Development rule requested by Marco (26 Nov).
    Returns a boolean mask over memory.stream.centers.
    """
    s = memory.stream
    if s is None or not len(s):
        return np.empty(0, bool)
    t = getattr(memory, 'last_clock', memory.last_timestamp) if timestamp is None else timestamp
    def percentile(values):
        order = np.argsort(np.argsort(values, kind='stable'), kind='stable')
        return order / max(1, len(values) - 1)
    score = percentile(s.decayed_weights(t)) + percentile(-(t - s.last_seen))
    k = int(np.ceil(fraction * len(score)))
    mask = np.zeros(len(score), bool)
    mask[np.argsort(-score, kind='stable')[:k]] = True
    return mask


# ------------------------------------------------------- FrameCoordinator adapter

class PointMemoryUpdater:
    """Pure geometry_updater for frame_coordinator.FrameCoordinator.

    The coordinator passes the pre-frame state (detached copy) and keeps only
    accepted proposals; rejections and errors preserve the previous memory.
    """
    supports_deferred_reconstruction = False   # no SuperFlex in the memory (D17)

    def __init__(self, config=PointMemoryConfig()):
        if not isinstance(config, PointMemoryConfig):
            raise TypeError('PointMemoryConfig required')
        self.config = config

    def __call__(self, context):
        from frame_coordinator import GeometryDecision
        o = context.observation
        if (getattr(o, 'key', None) != context.observation_key or getattr(o, 'frame', None) != context.frame_index
                or str(context.representation).endswith('_superflex')):
            raise ValueError('Observation/context mismatch or SuperFlex representation')
        prior = context.previous
        if prior is None:
            memory = PointShapeMemory(context.video, context.track_id, self.config)
        else:
            memory = deepcopy(prior['value'])
            if (not isinstance(memory, PointShapeMemory) or memory.video != context.video
                    or memory.track_id != str(context.track_id) or memory.config != self.config
                    or memory.version != prior['version']):
                raise ValueError('Point memory scope/config/version mismatch')
        accepted, diagnostics = memory.update(o)
        if not accepted:
            return GeometryDecision(False, reasons=(diagnostics['reason'],), diagnostics=diagnostics)
        return GeometryDecision(True, memory, diagnostics=diagnostics)
