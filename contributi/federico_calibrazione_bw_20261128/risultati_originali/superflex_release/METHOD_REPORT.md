# Metodo e verifica dei dati: correzione dei logits Whareformer con le forme SuperFlex

**Progetto:** Deep Learning for Computer Vision — Whareformer × SuperFlex  
**Fase:** pilot SuperFlex P01_01 — codice + descrittori verificati, logits e coefficienti SuperFlex da stimare sul cluster.  
**Le metriche della calibrazione effettiva verranno scritte automaticamente dall'HPC in `report/SUPERFLEX_P01_01_PILOT_RESULTS.md`.**

## Obiettivo e modello

Dato il logit originale `z_ij` di Whareformer per l'osservazione `i` e la track candidata `j`, si propone una fusione *post-logit* senza alcun riaddestramento delle due reti:

\[
 z'_{ij}=z_{ij} + m_{ij}\,\big(b-w\,d_{ij}\big),\quad w\ge0.
\]

- `d_ij`: distanza D2/Wasserstein approssimata tra *descrittori delle superfici ricostruite da SuperFlex*, calcolata sulle viste passate della traccia.
- `m_ij`: 1 solo se osservazione e memoria della traccia hanno una geometria valida; 0 altrimenti.
- `New Track` (candidata indice 0) non viene corretto direttamente.
- Si apprendono due **scalari** `b,w` su label di associazione oracle; Whareformer e SuperFlex restano congelati.
- Controllo `solo b` indispensabile: un guadagno dovuto a un bias comune a tutte le track non dimostra il contributo della forma.

## Fonti dei dati e verifiche eseguite

- Whareformer: manifest ufficiale P01_01 con **110.589 esempi** supervisionati e LMDB sul cluster; chiavi feature hash SHA-256 originali.
- Features originali Whareformer: app 256, posizione 3; hash verificati nel precedente pacchetto `Whareformer_bw_HPC_P01_01_private.zip`.
- Pacchetto geometrico nuovo: `compare200_superflex_meshes_v1.zip`, 299 osservazioni in 5 video, **890 mesh PLY** esistenti (non generate ex novo), 7 assenze documentate, verifica dell'archivio `passed`.
- Per il pilot P01_01: **71** osservazioni geometriche *già associate a feature originali* tramite un mapping distinto da `annotation_index` o track ID; tutte e 71 le mesh MoGE e DA corrispondenti sono presenti e il loro SHA-256 coincide con il manifest del repository e con l'indice del pacchetto.
- Mesh nelle coordinate camera proprie delle osservazioni. Non sono mesh accumulate o trasformate in un mondo comune. La metrica scelta è invariante a rotazioni e traslazioni e normalizza centro e scala RMS: NON dimostra l'accuratezza della scala fisica.
- Campionamento surface-uniform con `trimesh.sample.sample_surface`, `count=1024`, `seed=20261109`; normalizzazione centro + raggio RMS; descrittore D2 di 16.384 distanze inter-punto ordinate; distanza = media dei valori assoluti delle differenze D2.
- Le cache dei descrittori vengono fornite in un **pacchetto HPC privato**, e includono `verification.json` con hash della sorgente e dei dati. Nessuna mesh viene caricata su GitHub insieme al codice senza verificare le licenze.

## Baseline metodologica e allineamento temporale

1. Eseguire il modello originale Whareformer, congelato e in `eval()`, sui feature vector det + track candidate dell'oracle manifest; caricare questi vettori **direttamente dall'LMDB** e confrontare gli SHA-256.
2. Calcolare i descriptor dell'osservazione corrente, se disponibili, contro quelli delle **ultime due viste geometriche antecedenti** delle candidate oracle (minimo D2). Memoria aggiornata **dopo** l'assegnazione oracle. Nessuna geometria futura entra nel confronto.
3. Escludere gli esempi ambigui in cui le componenti di candidate collassano a una stessa identità; tutte le esclusioni e le assenze sono contate.
4. Per i campioni con almeno un confronto geometrico valido, stimare `b,w` minimizzando la negative log-likelihood softmax dell'associazione corretta con L2 sul bias e sul peso riscalato. Vincolo `w≥0`, algoritmo L-BFGS-B di SciPy. Ridimensionamento del peso con la mediana delle distanze positive di training, quindi riesportazione `w` nelle unità originali D2.
5. Confrontare (sullo stesso sottoinsieme) baseline `(b,w)=(0,0)`, bias-only e forma+intercetta. Presentare CE e accuratezza oracle, non spacciarle per IDF1/mPCL.

## Diagnosi descrittori SuperFlex prima dell'ottimizzazione (eseguita localmente)

Con la *memoria oracle causale* sulle 110.589 righe, **senza logits né calcolo di b,w**:

| Controllo | MoGE SuperFlex | DA grezzo SuperFlex |
|---|---:|---:|
| Query con geometria | 71 | 71 |
| Query con almeno una candidata geometrica | 70 | 70 |
| Coppie candidate geometriche | 557 | 557 |
| Query con geometria sulla candidata corretta | 57 | 57 |
| Query confrontabili target e rivali | 56 | 56 |
| Target con distanza inferiore al miglior rivale | **18/56** | **15/56** |
| Target con distanza superiore al miglior rivale | 38/56 | 41/56 |

Questa diagnosi suggerisce **separazione geometrica spesso poco discriminante con l'attuale D2 minimo**, ma è un insieme piccolo e selezionato: non è una prova negativa definitiva né una performance di tracking.

## Limiti scientifici e di implementazione

- Il manifest oracle usa candidate/track e memoria *teacher-forced* diverse dalle candidate reali del tracker che può sbagliare. Non congiungere manifest e candidate reali per indice.
- Le mesh SuperFlex sono *single-frame*, non ricostruzioni multivista della pipeline di accumulo: il pilot riguarda la **strada 1 (S-separata)**.
- Lo split di sviluppo 80/20 è **temporale all'interno di un solo video**; campioni correlati e memoria condivisa. Non consente valutazioni su video indipendenti.
- La copertura con geometria è sparsa; il fit su poche decine di esempi può essere instabile e generalizzare poco.
- D2 perde scala, e oggetti di stessa forma ma diversa identità possono risultare indistinguibili; assenza di allineamento rigido esplicito per D2 non significa assenza di controlli geometrici nell'altra pipeline di accumulo.
- Assenza di confronto con W0 su tracking completo (IDF1/mPCL), perché sul cluster attuale c'è solo il sorgente del modello inferenziale, non la completa installazione e i video di valutazione del tracker.
- Per training finale serve più di un video. Bisogna costruire corrispondenze verificate e geometrie per video disgiunti, non soltanto aumentare il numero di frame del medesimo video.

## Deliverable e riproducibilità

- `data/descriptor_cache_moge_superflex/`, `data/descriptor_cache_da_raw_superflex/` nel pacchetto **HPC privato**.
- Codice di rigenerazione cache `build_verified_superflex_cache.py`; file di verifica cache `verification.json`.
- Job riproducibile `run_superflex_P01_01.sbatch` che usa il pacchetto precedente e conserva `rows`, `export_report`, `fit`, `variant_config` per entrambe le sorgenti.
- Report con valori calcolati al termine: `report/SUPERFLEX_P01_01_PILOT_RESULTS.md`, e archivio `results/Whareformer_SuperFlex_b_w_P01_01_RESULTS.zip`.
- Il codice GitHub di accompagnamento va versionato SENZA checkpoint/LMDB/mesh pesanti; non confondere codice preparato o test locale con esecuzione HPC o incremento dimostrato del tracking.
