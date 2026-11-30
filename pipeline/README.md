# Pipeline corrente: sezioni, ingressi e prodotti

Ingresso: `python -m pipeline --config <file>`. Per comprendere la ricerca vedere il
[metodo](../docs/METODO.md); per interpretare gli esiti vedere i [risultati](../results/README.md).
Ogni sezione richiede i propri input: i dati esterni non vengono scaricati implicitamente.

## Sezioni

| Sezione | Ingresso | Prodotto principale | Implementazione |
|---|---|---|---|
| ingressi | Feature ufficiali, checkpoint e sorgente Whareformer, oppure bundle acquisito | Bundle e inventario | `prepara_bundle.py`, `sections/ingressi.py` |
| profondita | RGB, VISOR, mapping e camere EPIC-Fields | Task e mappe DA, GPU | `produzione_task.py` |
| scala | Mappe DA, maschere, mesh e pose | Parametri alpha/beta | `produzione_scala.py` |
| nuvole | Mappe, maschere e allineamento | Nuvole DA source e campioni D2 per blocco | `produzione_nuvole.py` |
| whareformer | Bundle | W0 e logit/candidate per frame | `sections/whareformer.py` |
| memoria | Associazioni W0, nuvole e campioni | Export delle distanze causali | `sections/memoria.py`, `memoria_leggera.py` |
| correzione | Export della memoria e confine sviluppo/test | Coefficienti b,w ed esempi separati | `sections/correzione.py` |
| tracking | Bundle, nuvole e coefficienti | Associazioni corrette ed export nel ciclo live | `sections/tracking.py` |
| valutazione | Predizioni ed export | Metriche sul tratto intero e sul test, ranking e IC | `sections/valutazione.py` |
| figure | Valutazioni compatibili | Grafici con ambito e campione dichiarati | `sections/figure.py` |
| tavole | Istantanee della memoria a punti completa | Ricostruzioni qualitative per track | `sections/tavole.py` |

La configurazione P01_01 usa il **banco di viste con accettazione leggera** e attiva tracking/correzione.
L'uscita `memoria` (forma fusa) e le tavole richiedono `memoria.accettazione=completa`: sono un percorso
di confronto/ricostruzione, distinto dal descrittore del banco definitivo.

La [struttura del codice e dei test](../docs/ARCHITETTURA.md) distingue moduli, suite e storia.
La configurazione finale riproduce i blocchi 0–192; `configs/p01_01.yaml` è l’esempio per il video completo.

Le figure comparative si attivano dopo i confronti: [ordine completo di riproduzione](../docs/RIPRODUZIONE.md).

## Comandi dalla radice del clone

```bash
python -m pipeline --config configs/p01_01_finale.yaml --controlla
python -m pipeline --config configs/p01_01_finale.yaml
python -m pipeline --config configs/p01_01_finale.yaml --imposta run.nome=solo_bias --imposta tracking.calibrazione=solo_b
python -m pipeline --config configs/p01_01_finale.yaml --imposta run.nome=ultima_vista --imposta memoria.uscita=ultima_vista
python -m pipeline --config configs/p01_01_finale.yaml --rifai valutazione
```

`--controlla` mostra il piano senza scrivere file. I comandi di calcolo presuppongono gli
[input acquisiti](DATI_E_RIPRODUZIONE.md). `configs/esempio_video_nuovo.yaml` è un modello da compilare;
le configurazioni di collaudo contengono percorsi del cluster da sostituire.

## Memoria, calibrazione e protocollo

`memoria.uscita=banco_viste` seleziona il banco senza oblio. `ultima_vista`, `banco_recente` e `memoria`
rimangono confronti espliciti. Non cambiare la selezione sulla base dei risultati del test.
Il confine è il primo frame del blocco 119; viene risolto dai metadati prima del calcolo.
Il termine b−w*d è applicato alle sole coppie valide, anche con w=0; `solo_b` stima un calibratore solo bias distinto: il confronto con b/w non isola w a bias fisso.
[Definizioni di target, metriche, pareggi, copertura e intervalli](PROTOCOLLO_VALUTAZIONE.md).

## Ricevute e ripartenza

Le sezioni registrano prodotti e `FATTO.json` sotto `runs/<nome>/<sezione>/`; gli stadi di produzione usano
anche il task esplicitamente configurato. Le ricevute schema 2 verificano codice, ambiente, configurazione,
prodotti e dipendenze ricorsive, compresi gli input esterni registrati.
`run.riusa` riusa solo prodotti compatibili e verificati; `--rifai` conserva la cartella precedente con un altro nome.
Le vecchie ricevute non diventano valide cambiando la descrizione del metodo: conservare la versione originaria
oppure usare una nuova run. Anche un cambio dei docstring modifica l'hash dei sorgenti, pur lasciando invariati
il calcolo e i risultati; non sostituire il codice di una run già in corso.

I [collaudi locali](../results/revisione_20261128/README.md) sono conclusi.
I risultati finali sul prefisso e l’ambiente sono [acquisiti](../results/final/RESULTS.md).
Restano aperti i collaudi della catena completa GPU/renderer e l’accessibilità degli intermedi completi.
Gli [esperimenti e runner precedenti](../docs/STORIA_E_PROVENIENZA.md) non sono istruzioni alternative implicite.
