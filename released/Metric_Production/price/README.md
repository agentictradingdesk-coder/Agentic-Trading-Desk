# price (Metric_Production, V1.1)

Edition: PRICE_V1_1_3 (pages only; code byte-identical to PRICE_V1_1).

The PRICE producer tool of the nightly build: part **PRICE** of one lab day, the 3-second price bins (px, hi, lo, buy, sell, n, te, tl) of
every roster coin, from the Tardis-shaped trades files of the day and the day before (never the day after: the owner 22 Oct 11:40 Berlin),
exactly as the nightly price step runs it.
Owner of this home: LAYERS. Owners of the copied code: LAYERS (make_price_past_v1), BED (e_px2 bins), TREE (lab guard, paths, RSS guard),
EDGE2 (relief watchdog), LAB2/LAB1 (lab3 writer).

## One command

```
bash price.sh check settings/SETTINGS_MAC_MINI.env
bash price.sh units settings/SETTINGS_MAC_MINI.env
bash price.sh run   settings/SETTINGS_MAC_MINI.env <DAY> [publish]
bash price.sh same  settings/SETTINGS_MAC_MINI.env <run folder>
```

- `run <DAY>` (test): PRICE is written into a new run folder (`OUT/price_<DAY>_<stamp>/days`); the guard's reads book stays in the run folder.
- `run <DAY> publish`: straight into `LAB_DAYS` (what the nightly does; the maker refuses a PRICE that exists); the guard's book in `STATE`.
- `same`: the run's PRICE against `LAB_DAYS`, every file by sha16 (index.json key by key, built_utc left out); `BASELINE.tsv` in the run folder.

Runs only from this folder. Machine paths: `settings/SETTINGS_<MACHINE>.env` (keys in `SETTINGS_EXAMPLE.env`). Outputs only in `OUT` and
`STATE`. Every run checks isolation (no Python step opens a file under `FORBID` outside this folder and its inputs).

## Producers (subfolders)

| producer | part | docs |
|---|---|---|
| PRICE | `PRICE` | `producers/PRICE/` (README, SCOPE, ARCHITECTURE, CHANGELOG) |

PRICE has no producer card and no architecture document yet: rows of `Metric_Register/register/current/MISSING_LOG.tsv`.

## Data it reads (never copied)

- `TARDIS_ROOT/binance-futures/trades_<SYMBOL>_<D-1 and D>.csv.gz`: the trades (rebuilt by the daily build's downloads and feed day).
- `ROSTER_DIR/ROSTER_<Monday of D>.csv`: the week's coins (rebuilt by the daily build's roster step).

## One change from the nightly, by design

The lab guard logs every build read in its reads book. The nightly's book was `team/LAB/reads/READS_LOG_LAB.tsv` in the dev tree; here it is
`<STATE>/LAB/reads/READS_LOG_LAB.tsv` (publish) or the run folder (test), through lab/paths.py's own LAB_TEAM override: an install is read-only.

## Where it lives

- Built in the dev tree: `team/LAYERS/homes/price/` (copies listed in `VENDOR_PLAN.tsv` -> `VENDOR.tsv`, never edited).
- Released `RELEASE_PRICE_V1_1_3.json`; installed read-only `~/volat_release/Metric_Production/price/PRICE_V1_1_3/` (`current`); GitHub
  `Trading/Metric_Production/price/` holds the current release. Proof: `RUN_PROOF.md`, `BASELINE.tsv` (records, not in the release).

## How to change this tool
1. Change only the dev home `team/LAYERS/homes/price`, twin first. Never edit this install or the copies under `tree/`.
2. A copied script: `VENDOR_PLAN.tsv` names its source. Change the source with its owner, then re-copy with `bin/home_v1.py vendor`. A machine path or local patch: `PATCHES_V1.json`.
3. Write a test that fails before the change. Run `bash price.sh check` and `bash price.sh units` as runner jobs.
4. Update this page, the card and `CHANGELOG.md`, then follow skill volat-release.
To add or change a producer, its folder is `producers/<G>/`; follow skill producer-design.
