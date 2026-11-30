# Verifiche del consolidamento — 30 novembre 2026

- Pipeline e integrazione: **136/136**, zero errori, fallimenti o skip.
- Libreria geometrica: **11/11**, zero errori o skip.
- Quattro tabelle finali ricostruite identiche, con fonti verificate e protocolli confrontabili.
- Mappa preservata: 39 nodi, 53 collegamenti, 828 campi; controllo statico e API locale senza scritture.
- Continuità del calcolo verificata nell'AST di 17 moduli dopo aver isolato codifica/stampa;
  due differenze residue attese nei lettori MD5/md5, coperte da regressioni.

[Esiti completi](test_completi.json), [pipeline](test_pipeline.json),
[continuità del codice](calcolo_invariato.json), [ambiente e limiti](verifiche.json).
Il controllo iniziale su Windows ha trovato l'errore UTF-8: è stato corretto prima dell'ultima suite completa.
Nessuna nuova inferenza o esecuzione CI remota. [Intervento](../../docs/CONSOLIDAMENTO_FINALE_20261130.md).
