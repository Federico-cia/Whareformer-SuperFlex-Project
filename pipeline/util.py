"""Funzioni comuni: percorsi del progetto, hash, accesso ai moduli già verificati di integration_prototype."""
import hashlib
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # radice del progetto (cartella che contiene pipeline/)
PROTOTYPE = ROOT / 'integration_prototype'
SHAPE_TOOLS = ROOT / 'SuperFlex' / 'src'           # shape_tools nel repository; nel pacchetto HPC sta nella radice


def print_report(text):
    """Stampa anche su terminali legacy; il resoconto su file resta UTF-8 integrale."""
    encoding = getattr(sys.stdout, 'encoding', None) or 'utf-8'
    print(text.encode(encoding, errors='backslashreplace').decode(encoding), flush=True)


def python_paths():
    """Percorsi da dare ai processi figli: radice, integration_prototype e, se presente, SuperFlex/src."""
    paths = [ROOT, PROTOTYPE]
    if not (ROOT / 'shape_tools').is_dir() and (SHAPE_TOOLS / 'shape_tools').is_dir():
        paths.append(SHAPE_TOOLS)
    return [str(p) for p in paths]


def use_prototype():
    """I moduli scientifici verificati restano in integration_prototype finché la prova di equivalenza non passa."""
    for p in reversed(python_paths()[1:]):
        if p not in sys.path:
            sys.path.insert(0, p)


def hash_file(path, block=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(block), b''):
            h.update(b)
    return h.hexdigest()


def hash_modules(*names):
    """Hash dei file sorgente usati da una sezione (pipeline/ e integration_prototype/)."""
    out = {}
    for n in names:
        for base in (ROOT / 'pipeline', ROOT / 'pipeline' / 'sections', PROTOTYPE):
            p = base / n
            if p.exists():
                out[str(p.relative_to(ROOT))] = hash_file(p)
                break
        else:
            raise FileNotFoundError(n)
    return out


def resolve(path):
    """Percorsi della configurazione: assoluti (anche con ~ o $VARIABILI), oppure relativi alla radice del progetto."""
    p = Path(os.path.expanduser(os.path.expandvars(str(path))))
    return p if p.is_absolute() else ROOT / p


def section_dir(cfg, run_dir, name):
    """Cartella dei prodotti di una sezione: quella della run, o quella di un'altra run indicata in run.riusa."""
    other = (cfg['run'].get('riusa') or {}).get(name)
    return (resolve(other) / name) if other else (run_dir / name)


def bundle_dir(cfg, run_dir):
    """Bundle di Whareformer: quello indicato in ingressi.bundle, oppure quello costruito dalla sezione «ingressi»."""
    if cfg['ingressi'].get('bundle'):
        return resolve(cfg['ingressi']['bundle'])
    return section_dir(cfg, run_dir, 'ingressi') / 'bundle'
