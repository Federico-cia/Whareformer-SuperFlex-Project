# Dati esterni e riproduzione

Il repository distribuisce codice e risultati selezionati, non pesi o dati completi.
I percorsi delle configurazioni P01_01 sono relativi alla radice del clone: non richiedono il nostro account HPC.

## Input ufficiali

Fonti: [EPIC-KITCHENS](https://epic-kitchens.github.io/) per RGB,
[VISOR](https://epic-kitchens.github.io/VISOR/) per maschere e mapping,
[EPIC-Fields](https://epic-kitchens.github.io/epic-fields/) per camere e scena.
Acquisizione e condizioni d'uso restano quelle delle fonti originali; il clone non redistribuisce questi dati.


Dal [repository degli autori Whareformer](https://github.com/jacobchalk/Whareformer), usare il sorgente al commit
`82dd349957e1f04f92a2979b4c92c2f3fed445c5`, il checkpoint e le feature pre-estratte linkate nel README degli autori.
Le feature del video devono contenere `object_annotations.json`, `2D_feat_masked_PCA_256d.pkl` e
`3D_feat_aligned.pkl`. Conservare i nomi e l'ordine originali delle detection. I pesi non vengono scaricati
implicitamente. Rispettare le condizioni di EPIC-KITCHENS, VISOR, EPIC-Fields e degli autori.

Per creare il bundle, dalla radice del clone, con i percorsi dei file acquisiti:

```bash
python pipeline/prepara_bundle.py --video P01_01 --feature data/P01_01/feature_whareformer --checkpoint data/whareformer.pt --config configs/whareformer_inferenza.yaml --sorgente data/Whareformer/src --out data/P01_01/bundle
```

La configurazione `whareformer_inferenza.yaml` è la copia dei parametri modello/tracking della baseline locale,
senza percorsi personali. Il preparatore registra SHA-256 di feature, checkpoint e configurazione; la sezione
ingressi verifica anche i sorgenti esterni. Dati pickle: usare gli archivi originali degli autori.

## Intermedi del progetto

Archivio condiviso indicato da Marco:
[CV_Whareformer_SuperFlex](https://drive.google.com/drive/folders/1BNBphXd0lV0aXZ3KFEZuWxxlX9cP5nv2).
Nel video P01_01, le nuvole complete sono previste in
`pipeline_intermedi_20261128/nuvole_da_source/NNNN.tar`.
Scaricare gli archivi disponibili in `data/P01_01/nuvole_da_source/`, mantenendo i nomi a quattro cifre; il lettore
accetta anche le cartelle estratte `NNNN/`. Ciascun blocco deve contenere `per_observation.jsonl`,
`world_clouds_aligned_fullres.npz`, `campioni.npz` e `summary.json`.

Per leggere direttamente dal proprio remoto rclone, sostituire solo `ingressi.nuvole_blocchi` con il percorso
del proprio remoto e `ingressi.rclone` con il proprio eseguibile. Il nome `gdrive:` del nostro HPC non è un
accesso pubblico. Il lettore verifica hash e dimensioni senza dover scaricare tutti gli archivi in anticipo;
ogni TAR viene poi verificato durante la lettura. [Formato degli hash rclone](https://rclone.org/commands/rclone_lsjson/).

La run finale acquisita usa i blocchi 0–192; il test copre 119–192. [Riepiloghi, checksum, ambiente e limiti](../results/final/RESULTS.md) sono nel clone. La presenza attuale degli intermedi completi e dei JSONL su Drive resta da verificare; i riepiloghi locali non sostituiscono gli input per una nuova inferenza.
Se il blocco 119 manca, la run si ferma prima dell'inferenza: il confine non si sposta sui dati disponibili.

## Comandi

```bash
python -m pipeline --config configs/p01_01_finale.yaml --controlla
python -m pipeline --config configs/p01_01_finale.yaml
python -m pipeline --config configs/p01_01_solo_bias.yaml
```

Il primo comando non scrive output. Gli altri richiedono input effettivamente acquisiti; il confine sviluppo/test è
ricavato dai metadati del blocco 119 e salvato con la configurazione. Non cambiare memoria o calibrazione sulla
base dei risultati del test. Per confronti tra memorie usare lo stesso insieme di nuvole `source`.

Per partire da RGB su un altro video, compilare tutti i percorsi in `configs/esempio_video_nuovo.yaml`, compresi
i settings del task, le maschere VISOR, il mapping e la mesh EPIC-Fields. Le sezioni profondità e scala richiedono
rispettivamente GPU/CUDA con i pesi DA già in cache alla revisione configurata, e renderer OSMesa. Questi ambienti
e i loro collaudi HPC restano distinti dalla verifica CPU locale. L'[ambiente effettivo della run finale](../results/final/environment/) è stato acquisito con i risultati, insieme alle versioni registrate nelle ricevute; non deriva dalle versioni dei soli test. La reinstallazione su macchina nuova non è stata verificata.
