"""Configurazione versionata: valori di base, file YAML e override espliciti.

La configurazione effettiva è salvata nella run; ogni sezione registra la parte pertinente.
I parametri costanti del descrittore e del banco sono documentati nel metodo e nei moduli
che li implementano; non tutte le costanti del metodo sono opzioni del file YAML.
"""
import copy
import hashlib
import json
import math
from pathlib import Path

import yaml

SECTIONS = ('ingressi', 'profondita', 'scala', 'nuvole', 'whareformer', 'memoria', 'correzione', 'tracking',
            'valutazione', 'figure', 'tavole')

# Varianti della memoria a punti (stesse definizioni di replay_memory_variants.VARIANTS e del job esteso).
# 'uscita' sceglie il descrittore pubblicato per la track: la memoria fusa o le alternative senza fusione.
MEMORY_PRESETS = {
    'riferimento': {},
    'tau_0.95': dict(tau=0.95),
    'conferma_3s': dict(confirm_after=3.0),
    'frame_oggetto_y60': dict(clock='object_frames', decay_rate=1 / 60, confirm_after=180.0),
    'frame_oggetto_y180': dict(clock='object_frames', decay_rate=1 / 180, confirm_after=180.0),
    'frame_oggetto_y360': dict(clock='object_frames', decay_rate=1 / 360, confirm_after=180.0),
    'tau_0.95_frame_oggetto_y60': dict(tau=0.95, clock='object_frames', decay_rate=1 / 60, confirm_after=180.0),
}
OUTPUTS = ('memoria', 'ultima_vista', 'banco_viste', 'banco_recente')

DEFAULTS = {
    'run': {'nome': None, 'cartella': 'runs', 'riusa': {}},   # riusa: {sezione: cartella di un'altra run}
    'video': {'id': None, 'frame_finale': None, 'orizzonte_valutazione': None},
    'ingressi': {'bundle': None, 'nuvole_allineate': [], 'nuvole_blocchi': None, 'rclone': 'rclone',
                 # bundle da costruire dalle feature ufficiali (se ingressi.bundle è vuoto)
                 'feature_ufficiali': None, 'checkpoint': None, 'config_whareformer': None, 'sorgente_whareformer': None,
                 'fps': 60},
    'sezioni': {'ingressi': True, 'profondita': False, 'scala': False, 'nuvole': False, 'whareformer': True,
                'memoria': True, 'tracking': False, 'correzione': False, 'valutazione': True, 'figure': True,
                'tavole': False},
    'memoria': {'variante': 'riferimento', 'parametri': {}, 'uscita': 'banco_viste',     # D23, 28 nov
                'accettazione': 'leggera'},
    'tracking': {'modalita': 'diagnostica', 'peso': 0.0, 'distanza_neutra': 0.0, 'seme': 1311,
                 'calibrazione': 'b_e_w',
                 'thread_torch': 4, 'esegui_w0': True, 'verifica_w0': False, 'istantanee': True,
                 'aggiornamenti_istantanee': [50, 100, 200, 300, 500, 800, 1200], 'max_punti_istantanea': 100000},
    'valutazione': {'ri_identificazione_secondi': 2.0, 'bootstrap': 2000, 'seme': 20261127,
                    'sorgente': 'memoria', 'frame_inizio_test': None, 'blocco_inizio_test': None},
    'produzione': {'impostazioni': None, 'blocchi': None, 'python_prepara': None,     # «profondita» (settings.json)
                   'mesh': None, 'profondita_da_drive': None, 'python_scala': None,   # «scala» (+ sorgente Whareformer)
                   'task': None, 'alpha_beta': [], 'drive_base': None, 'drive_dest': None,  # «nuvole»
                   'archivi_locali': None, 'profondita_locale': False, 'processi': 6, 'verifica_common': True},
    'correzione': {'frame_fine_addestramento': None, 'regolarizzazione': 0.001},   # D24; default: inizio del test
    'figure': {'confronta': {}},                                            # {etichetta: cartella di un'altra run}
    'tavole': {},
}


def merge(base, extra, path=''):
    out = copy.deepcopy(base)
    for k, v in (extra or {}).items():
        if k not in out:
            raise ValueError(f'Chiave di configurazione sconosciuta: {path}{k}')
        if isinstance(out[k], dict) and k not in ('parametri', 'riusa', 'confronta'):
            if not isinstance(v, dict):
                raise ValueError(f'{path}{k} deve essere una sezione')
            out[k] = merge(out[k], v, f'{path}{k}.')
        else:
            out[k] = copy.deepcopy(v)
    return out


