> **Documentazione della memoria fusa.** Questa pagina descrive il componente a punti e le sue verifiche.
> Il descrittore definitivo del progetto è il [banco di viste](../docs/METODO.md);
> la fusione completa resta supporto per ricostruzioni e confronti.

---

# Memoria geometrica a punti (`point_memory.py`)

Scritta da capo il 25 novembre 2026 secondo [D16/D17](../context/memory/REGISTRO_DECISIONI.md) e la specifica. Non riusa codice, interfacce o soglie dell'opzione A. SuperFlex non fa parte della memoria: l'uscita è una nuvola di punti.

## Componenti

| Oggetto | Ruolo |
|---|---|
| `PointMemoryConfig` | Tutti i parametri, espliciti: λ = 1e-3/s, mu = 10, r = 3 × spaziatura, griglia r/2, minimo 64 celle, τ = 0.5, gate 10, ICP locale 2r, 60 rotazioni globali. Valori di sviluppo, non tarati. |
| `PointStream` | DenStream sui punti: accoppiamento uno a uno (vicini più prossimi reciproci entro r), decadimento, conferma, pruning copiati da `FeatureDenStream` di Whareformer. |
| `PointShapeMemory` | Memoria di una track: inizializzazione, griglia, allineamento (posa della camera → ricerca globale), gate, uscita. `update()` atomico. |
| `PointMemoryUpdater` | Adattatore puro per `FrameCoordinator` (`geometry_updater`); rifiuta rappresentazioni `*_superflex`. |
| `replay_point_memory.py` | Replay diagnostico su nuvole reali con identità oracolo (non è una metrica di tracking), in parallelo per identità, con istantanee della memoria a istanti fissati e attorno alle ricerche globali. |
| `point_memory_pipeline.py` | Integrazione nel matcher (D18): `PointMemoryLogitAdapter` sostituisce `ShapeLogitAdapter` dentro `GeometryMatcher` (D2 detection → nuvola d'uscita della memoria, stesse funzioni del D2 esistente, nessuna correzione con gate 0 o senza nuvola, descrittori pubblicati solo dopo il commit del frame); `PointMemoryPipeline` collega tracker, coordinatore e memoria. Test in `test_point_memory_pipeline.py`. |
| `run_point_memory_tracking.py` | W0 + memoria su video reale, metriche ufficiali, controllo diagnostica = W0, export per il punto 2. Pacchetto HPC in strumenti_hpc/memoria_punti_tracking. |
| `render_point_memory.py` | Immagini delle istantanee: memoria da due viste (confermati/deboli) e vista fusa sovrapposta. Pacchetto HPC in strumenti_hpc/memoria_punti. |

## Ingresso e uscita

Ingresso: qualunque oggetto con `key`, `frame`, `timestamp` (secondi = frame/fps), `world_points` (nuvola DA allineata alla scena, piena risoluzione), `alignment_valid`, `source = 'da_aligned'`. Compatibile con `PointObservation` e con il vecchio `SceneObservation`. Una chiamata per frame associato, dopo l'assegnazione.

Uscita per il punto 2 (`output()`), proposta da confermare con Federico: `points_object` (confermati se esistono, altrimenti tutti gli attivi), `weights` decaduti, `confirmed`, `object_to_scene` (4×4, colonne), `gate` (m), `radius`, `version`, `selection`. `output_points('scene')` restituisce i punti in coordinate scena; `export(path)` scrive un NPZ senza sovrascrivere.

Esiti di `update()`: `(True, diagnostica)` oppure `(False, motivo)` solo per problemi d'ingresso (`alignment_invalid`, `too_few_cells`, `degenerate_spacing`); una vista valida viene sempre fusa. Diagnostica per aggiornamento: percorso (`init`/`camera`/`global`), `f_camera`, `f`, `rms`, candidato scelto e variazione di rotazione per la ricerca globale, celle, accoppiati/scartati/nuovi, pruning, punti attivi/confermati, gate, secondi.

## Test

`test_point_memory.py`, 18 test (eseguire da questa cartella; l'integrazione col coordinatore richiede `PYTHONPATH=../shared_exports/p01_01_correction_v1`, altrimenti viene saltata):

- griglia indipendente dalla densità; Kabsch/ICP; spaziatura su griglia regolare;
- regole di fusione (accoppiato/scartato/nuovo, al massimo +1 per vista, soglia di conferma);
- **equivalenza temporale con `FeatureDenStream` originale** (importato dal repository Whareformer): pesi, conferme e pruning coincidono sulla stessa sequenza;
- inizializzazione, rifiuti e errori senza modifiche di stato, oggetto fermo (percorso camera, conferma, gate), oggetto mosso (ricerca globale, rotazione recuperata entro 3°), preferenza della posa camera a parità, uscita/export;
- `FrameCoordinator` in modalità diagnostica: aggiornamenti accettati/rifiutati e versioni coerenti, assegnazioni invariate.

## Limiti noti

Vedi il replay del 25 novembre: salti di profondità per frame (alpha/beta) che la registrazione rigida non assorbe, ribaltamenti di oggetti simmetrici nella ricerca globale, memorie molto grandi per alcuni oggetti e costo CPU fino a circa 0.35 s per aggiornamento. Lo stato è copy-on-write (array in sola lettura condivisi fra versioni): la copia di una memoria nel coordinatore costa microsecondi invece di copiare tutti i punti; una scrittura accidentale fallisce invece di alterare versioni precedenti.
