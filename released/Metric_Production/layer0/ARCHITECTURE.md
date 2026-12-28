# ARCHITECTURE: layer0 (Metric_Production V1.2)

```
layer0.sh run|remake  (settings: YEAR_ROOT, TARDIS, ROSTERS, LAB_DAYS, L0_STAGE, SCRATCH, RUNS, FOR_ROOT, ...)
  | home_v1 check (every copy at its sha16) -> units (run_day_v48, pack_roll, year_isolation, l0h trace, raw_roll, premark, remake_aside)
  | run: bin/chain_plan_v1.py (the year's record -> A..B, prepared to P; the news guard; V1.2: "" as its fire folder, so no fire guard) -> bin/union_cover_v1.py (the feed receipt)
  |      [GAPS <file>@<sha16>: checked first (outside this home and FORBID), passed as --year-raw-gaps: the window's holes, V1.1]
  | remake: tree/.../remake_aside_v1.py (test: a test root with D-1's TAIL; real: the published parts set aside)
  v
tree/team/LAYERS/scripts/onecmd_v1/run_day_v48.py  --layers 0 --year YEAR_ROOT --l0-home tree/testbed/value_audit/code/L0_y52f11 --trace
  | pack roll, fill keys, year order, raw check (the raw of D), READY (the producers' inputs), PACK PROBE
  | the day build's pool (L0_y52f11/value_audit/code/day_build_v58.py poolrun): 38 members (V1.2: Y3 out), each its edition and driver, at most
  |   CORES cores and the memory budget; every member writes BASE.<G>/TAIL.<G> into the stage (team/YEARBUILD l0b_write_v3, DB2_DIRECT)
  | close and verdict per day (YEAR_DAYS.tsv row: PASS / TEST / FAIL); remake: REMAKE_COMPARE.tsv against the version in force
  v
a signal while run_day runs (V1.1): run_day and the pool's members stopped, exit 9 'STOPPED by a signal'
publish (tree/team/YEARBUILD/code/l0_close_direct_v1.py publish): the day's parts from the stage into LAB_DAYS in one move each
```

Code paths: the copies under `tree/` keep the dev tree's layout; `run_day_v48` (and the other copies PATCHES_V1.json lists) take their
code root from `L0_FX` (= this home's `tree/`) and the scratch root from `L0_SCRATCH`, which layer0.sh exports; nothing else is changed.
Isolation: the home kit's hook (`bin/isolation/sitecustomize.py`) on every Python step layer0.sh starts; run_day's own trace
(`tree/team/LAYERS/scripts/home_v1/l0h_trace_v4`) on every pool member (`audit_l0/open_<pid>.tsv`), read at the end: no open under FORBID
outside this home.
