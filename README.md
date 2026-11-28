# Memoria geometrica 3D per Whareformer (EPIC-Kitchens)

Progetto di Computer Vision, Bocconi 2026/2027: Marco Lazzeri e Federico Ciacio. Il tracker Whareformer degli
autori, con le reti preaddestrate non modificate, riceve una **memoria geometrica per track**: nuvole di punti
Depth Anything allineate alla scena EPIC-Fields. La domanda è se il banco di descrittori geometrici delle viste riconosce la track giusta
di una detection, soprattutto quando l'oggetto ricompare dopo un'assenza, e quanto cambia il tracking se la distanza
geometrica corregge i logit del matcher (calibrazione b, w di Federico).

> **Stato (28 novembre 2026).** Correzioni locali dopo l'audit: separazione dei target sviluppo/test,
> metriche tracking del test con storia conservata, riuso verificato e casi limite corretti.
> I collaudi GPU/HPC, i risultati finali sul confine D22 e l'ambiente effettivo della run finale restano da acquisire.
> **Nessun miglioramento di IDF1/mPCL dimostrato**; gli esiti storici non diventano esiti della revisione.


## Struttura

| Cartella | Contenuto |
|---|---|
| [`pipeline/`](pipeline/README.md) | Pipeline unica a 11 sezioni con interruttori, `python -m pipeline` |
| [`configs/`](configs/README.md) | Configurazioni delle run (P01_01, run finale, collaudi, video nuovo) |
| [`integration_prototype/`](integration_prototype/README.md) | Moduli scientifici usati dalla pipeline: memoria a punti, aggancio al matcher, valutazione ufficiale |
| [`SuperFlex/src/shape_tools`](SuperFlex/README.md) | Geometria di base: retroproiezione, descrittori D2, stadio Depth Anything |
| [`contributi/`](contributi/federico_calibrazione_bw_20261128/LEGGIMI.md) | Calibrazione b, w di Federico, conservata senza modifiche |
| [`Whareformer/`](Whareformer/) | Consegna e risultati di Federico (punto 2), preservati |
| [`context/memory/`](context/memory/README.md) | Stato, decisioni (D1–D24), criticità, [storia delle versioni della memoria](context/memory/STORIA_MEMORIA_GEOMETRICA.md) |

## Ambiente

```bash
conda env create -f environment.yml && conda activate cv-memoria-geometrica
```

Servono inoltre il **sorgente di Whareformer** degli autori (<https://github.com/jacobchalk/Whareformer>, commit
`82dd349957e1f04f92a2979b4c92c2f3fed445c5`, cartella `src`) e il suo checkpoint. Le sezioni `profondita` (GPU) e
`scala` (renderer offscreen OSMesa) hanno dipendenze in più, indicate in `environment.yml`.

## Dati

