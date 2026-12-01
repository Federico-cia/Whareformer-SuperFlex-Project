# Decisioni vigenti e storia delle revisioni

## D13 — Presentazione: preservare il contributo del collega e privilegiare immagini

**Indicazione esplicita di Marco, 23 novembre.** Nel deck fornito non modificare le slide finite del collega; completare i segnaposto con stile e densità coerenti, usando immagini e brevi input per l'orale. Presentare D2 e selezionare evidenze dalla storia del progetto, senza introdurre risultati non verificati. Superata la proposta editoriale di accorpare le slide del collega; questa scelta comunicativa non risolve automaticamente tutte le opzioni scientifiche ancora aperte del matcher. Copia completata, fonti e limiti.

Consolidamento del 22 novembre 2026. Questo registro contiene le scelte, non il diario dei job. Stato di esecuzione in [STATO_LAVORO](STATO_LAVORO.md); dettagli di metodo nei documenti collegati.

## Storia completa

Le **92 voci numerate** e tutti gli aggiornamenti non numerati del registro precedente sono conservati nel registro storico integrale. Numeri e date originari restano invariati. L'indice storico permette la ricerca per titolo; nessuna scelta precedente è cancellata né trasformata retrospettivamente in risultato.

## D01 — Domanda, confronto e risorse

**Approvato, 4–7 novembre.** Valutare il contributo delle forme SuperFlex al matching Whareformer su EPIC-KITCHENS, a parità degli altri input, con baseline, controllo punti e test separato. Robust preaddestrato come punto di partenza. Motivazione: isolare il contributo della forma entro il budget. Limite: novità generale e beneficio non dimostrati. Origine: voci 1–4.

## D02 — Metodo originale, ciclo causale e primi risultati

**Approvato, 13–15 novembre.** Prima verificare il ciclo intero, poi affrontare sistematicamente le criticità; riusare i metodi dei paper applicabili, attribuendo gli adattamenti. Tutte le detection leggono la memoria precedente al frame; aggiornamenti solo dopo l'assegnazione, completamenti disponibili in futuro, conservazione dell'ultimo stato valido sui fallimenti. Prima run e campagna eseguite: integrazione verificata, nessun beneficio tracking. Conseguenza: non equiparare successo software e scientifico. Prima run, campagna, [contratto](ROADMAP_CICLO_GEOMETRICO.md).

## D03 — Due integrazioni senza nuove etichette manuali

**Richieste, 16 novembre; scelta finale aperta.** Tentare fusione esterna appresa e adattamento del matcher con geometria, usando input/target originali e memoria strettamente passata. Motivazione: confrontare due modi di impiegare il segnale; track predette non diventano GT. Fine-tuning è raccomandazione, non decisione adottata. Fattibilità, [questioni correnti](INTEGRAZIONE_DISCUSSIONE.md).

## D04 — Ruoli, ammissione appresa e revisione della memoria

**Approvato e poi rivisto, 21–22 novembre.** Marco segue punto 3/P01_01, Federico punto 2/P01_02; confronto forme e collocazione seguono. Il rinvio storico dei gate è superato: criterio appreso per conservare viste parziali valide, DA allineata alla scena, forma separata dalla collocazione e fusione anche dopo movimento come obiettivo. Abbandonata la prima vista fissa a favore di punti pesati.

Il 22 novembre autorizzato un prototipo con simulazioni e registrazione per vista, senza certificazione preventiva completa della staticità. La sua riduzione a una sola forma non realizzava il sistema multi-ipotesi originario: ripristino richiesto e autorizzato, poi precisato in D05. Export iniziale/prudente/multi-ipotesi restano confronti storici, non risultati dell'opzione A. Limite: baseline sintetica e test software non validano fusioni reali. Confronto storico, report del prototipo.

## D05 — Opzione A: stato di posizione distinto dall'ammissione

**Decisione di Marco, 22 novembre, sera.** Uno stato corrisponde a una posizione; criterio C di riproiezione sagoma/spazio libero per assegnare le viste. Una vista respinta dal verificatore rimane nello stato e non ne crea un altro; ritorno in una vecchia posizione apre un nuovo stato perché l'orientamento può cambiare. Nuvole a piena risoluzione; FPS-4096 solo all'ingresso SuperFlex. Motivazione: non scambiare parzialità o fallimento della registrazione per movimento. Limite: occlusioni e profondità condivisa non modellate; impostazioni operative non calibrate. [Metodo e scelte implementative](MEMORIA_OPZIONE_A_E_SELEZIONE_20261122.md).

