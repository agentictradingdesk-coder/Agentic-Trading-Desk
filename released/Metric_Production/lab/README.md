# lab (Metric_Production, V1.0)

Edition: LAB_V1_0_3 (pages only; code byte-identical to LAB_V1_0).

The LAB producer tool of the nightly build: parts **LAB** (47 lab readings) and **LABTOP** (4 split top-coin codes) of one lab day, made
by LAB3's maker (`labmaker_day_v6`) with TREE's computation (`tv2/derived_v2`), exactly as the nightly LAB sweep runs them.
Owner of this home: LAYERS. Owners of the copied code: LAB3 (maker), TREE (computation, RSS guard), LAB2/LAB1 (lab3), EDGE1 (percent rules).

## One command

```
bash lab.sh check settings/SETTINGS_MAC_MINI.env
bash lab.sh units settings/SETTINGS_MAC_MINI.env
bash lab.sh run   settings/SETTINGS_MAC_MINI.env <DAY> [publish]
bash lab.sh same  settings/SETTINGS_MAC_MINI.env <run folder>
```

- `run <DAY>` (test): the inputs are linked read-only from `LAB_DAYS` into a new run folder; LAB and LABTOP are written there.
- `run <DAY> publish`: straight into `LAB_DAYS` (what the nightly does; the writer refuses a part that exists).
- `same`: the run's LAB and LABTOP against `LAB_DAYS`: every file by sha16 (index.json key by key, built_utc left out) and every cell
  (LAB3's `cmp_lab_parts_v1`); writes `BASELINE.tsv` in the run folder.

Runs only from this folder. Machine paths: `settings/SETTINGS_<MACHINE>.env` (keys in `SETTINGS_EXAMPLE.env`). Outputs only in `OUT`.
Every run checks isolation: no Python step may open a file under `FORBID` (the dev tree, the GitHub folder) outside this folder and its inputs.

## Producers (subfolders)

| producer | part | docs |
|---|---|---|
| LAB | `LAB` | `producers/LAB/` (README, SCOPE, ARCHITECTURE, CHANGELOG) |
| LABTOP | `LABTOP` | `producers/LABTOP/` |

Neither has a producer card or an architecture document yet: rows of `Metric_Register/register/current/MISSING_LOG.tsv`.

## Data it reads (never copied)

- `LAB_DAYS/day=<D-1>/BASE.<G>`, `LAB_DAYS/day=<D>/BASE.<G>` (a whole split base, every BASE.<G> with index.json) and `LAB_DAYS/day=<D>/PCT`.
- Rebuild: the layer-0 tool (BASE) and the pct tool (PCT) remake them; this tool then remakes LAB and LABTOP.

## Where it lives

- Built in the dev tree: `team/LAYERS/homes/lab/` (copies listed in `VENDOR_PLAN.tsv` -> `VENDOR.tsv`, never edited).
- Released `RELEASE_LAB_V1_0_3.json`; installed read-only `~/volat_release/Metric_Production/lab/LAB_V1_0_3/` (`current`); GitHub
  `Trading/Metric_Production/lab/` holds the current release. Proof: `RUN_PROOF.md`, `BASELINE.tsv` (records, not in the release).

## How to change this tool
1. Change only the dev home `team/LAYERS/homes/lab`, twin first. Never edit this install or the copies under `tree/`.
2. A copied script: `VENDOR_PLAN.tsv` names its source. Change the source with its owner, then re-copy with `bin/home_v1.py vendor`. A machine path or local patch: `PATCHES_V1.json`.
3. Write a test that fails before the change. Run `bash lab.sh check` and `bash lab.sh units` as runner jobs.
4. Update this page, the card and `CHANGELOG.md`, then follow skill volat-release.
To add or change a producer, its folder is `producers/<G>/`; follow skill producer-design.
