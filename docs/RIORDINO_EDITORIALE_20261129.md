# Riordino editoriale della versione corrente

29 novembre 2026. Su richiesta di Marco sono aggiornati chiarezza, README e commenti del ramo
`pipeline-finale`, distinguendo metodo corrente e storia. La base è il commit pubblico
`812f0d1ad0e82765c14fda5ba344d50e8f1157a1`.

## Interventi conclusi

- README autonomo, con domanda di ricerca, diagramma della pipeline corrente, percorso di lettura e comandi.
- Descrizione del metodo separata dal protocollo dettagliato e dalla provenienza storica.
- Indice dei risultati che distingue baseline storica, regressioni e test software dalle metriche HPC attese.
- Tempi del prefisso riportati con input e ambito corretti; nessuna durata full-video presentata come disponibile.
- Ruolo di banco, fusione a punti, libreria geometrica e contributi SuperFlex/Whareformer esplicitato.
- Commenti allineati a target di sviluppo/test, restrizione temporale delle metriche, pareggi, bootstrap e riuso.
- Stato e checklist di consegna consolidati; vecchi documenti conservati integralmente nell'archivio.

I materiali scientifici originali ricevuti da Federico sono preservati. Il corpo originale del suo README
Whareformer è mantenuto sotto una nota di contesto; la mappa e le sue schede non sono cambiate.
Non sono cambiati algoritmi, parametri, selezione della memoria o protocollo sperimentale.

## Verifica della modifica

L'identità dell'AST eseguibile, escludendo i soli docstring, è verificata per tutti i file Python modificati.
Questa verifica distingue una modifica dei commenti da una modifica del metodo.
I test numerici precedenti restano datati e non sono rietichettati come nuovi esperimenti.
I controlli dell'intervento sono raccolti in [verifiche editoriali](../results/editoriale_20261129/README.md).

L'hash dei sorgenti cambia anche per una modifica dei docstring: la pubblicazione non sostituisce il codice
sull'HPC o i pacchetti di un job già avviato. Per interpretare i risultati conservare il commit della run,
la configurazione e le ricevute originarie. Nessun job viene inviato da questo riordino.

## Dipendenze residue

La [checklist corrente](../context/memory/TODO.md) contiene soltanto produzione/collaudi, risultati, figure/costi
e manifest/ambiente della run HPC. I limiti metodologici dichiarati non sono presentati come problemi risolti;
le estensioni storiche restano documentate senza diventare attività obbligatorie della consegna attuale.
