# pct: tool card (Metric_Production)

Edition: PCT_V1_5, the name of the one RELEASE json at the top of the home (pct.sh types none) [README.md]. Owner: LAYERS (the nightly); code by EDGE2, LAB1 and LAYERS, copied exactly [README.md].

## Part-day mode (PCT_V1_5, opt-in; the nightly never calls it)
`bash pct.sh partday <settings> <D> <HH> [stage|write|both]` runs the same stage and write on a part day: D may be today (UTC). Guards, all
before any output (exit 2): HH 01..23, the cut D + HH h not in the future; LAB_DAYS and PCT_STAGE must not resolve to the nightly's own roots
(this home's settings/SETTINGS_MAC_MINI.env); LAB_DAYS/day=D must be a real folder (not a link), not inside the nightly's lab days, holding
`PART_DAY.json` whose day is D and cut_hour is HH (a built day never has one). The run folder is `pct_<D>_H<HH>_<mode>_*`; INPUTS.txt and
RESULT.txt name the cut and the marker's sha16. `run` is unchanged: it still refuses today.
Exact commands: `TOOL.json`. Files it writes: `DATA_DICTIONARY.tsv`. Design: `ARCHITECTURE.md` (ARCH_pct.md). Each fact names its source.

## In one line

The percent tables and bands of one built day: part PCT (tables PCT24 of the 32 B groups and PCTX of the six ruled X1 parts) and the
BAND parts (BAND.BASE.<G>, BAND.X1.<G>) [README.md; SCOPE.md].

## Commands (from the install `~/volat_release/Metric_Production/pct/current/`, as runner jobs)

```
bash pct.sh check  settings/SETTINGS_MAC_MINI.env
bash pct.sh units  settings/SETTINGS_MAC_MINI.env
bash pct.sh run    settings/SETTINGS_MAC_MINI.env <D> [stage|write|both]
bash pct.sh same   settings/SETTINGS_MAC_MINI.env <D> <reference lab_days>
bash pct.sh submit settings/SETTINGS_MAC_MINI.env <claim> <D>
```
[README.md "One command"; pct.sh case list lines 185-189]

- `run stage`: PCT24 rows of the 32 B groups into PCT_STAGE/<D> (PAR at once, heaviest first). `write`: PCT and every BAND of D into
  LAB_DAYS/day=<D> (needs the six ruled X1 parts BOOKX, COST, LIQX, POSX, RETX, VOLX and the stage). `both` (default) [pct.sh header].
- `same`: PCT and BAND.* of D against the reference, file by file, into BASELINE.tsv [pct.sh header].
- `submit`: the run as a runner job in QUEUE, named by its allocator claim number [pct.sh header].
- No `dry` command [pct.sh case list]. Days 20260720 to the day before today (UTC) [README.md].

## Settings keys (settings/SETTINGS_EXAMPLE.env; unknown key refused)

PYTHON, LAB_DAYS, PCT_STAGE, OUT, TMP, FORBID, READ_ROOTS, QUIET, PAR, MEM_MB, PCT24_ROOT, PCTX_ROOT, LAB3_ROOT, L0B_ROOT, QUEUE,
MAX_JOB_MIN [pct.sh KEYS]. PAR default 6, MEM_MB default 16000 [pct.sh load_settings].

## Inputs and outputs [README.md "Data it reads and writes"]

- Reads: LAB_DAYS/day=<D>/BASE.<G>, X1.<G> and the same parts of the 30 days before D; PCT_STAGE/<D> (the write).
- Writes: LAB_DAYS/day=<D>/PCT and BAND.*; PCT_STAGE/<D>/PCT24.<G>.arrow; OUT run folders and PCT_LEDGER_V1.tsv.

## Exit codes [pct.sh header]

0 done; 2 refused before any output; 3 a step or a check failed.

## How to test

- `bash pct.sh units S` (runner job): the split-day tests S1-S7 on pct_day_v3 (tests/test_pct_split_v3.py), pct_day_v3's own tests P1-P7
  (tree/team/LAYERS/scripts/pct_v2/test_pct_day_v3.py), tests/test_pct_entry_v1.py, tests/test_home_kit_v1.py [README.md; tests/].
- Proof: a day rebuilt into a test root equals the nightly's PCT and BAND parts file by file (BASELINE.tsv), ISOLATION OK [SCOPE.md].

## How to change it safely

Full steps: `team/LAYERS/notes/final_v1/PLAYBOOK_LAYERS.md` section 2. In short [AGENTS_Metric_Production.md laws; RULINGS_V1 17, 20-26]:
1. Every command is a runner job on the Mac, id from `python3 ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/tools/job_alloc.py claim LAYERS 1`.
2. Tests first on planted data; a new test must fail on the old code.
3. Twin before every edit: `cp -n <file> <file>.pre_LAYERS_<UTC stamp>`. Never delete: `mv -n` aside.
4. Never edit `tree/` or a vendored `bin/` copy. Fix the dev source (a closed seat's file: a NEW LAYERS edition beside it, ruling 24),
   then `python3 -B bin/home_v1.py vendor <FX> --update` (home_v1.py docstring). PATCHES_V1.json holds path constants only (ruling 3).
5. pyright 0 on changed .py files (receipt `team/LAYERS/receipts/pyright_<tool>_<stage>/`), mutants on changed files, full units once.
6. Release: `python3 -B bin/home_v1.py release <NAME>`, install HELD, ONE job from the install, trial runs, then GitHub, then current.

## Known traps

- A day already holding PCT is not written again (the makers' own rule) [README.md].
- To rebuild a lost day: run layer0 and x1_chains for it first, then `pct.sh run <D>` [README.md].
- `same` calls bin/same_parts_v1.py (pct.sh line 164), which leaves out built_utc and code_sha16 only, while RULINGS_V1 23 says every
  home vendors cmp_parts_v2 [pct.sh header; RULINGS_V1 23]. Prove PCT and BAND parts with cmp_parts_v2 by hand until `same` moves.
- cmp_parts_v1 said EQUAL on a changed PCT table; use v2 [RULINGS_V1 23].
- QUIET is still a key here; the install settings say QUIET=2330-0015 and QUEUE=...Q_V4 [pct.sh KEYS; AGENTS_Metric_Production.md traps].
- The kit's python check pins no polars, which pct imports [ARCH_pct.md section 19].

## OPEN

- OPEN: when `same` moves to cmp_parts_v2 (AGENTS_Metric_Production.md OPEN 4).
- OPEN: a test mode of `run` that never writes LAB_DAYS (AGENTS_Metric_Production.md OPEN 3).
- OPEN: ARCH_pct.md section 19 Q1-Q3 (stage summaries, empty BAND parts, Arrow stage files).

## How to change it
The steps are in `README.md`, "How to change this tool".
