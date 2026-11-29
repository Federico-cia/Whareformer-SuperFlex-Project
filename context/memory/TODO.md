# Attività aperte per la consegna della repository

Aggiornato il 29 novembre 2026. Le correzioni software e il riordino editoriale sono conclusi.
Questa checklist contiene solo dipendenze della validazione HPC; il
[backlog precedente](../archive/memoria_pre_editoriale_20261129/TODO.txt) conserva integralmente la storia.

- [ ] **T27.a — Produzione e collaudi HPC:** acquisire gli esiti della catena da RGB e dell'equivalenza,
  controllare copertura, continuità dei blocchi, preprocessing e fallimenti. Nessun esito live implicito.
- [ ] **T27.b — Valutazione finale:** dopo T27.a, acquisire W0 / solo bias / bias + distanza e confronti
  geometrici appaiati, con test temporale, copertura e intervalli dichiarati.
- [ ] **T27.c — Figure e costi finali:** dopo T27.b, inserire in [results/](../../results/README.md) le tabelle,
  i qualitativi e le durate della stessa run, indicando l'eventuale orizzonte parziale.
- [ ] **T27.d — Ambiente e intermedi della run:** acquisire export dell'ambiente effettivo, manifest/checksum
  e collegamenti agli output della produzione valutata; verificare l'accesso ai prodotti pubblicati.

Gli script del cluster sono avviati da Marco; non sono distribuiti nel clone. Nessuna di queste righe
autorizza un nuovo job o un cambiamento della memoria, del confine di test o del criterio di selezione.
Le estensioni a nuovi video e i metodi precedenti restano contesto di ricerca, non risultati già ottenuti.
