# feed_day: tool card (Daily_Build)

Edition: FEED_DAY_V1_1. Owner: LAYERS. Research only; nothing trades. Commands and details: `README.md`. Design: `ARCHITECTURE.md`.

## Part-day mode (FEED_DAY_V1_1, opt-in; the nightly never calls it)
`bash feed_day.sh partday <settings> <D> <HH> <PART_ROOT> [COINS]` builds the part of day D received before D + HH h (HH 01..23) from the
recorder's sealed hours 00..HH-1, into PART_ROOT, a NEW folder that is never FU and never inside it (nor inside the nightly's FU in
settings/SETTINGS_MAC_MINI.env). The same six tools run with `--upto HH`: trades, book_ticker, liquidations by arrival (rows received before
the cut), the book (book_snapshot_25, quotes) through hour HH-1, derivative_ticker and Hyperliquid from hours 00..HH-1, aggTrades and
topLongShort from hours 00..HH-1 with exchange time before the cut. D-1..D-3 history is linked from FU's feed days when FU has them, else from TU.
The part root's receipt is `PART_UNION_<D>_H<HH>.tsv` plus `PART_DAY_<D>.json` (day, cut_hour, hours_used, cut_utc, made_utc, tool): a part
day never has `UNION_<D>_<D>.tsv`, so no reader takes it for a whole day. Refused (exit 2) before any output: HH not 01..23, PART_ROOT not
absolute, existing, inside FU or this home, a cut in the future; exit 6 when an hour 00..HH-1 is not sealed (0 sealed hours included). `run`
is unchanged and still refuses a day with fewer than 24 sealed hours. Proof: team/LAYERS/notes/partday_v1/PROOF_PARTDAY_V1.md.

## In one line
Our recorder's sealed day D as the data seller-shaped day files every reader already reads (the feed union FU), with the receipt `UNION_<D>_<D>.tsv` written last [README.md].

## Use it when
- you need the nightly's feed day step, or a test of it on some coins.

## Do not use it for
- downloading anything: `downloads`, `hl_download`.

## Run it (as runner jobs)
```
bash feed_day.sh check settings/SETTINGS_MAC_MINI.env
bash feed_day.sh units settings/SETTINGS_MAC_MINI.env
bash feed_day.sh run settings/SETTINGS_MAC_MINI.env <D> publish
bash feed_day.sh run settings/SETTINGS_MAC_MINI.env <D> [test] [BTC,ETH]
```
`publish` writes into FU. A test writes into its run folder's own union root.

## Exit codes of run
0 done, or already there; 2 refused; 3 isolation failed or a default root was used; 4 a unit red, nothing made; 5 a tool failed; 6 inputs not there (the week's build roster, 24 sealed hours of D) [README.md].

## Read it right
Lines starting `NOTE AGGTRADES NOT MADE` or `NOTE TOPLONGSHORT NOT MADE` are warnings: the day goes on, as in the nightly [README.md].

## Where things are
Reads FEED, TU, ROSTERS. The run folder holds INPUTS.txt, RESULT.txt, the logs and ISOLATION.log. Dev home: `team/LAYERS/homes/feed_day`.

## How to change it
The steps are in `README.md`, "How to change this tool".
