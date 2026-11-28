# SuperFlex → Whareformer: calibrazione preliminare su P01_01

**Stato:** calibrazione supervisionata dei logits oracle (non inferenza completa del tracker).
Whareformer e SuperFlex sono congelati.

## Modello di correzione

`z_corrected[j] = z_whareformer[j] + valid_shape[j] * (b - w * d2[j])`, con `w >= 0`.
`New Track` non riceve correzione diretta; distanza mancante significa correzione zero.

D2 = media delle differenze assolute fra 16.384 distanze ordinate da
1.024 punti campionati uniformemente dalle superfici SuperFlex,
normalizzate indipendentemente per centro e raggio RMS.
Memoria oracle: ultime due osservazioni precedenti, nearest match D2;
target di associazione originali Whareformer, memoria aggiornata *dopo* lo scoring.

## Coefficienti stimati (solo sviluppo, stesso video)

| Sorgente mesh | b | w (D2 originale) | Distanza neutra | Esempi training |
|---|---:|---:|---:|---:|
| moge SuperFlex | 1.282405 | 0.700344 | 1.831107 | 53 |
| da_raw SuperFlex | 1.440272 | 3.456357 | 0.416702 | 53 |

## Cross-entropy e accuracy delle righe oracle

La metrica qui NON è IDF1/mPCL del tracker completo.

| Mesh | Split | N | CE baseline | CE solo b | CE b+w | Accuracy baseline | Accuracy b+w | Modifiche argmax |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| moge | train | 53 | 0.039988 | 0.025096 | 0.025009 | 1.000000 | 1.000000 | 0 |
| moge | validation | 13 | 0.065979 | 0.041531 | 0.041273 | 1.000000 | 1.000000 | 0 |
| da_raw | train | 53 | 0.039988 | 0.025096 | 0.024097 | 1.000000 | 1.000000 | 0 |
| da_raw | validation | 13 | 0.065979 | 0.041531 | 0.039648 | 1.000000 | 1.000000 | 0 |

## Copertura e provenienza

### moge SuperFlex
- Esempi nel manifest: 110589 (video P01_01).
- Query geometriche esportate: 66.
- Coppie osservazione-candidata con distanza: 505.
- Query con geometria anche sul target: 54.
- Exclusion duplicate candidate components: 4.
- SHA-256 manifest oracle: `725dc2f328bdbcf9885e47eb5d4f92d528f177252747b7c917d046a34b7eb7b0`.
- SHA-256 del checkpoint: `5b2e6692461f837ec662d0ac75a5f8c08e4fa9778e5c1b9833598cf90a58ee1d`.
- SHA-256 sorgente modello: `ead5b997ca975eb97592efa3edcc2d070818cefbc00813e3eca42dbcdbdfdf94`.
- SHA-256 descrittori (index): `25152c55b54eac94230d96db7d9d8ae444c99d0a7094026d0aafab96845c8609`.

### da_raw SuperFlex
- Esempi nel manifest: 110589 (video P01_01).
- Query geometriche esportate: 66.
- Coppie osservazione-candidata con distanza: 505.
- Query con geometria anche sul target: 54.
- Exclusion duplicate candidate components: 4.
- SHA-256 manifest oracle: `725dc2f328bdbcf9885e47eb5d4f92d528f177252747b7c917d046a34b7eb7b0`.
- SHA-256 del checkpoint: `5b2e6692461f837ec662d0ac75a5f8c08e4fa9778e5c1b9833598cf90a58ee1d`.
- SHA-256 sorgente modello: `ead5b997ca975eb97592efa3edcc2d070818cefbc00813e3eca42dbcdbdfdf94`.
- SHA-256 descrittori (index): `d124358a77ce6c764816d6361b2ea9f30e48585f9c57f35f35cacbe10d581dc8`.

## Limiti che NON possiamo omettere

1. Solo `P01_01`, con split cronologico interno (training e validation non indipendenti).
2. Dataset geometrico `compare200`: sparse osservazioni, non tutte le detection di EPIC-KITCHENS.
3. Memoria e candidate **oracle teacher-forced**, non le track predette dalla vera pipeline.
4. Mesh SuperFlex per **singola osservazione**; non forme ricostruite da nuvole accumulate.
5. Lo scoring oracle riga-per-riga non riproduce assegnazione multi-oggetto, nascita track o
   propagazione degli errori. I valori non sono risultati di tracking su un test set.
6. La media su descriptor D2 normalizzati perde la scala assoluta e può rendere simili
   superfici geometricamente diverse; il coefficiente appreso non è trasferibile a Chamfer.
7. Confrontare sempre `baseline`, `solo b`, `b+w`: l’effetto del bias può dominare
   quello della distanza; se `w` è zero non si deduce che SuperFlex non funzioni in generale.

## Per concludere la valutazione scientifica

- Stimare/validare su video disgiunti, generando hash index verificati per ciascun video.
- Usare la configurazione calibrata nel **tracking causale completo** e misurare IDF1/mPCL.
- Confrontare `W0`, `solo b` e `SuperFlex b+w` sulla stessa copertura geometrica.
- Conservare checksum, codici, split, errori e tempi; non pubblicare input/checkpoint protetti.