## D06 — Parametri scelti sul sistema completo

**Decisione di Marco, 22 novembre, sera.** Soglia/margine del criterio C si selezionano con pipeline completa e IDF1/mPCL su P01_01, poi su entrambi i video quando P01_02 disponibile, senza ulteriori procedure approvate. Configurazione iniziale dichiarata per generare i dati del punto 2; un riaddestramento se la scelta cambia molto. Motivazione: utilità dipendente dal consumatore della memoria. Superati budget fisso 5% e utilità prequenziale come criterio finale; quest'ultima resta secondaria, fissata prima. Limiti: punto 2, copertura e costo GPU; P01_01 è sviluppo e il test indipendente resta aperto. [Procedura](MEMORIA_OPZIONE_A_E_SELEZIONE_20261122.md).

## D07 — Sorgenti, allineamento e produzione

**Decisione di Marco, 22 novembre.** DA per copertura completa, MoGE solo campione di confronto; non è superiorità generale dimostrata. P01_01 a Marco, P01_02 a Federico. Forme delle osservazioni calcolate su DA allineata con FPS-4096, come la memoria: alpha/beta cambia le proporzioni, forme su DA grezza solo confronto. Campione MoGE e test finale da definire. Ruoli, driver pronto, pilota da validare.

## D08 — Conservazione senza perdita e Drive

**Autorizzato ed eseguito sui blocchi esistenti, 22 novembre.** Rigenerazione CPU dei derivati con checksum originali; successivamente Drive con struttura video → run → tipo, copia/verifica prima del rilascio locale. Motivazione: quota HPC insufficiente alla campagna; mantenere dati e riproducibilità. Regola successiva: salvare alpha/beta e nuvole allineate prima di rilasciare mappe dense; recupero dei primi quattro blocchi ha risolto la violazione involontaria. Estensione automatica del driver ancora da fare. Compattazione, piano Drive, guida operativa.

## D09 — Mappa e pubblicazione

**Approvato/applicato, 21 novembre.** Rami paralleli, 39 nodi/49 collegamenti; nuovi e vecchi commenti confermati, applicati e pubblicati. Nodi descrivono processi, frecce dipendenze; evitare dettagli di singole run nelle schede generali. Proposte di testo nuove richiedono conferma; nessuna autorizzazione automatica per ulteriori modifiche. README unico ingresso, preservare contributi del collega/storia ed escludere dati, pesi e accessi da Git. [Mappa](../../mappa_interattiva/README.md); applicazioni/pubblicazioni nel registro storico (voci 83–92 e successivi aggiornamenti non numerati).

## D10 — Memoria concisa con archivio separato

**Richiesta e attuata, 22 novembre.** Marco chiede di snellire la memoria senza perdere informazioni o storia: stato corrente sostituito in sede, TODO di sole attività aperte, registro di scelte, dettagli nei resoconti e storia nell'archivio. Motivazione: duplicazioni e checklist obsolete ostacolavano la ripresa. Archivio leggibile e originali integri conservati con hash; nessun esperimento o cambio scientifico implicito. [Regole](MANUTENZIONE_MEMORIA.md), indice e conservazione.

## D11 — Leggibilità della mappa: «less is more»

**Indicazione di Marco, 22 novembre.** Privilegiare leggibilità e sintesi nell'aggiornamento della mappa. Preparata una proposta strutturale che riusa i 39 riquadri e porta i collegamenti a 53; dettagli del ciclo nelle schede. La prima fase era proposta non approvata; successivamente Marco conferma struttura e testi e ne richiede l'applicazione preservando i commenti non modificati. **Esecuzione:** applicati testi/layout con backup, 50 schede conservate e controlli browser/offline; adattata la scheda per finestre strette. Esito e verifiche. Nessuna nuova scelta metodologica, esecuzione HPC o pubblicazione GitHub.

## D12 — Copia separata per un aggiornamento pulito della repository

**Richiesta di Marco, 22 novembre.** Preparare sul PC una selezione sensata per il prossimo push. Creata una copia sul main baa2470 verificato, preservando contributi del collega e storia, con codice corrente, mappa, memoria concisa ed evidenze leggere; esclusi dati completi, pesi, accessi, backup e duplicati operativi. Controlli e perimetro nella preparazione. Dopo la preparazione Marco autorizza commit e push, previa verifica di nuovi aggiornamenti di Federico; main risulta ancora baa2470 al controllo. La selezione non equivale a nuova validazione scientifica.

