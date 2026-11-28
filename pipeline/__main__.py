"""Uso:
  python -m pipeline --config configs/p01_01.yaml [--imposta sezioni.tavole=on ...] [--rifai tracking] [--controlla]

--imposta  modifica una voce della configurazione (ripetibile), per esempio:
           --imposta sezioni.tracking=off --imposta memoria.variante=tau_0.95
--rifai    riesegue una sezione già completata (la cartella precedente viene rinominata, non cancellata)
--controlla mostra cosa verrebbe eseguito e verifica i prodotti richiesti, senza calcolare nulla
"""
import argparse

from . import config as C
from .run import run


def main(argv=None):
    ap = argparse.ArgumentParser(prog='python -m pipeline', description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--config', required=True)
    ap.add_argument('--imposta', action='append', default=[], metavar='CHIAVE=VALORE')
    ap.add_argument('--rifai', action='append', default=[], choices=C.SECTIONS)
    ap.add_argument('--controlla', action='store_true')
    a = ap.parse_args(argv)
    cfg = C.load(a.config, a.imposta)
    run(cfg, rifai=tuple(a.rifai), solo_controllo=a.controlla)


if __name__ == '__main__':
    main()
