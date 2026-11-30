# Metodo e contributo

## Domanda

La memoria della forma osservata contiene evidenza utile per riconoscere la track di un oggetto dopo
un'assenza? E quale effetto ha una correzione geometrica calibrata sulle associazioni di Whareformer?
Si distinguono **potere discriminante della geometria** ed **effetto sul tracking causale**.

## Componenti riusate e contributo del gruppo

Whareformer fornisce tracker, matcher preaddestrato, feature ufficiali e convenzioni del valutatore.
Depth Anything fornisce profondità monoculare; EPIC-Fields fornisce il riferimento della scena.
Il gruppo realizza preparazione e allineamento delle nuvole, memoria causale, descrittori e integrazione
esterna dei punteggi, protocollo e analisi. Lo stimatore b,w riusato è il contributo ricostruito e dichiarato
di Federico: [provenienza](../contributi/federico_calibrazione_bw_20261128/LEGGIMI.md).
Non si addestrano nuovamente le reti e non si rivendica una nuova architettura neurale.

## Input e geometria

Gli input sono frame RGB, maschere VISOR e relativo mapping temporale, pose/intrinseci e ricostruzione
EPIC-Fields, feature e checkpoint ufficiali di Whareformer. Rilevamento e segmentazione non sono il contributo
valutato: si utilizzano osservazioni e maschere fornite dal benchmark.

La profondità DA viene allineata alla profondità della scena con una trasformazione affine per frame,
`depth_scena ≈ alpha * depth_DA + beta`, stimata sullo sfondo disponibile. Le maschere selezionano i pixel
validi dell'oggetto, retroproiettati nel riferimento della scena. Le unità EPIC-Fields non sono certificate
in metri. La pipeline corrente usa tutti i pixel validi DA (`source`); i dati storici `common` usavano
soltanto i pixel validi anche per MoGE. Confronti tra varianti devono usare lo stesso preprocessing.

## Banco di viste

Per ogni vista ammessa, il descrittore D2 usa un campione deterministico FPS di 1024 punti, centrato e
normalizzato per raggio RMS, e 16384 distanze fra coppie di punti. Il vettore delle distanze ordinate
rappresenta la forma parziale. La distanza fra due descrittori è la media delle differenze assolute.
La normalizzazione elimina la scala assoluta; le distanze fra punti non dipendono dalla rotazione rigida.
Viste parziali e forme simili possono comunque produrre confronti ambigui.

Ogni track conserva un banco senza oblio: al massimo una nuova vista ogni 0,5 s.
La distanza di una detection dalla track è la minima distanza dai descrittori del banco.
I controlli leggeri verificano la validità della nuvola e il supporto geometrico; la pubblicazione del banco
richiede il gate di aggiornamenti validi configurato. Non è una certificazione indipendente dell'identità.

La memoria a punti con fusione rimane un supporto per confronti e ricostruzioni qualitative.
La sua nuvola fusa non è il descrittore della memoria definitiva.

## Calibrazione e ciclo causale

La correzione esterna dei logit è `z' = z + m * (b - w*d)`, dove `d` è la distanza geometrica e `m` indica
una coppia con distanza valida. Nuova track e coppie prive di geometria non ricevono il termine diretto.
`w=0` è ammesso. Le reti restano congelate; si stimano soltanto i coefficienti della calibrazione.

Tutte le detection del frame leggono la memoria precedente. Le viste correnti entrano nel banco dopo
l'assegnazione e sono disponibili dal frame successivo. In modalità diagnostica il peso è zero e si
conservano le associazioni W0. In modalità attiva le nuove associazioni modificano gli aggiornamenti futuri:
la valutazione dell'effetto richiede il tracking completo, non il solo argmax offline.

## Sviluppo, test e confronti

La selezione della memoria e il fit della calibrazione appartengono allo sviluppo. Su P01_01 il test inizia
al primo frame del blocco di produzione 119; il confine viene ricavato dai metadati prima del calcolo.
Il matching nome→track che costruisce i target del fit utilizza solo lo sviluppo; il matching del test
serve esclusivamente alla sua valutazione retrospettiva.

Confronti eseguiti sullo stesso tratto fino al blocco 192: W0, calibrazione solo bias, bias + distanza geometrica;
per il descrittore, banco di viste e alternative dichiarate. IDF1 e mPCL misurano le associazioni;
il ranking geometrico misura quanto spesso il target è il più vicino fra le candidate eleggibili.
Copertura, esclusioni, credito frazionario per pareggi e incertezza sono parte dell'interpretazione.
[Definizioni esatte delle metriche](../pipeline/PROTOCOLLO_VALUTAZIONE.md).

## Limiti delle conclusioni

Il target usa la convenzione per nomi del benchmark, non annotazioni nuove di identità fisica persistente.
P01_01 è training della rete preaddestrata: il segmento riservato valuta le scelte del gruppo nello stesso
video. Registrazione, profondità stimata, parzialità e associazioni errate possono contaminare la memoria.
Il minimo sul banco dipende anche dal numero di viste disponibili.
I test software non dimostrano beneficio di tracking; il [test finale](../results/final/RESULTS.md) mostra un vantaggio nel ranking dei ritorni e un peggioramento del tracking con b/w.
[Quali evidenze sono già disponibili](../results/README.md).
