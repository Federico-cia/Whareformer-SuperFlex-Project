> **Archivio storico, congelato prima del riordino del 22 novembre 2026.** Gli stati e le istruzioni qui riportati possono essere superati. [Stato corrente](../../memory/STATO_LAVORO.md) · [Indice storico](README.md). Contenuto originale conservato; solo collegamenti relativi adattati nella copia leggibile. Originale byte per byte in originali.zip.

# Registro delle decisioni e delle motivazioni

## Struttura Drive eseguita e SuperFlex sulle nuvole allineate — 22 novembre 2026, sera

**Esecuzione.** Struttura video → run → tipo applicata ai 15 blocchi P01_01; dati pesanti rimossi dall'HPC dopo verifica (cancellazione autorizzata da Marco). README con autori Marco Lazzeri e Federico Ciacio.
**Decisione.** Il dataset include le forme SuperFlex calcolate sulle nuvole DA allineate (FPS-4096, stesso contratto della memoria): la memoria usa DA allineata e la correzione alpha/beta modifica le proporzioni, quindi le forme su DA grezza in coordinate camera restano solo come confronto.
**Regola operativa.** Prima di rilasciare le mappe dense di un blocco calcolare e salvare alpha/beta (e le nuvole allineate). La violazione involontaria di stasera ha richiesto il recupero da Drive dei blocchi 0000–0003; nessuna perdita.

## Parametri della memoria scelti sul sistema completo — decisione di Marco, 22 novembre 2026, sera

