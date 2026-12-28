# team/LAB3/code/lab: the lab engine package (`lab`)

Home of the engine that answers lab asks: it reads built values, finds the moments a condition holds, trades them, and grades the
result. Kanban 6.25 (TREE writes, EDGE1 signs). Facts below were read from the files on 2026-10-20 ~07:55Z (each module's first
docstring line, sha8 of the live file); BASELINE.tsv in this folder is the record of what landed and who passed it.

## How it is run
- **Live path (the serve door):** `team/LAB3/code/serve/serve_loop_v1.py` with config `cfg_lab_spool_v14a/b.json` →
  `engine_config.open_engine` → `grid_view.GridView` (the config's `engine.grid`), prices from `prices_ed9` (the config's
  `prices_root`), the day cache in `cache_root` (see `team/LAB3/code/serve/README.md`; TREE's READERS_621_INVENTORY_V1 bf9338ac).
  The ask then runs through the engine core modules below (warm, detect, strategy, trades).
- **Tests:** `tests/` (106 files, unit tests on planted fixtures first, rule 0.4b). The suites run as J26976 ran them, from a
  runner job (never on WDBLACK): `cd team/LAB3/code && PYTHONPATH=$PWD ${HOME_DIR}/dev/venvs/analyst/bin/python3 -B -m unittest
  lab.tests.test_detect` (and `lab.tests.test_warm`, `lab.tests.test_strategy`, `lab.tests.test_trades`, ...).
- **Moving (kanban 6.13, 6.16):** the engine will read values and prices only through `lab3.days` (one format, one reader,
  ARCH 14 rev 21b); 6.16 adds the 30 s and 5 s clocks (EDGE1's DESIGN_6_16_V1). LANDED 20 Oct 6.13: a config {"lab_days": <root>,
  "prices": <root>, "prices_impl": "days"} opens the engine on lab_days (days_view, days_prices); the door still runs cfg v14 (grids,
  prices_ed9) until P3 to P5 pass and door v15 is switched (TREE). Tests: TREE proposals/engine_613/tests (days_view v2, engine_config v2,
  dv_scope_bed v1, dv_owner v1).

## Presence (6.22)
A coin not listed on a day is UNKNOWN there at every node, broadcast and lag included (6.22, `detect.py` e6fd0990, landed
20 Oct 07:36:53Z). A stale cell (a value with a reason) is unknown too: known = v finite and e == 0 (6.16 design V2).

## Modules (owner from the module's own docstring)
| group | modules (owner) |
|---|---|
| engine core, live | `engine_config` d8388f73 (+ lab_days root, prices_impl 'days'; TREE 6.13), `grid_view` ec168063, `warm` f8b0e1df, `detect` 50c487f4, `strategy` 308737ba, `trades` b28561ab, `watch` 1f9ef671, `search` e247db06 (all EDGE1) |
| lab_days readers (6.13, TREE) | `days_view` b7e47206 (GridView's interface on lab3.days: the minute ends of 5 s and 30 s codes, METRICS scope rows copied to every coin, band p via lab3.tb, ROWS refused), `days_prices` 965e20b9 (BED: prices_ed9 on the PRICE part) |
| prices | `prices_ed9` a3ad41e6 (TREE, let in by EDGE1, live in v14), `prices` 5f6fc479 (EDGE1, ed. 8), `prices_ed8` 5800e225 (TREE) |
| question engine and cards | `engine` 89b13f2d, `wiring`, `when`, `where`, `way`, `timing`, `path`, `pathreader`, `settle`, `exits`, `dose`, `daily`, `against`, `parent`, `reverse`, `fires`, `book`, `claimfile`, `ledger`, `registry`, `hide`, `null_test`, `nullbank`, `power_test`, `fastband`, `fastkeys`, `u1_engine` (EDGE1); `against_fast`, `pin` (TREE) |
| builders of the old minute tables | `build_minute`, `build_minute_fast`, `manifest`, `schema`, `asof`, `c1v`, `diff_c1`, `sp7` (TREE); `build_price`, `build_price_state`, `build_pricex`, `build_events`, `derived` (EDGE2); `build_next`, `build_ladder` (EDGE1) |
| checks of built days | `check_minute`, `check_minute_sample` (TREE); `check_price_r2`, `_v2`, `_v3` (EDGE2) |
| guard and periods | `guard`, `periods_v3` (EDGE1); `guard_v5`, `periods_v5` (TREE); `guard_v6` (TREE, N9 20 Oct: build opens every calendar day to today, look and card as v5; `guard_v5.lab_guard()` returns it) |
| the % tables | `pct_read_v2`, `pct_rule_v2` (EDGE1); `pct_read_v3`, `test_pct_read_v3` (EDGE2); `fifths_rule_v2` (CLK draft) |
| desk, client, roots | `desk`, `client`, `cloudcopy`, `paths`, `env` (TREE) |

`store/` is the old minute-table store package; `__pycache__/` is Python's.

## Data tables in this folder
`READINGS_V1.tsv`, `READINGS_V2.tsv`, `READINGS_PRICEX_V1.tsv` (the lab readings), `REASONS_V1..V4.tsv` and
`REASON_GRADES_V2/V3.tsv` (empty reasons and their grades), `PCT_ADDON_RULES_*` (the % add-on rules by seat and edition),
`OFFICIAL_RULES_V1.tsv`, `LAB_ROOTS_V1.tsv` (the roots), `BASELINE.tsv` (what landed, with its PASS lines).

## Rules for changing anything here
- Twin before every edit (`mv -n f f.pre_<SEAT>_<UTC>`), then the new file; never overwrite, never delete.
- Tests first on planted fixtures, mutants killed; two reviewers (never the builder) before landing; a BASELINE.tsv row the same
  day, and MAP_ADD/REGISTER_ADD rows for a new tool.
- Many files here carry `.pre_*` twins: they are history, not live code. The live file is the one without a suffix.
- Values and prices: written only by `lab3.write`, read only by `lab3.days` once 6.13 lands; no new reader of any other root.

## Clocks (6.16)
The engine reads each value at its own clock, 5 s, 30 s or 1 min (`detect.py` 50c487f4, landed 20 Oct 09:29:04Z, EDGE1; design
team/BED/seats/EDGE1/proposals/lab_6_16/DESIGN_6_16_V2.md). A minute-only ask is answered exactly as before (E1). Windows, lags and quiet are in
seconds; a moment carries (coin, t_us), its step and clock. Days go in chunks of CHUNK_DAYS minute-days scaled by the tree's finest clock
(31 days at 1 min, 15 at 30 s, 2 at 5 s), so the worst 5 s ask stays near 1.7 GB (BED E5, J27201). Known limit: lab/warm saves minute
trees only (a seconds tree is refused until warm learns seconds fields). Tests: proposals/lab_6_16/code/test_detect_e4_v1.py (U0 to U15,
DETECT=<new> DETECT3=<edition 3>), LAB4 team/LAB3/LAB4/code/test_engine_clock_v2.py through adapter_e4.py.
6.13 fix (EDGE1 landed 2026-10-20T10:36:12Z, PASS EDGE1, TREE): trades.py 47b27e15 (7h: the price-day key from prices.day_identity when the Prices has it, else 7g byte for byte) and days_prices.py 965e20b9 (v4 = v3 + day_identity(D): PRICE/index.json sha16 + size, mtime_ns, ctime_ns of every PRICE file); twins .pre_EDGE1_*.
