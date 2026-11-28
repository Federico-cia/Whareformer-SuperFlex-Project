# Codice di integrazione geometrica nel tracking

Codice corrente del ciclo osservazione → confronto con la memoria → associazione → aggiornamento della memoria, attorno al tracker Whareformer originale (reti preaddestrate, non modificate). Direzione vigente: memoria geometrica **a punti** ([D16–D19](../context/memory/REGISTRO_DECISIONI.md)); dettagli in [POINT_MEMORY.md](POINT_MEMORY.md). **Nessun beneficio di tracking dimostrato finora.**

I percorsi superati (memoria opzione A e prototipo del punto 3, runner delle varianti del 14 novembre, campagna del 15 novembre, arricchimento oracle del 21 novembre) sono stati spostati il 26 novembre 2026 in archivio_codice/20261126_percorsi_superati, con test, documenti, README precedente e hash.

## Componenti

| Area | Moduli | Ruolo |
|---|---|---|
| Memoria a punti | `point_memory`, `visibility_memory` | Memoria per track (DenStream sui punti, allineamento, gate, uscita a nuvola); ramo con evidenza di visibilità per la ricostruzione (D19) |
| Memoria nel tracker | `point_memory_pipeline`, `run_point_memory_tracking`, `tracking_inputs` | Correzione dei logit con D2 detection → memoria (D18); run W0 + memoria su video reale con metriche ufficiali ed export; lettura di bundle, nuvole allineate e tracker originale |
| Diagnostica della memoria | `replay_point_memory`, `render_point_memory`, `replay_visibility_pan`, `build_superflex_memory_test` | Replay con identità oracolo, immagini delle istantanee, prova di visibilità su un oggetto, ingressi per SuperFlex sulla memoria |
| Tracker e valutazione | `geometry_matcher`, `shape_adapter`, `frame_coordinator`, `tracking_evaluation`, `validate_tracking_evaluator_hpc` | Matcher originale con aggancio sui logit, coordinamento causale del frame, IDF1/mPCL con il codice degli autori |
| Nuvole e SuperFlex | `scene_geometry`, `align_video_scene`, `build_aligned_fullres`, `audit_ammissione`, `prepare_observation_superflex`, `prepare_query_reconstructions`, `scene_superflex_worker`, `superflex_equivalence` | DA → coordinate scena (alpha/beta per frame), nuvole allineate a piena risoluzione, ingressi FPS e worker SuperFlex, controllo di equivalenza demo/produzione |
| Produzione dati P01 | `full_p01_enrichment`, `annotation_stream`, `full_video_enrichment`, `frontend_inputs` | Acquisizione RGB/maschere e geometria a blocchi su HPC, lettura in streaming delle annotazioni, produttore DA portabile, contratto della cache |
| Conservazione e Drive | `geometry_retention`, `retained_pipeline`, `migrate_geometry_retention`, `regenerate_geometry_block`, `validate_geometry_retention`, `drive_delivery`, `prepare_drive_delivery`, `bootstrap_drive_delivery` | Derivati compatti e rigenerabili ([guida](GEOMETRY_RETENTION.md)), consegne verificate su Drive |
| Dati per la correzione (punto 2) | `p01_correction_data`, `p01_correction_hook`, `export_p01_correction_geometry`, `finalize_p01_correction`, `verify_p01_correction_examples` | Ingressi portabili per il collega ([P01_CORRECTION_README.md](P01_CORRECTION_README.md), [P01_02](P01_02_PACKAGE_README.md)) |

`tracking_inputs.py` e `annotation_stream.py` contengono funzioni copiate senza modifiche da `run_memory_grid.py` e `hpc_campaign.py` (archiviati), così il codice corrente non dipende dall'archivio. `audit_ammissione.py --registrator` accetta ancora la cartella di un registratore esterno: quello storico è `cloud_memory.py` in archivio.

## Ambiente e test

Python 3.11 o successivo. Installare il nucleo geometrico e le dipendenze dei test:

```bash
python -m pip install -e './SuperFlex[images]'
python -m pip install -r integration_prototype/requirements-test.txt
```

Matcher e valutatore usano i metodi originali degli autori: predisporre il sorgente [Whareformer](https://github.com/jacobchalk/Whareformer) al commit `82dd349957e1f04f92a2979b4c92c2f3fed445c5` e indicarne la cartella `src`. L'integrazione con il coordinatore usa anche la consegna `shared_exports/p01_01_correction_v1`.

```bash
cd integration_prototype
WHAREFORMER_SRC=/percorso/Whareformer/src PYTHONPATH=../shared_exports/p01_01_correction_v1 python -m unittest discover -p 'test_*.py' -v
```

Esito del 26 novembre 2026: 14 file di test, tutti passati. I test IDF1 richiedono motmetrics: gli skip vanno riportati, non contati come successi. Con Python 3.10 falliscono i casi che usano `math.exp2` o `hashlib.file_digest` (disponibili da 3.11): è un limite dell'ambiente, non del codice.

## Esecuzione

Run del tracker con la memoria a punti (diagnostica a peso zero, che deve riprodurre W0, oppure attiva):

```bash
python integration_prototype/run_point_memory_tracking.py --bundle <bundle_verificato> --aligned <nuvole_allineate> --out <nuova_cartella> --evaluation-horizon 99135
```

`--final-frame N` limita la run a un prefisso diagnostico; `--mode active --weight W --neutral D0` attiva la correzione. Il bundle deve contenere input_manifest.json, feature, configurazione effettiva, checkpoint e original_src verificati, e non è distribuito con il codice. Sull'HPC usare i pacchetti di strumenti_hpc/memoria_punti_tracking, avviati da Marco. `evaluation_full_video.example.json` documenta l'orizzonte ufficiale 99135 di P01_01; per altri video leggere i metadati.
