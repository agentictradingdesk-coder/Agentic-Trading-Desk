# CHANGELOG: x1_chains (Metric_Production)

- X1_CHAINS_V1_0_6 (27 Nov 2026, LAYERS; coordinator 17:22Z): units' flowx_accept fixture: the refused 12 Mar RAWCHECK (1e1216172bd0dc47) left with the 17 Nov WORK/X1_FLOWX/_failed cleanup, so every edition's units failed; when it is gone the units now use tests/fixtures/RAWCHECK_X1_20260312_FLOWX_day.tsv (08233484ac90a944, the same day's RAWCHECK from WORK/X1_FLOWX/day=20260312: test_flowx_accept_v1 17 of 17, 10 of 10 plants on it). Code otherwise X1_CHAINS_V1_0_5.
- X1_CHAINS_V1_0_5 (27 Nov 2026, LAYERS; the owner via LIVE4 (continuous live day, PLAN_CONTINUOUS_LIVE_DAY_V1): the nightly becomes gap fill only; coordinator brief 27 Nov 2026 16:06Z): the opt-in part-day mode (`partday`, see README); the default path and every nightly command unchanged (byte proof in team/LAYERS/notes/partday_v1).
- X1_CHAINS_V1_0_4 (3 Nov 2026, LAYERS; released by RELEASE; SCOUT PASS 03:28Z): addon_day_v3 drops D-1 tail rows of coins that left D's roster before the write (20261102: BONK, OP; every X1 group refused). A coin's carried rows end the day it leaves. Not yet proven on a real day.
- X1_CHAINS_V1_0_3 (2 Nov 2026, RELEASE): pages only, how to change this tool; code byte-identical to X1_CHAINS_V1_0_2.
- X1_CHAINS_V1_0_2 (2 Nov 2026, RELEASE): pages only after a fresh-agent test: edition names and paths; code byte-identical to X1_CHAINS_V1_0_1.
- X1_CHAINS_V1_0_1 (2 Nov 2026, RELEASE): pages only, code byte-identical to X1_CHAINS_V1_0.
## V1.0 (LAYERS, 30 Oct 2026)
- First release as one home (H1-H21): the nightly X1 chains run from this home with one settings file, either here (`run`) or as the
  nightly's runner jobs (`file`). The code is unchanged (copies); LAYERS' chains_v10 and addon_day_v3 take every machine value from the
  settings (PATCHES_V1.json); receipts go to the settings' RECEIPTS, not the code tree.
- `units` checks the jobs the tool files (bin/dryfile_check_v1.py, dry): the home's x1_env.sh sourced first, FX this tree, nothing
  under the settings' FORBID roots outside the home and the roots the settings name, no machine python, the traps on this tree's
  chains_v10, VOLAT_AGGTRADES for FLOWX only, no forbidden verb.
- Isolation (x1_env.sh) allows the home, the settings file and every root it names, the runner's lanes included.
- lab3's writer checks every X1 part's rows against the register V1: `tree/team/LAB3/METRICS_V1.tsv` is copied (write.py reads
  it by a path relative to itself; found by the first dev rebuild).
- `run`: FLOWX's accept loop stops when a day accepted earlier in the run fails again (another failure, named; FAILED.json kept).
- `same` (bin/same_parts_v1.py, from the pct home): data files by sha16; index.json by key, built_utc and the code map as INFO; an
  input entry naming a part of the same day rebuilt in the run follows that part's new index.
