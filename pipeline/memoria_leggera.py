"""Accettazione leggera delle viste per il banco (D23): stesse condizioni di scarto della memoria a punti, senza
allineamento (ICP, ricerca globale) né fusione.

PointShapeMemory.update (D17) scarta una vista solo per problemi dell'ingresso: allineamento alla scena non valido,
meno di `minimum_cells` celle al lato cell_fraction*raggio (il raggio è fissato dalla prima vista accettata:
radius_multiplier * spaziatura mediana), spaziatura degenere. Una vista valida è sempre fusa. Qui si applicano le
stesse condizioni con le stesse funzioni (median_spacing, voxelize) e si contano le viste accettate per il gate.
"""
import math

import numpy as np


class LightMemory:
    def __init__(self, video, track_id, config):
        self.video, self.track_id, self.config = video, str(track_id), config
        self.radius, self.valid_updates, self.version = None, 0, 0
        self.last_frame, self.last_timestamp, self.seen = -1, -math.inf, set()

    @property
    def initialized(self):
        return self.radius is not None

    def gate(self):
        return int(self.valid_updates >= self.config.gate_frames)

    def update(self, observation):
        from point_memory import as_cloud, median_spacing, voxelize
        o, cfg = observation, self.config
        if (o.key in self.seen or o.frame <= self.last_frame or o.timestamp <= self.last_timestamp
                or getattr(o, 'source', 'da_aligned') != 'da_aligned'):
            raise ValueError('Causal, unique, scene-aligned observation required')
        if o.alignment_valid is not True:
            return False, dict(status='rejected', reason='alignment_invalid')
        points = as_cloud(o.world_points)
        if not np.isfinite(points).all():
            raise ValueError('Non-finite scene points')
        radius = self.radius
        if radius is None:
            if len(points) < cfg.minimum_cells:
                return False, dict(status='rejected', reason='too_few_cells', cells=0)
            spacing = median_spacing(points, cfg.spacing_queries, cfg.seed)
            if not math.isfinite(spacing) or spacing <= 0:
                return False, dict(status='rejected', reason='degenerate_spacing')
            radius = cfg.radius_multiplier * spacing
        cells = len(voxelize(points, cfg.cell_fraction * radius))
        if cells < cfg.minimum_cells:
            return False, dict(status='rejected', reason='too_few_cells', cells=cells)
        self.radius = radius
        self.valid_updates += 1; self.version += 1
        self.last_frame, self.last_timestamp = o.frame, o.timestamp
        self.seen.add(o.key)
        return True, dict(status='accepted', cells=cells, gate=self.gate())


class LightUpdater:
    """Come point_memory.PointMemoryUpdater (aggiornamento della geometria dentro FrameCoordinator), con LightMemory:
    stesse decisioni di accettazione, nessun allineamento né fusione."""
    supports_deferred_reconstruction = False

    def __init__(self, config):
        self.config = config

    def __call__(self, context):
        from copy import deepcopy
        from frame_coordinator import GeometryDecision
        o = context.observation
        if getattr(o, 'key', None) != context.observation_key or getattr(o, 'frame', None) != context.frame_index:
            raise ValueError('Observation/context mismatch')
        prior = context.previous
        memory = LightMemory(context.video, context.track_id, self.config) if prior is None else deepcopy(prior['value'])
        if not isinstance(memory, LightMemory) or memory.track_id != str(context.track_id) or memory.config != self.config:
            raise ValueError('Light memory scope/config mismatch')
        accepted, diagnostics = memory.update(o)
        if not accepted:
            return GeometryDecision(False, reasons=(diagnostics['reason'],), diagnostics=diagnostics)
        return GeometryDecision(True, memory, diagnostics=diagnostics)
