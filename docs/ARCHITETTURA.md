# Architettura e manutenzione del codice

L'ingresso supportato è `python -m pipeline --config configs/p01_01_finale.yaml`.
La configurazione finale riproduce il prefisso effettivamente valutato, fino al frame 87.915;
`configs/p01_01.yaml` resta l'esempio per il video completo. Le quattro configurazioni finali
usano parametri della run e percorsi relativi al clone.

## Organizzazione

| Percorso | Responsabilità |
|---|---|
| `pipeline/produzione_task.py`, `produzione_scala.py`, `produzione_nuvole.py` | Preparazione dei dati: osservazioni, profondità, allineamento, retroproiezione |
| `pipeline/sections/whareformer.py` | Inferenza della baseline preaddestrata; modello e checkpoint esterni |
| `pipeline/memoria_leggera.py`, `sections/memoria.py` | Banco causale di descrittori D2; aggiornamento dopo l'associazione |
| `pipeline/sections/correzione.py`, `contributi/` | Addestramento della sola calibrazione b/w sullo sviluppo; attribuzione dello stimatore |
| `pipeline/sections/tracking.py` | Ciclo causale con calibrazione applicata al matcher |
| `pipeline/sections/valutazione.py`, `PROTOCOLLO_VALUTAZIONE.md` | Metriche di tracking e ranking geometrico, split temporale e incertezza |
| `pipeline/config.py`, `run.py`, `provenance.py`, `split.py` | Configurazione, dipendenze degli stadi, ricevute, integrità e separazione sviluppo/test |
| `integration_prototype/` | Implementazioni geometriche e adattatori condivisi, con nomi di modulo conservati |
| `tests/pipeline/`, `tests/integration/` | Test mantenuti, separati dal codice eseguibile |
| `SuperFlex/`, `Whareformer/`, `context/archive/` | Contributi precedenti e storia scientifica; ambito distinto dal metodo corrente |
| `results/final/raw/`, `tables/`, `figures/`, `environment/` | Evidenze finali, tabelle derivate, figure e ambiente osservato |
| `tools/` | Verifiche della repository e ricostruzione delle tabelle |
| `mappa_poster/` | Mappa corrente statica: baseline distinta dalle aggiunte, storia e risultati |
| `mappa_interattiva/` | Mappa storica opzione A, con commenti conservati senza modifiche |
| `data/`, `runs/` | Input esterni e nuovi output locali, esclusi da Git |

I moduli scientifici di `integration_prototype` mantengono posizione e import per preservare i
riferimenti alle run e ai pacchetti HPC. Il nome storico non definisce il metodo corrente:
il percorso supportato passa dalla pipeline modulare. Spostare questi moduli richiederebbe
un nuovo collaudo di equivalenza; separare i test non cambia gli algoritmi.

## Flusso e contratti

`ingressi → whareformer → memoria → correzione → tracking → valutazione → figure`.
Profondità, scala e nuvole possono essere prodotte dagli stadi dedicati oppure acquisite come
intermedi verificati. La run finale usa intermedi `source` già prodotti: non è una prova da RGB.

Ogni stadio dichiara dipendenze, configurazione, sorgenti e input. `FATTO.json` registra i prodotti
con hash; il riuso verifica ricorsivamente configurazione, codice, ambiente e contenuti.
`--controlla` pianifica senza scritture; `--rifai` conserva gli output precedenti.
Le ricevute originali della run rimangono valide per il loro codice originale: il codice aggiornato
richiede nuove ricevute e non viene retroattivamente attribuito alla run già eseguita.

Le reti sono congelate. La calibrazione usa solo frame di sviluppo; i confronti test conservano
la storia pre-test del tracker. La diagnostica geometrica usa target retrospettivi e va distinta
dal tracking attivo. [Protocollo](../pipeline/PROTOCOLLO_VALUTAZIONE.md).

La [procedura di riproduzione](RIPRODUZIONE.md) specifica l’ordine delle quattro run e la generazione finale delle figure.

## Controlli ripetibili

```bash
python tools/reproduce_results.py --check
python tools/run_tests.py --suite pipeline
python tools/run_tests.py --strict-skips
python -m unittest discover -s SuperFlex/tests
python tools/check_repository.py
node tools/check_map.cjs
node tools/check_poster_map.cjs
```

Per la suite completa impostare `WHAREFORMER_SRC` e `SUPERFLEX_SRC` ai sorgenti originali indicati
nella [guida dei dati](../pipeline/DATI_E_RIPRODUZIONE.md). `--strict-skips` considera un controllo
saltato come mancata verifica. La libreria `shape_tools` si installa da `SuperFlex/`; il runner
rende disponibili gli stessi sorgenti locali. Non servono dataset o checkpoint per questi test.
I risultati software non attestano un miglioramento scientifico né l'accessibilità attuale di Drive.

## Criteri di valutazione del corso

La separazione dati/modello/addestramento/valutazione è esplicita nei moduli della pipeline.
Le configurazioni fissano gli esperimenti; risultati e ambiente sono raccolti in una cartella dedicata;
provenienza, limiti e comandi permettono di controllare la corrispondenza con le affermazioni del report.
Installazione e presentazione generale appartengono al README principale, gestito separatamente.
Restano aperti installazione su macchina nuova, intermedi completi e collaudi a monte:
la struttura ordinata non sostituisce queste verifiche.
