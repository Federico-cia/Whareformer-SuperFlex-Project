# Stato corrente della consegna

Aggiornato il 29 novembre 2026. Questa pagina descrive la versione corrente; per il contenuto scientifico
vedere [metodo](../../docs/METODO.md), [risultati](../../results/README.md) e
[protocollo](../../pipeline/PROTOCOLLO_VALUTAZIONE.md).

## Metodo fissato

Banco di viste D2 per track, senza oblio; correzione esterna b,w con reti congelate. Target del fit costruiti
sul solo sviluppo. Test temporale dal primo frame del blocco 119 di P01_01, con storia precedente conservata.
Il confronto include W0, solo bias e bias + distanza. Nessun miglioramento di tracking è ancora dimostrato.

## Concluso

- Implementazione della pipeline corrente e correzioni del protocollo documentate.
- Regressioni locali: 132 test senza skip; baseline registrata intera riprodotta e controllo reale del prefisso.
- Separazione editoriale fra metodo corrente, risultati, verifiche e storia; README e commenti allineati al codice.
- Pubblicazione sul ramo `pipeline-finale`; il ramo `main` è distinto e non viene aggiornato da questo lavoro.

## Dipendenze residue

Restano le evidenze della produzione HPC: collaudi della catena completa, risultati sul test con copertura
esplicita, costi e qualitativi, ambiente effettivo e manifest degli output condivisi. Gli incarichi puntuali sono
solo nel [TODO](TODO.md). Gli stati dei job presenti nei resoconti sono osservazioni datate, non monitoraggio live.

Le limitazioni di profondità stimata, nomi del benchmark e test interno allo stesso video sono parte del
[protocollo](../../pipeline/PROTOCOLLO_VALUTAZIONE.md), non problemi dichiarati risolti dai test software.
La fotografia precedente e il backlog di ricerca sono nell'[archivio](../archive/memoria_pre_editoriale_20261129/README.md).
