# Riprodurre i risultati e gli esperimenti

## Tabelle della run già eseguita

```bash
python tools/reproduce_results.py --check
python tools/reproduce_results.py
```

Servono Python 3.11 o successivo e il clone. Il primo comando verifica checksum e corrispondenza
delle quattro tabelle CSV; il secondo le ricostruisce. Non servono GPU, checkpoint o dataset.
Questa è una verifica dei riepiloghi finali, non un ricalcolo delle predizioni o degli IC bootstrap.
Per dati, risultati e limiti leggere [RESULTS.md](../results/final/RESULTS.md).

## Nuova inferenza sullo stesso tratto

Acquisire prima [dati, bundle, checkpoint e sorgenti](../pipeline/DATI_E_RIPRODUZIONE.md).
L'ambiente CPU in `environment.yml` è una ricetta distinta dall'[ambiente CUDA osservato](../results/final/environment/);
nessuna reinstallazione completa è dichiarata verificata. Tutte le configurazioni finali usano
gli stessi input `source`, frame finale 87.915 e confine test 52.741.

Eseguire dalla radice nell'ordine seguente:

```bash
python -m pipeline --config configs/p01_01_finale.yaml --controlla
python -m pipeline --config configs/p01_01_finale.yaml
python -m pipeline --config configs/p01_01_solo_bias.yaml
python -m pipeline --config configs/p01_01_ultima_vista.yaml
python -m pipeline --config configs/p01_01_banco_recente.yaml
python -m pipeline --config configs/p01_01_finale.yaml --imposta sezioni.figure=on
```

La prima run produce W0, banco, calibrazione, tracking b/w e valutazione. Le successive riusano
W0 e gli intermedi compatibili; la variante solo bias riusa anche il fit. Le figure comparative
vengono prodotte alla fine, quando le valutazioni alternative esistono: i parametri scientifici
sono quelli della run, cambia soltanto l'ordine di produzione delle figure. La nuova esecuzione
scrive in `runs/`; gli snapshot pubblicati in `results/final/` restano immutati.

Non riusare le vecchie ricevute della run HPC con il codice aggiornato: verifica degli hash
remoti e portabilità UTF-8 hanno cambiato la firma del codice. Una nuova inferenza produce
ricevute della revisione corrente; il riuso fra le quattro nuove run viene verificato normalmente.
Le durate osservate sono di ore; questi comandi non sono lanciati automaticamente dai controlli.

`configs/p01_01.yaml` descrive il video completo; `configs/esempio_video_nuovo.yaml` è da compilare
per un altro video. Entrambi sono distinti dalle configurazioni dei risultati qui pubblicati.
Profondità/scala/nuvole a monte richiedono ambienti aggiuntivi e collaudi ancora aperti.

## Verifica del codice

```bash
python -m pip install -r requirements-test.txt
python tools/run_tests.py --suite pipeline
python tools/run_tests.py --strict-skips
python -m unittest discover -s SuperFlex/tests
python tools/check_repository.py
node tools/check_map.cjs
```

Il runner configura i moduli locali. Per il comando separato dei test SuperFlex installare
prima `python -m pip install -e ./SuperFlex`, oppure impostare `PYTHONPATH=SuperFlex/src`.
La suite completa richiede `WHAREFORMER_SRC` e `SUPERFLEX_SRC`; sorgenti degli autori e asset
esterni restano esclusi da Git. I controlli che richiedono sorgenti esterni vanno letti con il loro
esito effettivo: uno skip non equivale a un test passato.

Il workflow GitHub esegue regressioni della pipeline e della libreria geometrica, controllo delle
tabelle, collegamenti, sintassi, inventario e mappa. Richiede accesso al sorgente Whareformer
fissato; la sua esecuzione remota non è attestata dalla sola presenza del file di configurazione.

Alla fine dell'integrazione di modifiche editoriali, compreso il README principale, aggiornare
l'inventario e ripetere il controllo strutturale:

```bash
python tools/build_publication_inventory.py --date 2026-11-30
python tools/check_repository.py
```

Usare la data effettiva dell'intervento quando diversa. L'inventario rispetta le esclusioni di Git,
così dati, pesi, output locali e sorgenti esterni non entrano nell'elenco pubblicabile.
