# Pipeline: memoria geometrica per Whareformer su EPIC-Kitchens

La pipeline è **modulare**: eseguita per intero va dai dati EPIC al risultato; ogni sezione si può anche eseguire
da sola, a patto di avere i suoi ingressi, e prevede intermedi di P01_01 per partire da sezioni successive. Per acquisizione e disponibilità effettiva vedere
[istruzioni dei dati](DATI_E_RIPRODUZIONE.md); gli output finali restano da acquisire.

```
python -m pipeline --config configs/p01_01.yaml                      # dagli intermedi pubblicati
python -m pipeline --config configs/esempio_video_nuovo.yaml         # da zero (RGB, VISOR, EPIC-Fields, feature ufficiali)
python -m pipeline --config configs/collaudo_monte.yaml              # da RGB su P01_01, con confronto (HPC, GPU)
python -m pipeline --config configs/p01_01.yaml --imposta sezioni.figure=off --imposta memoria.uscita=ultima_vista
python -m pipeline --config configs/p01_01.yaml --rifai valutazione  # rifà solo una sezione
python -m pipeline --config configs/p01_01.yaml --controlla          # mostra cosa farebbe
```

## Sezioni, ingressi e prodotti

| # | Sezione | Ingressi | Prodotti (intermedi pubblicati per P01_01) | Codice | Collaudo |
|---|---|---|---|---|---|
| 1 | `ingressi` | feature ufficiali di Whareformer (o bundle già pronto), checkpoint, sorgente | bundle (features.npz, frames.json, ...), inventario con hash | `prepara_bundle.py` | bundle di P01_01 ricostruito identico |
| 2 | `profondita` | RGB ufficiale, VISOR, mapping, EPIC-Fields, modello DA | task (osservazioni con maschera e camera, blocchi da 512), mappe Depth Anything (GPU) | `produzione_task.py` | prova sintetica; job GPU `collaudo_monte` contro la produzione |
| 3 | `scala` | mappe DA, maschere, mesh e pose EPIC-Fields | `alpha_beta/block_NNNN.jsonl` | `produzione_scala.py` | job `collaudo_monte` contro la catena |
| 4 | `nuvole` | mappe DA, maschere, alpha/beta | per blocco: nuvole DA complete allineate + campioni D2 | `produzione_nuvole.py` | prova sintetica; job HPC del 28 nov; `collaudo_monte` |
| 5 | `whareformer` | bundle | `W0.jsonl`, `whareformer.jsonl` (candidati, logit, associazioni) | `sections/whareformer.py` | identico alla run 794374 (tratto) |
| 6 | `memoria` | `whareformer.jsonl`, nuvole + campioni | `export_pm.jsonl` (distanza per coppia detection–track) | `sections/memoria.py` | identica al ciclo unico e alla run live |
| 7 | `correzione` | export della memoria | b, w di Federico (stima su sviluppo), valutazione sul test | `sections/correzione.py` + `contributi/federico_calibrazione_bw_20261128/` | stimatore verificato sulle 66 righe di Federico; prova su P01_01 |
| 8 | `tracking` | bundle, nuvole (b, w) | Whareformer con la geometria nel ciclo: diagnostica (= 5+6) o attiva (correzione applicata) | `sections/tracking.py` | identico al percorso modulare; attiva provata su un tratto |
| 9 | `valutazione` | W0, export, (tracking attivo) | IDF1/mPCL ufficiali (anche con correzione); track giusta al 1° posto (ri-identificazione, tutte), IC 95%, tutto e test | `sections/valutazione.py` | identica all'analisi 795639 |
| 10 | `figure` | valutazioni | grafici per poster e report | `sections/figure.py` | — |
| 11 | `tavole` | istantanee (memoria a punti completa) | una tavola per oggetto | `sections/tavole.py` | — |

**Memoria definitiva (D23)**: `memoria.uscita: banco_viste`, `memoria.accettazione: leggera` — ogni vista chiave
(≤ 1 ogni 0,5 s) accettata con le stesse condizioni della memoria a punti entra nel banco della track; distanza =
minima sul banco; nessun oblio. Le versioni precedenti restano selezionabili (`memoria.variante`,
`memoria.uscita: memoria | ultima_vista | banco_recente`, `memoria.accettazione: completa`), storia in
[STORIA_MEMORIA_GEOMETRICA.md](../context/memory/STORIA_MEMORIA_GEOMETRICA.md).

## Regole

- Ogni sezione scrive in `runs/<nome>/<sezione>/` e chiude con `FATTO.json`: hash dei prodotti, della propria
  configurazione, delle sezioni da cui dipende, del codice, versioni delle librerie.
- Una sezione spenta può servire alle successive solo se i suoi prodotti sono intatti e fatti **con la
  configurazione attuale**; altrimenti la run si ferma. `run.riusa: {sezione: cartella}` usa i prodotti
  (verificati) di un'altra run, per esempio Whareformer una volta per più memorie.
- Niente si cancella: `--rifai` rinomina la cartella precedente.

## Intermedi pubblicati (P01_01)

Drive `CV_Whareformer_SuperFlex/P01_01/`: `p01_full_enrichment_20261121_v1/02_profondita/da` (mappe DA per blocco),
`pipeline_intermedi_20261128/nuvole_da_source` (nuvole complete + campioni per blocco), alpha/beta nei blocchi;
output di Whareformer, export e valutazione della run finale (da caricare dopo la run). Per altri video: dati
EPIC-Kitchens-100, maschere VISOR, ricostruzioni EPIC-Fields e feature ufficiali di Whareformer (collegamenti nel
report), poi `configs/esempio_video_nuovo.yaml`.

## Collaudi

- P01_01 fino al frame 3600 (senza frigo): sezione `tracking` identica byte per byte a `run_point_memory_tracking.py`;
  percorso modulare `whareformer` + `memoria` identico alla sezione `tracking` (memoria fusa); banco con
  accettazione leggera identico al banco con memoria a punti completa; nuvole lette a blocchi (Drive/tar) identiche
  alle cartelle.
- Collaudo storico: valutazione identica all'analisi del job 795639 sull'export 794374 prima della correzione di pareggi/bootstrap.
- `configs/equivalenza_794374.yaml` (HPC, frame ≤ 5300): confronto con la run 794374.
- `python -m unittest discover -s pipeline/tests -t .`

## Limiti noti

C16: le nuvole DA della produzione P01_01 originale usano i pixel comuni a MoGE; la pipeline usa tutti i pixel DA.
Lo stimatore di b, w è la ricostruzione verificata di Federico, non il codice originale (lui lo dichiara). In modalità
diagnostica IDF1/mPCL coincidono con W0: la memoria si valuta come evidenza d'identità; l'effetto sul tracking si
misura con la correzione attiva. Divisione addestramento/test dentro P01_01 (D22), non su video diversi.

## Revisione del protocollo e del riuso (28 novembre)

[Protocollo completo](PROTOCOLLO_VALUTAZIONE.md): target del fit solo sullo sviluppo; IDF1 e mPCL anche sul test,
con storia pre-test conservata e confronti mPCL interamente nel test. La configurazione P01_01 determina il confine
dai metadati del blocco 119. Pareggi con credito frazionario, IC solo con supporto sufficiente. Le ricevute schema 2
verificano codice, ambiente, input esterni e dipendenze ricorsive; le precedenti devono essere rigenerate.

La correzione usa direttamente b − w*d, compreso w=0. Per l'ablation causale solo bias:
`--imposta tracking.calibrazione=solo_b --imposta run.nome=p01_01_solo_bias`.
I risultati storici restano invariati e non sono automaticamente risultati del protocollo corretto.
