"""Orchestrazione delle sezioni e verifica della provenienza prima del riuso.

Prodotti e ricevute sono registrati in runs/<nome>/<sezione>/; gli stadi di produzione
possono usare anche il task esterno esplicitamente configurato. Ogni sezione completata
scrive FATTO.json con prodotti, configurazione, sorgenti, ambiente e dipendenze.
Il riuso verifica ricorsivamente questi contenuti, comprese le firme degli input esterni.
Le sezioni spente possono servire alle altre soltanto con ricevute compatibili.
`--rifai` conserva la cartella precedente. `--controlla` pianifica senza scrivere file.
"""
import importlib
import json
import platform
import importlib.metadata
import sys
import time
from pathlib import Path

from . import config as C
from .util import hash_file, resolve, section_dir

ORDER = C.SECTIONS


def versions():
    out = dict(python=platform.python_version())
    for name in ('numpy', 'scipy', 'torch', 'PyYAML', 'motmetrics', 'pandas', 'trimesh', 'Pillow', 'matplotlib'):
        try:
            out[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            out[name] = None
    return out


def code_signature(module):
    from .util import ROOT, PROTOTYPE, SHAPE_TOOLS
    # Includere anche i moduli transitivi: una lista locale incompleta non certifica il codice eseguito.
    paths = set()
    for root in (ROOT / 'pipeline', PROTOTYPE, SHAPE_TOOLS / 'shape_tools', ROOT / 'shape_tools'):
        if root.exists():
            paths.update(p for p in root.rglob('*.py') if 'tests' not in p.parts and not p.name.startswith('test_'))
    out = {str(p.relative_to(ROOT)): hash_file(p) for p in sorted(paths)}
    out.update(module.code_hashes())
    return out


def requirements(module, cfg):
    r = getattr(module, 'RICHIEDE', ())
    return r(cfg) if callable(r) else r


def load_section(name):
    return importlib.import_module(f'pipeline.sections.{name}')


def verify_done(run_dir, name, cfg, module, base=None, stack=()):
    base = Path(base) if base is not None else section_dir(cfg, run_dir, name)
    key = str(base.resolve())
    if key in stack:
        raise SystemExit('STOP: dipendenza circolare nelle ricevute')
    done = base / 'FATTO.json'
    if not done.exists():
        raise SystemExit(f'STOP: servono i prodotti della sezione {name}, ma {done} non esiste')
    rec = json.loads(done.read_text(encoding='utf-8'))
    if rec.get('schema') != 2 or rec.get('codice') != code_signature(module):
        raise SystemExit(f'STOP: ricevuta precedente o codice cambiato per {name}; usare --rifai {name}')
    if rec.get('versioni') != versions():
        raise SystemExit(f'STOP: ambiente diverso per {name}; usare --rifai {name}')
    for rel, h in rec['prodotti'].items():
        p = (base / rel).resolve()
        if not p.is_relative_to(base.resolve()) or not p.is_file() or hash_file(p) != h:
            raise SystemExit(f'STOP: prodotto mancante o alterato: {p}')
    if rec['configurazione_sha256'] != C.digest(module.config_part(cfg)):
        raise SystemExit(f'STOP: configurazione diversa per {name}; usare --rifai {name}')
    needs = set(requirements(module, cfg)) - {name}
    if set(rec.get('dipende_da', {})) != needs:
        raise SystemExit(f'STOP: dipendenze diverse per {name}')
    for dep, h in rec.get('dipende_da', {}).items():
        # Una sezione riusata verifica i prodotti originali da cui fu costruita.
        dep_base = Path(rec['sorgenti_dipendenze'][dep]) if base.parent != run_dir else section_dir(cfg, run_dir, dep)
        marker = dep_base / 'FATTO.json'
        if not marker.exists() or hash_file(marker) != h:
            raise SystemExit(f'STOP: dipendenza {dep} cambiata per {name}')
        verify_done(run_dir, dep, cfg, load_section(dep), dep_base, stack + (key,))
    if hasattr(module, 'input_signature') and rec.get('input_esterni') != module.input_signature(cfg, base.parent):
        raise SystemExit(f'STOP: input esterni cambiati per {name}')
    return rec


def plan(cfg, run_dir, rifai):
    planned = set()
    for name in ORDER:
        if not cfg['sezioni'][name]:
            continue
        module = load_section(name)
        for dep in requirements(module, cfg):
            if dep not in planned:
                verify_done(run_dir, dep, cfg, load_section(dep))
        base = section_dir(cfg, run_dir, name)
        reused = name in cfg['run'].get('riusa', {})
        if reused or ((base / 'FATTO.json').exists() and name not in rifai and not (set(requirements(module, cfg)) & planned)):
            verify_done(run_dir, name, cfg, module)
            action = 'riusata/verificata'
        else:
            planned.add(name)
            action = 'da eseguire'
        print(json.dumps(dict(evento='controllo', sezione=name, esito=action)), flush=True)
    if cfg['valutazione'].get('blocco_inizio_test') is not None and cfg['valutazione']['frame_inizio_test'] is None:
        print('Confine test: ricavato dai metadati del blocco configurato prima di avviare il calcolo.')
    return run_dir


def run(cfg, rifai=(), solo_controllo=False):
    run_dir = (resolve(cfg['run']['cartella']) / cfg['run']['nome']).resolve()
    if solo_controllo:
        return plan(cfg, run_dir, rifai)
    from .split import resolve_split
    cfg = resolve_split(cfg)
    run_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime('%Y%m%dT%H%M%S')
    (run_dir / f'configurazione_{stamp}.json').write_text(json.dumps(cfg, indent=1), encoding='utf-8')
    log = (run_dir / 'registro.jsonl').open('a', encoding='utf-8')

    def note(**kw):
        kw['ora'] = time.strftime('%Y-%m-%dT%H:%M:%S')
        log.write(json.dumps(kw, default=str) + '\n'); log.flush()
        print(json.dumps(kw, default=str), flush=True)

    note(evento='inizio', run=str(run_dir), sezioni_accese=[s for s in ORDER if cfg['sezioni'][s]], versioni=versions())
    modules = {n: load_section(n) for n in ORDER}
    unavailable = [n for n in ORDER if cfg['sezioni'][n] and not getattr(modules[n], 'DISPONIBILE', True)]
    if unavailable:
        raise SystemExit(f'STOP: sezioni accese ma non ancora disponibili: {unavailable} (spegnerle con --imposta '
                         f'sezioni.<nome>=off)')
    for n in ORDER:
        if cfg['sezioni'][n] and getattr(modules[n], 'COLLAUDATA', True) is False:
            note(evento='attenzione', sezione=n, messaggio='sezione scritta ma non ancora collaudata')
    results = {}
    for name in ORDER:
        module = modules[name]
        if not cfg['sezioni'][name]:
            continue
        if name in (cfg['run'].get('riusa') or {}):
            results[name] = verify_done(run_dir, name, cfg, module)
            note(evento='sezione_riusata', sezione=name, da=cfg['run']['riusa'][name])
            continue
        needs = [n for n in requirements(module, cfg) if n != name]
        for n in needs:
            results[n] = verify_done(run_dir, n, cfg, modules[n])
        out = run_dir / name
        done = out / 'FATTO.json'
        if done.exists() and name not in rifai:
            results[name] = verify_done(run_dir, name, cfg, module)
            note(evento='sezione_gia_eseguita', sezione=name)
            continue
        if solo_controllo:
            note(evento='controllo', sezione=name, esito='da eseguire')
            continue
        if out.exists() and any(out.iterdir()):
            moved = out.with_name(f'{name}.precedente_{stamp}')
            out.rename(moved)
            note(evento='cartella_precedente_conservata', sezione=name, spostata_in=str(moved))
        out.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        note(evento='sezione_inizio', sezione=name)
        produced = module.esegui(cfg, run_dir, out)
        for n in needs:
            verify_done(run_dir, n, cfg, modules[n])
        rec = dict(schema=2, sezione=name, configurazione_sha256=C.digest(module.config_part(cfg)),
                   dipende_da={n: hash_file(section_dir(cfg, run_dir, n) / 'FATTO.json') for n in needs},
                   prodotti={rel: hash_file(out / rel) for rel in sorted(produced)},
                   sorgenti_dipendenze={n: str(section_dir(cfg, run_dir, n).resolve()) for n in needs},
                   secondi=round(time.time() - t0, 1), versioni=versions(), codice=code_signature(module))
        if hasattr(module, 'input_signature'):
            rec['input_esterni'] = module.input_signature(cfg, run_dir)
        done.write_text(json.dumps(rec, indent=1), encoding='utf-8')
        results[name] = rec
        note(evento='sezione_fine', sezione=name, secondi=rec['secondi'], prodotti=len(produced))
    note(evento='fine')
    log.close()
    return run_dir
