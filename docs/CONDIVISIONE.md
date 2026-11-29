# Contenuto distribuito e collaborazione

Il [README](../README.md) è l'ingresso del progetto. La repository contiene codice, configurazioni,
verifiche leggere e documentazione. Dataset, checkpoint, nuvole complete e credenziali restano esterni.
Acquisizione e formato degli input sono nella [guida dei dati](../pipeline/DATI_E_RIPRODUZIONE.md).

La versione corrente è sul ramo `pipeline-finale`. I contributi originali sono attribuiti e conservati;
il loro ruolo è distinto dalla pipeline attuale nell'[indice storico](STORIA_E_PROVENIENZA.md).

Prima di aggiornare il ramo, controllare modifiche e inventario, eseguire `python tools/check_repository.py`,
`node tools/check_map.cjs` e i controlli pertinenti al cambiamento. Le modifiche ai commenti non cambiano
il metodo, ma cambiano l'impronta del codice: ricevute di run e commit scientifico vanno conservati insieme.
La pubblicazione usa un push normale; non implica un merge su main o nuove conclusioni sperimentali.