Il repository non contiene dati né pesi. Per partire da zero servono, per ogni video: frame RGB di
[EPIC-Kitchens-100](https://epic-kitchens.github.io/), maschere [VISOR](https://epic-kitchens.github.io/VISOR/) e
mapping VISOR→RGB, ricostruzione [EPIC-Fields](https://epic-kitchens.github.io/epic-fields/) (pose e mesh), feature
ufficiali di Whareformer (`epic_osnom/observations/<video>/`) e il checkpoint. Per P01_01 gli **intermedi** (mappe
di profondità, alpha/beta e nuvole per blocco) hanno come archivio una cartella Drive condivisa; le uscite della run finale restano da acquisire
([acquisizione, struttura e limiti](pipeline/DATI_E_RIPRODUZIONE.md)). Il lettore accetta archivi locali o il proprio remoto rclone.

## Esecuzione

```bash
python -m pipeline --config configs/p01_01.yaml --controlla      # cosa farebbe, senza calcolare
python -m pipeline --config configs/p01_01.yaml                  # dagli intermedi: Whareformer, memoria, correzione, valutazione, figure
python -m pipeline --config configs/esempio_video_nuovo.yaml     # da zero su un altro video
python -m pipeline --config configs/p01_01.yaml --imposta memoria.uscita=ultima_vista --imposta run.nome=confronto
python -m pipeline --config configs/p01_01.yaml --rifai valutazione
```

I percorsi P01_01 sono relativi al clone (`data/P01_01/`); acquisire gli asset seguendo la
[guida dei dati](pipeline/DATI_E_RIPRODUZIONE.md). Il confine di test viene ricavato dal blocco 119 prima del calcolo.
Ogni sezione scrive in `runs/<nome>/<sezione>/` con ricevuta `FATTO.json` schema 2: codice transitivo, ambiente,
configurazione, contenuti e dipendenze vengono verificati al riuso. `--controlla` non scrive file.


| # | Sezione | Hardware usato da noi | Accesa in `p01_01.yaml` |
|---|---|---|---|
| 1 | `ingressi` (bundle dalle feature ufficiali) | CPU | sì |
| 2 | `profondita` (task e Depth Anything) | GPU | no, intermedi |
| 3 | `scala` (alpha/beta sulla mesh EPIC-Fields) | CPU, OSMesa | no, intermedi |
| 4 | `nuvole` (nuvole DA complete + campioni D2) | CPU, 4 core, 32 GB | no, intermedi |
| 5–9 | `whareformer`, `memoria`, `correzione`, `tracking`, `valutazione` | CPU, 8 core, 32 GB | sì |
| 10–11 | `figure`, `tavole` | CPU | `figure` sì |

Per un job Slurm basta chiedere queste risorse e lanciare il comando qui sopra; gli script del nostro cluster non
sono inclusi. Su un tratto di P01_01 (frame ≤ 3600, 964 frame annotati) `memoria` e `tracking` richiedono circa
2 minuti ciascuna; le durate sul video intero sono registrate nei `FATTO.json` della run finale.

## Metodo in breve

- **Memoria definitiva** (D23): per ogni track un banco di viste chiave (al massimo una ogni 0,5 s), accettate con
  le condizioni della memoria a punti (allineamento valido, celle sufficienti, spaziatura non degenere); distanza
  detection→track = minima distanza D2 sul banco; nessun oblio. Le versioni precedenti restano selezionabili
  (`memoria.uscita`, `memoria.variante`), con la [storia completa](context/memory/STORIA_MEMORIA_GEOMETRICA.md).
- **Valutazione**: IDF1/mPCL con il codice degli autori; evidenza d'identità = la track giusta è la più vicina per
  forma, su tutte le detection e sulle **ri-identificazioni** (oggetto non visto da più di 2 s), con intervalli
  bootstrap sui tratti eleggibili al 95%, credito frazionario per i pareggi e confronto con il caso. IC non stimato con meno di due tratti.
- **Correzione** (Federico, D24 rivista dopo audit): z' = z + m·(b − w·d), b e w stimati sui blocchi di sviluppo 0–118 e valutati sui
  blocchi di test 119–215 (D22). I target del fit non usano annotazioni del test. IDF1/mPCL del test conservano
  la storia del tracker e restringono i confronti al test: [definizione esatta](pipeline/PROTOCOLLO_VALUTAZIONE.md).
- **Ablation causale solo bias**: aggiungere `--imposta tracking.calibrazione=solo_b --imposta run.nome=solo_bias`.
  Confrontare con W0 e b+w per attribuire l’eventuale effetto alla distanza geometrica.

## Verifiche

```bash
python -m unittest discover -s pipeline/tests -t .
cd integration_prototype && SUPERFLEX_SRC=/percorso/SuperFlex WHAREFORMER_SRC=/percorso/Whareformer/src PYTHONPATH=../SuperFlex/src python -m unittest discover -p 'test_*.py'
cd .. && python tools/check_repository.py
```

Collaudi storici precedenti alla revisione (in locale, P01_01 fino al frame 3600): dalla sezione `whareformer` alla `valutazione`, i
prodotti sono identici byte per byte fra il percorso modulare e il ciclo live, e fra la pipeline e gli script
originali; il bundle ricostruito dalle feature ufficiali è identico a quello di produzione. Collaudi sull'HPC ancora da acquisire: equivalenza con la run 794374 sul tratto fino al frame 5300, e catena a monte da RGB sui blocchi 3 e 120.

## Limiti noti

Le nuvole della produzione originale di P01_01 usavano solo i pixel validi anche per MoGE; la pipeline usa tutti i
pixel DA (criticità C16). La divisione sviluppo/test è interna a P01_01, quindi non tra video diversi. Lo stimatore di
b, w è la ricostruzione verificata di Federico, non il suo codice originale. In modalità diagnostica le associazioni
coincidono con W0 per costruzione.

Le verifiche locali della revisione e i limiti residui sono raccolti in `results/revisione_20261128/`.
La ricetta `environment.yml` non è un export della run HPC; le versioni effettive finali devono accompagnare i risultati.
