"""Orchestratore: esegue le sezioni accese, in ordine, nella cartella della run.

Regole:
- ogni sezione scrive solo in runs/<nome>/<sezione>/ e chiude con FATTO.json (hash dei file prodotti,
  hash della propria configurazione, versioni, durata);
- una sezione spenta non fa nulla, ma se una sezione accesa successiva ha bisogno dei suoi prodotti,
  questi devono esistere e corrispondere agli hash di FATTO.json, altrimenti la run si ferma;
- una sezione accesa che ha già un FATTO.json non viene rifatta, salvo --rifai <sezione>: in quel caso
  la cartella precedente viene rinominata (mai cancellata).
"""
import importlib
import json
import platform
import sys
import time
from pathlib import Path

from . import config as C
from .util import hash_file, resolve, section_dir

ORDER = C.SECTIONS


def versions():
    out = dict(python=platform.python_version())
    for m in ('numpy', 'scipy', 'torch', 'yaml'):
        try:
            out[m] = importlib.import_module(m).__version__
        except Exception:
            out[m] = None
    return out


def requirements(module, cfg):
    r = getattr(module, 'RICHIEDE', ())
    return r(cfg) if callable(r) else r


def load_section(name):
    return importlib.import_module(f'pipeline.sections.{name}')


def verify_done(run_dir, name, cfg, module):
    """Prodotti di una sezione già eseguita: esistono, corrispondono agli hash registrati, sono stati prodotti
    con la stessa configurazione e dagli stessi prodotti delle sezioni da cui dipende."""
    base = section_dir(cfg, run_dir, name)
    done = base / 'FATTO.json'
    if not done.exists():
        raise SystemExit(f'STOP: servono i prodotti della sezione {name}, ma {done} non esiste. Accenderla o '
                         'usare una run in cui è già stata eseguita.')
    rec = json.loads(done.read_text())
    for rel, h in rec['prodotti'].items():
        p = base / rel
        if not p.exists() or hash_file(p) != h:
            raise SystemExit(f'STOP: {p} manca o è diverso da quanto registrato in {done}')
    if rec['configurazione_sha256'] != C.digest(module.config_part(cfg)):
        raise SystemExit(f'STOP: la sezione {name} è stata eseguita con una configurazione diversa da quella attuale. '
                         f'Usare --rifai {name} oppure un altro run.nome')
    for dep, h in rec.get('dipende_da', {}).items():
        if base.parent == run_dir and hash_file(section_dir(cfg, run_dir, dep) / 'FATTO.json') != h:
            raise SystemExit(f'STOP: la sezione {name} è stata prodotta da una versione precedente di «{dep}»; '
                             f'usare --rifai {name}')
    return rec


def run(cfg, rifai=(), solo_controllo=False):
    run_dir = (resolve(cfg['run']['cartella']) / cfg['run']['nome']).resolve()
    run_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime('%Y%m%dT%H%M%S')
    (run_dir / f'configurazione_{stamp}.json').write_text(json.dumps(cfg, indent=1))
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
            if n not in results:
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
        rec = dict(sezione=name, configurazione_sha256=C.digest(module.config_part(cfg)),
                   dipende_da={n: hash_file(section_dir(cfg, run_dir, n) / 'FATTO.json') for n in needs},
                   prodotti={rel: hash_file(out / rel) for rel in sorted(produced)},
                   secondi=round(time.time() - t0, 1), versioni=versions(), codice=module.code_hashes())
        done.write_text(json.dumps(rec, indent=1))
        results[name] = rec
        note(evento='sezione_fine', sezione=name, secondi=rec['secondi'], prodotti=len(produced))
    note(evento='fine')
    log.close()
    return run_dir
