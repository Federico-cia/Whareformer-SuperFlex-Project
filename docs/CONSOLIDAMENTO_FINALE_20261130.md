# Consolidamento del codice e della struttura

30 novembre 2026. Richiesta di Marco dopo l'arrivo dei risultati finali: preparare la repository
definitiva, concentrandosi su codice e cartelle; README principale gestito in un'altra chat.
Base locale `pipeline-finale` a `a42df16`. Nessuna modifica dei criteri scientifici D22–D25.

## Interventi

- Test mantenuti spostati in `tests/pipeline/` e `tests/integration/`, con import aggiornati;
  libreria geometrica e sorgenti scientifici conservati nelle posizioni delle run.
- Comando unico `tools/run_tests.py`, riepilogo JSON e modalità che rifiuta gli skip;
  dipendenze dei controlli centralizzate in `requirements-test.txt`.
- Correzione MD5/md5 già usata dal pacchetto HPC riportata nel ramo, con regressioni sui due lettori.
- File di testo della pipeline letti/scritti esplicitamente in UTF-8; console legacy gestita per i resoconti.
  Il controllo Windows iniziale ha rilevato un errore reale sul simbolo freccia; corretto prima della consegna.
- Snapshot `results/final/`: JSON originali, tre figure della run, ambiente, estratti delle ricevute,
  hash del pacchetto e lista degli undici JSONL esterni assenti localmente.
- Quattro tabelle CSV ricostruibili con sola libreria standard, previa verifica delle fonti e
  dell'identità dei campioni/protocolli. Test di rifiuto di una fonte alterata.
- Quattro configurazioni portabili fissate al frame 87.915 e al test dal frame 52.741.
  Le figure comparative vengono eseguite dopo le alternative, senza modificare parametri o selezione.
- Architettura, riproduzione, indice dei risultati e memoria aggiornati; contributi e storia preservati.
- Workflow GitHub per regressioni CPU, tabelle, inventario, collegamenti e mappa;
  configurato, senza attribuirgli un'esecuzione remota non osservata.
- Inventario generato dalla selezione di Git, così nuovi dati, output, pesi e cache non vengono inclusi.

Il README di radice resta byte per byte quello di partenza in questo intervento.
Al termine dell'integrazione del README sarà necessario rigenerare l'inventario.

## Verifiche e limiti

Gli esiti puntuali sono in [results/consolidamento_20261130](../results/consolidamento_20261130/).
Il confronto AST su **17 moduli** conferma la continuità del calcolo dopo aver isolato le sole
modifiche a codifica/stampa; le differenze eseguibili residue sono i **due lettori degli hash remoti**.
Questa verifica non dichiara identità byte per byte né riutilizzabilità delle ricevute originali.

Verificati nuovamente i checksum di **24/24 prodotti locali** elencati nelle ricevute scaricate.
Nessuna nuova inferenza, ricalcolo di metriche/bootstrap, acquisizione remota o avvio HPC.
L'ambiente CUDA è osservato negli export della run; la ricetta CPU è un ambiente distinto.
Restano aperti installazione su macchina nuova, accessibilità degli intermedi completi,
collaudi a monte ed eventuale estensione al video completo. Le conclusioni riguardano il prefisso pubblicato:
ranking geometrico favorevole nei ritorni, tracking con calibrazione completa peggiore di W0.

Il consolidamento è locale. La pubblicazione di questo intervento e l'integrazione del README
devono conservare modifiche concorrenti e storia; nessun merge su main è implicito.
