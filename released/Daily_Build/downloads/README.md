# downloads (Daily_Build, V1.0.2)

Edition: DOWNLOADS_V1_0_5 (pages only; code byte-identical to DOWNLOADS_V1_0_2).

The downloads of the nightly build, in its three steps, each exactly as its nightly job runs it (the jobs dlinv, pull_g_m and pull_f):

| Step | Question it answers | Scripts (in `tree/`) |
|---|---|---|
| `inventory` | which raw files day D needs that are not on the drives (data seller, DVOL, aggTrades, metrics, the trades fill, news)? Read only, exact paths, nothing downloaded | LAYERS' inv_dl_v1 (+ the raw roll v5, ARCH's year_manifests_v1, the year roster, the known news gaps, data seller' exchange details) |
| `pull_gm` | place the aggTrades and metrics zips the inventory names (Binance's public daily files) | LAYERS' vision_fetch_v1 |
| `pull_f` | place the trades fill's Binance files the inventory names, then the BTC DVOL of D | JUDGE's extcheck_fetch_v1, JUDGE's dvol_pull |

a rule of the owner: every tool runs from the release folder alone; stage 2 of the nightly's switch to the installs
(`team/LAYERS/notes/stage2_v1/PLAN_STAGE2_V1.md`). Owner LAYERS; the copied scripts' owners are named in `VENDOR_PLAN.tsv`.

## Commands (from the install: `cd ~/volat_release/Daily_Build/downloads/current`; S = `settings/SETTINGS_MAC_MINI.env`)

| Command | What it does |
|---|---|
| `bash downloads.sh check S` | settings, the stores, the gate, curl, the curlrc, fingerprints, path scan |
| `bash downloads.sh units S` | the home kit's tests, inv_dl_v1's 31 units, vision_fetch_v1's units, this entry's tests T1-T16 and T6b (no network) |
| `bash downloads.sh inventory S <D> [<name>]` | the inventory of D into OUT/<name> (refused if it exists; default inventory_<D>_<stamp>_<pid>): its units first, then `out/` (MANIFEST_T.csv, NEED_D/G/M/F/N.tsv, SUMMARY.tsv) |
| `bash downloads.sh pull_gm S <D> <inventory run folder> [<run folder>]` | units, the feed gate, aggTrades into AGG_OUT, metrics into METRICS_OUT |
| `bash downloads.sh pull_f S <D> <inventory run folder> [<run folder>]` | the feed gate, the F_OUT floor, the E5 window end, the trades fill into F_OUT; the DVOL of D into DVOL_ROOT |

The inventory's RESULT.txt ends with one fixed line: `RUN <D> OK` or `RUN <D> FAILED rc <n>` (the line before it says what happened).
A pull refuses (2) an inventory folder whose RESULT.txt does not end `RUN <D> OK`; the chain files a pull when that line is there
(its gate: `grep:OUT/<name>/RESULT.txt:RUN <D> OK`). A pull's RESULT.txt ends `RUN <D> rc <r> | ...`; the exit codes are the nightly jobs'.

## Data (never copied here)

- Read: SELLER (exact paths only, never listed), LIVE_ROSTERS (LIVE4's weekly lists), NEWS_MANIFEST, AGG, METRICS, EXTCHECK roots, the
  feed gate STOPS/BACKFILL_GATE.txt (RECORDER_STATE.txt beside it decides when there).
- Written: AGG_OUT, METRICS_OUT, F_OUT (new files only: a file there is skipped, never written over), DVOL_ROOT/deribit and its
  _receipts; the run folders and `DOWNLOADS_LEDGER_V1.tsv` in OUT; temp files in TMP.
- Network (the owner's yes for the daily build, 20 and 22 Oct): data.binance.vision, fapi.binance.com, www.deribit.com; 1,500 KB/s a
  transfer by `curlrc/.curlrc` (JUDGE's, copied from work_JUDGE/fill/curlrc, sha16 2b1ad453f0c5172c).

## Where it lives

- Built in the dev tree: `team/LAYERS/homes/downloads/` (copies listed in `VENDOR_PLAN.tsv` -> `VENDOR.tsv`, never edited here).
- Released: `RELEASE_DOWNLOADS_V1_0_5.json` -> GitHub `Trading/Daily_Build/downloads/` (the owner commits).
- Installed read-only: `~/volat_release/Daily_Build/downloads/DOWNLOADS_V1_0_5/`, pointer `current`. The nightly calls `current`.

## How to change this tool
1. Change only the dev home `team/LAYERS/homes/downloads`, twin first. Never edit this install or the copies under `tree/`.
2. A copied script: `VENDOR_PLAN.tsv` names its source. Change the source with its owner, then re-copy with `bin/home_v1.py vendor`. A machine path or local patch: `PATCHES_V1.json`.
3. Write a test that fails before the change. Run `bash downloads.sh check` and `bash downloads.sh units` as runner jobs.
4. Update this page, the card and `CHANGELOG.md`, then follow skill volat-release.
