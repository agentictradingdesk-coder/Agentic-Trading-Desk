# hl_download: tool card (Daily_Build)

Edition: HL_DOWNLOAD_V1_0_3. Owner: LAYERS. Research only; nothing trades. Commands and details: `README.md`. Design: `ARCHITECTURE.md`.

## In one line
The day's Hyperliquid node files (fills, liquidations, funding events), copied from Hyperliquid's bucket into the archive for day D and D+1 [README.md].

## Use it when
- you need the nightly's HL download step for one day.

## Do not use it for
- reading the files or making metrics from them: `Metric_Production/hl_live_day_tool`;
- Binance files: `downloads`.

## Run it (as runner jobs)
```
bash hl_download.sh check settings/SETTINGS_MAC_MINI.env
bash hl_download.sh units settings/SETTINGS_MAC_MINI.env
bash hl_download.sh run settings/SETTINGS_MAC_MINI.env <D>
```

## Exit codes of run
0 both days synced and complete (or skipped by the sync's backfill guard); 1 hours missing after the sync (D+1's later hours: normal before D+1 ends); 2 refused; 3 a step or a check failed; 5 not run, the gate does not read RUN [README.md].

## Read it right
It waits while the owner's gate `STOPS/HL_DOWNLOAD_GATE.txt` reads PAUSE. `MANIFEST_<D>.tsv` lists 48 hour files with bytes and sha16, or MISSING [README.md].

## Where things are
Writes under DEST; the run folder and `HL_DOWNLOAD_LEDGER_V1.tsv` in OUT. Dev home: `team/LAYERS/homes/hl_download`.

## How to change it
The steps are in `README.md`, "How to change this tool".
