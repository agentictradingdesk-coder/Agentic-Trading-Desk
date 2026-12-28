# roster (Daily_Build, V1.0)

Edition: ROSTER_V1_0_3 (pages only; code byte-identical to ROSTER_V1_0).

The weekly roster tool of the nightly build: **the week's two rosters of Monday M**, made by LAYERS' roster_week_v3 exactly as the
nightly's weekly roster job runs it (team/LAYERS/jobs/roster_v3/ROSTER_WEEK_V3.job.sh):
1. the **build roster** `BUILD_DIR/ROSTER_<M>.csv` (rosters_y4): roster rule V2 plus the owner's drops, from the week before and LIVE4's
   weekly live lists (the feed day, price, layer 0 and the replay read it);
2. the **year roster** `YEAR_DIR/ROSTER_<M>.csv` (the year root): the week before's rows, less the owner's drops in force on M (A6, E2,
   the day check and LIVE4's shadow read it).
Each file is written once; a file already there is ALREADY (a written week never changes). Owner of this home and of the copied code: LAYERS.
Stage 2 of the nightly's switch to the installs (team/LAYERS/notes/stage2_v1/PLAN_STAGE2_V1.md).

## One command

```
bash roster.sh check settings/SETTINGS_MAC_MINI.env
bash roster.sh units settings/SETTINGS_MAC_MINI.env
bash roster.sh run   settings/SETTINGS_MAC_MINI.env <Monday> [publish]
bash roster.sh same  settings/SETTINGS_MAC_MINI.env <run folder>
```

- `run <M>` (test): both rosters into a new run folder `OUT/roster_<M>_<stamp>_<pid>/` (its `build/` and `year/`, the week before copied
  in); `BUILD_DIR` and `YEAR_DIR` are never written.
- `run <M> publish`: straight into `BUILD_DIR` and `YEAR_DIR` (what the nightly does).
- `same`: the run's two files against `BUILD_DIR` and `YEAR_DIR`, byte for byte.
- Exit: 0 `RUN <M> PASS`; 4 `WAIT` (LIVE4's live list of M is not there yet: run again later); 3 a step or a check failed; 2 refused.

Runs only from this folder. Machine paths: `settings/SETTINGS_<MACHINE>.env` (keys in `SETTINGS_EXAMPLE.env`). Outputs only in `OUT`
(run folders, the ledger `ROSTER_LEDGER_V1.tsv`) and, with publish, the two roster files. Every run checks isolation (no Python step opens a
file under `FORBID` outside this folder and its named inputs; LIVE4's live lists sit under the dev tree: data, named in the settings).

## Data it reads (never copied)

- `BUILD_DIR/ROSTER_<M-7>.csv` and `YEAR_DIR/ROSTER_<M-7>.csv`: the week before.
- `LIVE_DIR/ROSTER_<week>.csv`: LIVE4's weekly live lists (every week since 5 Oct; the rule's history).

## Where it lives

- Built in the dev tree: `team/LAYERS/homes/roster/` (copies listed in `VENDOR_PLAN.tsv` -> `VENDOR.tsv`, never edited).
- Released `RELEASE_ROSTER_V1_0_3.json`; installed read-only `~/volat_release/Daily_Build/roster/ROSTER_V1_0_3/` (`current`); GitHub
  `Trading/Daily_Build/roster/` holds the current release. Proof: `RUN_PROOF.md`, `BASELINE.tsv` (records, not in the release).

## How to change this tool
1. Change only the dev home `team/LAYERS/homes/roster`, twin first. Never edit this install or the copies under `tree/`.
2. A copied script: `VENDOR_PLAN.tsv` names its source. Change the source with its owner, then re-copy with `bin/home_v1.py vendor`. A machine path or local patch: `PATCHES_V1.json`.
3. Write a test that fails before the change. Run `bash roster.sh check` and `bash roster.sh units` as runner jobs.
4. Update this page, the card and `CHANGELOG.md`, then follow skill volat-release.
