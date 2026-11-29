# Configurazioni della pipeline

Ogni file elenca solo ciò che cambia rispetto ai valori di base (`pipeline/config.py`); `--imposta chiave=valore`
cambia una voce da riga di comando. P01_01 usa percorsi relativi al clone; i collaudi HPC conservano percorsi specifici da sostituire.

| File | Uso |
|---|---|
| `p01_01.yaml` | P01_01 dagli intermedi acquisiti: Whareformer, memoria definitiva, correzione, tracking con correzione, valutazione, figure |
| `p01_01_finale.yaml` | Configurazione della valutazione finale (stesse sezioni; il primo frame del test è ricavato dal blocco 119) |
| `esempio_video_nuovo.yaml` | Tutte le sezioni da zero su un altro video EPIC-Kitchens (sostituire i `<...>`) |
| `equivalenza_794374.yaml` | Collaudo: riproduzione esatta della run 794374 fino al frame 5300 |
| `collaudo_monte.yaml` | Collaudo da RGB su due blocchi di P01_01, confrontato con la produzione |

Nessuna credenziale nei file: l'accesso a Drive passa dalla configurazione locale di `rclone`.

Il primo frame del blocco 119 fissa il confine sviluppo/test: il numero di frame viene letto prima del calcolo, senza spostarlo in base ai risultati.
[Protocollo](../pipeline/PROTOCOLLO_VALUTAZIONE.md) e [acquisizione dati](../pipeline/DATI_E_RIPRODUZIONE.md).
