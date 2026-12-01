# Stato corrente della consegna

Aggiornato il **30 novembre 2026**. Metodo in [METODO](../../docs/METODO.md), struttura in
[ARCHITETTURA](../../docs/ARCHITETTURA.md), evidenze in [risultati finali](../../results/final/RESULTS.md).

## Metodo e risultati acquisiti

Banco D2 di viste senza oblio, accettazione leggera; calibrazione esterna b/w con reti congelate.
Sviluppo 0–118, test temporale 119–192 di P01_01: 99 ritorni eleggibili in 31 tratti.
Banco top-1 46,5%, ultima vista 21,2%. Tracking test IDF1/mPCL: W0 73,12/56,47%;
solo bias 71,07/57,67%; b/w 68,68/55,84%. La calibrazione completa peggiora W0.
Nessuna nuova selezione dopo il test; il confronto solo bias ristimato non isola w a b fisso.

## Disponibile nella versione locale

Run 798681 e completamento 799615 acquisiti: frame finale 87.915, copertura nuvole 96,56%
del prefisso. JSON, figure, ambiente, provenienza e tabelle rigenerabili pubblicabili in `results/final/`.
24/24 prodotti locali verificati; undici JSONL restano esterni. Codice e test riordinati,
correzione MD5/md5 riportata e portabilità UTF-8 corretta. [Interventi e verifiche](../../docs/CONSOLIDAMENTO_FINALE_20261130.md).

Il consolidamento di codice, README inglese illustrato e mappa corrente è integrato localmente
su `pipeline-finale`. [Mappa per il poster](../../mappa_poster/README.md): Whareformer statico,
aggiunte del progetto interattive, storia delle dieci memorie e risultati distinti dal tracking.
Mappa storica, commenti e contributi originali preservati; main non modificato.
[Integrazione della mappa](../../docs/MAP_INTEGRATION_20261130.md),
[integrazione del README](../../docs/README_INTEGRATION_20261130.md), [riproduzione](../../docs/RIPRODUZIONE.md).

## Dipendenze residue

Accesso agli intermedi completi e licenze/manifest, reinstallazione su macchina nuova,
collaudi HPC a monte/equivalenza, blocchi 193–215 se si vuole estendere il perimetro.
Marco ha successivamente autorizzato il push: README e mappa pubblicati e verificati su
`pipeline-finale` al commit `e10dd78`. Main non modificato da questa pubblicazione.
[Mappa pubblica](https://federico-cia.github.io/Whareformer-SuperFlex-Project/) attivata e verificata il 1 dicembre: HTTPS anonimo, desktop e touch simulato a tre larghezze. [QR definitivi](../../assets/qr/README.md) della mappa e repo riletti con decoder indipendente. Nessuna prova fisica su telefono; [evidenza](../evidence/pages_20261201/verification.json). Incarichi residui nel [TODO](TODO.md).
Non sono nuove inferenze né un monitoraggio live dei job.

P01_01 appartiene al training Whareformer: il test è temporale nello stesso video.
Il ranking è condizionato alla presenza del target e usa matching W0 retrospettivo diagnostico.
Risultati e test software non dimostrano generalizzazione indipendente o accuratezza della ricostruzione 3D.
La [storia precedente](../archive/memoria_pre_editoriale_20261129/README.md) conserva il backlog di ricerca.
