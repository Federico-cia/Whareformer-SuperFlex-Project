# Codice corrente e strumenti di confronto

L'ingresso supportato per la versione corrente è `python -m pipeline`.
La [struttura dei moduli e dei test](ARCHITETTURA.md) definisce i confini del codice.
Il [metodo](METODO.md) spiega il contributo; la [guida tecnica](../pipeline/README.md) elenca gli stadi.

| Funzione | Implementazione corrente |
|---|---|
| Dati, profondità, allineamento e nuvole | `pipeline/produzione_task.py`, `produzione_scala.py`, `produzione_nuvole.py` |
| Banco di viste e replay sulle associazioni W0 | `pipeline/sections/memoria.py`, `pipeline/memoria_leggera.py` |
| Calibrazione dei punteggi | `pipeline/sections/correzione.py`, stimatore attribuito in `contributi/` |
| Tracking con memoria nel ciclo | `pipeline/sections/tracking.py`, aggancio e coordinatore in `integration_prototype/` |
| Metriche, incertezza e figure | `pipeline/sections/valutazione.py`, `integration_prototype/tracking_evaluation.py`, `pipeline/sections/figure.py` |
| Geometria e descrittori | Libreria `SuperFlex/src/shape_tools/` |

La fusione a punti, la visibilità, i worker SuperFlex e i runner precedenti rimangono strumenti di confronto
e ricostruzione. Stati di posizione, verificatore appreso e ricostruzione SuperFlex non appartengono al banco
definitivo. Il sorgente degli autori Whareformer è una dipendenza esterna: `Whareformer/` contiene il contributo
storico del collaboratore e non sostituisce quel sorgente.

[Implementazioni di supporto](../integration_prototype/README.md) ·
[Storia e attribuzioni](STORIA_E_PROVENIENZA.md) ·
[Descrizione precedente preservata](../context/archive/memoria_pre_editoriale_20261129/CODICE_PRODOTTO.txt).
