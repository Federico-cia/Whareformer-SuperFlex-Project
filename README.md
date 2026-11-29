# Memoria geometrica a viste per Whareformer

Progetto di Computer Vision — Marco Lazzeri e Federico Ciacio.

Studiamo se la forma 3D osservata aiuta a riconoscere un oggetto quando ricompare dopo un'assenza nei video
EPIC-KITCHENS. A Whareformer preaddestrato aggiungiamo un **banco di descrittori geometrici per track** e una
calibrazione esterna dei punteggi di associazione. Le reti restano congelate.

**Stato:** implementazione e regressioni locali verificate; valutazione finale HPC da acquisire.
Le verifiche software disponibili non dimostrano un miglioramento di IDF1 o mPCL.

## Percorso di lettura

1. [Metodo e contributo del gruppo](docs/METODO.md).
2. [Risultati disponibili, verifiche e risultati HPC attesi](results/README.md).
3. [Dati e riproduzione](pipeline/DATI_E_RIPRODUZIONE.md), poi [sezioni e comandi](pipeline/README.md).
4. [Protocollo di valutazione](pipeline/PROTOCOLLO_VALUTAZIONE.md).

## Metodo corrente

Per ogni track conserviamo descrittori D2 di viste ammesse, al massimo una ogni 0,5 s, senza oblio.
D2 descrive la distribuzione delle distanze fra coppie di punti della nuvola normalizzata.
La distanza detection→track è il minimo sul banco. Ogni frame consulta la memoria precedente e la aggiorna
soltanto dopo l'associazione.

```mermaid
flowchart TD
    I["RGB, maschere VISOR e EPIC-Fields"] --> G["Profondità DA, scala e nuvole per oggetto"]
    F["Feature e checkpoint ufficiali Whareformer"] --> W["Baseline W0"]
    G --> M["Replay causale del banco di viste"]
    W --> M
    M --> C["Calibrazione b,w sul solo sviluppo"]
    C --> T["Tracking con banco e correzione geometrica"]
    F --> T
    G --> T
    W --> E["Valutazione: intero tratto e test temporale"]
    T --> E
    M --> E
```

Il replay W0 genera gli esempi di calibrazione. Il tracking corretto ricostruisce invece la propria memoria
lungo le proprie associazioni: eventuali divergenze da W0 entrano nel ciclo causale.
Il confronto è **W0 / solo bias / bias + distanza**. I coefficienti sono stimati sullo sviluppo;
le metriche del test conservano la storia precedente del tracker e valutano soltanto l'intervallo riservato.

## Esecuzione

La ricetta CPU è in [environment.yml](environment.yml). I prerequisiti esterni sono descritti nella
[guida dei dati](pipeline/DATI_E_RIPRODUZIONE.md): il clone non include dataset, checkpoint o sorgenti degli autori.

```bash
conda env create -f environment.yml
conda activate cv-memoria-geometrica
python -m pipeline --config configs/p01_01.yaml --controlla
python -m pipeline --config configs/p01_01.yaml
```

`--controlla` pianifica senza scrivere file. Il calcolo richiede i dati acquisiti e il blocco che fissa il confine
sviluppo/test. Per la correzione solo bias usare una nuova run:

```bash
python -m pipeline --config configs/p01_01.yaml --imposta run.nome=p01_01_solo_bias --imposta tracking.calibrazione=solo_b
```

La pipeline usa i percorsi relativi `data/P01_01/` e registra configurazione, input, codice e prodotti.
Il collaudo completo dell'ambiente di produzione e delle sezioni GPU/renderer sarà documentato con gli esiti HPC;
i due ambienti delle verifiche locali sono descritti nei [risultati](results/README.md).

## Organizzazione

| Percorso | Ruolo |
|---|---|
| [pipeline/](pipeline/README.md) | Ingresso corrente, preparazione dei dati, memoria, calibrazione, tracking e valutazione |
| [configs/](configs/README.md) | Configurazioni riproducibili e modelli di configurazione |
| [integration_prototype/](integration_prototype/README.md) | Implementazioni di supporto e strumenti di confronto; il nome della cartella è storico |
| [SuperFlex/src/shape_tools](SuperFlex/README.md) | Libreria geometrica usata dalla pipeline; esperimenti SuperFlex distinti dal metodo corrente |
| [contributi/](contributi/federico_calibrazione_bw_20261128/LEGGIMI.md) | Stimatore di calibrazione riusato e materiale originale attribuito a Federico |
| [results/](results/README.md) | Accesso alle evidenze, distinguendo risultati scientifici e test software |
| [docs/](docs/METODO.md) | Descrizione scientifica e provenienza |
| [context/](context/README.md) | Memoria di progetto e storia, separate dal percorso di valutazione |
| [Whareformer/](Whareformer/README.md), [mappa_interattiva/](mappa_interattiva/README.md) | Contributi e rappresentazioni di fasi precedenti, conservati come storia |

## Evidenze ancora attese dall'HPC

- Collaudo della catena da RGB e del runtime di produzione.
- Risultati del test: confronti, copertura, incertezza, esempi qualitativi e costi misurati.
- Export dell'ambiente effettivo e manifest degli intermedi della run valutata.

Il test è un segmento temporale di P01_01, video già usato nel training della rete Whareformer: non misura la
generalizzazione dell'intero sistema a video nuovi. La ricostruzione fusa e SuperFlex sono confronti storici;
la memoria del metodo corrente è il banco di viste. [Storia e attribuzioni](docs/STORIA_E_PROVENIENZA.md).
