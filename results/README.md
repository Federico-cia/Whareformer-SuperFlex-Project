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

## Risultati scientifici finali

[Run finale P01_01](final/RESULTS.md): blocchi 0–192, test temporale 119–192.
Banco di viste: 46/99 ri-identificazioni corrette al primo posto (46,5%; ultima vista 21,2%).
Tracking test IDF1/mPCL: W0 73,12/56,47%; solo bias 71,07/57,67%; b+w 68,68/55,84%.
Il ranking contiene segnale utile; il calibratore completo peggiora il tracking.

JSON originali, quattro tabelle CSV rigenerabili, figure, ambiente e manifest sono in `final/`.
Copertura, target diagnostici, incertezza, prodotti esterni mancanti e limiti sono nel resoconto.
Il test non è indipendente per video; non dimostra generalizzazione a nuove cucine.

## Risultati storici

Gli [esperimenti di integrazione precedenti](../context/evidence/README.md), i
[risultati del contributo Whareformer](../Whareformer/results/) e il
[pilota di calibrazione](../contributi/federico_calibrazione_bw_20261128/LEGGIMI.md) restano accessibili.
Sono separati dalla valutazione del banco definitivo. Non si deduce un miglioramento del metodo corrente
dai risultati di versioni precedenti. [Storia e attribuzioni](../docs/STORIA_E_PROVENIENZA.md).
