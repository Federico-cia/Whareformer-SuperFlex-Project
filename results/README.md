# Risultati ed evidenze

I risultati di efficacia scientifica e le verifiche del software hanno scopi diversi. Questa pagina è
l'indice per la valutazione; i [dettagli del metodo](../docs/METODO.md) e il
[protocollo](../pipeline/PROTOCOLLO_VALUTAZIONE.md) definiscono cosa può essere concluso.

## Evidenze quantitative disponibili

| Evidenza | Ambito | Esito verificato | Cosa dimostra |
|---|---|---|---|
| [Baseline W0 registrata](revisione_20261128/regressione_metriche_w0.json) | P01_01 intero, training della rete preaddestrata | IDF1 73,269735%; mPCL 70,465504% | Regressione del valutatore sulle predizioni storiche |
| [Prefisso reale](revisione_20261128/regressione_prefisso_reale.json) | 964 frame, 1518 detection, frame ≤3600 | PM diagnostico identico a W0; export modulare/live identici | Causalità e coerenza dei percorsi sul campione |
| [Suite software](revisione_20261128/README.md) | Controlli locali della revisione | 132 test passati, nessuno skip | Proprietà software e regressioni, non generalizzazione |

Nel prefisso tutte le detection sono mantenute, mentre è esclusa la sola geometria del frigorifero.
Tempi CPU osservati leggendo le nuvole dalle cartelle: replay 203,3 s, ciclo live 305,1 s.
Non sono durate del video intero o una previsione del costo della run finale.
Gli [ambienti e i limiti di queste verifiche](../docs/REVISIONE_CORREZIONI_20261128.md) sono dichiarati:
scoring numerico e inferenza sono stati verificati in due ambienti locali distinti.

Le [verifiche editoriali del 29 novembre](editoriale_20261129/README.md) attestano la separazione tra
aggiornamenti dei commenti e modifiche del codice eseguibile.

## Risultati scientifici attesi dalla run HPC

| Confronto sul test temporale | IDF1/mPCL | Ranking, copertura e IC | Qualitativi e costi |
|---|---|---|---|
| W0 / solo bias / bias + distanza | Da acquisire dalla stessa run | Da acquisire dalle stesse osservazioni eleggibili | Da acquisire dalla run valutata |
| Banco di viste / alternative dichiarate | Associazioni W0 per la diagnostica | Confronto appaiato da acquisire | Esempi delle stesse sequenze |

Le celle in attesa non sono valori zero o risultati negativi. Una volta acquisiti gli output HPC, tabelle e
figure devono indicare intervallo valutato, copertura delle nuvole, configurazione, ambiente e provenienza.
La figura e la tabella definitive devono usare le stesse run del report.

## Risultati storici

Gli [esperimenti di integrazione precedenti](../context/evidence/README.md), i
[risultati del contributo Whareformer](../Whareformer/results/) e il
[pilota di calibrazione](../contributi/federico_calibrazione_bw_20261128/LEGGIMI.md) restano accessibili.
Sono separati dalla valutazione del banco definitivo. Non si deduce un miglioramento del metodo corrente
dai risultati di versioni precedenti. [Storia e attribuzioni](../docs/STORIA_E_PROVENIENZA.md).