def parse_override(text):
    """'sezione.chiave=valore' (valore in YAML: on/off, numeri, liste)."""
    if '=' not in text:
        raise ValueError(f'Modifica non valida: {text} (atteso chiave.sottochiave=valore)')
    key, value = text.split('=', 1)
    node = out = {}
    parts = key.strip().split('.')
    for p in parts[:-1]:
        node[p] = {}
        node = node[p]
    node[parts[-1]] = yaml.safe_load(value)
    return out


def load(path=None, overrides=()):
    cfg = copy.deepcopy(DEFAULTS)
    if path is not None:
        cfg = merge(cfg, yaml.safe_load(Path(path).read_text(encoding='utf-8')) or {})
    for o in overrides:
        cfg = merge(cfg, parse_override(o))
    validate(cfg)
    return cfg


def validate(cfg):
    if not cfg['run']['nome'] or not cfg['video']['id']:
        raise ValueError('Servono run.nome e video.id')
    for s in SECTIONS:
        if not isinstance(cfg['sezioni'][s], bool):
            raise ValueError(f'sezioni.{s} deve essere on/off')
    m = cfg['memoria']
    if m['variante'] not in MEMORY_PRESETS and m['variante'] != 'personalizzata':
        raise ValueError(f"memoria.variante sconosciuta: {m['variante']} (note: {sorted(MEMORY_PRESETS)} o 'personalizzata')")
    if m['accettazione'] not in ('leggera', 'completa'):
        raise ValueError("memoria.accettazione: 'leggera' o 'completa'")
    if m['uscita'] == 'memoria' and m['accettazione'] != 'completa':
        raise ValueError("L'uscita 'memoria' (forma fusa) richiede memoria.accettazione = completa")
    if cfg['valutazione']['sorgente'] not in ('memoria', 'tracking'):
        raise ValueError("valutazione.sorgente: 'memoria' o 'tracking'")
    if m['uscita'] not in OUTPUTS:
        raise ValueError(f'memoria.uscita deve essere una di {OUTPUTS}')
    t = cfg['tracking']
    if t['calibrazione'] not in ('b_e_w', 'solo_b'):
        raise ValueError('tracking.calibrazione: b_e_w o solo_b')
    start = cfg['valutazione']['frame_inizio_test']
    end = cfg['correzione']['frame_fine_addestramento']
    for key, value in (('frame_inizio_test', start), ('frame_fine_addestramento', end),
                       ('blocco_inizio_test', cfg['valutazione']['blocco_inizio_test'])):
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError(f'{key}: atteso intero non negativo')
    if start is not None and end is not None and end > start:
        raise ValueError('Addestramento e test non possono sovrapporsi')
    if type(cfg['valutazione']['bootstrap']) is not int or cfg['valutazione']['bootstrap'] < 1:
        raise ValueError('bootstrap deve essere un intero positivo')
    if not math.isfinite(cfg['correzione']['regolarizzazione']) or cfg['correzione']['regolarizzazione'] < 0:
        raise ValueError('Regolarizzazione non negativa richiesta')
    if t['modalita'] not in ('diagnostica', 'attiva'):
        raise ValueError("tracking.modalita: 'diagnostica' o 'attiva'")
    if t['modalita'] == 'diagnostica' and (t['peso'] or t['distanza_neutra']):
        raise ValueError('In modalità diagnostica peso e distanza neutra devono essere 0')
    if t['peso'] == 'auto' and t['modalita'] != 'attiva':
        raise ValueError("tracking.peso = auto (parametri della sezione «correzione») richiede tracking.modalita = attiva")
    v = cfg['video']
    if (v['frame_finale'] is None) == (v['orizzonte_valutazione'] is None):
        raise ValueError('Indicare video.frame_finale (tratto iniziale) oppure video.orizzonte_valutazione (video intero)')
    return cfg


def memory_parameters(cfg):
    """Parametri effettivi della memoria: variante di partenza + eventuali modifiche esplicite."""
    m = cfg['memoria']
    params = dict(MEMORY_PRESETS.get(m['variante'], {}))
    params.update(m['parametri'] or {})
    return params


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()
