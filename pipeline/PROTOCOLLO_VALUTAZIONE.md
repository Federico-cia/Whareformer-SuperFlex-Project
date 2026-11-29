# Protocollo di sviluppo e test

Protocollo della memoria a banco di viste e della calibrazione esterna di Whareformer.
Le definizioni sotto sono quelle del codice corrente; il [metodo](../docs/METODO.md) ne descrive la motivazione.
Le versioni precedenti sono distinte nella [storia](../docs/STORIA_E_PROVENIENZA.md).

## Confine e calibrazione

Su P01_01, sviluppo = frame precedenti al primo frame del blocco 119; test = frame da quel confine in poi.
`valutazione.blocco_inizio_test: 119` ricava il numero dai metadati del blocco prima del calcolo; il valore risolto
viene salvato nella configurazione effettiva. Non si usa la copertura disponibile per spostare il confine. Se un
frame attraversa due blocchi, tutte le sue detection appartengono alla stessa parte, mediante il confronto sul frame.
Il blocco 119 deve essere disponibile; altrimenti fornire `valutazione.frame_inizio_test` da un manifest verificato.

Il matching IDF1 nome→track dei **target del fit** usa solo W0 precedente al confine. Se si imposta una fine di
addestramento precedente al test, l'intervallo intermedio non entra né nel fit né nel test della calibrazione.
Gli esempi test usano un matching separato, costruito solo sul test, per misurare CE/accuratezza oracle: non entra
nello stimatore. Nessuna etichetta test entra nel tracker. Le etichette restano proxy per nomi del benchmark;
non diventano annotazioni indipendenti di identità fisica.

La geometria corregge le coppie valide con `b - w*d`, lasciando invariata Nuova track e le coppie senza distanza.
`w=0` è un risultato valido. `tracking.calibrazione: solo_b` applica il bias stimato dal fit solo bias: permette
il confronto causale W0 / solo bias / bias + distanza, a parità di dati e memoria.

## Metriche di tracking

`metriche_ufficiali` mantiene IDF1 e mPCL sull'intero tratto con le funzioni originali, verificate per hash.
`metriche_test` è una **restrizione temporale dichiarata** del valutatore, non il benchmark full-video:

- IDF1 considera soltanto le osservazioni del test, senza azzerare o rinumerare le track prodotte dal tracker;
- mPCL sceglie i key frame soltanto nel test e conta i confronti solo quando **sia il key frame sia il target
  temporale** sono nel test. Conserva tutte le storie precedenti, i lifespan e la convenzione originale di ultima
  posizione nota. Le funzioni originali ricevono il tempo traslato del confine, con storie pre-test negative;
- restano i 145 intervalli originali (0–720 s). Quelli senza confronti hanno contributo zero; la media sui soli
  intervalli supportati è una diagnostica distinta. Per un test breve vanno mostrati anche i confronti supportati;
- il tracker percorre il video causalmente e conserva lo stato dello sviluppo. Non si rilancia il test da memoria
  vuota. P01_01 era già training della rete preaddestrata: questo è un test temporale delle nostre scelte.

Una metrica non calcolabile provoca un arresto, non una ricevuta di valutazione riuscita.

## Evidenza geometrica e incertezza

La track target deriva dal matching retrospettivo W0, dichiarato diagnostico. Un esempio è eleggibile solo se ha
almeno due candidate con distanza e il target è fra esse; la copertura riporta anche gli esclusi.
La ri-identificazione richiede che il nome dell'oggetto non sia osservato da più di 2 s su nessuna track.

Top1/top3 danno credito frazionario ai pareggi esatti, equivalente a un ordinamento casuale uniforme fra i pari.
Il bootstrap ricampiona i tratti continui con geometria, limitandosi ai tratti con almeno un esempio eleggibile
per quella misura. Con meno di due tratti l'IC è `null`, non un intervallo artificiale. Anche con più tratti
l'inferenza resta interna al video; assenza di varietà fra tratti non dimostra assenza di incertezza generale.

Le figure di confronto richiedono la stessa parte e la stessa impronta di detection/candidate/target; non
mescolano automaticamente test e video intero. Per coorti diverse serve prima una rivalutazione appaiata.

## Integrità e limiti operativi

Le ricevute `FATTO.json` schema 2 verificano codice transitivo, ambiente, configurazione, prodotti, dipendenze
ricorsive e firme degli input esterni, anche nel riuso da un'altra run. Le vecchie ricevute vanno rigenerate con
`--rifai`, preservando i risultati precedenti. Per i blocchi remoti si registrano dimensione/MD5 del TAR e si
controlla lo stream letto; localmente SHA-256 dei contenuti, inclusi NPZ. MD5 è un controllo di integrità dei
trasferimenti di questi dati, non una firma di autenticità contro sostituzioni intenzionali.

`--controlla` pianifica una run nuova senza scrivere cartelle né pretendere prodotti ancora da generare.
Gli esiti GPU, la run finale sul confine sviluppo/test e le versioni effettive HPC vanno ancora acquisiti: i test locali
non li sostituiscono e non autorizzano un'affermazione di miglioramento.
