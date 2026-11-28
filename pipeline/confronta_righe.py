"""Collaudo: le righe di due file JSONL per frame coincidono fino a un frame dato (confronto testuale esatto).

Uso: python -m pipeline.confronta_righe RIFERIMENTO.jsonl NUOVO.jsonl --fino-a 5300
"""
import argparse
import json
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('riferimento'); ap.add_argument('nuovo'); ap.add_argument('--fino-a', type=int, required=True)
    a = ap.parse_args()
    ref = [l for l in open(a.riferimento, encoding='utf-8') if json.loads(l)['frame_index'] <= a.fino_a]
    new = open(a.nuovo, encoding='utf-8').read().splitlines(keepends=True)
    diff = [i for i, (x, y) in enumerate(zip(ref, new)) if x != y]
    ok = len(ref) == len(new) and not diff
    print(json.dumps(dict(riferimento=a.riferimento, nuovo=a.nuovo, righe_riferimento=len(ref), righe_nuovo=len(new),
                          righe_diverse=len(diff), prima_diversa=diff[0] if diff else None, identici=ok)), flush=True)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
