# layer0 (Metric_Production, V1.2)

Edition: LAYER0_V1_2_4 (code: the raw check names a coin only on the days its week roster holds it; see CHANGELOG).

Layer 0 of the nightly build: the 38 layer-0 producers (`producers/LIST.txt`: A1 ... Z3; V1.2: Y3 dropped with the engine's fires) build one day's `BASE.<G>` and `TAIL.<G>` parts
from the year root's packs and the feed, through the one command `run_day` (year mode) and the day build's pool; the day is then published
into the lab days. Owner: LAYERS. One tool, one copy of the code, one subfolder per producer.

| folder / file | what |
|---|---|
| `layer0.sh` | the one command: `check`, `units`, `run` (the nightly chain pass), `remake` (re-make a published day, test or real), `compare` |
| `producers/<G>/` | each producer: its card, README (edition, settings, driver in force), SCOPE (its readings), ARCHITECTURE, CHANGELOG |
| `tree/` | every script and table the build runs, copied from the dev tree at the same relative path (`VENDOR_PLAN.tsv` -> `VENDOR.tsv`) |
| `bin/` | this home's own scripts (the chain plan, the union receipt check, the plan and doc makers) and the home kit |
| `settings/` | `SETTINGS_EXAMPLE.env` (every key) and this machine's `SETTINGS_MAC_MINI.env` |

```
bash layer0.sh check   settings/SETTINGS_MAC_MINI.env
bash layer0.sh units   settings/SETTINGS_MAC_MINI.env
bash layer0.sh run     settings/SETTINGS_MAC_MINI.env <J> <CAP> [NPASS] [SWAP_LOG] [GAPS]
bash layer0.sh remake  settings/SETTINGS_MAC_MINI.env <J> <DAY> <TAG r<n>> test|test-noaside|real [G,G,..]
bash layer0.sh compare settings/SETTINGS_MAC_MINI.env <J>
```

`run` is what the nightly job calls (the daily build supervisor files it); GAPS = `<file>@<its sha16>`: the coin files of the
window that neither feed root holds, built as holes (the supervisor's RAWCHECK repair), passed to run_day as `--year-raw-gaps`; the file
lives outside this home and outside FORBID. A signal (the runner's stop or watchdog) stops run_day and the pool: exit 9, 'STOPPED by a signal'.

One producer alone: `remake ... <DAY> <TAG> test-noaside <G>` builds only G into a test root (on the day's packs as they are) and
compares it with the version in force; `test` first sets aside the day's filled raw copies and packs so they are made again.

Runs only from this folder (or its install `~/volat_release/Metric_Production/layer0/<RELEASE>/`); no Python step and no pool member may
open a file under `FORBID` (the dev tree, the GitHub folder) outside this folder: the home kit's hook on every step, run_day's own trace
(`--trace`, `audit_l0`) on every member; a run ends `ISOLATION OK` or `FAILED`.

## Data it reads and writes (never copied; paths in the settings)

`YEAR_ROOT` (packs, build_raw, l0b, YEAR_DAYS.tsv: read and written), `TARDIS` (the feed union, read), `ROSTERS` (read), `LAB_DAYS`
(read; written by a publish), `L0_STAGE` (written), `SCRATCH` and `RUNS` (run_day's work and run folders), `NEWS_MANIFEST` (the
chain plan's news guard; V1.2: no fire guard, no FIRES_DIR), `FOR_ROOT` (the members' forensics root: the year rosters and the engine's files).

## How to change this tool
1. Change only the dev home `team/LAYERS/homes/layer0`, twin first. Never edit this install or the copies under `tree/`.
2. A copied script: `VENDOR_PLAN.tsv` names its source. Change the source with its owner, then re-copy with `bin/home_v1.py vendor`. A machine path or local patch: `PATCHES_V1.json`.
3. Write a test that fails before the change. Run `bash layer0.sh check` and `bash layer0.sh units` as runner jobs.
4. Update this page, the card and `CHANGELOG.md`, then follow skill volat-release.
To add or change a producer, its folder is `producers/<G>/` and the list is `producers/LIST.txt`; follow skill producer-design.
