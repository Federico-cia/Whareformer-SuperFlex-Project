> **Documento di una fase precedente.** Questi input riguardano gli esperimenti SuperFlex.
> Per gli ingressi del banco corrente usare la [guida dei dati](../pipeline/DATI_E_RIPRODUZIONE.md).

---

# Input SuperFlex per l'interfaccia Whareformer

11 novembre 2026. Specifica verificata nei sorgenti locali fissati e nella pipeline eseguita; descrive il ramo esistente e una proposta di export, non una nuova integrazione già implementata.

- **Contenuto:** nuvola 3D della singola osservazione di oggetto, anche parziale. Non basta la posizione XYZ per oggetto salvata dal tracker: servono i punti di superficie ottenuti retroproiettando i pixel della maschera con la profondità, oppure selezionando la mappa di punti MoGE con la stessa maschera.
- **Formato:** il modello riceve un tensore PyTorch `float32 [B,4096,3]` nel nostro percorso; `B=1` nei job eseguiti. L'export su disco non è un requisito della rete. Il nostro formato già usato è NPZ con `camera_points [N,3]`, opzionalmente `colors [N,3]` e `pixels_xy [N,2]`; i colori non entrano nella rete. PLY è utile come export visivo, non necessario.
- **Coordinate del ramo EPIC attuale:** riferimento camera, X verso destra, Y verso il basso, Z in avanti. DA: `X=(u-cx)Z/fx`, `Y=(v-cy)Z/fy`; camera, profondità e maschera devono riferirsi alla stessa immagine/risoluzione. Non confondere Z prospettica con distanza radiale. Se i punti vengono esportati nel mondo, conservare e applicare la trasformazione mondo→camera per riprodurre l'input attuale; dichiarare sempre convenzione e unità.
- **Preprocessing già implementato:** campionamento a 4096 punti, senza ripetizione se N è sufficiente, con ripetizione altrimenti; seed 42 nei confronti eseguiti. Sui punti campionati `c=mean(P)`, `s=max(2*max(abs(P-c)),1e-4)`, `P_norm=(P-c)/s`, usando `normalize_points` degli autori. Salvare centro, scala e indici per ricostruire riferimento/unità di input. Questa è la normalizzazione per l'inferenza, diversa da quella RMS del successivo confronto D2.
- **Orientamento:** il modello non è dimostrato invariante alla rotazione. I loader degli autori prevedono conversioni dipendenti dal dataset, ad esempio `z_up`; nel nostro ramo camera non applichiamo rotazioni aggiuntive e denormalizziamo con `z_up=False`. La normalizzazione non rende canonica la posa. Non ruotare automaticamente input camera come se fossero nuvole Z-up o introdurre una posa canonica oracle.
- **Interfaccia raccomandata:** mantenere XYZ/feature del tracker invariati ed esportare separatamente i punti per osservazione, oppure RGB+maschera+camera+profondità/mappa punti per costruirli nel ramo forma. Conservare `(video, frame, detection_idx)`, sorgente DA/MoGE, unità, convenzione di assi, maschera/pixel validi e provenienza. La corrispondenza tra `annotation_index` e detection reale resta da verificare. Scartare/segnalare geometrie vuote, non finite o degeneri; duplicare pochi punti non crea informazione geometrica.

Fonti locali: `SuperFlex-repo/superflex/data/dataloader.py` (`normalize_points`, denormalizzazione e loader), `superflex/models/point_encoder.py` (trasposizione interna), `scripts/superflex_batch_probe.py`, `scripts/expanded_geometry.py`; limite di orientamento in `DIAGNOSI_SUPERFLEX_749200.md`. Nessun nuovo job necessario per questo chiarimento.
