# Implementazioni di supporto e confronti

Il nome di questa cartella proviene dalla fase di prototipo. L'ingresso corrente supportato è
[`python -m pipeline`](../pipeline/README.md); il metodo definitivo usa un banco di viste, descritto in
[METODO.md](../docs/METODO.md). Non eseguire tutti i runner di questa cartella in sequenza.

## Supporto al metodo corrente

| Moduli | Ruolo |
|---|---|
| `tracking_inputs` | Bundle, detection e costruzione del tracker originale congelato |
| `frame_coordinator`, `geometry_matcher`, `shape_adapter` | Associazione prima dell'aggiornamento e correzione esterna dei logit |
| `point_memory_pipeline` | Descrittori D2 e interfaccia di memoria; la pipeline ne specializza l'uscita nel banco |
| `point_memory`, `scene_geometry` | Configurazioni, validità geometrica e utilità; fusione completa usata nei confronti |
| `tracking_evaluation` | Funzioni originali del valutatore e restrizione temporale dichiarata del test |
| `analyze_point_memory_export` | Matching diagnostico nome→track, con selezione temporale degli input |

L'accettazione leggera e il banco corrente sono implementati in `pipeline/memoria_leggera.py` e
`pipeline/sections/memoria.py`, `pipeline/sections/tracking.py`.
Le reti degli autori non sono ridefinite o addestrate in questa cartella.

## Strumenti di confronto e produzione precedente

| Famiglia | Ambito |
|---|---|
| `run_point_memory_tracking`, `replay_point_memory`, `render_point_memory` | Runner e replay della memoria fusa, riferimenti per regressione |
| `visibility_memory`, `replay_visibility_pan`, `tavole_oggetti` | Ricostruzione e diagnostiche di visibilità |
| Worker/query SuperFlex, `build_superflex_memory_test`, `superflex_equivalence` | Esperimenti di completamento, non componenti del banco definitivo |
| `full_p01_enrichment`, `full_video_enrichment`, frontend e annotation stream | Produzione e acquisizione dei dati delle campagne precedenti |
| Conservazione geometrica e moduli Drive | Gestione dei derivati e consegne esterne, con input specifici |
| Moduli `p01_correction_*` e relativi export | Consegne e piloti precedenti; lo stimatore corrente è in `contributi/` |

I percorsi superati dell'opzione A sono nell'[archivio del codice](../context/archive/codice_superato_20261126/).
Le descrizioni dettagliate di [memoria fusa](POINT_MEMORY.md), [conservazione](GEOMETRY_RETENTION.md)
e [consegne precedenti](P01_CORRECTION_README.md) vanno lette nel loro ambito.

## Installazione e controlli locali

Dalla radice del clone, nell'ambiente CPU con le dipendenze del progetto:

```bash
python -m pip install -e './SuperFlex[images]'
python -m pip install -r integration_prototype/requirements-test.txt
```

Sorgente Whareformer esterno al commit dichiarato nella [guida dei dati](../pipeline/DATI_E_RIPRODUZIONE.md).
Per i test della demo SuperFlex predisporre anche quel sorgente, senza includerlo nella repository.

```bash
cd integration_prototype
WHAREFORMER_SRC=/percorso/Whareformer/src SUPERFLEX_SRC=/percorso/SuperFlex PYTHONPATH=../SuperFlex/src python -m unittest discover -p 'test_*.py'
```

Il comando usa variabili d'ambiente della shell POSIX; su Windows impostarle nella propria shell.
Il pacchetto `shape_tools` deve essere installato o disponibile nel percorso indicato.
La [suite verificata](../results/revisione_20261128/README.md) contiene 106 test di integrazione e 26 della pipeline.
Gli skip per dipendenze assenti vanno dichiarati. I test non certificano efficacia sul test HPC.
