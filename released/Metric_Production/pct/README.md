# pct (Metric_Production)

Edition: PCT_V1_5 (the part-day mode, opt-in; the default path unchanged, proven byte for byte; before: PCT_V1_4 (pages only; code byte-identical to PCT_V1_2).).

## Part-day mode (PCT_V1_5, opt-in; the nightly never calls it)
`bash pct.sh partday <settings> <D> <HH> [stage|write|both]` runs the same stage and write on a part day: D may be today (UTC). Guards, all
before any output (exit 2): HH 01..23, the cut D + HH h not in the future; LAB_DAYS and PCT_STAGE must not resolve to the nightly's own roots
(this home's settings/SETTINGS_MAC_MINI.env); LAB_DAYS/day=D must be a real folder (not a link), not inside the nightly's lab days, holding
`PART_DAY.json` whose day is D and cut_hour is HH (a built day never has one). The run folder is `pct_<D>_H<HH>_<mode>_*`; INPUTS.txt and
RESULT.txt name the cut and the marker's sha16. `run` is unchanged: it still refuses today.

Its version is the name of the one `RELEASE_PCT_V<x>_<y>.json` at the top of this folder, whose `"name"` must say the same
(register's `release_of`, copied: `pct.sh` types none; two jsons, none, or a json naming another edition: refused); `check` prints
it, and every run's ledger START row and INPUTS.txt name it with the json's sha16. Each run gets a new folder in OUT named to the
second and the process id, made by a plain mkdir (never shared).

The percent tables and bands of one built day. Producers (each has its folder in `producers/`):

| producer | parts it writes on day D |
|---|---|
| `PCT` | `PCT`: table PCT24 (the 32 B groups' readings; V1.1: Y3 out, windows 14 and 30 days) and table PCTX (the six ruled X1 parts) |
| `BAND` | `BAND.BASE.<G>` for every BASE.<G> part of D, `BAND.X1.<G>` for every ruled X1 part of D |

Owner of this tool: LAYERS (the nightly). The code is EDGE2's, LAB1's and LAYERS' (copied exactly under `tree/`, never edited; the four
machine paths it named come from the settings, `PATCHES_V1.json`).

## One command

```
bash pct.sh check  settings/SETTINGS_MAC_MINI.env
bash pct.sh units  settings/SETTINGS_MAC_MINI.env
bash pct.sh run    settings/SETTINGS_MAC_MINI.env <D> [stage|write|both]
bash pct.sh same   settings/SETTINGS_MAC_MINI.env <D> <reference lab_days>
bash pct.sh submit settings/SETTINGS_MAC_MINI.env <claim> <D>
```

`units` (P1) tests the code the night runs: the split-day tests S1 to S7 and their plants on `pct_day_v3` (`tests/test_pct_split_v3.py`,
which uses the vendored `test_pct_v2_split.py` as it is) and `pct_day_v3`'s own tests P1 to P7 (`tree/team/LAYERS/scripts/pct_v2/test_pct_day_v3.py`,
an exact copy beside its subject); `pct_day_v2` stays in `tree/` as their reference.

`run` is the nightly's PCT stage and write (file_pct_v6): the stage writes `PCT_STAGE/<D>/PCT24.<G>.arrow` for the 32 B groups (V1.1: Y3 dropped with the engine's fires; PAR at
once, the heaviest first), the write needs the six ruled X1 parts (BOOKX, COST, LIQX, POSX, RETX, VOLX) of D and writes PCT and every BAND
of D into `LAB_DAYS/day=<D>`. Each step runs under TREE's RSS guard at MEM_MB. A day already holding PCT is not written again (the
makers' own rule). Days 20260720 to the day before today (UTC) only.

## Data it reads and writes (never copied)

- `LAB_DAYS/day=<D>/BASE.<G>`, `X1.<G>` and the same parts of the 30 days before D (read); `PCT`, `BAND.*` of D (written).
- `PCT_STAGE/<D>/` (written by the stage, read by the write).
- To rebuild a lost day: run the layer-0 and X1 tools for it first, then `pct.sh run <D>`.

## Where it lives

- Built in the dev tree: `team/LAYERS/homes/pct/` (copies in `VENDOR_PLAN.tsv` -> `VENDOR.tsv`).
- Release `RELEASE_PCT_V1_0.json` -> installed read-only `~/volat_release/Metric_Production/pct/PCT_V1_0/` (`current` -> it) -> GitHub
  `Trading/Metric_Production/pct/`. Proof: `RUN_PROOF.md`, `BASELINE.tsv` (28 Oct rebuilt from the install, file by file).

## How to change this tool
1. Change only the dev home `team/LAYERS/homes/pct`, twin first. Never edit this install or the copies under `tree/`.
2. A copied script: `VENDOR_PLAN.tsv` names its source. Change the source with its owner, then re-copy with `bin/home_v1.py vendor`. A machine path or local patch: `PATCHES_V1.json`.
3. Write a test that fails before the change. Run `bash pct.sh check` and `bash pct.sh units` as runner jobs.
4. Update this page, the card and `CHANGELOG.md`, then follow skill volat-release.
To add or change a producer, its folder is `producers/<G>/`; follow skill producer-design.
