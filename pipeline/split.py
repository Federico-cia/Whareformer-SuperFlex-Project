"""Confine D22 derivato dal primo frame del blocco fissato prima del test."""
import copy
from .clouds import open_clouds
from .config import validate


def resolve_split(cfg):
    cfg = copy.deepcopy(cfg)
    c = cfg['valutazione']
    if c['frame_inizio_test'] is None and c.get('blocco_inizio_test') is not None:
        clouds = open_clouds(cfg)
        try:
            block = f"{c['blocco_inizio_test']:04d}"
            if not hasattr(clouds, 'blocks') or block not in clouds.blocks:
                raise SystemExit(f'STOP: blocco di test {block} assente; fornire gli intermedi o frame_inizio_test esplicito')
            clouds._load(block)
            c['frame_inizio_test'] = clouds.loaded[block]['min_frame']
        finally:
            clouds.close()
    if cfg['sezioni']['correzione'] and c['frame_inizio_test'] is None:
        raise SystemExit('STOP: la calibrazione richiede frame_inizio_test o blocco_inizio_test prima del calcolo')
    return validate(cfg)
