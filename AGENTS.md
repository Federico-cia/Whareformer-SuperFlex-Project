# Continuità e manutenzione

Per comprendere il lavoro leggere README, docs/METODO.md, results/README.md e il protocollo della pipeline. Per la continuità leggere context/memory/README.md e i documenti correnti indicati. Le revisioni esplicite di Marco prevalgono sulla cronologia. Applicare context/memory/MANUTENZIONE_MEMORIA.md: stato aggiornato in sede, TODO di sole attività aperte, decisioni motivate e storia distinta, nessun bollettino duplicato.

Preservare contributi del collega e storia Git; escludere dati completi, pesi, credenziali, accessi personali, backup e cache. README principale gestito separatamente da Marco. Struttura in docs/ARCHITETTURA.md; risultati finali in results/final/RESULTS.md. Prima di pubblicare eseguire python tools/reproduce_results.py --check, python tools/run_tests.py --strict-skips, python tools/check_repository.py, node tools/check_map.cjs e i test pertinenti. Usare WHAREFORMER_SRC per il sorgente originale esterno.

Percorso corrente: banco di viste D23 senza oblio; accettazione leggera senza fusione nel percorso valutato; memoria a punti per confronti e ricostruzioni. L’opzione A è archiviata. La mappa 39/53 e i commenti sono confermati; ulteriori modifiche editoriali prima proposte e poi approvate. Successo software non prova staticità, validità fisica o beneficio tracking. Non rilanciare job dalle note storiche; gli stati HPC sono datati.
