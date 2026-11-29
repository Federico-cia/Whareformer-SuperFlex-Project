# Contributo di Federico: calibrazione b/w dei logit di Whareformer (ricevuto il 28 novembre 2026)

**Ruolo attuale:** soltanto le funzioni `fit` e `ce` di `reconstructed_fit_bw.py` sono riusate dalla
[pipeline corrente](../../pipeline/README.md). Le 66 righe oracle e i report del 22 novembre sono risultati
storici del pilota, non il training o il test della memoria definitiva.

Materiale inviato da Federico, **conservato senza modifiche**:

- `reconstructed_fit_bw.py`, `README_CALIBRAZIONE_COLLEGA.md`: stimatore di b e w (cross-entropy softmax media +
  L2 0,001 su b e su w riscalato con la mediana delle distanze positive di addestramento, L-BFGS-B, w ≥ 0).
  **Ricostruito da Federico dopo il job HPC originale, non è il codice originale** (dichiarato da lui). Verificato il
  28 novembre: sulle sue 66 righe ridà b e w e le cross-entropy pubblicate (MoGE b = 1,282407, w = 0,700362;
  DA b = 1,440272, w = 3,456351; originali 1,282405/0,700344 e 1,440272/3,456357).
- `P01_01_*_oracle_rows.jsonl`, `*_bw_DEVELOPMENT.json`, `*_export_report.json`, `SUPERFLEX_P01_01_PILOT_RESULTS.md`
  e `risultati_originali/` (zip `Whareformer_SuperFlex_b_w_P01_01_RESULTS`): righe oracle, risultati e metodo del 22 novembre.
  Nel repository manca solo `risultati_originali/superflex_release/README_HPC.md` (istruzioni di invio sul suo
  account HPC, con dati personali): resta nella cartella locale.

Non incluso (rimasto sull'HPC di Federico): il codice che costruisce le righe oracle dal checkpoint e dall'LMDB, e le
versioni dell'ambiente originale. La pipeline (`pipeline/sections/correzione.py`) usa le funzioni `fit` e `ce` di
questo file così come sono, su righe costruite dall'export della memoria definitiva, con target di sviluppo/test separati come nel [protocollo](../../pipeline/PROTOCOLLO_VALUTAZIONE.md).
