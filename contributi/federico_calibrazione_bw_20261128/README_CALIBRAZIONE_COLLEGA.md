# Consegna dati b/w P01_01 — Whareformer / SuperFlex

Questo archivio contiene **uno script di stima ricostruito indipendentemente** dai risultati e dalle 66 righe oracle esportate il 22 novembre 2026. **NON e' il codice originale usato nel job HPC.** Non include il codice originale di estrazione logits dal checkpoint/LMDB: quel sorgente va recuperato nel workspace HPC `~/shape_calibration/` se ancora presente.

## Esecuzione

Prerequisiti: Python, numpy, scipy.

```bash
python reconstructed_fit_bw.py P01_01_moge_superflex_oracle_rows.jsonl
python reconstructed_fit_bw.py P01_01_da_raw_superflex_oracle_rows.jsonl
```

### Parametri di riferimento pubblicati (sviluppo solo P01_01)

| Ramo | b originale | w originale | b ricostruito | w ricostruito |
|---|---:|---:|---:|---:|
| MoGE SuperFlex | 1.282405469 | 0.700344187 | 1.282406693 | 0.700361593 |
| DA raw SuperFlex | 1.440272295 | 3.456356987 | 1.440272063 | 3.456351097 |

Le piccole differenze sono compatibili con dettagli numerici dell'ottimizzazione. Il codice qui riproduce la stessa metodologia e le metriche entro la precisione di interesse, ma **non la riproducibilita' bit-a-bit** dello script originale.

## Metodo

- 66 righe oracle `P01_01`, ordinate cronologicamente: 53 training, 13 validation.
- Logit originali e label gia' estratti dal checkpoint e da LMDB; geometria valida solo dove `distances[j]` non e' null.
- Correzione: `logit'[j] = logit[j] + valid[j] * (b - w*d[j])`; New Track non corretto direttamente.
- Si minimizza CE softmax **media** + `0.001 * (b**2 + scaled_w**2)`.
- `scaled_w = w * median(positive_train_distances)`.
- SciPy `minimize(method='L-BFGS-B')`, `scaled_w >= 0`.
- Bias-only confrontato con baseline e forma+bias.
- I due modelli neurali non vengono riaddestrati.

## Limiti IMPORTANTI

1. Il codice di costruzione delle 66 righe (checkpoint + LMDB + memoria oracle + maschera geometria) **non e' in questo archivio**. Cercare su HPC: `~/shape_calibration/` e il vecchio pacchetto `Whareformer_bw_HPC_P01_01_private.zip`.
2. Le distanze sono dalle **mesh SuperFlex per singola osservazione**, con memoria FIFO 2, e non dalla memoria a punti del nuovo sistema. Dunque i vecchi `b/w` non si trasferiscono senza ricalibrazione.
3. P01_01 e' un esperimento di sviluppo: tutte le 66 righe erano gia' classificate correttamente con gli argmax originali. La lieve diminuzione di cross-entropy non e' miglioramento del tracking finale.
4. Non ho i numeri **esatti** delle versioni `python/numpy/scipy/torch` dell'ambiente HPC storico. Se quell'ambiente e' ancora disponibile, registrarli con:

```bash
conda activate whareformer_inspect
python -c "import sys,numpy,scipy,torch; print('Python',sys.version); print('numpy',numpy.__version__); print('scipy',scipy.__version__); print('torch',torch.__version__)"
```

5. Qui non e' presente una run confermata su P01_02 (ne' il suo W0 e le sue features complete). Verificarne la disponibilita' sui sistemi del team.
6. Non fare tuning sul video destinato al test finale.

## Provenienza

I JSON `*_bw_DEVELOPMENT.json` e il report originale sono inclusi senza modifiche nel pacchetto. Il `model_source_sha256` dichiarato nell'export e `ead5b997ca975eb97592efa3edcc2d070818cefbc00813e3eca42dbcdbdfdf94`; il checkpoint e `5b2e6692461f837ec662d0ac75a5f8c08e4fa9778e5c1b9833598cf90a58ee1d`.
