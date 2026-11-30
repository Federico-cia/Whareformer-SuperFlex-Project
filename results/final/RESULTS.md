# Risultati finali P01_01

Run 798681 e completamento 799615, analizzati il 30 novembre 2026. Il banco di viste migliora il
ranking geometrico nei ritorni dopo assenza; la calibrazione completa peggiora il tracking sul test.
I [JSON originali](raw/), le [tabelle CSV](tables/), le [figure della run](figures/), l'[ambiente](environment/)
e la [provenienza](provenance.json) sono conservati separatamente.

## Perimetro

Blocchi **0–192**, frame finale **87.915**; sviluppo 0–118, test **119–192**, dal frame **52.741**.
Non è il video completo (0–215). Il test contiene 11.953 frame annotati e 38.015 osservazioni.
Nuvole disponibili per 95.799/99.209 osservazioni del prefisso (96,56%); ranking eleggibile per
30.519/38.015 detection test (80,28%). Le 7.496 escluse non rientrano nell'accuratezza di ranking.

La memoria è il banco D2 senza oblio, con accettazione leggera e nuvole DA `source`.
La run non esegue fusione/ICP né rigenera profondità, scala o nuvole dai dati originali.

## Ri-identificazione geometrica sul test

Oggetto non osservato da più di 2 s; target disponibile fra almeno due candidate geometriche.
Stesse detection/candidate/target nelle tre memorie, con impronta SHA-256 uguale.

| Memoria | Track corretta prima | IC 95% per tratti | Top-1 su tutte le detection eleggibili test |
|---|---:|---:|---:|
| Banco di viste, scelto sullo sviluppo | **46/99 = 46,5%** | 36,4–56,8% | 46,5% |
| Ultima vista | 21/99 = 21,2% | 12,1–31,7% | **54,9%** |
| Banco + vista recente | 46/99 = 46,5% | 36,4–56,8% | 50,4% |

Caso uniforme fra candidate: 2,6% atteso. Bootstrap: 2.000 estrazioni di **31 tratti** eleggibili;
le 99 detection non sono indipendenti. Non è disponibile l'IC appaiato della differenza.
Il banco resta la scelta fissata prima del test; il confronto non autorizza una nuova selezione sul test.

Il banco supera l'ultima vista di 25,25 punti percentuali nei ritorni. L'ultima vista è migliore
sulla continuità immediata, che domina la media complessiva. Oltre 60 s il banco ottiene solo 7/26.
La media esplorativa per oggetto è 27,85%, contro 46,48% pesato per detection: forte eterogeneità,
senza attribuzione causale verificata a rigidità, planarità o deformabilità.

## Tracking causale sullo stesso test

| Metodo | IDF1 | mPCL | Δ IDF1 da W0 | Δ mPCL da W0 |
|---|---:|---:|---:|---:|
| W0 | **73,12%** | 56,47% | — | — |
| Solo bias ristimato | 71,07% | **57,67%** | −2,05 pp | +1,20 pp |
| Bias + distanza D2 | 68,68% | 55,84% | −4,44 pp | −0,63 pp |

La calibrazione completa non migliora W0. Il solo bias è ristimato: il confronto fra i due
calibratori non isola il solo effetto di w a bias fisso. Non sono disponibili IC del tracking.
mPCL mantiene la storia pre-test e limita anchor/target al test; 117/145 intervalli supportati,
con contributo zero per gli altri secondo la metrica originale.

Parametri sviluppo: b = −0,619513, w = 14,661816; solo bias b = −1,046264.
Le reti preaddestrate restano congelate. P01_01 è già training di Whareformer:
questo è un test temporale delle nostre scelte, non generalizzazione indipendente a nuovi video.
I nomi delle annotazioni sono proxy di identità; il ranking usa matching W0 retrospettivo diagnostico.
La prima comparsa del nome ha gap infinito nel codice: senza i JSONL non ne è verificabile
l'eventuale inclusione nel campione eleggibile. [Protocollo](../../pipeline/PROTOCOLLO_VALUTAZIONE.md).

## Costi, integrità e riproduzione

W0 119,1 s; replay del banco 13.035,8 s; tracking b/w 14.211,9 s; solo bias 14.640,7 s.
Sono durate di stadio inclusive di lettura/export, escluse produzione delle nuvole; confronti paralleli
fra memorie non costituiscono un benchmark controllato. Banco: 3.457 viste, massimo 685 su una track.

Verificati localmente **24/24 prodotti** presenti nelle ricevute esaminate; **11 JSONL esterni**
non sono nell'estratto locale. Non sono state rifatte inferenza, metriche, bootstrap o verifica remota
degli input. `provenance.json` riporta hash del pacchetto e degli originali, prodotti mancanti e
metadati delle ricevute senza percorsi personali. Gli export d'ambiente conservano le versioni
osservate; sono omessi soltanto il prefisso personale e il percorso editable SuperFlex.
Non equivalgono a un'installazione verificata su una macchina nuova.

```bash
python tools/reproduce_results.py --check
python tools/reproduce_results.py
```

Il primo comando verifica le fonti e le quattro tabelle pubblicate; il secondo le rigenera.
Usano solo la libreria standard. I riepiloghi conservano precisione completa; le tabelle nel testo
sono arrotondate. Le configurazioni pubbliche riproducono i parametri con percorsi relativi:
la [mappatura degli originali](manifest.json) dichiara le sostituzioni.
Per una nuova inferenza servono [asset esterni e sorgenti degli autori](../../pipeline/DATI_E_RIPRODUZIONE.md).
