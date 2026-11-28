# Configurazioni della pipeline

Ogni file elenca solo ciò che cambia rispetto ai valori di base (`pipeline/config.py`); `--imposta chiave=valore`
cambia una voce da riga di comando. I percorsi sono quelli del nostro HPC: chi riproduce li sostituisce.

| File | Uso |
|---|---|
| `p01_01.yaml` | P01_01 dagli intermedi pubblicati: Whareformer, memoria definitiva, correzione, tracking con correzione, valutazione, figure |
| `p01_01_finale.yaml` | Run finale del poster (stesse sezioni; il primo frame del test è impostato dal job) |
| `esempio_video_nuovo.yaml` | Tutte le sezioni da zero su un altro video EPIC-Kitchens (sostituire i `<...>`) |
| `equivalenza_794374.yaml` | Collaudo: riproduzione esatta della run 794374 fino al frame 5300 |
| `collaudo_monte.yaml` | Collaudo da RGB su due blocchi di P01_01, confrontato con la produzione |

Nessuna credenziale nei file: l'accesso a Drive passa dalla configurazione locale di `rclone`.
