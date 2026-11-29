> **Resoconto della revisione del 28 novembre.** Esiti e divieto di push descrivono quella fase.
> Il ramo è stato successivamente pubblicato. Il metodo e il protocollo correnti sono descritti in
> [METODO.md](METODO.md) e [PROTOCOLLO_VALUTAZIONE.md](../pipeline/PROTOCOLLO_VALUTAZIONE.md).

---

# Correzioni della candidata pipeline-finale

28 novembre 2026. Marco autorizza la correzione dei rilievi della revisione del codice di partenza,
partendo da sviluppo/test e metriche del test. **Nessun push o accesso HPC**. La versione di partenza è il bundle
59f139b su f239ecd; il pacchetto precedente viene conservato. Il banco di viste D23 e lo stimatore ricevuto da
Federico non sono sostituiti. Questa fase corregge il software e documenta i limiti; non produce risultati finali sul test D22.

## Interventi

| Rilievo | Intervento e verifica |
|---|---|
| R1: target del fit dipendenti dal test | Matching IDF1 del fit costruito solo sui frame di sviluppo; matching test separato e usato solo per valutare. Test con annotazioni future modificate: target, esempi e parametri del vero stimatore invariati. |
| R2: assenza di IDF1/mPCL test | Nuovo `metriche_test`. IDF1 sulle sole osservazioni del test. mPCL con key frame e target nel test, conservando le storie precedenti. Test esplicito in cui tagliare la storia darebbe un punteggio diverso; regressione full-video invariata. |
| R3: riuso e provenienza | Ricevute schema 2: codice transitivo, ambiente, configurazione, dipendenze verificate ricorsivamente anche fra run, input esterni, NPZ e archivi controllati per contenuto. Nuova dipendenza scala→profondità quando il task proviene da quello stadio. Test di manomissione, cambio codice e cambio NPZ. Le vecchie ricevute vengono rifiutate. |
| R4: esecuzione pubblica incompleta | Percorsi P01_01 relativi al clone; confine automaticamente ricavato dal blocco 119 prima dell'inferenza; `--controlla` pianifica senza scrivere. Guida per dati, sorgente, checkpoint, creazione bundle e intermedi. Non viene dichiarata una disponibilità remota non verificata. |
| R5: w=0 | Termine `b-w*d` applicato direttamente sulle coppie valide, anche con w nullo e bias negativo; Nuova track e mancanti invariati. Aggiunta ablation causale `tracking.calibrazione=solo_b`. |
| R6: pareggi e IC | Credito frazionario per pareggi; bootstrap sui soli tratti eleggibili per la misura. IC non stimato con meno di due tratti; grafici e resoconti conservano `null` senza trasformarlo in zero. |
| R7: clone e controlli | Ripristinati i due JSON di verifica originali mancanti; `WHAREFORMER_SRC` rispettato dai test; `SUPERFLEX_SRC` configurabile, skip esplicito se assente. Controllo sintassi esteso alla pipeline. Inventario rigenerato sul contenuto effettivo della candidata. |
| R8: evidenze finali | Distinte ricetta d'ambiente, ambienti locali verificati e ambiente HPC ancora da acquisire. Documentati portata delle metriche, copertura e confronti appaiati. Preparata l'ablation causale solo bias. Restano da acquisire collaudi GPU/HPC, risultati finali, durate e manifest degli asset effettivamente pubblicati. |

Metodo esatto in [PROTOCOLLO_VALUTAZIONE](../pipeline/PROTOCOLLO_VALUTAZIONE.md);
acquisizione in [DATI_E_RIPRODUZIONE](../pipeline/DATI_E_RIPRODUZIONE.md).
I risultati storici non vengono ricalcolati o rinominati come risultati del protocollo corretto.

## Verifiche numeriche e comportamentali

- **Pipeline: 26 test passati, zero skip**, comprese regressioni della calibrazione con lo stimatore reale, IDF1
  del test con motmetrics reale, storia mPCL, riuso ricorsivo, archivi e figure con IC non definito.
- **Integrazione: 106 test passati, zero skip**, con sorgenti originali Whareformer e SuperFlex disponibili.
- **Baseline completa registrata, 33310 frame / 110590 osservazioni:** il valutatore rivisto riproduce
  IDF1 **73,2697350574193%** e mPCL **70,46550449586454%**, entro 1e-10 punti percentuali dai riferimenti.
  È una regressione su predizioni registrate, non nuova inferenza su tutto il video.
- Controllo reale fino al frame 3600: **964 frame, 1518 detection**; W0 identico semanticamente al riferimento
  (differenza testuale LF/CRLF); PM identico a W0 e export modulare/live **identici byte per byte**.
  Memoria: 1041 aggiornamenti ammessi, 477 osservazioni senza nuvola; 40 viste nel banco.
  Replay 203,3 s e ciclo live 305,1 s in questo collaudo CPU, non tempi del video intero.
  Tutte le detection conservate; esclusa soltanto
  la geometria `fridge`, come nel precedente collaudo del prefisso. Il tentativo iniziale con quella geometria
  è stato interrotto per contenere il costo; output parziali conservati e non usati come esito.

## Ambienti e portata

Scoring/test numerici: Python 3.11.9, NumPy 1.26.4, SciPy 1.15.3, motmetrics 1.4.0, pandas 2.3.3, PyYAML 6.0.3.
Le dipendenze aggiuntive sono isolate sotto `tmp/`, scaricate con TLS verificato e SHA-256 degli archivi PyPI;
nessuna modifica alle implementazioni delle librerie per far passare i test.

Inferenza CPU locale: Python 3.14.0, NumPy 2.4.4, SciPy 1.17.1, PyTorch 2.11.0+cpu; frame e checkpoint reali
già acquisiti. I due ambienti sono distinti: non si dichiara collaudata un'installazione Conda completa unica.
La ricetta pubblicata fissa le principali versioni ma dovrà essere allineata all'export della run finale.

Non sono disponibili in locale gli intermedi completi dei blocchi di test 119–215. Nessuna misura di efficacia
scientifica nuova sul test viene dedotta dai test sintetici o dalle regressioni sullo sviluppo. La validazione
su un altro video e i limiti della convenzione per nomi restano aperti. L'accesso e la redistribuibilità degli
asset su Drive non sono stati nuovamente verificati; è pubblicato il collegamento già registrato, non inventati checksum.

## Confezionamento

Il bundle GitHub e i pacchetti HPC della pipeline si aggiornano soltanto dopo la conclusione dei controlli locali;
le copie precedenti restano conservate. Il contenuto selezionato è verificato da un clone pulito e gli archivi
HPC vengono estratti e controllati mediante i loro manifest. L'esito puntuale del confezionamento e gli hash sono
nella ricevuta locale `strumenti_git/ramo_pipeline/VERIFICA_CORREZIONI.json`. Nessuno script di invio viene eseguito.
