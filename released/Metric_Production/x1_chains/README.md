# x1_chains (Metric_Production, V1.0)

Edition: X1_CHAINS_V1_0_6 (the part-day mode, opt-in; the default path unchanged, proven byte for byte; before: X1_CHAINS_V1_0_4 (drop_left_coins in addon_day_v3; everything else as X1_CHAINS_V1_0_4).).

## Part-day mode (from X1_CHAINS_V1_0_5, opt-in; the nightly never calls it)
`bash x1_chains.sh partday <settings> <D> <HH> [chains]` runs the chains on a part day: D may be today (UTC). Guards, all before any output
(exit 2): HH 01..23, the cut not in the future; LAB_DAYS, WORK, RECEIPTS, R6 and PACKS must not resolve to the nightly's own roots (this
home's settings/SETTINGS_MAC_MINI.env); LAB_DAYS/day=D a real folder, not inside the nightly's lab days, holding `PART_DAY.json` {day: D,
cut_hour: HH}. The chains carry state day to day in WORK/X1_<chain>: the part day's WORK must hold a copy of D-1's carry (the caller makes
it; never the nightly's WORK). TARDIS should be the part day's feed root (feed_day partday). The run folder is `x1_<D>_H<HH>_*`; INPUTS.txt
and RESULT.txt name the cut. `run` is unchanged: it still refuses today.

The add-on (X1) producers of the nightly build. Producers (each has its folder in `producers/`, with its card and its readings' cards):

| producer | part on day D | chain (state root WORK/X1_<chain>) | how it runs |
|---|---|---|---|
| `BOOKX`, `COST`, `VOLX` | `X1.BOOKX`, `X1.COST`, `X1.VOLX` | COMBO3 | split: plan, 13 a parts, b |
| `POSX` | `X1.POSX` | POSX1 | split; before FLOWX (LAB1 22:30:29Z) |
| `FLOWX` | `X1.FLOWX` | FLOWX | split; b loops through flowx_accept (LAB1 rule (a)) |
| `LIQX` | `X1.LIQX` | LIQX | light: one addon_day call a day |
| `RETX` | `X1.RETX` | RETX | light |

Owner of this tool: LAYERS (the nightly). The producers' files are EDGE1's, PB3's and PB5's; the readers and core modules LAB2's and
EDGE2's (pinned by addon_day_v3: copied exactly under `tree/`, never edited). Only LAYERS' chains_v10 and addon_day_v3 are patched: every
machine value comes from the settings (`PATCHES_V1.json`), and every job chains_v10 files sources this home's `bin/x1_env.sh` first.

## One command

```
bash x1_chains.sh check  settings/SETTINGS_MAC_MINI.env
bash x1_chains.sh units  settings/SETTINGS_MAC_MINI.env
bash x1_chains.sh run    settings/SETTINGS_MAC_MINI.env <D> [COMBO3,LIQX,RETX,POSX1,FLOWX]
bash x1_chains.sh file   settings/SETTINGS_MAC_MINI.env plan COMBO3 <D> <D> --tardis <root> --quota 3     (the nightly way)
bash x1_chains.sh same   settings/SETTINGS_MAC_MINI.env <D> <reference lab_days>
bash x1_chains.sh submit settings/SETTINGS_MAC_MINI.env <claim> <D> [chains]
```

`run` runs the chains of one day here, without the runner, with the same commands and arguments as the jobs (bin/x1_run_v1.py reads
them from the tool's chains_v10). `file` is the nightly's way: chains_v10 files the plan, a and b jobs over the runner's lanes; each
job runs this home's code. Days 20260720 to the day before today (UTC).

## Data it reads and writes (never copied)

- `LAB_DAYS/day=<D>`: BASE.<G> (read), X1.<G> of D (written), X1 parts of earlier days (read).
- `WORK/X1_<chain>`: each chain's state by day (day=<D> manifests, raw checks and seals; carry, stats, fit, tail; tmp_split; raw).
- The feed roots (TARDIS, TARDIS_UNION, AGGTRADES, METRICS, DERIBIT, STORE), the rosters (ROSTERS), RUN6's seed (R6).
- Tables copied with the code: the register V1 (`tree/team/LAB3/METRICS_V1.tsv`, lab3's writer checks each X1 part against it).
- To rebuild a lost day D: its state of D-1 must be in WORK; then `run D`.

## Where it lives

- Built in the dev tree: `team/LAYERS/homes/x1_chains/` (copies in `VENDOR_PLAN.tsv` -> `VENDOR.tsv`).
- Release `RELEASE_X1_CHAINS_V1_0_4.json` -> installed read-only `~/volat_release/Metric_Production/x1_chains/X1_CHAINS_V1_0_4/`
  (`current` -> it) -> GitHub `Trading/Metric_Production/x1_chains/`. Proof: `RUN_PROOF.md`, `BASELINE.tsv`.

## How to change this tool
1. Change only the dev home `team/LAYERS/homes/x1_chains`, twin first. Never edit this install or the copies under `tree/`.
2. A copied script: `VENDOR_PLAN.tsv` names its source. Change the source with its owner, then re-copy with `bin/home_v1.py vendor`. A machine path or local patch: `PATCHES_V1.json`.
3. Write a test that fails before the change. Run `bash x1_chains.sh check` and `bash x1_chains.sh units` as runner jobs.
4. Update this page, the card and `CHANGELOG.md`, then follow skill volat-release.
To add or change a producer, its folder is `producers/<G>/`; follow skill producer-design.
