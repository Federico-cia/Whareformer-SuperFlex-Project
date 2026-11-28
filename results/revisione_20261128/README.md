# Verifiche locali della revisione

Test e regressioni software, non risultati finali di efficacia sul test D22.

- [26 test pipeline](test_pipeline.json), nessun errore o skip.
- [106 test integrazione](test_integrazione.json), nessun errore o skip.
- [Metriche full-video riprodotte sulle predizioni W0 registrate](regressione_metriche_w0.json).
- [Metodo, interventi e limiti](../../docs/REVISIONE_CORREZIONI_20261128.md).

[Regressione del prefisso reale](regressione_prefisso_reale.json): 964 frame, 1518 detection; export modulare/live identici byte per byte, assegnazioni identiche a W0. Geometria fridge esclusa, tutte le detection conservate.

[132 test sulla candidata selezionata](verifica_candidata.json): tutti passati, nessuno skip.