**Decisione.** Soglia e margine del criterio C si scelgono con la memoria collegata alla pipeline intera (Whareformer con il modello del compagno, memoria, SuperFlex), con le metriche ufficiali di tracking su P01_01 e poi P01_02. Nessuna soluzione provvisoria come risultato finale. Approvato lo schema: configurazione iniziale dichiarata come inizializzazione per generare i dati del compagno, scelta finale end-to-end, un riaddestramento del compagno se la scelta cambia molto. **Motivazione.** Il valore dei parametri dipende da come il resto del sistema usa la memoria. **Evidenza/limite.** Oggi non eseguibile: punto 2 non concluso (adattatore attuale con metriche identiche alla baseline in 29 configurazioni), geometria su circa 7% del video, dipendenza circolare memoria ↔ punto 2. La mappa approvata e Marco confermano l'uso delle forme SuperFlex: ogni configurazione richiede ricostruzioni GPU, costo da misurare. **Superate:** budget fisso del 5% e utilità prequenziale come criterio finale (resta criterio secondario e aiuto per l'inizializzazione). **Riferimento leggibile:** [MEMORIA_OPZIONE_A_E_SELEZIONE_20261122.md](../../evidence/ASSET_ESTERNI.md#asset-4e8c91f83dce).

## Struttura Drive approvata e job di riorganizzazione pronto — 22 novembre 2026, sera

Marco approva la struttura video → run → tipo (01_input, 02_profondita, 03_nuvole, 04_superquadriche, 05_indici sempre necessario, _archivio_completo; modelli/ ed esperimenti/ previsti) e autorizza la cancellazione dall'HPC dei dati pesanti dei blocchi 0000–0014 dopo verifica. Preparati `strumenti_hpc/drive/drive_8_riorganizza_e_libera.bat` (job `cv_drive_reorg`) e `drive_9_esito_riorganizza.bat`: per blocco controllo sha256 della copia locale contro la ricevuta su Drive, divisione per cartella di primo livello con controllo che l'unione sia esattamente il blocco, archivio per tipo verificato con MD5 Drive, manifest ed elenco file in 05_indici, spostamento dei tar interi in _archivio_completo, poi `ARCHIVIATO.json` e rimozione solo delle cartelle da/moge/clouds_*/superflex_*; indici, marker e input restano sull'HPC. Carica anche input della run, metadati, CATALOGO.json e README. Provato su archivio simulato locale: ricomposizione identica, blocco alterato rifiutato e non cancellato, rilancio idempotente. Non ancora eseguito sull'HPC. README dell'archivio per valutatori esterni: `strumenti_hpc/drive/README_ARCHIVIO_DRIVE.md` (autori da completare).

## Archivio Drive dei 15 blocchi P01_01 concluso — 22 novembre 2026, sera

Job **785976 COMPLETED 0:0**, 34m41s, gnode01: blocchi 0001–0014 archiviati (0000 dal pilota), falliti 0, `DRIVE_ARCHIVE_OK`. 15 ricevute `ok: true` su Drive in `CV_Whareformer_SuperFlex/P01_01/p01_full_enrichment_20261121_v1/geometry/`; verifica per blocco hash locale = MD5 Drive (riscaricamento completo solo nel pilota). Totale circa 9.59 GB (blocco 0000 1.30 GB, gli altri 0.45–0.56 GB); 7680 osservazioni. Copie HPC non cancellate: quota invariata, produzione ancora bloccata dalla capacità. Restano: caricamento automatico e rilascio locale nel driver (cancellazione da autorizzare), input RGB/maschere nel dataset, pacchetto per il compagno, rinnovo del token comparso in chat. Sezione scritta dalla chat Drive/HPC.

## Opzione A: criterio C e nuovo stato al ritorno — decisioni di Marco, 22 novembre 2026, sera

**Decisioni di Marco.** Criterio di posizione C (silhouette/spazio libero); ritorno nella posizione di uno stato precedente = nuovo stato. Chiesta la configurazione ottima per la pipeline finale anziché un test con budget fisso. **Scelte operative dell'assistente, reversibili:** verifica di fusione per singola vista e senza nuovi tentativi per le viste respinte a posa fissata; chiusura degli altri stati confermati quando uno stato confermato riceve una vista; punteggio = minimo fra test diretto e inverso; fattore silhouette 2, minimo 32 punti proiettati, tre viste di riferimento fissati per costruzione, non selezionati. **Evidenza/limite.** Codice e test in STATO_LAVORO, sezione omonima; occlusioni non modellate (producono stati in più, non contaminano la forma); errori di profondità DA condivisi. **Conseguenza.** Selezione di soglia e margine sull'utilità della memoria in attesa di conferma; poi replay v2 e confronto con v1.

## Criterio di posizione per l'opzione A: proposta, non decisione — 22 novembre 2026, sera

**Proposta.** Tre criteri di posizione nel riferimento scena: (A) distanza fra centri robusti / raggio dello stato; (B) sovrapposizione con celle dello stato dilatate; (C) coerenza di riproiezione silhouette/spazio libero, raccomandato perché indipendente dal lato osservato. Dentro uno stato il verificatore decide solo la fusione, vista per vista; la vista non ammessa resta nello stato. Tolleranza scelta su P01_01 con budget di falsi «nuova posizione» dichiarato prima, coppie reali a breve intervallo e spostamenti sintetici noti, sulle sole identità di training del verificatore. **Evidenza/limite.** Solo 28 coppie reali entro 6 frame; i ritagli sintetici non rappresentano lati diversi; nessuna etichetta di spostamento. Dettagli e misure in STATO_LAVORO, sezione omonima. **Conseguenza.** Implementazione e replay dopo la scelta di Marco.

## Drive: pilota riuscito, archivio dei blocchi pronto — 22 novembre 2026, sera

Accesso SSH del PC passato a chiave ed25519 (prima solo password: causa della connessione chiusa). Rclone v1.76.0 collegato al Drive di Marco (scope drive.file, app OAuth in Testing: rinnovo ogni 7 giorni con `drive_5`); configurazione e binario installati sull'HPC. **Pilota 785954 COMPLETED, ok true**, gnode01: `CV_Whareformer_SuperFlex/P01_01/p01_full_enrichment_20261121_v1/geometry/blocco_0000.tar`, 5098 file, 1300428800 byte; sha256/MD5 locale = MD5 Drive = riscaricamento, confronto di ripristino ok; caricamento 101 s, riscaricamento 65 s. I nodi di calcolo raggiungono Drive. Sorgente HPC non cancellata. Token e client secret comparsi in uno screenshot in chat: rinnovo (revoca su myaccount + `drive_5`) da fare. Preparati `drive_6_archivia_blocchi.bat`/`drive_7_esito_archivio.bat`: job `cv_drive_archive` su tutti i blocchi con marker completed, formato `cv-drive-block-v1` uguale al pilota, verifica MD5 Drive per blocco (riscaricamento completo opzionale), salta blocchi già verificati; provato su remoto simulato locale, non ancora sull'HPC. Proposta per il compagno (opzione 2, caricamento con collegamento al Drive di Marco) discussa, non ancora decisa.

## Memoria: opzione A, stato = posizione — decisione di Marco, 22 novembre 2026, sera

**Decisione.** Opzione A: più stati per traccia; nuovo stato quando l'oggetto viene posato in una nuova posizione. **Verifica.** Marco sceglie l'opzione A: memoria a stati multipli per traccia, un nuovo stato nasce quando l'oggetto viene messo in una nuova posizione. Verifica: i documenti approvati descrivono così gli stati (stati della collocazione, SUPERVISIONE_AMMISSIONE «Sintesi corrente» punto 3; sequenza fermo → in mano → posato → nuovo stato consolidato). Il codice `multi_hypothesis_memory.py` invece crea un nuovo stato per ogni vista valida non accettata dal verificatore rispetto agli stati esistenti nel riferimento scena: la causa può essere uno spostamento, ma anche un lato non ancora visto, bassa sovrapposizione o errore di allineamento. Misura sul replay `outputs/point3_multi_hypothesis_20261122_v1/` (mediana dei punti della vista contro mediana delle viste dello stato più vicino, unità scena non certificate metriche): 282 nuove ipotesi create in presenza di stati, 54 (19%) entro 0.05, 112 (40%) entro 0.10, mediana 0.125. Indizio, non prova, che parte delle 299 ipotesi pendenti sia nella stessa posizione; la mediana di viste parziali non è il centro dell'oggetto e non esistono etichette di spostamento. **Conseguenza.** Il criterio di creazione dello stato nel codice va riallineato alla definizione; modifica non ancora eseguita.

Collegamento Drive: script pronti in `strumenti_hpc/drive/` (guida LEGGIMI_DRIVE.md), non eseguiti. Scelta operativa dell'assistente, reversibile: scope `drive.file` per limitare l'accesso del token salvato sull'HPC. Pilota: job CPU `cv_drive_pilot` sul blocco geometry/0000, archivio tar ordinato in streaming, verifica hash locale/MD5 Drive/riscaricamento e confronto con i file sorgente, nessuna cancellazione. Testato localmente solo il determinismo del tar e il confronto; rclone, rete dai nodi di calcolo e Drive non provati.

## Priorità di Marco — 22 novembre 2026, sera

**Decisione di Marco.** Ordine: dataset condiviso RGB + nuvole HPC su Drive 1 TB; memoria geometrica analoga alla memoria di appearance; test di Whareformer + geometria e dell'aggiornamento della memoria. **Analisi, non decisione:** SuperFlex necessaria per forme per osservazione (HPC, nel dataset) e per forme della memoria dopo gli aggiornamenti; non necessaria per sviluppare il punto 2 né per test a punti osservati. Backend CUDA compilato: esecuzione su PC solo con GPU NVIDIA, non verificata.

Replay multi-ipotesi concluso dopo l'ultima nota: `outputs/point3_multi_hypothesis_20261122_v1/verification.json` status passed, 446 esempi, 53 versioni di forma, 17 tracce, 2403 riferimenti strettamente passati, zero contaminazioni, input byte-identici, target preservati; tests.txt 143 casi, 141 superati e due saltati. Sommario: 8 tracce confermate, 345 query con memoria corretta precedente, stati 45 fused_confirmed_state, 62 confirmed_state_separate, 299 hypothesis_pending, 8 initialized_confirmed_shape, 32 esclusi; 166 ipotesi attive finali. Nessuna ricostruzione neurale; quota elevata di ipotesi pendenti e la voce failed_versions 1 in tests.txt non ancora interpretate.

## Ripristino multi-ipotesi autorizzato e implementazione in verifica — 22 novembre 2026

Marco autorizza il ripristino del sistema originario, ciclo completo ed export aggiornati, senza vincolo di riuso del codice. Implementato MultiHypothesisMemory separato dai percorsi storici: compatibilità nel riferimento scena, priorità a stati confermati poi deboli, nuova ipotesi per vista valida incompatibile, promozione temporale, decadimento/potatura ispirati a FeatureDenStream, conservazione della forma persistente, registrazione automatica degli stati confermati dopo spostamento e ri-tentativo delle fusioni non verificate. Nuovo ponte DeferredSceneSuperflex con contratto FPS verificato dal coordinatore, attesa/risultati versionati e conservazione dell'ultimo completamento valido sui fallimenti. Otto test mirati passati, incluso ciclo coordinatore/worker controllato/pubblicazione causale. Nessuna inferenza neurale reale attestata.

Replay completo sul campione originale in esecuzione locale, directory nuova `outputs/point3_multi_hypothesis_20261122_v1/`; non dichiarare ancora conteggi finali/export verificato. Modello e soglia prudenti restano quelli già addestrati, con limiti noti. Profilo di sviluppo esplicito per il ciclo: emivita 1000 s, almeno due frame e supporto 1.5, budget 16 stati deboli; non iperparametri calibrati per efficacia di tracking. La compatibilità geometrica non certifica staticità. Vecchi export preservati come confronti. Nessun job HPC o pubblicazione in questa fase.

## Obiettivo ripristinato: memoria geometrica multi-ipotesi — 22 novembre 2026

Marco richiede recupero della discussione originaria, confronto col codice e riallineamento al meccanismo di memoria dell'appearance prima di ulteriori modifiche. [Confronto verificato e lavoro mancante](../CONFRONTO_MEMORIA_ORIGINARIA_20261122.md). Recuperati cronologia disponibile, riassunto allegato originale del passaggio da altro provider e documenti scientifici; non disponibile una trascrizione integrale della discussione esterna. Letti FeatureDenStream originale, configurazioni clusters, percorsi del tracker/matcher e i due nuclei geometrici.

Risultato: RegisteredObjectMemory usato dagli export del 22 novembre ha una sola voce registered-shape; viste incompatibili respinte, senza nuova ipotesi, conferma solo iniziale. Non realizza il ciclo multi-ipotesi discusso. SceneObjectMemory del 21 novembre contiene stati multipli, supporto/decadimento, promozione e API di fusione fra collocazioni, ma richiede staticità esterna, non automatizza il registratore e non replica potatura/demozione temporale di DenStream. FeatureDenStream rende disponibili al matcher anche i centroidi deboli: non affermare che mostri soltanto i promossi. Memoria FIFO dei descrittori e memoria dei punti sono due componenti distinte; DenStream sui descrittori rimane da concordare col compagno.

La precedente approvazione di registrazione per vista senza certificare staticità non richiedeva di eliminare le ipotesi: conseguenza non chiarita dall'assistente. La richiesta corrente prevale sulla semplificazione e sulla priorità di migliorare soltanto regressione/soglia. Gli export e la padella mostrata restano risultati del percorso semplificato, conservati come confronto, non del sistema originario.

Prossimo passo: ripristinare come percorso effettivo il gestore multi-ipotesi, completare assegnazione/nuovi stati/promozione/potatura, separare conferma e fusione, collegare registrazione degli stati dopo movimento, poi verificare replay e rigenerare export. Riusare allineamento, celle, registratore, interfacce, FPS e worker. Chiarire l'adattamento del presupposto di staticità senza eliminarne tacitamente gli stati. Nessun nuovo algoritmo, training, runtime test, inferenza o accesso HPC eseguiti in questo confronto; nessuna equivalenza o affidabilità già dimostrata.

## Consegna P01_01 per correzione Whareformer in preparazione — 22 novembre 2026

Marco richiede pacchetto autonomo con 8126 geometrie, input, annotazioni, codice e istruzioni. Dopo proposta di avvio manuale, autorizza esplicitamente l'assistente ad avviare lo scarico: eccezione corrente al vincolo organizzativo di avvio HPC riservato a Marco. Esportazione CPU in sola lettura **785638 COMPLETED 0:0**, 15m00s, su gnode02; archivio locale concluso di 2390530916 byte con 8126 osservazioni/2443 frame in `shared_exports/p01_01_correction_received/geometry_received.tar.gz`, log `download_stud.log`. Nessuna nuova inferenza, cancellazione o output geometrico persistente remoto; PLY compattati rigenerati in RAM con SHA originale. Primo tentativo rifiutato dalla partizione predefinita prima dell'esportazione; corrente su stud/QoS stud. Core locale con storia completa P01_01 e checkpoint pronto, lettore/contratto di correzione e quattro test passati; riferimento446 riprodotto esattamente con NumPy 1.26.4/PyTorch 2.6 CPU; importazione/verifica delle geometrie ed esempi estesi ancora in corso. Nessuna consegna completa o pubblicazione gia attestata.

## Affidabilità del verificatore: diagnosi e proposta — 22 novembre 2026

Marco chiede se 30/194 false ammissioni (15.5% dei casi eccessivamente errati) siano troppe e come migliorare senza complicare il progetto. Precisazione: 30 errori fra 125 ammissioni totali nella valutazione sintetica prudente = 24% delle fusioni ammesse; non è una stima su video reale, campioni dipendenti e due identità soltanto. Funzionamento del prototipo non equivale ad affidabilità sufficiente.

Proposta non ancora adottata: generare esempi eseguendo il registratore effettivo su crop con trasformazioni note, includendo i suoi allineamenti errati/ambigui, anziché sole perturbazioni casuali; riusare le otto diagnostiche e provare un piccolo modello non lineare solo se necessario; selezionare il punto operativo controllando la quota di errori fra le ammissioni e la copertura, su gruppi separati. Non abbassare la soglia direttamente guardando le due identità di valutazione già osservate. Budget di rischio da scegliere; nessun miglioramento promesso, nessun retraining, nuova soglia o fusione eseguiti in questa discussione. Conservati gli export precedenti e i loro limiti.

## Drive come archivio esterno: risorsa dichiarata e proposta — 22 novembre 2026

Marco segnala 1 TB su Google Drive e chiede come concludere con 50 GB HPC senza perdere dati. Proposto [ciclo di archiviazione per blocco](../ARCHIVIAZIONE_DRIVE_PIANO_20261122.md): copia/verifica prima di rilascio locale, catalogo, cache di recupero limitata e arresto del calcolo se il trasferimento non procede. Consente di conservare integralmente mappe e nuvole fuori dall'HPC; non equivale a far stare l'intera campagna sul disco HPC. Riduzioni ulteriori senza perdita richiedono verifica di equivalenza delle ricette profondità/pixel/trasformazioni.

Il budget di circa 160 GiB era relativo alla vecchia doppia sorgente completa; resta approvato DA completo/MoGE campione, nessun nuovo cambio scientifico. Verificata sola raggiungibilità di un endpoint pubblico Drive; autenticazione e trasferimenti reali ancora assenti. Questa domanda non è trattata come un upload già autorizzato o eseguito. Nessun nuovo dato cancellato. Il collegamento personale richiederà azione dell'utente nel browser, senza credenziali nella memoria.

## Punto 3: consegna locale verificata, variante prudente raccomandata — 22 novembre 2026

[Report leggibile e stato finale](../REPORT_PUNTO3_20261122.md). Conclusi per il prototipo: dati simulati, baseline addestrata, registrazione/verifica per vista anche dopo movimento, memoria osservata pesata, replay oracle, export e lettore per il punto 2. Il precedente requisito di certificare staticità/coppie reali non blocca il prototipo, come rivisto da Marco. Nessuna validazione fisica o efficacia di tracking già dimostrata.

Conservati due export. Iniziale: 263 versioni, 14 tracce confermate, 353/446 esempi con memoria corretta precedente. Prudente: `outputs/point3_training_conservative_proposal_20261122_v1/`, 33 versioni, sei tracce, 267/446 esempi; 414 query, 1559 coppie query-candidata con geometria, 907 file con hash. Verifica indipendente prudente: 1679 riferimenti strettamente passati, target preservati, input originali byte-identici, zero contaminazioni temporali rilevate. Lettore verificato su tutti i 446 esempi. Suite: 131 casi, 129 passati e due skip motmetrics; tre test mirati ripetuti dopo correzione dei separatori dei percorsi.

Variante prudente assunta come raccomandazione operativa dopo il successivo «vai» di Marco; il nome proposal conserva la provenienza, non un'approvazione scientifica definitiva. Soglia 0.06727060374286488 scelta sulla calibrazione per un budget empirico di false ammissioni del 5% per identità, senza garanzia su nuovi dati. Stesso modello della versione iniziale. Su due identità di valutazione sintetica: ancora 30/194 errori eccessivi ammessi; su 17 prove di movimento noto, otto fusioni ammesse e zero oltre tolleranza (iniziale: 16 ammesse, sette oltre). Limitazioni conservate nel report.

**Non concluso:** nuove ricostruzioni SuperFlex GPU. Worker FPS e input di tutte le query/memorie pronti, test locali superati; prova ridotta di due memorie iniziali e due query in `outputs/point3_gpu_smoke_20261122_v1.tgz`, 851133 byte, hash acbe63c8e4f06eed6d477c6ec14a045d4c802ced6e3edc24b7a5a51316e158b1. Avvio/scarico tramite script di Marco: `esegui_point3_fps_smoke.bat` / `scarica_point3_fps_smoke.bat`. Nessun job inviato dall'assistente, nessun identificativo/esito osservato, nessuna promessa di coda o capacità. Poi verificare output GPU ed elaborare i completamenti del campione scelto. Per ora il punto 2 può provare la rappresentazione osservata accumulata; il campione senza Nuova track non equivale a training completo. Scelta del test indipendente e beneficio sul tracking restano separati. Nessun push o invio al compagno.

## Punto 3: baseline e replay locale verificati, GPU ancora da eseguire — 22 novembre 2026

Baseline diagnostica addestrata sui 3312 esempi simulati: 13 identità training, due calibrazione e due valutazione descrittiva. Replay completo del percorso approvato registrazione-per-vista: 446 esempi originali, 414 query utilizzabili, 263 versioni di forma, 14 tracce confermate; 353 query con memoria corretta precedente. Verifica indipendente: 3391 riferimenti strettamente passati, input numerici byte-identici e target preservati, zero contaminazioni temporali rilevate. Suite locale: 131 casi, 129 passati e due saltati (motmetrics).

Limite rilevante: nella valutazione simulata la politica iniziale ammette 62/194 errori eccessivi. Alternativa prudente preparata come proposta (preferenza di Marco ancora pendente), budget empirico 5% per identità di calibrazione, soglia scelta solo lì; su due identità di valutazione ammette 30/194 errori eccessivi. Prova di movimento noto: iniziale 16/17 ammesse, sette eccessivamente errate; prudente 8/17 ammesse, tutte entro la tolleranza. Nessuna garanzia su movimento reale o beneficio di tracking.

Export iniziale in `outputs/point3_training_export_20261122_v1/`; replay comparativo prudente in preparazione, non dichiararlo già concluso. Input FPS/worker/lettore per il punto 2 realizzati e testati; ricostruzioni neurali nuove NON eseguite. Prova HPC limitata a quattro input preparata e proposta a Marco tramite `strumenti_hpc/esegui_point3_fps_smoke.bat`; nessun job di questa prova inviato dall'assistente, nessun identificativo osservato. Guida: [POINT3_PROTOTYPE.md](../codice_superato_20261126/integration_prototype/POINT3_PROTOTYPE.md). Il campione originale non contiene Nuova track: non equivale al training completo del punto 2.

## Driver P01_02 e pacchetti pronti — 22 novembre 2026

Su richiesta di Marco implementato driver portabile DA-only e allineamento scena separato, con SuperFlex grezzo/allineato, join originale, quota/cache/lock e consegna portabile. ZIP completo circa 22 MB e versione repo circa 128 kB senza pesi/dati/accessi; [resoconto, verifiche e limiti](../PACCHETTO_HPC_P01_02_20261122.md). Sette test locali passati, hash/CRC/sintassi verificati. Nessuna pubblicazione o esecuzione HPC. Input P01_02, ambiente Linux/CUDA e pilota reale ancora da verificare. Il vecchio driver P01_01 resta storico per le cache esistenti: nessuna migrazione della run attuale eseguita. Questa voce supera le note di driver/pacchetto ancora da implementare, non i limiti operativi.

## Conservazione compatta approvata e verifica CPU — 22 novembre 2026

Marco autorizza script verificati, eliminazione dei derivati recuperabili, memoria esplicita dei risultati non conservati per intero e misura della capacità. [Metodo, verifiche e stato della migrazione](../COMPATTAZIONE_HPC_20261122.md). Superata la precedente sola proposta.

Il replay GPU 785079 differisce nelle assegnazioni fino a 0.00391525 al primo controllo; non basta a recuperare esattamente la diagnostica. Si conservano quindi solo le matrici originali in archivio per blocco e la piccola palette casuale dei PLY; input, superficie e diagnostica completa vengono rigenerati su CPU. **18/18 checksum identici** nel campione del job 785102 e otto test locali di sicurezza passati. **Esecuzione conclusa:** 785105 e audit 785556 COMPLETED 0:0; 46080 derivati rimossi dopo verifica individuale, recupero finale/descrittori/ripartenza passati. Politica futura abilitata, dati osservati/mappe/parametri/protocollo invariati. Recuperati circa 3.3 GiB netti, quota 41.92/46.56 GiB; proiezione ordine 160 GiB complessivi: **non sufficiente per tutti i blocchi**. Nessun rilancio dell'arricchimento o riduzione aggiuntiva decisi qui; coda vuota all'ultimo controllo.

## Revisione approvata del punto 3 — 22 novembre 2026

Marco autorizza completamento autonomo del prototipo e approva esplicitamente registrazione di ogni vista sulla forma accumulata, con fusione solo dopo verifica appresa, anche dopo movimento. Per questo prototipo è superato il requisito preventivo di certificare la staticità e mantenere collocazioni separate; il percorso storico resta disponibile. Campione simulato sufficiente per iniziare, con limiti dichiarati; non bloccare il training su una certificazione completa delle coppie reali. Baseline leggera autorizzata per il prototipo, non sostituzione implicita del modello principale negli esperimenti definitivi. Implementazione/verifiche in corso; nessuna efficacia reale già dimostrata.

## Dati del verificatore: componente simulata pronta — 22 novembre 2026

Su autorizzazione di Marco preparati e verificati 3312 esempi da 414 nuvole locali, con crop/rumore e trasformazioni rigide note; nessun gate usato come etichetta. Partizione diagnostica per identità entro P01_01: 1432 training / 1880 validazione, non test indipendente. Tre test passati e verifica indipendente di tutti i target/hash, differenza massima 8.43e-16. [Dati, codice e limiti](../DATI_VERIFICATORE_20261122.md).

Il primo passaggio è completato solo per i dati simulati: zero coppie reali certificate statiche, realismo delle perturbazioni da validare. Nessun training, inferenza, accesso HPC o export della memoria per il punto 2. Prossimo passo: evidenze reali indipendenti e prove del verificatore sul campione; non dichiarare concluso il punto 3. Configurazione e split diagnostici non fissano il protocollo finale.

## DA completo, MoGE campione e P01_02 — 22 novembre 2026

**Scelta esplicita di Marco:** DA su tutta la copertura e MoGE solo su campione di confronto; P01_02 al compagno e P01_01 a Marco. Motivazione: concentrare risorse sul ramo principale, coerente con DA allineato per la memoria; non è prova di superiorità generale. Evidenze/limiti e preparazione in [resoconto dedicato](../RUOLI_DA_MOGE_E_CONSEGNA_P01_02_20261122.md). Superate le precedenti indicazioni di generazione completa DA+MoGE; preservati esiti e output storici. Decisione documentata, non ancora applicata al driver o ai job. Campione MoGE e ruolo valutativo P01_02 ancora da fissare.

## Secondo HPC del compagno - 22 novembre 2026

Marco manifesta intenzione di usare anche HPC del compagno e chiede cosa condividere. Proposta operativa: pipeline/configurazione/pesi/input identici, blocchi esclusivi e prova comune; seed non garantisce identità numerica assoluta. Driver locale con auto-invio +2 da limitare. Collo di bottiglia verificato disco/inode; due quote non garantiscono capacità sufficiente. Nessuna ripartizione fissata, nuovo pacchetto preparato o job avviato.

## Capacità HPC: analisi e proposta, non cambio del protocollo — 22 novembre 2026

Marco domanda perché lo spazio sia esaurito e se si possano gestire meglio i file per completare tutti i blocchi. Verificata la sovrapposizione di artefatti SuperFlex e la cache per frame entro blocco; documentati campioni e [strategia di conservazione](../GESTIONE_SPAZIO_HPC_20261122.md). Il formato attuale cresce oltre quota e quasi esaurisce anche gli inode; eseguire in serie o comprimere soltanto gli archivi non garantisce la soluzione.

**Proposta:** deduplicazione per frame, intermedi fino ai consumatori, forma parametrica con PLY rigenerabili dopo prova, contenitori indicizzati e gestione progressiva. **Limiti/conseguenze:** contratti di cache e lettori da adattare, allineamento DA da completare prima di scartare mappe, dati osservati da preservare; budget di 50 GB ancora da dimostrare. Nessuna approvazione presunta per modificare copertura, precisione, campionamento o confronto DA/MoGE. Eseguita solo analisi; nessuna nuova cancellazione, inferenza o ripresa.

## HPC controllato: 15 blocchi conclusi, stop preventivo per quota — 22 novembre 2026

Verifica live delle 11:31:28: **coda vuota**, 15/216 blocchi (0–14), **7680 nuove osservazioni** esportate. Conteggi ricalcolati su tutti i 15 indici: 7680 ready per ciascuna delle quattro rappresentazioni DA/MoGE punti/SuperFlex. Sette blocchi in più dopo la pulizia; non conclusa la run. **45.30/46.56 GiB**, circa 1.26 GiB liberi; 485960/500000 file.

Ultimo blocco terminato con successo alle 00:26:02; **783835 e 783852** fermati preventivamente con codice **75**, spazio sotto la riserva di 2 GiB. Nessun job attualmente attivo/in attesa. Prossimi mancanti: ramo 0 blocco 16, ramo 1 blocco 15. [Accounting, percorsi e limiti](../CONTROLLO_HPC_20261122.md). Risolvere conservazione/compattazione degli output e quota file prima di nuovi invii. Nessun rilancio o cancellazione eseguiti; scelte scientifiche invariate. Questo stato supera le precedenti note RUNNING serali.


## Mesh SuperFlex: pacchetto pronto per il compagno — 22 novembre 2026

Su richiesta di Marco creato [pacchetto e documentazione](../PACCHETTO_MESH_SUPERFLEX_20261122.md): `shared_exports/compare200_superflex_meshes_v1.zip`, 54696713 byte (circa 55 MB), SHA-256 `22f14355067b613bb1fc2e61b9584257a675034b6d862dca85997289a6eea210`. Stesse 299 osservazioni del vecchio ZIP; 890 PLY (299 DA grezzo/293 DA allineato/298 MoGE), indice JSON e 897 righe CSV comprese sette assenze motivate, report e verificatore incluso. Hash delle nuvole rispetto a report e vecchio ZIP, geometria, normalizzazione, CRC e 1786 checksum verificati; nessuna nuova inferenza. Join observation_key, senza inventare detection_idx/track_id; coordinate camera, campione non intero video. Pronto localmente, nessun invio esterno o pubblicazione GitHub. Le note precedenti di pacchetto privo di mesh riguardano i due ZIP storici, non questa consegna.


## Disponibilità delle mesh richieste dal compagno — 22 novembre 2026

Marco riferisce la richiesta di `reconstruction.ply`. Verifica locale: nel campione compare200 sono presenti 890 file PLY di ricostruzione (299 DA grezzo, 293 DA allineato, 298 MoGE; configurazioni diverse, non 890 osservazioni indipendenti). Esempio DA: `outputs/compare200_749968/P01_01/predictions_da_raw/frame_0000002893__a00/reconstruction.ply`. Presenti ulteriori mesh nei risultati storici; non dedurne copertura completa P01_01 o stato live della nuova run.

Verificati gli ZIP: `shared_exports/compare200_tracking_inputs_v1.zip` contiene RGB/maschere/nuvole NPZ, zero PLY; `strumenti_hpc/campaign_20261115_v1_estratto.zip` contiene quattro file di metadati/tracce, zero PLY. La mancanza nel pacchetto GitHub non significa ricostruzioni assenti. Nessuna nuova inferenza, copia, pubblicazione o invio al compagno. Per un'eventuale consegna delle mesh mantenere indice osservazione/sorgente e chiarire campione richiesto.


## Pubblicazione verificata a chiusura della sessione

Su richiesta di Marco, controllo complessivo e push eseguiti. Commit
[5827c32](https://github.com/Federico-cia/Whareformer-SuperFlex-Project/commit/5827c323854d8a4f776d2417dd43e7c1ea4c328d)
pubblicato su **main**, riferimento remoto verificato identico tramite Git.
48 file: primo nucleo del punto 3, dati oracle/audit in codice portabile,
evidenze numeriche selezionate, schede confermate della mappa e memoria corrente.
Contributi del collega e storia preservati; nessun force-push.

Verifiche della copia pubblicabile: **105 casi, 103 superati e due saltati**
(motmetrics assente); 636 collegamenti, 53 sorgenti Python e 222 hash senza
errori; mappa 39 riquadri/49 collegamenti/792 campi e copia offline coerenti.
Scansione finale dei 48 file senza riscontri per pattern sensibili, dati pesanti
o accessi personali, nei limiti del controllo. Archivi completi, immagini,
nuvole, pesi e strumenti di accesso privati restano fuori da Git.

Il problema di capacità degli output è rinviato da Marco alla prossima sessione.
Il punto 3 resta incompleto sul piano di training e validazione; il push non
certifica efficacia scientifica. Gli stati HPC restano quelli datati negli
ultimi resoconti, senza nuova interrogazione durante la pubblicazione.
Le note precedenti di pubblicazione preparata/non eseguita sono cronologia.

## Spazio recuperato e nuova ripresa — 21 novembre 2026

**Verifica successiva delle 23:51:38:** 783790/783791 entrambi RUNNING a 3m56s su gnode03; superato l'arresto precedente nelle nuvole, ora blocco 8 con 309/312 report DA/MoGE e blocco 9 con 286/288. Quota 41.19/46.56 GiB (circa 5.37 GiB liberi), otto blocchi ancora conclusi; SuperFlex dei nuovi blocchi non ancora verificata.

Marco autorizza pulizia e, esplicitamente, copia/archiviazione dei tracciati conclusi sul PC. Verificati due volte 377 file (5.47 GiB) e conservati in archivio locale di 636594519 byte con ledger/hash, prima di rimuovere le sole copie remote. Runtime, geometrie e input attuali preservati. Quota scesa da 46.35 a 40.88 GiB su 46.56; archivio da NON eliminare. [Operazioni, percorsi e ripristino](../PULIZIA_E_RIPRESA_HPC_20261121.md).

**Job correnti:** 783790/783791, rami 0/1 dai blocchi 8/9, RUNNING su gnode03 al controllo 23:49:54 (2m11s). Preflight quota positivo anche sul nodo di calcolo. Otto blocchi conclusi a quel controllo. I tentativi 783750/751 sono falliti dopo MoGE anche su nodo diverso; 783782/783783 fermati prima delle inferenze per helper quota assente, poi corretto. Nessun precedente tentativo va considerato attivo.

Guard di quota a ogni blocco: riserva operativa 2 GiB/12000 file, stop esplicito codice 75 quando insufficiente; fallback nativo BeeGFS verificato. Tolta l'esclusione del nodo che non risolveva. Nessuna modifica scientifica. **Capacità ancora aperta:** costo misurato 0.64 GiB/blocco, estrapolazione circa 138 GiB/216 blocchi; la pulizia non basta a garantire completamento nella quota di 50 GB. Occorre compattare la conservazione senza perdere informazione necessaria o reperire capacità. Nessuna riduzione di copertura o sorgenti approvata in questa fase. Non promettere funzionamento ininterrotto notturno.


## Ripresa interrotta; quota personale quasi piena — 21 novembre 2026

Aggiornamento successivo: 783750/783751 hanno superato MoGE ma sono poi entrambi FAILED 1:0 alle 23:23:53 anche su gnode03, durante le nuvole. La precedente nota RUNNING è storica: il solo cambio di nodo non risolve. Diagnosi con `myquota`: 46.35 GiB usati su 46.56 GiB, circa 0.21 GiB disponibili; il precedente df del filesystem totale non misurava questo limite personale. Quota quasi esaurita è un problema verificato e spiegazione plausibile degli errori di scrittura/silenzi; risoluzione dello spazio e successiva ripresa ancora in corso. Nessun altro job inviato dopo questo arresto. I parziali sono preservati. Non dichiarare la run attualmente in avanzamento senza nuova verifica.


## HPC riavviato su richiesta di Marco — 21 novembre 2026, 23:23

Marco richiede «Fallo ripartire». Diagnosi e ripresa eseguite con accesso esistente autorizzato per l'azione: **783750 e 783751 RUNNING su gnode03**, rami 0/1 dai blocchi 8/9. **MoGE superato: 512/512 ready in entrambi**, DA già pronta, nuvole in costruzione. Ultimo controllo 23:23:51, rispettivamente 3m14s/3m08s; 8/216 blocchi ancora conclusi a quel momento. Catena automatica preesistente preservata, nessun duplicato o reset delle cache.

Escluso gnode02 dai job e successori come intervento controllato dopo quattro arresti osservati durante MoGE, senza pretendere diagnosi hardware conclusiva. Batch remoto salvato in backup e arricchito di log; dati/modelli/codice scientifico invariati. [Intervento, hash, log e ricevute](../RIPARTENZA_HPC_20261121.md). Non reinviare mentre i rami sono in coda. SuperFlex dei nuovi blocchi e completamento integrale ancora da verificare; nessuna sorveglianza permanente avviata. Questo stato supera le precedenti note di coda vuota/run ferma. Audit e sviluppo punto 3 restano nello stato documentato.


## Chiusura sessione e ripresa successiva — 21 novembre 2026

Marco chiede di chiudere la sessione e proseguire domani con il prossimo problema del TODO. Nessuna nuova scelta metodologica o attestazione di chiusura del punto 3: piano approvato, primo nucleo implementato e testato (103 test superati, due saltati), audit 783586 acquisito e interpretato. Riferimenti: [implementazione](../IMPLEMENTAZIONE_PUNTO3_20261121.md), [audit](../RISULTATI_AUDIT_AMMISSIONE_20261121.md).

**Situazione da non perdere:** arricchimento fermo a 8/216 blocchi, riprese 783490/783491 FAILED 1:0 e nessun job in coda nell'ultimo controllo delle 23:01. Non avanza automaticamente durante la notte. Diagnosi aggiornata predisposta ma non ancora eseguita: esito_diagnosi.txt è ancora quello delle 20:39 sui vecchi job. Marco può eseguire `strumenti_hpc/esegui_diagnosi_hpc.bat` alla ripresa; assistente senza accesso HPC diretto, nessun rilancio prima della lettura dell'esito.

**Punto 3 ancora aperto:** staticità/target reali da validare, dati e training del verificatore principale, parametri selezionati sullo sviluppo, worker SuperFlex con FPS e validazione del caso dopo spostamento. Le 438 nuvole allineate sono locali e consentono lavoro indipendente dalla run. Test set indipendente ancora prioritario; punto 2 al compagno. Le modifiche di questa sessione sono locali, non pubblicate. Non riaprire decisioni approvate né rilanciare audit concluso. Nessuna ulteriore azione indispensabile per chiudere la chat; riprendere da questi pendenti quando Marco torna.


## Audit acquisito; arricchimento fermo — 21 novembre 2026, esiti 23:01–23:06

Marco esegue gli script: **783586 COMPLETED 0:0, 16m53s**, sette hash verificati; 446 osservazioni, 438 allineamenti validi e nuvole locali finite, otto fit con alpha negativo. Confronto appaiato su 415 coppie: sovrapposizione mediana 3.27% grezza → 22.80% allineata (28.08% → 68.16% nel terzile di minore spostamento, non staticità certificata). 24 osservazioni con sole maschere del catalogo. Nessuna etichetta di fusione corretta ancora certificata: mantenere limiti di staticità, simmetrie ed errori condivisi. [Risultati, provenienza e interpretazione](../RISULTATI_AUDIT_AMMISSIONE_20261121.md).

**Arricchimento:** coda vuota, 8/216 blocchi, nessun riepilogo finale; riprese 783490 e 783491 entrambe FAILED 1:0. Causa non identificata dai log disponibili. Aggiornata la diagnosi di sola lettura per questi job e per gli stadi parziali; prossimo intervento di Marco: `strumenti_hpc/esegui_diagnosi_hpc.bat`, poi leggere `esito_diagnosi.txt` prima di riprendere. Nessun accesso diretto HPC, invio o training dell'assistente. Le nuvole locali consentono di proseguire la preparazione dei dati da trasformazioni note senza attendere la run completa. Decisioni metodologiche approvate invariate.


## Punto 3: prima implementazione autorizzata ed eseguita — 21 novembre 2026

Marco autorizza di procedere secondo il piano approvato iniziando dalle parti indipendenti dall'audit. Implementati allineamento DA→scena con fallimento esplicito, memoria pesata a stati senza vista fissa, separazione forma/collocazione e percorso esplicito dopo spostamento, FPS 4096 con provenienza, contratti del verificatore, baseline regressiva addestrabile e replay/adapter del coordinatore. [Dettagli, verifiche e limiti](../IMPLEMENTAZIONE_PUNTO3_20261121.md); [guida software](../codice_superato_20261126/integration_prototype/SCENE_MEMORY.md).

**Verificato localmente:** 105 casi, 103 superati e 2 saltati per motmetrics, inclusi 23 nuovi test tutti passati; nessuna inferenza neurale reale. Il verificatore principale non è addestrato: senza modello non si confermano/fondono ipotesi. Mancano evidenze validate di staticità, calibrazione sullo sviluppo, collegamento FPS al worker SuperFlex e validazione reale dopo spostamento. Il runner storico resta distinto e invariato nei suoi algoritmi; la nuova memoria non è già la pipeline sperimentale completa.

**Audit/HPC:** nessun accesso diretto o job in questa fase; stato live ignoto. Marco deve avviare `strumenti_hpc/esegui_controllo_hpc.bat` e `esegui_scarica_audit.bat`; scarico aggiornato per il job 783586, con accounting, hash e log anche parziali, nuova cartella a ogni tentativo. Poi interpretare gli esiti prima di training/ripresa. Nessun nuovo metodo principale, parametro calibrato, modifica della mappa o pubblicazione. Log e ricevuta in `outputs/point3_implementation_20261121/`.


## Ricognizione di ripresa — 21 novembre 2026

Confrontati riassunto dell'altra chat, documenti correnti, codice, ricevute locali e schede della mappa. [Stato consolidato, differenze e limiti dell'audit](../RICOGNIZIONE_RIPRESA_PUNTO3_20261121.md). Nessuna nuova scelta o esecuzione: piano approvato del verificatore/memoria ancora da implementare nei moduli correnti, che conservano gate fissi e prima vista. Scala 9–23% = variabilità del rapporto allineata/grezza, non errore vero certificato. Audit: staticità non certificata; errore denominato di superficie è spostamento punto a punto, non invariante alle simmetrie; non esporta tutte le pose candidate. Tenerne conto prima di costruire target.

Stato HPC corrente NON verificato: ultima verifica documentata squeue vuota, senza accounting/esiti successori; RUNNING storici non attuali. Prossimo passo: controllo e scarico audit avviati da Marco con gli script predisposti; assistente senza accesso diretto HPC. Preservate tutte le decisioni approvate e la storia; nessun training, job o pubblicazione in questa ricognizione.


## Passaggio corrente — 21 novembre 2026, sera

**Questo blocco prevale sulle sezioni sottostanti, che sono cronologia.** Punto 3 (ammissione e aggiornamento della memoria geometrica) seguito da Marco; punto 2 dal compagno; punti 1 e 4 dopo. Decisioni e piano in [SUPERVISIONE_AMMISSIONE_20261121.md](../SUPERVISIONE_AMMISSIONE_20261121.md), sezione «Sintesi corrente»; registro in [REGISTRO_DECISIONI.md](REGISTRO_DECISIONI.md).

- **Decisioni del punto 3:** profondità DA allineata alla mesh della scena e riferimento scena tramite pose EPIC-Fields (procedura Whareformer); MoGE solo confronto; vista non fusa se l'allineamento fallisce. Memoria senza vista fissa; forma separata dalla collocazione; stati confermati nel tempo (DenStream adattato); accumulo con fusione dei duplicati e 4096 punti FPS per SuperFlex. Verificatore appreso sulla coppia allineata, classificatore sulle diagnostiche come base, verificatore preaddestrato come confronto. Prima versione con fusione solo da fermo; **obiettivo non negoziabile: fusione anche dopo uno spostamento**. Parametri scelti solo su sviluppo. Posizione per il tracking: quella di Whareformer.
- **Valutazione:** P01_01 è video di training, quindi sviluppo; il test set è priorità da discutere (TODO).
- **Operativo:** run di arricchimento P01_01 (110590 osservazioni, 216 blocchi) in corso con catena GPU; ripresa 783490/783491 dai blocchi 8/9. Audit del punto 3 783586 inviato. L'assistente non accede direttamente all'HPC: script in `strumenti_hpc/` avviati da Marco con doppio clic (controllo, diagnosi, ripresa, audit, scarico risultati). Nessun training avviato.
- **Mappa HTML:** schede R09, R12, R28, R32, R34 aggiornate con le decisioni (testi confermati da Marco); non ancora pubblicata.

## Fusione dopo uno spostamento: obiettivo non negoziabile — decisione di Marco, 21 novembre 2026

La fusione nella forma delle viste raccolte dopo uno spostamento dell'oggetto è l'obiettivo da raggiungere; la versione con fusione solo da fermo è una tappa temporanea finché i dati non bastano. Conseguenze proposte: memoria progettata da subito con forma e collocazione separate; il verificatore va addestrato e validato anche sul caso «dopo spostamento»; etichette per questo caso costruite applicando spostamenti rigidi noti alle coppie reali di oggetti fermi (viste parziali e rumore reali, movimento simulato), integrate da sintetico. Riportato in mappa (R34). Supera la formulazione «da testare con più dati» della voce precedente per questo aspetto.

## Piano del verificatore — decisione di Marco, 21 novembre 2026

Approvato il piano proposto: dopo l'audit su CPU, prima versione con fusione solo negli intervalli in cui l'oggetto è fermo nel riferimento scena (stati separati dopo uno spostamento); verificatore appreso addestrato su viste parziali simulate con errori realistici e valutato su coppie reali di oggetti fermi (indipendenti dalle pose per il training); verificatore preaddestrato esistente come confronto rapido; classificatore sulle diagnostiche come confronto di base. Da testare con più dati: etichette reali a più livelli, valutazione sull'intero ciclo, fusione dopo spostamento tramite registrazione alla forma accumulata. Riportato in mappa (R32, R34; la vecchia nota «concordare i criteri con il compagno» è superata dalla divisione del lavoro).

## Dettagli sulla scala — decisioni di Marco, 21 novembre 2026

MoGE resta solo come sorgente di confronto, non della memoria geometrica. Se l'allineamento alla scena fallisce, la vista non viene fusa nella forma (può servire al confronto delle forme). Accettato il rischio di errori di posa/scena condivisi fra ingresso ed etichette, mitigato da etichette sintetiche indipendenti dalle pose. Riportato nelle schede R09, R12, R28 della mappa.

## Verificatore appreso dell'ammissione — indicazione di Marco, 21 novembre 2026

Scelta: partire dal verificatore appreso sulla coppia di nuvole allineate (tipo FACT/Decision PCR/Deep-PE) e calcolare il classificatore leggero sulle diagnostiche come confronto di base; sovrapposizione per punto (tipo PREDATOR) considerata e non scelta. Annotato nella scheda R32 della mappa con testo confermato. Audit di fattibilità approvato su CPU dell'HPC (non sul PC di Marco). Target, etichette e punto operativo del verificatore ancora in discussione.

## Scala della memoria geometrica: DA allineato alla scena — decisione di Marco, 21 novembre 2026

Scelta: la memoria geometrica usa la profondità DA allineata alla mesh della scena (metodo originale Whareformer) e il riferimento scena tramite pose EPIC-Fields; DA grezzo solo come ripiego segnalato. Motivazione di Marco: aderenza al metodo di Whareformer è giustificazione sufficiente; non richiesta dimostrazione di superiorità. Limite registrato: Whareformer usa la profondità allineata per un centroide per osservazione, noi per nuvole complete e fusione multivista; resta raccomandato un controllo di sanità (tasso di fallimento, coerenza su oggetti fermi) come monitoraggio, non come prova comparativa. Non ancora implementato.

## Memoria geometrica: obiettivi e principio di accumulo — indicazioni di Marco, 21 novembre 2026

- La posizione per il tracking resta quella della memoria posizione originale di Whareformer (finestra di un secondo, vicino più prossimo); la memoria geometrica deve fornire soprattutto 4096 punti ben distribuiti su tutto l'oggetto per SuperFlex. Orientamento/collocazione della forma nella scena restano tema del punto 4.
- Accumulo: decisione a livello di frame (ammettere o no la vista), poi a livello di punto si fondono o si scartano i punti troppo vicini a punti esistenti e si conservano quelli che aggiungono superficie. Dettagli tecnici (raggio, filtri, output FPS) da definire; osservazioni dell'assistente nel resoconto del punto 3.
- Parametri della politica di memoria: selezionabili dai dati solo su sviluppo, con target diretti e IDF1 come verifica finale; mai sul test.

## Memoria geometrica senza vista ancorata — indicazione di Marco, 21 novembre 2026

Scelta: abbandonare la conservazione fissa della prima vista. Motivazione di Marco: non ha senso privilegiare la prima osservazione; preferenza per pesi per punto (recenza, copertura) con costo contenuto. Limite: nuova politica non ancora specificata né implementata; la prima vista oggi definisce anche il riferimento della memoria, quindi la modifica va coordinata con la scelta del riferimento (camera o scena allineata). Dettagli in [SUPERVISIONE_AMMISSIONE_20261121.md](../SUPERVISIONE_AMMISSIONE_20261121.md).

## Supervisione indipendente per l'ammissione — analisi, 21 novembre 2026

Evidenza: pose EPIC-Fields per tutti i frame osservati P01_01 e mesh di scena disponibili; la memoria attuale lavora in coordinate camera con scala inter-vista non verificata. Proposte dell'assistente, non decisioni: separare target di identità (ledger oracle), posa (trasformazioni note su viste simulate; posa relativa dalle camere solo su coppie statiche con staticità stabilita senza i gate) e utilità (viste reali escluse). Apprendere il criterio non elimina la definizione del target né il costo relativo degli errori: da decidere esplicitamente. Dettagli e percorso minimo in [SUPERVISIONE_AMMISSIONE_20261121.md](../SUPERVISIONE_AMMISSIONE_20261121.md). Nessun training, job o soglia modificati.

## Applicazione dei testi revisionati — 21 novembre 2026

Marco conferma e richiede applicazione e pubblicazione dei vecchi commenti revisionati. Applicati 135 campi a sette riquadri e otto collegamenti, con le ultime formulazioni generali senza riferimenti alle singole esecuzioni. Struttura e altre schede conservate; backup locale precedente disponibile. Pubblicazione completata su main: https://github.com/Federico-cia/Whareformer-SuperFlex-Project/commit/9fe32e6ed8752fddb2c5850e254682bab8f6e0a6. Verificati servizio, copia offline, collegamenti e integrità dei contenuti.

## Criteri di ammissione appresi — indicazione di Marco, 21 novembre 2026

Marco richiede che le soglie di accettazione siano apprese dai dati anziché imposte manualmente; obiettivo esplicito conservare viste parziali valide. Richiede spiegazione di parzialità, ambiguità, regole correnti e alternative di validazione con pro/contro. Direzione approvata: apprendimento del criterio; modello, target, loss e protocollo non ancora scelti. Nessun training, codice, soglia o job modificati.

Verificato cloud_memory.py/cloud_updater.py: trasformazione rigida senza stima scala; supporto in entrambe le direzioni almeno 0.65 entro 0.08R; q90 dell'80% più vicino non oltre 0.15R; alternative entro 5% dello score più epsilon rifiutate se differiscono oltre 15 gradi o spostano il centroide oltre 0.08R. Basta un gate fallito. R è il raggio RMS del riferimento fit; rapporto dei raggi registrato, non gate autonomo. Query separate dal fit, non viste indipendenti. Inizializzazione senza confronto con memoria precedente, con soli controlli di validità dell'input.

Proposte da discutere: classificatore leggero sulle diagnostiche, criterio condizionato alla sovrapposizione/affidabilità dei punti, oppure apprendimento dell'utilità della fusione. Evitare target ricavati dai gate stessi: replicherebbero le euristiche. Identità oracle non certifica posa o scala. Possibile supervisione automatica con trasformazioni note su dati sintetici/crop, verifiche RGB multivista e viste reali escluse; limiti rispettivi: domain gap, dipendenza da pose/visibilità/movimento, validazione geometrica reale non ancora disponibile. Vincolo precedente di nessuna nuova annotazione manuale preservato. Separare dati per oggetto/sequenza e valutare errori di ammissione/rifiuto e qualità della memoria; nessuna opzione già adottata. Fonti primarie consultate per fattibilità concettuale, non compatibilità EPIC verificata: PREDATOR (CVPR 2021, overlap appreso) e Deep Global Registration (CVPR 2020, affidabilità delle corrispondenze appresa).


## Priorità e divisione del lavoro aggiornate — 21 novembre 2026

Marco comunica che il compagno segue il punto 2 (integrazione della forma nel matcher), mentre Marco prende in carico il punto 3 (ammissione dei punti nella memoria geometrica). Punti 1 (confronto delle forme) e 4 (collocazione/aggiornamento nella scena) dopo la risoluzione di entrambi. Richiede di procedere sul punto 3 iniziando dal recap di stato e criticità: superato il precedente rinvio della revisione dei gate, conservato sotto come storia. Nessuna nuova soglia, alternativa o protocollo già adottati; nessuna modifica del codice o nuovo job in questo passaggio. Nessun metodo o risultato del compagno comunicato.

Ricognizione conclusa sui resoconti esistenti: 31 fusioni DA/40 MoGE per variante nella campagna, senza validazione fisica indipendente; audit del prefisso con rifiuti per sola ambiguità e sovrapposizione asimmetrica compatibile con parzialità. Prossimo passo proposto, da definire: validazione indipendente di ammissioni e rifiuti, distinguendo simmetrie, parzialità, scala e identità. I controlli di scala necessari alla registrazione restano nel punto 3. Evidenze e limiti in [campagna](../RISULTATI_CAMPAGNA_HPC_20261115.md) e [audit](../RIPRESA_HPC_20261114.md). Nessun nuovo esito sperimentale; stato del job di arricchimento non ricontrollato.


## Revisione dei collegamenti fra B01 e B07 — 14 novembre

**Richiesta ed esecuzione.** Marco chiede di commentare i collegamenti fra riquadri già commentati, con campi pertinenti, chiari e corretti. Compilate E01–E06, E08 ed E09 tramite servizio, revisionando i testi precedenti e completando i segnaposto. Verificati codice di ritaglio Whareformer e pipeline geometrica; nodi preservati e copia offline identica.

**Limite.** Testi descrittivi da revisionare, non nuovi risultati o cambi di metodo. E07 coinvolge B09 ancora da compilare. La rigenerazione delle feature e la validità della fusione restano aperte.

Aggiornato: 13 novembre 2026. Obiettivo: rendere ricostruibile il percorso scientifico per report e presentazione. Prime voci ricostruite dai documenti di progetto e dalla discussione del 9 novembre, poi aggiornamenti espliciti; non è una trascrizione completa delle conversazioni. Le date indicano le decisioni documentate, senza attribuire date precise dove mancano.

Ogni voce distingue scelta, ragione ed evidenza disponibile. Le revisioni successive non cancellano le scelte precedenti: ne spiegano il cambiamento. Stato operativo e attività in `STATO_LAVORO.md` e `TODO.md`.

## 1. Studiare la forma come informazione aggiuntiva — confermata il 4 novembre

**Scelta.** Verificare se confrontare la forma SuperFlex dell'osservazione corrente con forme SuperFlex conservate nelle track migliori l'associazione delle identità di Whareformer.

**Ragione.** Whareformer usa aspetto e posizione; una rappresentazione esplicita della superficie potrebbe fornire informazione complementare. La posizione XYZ da sola non descrive la forma.

**Limite.** È un'ipotesi sperimentale: integrazione tecnica, buona ricostruzione e miglioramento del tracking sono risultati distinti. Nessun beneficio è ancora dimostrato. Non rivendichiamo come nuova l'idea generale di usare geometria o superquadriche per l'associazione.

Fonte: `FASE_0.md`, §§2 e 5.

## 2. Usare EPIC-KITCHENS e mantenere confronti controllati — 4 novembre

**Scelta.** Usare il benchmark comune a Whareformer, con le stesse osservazioni, maschere, feature visive, XYZ, split ed evaluator nelle varianti confrontate. Sviluppo e test restano separati.

**Ragione.** Attribuire eventuali differenze al contributo della forma, evitando che dipendano da un detector, da posizioni o da dati diversi. EPIC dispone degli ingredienti documentati per collegare immagini, maschere e geometria.

**Conseguenza.** Prevedere Whareformer originale, variante SuperFlex e geometria semplice dagli stessi punti; verificare il recupero della baseline a contributo geometrico zero. IDF1 misura l'associazione, mPCL completa la valutazione; registrare anche fallimenti e costo. Il protocollo dettagliato non è ancora fissato.

Fonte: `FASE_0.md`, §§3–4.

## 3. Partire da SuperFlex robust preaddestrato — confermata entro il 4 novembre

**Scelta.** Usare il checkpoint robust per le nuvole parziali, senza training da zero; verificare prima un esempio degli autori sull'HPC.

**Ragione.** Le osservazioni monoculari mostrano solo parte dell'oggetto. La variante robust è progettata per input parziali; partire dai pesi disponibili rende il lavoro compatibile con risorse e scadenza.

**Evidenza.** L'esempio lampada ha completato inferenza ed esportazione, con controllo visivo. Questo verifica il funzionamento del componente, non la qualità sugli oggetti EPIC o il tracking.

Fonti: `FASE_0.md`; `VERIFICA_SUPERFLEX_744144.md`.

## 4. Limitare il primo pilota a P01_01 — 7 novembre

**Scelta.** Usare P01_01, presente nel train della configurazione ufficiale, per il primo controllo; preparare tre osservazioni della classe pan disponibili con RGB, maschera e posa.

**Ragione.** Verificare l'intera catena con pochi dati prima di estenderla, senza usare il test per le scelte iniziali.

**Limite.** I tre frame sono diagnostici: la categoria comune non certifica la stessa identità fisica. Non costituiscono un campione di valutazione del tracking.

Fonti: `FASE_0.md`, §3; `INPUT_EPIC_PILOTA.md`.

## 5. Usare inizialmente la profondità del percorso Whareformer — eseguito entro il 9 novembre

**Scelta.** Costruire punti degli oggetti con maschere VISOR e profondità Depth Anything V2, usando il percorso di allineamento alla scena derivato dal codice Whareformer.

**Ragione.** Verificare se la geometria già prevista dalla baseline fosse sufficiente anche per alimentare SuperFlex, limitando le componenti aggiuntive. I soli file XYZ per oggetto non contengono la superficie necessaria.

**Evidenza e limite.** Profondità e nuvole sono state prodotte e controllate. La prova è rimasta in unità scena, senza equivalenza metrica con la baseline certificata. Non era una replica della pipeline RGB SuperFlex.

Fonti: `STATO_LAVORO.md`; `VERIFICA_PROFONDITA_744902.md`; `VERIFICA_GEOMETRIA_747518.md`.

## 6. Diagnosticare le forme prima di estendere gli esperimenti — 9 novembre

**Motivo della revisione.** SuperFlex ha prodotto output numericamente validi sui tre input EPIC, ma forme poco fedeli: prime due squadrate, terza più arrotondata senza manico affidabile.

**Scelta.** Controllare orientamento, profondità grezza/allineata e checkpoint supervised/unsupervised, senza scegliere a posteriori la rotazione migliore per ogni frame.

**Evidenza.** Gli 84 casi del job 749200 mostrano forte sensibilità all'orientamento; nessuna correzione semplice risolve sistematicamente la qualità visiva. Il checkpoint unsupervised aderisce peggio ai punti osservati nei sei confronti; la profondità grezza aiuta due frame e peggiora il terzo con supervised.

**Conseguenza.** Nessuna evidenza per adottare il secondo checkpoint o una rotazione come soluzione. Le distanze dai punti osservati non misurano la correttezza delle parti nascoste né l'utilità per l'identità.

Fonti: `VERIFICA_SUPERFLEX_EPIC_749180.md`; `DIAGNOSI_SUPERFLEX_749200.md`.

## 7. Considerare MoGE-2 come controllo della sorgente geometrica — 9 novembre

**Scelta corrente.** Provare MoGE-2 sugli stessi RGB e maschere VISOR, mantenendo SuperFlex robust e lasciando invariati gli XYZ Whareformer.

**Ragione.** Dopo l'esito insoddisfacente, isolare l'effetto della sorgente geometrica. L'appendice D di SuperFlex descrive SAM3 → MoGE → robust; il riferimento bibliografico è MoGE-2. Questo motiva il candidato, senza garantirne la superiorità.

**Evidenza successiva.** Job 749539 e verifica 749582 completati, output scaricati e figure ispezionate (`VERIFICA_MOGE2_749539.md`). Tutti i pixel mantenuti, stessi indici campionati e stesso robust. Le prime due forme restano squadrate, la terza diventa una sola primitiva squadrata senza recupero convincente del manico. Residui ai rispettivi punti stimati maggiori in tutti e tre i casi; non sono accuratezza fisica.

**Conseguenza e limite.** Nessuna evidenza che sostituire la sorgente con MoGE risolva il problema; nessuna adozione finale né conclusione di non integrabilità. Il cambiamento include profondità, intrinseci stimati e assenza di allineamento alla scena, quindi non isola una causa unica. Proseguire verso la verifica del segnale d'identità; non assumere che ricostruzione tecnicamente valida significhi forma utile. Gli autori non specificano tutti i dettagli per replicare identicamente la figura RGB.

Fonti: `REPLICA_RGB_SUPERFLEX.md`; `manifests/rgb_sources.json`; [paper SuperFlex, appendice D e riferimento 33](https://arxiv.org/html/2607.01015).

## 8. Rivedere la priorità della replica completa con SAM3 — 9 novembre

**Scelta precedente.** Riprodurre prima l'intera pipeline RGB degli autori; da qui l'acquisizione dei sorgenti SAM3 e la verifica dei pesi, risultata HTTP 401 senza autenticazione.

**Revisione approvata.** SAM3 diventa opzionale. Per verificare l'integrazione usiamo le maschere VISOR già disponibili; l'accesso ai pesi SAM3 non blocca il lavoro.

**Ragione.** SAM3 serve a segmentare gli oggetti, mentre la domanda riguarda il contributo della forma all'associazione. Cambiare insieme segmentazione e geometria renderebbe meno interpretabili le differenze. La replica completa era un obiettivo distinto, non un prerequisito tecnico per integrare SuperFlex.

Fonti: `INTEGRAZIONE_DISCUSSIONE.md`; `TODO.md`; discussione del 9 novembre.

## 9. Verificare il segnale d'identità prima di attribuirgli un beneficio — piano approvato il 9 novembre

**Scelta.** Preparare osservazioni con identità fisiche verificate, ripetizioni da viste diverse e istanze diverse anche simili. Studiare stabilità e separazione delle forme, anche nei casi ambigui per aspetto/posizione.

**Ragione.** Una forma plausibile può cambiare fra viste della stessa istanza o essere simile per istanze diverse. Non occorre una ricostruzione perfetta, ma un segnale utile all'associazione.

**Conseguenza.** Le etichette d'identità servono per sviluppo e valutazione, non per decidere associazioni o aggiornare la memoria durante il tracking misurato. Questa verifica non sostituisce la valutazione completa.

Fonte: `TODO.md`, punti 3 e 6.

## 10. Preparare un'integrazione minima senza fissarla come metodo definitivo — proposta del 9 novembre

**Candidato.** Conservare i modelli congelati e correggere i logits Whareformer prima della softmax con un contributo derivato dalla distanza fra forme. Calibrare sullo sviluppo includendo peso zero.

**Ragione.** Il checkpoint Whareformer combina due segnali, aspetto e posizione. Aggiungere direttamente una terza distanza al suo embedding richiederebbe modificare e adattare il modello. La fusione esterna permette un primo confronto con minori modifiche.

**Ancora aperto.** Distanza, trattamento di scala/rotazione, capacità e aggiornamento della memoria, peso e soglia neutra. Non confrontare vettori grezzi di primitive; ordine e decomposizione possono cambiare. Tenere la memoria causale, gestire forme mancanti e misurare la contaminazione da associazioni errate. Anche lasciando invariato il logit New Track, la softmax può cambiarne la probabilità.

Fonti: `INTEGRAZIONE_DISCUSSIONE.md`; `TODO.md`, punti 4–6; codice locale `Whareformer-repo/src/models/whareformer.py` e `tracking/tracker/matcher/matcher_types.py`.

## 11. Ampliare il confronto prima di scegliere la sorgente — 9 novembre

**Scelta richiesta da Marco.** Testare nuove osservazioni con entrambe le sorgenti, senza fermarsi ai tre frame precedenti. Campione fissato: 16 nuovi frame disponibili, 27 osservazioni candidate di 11 categorie; maschere >=128 pixel, esclusioni dichiarate in `CONFRONTO_GEOMETRIA_ESTESO.md`. Includere anche Depth Anything grezzo per distinguere l'effetto dell'allineamento.

**Ragione e limite.** Tre frame non permettono un giudizio generale. L'estensione aumenta copertura e varietà, ma resta un campione dipendente di un solo video, senza geometria 3D ground truth; non produce automaticamente significatività statistica né una graduatoria di accuratezza assoluta. Registrare tutti i casi e i fallimenti prima di decidere la sorgente. Verifica dell'identità e valutazione del tracking restano necessarie.

**Evidenza successiva.** Job 749665/749728 completati: 16 nuovi RGB elaborati, 27 oggetti di 11 categorie in 11 frame, 81 output validi e tutte le dieci tavole ispezionate. Alcune forme semplici sono riconoscibili, molte padelle/piatti e completamenti restano deformati; nessun vantaggio visivo sistematico MoGE. DA ha residui medi ai rispettivi punti inferiori; non sono accuratezza fisica. Nessuna sorgente finale adottata. Resoconto `CONFRONTO_GEOMETRIA_ESTESO.md`.

## 12. Confronto su 200 immagini prima della scelta geometrica — 9 novembre

**Decisione approvata da Marco.** Confrontare le stesse immagini sui due rami, senza adottare Depth Anything per sola compatibilità con Whareformer. Obiettivo 200 nuovi frame, 40 in ciascuno di cinque video del train/partecipanti distinti, prima di vedere gli output. Maschere e SuperFlex comuni, DA grezzo/allineato come controllo; protocollo `CONFRONTO_200_IMMAGINI.md`.

**Motivazione e limiti.** I campioni precedenti di un solo video non sostengono una scelta generale. Il numero maggiore amplia copertura, ma non crea ground truth geometrica né indipendenza statistica. Nessun vincitore assunto; separare affidabilità/costo, giudizio qualitativo, fitting e successiva utilità per identità/tracking. Budget iniziale circa un'ora di calcolo da verificare sul primo blocco; acquisizione separata. Stato: acquisizione 749955 inviata, nessuna nuova inferenza ancora verificata.

**Avanzamento:** acquisizione 749966 riuscita dopo correzione del percorso RGB P08_09, senza cambiare video; 200 immagini fissate e 299 candidati, GPU 749968 inviato. Prima dell'inferenza definiti controllo della sagoma riproiettata rispetto a VISOR e aggregazione per immagine/video; non accuratezza 3D, soprattutto in presenza di occlusioni. Diagnostiche numeriche su tutti i casi; lettura qualitativa di 12 osservazioni per video scelte a quantili dell'elenco eleggibile indipendentemente dagli esiti, tutti gli output conservati. Nessun risultato del confronto ancora dichiarato.

**Gestione del fallimento osservato:** 749968 si ferma nel quarto video per zero primitive attive con MoGE. Ripresa 750019 senza cambio di soglia/checkpoint e con riuso degli output completati; registrare il fallimento, non scegliere una nuova soglia sul caso. Al riepilogo condizionale affiancare una lettura descrittiva con output mancanti come sagoma vuota, applicata a tutti i rami. Questa lettura è stata aggiunta dopo l'emergere del fallimento e va dichiarata come tale.

**Esito successivo verificato:** confronto concluso in 26 min 48 s GPU, con 299 osservazioni in 200 immagini di cinque video. Su 298 osservazioni appaiate in 199 frame, IoU DA grezzo 0.4697 contro MoGE 0.4481; differenza media concorde in tutti i cinque video. In 120 frame prevale DA, in 79 MoGE. Mesh disponibili: 299 per DA grezzo, 293 per DA allineato, 298 per MoGE; fallimenti espliciti. Le 60 osservazioni qualitative prefissate mostrano ancora molti completamenti deformati. Resoconto `RISULTATI_CONFRONTO_200.md`.

**Raccomandazione, non decisione definitiva:** DA grezzo come candidato del ramo forma, mantenendo XYZ Whareformer invariati. Motivazione ora empirica: modesto vantaggio di compatibilità 2D e copertura, oltre alla possibilità di riuso della profondità della baseline. Non dimostra accuratezza 3D superiore o beneficio d'identità; prossimo controllo stabilità/discriminatività e confronto con geometria semplice prima della valutazione nel tracker.

**Chiusura della verifica:** output completi e log scaricati, 6185 checksum e 891 provenienze delle nuvole verificati localmente; 20 tavole del sottoinsieme prefissato ispezionate. Nessun job lasciato in corso. I fallimenti rimangono nell'evidenza e non sono stati corretti abbassando soglie.

## 13. Comprensione della geometria e passaggio di sessione — 9 novembre

**Richiesta di Marco.** Conservare il dialogo su maschera, profondità, camera e forma come passaggio di comprensione personale da esporre alla docente, insieme allo stato e ai prossimi passi. Sintesi scientifica in `COMPRENSIONE_DA_MOGE_SUPERFLEX.md`; non è una trascrizione letterale o un nuovo esperimento.

**Chiarimenti consolidati.** La maschera non fornisce profondità; DA e MoGE analizzano entrambi l'intera immagine. DA stima Z e noi ricaviamo XYZ con gli intrinseci disponibili; MoGE comprende il recupero della camera e rende i punti coerenti con la proiezione. Il calcolo deterministico di XY non elimina l'incertezza di Z. Le cinque camere EPIC Fields sono disponibili e utilizzate nel ramo DA, con proiezione semplificata senza distorsione. MoGE è più autonomo in assenza di calibrazione, non necessariamente più accurato.

**Conseguenza interpretativa.** Il confronto eseguito valuta DA con camera fornita contro MoGE con camera stimata. Il risultato non isola la qualità della profondità. Un controllo MoGE con campo visivo noto è stato indicato come possibile diagnostica, non eseguito e non approvato come nuova fase necessaria. Valutazione attuale: pipeline operativa e confronto informativo, forme ancora poco convincenti, utilità d'identità non misurata; nessun confronto numerico diretto con l'IoU 3D del paper.

**Continuità del piano.** Domanda scientifica invariata. La sequenza operativa è passata dalla replica RGB completa obbligatoria a VISOR con SAM3 opzionale; la scelta della geometria è stata preceduta dai confronti appaiati richiesti da Marco. Il test 200 raccomanda DA grezzo come candidato, non adozione definitiva. Ripresa: corrispondenze e identità fisiche verificate → stabilità/discriminatività e controllo con geometria semplice → distanza/memoria e prototipo minimo → tracking con evaluator originale. Baseline del collega da verificare. Nessun nuovo job o cambio di metodo in questa chiusura di sessione.

**Chiarimento successivo sulla memoria, stessa sessione.** Marco chiede quando definirla e cosa confrontare con la nuova osservazione. Discussione preliminare ora e validazione nei test d'identità, definizione prima del prototipo. Il confronto riguarda la forma SuperFlex del singolo oggetto contro forme passate della track; non l'immagine intera contro una mesh. Memoria piccola di una/poche forme, confronto di superfici e aggiornamento dopo l'associazione sono proposte da validare; nessuna media dei parametri grezzi, nessun aggiornamento con identità oracle nel tracking. Capacità, distanza, trattamento di rotazione/scala e regola di aggiornamento restano aperti. Dettagli in `INTEGRAZIONE_DISCUSSIONE.md`; nessun nuovo job o cambio di piano.

## 14. Memoria aggregata mediante fusione delle nuvole — proposta di Marco, 9 novembre

**Proposta.** Dopo l'associazione mediante forma/aspetto/posizione, fondere la nuvola nuova con quella della track e riapplicare SuperFlex per aggiornare la decomposizione. Marco chiede di valutarne rischio con viste parziali e costo; nessuna implementazione o adozione definitiva richiesta.

**Valutazione e limite.** La fusione richiede registrazione nel riferimento dell'oggetto: pose della camera e centratura non compensano automaticamente il suo movimento. Conservare punti originariamente stimati dall'RGB, distinguendoli da completamenti ricampionati dalle primitive; registrazione errata, densità sbilanciate e associazioni sbagliate possono peggiorare la memoria. Il costo non è necessariamente proibitivo: input SuperFlex fisso di 4096 punti e un forward aggiuntivo per aggiornamento, oltre a registrazione e gestione punti. Nessun costo o miglioramento della fusione ancora misurato.

**Raccomandazione, non decisione.** Prima memoria limitata senza fusione come riferimento; fusione come variante da provare su identità verificate e poi confrontare separatamente. Primo lavoro operativo invariato: corrispondenze e campione d'identità. Dettagli e fonti in `INTEGRAZIONE_DISCUSSIONE.md`, sezione proposta di Marco.

## 15. Ridondanza del 3D, rappresentazione e possibile memoria robotica — discussione del 9 novembre

**Obiezione di Marco.** Forma e profondità provengono dall'RGB già usato per l'aspetto: il guadagno può essere ridondante. Chiede alternative per confrontare le geometrie, pro/contro e giustificazione di SuperFlex se l'evidenza viene aggiornata tramite punti. Resta interessato a verificare empiricamente il beneficio.

**Valutazione.** Nessuna nuova misura indipendente, ma possibile rappresentazione complementare al descrittore compresso del tracker; beneficio non garantito. Opzioni discusse: descrittori geometrici invarianti, superfici registrate con confronto parziale, descrittori appresi. Prima proposta raccomandata: memoria limitata senza fusione e descrittore semplice, confrontando punti e SuperFlex a condizioni dichiarate equivalenti. Non ancora una scelta approvata. La memoria senza fusione non risolve automaticamente il confronto fra viste.

**Nuova ipotesi applicativa di Marco.** Usare il tracker per identità e ultima posizione nota e SuperFlex per rappresentare forma e, con un modulo di posa, orientamento nella scena. È un possibile obiettivo geometrico distinto dal miglioramento del tracking; potrebbe essere studiato anche in assenza di guadagno IDF1. Non è ancora una revisione approvata della domanda di ricerca. Non dimostra capacità robotiche o dati pronti per Physical AI; novità specifica e valutazione restano aperte. Opzioni, limiti e fonti in `OPZIONI_FORMA_E_MEMORIA_ROBOTICA.md`.

**Conseguenza corrente.** Nessun nuovo esperimento o modifica implementativa. Avvio operativo ancora su corrispondenze e identità; preservare per la prossima chat l'ipotesi robotica come proposta da discutere, non come obiettivo implicitamente sostitutivo.

## 16. Confronto DA/MoGE per il segnale d'identità e possibile lavoro notturno — discussione del 9 novembre

**Proposta di Marco.** Proseguire DA e MoGE in parallelo per mantenere un confronto, con successiva prosecuzione DA; valutare un carico computazionale notturno.

**Raccomandazione.** Confrontare i due rami sulle stesse osservazioni e identità verificate, riutilizzando prima nuvole e ricostruzioni disponibili. DA permette il riuso della profondità prevista da Whareformer, ma il suo checkpoint di associazione riceve distanze d'aspetto e posizione, non direttamente la profondità: mantenendo XYZ/feature originali, MoGE nel solo ramo forma non è escluso dal riuso del checkpoint. Il vantaggio di sagoma DA non dimostra maggiore discriminatività.

**Evidenza e conseguenza.** Accesso HPC ricontrollato: nessun job attivo e quattro ambienti esistenti presenti. Nessun nuovo job inviato. Precalcolo di distanze fra forme e controllo con geometria semplice possibile sugli output già disponibili; corrispondenze, identità e procedura devono essere esplicitate prima di interpretare i risultati. Nessuna durata stimata come verificata, nessuna adozione definitiva DA né nuovo protocollo fissato.

## 17. Preparare il confronto appaiato del segnale di forma — richiesta esecutiva del 9 novembre

**Richiesta.** Marco chiede di preparare l'esperimento proposto. Implementato un precalcolo diagnostico sui dati di sviluppo esistenti, senza fissare il futuro metodo del tracker: punti e superfici SuperFlex per DA grezzo/MoGE, normalizzazione di forma, descrittore D2, controllo spettrale e registrazione rigida multi-inizio. Tutte le coppie intra-video da frame diversi; nessuna etichetta ricavata dai punteggi o dagli UUID.

**Motivazione e limiti.** Separare contributo della sorgente e della rappresentazione senza nuove inferenze; misurare il costo sul pilota prima di impegnare molte ore. Invarianza della distanza non corregge instabilità della ricostruzione. Identità fisiche, corrispondenza `detection_idx` e complementarità ai segnali baseline restano da verificare. Procedura, limiti e piano analitico in `ESPERIMENTO_IDENTITA_DA_MOGE.md`.

**Esecuzione osservata, aggiornamento del 10 novembre.** Preparazione 750421 e pilota 750424 COMPLETED/0:0, rispettivamente 1m14s e 43s. Mapping delle 299 osservazioni verificato, 8797 coppie; UUID tutti distinti. Controlli sintetici superati. Pilota: 26.8s su dieci coppie e quattro processi, proiezione circa 1h19m per il completo; avviato 750536 con limite tre ore e riuso, osservato RUNNING. Nessun nuovo modello/inferenza/installazione. Primo campione di 37 osservazioni/sette identità revisionate visivamente prima di consultare le distanze: evidenze e limiti nel protocollo; non ground truth persistente certificata e negativi entro categoria limitati a due piatti in un video. Nessun risultato finale di stabilità/discriminatività EPIC ancora disponibile. Stati e percorsi in `STATO_LAVORO.md`. L'implementazione esplorativa non equivale ad approvazione definitiva di distanza, memoria o sorgente.

## 18. Ricognizione critica della memoria geometrica robotica — richiesta di Marco, sessione avviata il 9 novembre

**Attività autorizzata e completata.** Analisi di fonti primarie su memoria, scena, ricostruzione e posa; resoconto `RICOGNIZIONE_MEMORIA_GEOMETRICA_ROBOTICA.md`. Nessun nuovo obiettivo o protocollo adottato.

**Valutazione motivata.** Utilità possibile per ingombro/compattezza senza guadagno IDF1, ma novità debole della sola composizione: Hickory integra già ricostruzione/posa/superquadriche per mappe e navigazione; SQ-SLAM e memorie robotiche dinamiche sono precedenti pertinenti. Separare RGB con profondità stimata/localizzazione fornita, RGB-D e RGB con supporto noto (OCC4M). EPIC attuale non dimostra forma metrica o orientamento affidabile.

**Proposta, non decisione approvata.** Test offline dell'ingombro ricordato con associazioni/posa/input comuni, OBB, singola superquadrica e punti compressi; metriche qualità–byte–latenza e fallimenti. Oracle separati come diagnostica; ADT candidato per GT indipendente, non dataset adottato. Raccomandato conservare il piano d'identità, con eventuale estensione limitata previa scelta di Marco. Accettare ridondanza di SuperFlex se le geometrie semplici lo dominano.

**Conseguenza e limiti.** Nessun job/download/controllo HPC nuovo nella ricognizione robotica. In quella fase 750421 non era stato ricontrollato; il successivo controllo operativo documentato nella voce 17 lo certifica COMPLETED, insieme al pilota, e registra il nuovo job attivo 750536. Scala tra ramo forma e XYZ, riferimento d'oggetto e posa restano prerequisiti aperti.

## 19. Esito del primo confronto di identità e mantenimento del controllo MoGE — 10 novembre

**Risultato verificato.** 750536 COMPLETED/0:0 in 47m26s, 8797 coppie, output/log scaricati e controllati; nessun job attivo. Su 37 osservazioni/sette identità visive, 158 coppie etichettate e 149 comuni. Le AUC D2 del controllo entro categoria P22_01 sono 0.612/0.627/0.701/0.768 per punti DA/SuperFlex DA/punti MoGE/SuperFlex MoGE. Tutte le AUC sono state ricalcolate indipendentemente; resoconto `RISULTATI_IDENTITA_DA_MOGE.md`.

**Interpretazione e limite.** Nel campione MoGE+SuperFlex discrimina i due piatti meglio di DA+SuperFlex con D2, mentre il controllo semplice sui punti resta competitivo e il beneficio SuperFlex dipende dalla distanza. Non è una graduatoria generale: negativi entro categoria solo in un video, due identità e annotazione visiva non persistente certificata. Nessun beneficio nel tracking o correttezza 3D dimostrati.

**Raccomandazione, non nuova scelta definitiva.** Mantenere entrambi i rami e i punti come controllo; ampliare/rafforzare identità entro categoria e collegare osservazioni baseline prima dell'integrazione. Riutilizzare le distanze disponibili. Nessun nuovo job, dataset, training, soglia o metodo adottato in questa verifica.

## 20. Mantenere DA e MoGE nei prossimi passi — indicazione di Marco, 10 novembre

**Direzione approvata.** Marco indica di proseguire con entrambe le sorgenti finché una risulti chiaramente più conveniente. Questo aggiorna la precedente ipotesi di confrontarle e poi procedere comunque con DA: nessuna sorgente ha una precedenza scientifica definitiva. Obiettivo, dataset e XYZ/feature Whareformer restano invariati.

**Motivazione ed evidenza.** Compatibilità 2D e discriminazione dell'identità non danno la stessa graduatoria; il controllo d'identità è ancora troppo ristretto per eliminare un ramo. Il job 750536 ha contribuito alla fase di verifica del segnale e al confronto delle distanze, senza chiudere la validazione delle identità, fissare la memoria o dimostrare un beneficio nel tracking.

**Conseguenza operativa.** Campione e osservazioni comuni, controllo sui punti e riuso delle distanze; mantenere le due sorgenti come opzioni della stessa interfaccia, evitando due integrazioni indipendenti. Estendere/verificare identità e collegare la baseline; sviluppare l'interfaccia senza attendere un vincitore. Confronto di utilità, copertura/fallimenti e costo, poi tracking sullo sviluppo con protocollo e budget di calibrazione confrontabili. Nessuna soglia numerica di convenienza o regola finale di selezione fissata ora, nessun nuovo training/job autorizzato implicitamente da questa discussione. Un eventuale pareggio scientifico può giustificare la scelta della sorgente meno costosa; non serve forzare una superiorità geometrica.

## 21. Rendere il lavoro comprensibile e condivisibile in repository — richiesta di Marco, 10 novembre

**Richiesta.** Prima di chiedere gli asset al collega, Marco vuole capire il codice prodotto e predisporre una repository comune; conferma che la docente richiede GitHub. Raccomandata repository privata per codice/documenti/risultati essenziali, con pacchetti esterni per i dati pesanti. Nessun lavoro del collega attribuito come già acquisito.

**Esecuzione e limite.** Inventariati gli script, distinti strumenti di esperimento e codice degli autori, documentato il matcher ancora non integrato. Primo commit locale 97b3218: 112 file, 44 script condivisibili e 17 snapshot numerici; esclusi dati/pesi/materiali del corso/accesso personale. Verifica dei byte di 61 script/risultati e creazione di cinque archivi di consegna con hash, incluso il run geometrico completo separato da Git. Guide `docs/CODICE_PRODOTTO.md` e `docs/CONDIVISIONE.md`; percorsi in `STATO_LAVORO.md`. Pubblicazione ancora dipendente dall'accesso GitHub dell'utente; nessun remoto, invito o dato inviato al collega. Nessun nuovo esperimento.

## 22. Repository comune del collega e specifica di input SuperFlex — 11 novembre

**Revisione organizzativa di Marco.** Usare la repository comune senza crearne una aggiuntiva. Il lavoro locale documentato e i pacchetti restano disponibili per l'importazione, URL/accesso ancora da acquisire.

**Chiarimento verificato per l'interfaccia.** Specificato il contratto del ramo SuperFlex già eseguito: nuvola parziale per oggetto, riferimento camera dichiarato, campionamento e normalizzazione degli autori prima del tensore. Il singolo XYZ Whareformer non basta. Dettagli, formato NPZ compatibile e limiti di orientamento in `docs/INPUT_SUPERFLEX_PER_WHAREFORMER.md`. Nessuna nuova normalizzazione del tracker, sorgente adottata o esecuzione; export e corrispondenze ancora da verificare.

## 23. Collegamento remoto e selezione del codice da pubblicare — 11 novembre

**Richiesta.** Collegare la repository comune, poi controllare prima del caricamento che il codice sia pulito, efficace ed essenziale. Configurati `origin` e fetch; nessun merge/push. Il materiale storico non verrà caricato in blocco.

**Esecuzione e motivazione.** Preparata candidata basata sul remoto, ramo locale `prepare/superflex-core` (eac7002), dieci file per geometria/confronto/analisi; eliminate dalla selezione dipendenze dai vecchi run, accessi personali, diagnostici e duplicazioni. Letture geometriche condivise in memoria e analisi per video/categoria. Regressione numerica e sette test superati; sorgenti storici e risultati invariati. Perimetro/evidenza in `REVISIONE_CODICE_REPOSITORY.md`.

**Limite e conseguenza.** Nucleo installabile e verificato, non pipeline neurale completa o integrazione Whareformer. Runner di inferenza/acquisizione richiedono ulteriore portabilità e verifiche prima di includerli. Nessun nuovo esperimento scientifico e nessun file pubblicato; usare solo il ramo candidato per la futura condivisione.

## 24. Condividere codice verificato e memoria senza dettagli personali — 11 novembre

**Direzione approvata.** Marco chiede il caricamento e colloca la memoria scientifica in `context/memory`; richiede inoltre il controllo di chiavi e informazioni non condivisibili.

**Esecuzione.** Preparazione di copie ripulite dei documenti, esclusione dei materiali del corso e dei file di accesso. Conservati gli originali e i risultati locali. Rimosso l’indirizzo email personale dai metadati del commit locale non ancora pubblicato, usando il recapito GitHub no-reply dell’account verificato. Il vecchio commit candidato eac7002 è sostituito da cbd6ca1 senza cambiamenti al codice.

**Esito verificato.** Controllati contenuti, nomi, snapshot Git raggiungibili e metadati dei nuovi commit, senza pattern di credenziali rilevati. Pubblicati codice e memoria sul solo ramo `prepare/superflex-core`, riferimento remoto verificato; `main` invariato. Rapporto locale `shared_exports/publication_security.json`. Un controllo con pattern e revisione mirata non garantisce l’assenza assoluta di segreti. Cronologia indipendente dell’archivio locale esclusa; nessun nuovo esperimento.

## 25. Completare il ramo autonomo senza micro-proposte — 11 novembre

**Direzione richiesta da Marco.** Finire nel modo più efficace tutto ciò che è possibile senza il contributo del collega, mantenendo l'obiettivo finale di integrazione.

**Raccomandazione, non esecuzione.** Coordinare portabilità della pipeline DA/MoGE→SuperFlex, verifica delle identità e del segnale, export per osservazione e componente indipendente di confronto/memoria. Riutilizzare i run conclusi; nuovi calcoli mirati soltanto dove mancano dati informativi. Non limitare il lavoro alla sola revisione di alcune immagini e non confondere più inferenze con più evidenza.

**Limite e conseguenza.** Conservare entrambi i rami e il controllo sui punti. Dettagli di nuovi campioni, distanza e memoria non fissati da questa indicazione; nessun nuovo job eseguito. Per concludere l'integrazione e misurare il tracking serviranno gli asset effettivi della baseline, non necessariamente tutto il lavoro modificato del collega. Codice pubblicato finora limitato al nucleo geometrico/confronto: runner neurali ancora da rendere portabili.

**Successiva approvazione esecutiva di Marco, 11 novembre.** Procedere nella nuova chat con Astra con tutto il codice necessario e le run HPC per completare il ramo autonomo. Piano consolidato in `PIANO_CHIUSURA_RAMO_GEOMETRICO.md`: pipeline portabile, evidenza sul segnale, export/confronto/memoria e consegna riproducibile. Restano invariati domanda, EPIC, controllo sui punti e sviluppo/test separati; dettagli metodologici non già validati vanno motivati, senza trattare il mandato come approvazione di qualsiasi nuovo protocollo.

**Verifica del passaggio.** SSH non interattivo riuscito con la chiave esistente e coda personale vuota; nessuna nuova chiave necessaria o credenziale salvata in memoria. Nessun nuovo job inviato. Consolidati i documenti di ingresso, con dettagli sperimentali nei resoconti; configurazione di accesso solo locale.

## 26. Esecuzione della chiusura autonoma — 11 novembre

**Scelta operativa entro il mandato.** Pipeline a stadi con manifest esplicito, hash di input/configurazione/codice e artefatti; DA e MoGE disponibili singolarmente o con pixel comuni. Memoria candidata FIFO (capacità configurabile, D2/spettro e riduzione minimo/media), interrogata prima e aggiornata dopo associazioni esterne. Nessuna selezione di distanza/capacità sulla base del test finale.

**Verifica prefissata.** Tre osservazioni per regressione del nuovo percorso: prima disponibile in P01_01 e P22_01, più il fallimento MoGE già noto P08_09. Non è ampliamento del campione scientifico; serve a verificare portabilità e conservazione dei fallimenti. GPU 755696, limite 15 minuti. Audit CPU 755697 dei cinque archivi originali per accertare campi e corrispondenze senza consultare distanze. Esiti successivi documentati sotto.

**Limiti.** I candidati implementati non costituiscono metodo tracking validato. La fonte ufficiale VISOR distingue ID di maschera, categoria e contesto temporale: non promuovere automaticamente UUID o nome a identità fisica persistente.

**Esito consolidato il 12 novembre.** Pipeline finale verificata con 755709 COMPLETED/0:0 (5m36s), dopo 755696 (5m37s). Audit 755697 fallito per assunzione di unicità del frame; 755699 concluso (2m14s), 200 record selezionati verificati nei cinque archivi. Nessun job attivo. Sei nuvole e cinque superfici nei tre casi prefissati; fallimento MoGE noto conservato. Undici test, export compatto, ripresa e hash verificati. Equivalenza numerica esatta al run storico non superata: differenze misurate e documentate, senza cambiare i risultati scientifici precedenti.

**Evidenza e conseguenza.** ID delle 632169 maschere unici nei cinque archivi; metadati temporali locali, nessun ID fisico globale nei campi osservati. Le 37 etichette visive restano invariate. Selezionate dai soli metadati nove coppie nello stesso intervallo/nome prima di leggerne le distanze: diagnostica locale separata, non nuove identità persistenti o negativi. Nessuna nuova inferenza scientifica aggiunta in assenza di etichette globali più forti. Costi e stabilità non sostengono superiorità sistematica SuperFlex. Consegna autonoma completata; DA/MoGE, punti e test separato invariati. Dettagli e limiti in `CONSEGNA_RAMO_GEOMETRICO.md`.

**Pubblicazione, 12 novembre.** Codice/risultati/memoria salvati localmente in `f697be8`. Il controllo automatico ha respinto il push richiedendo autorizzazione più esplicita sul contenuto/destinazione; Marco chiede prima il recap. Nessun push eseguito, nessuna approvazione presunta. Consegna locale disponibile e pubblicazione in attesa della decisione.

## 27. Rendere visibile la consegna su main — 12 novembre

**Direzione di Marco.** Portare gli upload sul ramo principale della repository comune, perché siano immediatamente visibili al collega e alla docente. Include la consegna autonoma locale già documentata, non soltanto il primo nucleo pubblicato.

**Motivazione e verifica preparatoria.** Il remoto `main` contiene solo i README iniziali; codice precedente su `prepare/superflex-core`, nuova consegna ancora locale. La storia selezionata discende da `main`, quindi può avanzarlo senza sovrascrivere modifiche del collega e senza importare la storia indipendente dell'archivio locale. Controlli di riservatezza e due grafici revisionati; dati/pesi/accessi personali esclusi.

**Esito verificato.** Pubblicazione riuscita: `main` avanzato da `78eefcc` a `7cb56da`, ramo di sviluppo allineato, riferimenti remoti coincidenti con la consegna. Nessuna forzatura o modifica alle cartelle del collega; storia indipendente del main locale esclusa. Controllo di riservatezza su 72 file e nuovi commit superato, due grafici revisionati visivamente; rapporto locale `shared_exports/publication_security_pre_main.json`. Il precedente rifiuto automatico del push è superato da questa pubblicazione. Nessun nuovo esperimento o cambiamento scientifico.

## 28. Opzioni per l’adattatore Whareformer — 12 novembre

**Richiesta di Marco.** Concentrarsi sull’adattatore e confrontare modalità di costruzione con pro e contro; nessuna variante ancora scelta o implementata in questa discussione.

**Verifica del codice originale disponibile.** `WhareformerMatcher.match` calcola logits, softmax e assegnazione greedy; `StandardTracker.update` aggiorna le track e ne crea di nuove dopo il matching. La memoria geometrica deve usare track_id effettivi, non posizioni temporanee nella lista, e azzerarsi fra video. Il contenuto del codice originale non certifica la versione effettiva del collega.

**Opzioni proposte.** (A) classi adattatrici separate, riusando input del modello e assegnazione originale, con memoria esterna; (B) punti di estensione espliciti nel matcher/tracker, mantenendo il percorso originale senza adattatore; (C) geometria incorporata in Detection/Track e nel loro ciclo di vita. Raccomandazione iniziale A per limitare interferenze col lavoro del collega; B preferibile se si concorda la modifica condivisa delle interfacce; C più invasiva, non necessaria per il primo confronto. Queste opzioni riguardano architettura software, non differenti metodi geometrici né nuovo training.

**Vincoli comuni.** Lookup esplicito delle osservazioni, controllo dell’ordine detection/track, forme mancanti senza correzione diretta, aggiornamento dopo associazione, gestione nuove track/reset; percorso a peso zero equivalente da verificare. Correzione dei logits prima della softmax ancora candidata; lasciare invariato il logit New Track non ne preserva la probabilità dopo normalizzazione. Prima modalità diagnostica senza influenza sulle associazioni, poi fusione configurabile e valutazione sulla baseline reale. Nessun nuovo job o push.

## 29. Preparare i dati per il collegamento ai track

**Richiesta riferita da Marco.** Il collega chiede RGB, maschere VISOR, nuvole, selezione e script per collegare le osservazioni a Whareformer e sperimentare l'accumulo.

**Esecuzione e motivazione.** Preparato archivio mirato locale di 73.1 MB, senza ridistribuire l'intero run geometrico: input originali, 299 maschere e 598 nuvole DA grezzo/MoGE, indice dei file per osservazione e checksum. Nuvole e maschere provengono dagli output, non dalla sola cartella `data/compare200/`. Verificati CRC, checksum di tutti i file e provenienza di RGB/maschere/nuvole. Percorsi e stato in `STATO_LAVORO.md`.

**Limite e conseguenza.** Nessun invio esterno eseguito, nessuna inferenza ripetuta. Il mapping alle detection/track resta aperto. L'accumulo è un'intenzione riferita del collega, non un metodo già verificato o adottato; occorre registrare nuvole camera-frame e gestire scala e movimento prima della fusione.

**Successiva richiesta di Marco.** Pubblicare il pacchetto su GitHub mantenendo ordine: destinazione `main`, cartella `SuperFlex/data_packages/compare200/`, README e checksum con collegamento nell’indice principale. Archivio invariato, contenuti interni verificati. **Esito:** caricamento su `main` riuscito, commit del pacchetto `ee652a2` e riferimento remoto verificato; cartella collegata dal README generale. Eccezione esplicita alla precedente esclusione generale dei dati da Git.

## 30. Analisi del nuovo ponte Whareformer–compare200 — 13 novembre

**Richiesta ed esecuzione.** Marco chiede cosa abbia caricato il collega e come cambi la roadmap. Letti tutti i sei file dei commit del 12 novembre `31e3943`/`ab5a946`, remoto main verificato a `ab5a946c1f94018edad90e69bc5544306f913569`; solo fetch, nessun merge/push. Due script collegano offline predizioni→ID osservazione→nuvole P01_01. Report del collega: 110590 righe sorgenti abbinate, 52 track, 71/73 geometrie su 18 track. Coerenza JSON/CSV, manifest del pacchetto e quattro controlli sintetici verificati; non riprodotta la run reale, mancando output completi e configurazione. Dettagli/evidenza in `ANALISI_AGGIORNAMENTO_GITHUB_20261113.md`.

**Valutazione e limite.** Avanzamento concreto del mapping, non integrazione nel matcher o beneficio tracking. Due track con categorie miste richiedono revisione; controllo visivo della track 9 riferito dal collega, non certificato qui. ID d'osservazione e track predetta non equivalgono a identità fisica persistente. L'accumulo proposto dal README richiede registrazione/scala/movimento e risponde a una domanda di ricostruzione distinta.

**Raccomandazione, non revisione scientifica adottata.** Prima manifest completi e baseline verificabile, diagnosi delle track e dei mancati join, poi memoria nel ciclo matcher/tracker, equivalenza a peso zero e confronto tracking con punti/SuperFlex, DA/MoGE e sviluppo/test separati. Accumulo eventualmente come pilota separato; sostituire la domanda approvata richiederebbe una scelta esplicita di Marco. Roadmap aggiornata nello stato delle dipendenze e nelle priorità proposte, senza fissare metodo, protocollo finale o nuove scadenze. Nessun nuovo job, training o controllo HPC.

## 31. Chiarimento del ciclo unitario e roadmap dopo rilettura — 13 novembre

**Direzione esplicita di Marco.** Il confronto SuperFlex→Whareformer e il percorso Whareformer→aggiornamento delle nuvole/SuperFlex sono due componenti dello stesso sistema: l'osservazione associata aggiorna la ricostruzione della track che alimenta i confronti futuri. Marco conferma la riformulazione e chiede la roadmap dopo rilettura dei paper. Superata la raccomandazione della voce 30 che trattava l'accumulo solo come ramo esterno. Domanda principale sul tracking e vincoli già approvati restano invariati.

**Esecuzione.** Rilette via fonti primarie le sezioni tecniche pertinenti di Whareformer e SuperFlex e confrontate con matcher/tracker, preprocessing/ottimizzazione e memoria locale. Piano in ROADMAP_CICLO_GEOMETRICO.md: contratto; sviluppo dei due collegamenti; ciclo causale; ablation e valutazione separata. La memoria FIFO esistente non implementa registrazione/fusione; i paper non forniscono direttamente il ciclo proposto.

**Raccomandazioni, non parametri adottati.** Adattatore a reti congelate, controllo a peso zero, accumulo conservativo di punti osservati in riferimento d'oggetto e nuova inferenza SuperFlex, memoria precedente comune per tutto il frame. Algoritmo/soglie/scala, distanza, capacità/frequenza e protocollo sperimentale restano da scegliere o calibrare. Confrontare aggiornamento e associazione separatamente prima di chiudere il ciclo. Nessuna implementazione, run HPC, training o pubblicazione eseguita in questa fase. Rilettura e roadmap non dimostrano beneficio o correttezza della registrazione.

## 32. Roadmap approvata e avvio dello step 1 — 13 novembre

**Approvazione di Marco.** «Questa è la nostra roadmap»; avviare lo step 1. La roadmap del ciclo unitario è ora il piano di sviluppo approvato. Valori numerici e dettagli ancora da calibrare non diventano risultati verificati.

**Esecuzione.** Remoto ricontrollato, ancora ab5a946; cercati output e input baseline nel workspace e nello spazio personale HPC cv_project, con limiti riportati in STEP1_CONTRATTO_TRACKING.md. I manifest completi non sono disponibili nei percorsi controllati. Nessuna affermazione sulla loro presenza sul computer del collega o altrove. Marco chiede cosa fare se non ancora condivisi: chiarito che occorre acquisirli per la verifica indipendente; nessuna richiesta inviata a terzi.

**Risultato e dipendenza.** Preparati riferimento P01_01 e controllo JSON riutilizzabile, sei casi sintetici superati. Controllo reale, revisione individuale delle track, diagnosi a monte dei due mancanti e riproduzione baseline restano pendenti. Pacchetto minimo e accessi necessari descritti nel resoconto; non servono nuove geometrie o training. Nessun job HPC avviato, coda non ricontrollata. Step 1 avviato, non completato.

## 33. Avanzare senza dipendere dagli output del collega — 13 novembre

**Mandato di Marco.** Cercare contributi e test immediati negli altri step; se realmente necessario, replicare autonomamente la pipeline sul minimo di frame/video utile. Non attendere gli output per attività che non li richiedono. Non modifica domanda, dataset o test finale.

**Scelta operativa ed esecuzione.** Avviato 2A con un adattatore NumPy separato, riusando memoria/forme e greedy locale originale. Sette test superati, inclusa equivalenza esatta a peso zero su 120 matrici controllate. Replay diagnostico su tre frame/cinque osservazioni P03_04, quattro rappresentazioni e 20 artefatti verificati: 12 transazioni riuscite, circa 3.72 secondi locali. Punteggi artificiali e associazioni visive esterne dichiarate: nessuna inferenza Whareformer, confronto IDF1 o equivalenza reale della baseline dimostrati. Dettagli in AVANZAMENTO_AUTONOMO_20261113.md.

**Conseguenza e limiti.** Step 1 resta aperto per la run del collega; non blocca più sviluppo/test dei componenti 2A/2B. Registrazione/accumulo controllati costituiscono il prossimo contributo autonomo; non ancora implementati. Replica indipendente minima possibile con checkpoint e feature/XYZ originali, non richiede output del collega; nuovi RGB da soli non sostituiscono gli asset mancanti. Nessun download di pesi, job HPC, training o pubblicazione in questa fase. I parametri di fusione del test sono fixture, non calibrazione scientifica.

## 34. Primo accumulatore e pilota di registrazione — 13 novembre

**Mandato ed esecuzione.** Marco approva di procedere con 2B autonomo. Implementati registrazione rigida con export della trasformazione, diagnostica e memoria limitata di punti osservati, rifiuto senza modificare lo stato valido. Sette test finali superati. Corretto un controllo confuso dalla densità dei riferimenti e dal cambio d'origine, conservando la prima versione; soglie reali non rilassate. Report RISULTATI_REGISTRAZIONE_ACCUMULO_20261113.md.

**Risultato verificato.** Pilota finale su tagliere/coltello e diagnostico temporale separato sulla bottiglia: nove osservazioni/18 nuvole DA/MoGE, tre identità visive storiche; 12/12 aggiornamenti fra viste reali rifiutati. Controlli su trasformazioni artificiali passano i gate, ma la posa del tagliere resta approssimata (errore noto circa 6–7% RMS), bottiglia circa 0.3–0.4%. Inizializzare la memoria non è una fusione riuscita. Ambiguità e differenze geometriche/estensione impediscono di dichiarare valido l'accumulo reale. Nessuna superiorità di sorgente o beneficio tracking.

**Conseguenza.** Nessuna nuova inferenza SuperFlex: manca un accumulo reale accettato, l'ancora sola ripeterebbe lavoro già disponibile. Prossima diagnosi su informazione indipendente di posa/corrispondenze RGB e scala esplicita; dettagli non ancora adottati come metodo. 2A resta disponibile con forme separate, 2B implementato come candidato ma non validato. Nessun job, controllo coda, download pesi, push o messaggio al collega.

## 35. Ricezione dei manifest e audit reale del mapping — 13 novembre

**Evento e verifica.** Marco segnala il nuovo upload. Fetch fino a bbf0e5e: arrivati tracks_by_id.json e compare200_joined_observations.json completi. Copie/hash preservati, controllo reale JSON passato: 52 track, 110590 righe, 33310 frame, 71/73 join esatti. Verificate 71 box/categorie contro VISOR e 146 nuvole con SHA-256; indici detection contigui ma 69/71 diversi da annotation_index. Non ancora verificato l'ordine delle feature sorgenti.

**Nuovi risultati.** I due mancanti esistono nelle track al nome VISOR di un indice prima, in esatta corrispondenza dei due mapping VISOR→RGB non identici. Mapping/record originali ricontrollati via lettura HPC mirata. Alias separati, non promossi a exact: manca la verifica del JPEG usato per feature/XYZ. Venti track con categorie miste nel completo; revisionate le tavole 4/36/9/35. Track 4 mostra tagliere e grattugia; track 9 ha anche container fuori dal sottoinsieme geometrico. Possibile frammentazione 9/35 solo evidenza visiva, non nuove identità GT. Dettagli in VERIFICA_CONSEGNA_WHAREFORMER_20261113.md.

**Conseguenza.** Superata la mancanza dei due manifest. Disponibili segmenti con associazioni reali per diagnostica; step 1 non completamente chiuso perché non caricati configurazione/versione/checkpoint verificabili, input/feature della run e metriche. Nessuna inferenza o job, coda non ricontrollata, nessun merge/push/messaggio. Persistono i limiti geometrici 2B; track_id non equivale a posa.

## 36. Asset originali, integrazione reale e blocco di accesso — 13–14 novembre

**Mandato ed esecuzione.** Proseguita l'integrazione autorizzata. Commit fc5aa30 acquisito senza merge/push; verificati configurazione, sorgenti e checkpoint corrispondente. Recuperati autonomamente i soli tre input ufficiali P01_01 tramite lettura in streaming dell'archivio; audit completo di ordine/metadati/XYZ su 110590 osservazioni, zero differenze. Superata la dipendenza dalla mancanza di feature/configurazione. Report e hash in INTEGRAZIONE_BASELINE_REALE_20261113.md.

**Risultati e limiti.** 761872 COMPLETED/0:0, 120 controlli a peso zero sul checkpoint reale con input controllati, non video. Preparato prefisso reale di 3398 frame/10264 detection con tracker originale e quattro adattatori causali. 761893 e 761895 falliti per import/serializzazione, corretti solo nel runner isolato. Ultima osservazione riuscita di 761899: RUNNING, 9m50s, almeno 3000 frame; esito finale ignoto. 761902 fallito per xmltodict, corretto; 761905 COMPLETED/0:0 in 20 s, valore IDF1 ancora da acquisire. CSV del collega verificato: mPCL 70.4655% secondo aggregatore originale, singolo video train. Nessun beneficio della forma dimostrato, nessun nuovo accumulo 2B accettato.

**Blocco osservato e conseguenza.** Il 14 novembre il nome HPC non risolve anche al DNS universitario e tramite resolver HTTPS esterno; hostname confermato dalle dispense. Marco riferisce solo Wi-Fi universitario, senza VPN Bocconi. Presenza di adattatori Norton non dimostra la causa. Nessuna modifica alla rete e nessun rilancio: provare VPN Bocconi, poi acquisire output/log e accounting dei job esistenti. Se persiste, verificare il servizio lato università. Non dedurre lo stato dei job dall'assenza di connessione, non dichiarare chiuso lo step 1 o passato il prefisso. Restano alias JPEG, esiti finali e validazione della registrazione.

## 37. Sviluppo prioritario senza HPC — 14 novembre

**Direzione esplicita di Marco.** Oggi HPC non disponibile: sviluppare il progetto rinviando gli esperimenti. Superata la priorità operativa della voce 36 di insistere sul ripristino dell’accesso; nessuna modifica alla domanda o al ciclo approvato.

**Piano operativo, non esecuzione.** Definita sequenza in PIANO_SVILUPPO_SENZA_HPC_20261114.md: integrare i candidati esistenti in un componente riutilizzabile, coordinare causalmente il frame, predisporre ricostruzione differita con provenienza/versioni, runner comune e controlli locali, pacchetto sperimentale. Nessun nuovo codice del ciclo o esperimento eseguito in questa fase.

**Limiti e conseguenza.** Esiti 761899/761905 da recuperare alla ripresa, 0/12 fusioni reali ammesse resta il risultato 2B. Controlli locali e sostituti di SuperFlex possono verificare il flusso software, non efficacia o validità della registrazione. Parametri, split e conclusioni non fissati automaticamente. Non importare risultati differiti retroattivamente nel replay causale.

## 38. Componente riutilizzabile del punto 1 — 14 novembre

**Mandato ed esecuzione.** Marco autorizza il punto 1. Implementati wrapper/configurazione attorno al matcher originale, con hook temporaneo prima della softmax: disabled/diagnostic/active, DA/MoGE e punti/SuperFlex. Riutilizzati adattatore e memoria esistenti; nessuna copia della rete o dell’assegnazione. Runner reale e preparatore aggiornati per i futuri bundle, archivi storici invariati.

**Evidenza e limite.** Passati 7 test adapter e 9 nuovi test wrapper; nei nuovi casi metodi originali match/greedy/validazione compilati dal sorgente con modello/tensor controllati NumPy. Diagnostica e peso zero preservano l’oggetto tensor nel percorso verificato; attivo cambia un’associazione controllata senza correggere direttamente New Track. Sintassi e JSON verificati; esiti/hash in outputs/reusable_integration_20261114/verification.json. Non è verifica Torch/checkpoint reale o beneficio tracking. Nessun peso scientifico calibrato, accesso HPC, training o push.

**Conseguenza.** Punto 1 software completato; punto 2 successivo per coordinamento causale/aggiornamento geometrico. Abort riguarda soltanto la geometria; non esiste ancora rollback del tracker. Limiti 2B ed esiti HPC pendenti invariati. Documentazione in INTEGRAZIONE_RIUTILIZZABILE_20261114.md.

## 39. Mappa del risultato atteso — 14 novembre

**Richiesta di Marco.** Rappresentare il flusso RGB → maschera 2D/nuvola 3D → SuperFlex → associazione Whareformer con posizione, maschera e forma → aggiornamento delle memorie. È una riformulazione del ciclo già approvato, non una nuova scelta di rete o registrazione.

**Esecuzione e precisazioni.** Preparata MAPPA_FLUSSO_SISTEMA.md. Esplicitati feature d'aspetto della regione mascherata, XYZ baseline, adattatore geometrico, associazione esistente/nuova track e aggiornamento della forma da punti osservati registrati, dopo tutte le associazioni del frame. Distinti stato precedente e memoria per i confronti successivi; rifiuti conservano l'ultima forma valida.

**Evidenza/limite e conseguenza.** Schema coerente con roadmap e contratto software locali; descrive l'architettura obiettivo, non un ciclo completo già verificato. Nessun segmentatore nuovo scelto, training, esperimento, accesso HPC o modifica del codice. Prossimo passo operativo invariato: coordinatore causale del punto 2; validazione della registrazione ancora aperta.

## 40. Coordinamento causale del frame — 14 novembre

**Mandato ed esecuzione.** Marco autorizza il coordinatore dopo il punto 1. Implementato FrameCoordinator e collegato al runner: valida il frame, lascia associare il tracker, estrae assegnazioni dagli incrementi di history, poi committa forme separate e valuta proposte geometriche opzionali. ID nuovi effettivi, versioni separate e copie dello stato; callback prima delle pubblicazioni delle proposte accettate. Nessuna identità GT nel metodo.

**Verifica e limite.** 27 test locali superati, 11 nuovi: metodi originali tracker/matcher con track/modello/tensor controllati. Verificati stato precedente comune, rifiuti/errori/mancanti, isolamento, frame vuoti e blocco dopo errore del nucleo. Quest’ultimo richiede ricostruzione/replay: non implementato rollback né checkpoint persistente. Aggiunto percorso esplicito per frame vuoti senza inferenza. Log/hash in outputs/frame_coordinator_20261114/. Nessun esperimento Torch/HPC, training o push.

**Conseguenza.** Coordinatore completato come software; runner attuale conserva forme separate, aggiornatore geometrico reale non ancora collegato. Prossimo collegamento del candidato registrazione/accumulo e poi SuperFlex differita. La proposta generica accettata non sostituisce automaticamente il descrittore del matcher. Validazione 2B (0/12 aggiornamenti reali ammessi) ed esiti HPC pendenti invariati. Dettagli in COORDINATORE_FRAME_20261114.md.

## 41. Supporto collaborativo per la mappa — 14 novembre

**Richiesta e revisione di Marco.** Trasferire la mappa su Miro, quindi preferire una slide in ChatGPT Space e verificare uno spazio di lavoro in stile Miro. Nessuna modifica al metodo scientifico.

**Esecuzione verificata e limite.** Miro aperto alla pagina di login, accesso non effettuato. Creata e collegata una presentazione privata vuota in Space, Page ID `page_f951f11ecfbc81a48983567d55429f5d`. Il servizio di modifica restituisce «requires MXC»; nessun editor esposto nel browser. Gli strumenti presenti creano slide e fogli, ma non nuove lavagne Canvas. Nessun diagramma inserito, nessuna condivisione configurata e nessuna lavagna creata.

**Conseguenza.** Consegna collaborativa incompleta; conservare il riferimento esistente per la ripresa senza duplicazioni. Mappa locale e priorità software invariate. Non presentare una slide collaborativa come lavagna libera equivalente a Miro.

## 42. Collegamento del candidato di accumulo — 14 novembre

**Mandato ed esecuzione.** Marco autorizza di proseguire dopo il coordinatore. Implementato aggiornamento puro osservazione associata→registratore/memoria esistenti, senza cambiare metodo o gate. Inizializzazione distinta da fusione; scope video/track/sorgente, convenzioni, punti osservati, versioni e provenienza controllati. Rifiuti/errori preservano la nuvola valida. Diagnostiche delle proposte registrate; corretto il commit per non pubblicare proposte con diagnostiche non copiabili.

**Evidenza e limite.** 35 controlli locali superati: 7 adapter, 9 wrapper, 12 coordinatore, 7 updater. Registratore effettivo su trasformazione nota e forma incompatibile sintetiche; altri casi con ammissioni controllate, nessun replay reale o Torch. Runner --accumulate e preparazione punti/hash predisposti e verificati sintatticamente, non eseguiti sul prefisso ufficiale. Default accumulo disattivato, gate/configurazione del precedente pilota invariati; scala tra viste esplicitamente non verificata. Log/hash in outputs/cloud_updater_20261114/.

**Conseguenza.** Collegamento software disponibile, non validazione dell’accumulo reale: 0/12 resta l’esito reale 2B. Matching continua con forme separate; prossima interfaccia SuperFlex differita per una versione accettata e pubblicazione causale della forma. Stato solo in memoria, non checkpoint persistente. Nessun job, accesso HPC, training, inferenza SuperFlex o push. Dettagli in COLLEGAMENTO_ACCUMULO_20261114.md.

## 43. SuperFlex differita e pubblicazione causale — 14 novembre

**Mandato ed esecuzione.** Marco autorizza di proseguire dal collegamento dell’accumulo. Implementati richieste firmate dal contenuto/provenienza/versione, input normalizzato e inversa, worker che riusa la pipeline SuperFlex esistente e importazione verificata. Coordinatore seriale: blocco prima del frame successivo, validazione di tutti gli esiti, pubblicazione delle forme pronte insieme. Memoria distinta per ultima ricostruzione valida; confronto futuro su questa, fallback precedente se assente e conservazione su fallimento. Completamenti esclusi dai punti osservati.

**Verifica e limiti.** 43 test locali passati, otto nuovi; metodi originali e componenti controllati, worker GPU simulato per verificarne il cablaggio. Nessuna vera inferenza SuperFlex/Torch o replay sul prefisso. Manifest/hash e binding di nuvola/versione/configurazione, rifiuto dei backend di test per default, cache ripercorribile, nuove forme senza effetti retroattivi. Log in outputs/deferred_superflex_20261114/. Runner/preparatore predisposti per --accumulate --reconstruct; nessun checkpoint completo, alla ripresa si ripercorre la storia usando cache esatta.

**Conseguenza.** Collegamento software del ciclo disponibile, efficacia ed equivalenza reale ancora da verificare. Parametri di preprocessing/pesi e pipeline esistenti riusati, nessun nuovo split o peso geometrico calibrato. Restano 0/12 aggiornamenti reali ammessi e recupero degli esiti HPC. Prossimi runner comune delle varianti/controllo punti e aggregazione delle misure. Nessun job, accesso HPC, training o push. Dettagli in SUPERFLEX_DIFFERITA_20261114.md.

## 44. Parere sulla proposta del collega — 14 novembre

**Richiesta e proposta riferita.** Marco chiede un giudizio su pulizia Open3D, FPFH/RANSAC/ICP, accumulo, SuperFlex pretrained e valutazione Chamfer. Non attribuita al collega alcuna esecuzione.

**Analisi e raccomandazione, non decisione adottata.** Baseline candidata plausibile; distinguere posa/scala, conservare rifiuti e provenienza e correggere la lettura della Chamfer su viste parziali. Raccomandato confronto diagnostico con il candidato attuale alla ripresa sperimentale. Il precedente 0/12 riguarda PCA/multistart + ICP, non FPFH. Evidenze e fonti in [PARERE_PROPOSTA_COLLEGA_20261114.md](../PARERE_PROPOSTA_COLLEGA_20261114.md).

**Conseguenza e limite.** Nessuna sostituzione del registratore o adozione di un protocollo finale; priorità senza HPC e domanda primaria tracking invariate. Nessun nuovo esperimento, accesso HPC, inferenza o risultato.

## 45. Spiegazione delle alternative e dei compromessi — 14 novembre

**Richiesta di Marco.** Spiegare ciascun problema del parere precedente e le soluzioni sensate con pro/contro.

**Analisi, non adozione.** Approfonditi pulizia conservativa/componenti, FPFH/RGB/rifiuto, rigidità/similarità/non rigido, ammissione e budget, frequenza SuperFlex, metriche su viste parziali e controlli tracking. Precisati due limiti del controllo: pose equivalenti per simmetrie reali non implicano necessariamente fusione errata; una vista parziale non deve coprire tutta la memoria accumulata. Nessun nuovo gate fissato o spiegazione del precedente 0/12 dimostrata. Ragioni e compromessi in [PARERE_PROPOSTA_COLLEGA_20261114.md](../PARERE_PROPOSTA_COLLEGA_20261114.md), approfondimento successivo.

**Conseguenza.** Raccomandato avanzamento diagnostico progressivo senza introdurre tutte le alternative insieme. Nessuna scelta decisiva, implementazione o nuova esecuzione; direzione approvata e priorità senza HPC invariate.

## 46. HPC ripristinato e job arretrati inviati — 14 novembre

**Mandato ed esecuzione.** Marco richiede controllo HPC e lancio degli arretrati se disponibile. Accesso riuscito, coda personale inizialmente vuota. Recuperati e verificati 761899 COMPLETED/0:0 (11m35s, prefisso reale storico a peso zero esatto e nessuna differenza dal collega) e 761905 COMPLETED/0:0 (20 s, IDF1 73.2697350574193% da predizioni registrate train, protocollo per nome). Non rilanciati i completati. Step 1 soddisfatto nel perimetro del prefisso, due alias JPEG fuori segmento ancora pendenti.

**Nuove esecuzioni.** Pacchetto v4 e controller isolato predisposti; hash trasferiti verificati. Controllo pesi ha fermato il percorso al checkpoint alternativo prima di sbatch; corretto verso robust/ già presente e con SHA atteso. 763321 COMPLETED/0:0, 50 regressioni ambiente passate in 30 s; 763322 replica aggiornata e 763323 accumulo RUNNING a 2m48s, almeno 1000/3398 frame ciascuno nell’ultima osservazione; 763324 GPU differito PENDING Dependency. Dipendenze afterok sui controlli e poi sui due CPU. Nessuna riscrittura di output precedenti o sostituzione del metodo/gate.

**Limiti e conseguenza.** Nuovi esperimenti non ancora conclusi: non dichiarare verifica del nuovo ciclo reale o fusioni accettate. Ramo GPU usa replay seriale/cache, richiede almeno un esito neurale reale pronto per validare l’inferenza, distingue inizializzazioni/fusioni e conserva errori. Peso geometrico zero, non confronto di efficacia. FPFH/calibrazioni non adottati non lanciati; nessun training, download pesi, push o messaggio. Prossima lettura dei tre esiti, percorsi e limiti in RIPRESA_HPC_20261114.md; risultati/ID/hash in outputs/hpc_ripresa_20261114/.

## 47. Perimetro contaminazione, frequenza SuperFlex e selezione empirica — 14 novembre

**Decisioni esplicite di Marco.** La contaminazione da associazioni riguarda tutte le componenti della track, non nasce da SuperFlex e non diventa un filone autonomo. Mantenere salvaguardie essenziali; la registrazione di viste dello stesso oggetto resta necessaria per fonderle. Approvata inferenza SuperFlex dopo ogni aggiornamento ammesso, non politica a intervalli; pubblicazione causale e punti osservati distinti dal completamento.

**Richiesta e raccomandazione.** Marco domanda se ML e confronto di tutte le opzioni possano scegliere il compromesso e chiede la strada più promettente. Raccomandata calibrazione automatica di una pipeline classica, confronto finito sullo sviluppo e reti congelate; RGB→3D/RANSAC/ICP prioritario se pixel/texture adeguati, FPFH come confronto, rigido/similarità limitata e pulizia conservativa. Esempio di 24 combinazioni geometriche, non protocollo approvato né costo misurato. Selezione finale su tracking, geometria diagnostica e test separato. Dettagli e limiti in [PARERE_PROPOSTA_COLLEGA_20261114.md](../PARERE_PROPOSTA_COLLEGA_20261114.md).

**Conseguenza e limite.** Superata la discussione aperta sulla frequenza e ridimensionata la priorità della contaminazione generale. Nessun nuovo modello, variante, tuning o job eseguito; stato della ripresa HPC nella voce 46 non ricontrollato qui. Raccomandazione di probabilità di successo basata su metodo e casi disponibili, non superiorità sperimentale.

## 48. Approvazione della selezione e calibrazione autonome — 14 novembre

**Decisione esplicita di Marco.** Approvata ottimizzazione autonoma di parametri e scelta del metodo, con obiettivi di qualità distinti per fase, e approvata la proposta di confronto finito/in due passaggi della voce 47. L'approvazione supera lo stato di sola raccomandazione; non certifica esecuzioni o superiorità di una variante.

**Motivazione e metodo.** Scegliere dai dati il compromesso migliore in ogni fase e verificarne l'utilità nel tracking. Piano operativo e criteri centralizzati in [ROADMAP_CICLO_GEOMETRICO.md](../../evidence/ASSET_ESTERNI.md#asset-fbd7fcfeb777): calibrazione geometrica, finaliste nel ciclo completo e test separato, reti congelate. Costi/semplicità secondari a qualità comparabile; non ottimizzare il solo residuo o tasso di ammissione. Confermati inferenza dopo ogni aggiornamento ammesso e nessun filone autonomo sulla contaminazione generale.

**Conseguenza e limite.** Aggiornati piano e memoria; parametri numerici, intervalli/budget e scelte vincenti da documentare durante il lavoro autorizzato. Nessuna nuova implementazione, calibrazione o run in questa fase; stati/esiti HPC precedenti preservati, non ricontrollati. Domanda, dataset e scadenza invariati.

## 49. Provenienza della posizione nel diagramma — 14 novembre

**Richiesta e verifica.** Marco chiede quali input generino la posizione 3D. Letti estrattore EPIC, dataset e funzioni originali locali: Depth Anything V2 Metric da RGB, allineamento con profondità della scena, mediana nella maschera e centro bounding box, retroproiezione con intrinseci e trasformazione tramite posa camera EPIC Fields.

**Conseguenza e limite.** Precisata MAPPA_FLUSSO_SISTEMA.md: maschera e metadati camera/scena sono ingressi anche del ramo posizione; le feature d'aspetto non ne sono la sorgente. Corregge la spiegazione precedente incompleta, senza cambiare metodo o input precalcolati. Nessuna rigenerazione, run HPC o nuova certificazione della provenienza di ogni XYZ; priorità correnti invariate.

## 50. Runner comune, misure e aggiornamento job CPU — 14 novembre

**Mandato ed esecuzione.** Marco approva sviluppo del runner delle varianti con struttura delle misure mentre i job lavorano. Implementate cinque modalità, DA/MoGE, tracker/modelli/memorie autonomi e configurazione condivisa del candidato di accumulo. Controllo sui soli punti accumulati pubblicato per i frame successivi con stessa politica dei descrittori esistente. Esempio a peso zero, non calibrazione scientifica. Frequenza SuperFlex dopo ogni aggiornamento ammesso rispettata; nessun ramo autonomo sulla contaminazione.

**Misure e verifica.** JSONL/JSON/CSV con esiti parziali/falliti, denominatori, costi annidati e ledger dei replay, payload distinto da RSS e dati GPU solo se misurati. IDF1/mPCL nulli finché non collegato il valutatore; niente predizioni usate come GT o media automatica dei video. 58 test locali passati, otto nuovi; componenti controllati/input sintetici. CLI e sintassi verificate, pacchetto locale di solo codice con hash, nessuna run reale del runner nuovo. Dettagli in RUNNER_VARIANTI_20261114.md.

**Risultati HPC distinti.** 763322 COMPLETED/0:0 (9m56s) e 763323 COMPLETED/0:0 (12m11s), controlli zero esatti e nessuna differenza dall’export. Nel secondo: 12 inizializzazioni e 12 rifiuti, zero fusioni; conteggio per quattro rappresentazioni, con due rappresentazioni per sorgente, non 12 prove indipendenti. 763324 RUNNING a 29m19s nell’ultima osservazione, worker reale con esito ready ma ciclo non ancora concluso. Controller CPU acquisiti in outputs/hpc_ripresa_20261114/; nessuna modifica ai job attivi.

**Conseguenza e limite.** Prossimi valutatore tracking, protocollo/copertura e calibrazione-test da approvare; diagnosi registrazione ancora aperta. Nessun beneficio tracking o validazione di fusioni reali dedotti dal codice o dalle inizializzazioni. Nessun nuovo job, training, tuning, push o messaggio. Ripresa sperimentale dettagliata in RIPRESA_HPC_20261114.md.

## 51. Significato delle inizializzazioni per oggetto/frame — 14 novembre

**Richiesta e verifica.** Marco chiede se le 12 inizializzazioni riguardino lo stesso oggetto. Acquisite le transazioni del 763323 e confrontate con le annotazioni/associazioni preparate: tre track (4 tagliere, 6 coltello, 9 padella) inizializzate rispettivamente a 2893/5099/7508, ciascuna nelle quattro rappresentazioni.

**Conseguenza e limite.** Sei osservazioni geometriche: tre tagliere, due coltello, una padella; tre osservazioni successive candidate alla fusione moltiplicate per quattro configurazioni, non 12 prove fisiche indipendenti. Padella senza seconda vista, non testata in fusione. Tutte le dodici proposte rifiutate. Categorie/track predette non costituiscono nuova identità GT; nessuna nuova inferenza o cambio di metodo. Audit in outputs/hpc_ripresa_20261114/initialization_breakdown.json, resoconto RIPRESA_HPC_20261114.md.

## 52. Proposta di annotazione della mappa — 14 novembre

**Richiesta di Marco.** Revisionare la mappa aggiornata e organizzare per ogni riquadro/collegamento stato, alternative valutate/da valutare, motivazioni e miglioramenti, preservando comprensibilità.

**Proposta ed esecuzione documentale.** Preparata PROPOSTA_ANNOTAZIONI_MAPPA_20261114.md: diagramma essenziale e schede collegate; nei blocchi funzione/stato/alternative/motivi/verifica futura/evidenze, nei collegamenti contenuto/temporalità/convenzioni/errori. Precisati RGB→aspetto, intrinseci nel ramo DA, profondità allineata, inizializzazione dai dati correnti e passaggio al frame successivo. Esempi sul candidato di accumulo e sul suo ingresso di punti, senza attribuire risultati a metodi solo proposti.

**Limite e conseguenza.** Formato ancora proposto, schede complete non compilate e lavagna esterna non modificata. Nessuna modifica scientifica, nuovo esperimento o controllo HPC; risultati/stati operativi riportati dai resoconti esistenti. Priorità di sviluppo/calibrazione invariate.

## 53. Audit dei criteri e delle cause di rifiuto — 14 novembre

**Richiesta e verifica.** Marco chiede perché i punti non siano stati aggiunti. Letto codice e diagnostiche effettive: supporto >=65% entro 0.08 scala RMS in entrambe le direzioni; q90 della frazione vicina 80% <=0.15; rifiuto di pose alternative quasi equivalenti entro 5% (+epsilon) ma distinte oltre 15 gradi o 0.08 di spostamento normalizzato. Soglie diagnostiche del prototipo, non regole dei due paper o calibrazione conclusa.

**Risultato e limite.** Sei allineamenti distinti per osservazione/sorgente, duplicati nelle rappresentazioni. Due casi tagliere 5099 rifiutati solo per ambiguità, non supporto/residui. Quattro al 7508 falliscono supporto/residui, tre anche ambiguità. Non prova di identità sbagliata o incompatibilità fisica: simmetrie/viste parziali da diagnosticare. Audit in outputs/hpc_ripresa_20261114/rejection_criteria_audit.json; dettagli in RIPRESA_HPC_20261114.md. Nessun cambio di metodo, soglie o nuovo esperimento.

## 54. Criteri di rifiuto dell’accumulo verificati — 14 novembre

**Richiesta ed evidenza.** Marco chiede perché le nuove nuvole non siano state aggiunte e secondo quali criteri. Letti codice e transazioni 763323: gate su supporto bidirezionale (65%, distanza 0.08R), residuo q90 troncato (0.15R), alternative di posa (circa 5% del fit, oltre 15 gradi o centro oltre 0.08R). Tagliere 5099 respinto solo per ambiguità, non per supporto/residuo; a 7508 supporto/residuo falliscono per tagliere e coltello in entrambe le sorgenti. Valori salvati in rejection_criteria_audit.json, resoconto RIPRESA_HPC_20261114.md.

**Interpretazione e limite.** Sono controlli provvisori del candidato, non prescrizioni Whareformer/SuperFlex né parametri calibrati. Supporto 99% corrente→riferimento contro 42.3% inverso (tagliere MoGE 7508) è compatibile anche con vista parziale; pose simmetriche possono rendere eccessivo il rifiuto per ambiguità. Non dimostrata la correttezza delle fusioni scartate o l’errore delle associazioni. Nessuna nuova inferenza o modifica di soglie/metodo; diagnosi indipendente pendente.

## 55. Avvio della mappa HTML interattiva — 14 novembre

**Richiesta di Marco.** Avviare una mappa HTML con elementi spostabili e informazioni di nodi/frecce in pannello verticale al passaggio del mouse, per collaborazione ed esposizione; proporre progressivamente i contenuti in chat. Chiarire fonti, modificabilità e struttura delle schede.

**Esecuzione.** Creati index.html, app.js, contenuti.js, copia iniziale contenuti.json e guida in mappa_interattiva/. Diciannove nodi, 34 collegamenti, pannello fissabile al clic, modifica locale, salvataggio browser ed export/import. Prime tre schede di nodo e prime tre di collegamento compilate come proposte da discutere; altre esplicitamente incomplete. Fonti: decisioni/stato/roadmap, report verificati e codice per dettaglio implementativo. Nessun contenuto sincronizzato automaticamente dai Markdown.

**Evidenza e limiti.** Sintassi controllata e apertura browser verificata; selezione scheda e spostamento da tastiera con persistenza osservati. Non è collaborazione simultanea né salvataggio diretto dei file dal browser. Nessun nuovo job, risultato scientifico o pubblicazione. Prossimo: revisione progressiva delle schede in chat; preferenza HTML supera la sola proposta documentale precedente quanto al supporto, non approva automaticamente i testi.

## 56. Revisione dei filtri di fusione da svolgere più avanti — 14 novembre

**Decisione esplicita di Marco.** Dopo il chiarimento che criteri/soglie di ammissione sono stati introdotti dall’assistente come diagnostica provvisoria, Marco dispone di rivederli ma non ora e chiede di segnalarlo nei to-do.

**Conseguenza.** Registrata attività pendente su ambiguità/simmetrie e supporto bidirezionale per viste parziali. Revisione esplicitamente rinviata: nessun cambiamento di soglie, codice o job e nessuna nuova esecuzione. Non interpretare i rifiuti come prova che le nuvole siano impossibili da fondere; resto del progetto invariato.

## 57. Revisione UX/UI della mappa — 14 novembre

**Richiesta:** pannello comprimibile, zoom e accessibilità di tutti gli elementi, verifica UX/UI prima della consegna. **Esecuzione:** pannello sinistro chiuso inizialmente, zoom 20–250% con ancoraggio al puntatore, pan dello sfondo, vista completa e 100%, ridisposizione orizzontale e stile rinnovato. Contenuti e import/export conservati. **Verifica:** sintassi JavaScript, osservazione visiva e interazioni browser su apertura/chiusura, zoom pulsanti/rotella, pan e ritorno alla vista completa; corretto tipo CSS del server di anteprima. Nessuna validazione su tutti i browser/dispositivi né nuovo esito scientifico. Layout salvati dal browser preservati; ripristino esplicito applica quello nuovo.

## 58. Salvataggio diretto delle descrizioni della mappa — 14 novembre

**Scelta esplicita di Marco:** servizio locale che salva nei file del progetto, sole descrizioni dei riquadri, Modifica e Salva con campi separati. Disposizione disordinata riconosciuta ma non prioritaria. **Esecuzione:** endpoint limitato ai campi descrittivi dei nodi, JSON canonico e copia JS derivata, backup, controllo revisione per nodo, lettura server autorevole rispetto alla cache browser; errore mantiene i testi nel modulo. Collegamenti/titoli/fonti esclusi. Avvio locale Windows senza finestra di servizio visibile. **Verifica:** prove su copia isolata di persistenza, Unicode, backup, conservazione titoli/frecce, conflitto 409, campi vietati, ID collegamento e origine esterna; browser modulo e conferma Salva con testo invariato. Non è sincronizzazione simultanea o modifica dei Markdown scientifici. Nessuna nuova run o scelta scientifica.

## 59. Valutazione originale e orchestrazione della pipeline — 14 novembre

**Mandato ed esecuzione.** Marco chiede di proseguire e chiarire cosa manchi alla pipeline completa, mantenendo rinviata la revisione dei filtri. Collegati export delle osservazioni indipendenti dall’ID predetto, hash dei JSONL, scope/fps/orizzonte espliciti, funzioni originali verificate per IDF1/mPCL e comando unico da input preparati a confronto. Metriche non inventate per run incomplete o prive di annotazioni. Distinta mPCL originale su 145 scale dalla diagnostica sulle sole scale supportate; prefisso non confrontato con video intero.

**Verifica e risultati.** 763498 COMPLETED/0:0 (33 s), otto casi reali di valutatore passati; 763530 COMPLETED/0:0 (45 s), 69 test tutti eseguiti senza skip e riproduzione di IDF1 73.2697350574193%, mPCL 70.46550449586454% su predizioni P01_01 train già registrate. Locale 69 casi, due motmetrics saltati e poi eseguiti su HPC. 763531 RUNNING a 10m50s nell’ultima osservazione: prima pipeline comune di nove configurazioni zero, dipendenza afterok sui test, solo CPU e copie delle sei ricostruzioni già pronte. Nessuna nuova inferenza GPU o calibrazione.

**Consolidamento e limiti.** Acquisito 763324 COMPLETED/0:0 (43m30s), sette replay, sei ricostruzioni pronte e zero esatto; ammissioni tutte inizializzazioni, zero fusioni. La struttura software non prova validità multivista o beneficio tracking. Registratore/updater invariati per hash; revisione dei filtri resta rinviata. Mancano frontend unico e copertura/validazione/calibrazione-test, senza introduzione di un segmentatore o identità GT indipendenti. Pacchetto locale v2 e dettaglio in COMPLETAMENTO_PIPELINE_20261114.md. Nessun push o messaggio a terzi.

## 60. Collegamenti modificabili e linguaggio accessibile della mappa — 14 novembre

**Richiesta di Marco:** estendere l’editor alle frecce, chiarire funzione/evidenze delle maschere, rinominare sezioni e usare linguaggio comprensibile a chi non ha lavorato al progetto. **Esecuzione:** endpoint frecce, revisione/backup e menu di selezione; titoli Possibili miglioramenti, Coerenza dei dati, Possible points of failure. Aggiornati soltanto role/evidence/contract di B02 tramite servizio; B01 e gli altri campi manuali confrontati e preservati. Descrizioni delle frecce reali non riscritte. **Verifica:** persistenza e backup su copia isolata, preservazione estremi/titolo/nodi, rifiuto conflitto; browser selezione, modulo e conferma Salva con testo invariato. Nessun nuovo esperimento; modifica dei collegamenti supera il precedente perimetro limitato ai riquadri. Conservare motivazioni documentate e distinguere stato da risultati.

## 61. Piano del frontend unificato in attesa di approvazione — 14 novembre

**Mandato esplicito.** Marco chiede di pianificare il prossimo step e di eseguirlo soltanto dopo il suo ok. Questa condizione prevale sull’autonomia precedente per l’avvio di questo specifico step; non cancella job già autorizzati o altre decisioni.

**Piano proposto, non esecuzione.** Dopo lettura degli estrattori/configurazioni originali e del nucleo portabile, definita sequenza in PIANO_FRONTEND_UNIFICATO_20261114.md: verifica asset/ambienti, contratto osservazioni, adattatore con riuso/rigenerazione, comando unico, verifiche e piccolo pilota. Distinti posizione baseline in scena e nuvole di forma, PCA preaddestrata e mapping VISOR/RGB. Tre frame noti con storia precedente del tracker mantenuta; niente ricostruzione estesa della scena implicita.

**Limiti e conseguenza.** Attesa dell’ok: nessun codice implementato, modello eseguito o nuovo job per questo piano. Rigenerazione/equivalenza dipendono da pesi, PCA e immagini compatibili; non dichiararle garantite prima delle verifiche. Revisione dei filtri resta rinviata, calibrazione/copertura estesa fuori dallo step. Aggiornati stato/to-do e riferimenti operativi; nessuna nuova conclusione scientifica.

## 62. Completamento segnaposto della mappa — 14 novembre

Completati i tre segnaposto di B01/B02 nella mappa: EPIC-KITCHENS, provenienza VISOR e modulo di segmentazione (SAM 2 come esempio da valutare, con inizializzazione esplicita). Resto dei campi preservato. Marco chiarisce che le parentesi quadre nei suoi testi sono richieste di completamento da parte dell’assistente. Nessuna adozione o implementazione di un segmentatore. Fonte primaria consultata: https://github.com/facebookresearch/sam2.

## 63. Approvazione frontend e primo percorso verificato — 14 novembre

**Approvazione ed esecuzione.** Marco risponde ok al piano. Implementati frontend_inputs.py, validazione contratto/cache e ingresso alternativo nel comando unico. Pilota di dieci detection P01_01 nei tre frame noti, storia di 3398 frame conservata e quattro file dati byte-identici. Provenienza nel nuovo bundle, originali preservati. 72 casi locali, 70 passati e due skip delle dipendenze motmetrics, non conteggiati come eseguiti.

**Limite reale.** Nei percorsi HPC controllati non individuati asset DINOv2/PCA/scala con identità sufficiente; PCA locale esiste ma legame alle feature ufficiali non certificato. Nessuna assenza globale affermata. Ramo rigenerato non implementato/verificato integralmente: resta pendente risolvere asset/ambiente e pilota, senza sostituire modelli o dichiarare parità dalla cache. Nessun filtro modificato, nuovo job, fit PCA o MVS implicito. Dettaglio e inventario in FRONTEND_AVANZAMENTO_20261114.md.

**Risultato precedente consolidato.** 763531 completato 0:0 in 23m24s, tutte le nove configurazioni zero completate/valutate ed esatte rispetto alla baseline. Copie acquisite in outputs/frontend_20261114/pipeline_763531/. Nessuna conclusione su beneficio tracking o fusioni reali; piano frontend approvato ma ancora parzialmente eseguito.

## 64. Verifica salvataggio revisione mappa — 14 novembre

Verificata persistenza della revisione manuale di B01/B02/B03 ed E01/E02/E03: JSON valido, copia JS offline e servizio identici; 12 backup, nessun temporaneo residuo. Browser con conferma Salva e nessun modulo aperto. Verifica del salvataggio, non approvazione scientifica; contenuti invariati.

## 65. Organizzazione e ripresa della mappa — 14 novembre

Mappa nella cartella dedicata mappa_interattiva/ della repository locale, con README.md canonico, inventario, avvio e istruzioni di ripresa in altra chat. LEGGIMI rimanda al README; backup esclusi da Git. Nessuno spostamento dei file applicativi, nessun commit/push. contenuti.json invariato per hash; preservare le schede manuali B01/B02/B03 ed E01/E02/E03.

## 66. Consegna del contesto a un altro provider AI — 14 novembre 2026

**Mandato e scelta.** Marco autorizza aggiornamento della cartella e di GitHub per riprendere con altro provider. Creato LEGGIMI_PASSAGGIO_AI.md come ingresso corrente, conservando memoria storica e revisioni manuali della mappa. Preparata pubblicazione selettiva su main a partire da fc5aa30, senza riscrittura della storia del collega.

**Evidenza e limite.** Guida collega codice, risultati acquisiti, dipendenze e prossimi passi. Frontend cache verificato ma rigenerazione ancora pendente; filtri esplicitamente rinviati; nessuna fusione multivista o beneficio tracking dimostrati. Non ripetuti esperimenti. Dati grandi, pesi e accessi esclusi: clone sufficiente per contesto/codice/evidenze leggere, non per inferenza senza asset esterni.

**Conseguenza.** Il prossimo provider legge la guida prima dei resoconti storici; prosegue il frontend già approvato e mantiene i vincoli. Pubblicazione eseguita e riferimento main remoto verificato al commit 6d7a8b7; esito registrato in docs/CONDIVISIONE.md e inventario delle copie con hash. Nessuna nuova scelta scientifica.

## 67. Repository ordinata e ingresso unico — 14 novembre 2026

**Revisione esplicita.** Marco richiede GitHub pulito, senza rami di codice morti o riferimenti locali non validi. Il README diventa l'unico ingresso; rimosso START_HERE e il segnaposto Integration. Nove file pilota sostituiti sono rimossi dalla versione Git attuale e restano recuperabili al commit 519e2b1; gli originali locali sono conservati. Documenti storici distinti in context/archive, stato/attività/roadmap operative riscritti senza stati intermedi contraddittori. Non modificati metodo, filtri o risultati del collega.

**Esecuzione e controlli.** Corretti collegamenti locali dopo il riordino; tavole non distribuite dichiarate come tali, senza collegamenti fittizi. Sorgente esterno dei test configurabile con WHAREFORMER_SRC; requirements dei test e controllo strutturale ripetibile aggiunti. Suite sul codice riordinato: 72 casi, 70 passati e due skip motmetrics, nessuna inferenza nuova. La mappa manuale è preservata per hash, incluse le successive schede B04/B05/B06 salvate localmente. Risoluzione delle fonti separata dai testi manuali; servizio verificato in sola lettura su asset/API/documenti e rifiuto di file non elencati. Controllo strutturale superato: percorsi locali, sintassi e inventario; aree Whareformer e SuperFlex invariate. Esito pubblicazione: main remoto verificato al commit 0865949eab4d916bad6626fcdfc786a9032b7d7b.

**Regola permanente.** Tenere documentazione corrente separata dalla storia, percorsi esterni espliciti e codice operativo privo di runner superati; verificare collegamenti e hash prima di pubblicare. Conservare cronologia e provenienza senza trattarle come istruzioni correnti. Frontend ancora parziale e revisione filtri rinviata.

## 68. Proposta di roadmap per concludere la pipeline — 14 novembre 2026

**Richiesta e analisi.** Marco chiede una proposta dopo lettura di GitHub e stato. Main verificato 0865949; riletti codice dell'ingresso, configurazione zero, asset/inventario e risultati acquisiti. Distinti ciclo software collegato, percorso rigenerato incompleto e beneficio ancora non misurato.

**Proposta, non decisione approvata.** Sequenza e criteri in PROPOSTA_CHIUSURA_PIPELINE_20261114.md: asset/frontend, copertura, verifica multivista subordinata alla riattivazione dei filtri, confronti con peso attivo e verifica finale riproducibile. Finestre fino al 23 novembre indicative e condizionate, non promessa di tempi. Si riusano runner/metriche esistenti; nessun training o segmentatore nuovo.

**Conseguenza e limite.** Frontend già approvato resta primo lavoro. Il rinvio dei filtri rimane valido; nessun esperimento, modifica al codice, push o nuova assegnazione al collega eseguiti per questa proposta. La ridotta copertura e le sole inizializzazioni non certificano fusione multivista; l'eventuale assenza di beneficio va documentata. Memoria locale collegata alla proposta senza sostituire il piano approvato.

## 69. Prima una singola esecuzione su video completo — 14 novembre 2026

**Chiarimento e decisione esplicita.** Marco indica come obiettivo prioritario chiudere un ciclo completo della pipeline, dall’inizio alla fine di un video. Scelta delle alternative e ottimizzazione seguono questo traguardo, non lo bloccano. Rivedere la sequenza proposta in questo senso.

**Conseguenza operativa.** Completare il collegamento minimo del frontend con componenti/configurazione provvisori espliciti, preparare l’intera sequenza e riusare runner, memoria, SuperFlex e valutatore già presenti. P01_01 è candidato naturale di sviluppo, non split di test indipendente già scelto. Un pilota corto rimane controllo preventivo, non risultato sostitutivo del video completo. Nessuna nuova inferenza o modifica al codice in questo chiarimento.

**Limite mantenuto.** Filtri ancora rinviati e invariati; il completamento della run non certifica fusione multivista o miglioramento. Per il primo ingresso restano dichiarati maschere, camera/pose e asset scena; nessuna promessa di ingresso RGB-only arbitrario. Aggiornate priorità in stato, attività, roadmap, discussione e proposta locale.

## 70. Round completo, fedeltà ai paper e registro critico — 14 novembre 2026

**Mandato esplicito.** Marco conferma priorità alla prima run completa; dubbi e tradeoff devono essere riconosciuti e registrati, poi affrontati sistematicamente. Conservare l’approccio dei paper quando applicabile e funzionante; annotare alternative senza anteporne la selezione al primo ciclo.

**Esecuzione documentale e prima evidenza.** Creato REGISTRO_CRITICITA_PIPELINE.md con nove punti iniziali, distinguendo fonte originale/adattamento, impatto e verifica. Riletto il vecchio preparatore e gli estrattori originali: arresto a 7508 esplicito nel nostro diagnostico, dati ufficiali completi P01_01 già presenti con hash. Non implica frontend rigenerato o copertura geometrica completa. Nessuna nuova inferenza, algoritmo modificato o push in questa fase.

**Conseguenza e limiti.** Prima prova deve dichiarare input rigenerati/riusati, copertura, fusioni/rifiuti/fallback e configurazione. L’integrazione funzionante è obiettivo, non esito garantito; una run completa non prova automaticamente accumulo multivista o beneficio. Filtri ancora rinviati. Aggiornate istruzioni persistenti, stato, attività, roadmap, discussione e guida.


## 71. Esecuzione completa a geometria attiva — 14 novembre 2026

**Mandato esplicito ed esecuzione.** Marco richiede il lavoro operativo fino alla fine del video e autorizza riuso dichiarato di artefatti verificati. Avviato 764454 su intero ingresso ufficiale P01_01, non soltanto replay del tracking: associazioni neurali attive, aggiornamenti dei punti osservati e worker SuperFlex dopo ogni ammissione. Scelta operativa provvisoria DA, peso 0.1, distanza neutra 0, senza calibrazione né modifica dei gate. Il ramo DA è già presente e usa gli stessi input di osservazione del percorso verificato; la scelta non è una preferenza scientifica dimostrata su MoGE.

**Evidenza e limiti.** Bundle preparato e verificato su 110590 osservazioni/33310 frame ufficiali, 71 geometrie in 38 frame; due alias esclusi. Nessuna nuova estrazione DINOv2/PCA/XYZ o profondità dalle immagini: cache esplicitamente riusata, nuova inferenza SuperFlex richiesta sugli stati ammessi. Video nei metadati 99135 frame, ultima osservazione ufficiale 98099: protocollo originale sparso, non inferenza RGB su ogni frame. Job osservato RUNNING, esiti finali da verificare.

**Conseguenza.** Telemetria con correzioni effettive dei logits e origine dei confronti, memoria osservata esportata. Separare fine della sequenza, fusioni multivista ed efficacia; il confronto delle alternative segue la prima run. Le ultime indicazioni locali prevalgono sulla roadmap remota precedente; preservati storia, contributi del collega e mappa manuale. Filtri ancora rinviati.


## 72. Esito completo e fusioni effettive — 14 novembre 2026

**Risultato verificato.** 764454 COMPLETED 0:0 (8m40s) e 764474 COMPLETED 0:0 (53s). Intero protocollo P01_01, 33310 frame/110590 osservazioni; 18 inizializzazioni, sette fusioni ammesse su due track predette, 46 rifiuti e 25 nuove SuperFlex riuscite. 695 correzioni effettive, 76 confronti futuri con forme da fusioni. Memoria finale dei soli punti osservati ricostruita con scarto massimo 2.22e-16; nessun completamento reinserito. 72 test HPC passati, nessuno saltato.

**Evidenza e limite.** Feature/XYZ e geometrie per osservazione riusati con hash; copertura geometrica 71/110590, non RGB completo. Accuratezza fisica delle fusioni non certificata. Assegnazioni identiche alla baseline, IDF1 73.269735% e mPCL 70.465504%: nessun beneficio con peso 0.1. Valutazione definitiva con orizzonte originale 99135, correggendo quella intermedia 98099 senza rifare tracking.

**Conseguenza.** Primo ciclo operativo chiuso con fusioni e uso futuro verificati; successivi frontend/copertura/qualità/calibrazione-test restano distinti. Filtri invariati e revisione ancora rinviata. Output completi acquisiti localmente, evidenze leggere pubblicate e verificate su main al commit 8694e4b; preservate le revisioni manuali B07 ed E01–E06/E08/E09 rispetto al remoto 0865949. Nessun job di questa run attivo/in attesa. Dettaglio nel resoconto della prima run completa.

## 73. Analisi critica e raccomandazioni dopo la prima run — 14 novembre 2026

**Richiesta e analisi, non approvazione.** Marco chiede se il percorso sia end to end, quali criticità emergano e pro/contro dei prossimi approcci. Confermato il ciclo da input preparati, distinto da frontend RGB e validazione scientifica. Riletti report/audit/codice; nessun nuovo esperimento o cambio dei filtri.

**Nuove evidenze descrittive.** 695 correzioni tutte negative con peso 0.1/distanza neutra 0; mediana assoluta 0.00629963. Il codice lascia direttamente invariati Nuova track e confronti mancanti: rischio di asimmetria da disponibilità, non effetto empirico dimostrato. Sette fusioni su 53 tentativi successivi, concentrate in due track; sette rifiuti per sola ambiguità. Registrato C11.

**Raccomandazione da discutere.** Prima validità geometrica/discriminatività/margini sui dati esistenti, poi maggiore copertura e confronti attivi appaiati; frontend RGB come obiettivo distinto. Alternative, vantaggi e costi qualitativi in VALUTAZIONE_PRIMA_RUN_20261114.md. Revisione dei filtri resta rinviata; nessuna modifica della domanda/dataset/protocollo o nuova direzione principale approvata da questo parere.

## 74. Grande campagna HPC autorizzata e avviata — 15 novembre 2026

**Mandato e scelta operativa.** Marco richiede una grande run e conferma avvio dopo i controlli. Congelati 247 frame/446 osservazioni già disponibili con join esatti e politica categorie precedente; nuova geometria DA/MoGE/SuperFlex dalle immagini selezionate, baseline ufficiale riusata. Matrice finita: 29 configurazioni W0/G0, forme separate, punti accumulati e SuperFlex accumulato; pesi 0.1/1 e distanze neutre 0/0.1, più controlli zero. Nessuna scelta automatica del vincitore o test held-out; gate/registratore invariati.

**Verifica ed esecuzione.** 764670 COMPLETED 0:0 (1m35s), 76 test remoti passati, hash e campione verificati. 764674 RUNNING sulla geometria, 764675 PENDING sul bundle, 764678/764679 PENDING sui gruppi. Dopo rifiuto QOSMaxSubmitJobPerUserLimit (quattro inviati/due attivi), sostituiti gli array con due gruppi seriali; ricevuta parziale preservata e nessun job duplicato. Timeout 45 minuti/trial, budget massimo 9.5 ore GPU; riepilogo automatico dopo entrambi i gruppi. Log e ripresa in CAMPAGNA_HPC_20261115.md.

**Aggiornamento verificato.** Geometria 764674 COMPLETED 0:0 (11m38s), bundle 764675 COMPLETED 0:0 (1m41s); 446 nuvole e forme pronte per ciascuna sorgente, zero mismatch di metadati e feature baseline byte-identiche. Gruppi 764678/764679 entrambi RUNNING.

**Limiti e conseguenza.** Le 446 osservazioni sono ora pronte; copertura ancora 0.4033% del totale. Risultati dei 29 confronti ancora da acquisire. Nuova telemetria margini/probabilità; nessuna conclusione sul beneficio. Revisione filtri ancora rinviata; frontend completo DINOv2/PCA/XYZ dalle immagini distinto. Mantenere stato dei job e non rilanciare verifiche concluse per ricostruire il contesto.

## 75. Campagna conclusa: esito nullo di tracking nella griglia — 15 novembre 2026

**Risultato verificato.** Su richiesta di stato di Marco acquisiti accounting e report: 29/29 configurazioni complete e valutate, tutti i trial con codice 0. 764678 COMPLETED 0:0 (4h13m00s), 764679 COMPLETED 0:0 (3h54m41s), riepilogo 765084 COMPLETED 0:0 (42s). Nessun job attivo/in attesa, controllo zero esatto; nessun nuovo job lanciato durante l'acquisizione.

**Evidenza e limite.** Tutte le assegnazioni identiche a W0; IDF1 73.269735% e mPCL 70.465504%. Per variante con accumulo DA 23 inizializzazioni/31 fusioni/392 rifiuti, MoGE 23/40/383; per S-accumulo 54/63 SuperFlex pronte, nessun fallimento. Ripetizioni fra varianti non indipendenti e più fusioni non certificano migliore geometria. Campione 446 osservazioni/247 frame, sviluppo/train e copertura 0.4033%.

**Conseguenza.** Nessun vincitore di tracking nella griglia; diagnosi di margini/distanze e opportunità di associazione prima di ulteriori cambi. Non dedurre inutilità generale della geometria. Risultati e accounting scaricati; grandi output delle varianti conservati sull'HPC. Filtri invariati e revisione ancora rinviata. Resoconto finale della campagna collegato da stato/TODO.

## 76. Revisione della mappa con scrittura riservata a Marco — 15 novembre 2026

**Mandato esplicito.** Marco chiede di ricostruire il contesto e assisterlo nel rendere comprensibili e aggiornati i commenti di nodi/frecce; i testi della mappa devono essere modificati da lui. Questo vincolo supera per la revisione corrente le precedenti richieste di compilazione automatica e i segnaposto storici.

**Analisi ed evidenza.** Rilette memoria, schede, risultati e codice pertinente; predisposta [checklist di revisione](../REVISIONE_MAPPA_20261115.md), non testi sostitutivi. Su 19 nodi/34 frecce, 12/26 sono segnaposto. Segnalati tra gli altri confusione modello/input RGB, attestazione non dimostrata di risultati equivalenti al paper, confronto primitiva-per-primitiva non corrispondente al D2 attuale e stati precedenti alle run concluse. Riepilogo locale conferma zero differenze di assegnazione in tutte le 29 configurazioni; nessuna nuova inferenza o verifica remota.

**Conseguenza e limite.** Mappa preservata; scrittura manuale e verifica progressiva ancora da svolgere. Aggiornata soltanto la memoria della revisione, senza cambiare domanda, metodo, priorità scientifiche o rinvio dei filtri.

## 77. Collocazione della forma nella scena: tema prioritario da discutere

**Richiesta esplicita.** Marco chiede di registrare come tema importante la fattibilità della memoria 3D collocata nella scena e aggiornabile: dimensioni, rotazione, posizione e allineamento dei nuovi punti. La sua principale preoccupazione è la complessità e il rischio di incoerenza, non soltanto la discriminatività della forma.

**Conseguenza.** Attività distinta nei to-do e criticità C13, allineata allo stato. Separare confronto invariante, registrazione/ammissione e ancoraggio alla scena; verificare scala e catena delle trasformazioni senza presumere che XYZ o inversa della normalizzazione risolvano tutti i passaggi. Richiesta di discussione, non approvazione di nuovo modulo, protocollo o cambio della domanda principale; nessuna modifica alla mappa o nuova esecuzione.

## 78. Pubblicazione degli aggiornamenti su GitHub — 15 novembre 2026

**Mandato ed esito.** Su richiesta esplicita di Marco, aggiornato main della repository comune da d8fb991 a 0fce33b senza forzature; commit e riferimento remoto verificati.

**Perimetro e controlli.** Aggiornamenti pubblicati su `main`, commit [0fce33b](https://github.com/Federico-cia/Whareformer-SuperFlex-Project/commit/0fce33b6acdea13d6d36bf557fcbf0c311b34ae7), riferimento remoto verificato dopo il push. Inclusi snapshot manuale della mappa, checklist di revisione, decisioni ancora pendenti e memoria corrente; corretto il README sui dati riusati rispetto alla geometria rigenerata. Codice e risultati della campagna erano già su remoto a d8fb991. Preservati contributi del collega e storia Git; nessun nuovo esperimento o cambio dei filtri. Controlli: 467 collegamenti, 41 sorgenti Python e 179 hash senza errori, servizio mappa in sola lettura superato; 13 file controllati senza pattern sensibili rilevati, nei limiti del controllo. Mappa copiata byte per byte dalla versione manuale locale.

**Conseguenza.** Consegna disponibile su main. Revisione della mappa ancora manuale; architettura della forma, ammissione e collocazione nella scena restano discussioni aperte, non nuove scelte metodologiche.

## 79. Avvio del brainstorming sull'integrazione della forma — 16 novembre 2026

**Richiesta.** Marco sceglie il primo punto importante del TODO come tema da spiegare e discutere: architettura e influenza della forma nell'associazione Whareformer.

**Proposte dell'assistente, non scelte approvate.** Confrontare correzione esterna calibrata, fusione con pochi parametri appresi mantenendo congelate le reti e adattamento della rete. Prima di scegliere, raccomandata diagnosi della discriminatività delle distanze e del loro rapporto con i margini originali; discutere anche geometria mancante e Nuova track. Le 29 configurazioni con associazioni identiche non identificano da sole la causa dell'esito nullo.

**Conseguenza e limite.** Brainstorming avviato; selezione metodologica condivisa con il compagno ancora aperta. Nessuna nuova analisi quantitativa, modifica a codice/mappa/filtri o esecuzione HPC. Restano validi risultati e vincoli precedenti.

## 80. Richiesta di una stima giustificata del peso e dei dati — 16 novembre 2026

**Criterio espresso da Marco.** La forma dovrebbe ricevere un trattamento scientificamente coerente con gli altri input. Richiede metodi concreti per stimare il peso e chiarire i dati necessari; se non convincenti considera l'integrazione nel modello con riaddestramento. Preoccupazione computazionale espressa, non impossibilità misurata o scelta finale approvata.

**Verifica e proposte.** Codice e paper originali: due distanze aspetto/posizione, embedding e Transformer appresi, training con associazioni GT. Nessun peso manuale globale per ciascun input. Discusse selezione di iperparametri mediante replay sullo sviluppo, piccola fusione supervisionata su logits congelati e adattamento interno del matcher. [Resoconto con dati, fonti e limiti](../DISCUSSIONE_INTEGRAZIONE_FORMA_20261116.md).

**Conseguenza.** Proposta prioritaria: verificare target originali e join alle geometrie; le track predette non sono GT e i campioni attuali non provano sufficiente copertura. Tutte le alternative richiedono evidenza d'associazione e valutazione separata. Nessuna nuova calibrazione, annotazione, implementazione o run; scelta con il compagno ancora aperta, filtri invariati.

## 81. Tentare entrambe le integrazioni senza nuove etichette manuali — 16 novembre 2026

**Direzione esplicita.** Marco vuole tentare fusione geometrica esterna e riaddestramento Whareformer; prima richiede fattibilità e definizione della distanza. Esclude qualsiasi nuova etichettatura manuale e preferisce gli stessi dati del training originale. Superate l'alternativa condizionale e la proposta manuale delle discussioni 79/80; scelta finale del metodo e protocollo dettagliato ancora aperti. Richiesta attuale di analisi, non lancio automatico di training/campagna.

**Verifiche.** Codice originale genera target oracle dalle annotazioni, con identità EPIC basate su nomi ed esclusioni configurate; manifest di feature/target senza storia geometrica completa. D2 già implementato; Chamfer allineata candidata. Export mesh SuperFlex concatena primitive, non estrae superficie esterna dell'unione. [Resoconto, fonti e limiti](../FATTIBILITA_DUE_INTEGRAZIONI_20261116.md).

**Conseguenza.** Prima verificare dati/target e provenienza, poi costo/copertura geometrica e distanza comune alle due prove. Fusioni/pesi/modelli ancora non modificati; accesso al training completo e costo non certificati. Nessun job, download o nuova annotazione. Conservati risultati precedenti e rinvio dei filtri.

## 82. Valutazione critica dei due percorsi

**Richiesta e analisi.** Marco chiede criticità del piano. Evidenziato il limite condiviso della distanza scalare e la necessità di verificarne informazione complementare ad aspetto/posizione, non sola discriminatività marginale. Richiamati limiti delle identità benchmark, disponibilità geometrica, memorie oracle/predette, attribuzione causale del beneficio e fattibilità temporale.

**Proposte e limiti.** Controllo senza geometria con pari nuovo training e geometria semplice dagli stessi punti; dettagli nel [resoconto aggiornato](../FATTIBILITA_DUE_INTEGRAZIONI_20261116.md). Nessuna nuova analisi quantitativa, decisione di protocollo, implementazione o run. Direzione dei due percorsi e divieto di nuove etichette manuali invariati.

## 83. Ripresa editoriale e riordino visivo della mappa — 21 novembre 2026

**Mandato.** Marco richiede controllo degli aggiornamenti della repository, completamento dei commenti mancanti nello stile delle schede manuali e revisione grafica. I testi vanno prima consegnati in chat: soltanto dopo conferma esplicita potranno essere applicati alla mappa. Il vincolo sostituisce la precedente modifica esclusivamente manuale. Confermati sintesi, tono scientifico comprensibile a valutatori esterni con basi ML/CV, nodi dedicati al processo e frecce alla dipendenza fra output e input.

**Direzione visiva richiesta.** Flusso principale dall'alto al basso, incroci e sovrapposizioni ridotti al minimo; distinguere processi e decisioni e attribuire componenti/collegamenti originali Whareformer, originali SuperFlex e aggiunte del progetto. Superato il precedente rinvio del riordino grafico. Perimetro dei campi, eventuale revisione dei testi esistenti, versione scientifica rappresentata e libertà strutturale da chiarire con Marco prima dell'esecuzione.

**Verifica e limite.** Main remoto ccc1376c5a046a41ec2525d6ee6668f06b3b13e0, un commit dopo 0fce33b: modifica soltanto memoria/documentazione e inventario, senza codice o mappa. prepare/superflex-core non ha commit aggiuntivi rispetto a 0fce33b. Nessuna sincronizzazione Git né nuova attività sperimentale. Riletti JSON e schede manuali; residui nove nodi/tredici frecce, più E10. Nessuna modifica alla mappa; prossimo passo chiarimenti, bozze in chat e definizione della revisione grafica.

## 84. Perimetro editoriale e modalità di scelta visiva confermati — 21 novembre 2026

**Decisioni esplicite.** Completare tutti i campi delle schede mancanti e usare «-» quando non c'è contenuto sostanziale; testi esistenti da rivedere successivamente. Approvato rappresentare l'implementazione attuale e lasciare le alternative nelle schede, senza presentarle come componenti eseguite. Una sola mappa, consultata soprattutto nell'interfaccia interattiva. L'assistente può aggiungere/rimuovere nodi e collegamenti per rendere chiaro l'intero processo. Approvati rettangoli per i processi, rombi per le decisioni e colori accompagnati da etichette/legenda per provenienza Whareformer, SuperFlex e progetto, con risorse esterne neutre.

**Vincolo di revisione.** Marco richiede diverse proposte visive da confrontare: sceglierà quella da applicare poi a tutta la mappa. Resta necessaria conferma dei testi prima dell'inserimento. Non costituisce scelta già effettuata di un layout o approvazione delle bozze.

**Esecuzione e limiti.** Preparati [testi dei nove nodi e tredici collegamenti mancanti, più E10](../../evidence/ASSET_ESTERNI.md#asset-b6532746ea52), verificando codice originale di profondità/posizione e aggiornamento baseline, coordinatore e memoria geometrica. Tre anteprime separate del ciclo critico: Rami paralleli, Asse centrale, Fasi separate; lettura browser e apertura scheda verificate, sintassi controllata. Sono esempi di disposizione, non nuova mappa completa o validazione scientifica. Nessuna modifica a testi/applicazione della mappa e nessuna nuova esecuzione sperimentale. Prossimo passo: revisione in chat e scelta grafica; eventuali schede nuove dopo la scelta della struttura.

## 85. Alternativa statica per visualizzare le proposte — 21 novembre 2026

**Problema ed esecuzione.** Marco non riesce a visualizzare le alternative interattive; causa non accertata. Esportate e ispezionate tre immagini PNG delle disposizioni già proposte in `outputs/revisione_mappa_20261121/`, da mostrare direttamente in chat. È una modalità alternativa di revisione, non un cambio del progetto della mappa. Nessuna proposta scelta, testo approvato o modifica alla mappa corrente; restano pendenti scelta visiva e revisione dei commenti.

## 86. Scelta «Rami paralleli» e anteprima dell'intero processo — 21 novembre 2026

**Revisione esplicita successiva.** Dopo la consegna dell'anteprima, Marco conferma «Va bene questa mappa» e chiede se siano stati aggiunti nodi e collegamenti. Struttura complessiva approvata. Riconfrontati i file: da 19 nodi/34 frecce a 39/49, incremento netto 20/15 per scomposizioni e accorpamenti rappresentativi; nessun nuovo processo scientifico introdotto. La conferma non approva automaticamente i commenti completi o le nuove schede. Mappa ancora non applicata durante il chiarimento.

**Decisione e limite.** Marco sceglie «Rami paralleli» e richiede un'anteprima dell'intera mappa prima di applicare modifiche. È approvato lo stile di disposizione, non ancora la struttura complessiva né i testi.

**Esecuzione.** Generata [anteprima completa separata](../../evidence/ASSET_ESTERNI.md#asset-c2a6dac1bf22), con SVG, tre ritagli e specifica di provenienza. Coperti i 19 blocchi precedenti in 39 elementi/49 connessioni. Distinti procedimenti originali Whareformer, SuperFlex, modelli/risorse esterni e aggiunte del progetto; memorie precedenti separate, correzione esterna prima dell'assegnazione, inizializzazione geometrica anche tardiva, rifiuto della fusione e fallimento di SuperFlex dopo l'ammissione. Segnalati output baseline riusati, geometria sul campione e criteri provvisori. [Dettagli e limiti](../../evidence/ASSET_ESTERNI.md#asset-272ac4ae575d).

**Verifiche e conseguenza.** Riletti adattatore/coordinatore/aggiornatore dei punti, controllata copertura dei blocchi e ispezionate le immagini; corretti testi fuori dai riquadri. Contenuti della mappa corrente invariati per hash, applicazione non modificata. Nessuna nuova run o modifica metodologica. Attendere revisione della bozza complessiva e dei commenti prima dell'applicazione; le eventuali schede nuove dipendono dalla struttura confermata.

## 87. Proposte dei commenti per la struttura confermata — 21 novembre 2026

**Mandato.** Marco autorizza a procedere seguendo le regole già definite, dopo il chiarimento che le nuove schede devono essere proposte in chat. Resta il vincolo di confermare i testi prima di inserirli nella mappa; nessuna approvazione implicita delle formulazioni nuove.

**Esecuzione.** Preparati [commenti da revisionare](../../evidence/ASSET_ESTERNI.md#asset-597cb4c6c15a) per 28 riquadri e 39 collegamenti nuovi o ridistribuiti. La [specifica separata](../../evidence/ASSET_ESTERNI.md#asset-1be0b98805d6) copre tutte le 39/49 schede con nove campi, usando «-» dove non c'è contenuto aggiuntivo sostanziale. Le schede manuali equivalenti sono conservate e le bozze precedenti riusate, senza avviare la revisione dei vecchi testi. R/C identificano la proposta, non ID già applicati. Nodi descrivono processi; frecce spiegano dipendenze fra dati e passaggi.

**Evidenze e limiti.** Riletti codice originale di estrazione/PCA/assegnazione e componenti del ciclo geometrico. Precisati memoria di riserva delle forme singole, controlli geometrici provvisori e distinzione fra punti aggiornati e ultima forma riuscita. Verificati copertura, campi, riferimenti e conservazione dei testi manuali; JSON e copia offline correnti invariati per hash. Nessun nuovo test scientifico, job, training o modifica di metodo. Prossimo passo: revisione dei testi e successiva applicazione di struttura approvata e testi confermati.

## 88. Testi confermati, mappa applicata e HTML aperto — 21 novembre 2026

**Autorizzazione.** Marco conferma l'inserimento dei testi e richiede l'apertura dell'HTML nella chat. Superato il precedente stato di attesa della conferma editoriale; la revisione scientifica dei vecchi commenti rimane una fase distinta.

**Esecuzione.** Applicata la struttura Rami paralleli con 39 riquadri R01–R39 e 49 collegamenti C01–C49, nove campi per scheda, mantenendo i testi manuali equivalenti e inserendo le bozze confermate. Aggiornati contenuti autorevoli, copia offline, pagina/interfaccia e guida. Riprodotti colori e geometria dell'anteprima; mantenuti zoom, esplorazione, schede ed editor, navigazione diretta e disposizione nel browser. Isolato il vecchio salvataggio di posizioni per evitare il ripristino della disposizione superata. Copia completa precedente in `mappa_interattiva/backup/prima-rami-paralleli-2026-11-21T12-40-32-510Z/`; [ricevuta](../../evidence/ASSET_ESTERNI.md#asset-02ba0b6a0060).

**Verifiche effettive.** Sintassi JS, 39 nodi e 49 percorsi del disegno, nessuna differenza nei 792 campi rispetto alla specifica confermata, JSON e copia offline identici. Servizio locale: 88 revisioni. Browser: schede di nodo e freccia consultabili, salvataggio invariato riuscito, spostamento da tastiera e ritorno alle coordinate iniziali. HTML aperto nel browser della chat e conservato come risultato, vista riportata all'inizio. Servizio locale attivo su 127.0.0.1:8767 nell'ultima verifica; nessun nuovo esperimento, job HPC o push. Conferma dei testi e corretto funzionamento dell'interfaccia non certificano validità fisica delle ricostruzioni o beneficio di tracking.

## 89. Pubblicazione della mappa approvata — 21 novembre 2026

Marco richiede l’aggiornamento della repository GitHub dopo aver approvato e consultato la mappa. Preparazione sul checkout di pubblicazione derivato da main ccc1376, senza riscrittura della storia o dei contributi del collega. Perimetro: mappa Rami paralleli e testi confermati, provenienza editoriale e memoria corrente, comprese le indicazioni del 16 novembre. Collegamenti adattati al clone; dati, pesi, sorgenti esterne e backup locali esclusi. Pubblicazione non ancora verificata in questo stato; nessun nuovo esperimento o job HPC.

**Pubblicazione verificata.** Aggiornamento pubblicato su `main`, commit [c612cad](https://github.com/Federico-cia/Whareformer-SuperFlex-Project/commit/c612cad4c161fd3bfcca11ba31525102cee5ab58); riferimento remoto verificato tramite confronto GitHub, identico al commit pubblicato. Inclusi mappa Rami paralleli con 39 riquadri/49 collegamenti e testi confermati, interfaccia, fonti portabili, provenienza e memoria corrente. 34 file nel commit; contributi del collega e storia preservati. Controlli: 521 collegamenti, 41 sorgenti Python e 192 hash senza errori; servizio mappa, 792 campi, copia offline, estremi dei collegamenti e disegno verificati. JSON e copia offline identici ai file locali approvati; nessun pattern di credenziale rilevato nel controllo dei file modificati, nei limiti della ricerca. Connettore GitHub disponibile in lettura ma scrittura rifiutata (403); pubblicazione eseguita con Git autenticato e certificati di sistema. Nessun nuovo esperimento, training, job HPC o modifica dei filtri. Restano la revisione scientifica dei vecchi commenti e le decisioni metodologiche aperte.

## 90. Revisione dei vecchi commenti prima dell’applicazione — 21 novembre 2026

**Revisione editoriale successiva richiesta da Marco.** I commenti devono evitare riferimenti a campagne/run specifiche e relativi numeri, date ed esiti, per limitarne l’obsolescenza durante le molteplici esecuzioni in corso. Mantenere verifiche generali e limiti pertinenti; conservare evidenze puntuali nei resoconti, senza cancellarle o generalizzarne i risultati. Riformulati otto campi delle proposte; testi ancora da confermare e mappa invariata. Criterio valido anche per le successive revisioni, senza autorizzazione implicita a modificare i contenuti già applicati.

**Mandato.** Marco richiede la revisione dei vecchi testi con le stesse regole: chiarezza per valutatori esterni con basi ML/CV, sintesi, riquadri dedicati ai processi e collegamenti alle dipendenze fra passaggi. Tutti i nove campi, «-» dove non c’è contenuto sostanziale; prima proposta in chat, applicazione solo dopo conferma.

**Esecuzione e limiti.** Identificati sette riquadri e otto frecce conservati nella migrazione, incluso C15 parzialmente completato nella fase precedente. Preparati [135 campi proposti](../../evidence/ASSET_ESTERNI.md#asset-a75d64057ac5), con [testi precedenti e hash di partenza](../../evidence/ASSET_ESTERNI.md#asset-31d5b121d98f). Riletti codice e resoconti pertinenti: distinta la geometria stimata dalla validazione fisica, precisate superfici campionate dalle primitive e correzione esterna con rete congelata; eliminate affermazioni comparative non dimostrate. Verificati perimetro e campi; dieci file della mappa invariati per SHA-256. Nessuna approvazione dei nuovi testi, applicazione, modifica di metodo, nuova esecuzione o pubblicazione. Conseguenza: attendere revisione/conferma editoriale di Marco.

## 91. Verifica dati originali e costruzione del campione oracle arricchito — 21 novembre 2026

**Mandato.** Marco richiede inventario dei dati del training e verifica di un campione con SuperFlex/etichette/provenienza; se assente, crearlo prima dell'estensione. Nessuna nuova annotazione manuale. Non è richiesto training in questo passaggio.

**Verifica ed esecuzione.** P01_01 completo in feature/annotazioni e 446 geometrie su 247 frame già pronte; prodotti esistenti senza esempi oracle supervisionati. Implementati estrazione con tracker originale, target/input verificati mediante manifest builder originale e archivio di tutte le viste strettamente passate, senza nuova politica di fusione/selezione. Tre test locali/remoti passati. **782875 RUNNING a 1m03s**, due CPU/8 GB/25 minuti, nessuna GPU o nuova inferenza. Inventario delimitato HPC: 5650 directory, nessuna LMDB/manifest originale di training trovato, zero errori; bundle numerici P01_01 presenti e dati grezzi parziali su cinque video.

**Limiti e ripresa.** Esito e validazione indipendente ancora pendenti; non dichiarare campione pronto o training completo disponibile. Nomi oggetto secondo benchmark, non nuove identità fisiche. [Resoconto e output](../ARRICCHIMENTO_TRAINING_20261121.md); task HPC `~/cv_project/training_enrichment_20261121_v1/`, log `enrich_782875.out/.err`. Non reinviare il job, preservare metodi/filtri e mappa corrente.

**Esito successivo verificato.** 782875 COMPLETED 0:0, 3m15s; 446 esempi / 247 frame / 17 identità, input/target conformi al builder originale, 4460 artefatti verificati. Audit indipendente passato; copia acquisita con hash e confronto locale di tutte le 110590 osservazioni con le annotazioni ufficiali riuscito. 429 query con geometria precedente della candidata corretta; nessun esempio Nuova track nel campione, quindi non training completo. Originale split 56 video verificato separatamente dalla configurazione effettiva P01_01; corretta sola denominazione dei metadati nella ricevuta, originale conservata, nessun dato/target modificato. Disponibili completi feature/XYZ/annotazioni P01_01, ingressi completi degli altri 55 non verificati e RGB parziali. Zero nuove inferenze/training/etichette manuali, nessun job ancora attivo/in attesa. Successivo lavoro: acquisizione input/copertura e Nuova track, non avvio automatico del training su questo campione.

## 92. Acquisizione completa e avvio geometria P01_01 — 21 novembre 2026

**Mandato.** Marco autorizza acquisizione/verifica di RGB e maschere mancanti e successivo avvio SuperFlex per tutte le 110590 osservazioni originali. Conservare i target e registrare ogni mancante/fallimento, senza nuove etichette manuali.

**Esecuzione.** Archivio RGB ufficiale raggiungibile, 1716787200 byte; maschere VISOR già disponibili da ricollegare integralmente. Inviati 782967 acquisizione, 782968/782969 GPU afterok. Configurazione: DA/MoGE e SuperFlex robust già usati, 446 geometrie riusate, blocchi 512 con due rami al massimo e invio progressivo del successivo blocco per ramo. Nessun training o cambiamento ai criteri di memoria/ammissione. Corretto il formato del file di checksum prima dell'invio, nessun job dal primo controllo fallito; aggiunto blocco esclusivo per il riepilogo finale concorrente prima dell'avvio GPU.

**Stato e limite.** Prima osservazione 782967 RUNNING, 782968/782969 PENDING per dipendenza; ultimo download verificato a 561 MB dopo 2m17s. Acquisizione completa e primo risultato GPU ancora da osservare. [Resoconto e ripresa](../ARRICCHIMENTO_COMPLETO_P01_20261121.md); root `~/cv_project/p01_full_enrichment_20261121_v1/`, log `acquire_782967.out/.err`, `geometry_<job>.out/.err`, ricevute `submitted_jobs.json` e `submissions/`. Non reinviare job già attivi/in attesa. Gli alias temporali restano espliciti, senza attestare equivalenza del JPEG delle feature ufficiali.

**Revisione operativa successiva.** Archivio RGB scaricato per intero. 782967 CANCELLED a 10m56s per nostra ottimizzazione dell'estrazione ai JPEG necessari, senza cancellare archivio/file completati. Sostituto 782990 inviato e osservato PENDING; aggiornate dipendenze degli stessi 782968/782969, nessun duplicato GPU. Log corrente `acquire_782990.out/.err`. Runtime aggiornato con riuso dei file, controllo della dimensione per eventuale JPEG interrotto e protezione esclusiva del riepilogo concorrente. Metodo/modelli/campione non modificati; verifica input e avvio GPU ancora pendenti in questa osservazione.

**Ultimo stato acquisito.** 782990 RUNNING a 9m19s, 20805 maschere generate, nessun errore nel log osservato; 782968/782969 ancora PENDING afterok. Download completo, copertura finale ancora da verificare, nessuna inferenza GPU già attestata. Catena automatica inviata e dati/controlli/log conservati; non dichiarare arricchimento concluso.

## Verifica successiva dell'avanzamento HPC — 21 novembre 2026

Marco richiede verifica del funzionamento. Confermata acquisizione 782990 conclusa con 110580 osservazioni abbinate, dieci mancanti, zero conflitti e 9656 alias. Vecchi fallimenti Ninja distinti dai rilanci già avvenuti. Ultima interrogazione squeue senza job, ma esito attuale di successori/ripresa/audit non acquisito. Dopo lettura del nuovo vincolo AGENTS, nessun altro accesso diretto: aggiornato controllo in sola lettura, da avviare tramite batch da Marco. [Resoconto](../VERIFICA_ARRICCHIMENTO_CORRENTE_20261121.md). Nessun nuovo job o diagnosi causale non verificata; decisioni scientifiche invariate.

## Vincoli organizzativi che spiegano il perimetro

**Chiarimento durante E22 — ammissione da discutere con il compagno.** Marco richiede di rendere espliciti il funzionamento e la natura provvisoria dei controlli in E22/B16 e di registrare il confronto architetturale ancora necessario con il compagno. Rafforzato il to-do esistente, senza duplicarlo. Alternative richiamate come discusse, non adottate: fondere dopo allineamento senza ulteriori gate, rivedere criteri per simmetrie/parzialità e usare forme separate come confronto. Nessun nuovo accordo sulle soglie, cambio di codice o esperimento.

**Chiarimento esplicito durante B12 — architettura da decidere con il compagno.** Marco richiede un punto importante nei to-do e una nota proposta per la mappa: discutere come il segnale di forma entra nei calcoli e con quale forza. Discusse correzione esterna dei logits e scelta dei suoi parametri, apprendimento supervisionato di pochi parametri mantenendo le reti congelate e adattamento della rete. La raccomandazione dell'assistente sulla fusione appresa non è una decisione: Marco richiede confronto con il compagno prima della scelta. Aggiornati stato/TODO e checklist; nessun nuovo metodo adottato o job avviato, scrittura della mappa resta manuale.

**Chiarimento di Marco durante B07 — duplice uso della ricostruzione.** Marco chiede di discutere i limiti del descrittore D2 e della normalizzazione della scala e manifesta l'intento di usare la forma sia nel matching Whareformer sia come memoria 3D dell'oggetto collocata nella scena, accanto alla posizione puntuale della traccia. Riprende l'interesse storico alla memoria geometrica (voci 15/18), senza approvare implicitamente nuovo protocollo, modulo di posa o cambio della domanda principale. Distinguere descrittore invariante e geometria completa conservata con trasformazioni; perdita di scala nel descrittore non implica cancellazione della scala dagli artefatti. Scala compatibile con scena/XYZ, riferimento e posa per collocazione sono prerequisiti da discutere e verificare. Aggiornati stato/TODO e checklist; nessuna nuova esecuzione.

Promemoria prioritario richiesto da Marco il 15 novembre: discutere e testare approfonditamente l'ammissione geometrica. Riprende la decisione 56 sui filtri provvisori; motivazione emersa nella revisione E29: associazione alla traccia e accettazione dei punti sono decisioni separate. Evidenziato in TODO.md e allineato C05/stato; nessuna modifica o nuova esecuzione, rinvio operativo preservato. Marco ricorda un altro tema da approfondire: il riferimento non è identificato con certezza; il confronto/calibrazione della forma nel matching resta un punto distinto già aperto (C11), non attribuito come sua nuova scelta.

Precisazione editoriale di Marco durante la revisione della mappa del 15 novembre: i nodi descrivono il processo dello step; i collegamenti spiegano perché l'output della sorgente serve come input alla destinazione. Applicare alle proposte in chat, evitando di duplicare nelle frecce il calcolo del nodo di arrivo. E15 è l'esempio di revisione richiesto; nessun testo della mappa modificato dall'assistente. Criterio consolidato in REVISIONE_MAPPA_20261115.md, senza cambiamenti scientifici.


Due persone, circa due ore al giorno ciascuna, consegna il 23 novembre. Ruoli confermati il 7 novembre: Marco segue geometria/SuperFlex; il collega Whareformer/integrazione/valutazione. Decisioni scientifiche e report condivisi. Modelli eseguiti sull'HPC; accesso autonomo operativo. Training da zero, reasoning semantico aggiuntivo e memoria complessa restano fuori scope iniziale per concentrare il lavoro sulla domanda misurabile.

## Regola di aggiornamento

Routine permanente richiesta da Marco il 9 novembre: aggiornamento autonomo, senza promemoria dell'utente, insieme a stato, to-do e altri file di memoria interessati. Applicarla alle novità rilevanti durante il lavoro e prima di chiudere una fase; istruzioni persistenti in `../AGENTS.md`.

Aggiungere o aggiornare una voce quando viene presa una decisione rilevante o un risultato ne cambia la motivazione. Riportare solo scelta, ragione, evidenza/limite e conseguenza; collegare i resoconti tecnici senza duplicarne i dettagli. Distinguere sempre proposta, decisione approvata, esecuzione e risultato. Non ricostruire a posteriori una scelta esplorativa come se fosse stata dimostrata o pianificata fin dall'inizio.
