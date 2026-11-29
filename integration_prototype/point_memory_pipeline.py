"""Low-level point-memory adapter and descriptors for the live Whareformer tracker.

The fused-memory class below is a comparison path. The current pipeline specializes
its published representation into a view bank and uses lightweight admission; see
pipeline/sections/tracking.py and docs/METODO.md.

Signal B: D2 distance between the detection cloud and the output cloud of the
track's point memory, computed with the SAME functions as the existing D2 path
(as run_memory_grid.observed_query_feature, archived in archivio_codice/20261126_percorsi_superati: FPS 1024, RMS normalisation, sorted D2
on 16384 pairs; distance = mean absolute difference of sorted D2). Correction of
the original logits as in ShapeLogitAdapter: logit + w * (d0 - d), New Track
column unchanged. No correction when the track gate m = 0 or the detection has
no cloud. Track descriptors are published only after a frame is committed, so
every detection of frame t reads the memory as it was after frame t-1.

Diagnostic mode (w = 0) leaves the original logits, hence the associations,
identical to W0 while computing and exporting every distance.
"""
from copy import deepcopy

import numpy as np

from frame_coordinator import FrameCoordinator
from geometry_matcher import GeometryConfig, GeometryMatcher
from point_memory import PointMemoryConfig, PointMemoryUpdater
from shape_adapter import FusionConfig


def shape_feature(points):
    """Same descriptor as the existing D2 path (observed_query_feature)."""
    from scene_geometry import farthest_points
    from shape_tools.geometry import normalize_shape
    from shape_tools.metrics import descriptors
    p = np.asarray(points, float)
    sample = normalize_shape(p[farthest_points(p, 1024)])
    return (sample, *descriptors(sample))


def d2_distance(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.shape != b.shape:
        raise ValueError('D2 descriptors of different length')
    return float(np.mean(np.abs(a - b)))


class PointMemoryLogitAdapter:
    """Drop-in replacement of ShapeLogitAdapter for GeometryMatcher.geometry.

    Track side: one D2 descriptor per track, published from its point memory
    after each committed frame and only while the memory gate is 1.
    """

    def __init__(self, video, fusion=FusionConfig()):
        if not video:
            raise ValueError('Video scope required')
        self.video, self.fusion = video, fusion
        self._tracks = {}          # track_id -> dict(version=..., d2=array)
        self._pending = False
        self._last_frame = -1

    def score(self, frame_index, observation_keys, features, track_ids, baseline_logits):
        if self._pending:
            raise RuntimeError('Commit or abort the pending frame first')
        keys, ids = list(observation_keys), [str(t) for t in track_ids]
        if (type(frame_index) is not int or frame_index <= self._last_frame or len(keys) != len(set(keys))
                or set(features) != set(keys) or len(ids) != len(set(ids))):
            raise ValueError('Causal frame, unique keys matching features and unique track ids required')
        original = np.asarray(baseline_logits)
        if (original.ndim != 2 or original.shape != (len(keys), len(ids) + 1)
                or original.dtype.kind != 'f' or not np.isfinite(original).all()):
            raise ValueError('Finite floating logits with columns [New Track, track_ids] required')
        distances = np.full((len(keys), len(ids)), np.nan)
        evidence = {}
        for i, key in enumerate(keys):
            feature = features[key]
            if feature is None:
                continue
            d2 = np.asarray(feature[1], float)
            for j, tid in enumerate(ids):
                entry = self._tracks.get(tid)
                if entry is None:
                    continue
                distances[i, j] = d2_distance(d2, entry['d2'])
                evidence[key, tid] = entry['version']
        valid = np.isfinite(distances)
        corrected = original.copy()
        if (self.fusion.weight or self.fusion.bias) and valid.any():
            existing = corrected[:, 1:]
            values = existing[valid].astype(np.float64) + self.fusion.bias + self.fusion.weight * (self.fusion.neutral_distance - distances[valid])
            if not np.isfinite(values).all():
                raise ValueError('Nonfinite corrected logits')
            existing[valid] = values
        self._pending = (frame_index, set(keys))
        return dict(logits=corrected, observation_keys=keys, track_ids=ids,
                    distances=distances, valid=valid, evidence=evidence)

    def commit(self, associations):
        if not self._pending:
            raise RuntimeError('Score the current frame before committing')
        frame, keys = self._pending
        tracks = list(associations.values())
        if any(k not in keys for k in associations) or len(tracks) != len(set(tracks)):
            raise ValueError('One-to-one associations of current observations required')
        self._last_frame = frame
        self._pending = False

    def abort(self):
        self._pending = False

    def publish(self, frame_index, published):
        """After the frame commit: track_id -> (version, feature tuple)."""
        if self._pending:
            raise RuntimeError('Commit the frame before publishing track descriptors')
        if frame_index != self._last_frame:
            raise ValueError('Publish only for the frame just committed')
        for tid, (version, feature) in published.items():
            self._tracks[str(tid)] = dict(version=version, d2=np.asarray(feature[1], float).copy(), frame=frame_index)

    def snapshot(self):
        return {t: dict(version=e['version'], frame=e['frame']) for t, e in self._tracks.items()}

    def reconstruction_snapshot(self):
        return {}


class PointMemoryPipeline:
    """Original tracker + GeometryMatcher(point-memory adapter) + PointMemoryUpdater."""

    def __init__(self, tracker, video, matcher_config, memory_config=PointMemoryConfig()):
        if matcher_config.representation != 'da_raw_points':
            raise ValueError("DA-aligned points use the existing name 'da_raw_points'")
        if matcher_config.mode == 'disabled' or matcher_config.metric != 'd2':
            raise ValueError('Use diagnostic or active mode with the D2 metric')
        baseline = tracker.matcher
        if isinstance(baseline, GeometryMatcher):
            if baseline.snapshot() or baseline._context is not None or baseline._pending:
                raise ValueError('Use a fresh tracker/matcher')
            baseline = baseline.baseline
        if tracker.tracks:
            raise ValueError('Use a fresh tracker')
        matcher = GeometryMatcher(baseline, video, matcher_config)
        matcher.geometry = PointMemoryLogitAdapter(video, FusionConfig(matcher_config.weight,
                                                                       matcher_config.neutral_distance, matcher_config.bias))
        tracker.matcher = matcher
        self.matcher, self.video = matcher, video
        self.coordinator = FrameCoordinator(tracker, PointMemoryUpdater(memory_config))

    def step(self, detections, metadata, observation_keys, query_features, scene_observations):
        """One frame. Returns the coordinator result plus the matcher evidence of this frame."""
        result = self.coordinator.step(detections, metadata, observation_keys, query_features, scene_observations)
        score = deepcopy(self.matcher.last_score)
        logits = None if self.matcher.last_logits is None else self.matcher.last_logits.copy()
        published, unpublished = {}, {}
        for event in result['updates']:
            if event['status'] != 'accepted':
                continue
            tid = event['track_id']
            memory = result['after']['geometry'][tid]['value']
            if not memory.gate():
                continue
            try:
                published[tid] = (f'{tid}@{memory.version}', shape_feature(memory.output_points()))
            except ValueError as error:
                # Degenerate output cloud: keep the previous descriptor (or none) for this track.
                unpublished[tid] = f'{type(error).__name__}: {error}'
        self.matcher.geometry.publish(metadata['frame_idx'], published)
        result['matcher_score'] = score
        result['original_logits'] = logits
        result['published'] = sorted(published)
        result['unpublished'] = unpublished
        return result

    def snapshot(self):
        return self.coordinator.snapshot()