**Esito D12 verificato.** Main ancora baa2470 prima del push; commit [f239ecd](https://github.com/Federico-cia/Whareformer-SuperFlex-Project/commit/f239ecdb1bc33404cd74baa91e24ec5cf1a950bc) pubblicato senza force e verificato identico su GitHub, con baa2470 come padre. Preservati i contributi di Federico e la storia; copia di pubblicazione pulita. 156 test passati/due saltati; controlli strutturali e mappa passati. Nessuna nuova inferenza o conclusione scientifica.

## D14 — Priorità all'ammissione e riuso della strategia appearance

**Indicazioni di Marco, 23 novembre.** Priorità alla discussione del criterio di ammissione; prestazioni per ultime nella discussione. È sufficiente un beneficio anche piccolo e circoscritto nell'associazione oggetto–traccia: la generalizzazione ampia non va aggiunta automaticamente all'obiettivo. Marco richiede di copiare la strategia originale appearance per il rischio di contaminazione; la verifica del codice locale mostra DenStream con gruppi confermati/deboli, decadimento/pruning, ma esposizione anche dei gruppi deboli e nessun controllo indipendente dell'identità dopo l'associazione. Riutilizzare quanto applicabile senza attribuirgli garanzie assenti; descrittori e fusione di punti restano operazioni diverse. Evidenze, ammissione corrente e limite delle rotazioni. Nessun algoritmo, split o soglia cambiato; il test indipendente non è stato revocato. La rotazione sul posto arricchisce la forma se compensata nel riferimento oggetto: nel codice attuale la posa viene riusata entro lo stato, limite da discutere prima di modificare l'opzione A.

## D15 — Equivalenza demo/worker prima di cambiare SuperFlex

**Richiesta di Marco, 23 novembre.** Preparare la prova GPU della demo originale e del worker sugli stessi identici punti prima di modificare la pipeline. Predisposti quattro ingressi congelati, tre ripetizioni per percorso e confronto per stadio; input esatti, tolleranze numeriche prefissate e verdetto inconclusivo se le ripetizioni non sono stabili. Nessun training o cambio di metodo; preparazione verificata localmente, invio HPC riservato a Marco e non ancora eseguito. Un eventuale esito positivo riguarderà l'equivalenza numerica sui casi scelti, non la fedeltà delle forme. Pacchetto, criteri e uso.

## D16 — Memoria di forma a punti: direzione prioritaria

**Indicazioni di Marco, 23 novembre; approvata come direzione prioritaria, non implementata (implementazione rinviata).** Marco ritiene l'architettura a stati di posizione dell'opzione A troppo complessa e con diversi punti di rottura, inclusi errori irreversibili. Direzione scelta: memoria di forma a punti nel riferimento dell'oggetto, ogni vista allineata alla memoria con registrazione rigida robusta, ogni punto gestito come micro-gruppo DenStream con i parametri temporali dell'appearance, accoppiamento uno a uno per vista, raggio r = 3 × spaziatura mediana della prima vista, gate m = 1 dopo 10 frame osservati; niente stati, chiusure né verificatore appreso. Coerente con D14 (riuso della strategia appearance). Limiti: allineamento di viste parziali e simmetrie, dipendenza da pose/scala per l'inizializzazione, nessun risultato. Nessuna modifica al codice: l'opzione A resta il codice corrente. Specifica in [T20](TODO.md), dettagli e misure nel resoconto.

## D17 — Memoria a punti scritta da capo

**Indicazione di Marco, 25 novembre.** Il codice esistente (opzione A, `WeightedVoxels`, `register_rigid` e moduli collegati) non è vincolante; è vincolante solo l'architettura di D16/T20. Il meccanismo di fusione va generato da zero, riusando eventualmente idee ma non interfacce o soglie del codice precedente. Motivazione: l'analisi del 25 novembre mostra che `register_rigid` assume coperture simili (punteggio e gate bidirezionali, traslazione iniziale ai baricentri, inizializzazioni PCA, trimming a frazione fissa), incompatibili con la registrazione vista parziale → memoria. Proposte di registrazione (posa di scena come percorso principale, punteggio unidirezionale, trimming per distanza, ambiguità misurata nello spazio dei punti) **non ancora approvate**. Nessun codice scritto con questa voce; l'opzione A resta nel repository come storia.

**Precisazioni di Marco, 25 novembre (stessa giornata).** (a) Entro ogni secondo si usa il primo frame valido della track. (b) Origine del riferimento oggetto nel baricentro della prima vista valida, assi della scena. (c) Nessun rifiuto dell'allineamento: ogni vista valida viene fusa con la posa di minimo trovata; la protezione dagli allineamenti errati è affidata al ciclo DenStream (punti deboli non rinforzati eliminati). Limite residuo dichiarato: prima che esistano punti confermati, i punti di viste mal allineate o di associazioni errate entrano nell'uscita. (d) Marco preferisce la ricerca globale fin dall'inizio; il ruolo della posa di scena (percorso principale, candidato fra le inizializzazioni o nessuno) è ancora in discussione. (e) SuperFlex è in valutazione per l'uscita dalla pipeline di tracking (resterebbe come ricostruzione 3D da collocare nella scena): non va usato come vincolo nelle scelte d'architettura della memoria. Ancora aperti: sottocampionamento, regola di eliminazione dei punti confermati (vedi T20).

**Seconde precisazioni di Marco, 25 novembre.** Superano (a) e la regola di una vista al secondo di D16/T20: la memoria si aggiorna a ogni frame associato, come l'appearance (copia letterale scelta dopo aver visto che con un aggiornamento al secondo i confermati verrebbero eliminati al primo pruning). Approvati: posa della camera come percorso principale e ricerca globale di riserva; allineamento su tutti i punti attivi; nessun rifiuto, rischio dei punti mal allineati accettato; minimo di 64 celle per vista; griglia r/2. **Ufficiale:** SuperFlex non è più usato nella memoria geometrica; l'uscita è una nuvola di punti. Soglia di passaggio alla ricerca globale fissata poi da Marco: τ = 0.5 sulla frazione dei punti della vista entro r dalla memoria, scelta di sviluppo non tarata (taratura proposta non adottata). Aperta: interfaccia d'uscita. Specifica e motivazioni.

**Decisione di Marco, 26 novembre.** I ribaltamenti scelti dalla ricerca globale per oggetti simmetrici (es. tagliere, rotazione ≈ 175° con f ≈ 0.98) sono accettati: conta che la forma in memoria sia corretta, non che la rotazione stimata corrisponda all'orientamento reale. Limite dichiarato: la trasformazione oggetto → scena non è affidabile come orientamento (punto 4). Nella stessa data Marco accetta per ora anche i salti di scala/profondità fra frame dovuti ad alpha/beta per frame ([C14](REGISTRO_CRITICITA_PIPELINE.md)): nessuna modifica al codice, problema dichiarato come potenziale punto di rottura da indagare.

## D18 — Integrazione della memoria a punti nel matcher: segnale D2 e prima esecuzione diagnostica

**Decisione di Marco, 26 novembre.** Segnale geometrico B: distanza D2 fra la nuvola della detection e la nuvola d'uscita della memoria a punti della track, con le stesse funzioni del D2 esistente (`observed_query_feature`: FPS 1024, normalizzazione RMS, D2 su 16 384 coppie; distanza = media delle differenze assolute dei D2 ordinati) e la correzione dei logit esistente (logit − w·(d − d₀), colonna Nuova track invariata). Nessuna correzione se la track ha m = 0 o la detection non ha nuvola. Scartato il segnale A (sovrapposizione alla posa nota), che duplicava la posizione già usata da Whareformer. Prima esecuzione in modalità diagnostica (w = 0: associazioni identiche a W0) per produrre i dati d'addestramento della fusione senza circolarità, verificare che l'aggancio non alteri W0 e misurare il costo. Limite: il D2 confronta una vista parziale con una memoria più completa; lo scarto va assorbito da w e d₀ appresi. Da confermare con Federico il formato del suo modello.

## D19 — Ramo di ricostruzione 3D con evidenza di visibilità; memoria di descrittori D2 in valutazione per il matcher

**Indicazioni di Marco, 26 novembre.** Dopo il replay completo (job 793962: la memoria a punti accumula le pose diverse degli oggetti mossi; DenStream dimentica solo per assenza di rinforzi), Marco: (a) giudica favorevolmente, **senza decisione formale**, una memoria di descrittori D2 per vista gestita come l'appearance (`FeatureDenStream` invariato, gruppo più vicino nel confronto) per il matcher; l'analisi del 26 novembre (potere discriminante) raccomanda di aggiungere la scala assoluta; (b) vuole proseguire la ricostruzione 3D e approva un nuovo ramo con contatori per punto «visto»/«atteso»: un punto è affidabile se aggiornato in almeno il 50% dei frame in cui avrebbe dovuto essere visibile (minimo 10), con visibilità da profondità densa del frame (α·d+β) e tolleranza max(2r, 5% della profondità). Implementate due varianti da confrontare (`depth`: evidenza negativa solo davanti alla superficie osservata; `mask`: anche fuori dalla sagoma propria, escludendo le maschere degli altri oggetti annotati) perché nessuna copre entrambi i casi critici: oggetti piatti appoggiati (solo `mask`) e oggetti tenuti in mano, con mani non annotate (rischio per `mask`). Test leggero richiesto sulla padella. DenStream e pruning invariati; la nuova regola filtra la ricostruzione e il riferimento d'allineamento. [Codice e test](../../integration_prototype/visibility_memory.py).

## D20 — Obiettivo riformulato e varianti della memoria da confrontare (27 novembre 2026)

**Decisione di Marco, 27 novembre.** Dopo l'analisi dell'export 794374 (C15): non si modifica il punto d'ingresso della geometria in Whareformer (mancano dati e tempo per addestramento/test); **obiettivo del progetto riformulato**: dimostrare che la memoria geometrica è un'implementazione valida per Whareformer, misurandone il potere discriminante detection→track (oggi: track giusta al 1° posto 3351/7176 = 46,7% contro 15,0% per caso, entro le prime 3 87,4%), indicando dove migliorare e lasciando la geometria come ingresso del matcher a lavori futuri. **Varianti approvate per il confronto** (non ancora adottate): τ = 0,95 (proposta di Marco; atteso inefficace sul tagliere, f ≈ 1); conferma dei punti solo dopo 3 s; 3 s + tetto al peso 30 con λ = 1e-2/s (corretto prima dell'invio: con λ = 1e-3 il tetto non avrebbe effetto entro il video); 3 s + λ = 3e-2/s; **decadimento contato in frame dell'oggetto** (proposta di Marco: il peso si dimezza dopo y frame in cui l'oggetto è associato senza conferma; y = 60, 180, 360; conferma dopo 180 frame dell'oggetto); uscita top50; ultima vista e banco di viste senza fusione. Metrica principale fissata prima del job: quota di detection con la track giusta più vicina, sulle coppie comuni a tutte le varianti; anche per oggetto e per tempo dall'ultima associazione. Incertezza per bootstrap sui 97 tratti continui con geometria; differenze dentro l'intervallo non sono considerate. Copertura: 8106 osservazioni (7%), 24 oggetti, ~2,5 min di video; replay esteso ai blocchi nuovi dopo l'allineamento delle loro nuvole (T24). Selezione su P01_01 = sviluppo, non test. Switch aggiunti a `point_memory.py` con default invariati (6 nuovi test); job in strumenti_hpc/varianti_memoria.

**D20, aggiornamento del 27 novembre sera (Marco).** Esiti sul 7% (resoconto): le varianti senza fusione battono le memorie fuse, ma il criterio fissato è dominato dalle detection con la track vista meno di 2 s prima. **Nuovo criterio principale per il job esteso**, fissato prima dei suoi dati: track giusta al 1° posto nella ri-identificazione (track giusta assente da più di 2 s); classifica complessiva secondaria. Candidati ridotti: memoria attuale, τ = 0,95, orologio dell'oggetto y = 60 e y = 180, **τ = 0,95 + y = 60** (proposta di Marco), ultima vista, banco di viste, banco + vista più recente; tutti anche con la scala. Esclusi: conferma 3 s, tetto, λ = 3e-2, y = 360, top50 (nessun guadagno).

## D21 — Pipeline unica con sezioni a interruttore (28 novembre 2026)

**Indicazioni di Marco, 28 novembre.** Una sola pipeline (`pipeline/`, comando `python -m pipeline --config ...`), eseguibile anche a pezzi: sezioni `ingressi`, `profondita`, `scala`, `tracking`, `correzione`, `valutazione`, `tavole`, ognuna con on/off in configurazione e da riga di comando. **La correzione di Federico resta** (calibrazione b/w sui logit, commit `baa2470`), come sezione propria accesa di default appena disponibile, anche se il guadagno atteso è piccolo (T26). La variante di memoria è una voce di configurazione (`memoria.variante`, `memoria.uscita`), da fissare con il job 796397. SuperFlex e MoGE fuori dalla pipeline (esperimenti documentati). Regole: prodotti con hash e configurazione registrati per sezione; una sezione spenta può servire solo se i suoi prodotti sono intatti e fatti con la configurazione attuale; nessuna cancellazione (cartelle precedenti rinominate). Fase 1 implementata e verificata: identica byte per byte a `run_point_memory_tracking.py` (P01_01 fino al frame 3600, senza frigo) e valutazione identica all'analisi del 795639 sull'export 794374; collaudo HPC contro 794374 pronto (`strumenti_hpc/pipeline_collaudo/`). [Guida](../../pipeline/README.md).

## D22 — Divisione addestramento/test su P01_01 (28 novembre 2026)

**Proposta di Marco, 28 novembre, fissata prima di vedere i dati di test.** Blocchi di produzione 0–118 (già prodotti): sviluppo e addestramento (scelta della memoria sui blocchi 0–55, stima di b e w della correzione di Federico); blocchi 119–215: **test**, non usati per nessuna scelta. Limite da dichiarare: divisione temporale dello stesso video (stessa cucina e oggetti), non generalizzazione a video nuovi. La catena di produzione **non** viene fermata né modificata: la configurazione di P01_01 usa `pixel_policy: common` (nuvole DA sui soli pixel validi anche per MoGE), quindi togliere MoGE cambierebbe il preprocessing dei blocchi di test (verificato da Marco sull'HPC, [C16](REGISTRO_CRITICITA_PIPELINE.md)).

**D20, aggiornamento del 28 novembre.** Rianalisi 796939 (resoconto): la definizione di ri-identificazione di D20 (track abbinata assente da > 2 s) era sbagliata, perché il 90% di quei casi sono doppioni di track con l'oggetto visibile. Corretta in «oggetto (stesso nome) non osservato da > 2 s», dichiarando che la correzione è successiva ai dati. Con la definizione corretta (89 casi) il **banco di viste** vince nettamente (38,2% contro 23,6% dell'ultima vista e 11,2% della memoria fusa; caso 6,6%) ed è anche il vincitore del criterio originale. **Proposta: banco di viste come memoria definitiva** (`memoria.uscita: banco_viste`), in attesa di conferma di Marco; la memoria fusa resta per le tavole e come confronto.

## D23 — Memoria definitiva: banco di viste semplice (28 novembre 2026)

**Decisione di Marco, 28 novembre, definitiva.** La memoria del progetto è il **banco di viste** (descrittore D2 di ogni vista chiave della track, al massimo una ogni 0,5 s; distanza = minima sul banco), **senza oblio**: scartata la proposta di gestirlo con `FeatureDenStream` come l'appearance. La memoria a punti resta come filtro degli aggiornamenti, gate e ricostruzione per le tavole. Tutte le versioni precedenti sono conservate e documentate in [STORIA_MEMORIA_GEOMETRICA.md](STORIA_MEMORIA_GEOMETRICA.md).

**D21, aggiornamento del 28 novembre sera (Marco).** Pipeline **modulare**: eseguibile per intero dai dati EPIC (frame RGB, annotazioni/maschere, EPIC-Fields, feature di Whareformer) e per singole sezioni, con i **risultati intermedi di ogni sezione pubblicati** (P01_01) perché chi valuta possa partire da qualunque punto. Sezioni: ingressi, profondita, scala, nuvole, whareformer, memoria, tracking (ciclo unico, spenta di default), correzione, valutazione, figure, tavole. Nuvole DA **complete** (pixel_policy source) per il poster; la configurazione `common` resta documentata (C16). Run finale: opzione (a), domani sera sui blocchi di test disponibili, completa dopo la fine della catena. Profondità e scala scritte ma collaudate solo con un job GPU successivo.

## D24 — Correzione di Federico nella pipeline ed etichette di addestramento (28 novembre 2026)

**Decisione di Marco, 28 novembre, prima di vedere i dati.** La calibrazione b/w di Federico (z' = z + m·(b − w·d)) entra nella pipeline come sezione `correzione` con lo stimatore che lui ha inviato (`contributi/federico_calibrazione_bw_20261128/reconstructed_fit_bw.py`, ricostruito da lui e non originale: verificato, ridà b, w e cross-entropy delle sue 66 righe). Esempi dall'export della memoria definitiva: una detection con almeno una distanza valida; logit originali del matcher; risposta giusta = track abbinata al nome (IDF1 su W0) se candidata, altrimenti «Nuova track». Addestramento sui frame prima del blocco di produzione 119, valutazione sul test (D22); effetto su IDF1/mPCL con la sezione `tracking` in modalità attiva (accettazione leggera delle viste, stesse decisioni). Mancano dal materiale di Federico il codice originale di costruzione delle righe e le versioni dell'ambiente: da dichiarare.

## D25 — Correzione del protocollo e dell'integrità dopo la revisione (28 novembre 2026)

**Autorizzazione esplicita di Marco, 28 novembre:** correggere i rilievi, prima sviluppo/test e metriche, verificare prima di aggiornare il pacchetto; nessun push. D24 rivista: i target del fit derivano dal matching W0 sul solo sviluppo; il matching test è separato e serve solo a valutare. IDF1 test sulle sole osservazioni test; mPCL con anchor e target nel test, conservando la storia pre-test e le convenzioni originali, come restrizione temporale dichiarata. Pareggi con credito frazionario; IC non stimato con meno di due tratti eleggibili. Termine b−w*d definito anche con w=0; disponibile l'ablation causale solo bias. Ricevute schema 2 con verifica transitiva di codice, ambiente, prodotti e input; precedenti conservate ma da rigenerare. Nessuna revisione della memoria D23 o pretesa di efficacia finale: collaudi HPC, ambiente e risultati del test restano da acquisire. [Interventi, prove e limiti](../../docs/REVISIONE_CORREZIONI_20261128.md).


## D26 — Percorso di lettura scientifico e separazione della storia (29 novembre 2026)

**Richiesta di Marco:** sistemare chiarezza, README e commenti e aggiornare pipeline-finale; lasciare aperte solo le dipendenze HPC della consegna. README, metodo, protocollo e risultati costituiscono il percorso principale. Cronologia, contributi originali e checklist precedenti sono preservati e qualificati come storia; le estensioni non sono dichiarate eseguite o annullate. L'intervento non modifica il metodo o il codice eseguibile. Le dipendenze residue della consegna sono nel TODO; i limiti metodologici restano espliciti. [Intervento e verifiche](../../docs/RIORDINO_EDITORIALE_20261129.md).

## D28 — README e mappa per il poster (30 novembre 2026)

**Approvati da Marco:** README inglese illustrato e seconda versione della mappa, con flusso
discendente, Whareformer statico e secondario, aggiunte interattive e storia delle dieci memorie.
Richiesta l'integrazione in `pipeline-finale` preservando il consolidamento parallelo, senza push.
La mappa corrente vive in `mappa_poster/`, riusa le figure del README e collega l'opzione A
conservata integralmente in `mappa_interattiva/`. Nessuna revisione scientifica o selezione sul test.
[Ambito e verifiche](../../docs/MAP_INTEGRATION_20261130.md),
[README integrato](../../docs/README_INTEGRATION_20261130.md). Successiva richiesta esplicita di
Marco: eseguire il push. Pubblicazione verificata su `pipeline-finale` in `e10dd78`, senza modificare
main; il precedente divieto di push è superato. Il 1 dicembre Federico attiva Pages e autorizza `pipeline-finale` nell’ambiente: deployment riuscito al tentativo 3, sito pubblico verificato e due QR definitivi disponibili. [Evidenza](../evidence/pages_20261201/verification.json). Test mobile con touch simulato, non prova fisica; nessuna variazione scientifica.

## D30 — Consolidamento finale di codice e struttura (30 novembre 2026)

**Richiesta di Marco:** preparare la repository definitiva dopo i risultati finali, lasciando il README
principale all'altra chat. **Scelte operative attuate:** test separati, moduli scientifici mantenuti
stabili, risultati e ambiente organizzati con provenienza, configurazioni sul prefisso realmente
valutato e tabelle rigenerabili; riportata la correzione MD5/md5 della run e corretta la portabilità
UTF-8. Motivo: leggibilità e riproducibilità secondo i criteri del corso, preservando la continuità
con le run. D22–D25 e la scelta del banco restano invariati; nessuna selezione dopo il test,
nuova inferenza, conclusione di generalizzazione o merge su main implicito.
[Interventi, prove e limiti](../../docs/CONSOLIDAMENTO_FINALE_20261130.md).
