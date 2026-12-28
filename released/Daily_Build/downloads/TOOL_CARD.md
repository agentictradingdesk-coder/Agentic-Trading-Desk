# downloads: tool card (Daily_Build)

Edition: DOWNLOADS_V1_0_5. Owner: LAYERS. Research only; nothing trades. Commands and details: `README.md`. Design: `ARCHITECTURE.md`.

## In one line
Which raw files day D needs that are not on the drives, then the download of them, in the nightly job's three steps [README.md].

## Use it when
- you need to know what day D still lacks (`inventory`: read only, nothing downloaded);
- you need to place the aggTrades and metrics zips (`pull_gm`), or the trades fill and the BTC DVOL (`pull_f`).

## Do not use it for
- Hyperliquid node files: `hl_download`;
- our recorder's sealed days as day files: `feed_day`.

## Run it (as runner jobs; every download needs the owner's yes, given for the daily build on 20 and 22 Oct)
```
bash downloads.sh check S
bash downloads.sh units S
bash downloads.sh inventory S <D> [<name>]
bash downloads.sh pull_gm S <D> <inventory run folder> [<run folder>]
bash downloads.sh pull_f S <D> <inventory run folder> [<run folder>]
```
S = `settings/SETTINGS_MAC_MINI.env`.

## What you get
`inventory`: `out/` holds MANIFEST_T.csv, NEED_D/G/M/F/N.tsv and SUMMARY.tsv. Its RESULT.txt ends `RUN <D> OK` or `RUN <D> FAILED rc <n>`.

## Refusals
A pull refuses (2) an inventory folder whose RESULT.txt does not end `RUN <D> OK`. A file already in the output is skipped, never written over [README.md].

## Where things are
Writes AGG_OUT, METRICS_OUT, F_OUT, DVOL_ROOT; run folders and `DOWNLOADS_LEDGER_V1.tsv` in OUT. Dev home: `team/LAYERS/homes/downloads`.

## How to change it
The steps are in `README.md`, "How to change this tool".
