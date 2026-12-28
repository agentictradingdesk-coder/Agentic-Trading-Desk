# feed_day (Daily_Build, V1.1)

Edition: FEED_DAY_V1_1 (the part-day mode, opt-in; the default path unchanged, proven byte for byte; before: FEED_DAY_V1_0_3 (pages only; code byte-identical to FEED_DAY_V1_0).).

## Part-day mode (FEED_DAY_V1_1, opt-in; the nightly never calls it)
`bash feed_day.sh partday <settings> <D> <HH> <PART_ROOT> [COINS]` builds the part of day D received before D + HH h (HH 01..23) from the
recorder's sealed hours 00..HH-1, into PART_ROOT, a NEW folder that is never FU and never inside it (nor inside the nightly's FU in
settings/SETTINGS_MAC_MINI.env). The same six tools run with `--upto HH`: trades, book_ticker, liquidations by arrival (rows received before
the cut), the book (book_snapshot_25, quotes) through hour HH-1, derivative_ticker and Hyperliquid from hours 00..HH-1, aggTrades and
topLongShort from hours 00..HH-1 with exchange time before the cut. D-1..D-3 history is linked from FU's feed days when FU has them, else from TU.
The part root's receipt is `PART_UNION_<D>_H<HH>.tsv` plus `PART_DAY_<D>.json` (day, cut_hour, hours_used, cut_utc, made_utc, tool): a part
day never has `UNION_<D>_<D>.tsv`, so no reader takes it for a whole day. Refused (exit 2) before any output: HH not 01..23, PART_ROOT not
absolute, existing, inside FU or this home, a cut in the future; exit 6 when an hour 00..HH-1 is not sealed (0 sealed hours included). `run`
is unchanged and still refuses a day with fewer than 24 sealed hours. Its own scratch (the union's hour chunks in PART_ROOT/chunks and the run's work folder) is removed after a successful part day; after a failure it is kept for diagnosis unless it is over PART_KEEP_GB (environment, default 5 GB). Proof: team/LAYERS/notes/partday_v1/PROOF_PARTDAY_V1.md.

The feed day of the nightly build: **our recorder's sealed day D as the data seller-shaped day files** every reader already reads (the feed
union FU): trades, book_ticker, liquidations, derivative_ticker, book_snapshot_25 and quotes of every recorded Binance coin, Hyperliquid's
derivative_ticker, the day's aggTrades and topLongShort metrics, and the receipt `UNION_<D>_<D>.tsv` written last. Made exactly as the
nightly's feed day step (FEEDDAY_V3 e52baf4f) makes it, by the same tools with the same arguments, in the same order.

a rule of the owner: every tool runs from the release folder alone; stage 2 of the nightly's switch to the installs
(`team/LAYERS/notes/stage2_v1/PLAN_STAGE2_V1.md`). Owner LAYERS; the readers are the layer-0 home's and PRODUCERS', copied exactly.

## Commands (from the install: `cd ~/volat_release/Daily_Build/feed_day/current`)

| Command | What it does |
|---|---|
| `bash feed_day.sh check settings/SETTINGS_MAC_MINI.env` | settings, the python and its packages, the folders, fingerprints, path scan |
| `bash feed_day.sh units settings/SETTINGS_MAC_MINI.env` | the home kit's tests, every tool's tests and selftests, this entry's tests T1-T11, from this home |
| `bash feed_day.sh run settings/SETTINGS_MAC_MINI.env <D> publish` | the nightly's step: day D into FU (its work folder in WORK) |
| `bash feed_day.sh run settings/SETTINGS_MAC_MINI.env <D> [test] [BTC,ETH]` | a test: into the run folder's own union root (OUT/feed_day_<D>_.../fu), optionally a slice of coins |

Exit of `run`: 0 done (the receipt there; or already there in FU: nothing done); 2 refused (arguments, settings); 6 inputs not there (the
week's build roster, 24 sealed hours of D); 4 a unit red (nothing made); 5 a tool failed; 3 isolation failed or a default root was used.
Lines starting `NOTE AGGTRADES NOT MADE` or `NOTE TOPLONGSHORT NOT MADE` are the step's warnings (the day goes on, as in the nightly).

## The steps of `run` (each a copy inside `tree/`)

1. The units: feedunion_v2, feedpack_hl_v1, feedbook_v1 tests (red: nothing made, 4); feedagg_v2 and feedmetrics_v1 selftests (red: that part not made).
2. The history: D-1..D-3's liquidations (and D-1's trades) linked from the data seller union TU, unless a feed day of theirs is in the union root.
3. The coins our feed recorded in D (`coins_of`), in 4 groups: `feedbook_v1` per group (book_snapshot_25 and quotes, by the home readers).
4. `feedagg_v2` (aggTrades into `<root>/aggtrades_um`) beside them; `feedpack_hl_v1` (HL); then `feedmetrics_v1` (`<root>/feed_metrics`).
5. `feedunion_v2 --workers 4 --book <groups> --hl <hl> --derivative --home-code <this home's readers> --roster <the week's roster>`: the day
   files and the receipt last.

## Data it reads and writes (never copied here)

- Reads: FEED (the recorder's sealed hours), TU (history links only), ROSTERS (the week's roster).
- Writes (publish): FU/binance-futures, FU/hyperliquid, FU/aggtrades_um, FU/feed_metrics, FU/chunks/<D>, FU/UNION_<D>_<D>.tsv, NOT_RECORDED_<D>.tsv;
  the work folder in WORK. A test run writes all of it inside its run folder. The run folder holds INPUTS.txt, RESULT.txt, the logs, ISOLATION.log.

## Where it lives

- Built in the dev tree: `team/LAYERS/homes/feed_day/` (copies listed in `VENDOR_PLAN.tsv` -> `VENDOR.tsv`, never edited here).
- Released: `RELEASE_FEED_DAY_V1_0_3.json` -> GitHub `Trading/Daily_Build/feed_day/` (the owner commits).
- Installed read-only: `~/volat_release/Daily_Build/feed_day/FEED_DAY_V1_0_3/`, pointer `current`. The nightly calls `current`.

## How to change this tool
1. Change only the dev home `team/LAYERS/homes/feed_day`, twin first. Never edit this install or the copies under `tree/`.
2. A copied script: `VENDOR_PLAN.tsv` names its source. Change the source with its owner, then re-copy with `bin/home_v1.py vendor`. A machine path or local patch: `PATCHES_V1.json`.
3. Write a test that fails before the change. Run `bash feed_day.sh check` and `bash feed_day.sh units` as runner jobs.
4. Update this page, the card and `CHANGELOG.md`, then follow skill volat-release.
