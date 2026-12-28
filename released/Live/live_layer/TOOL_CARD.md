# live_layer: tool card (V1.5)

V1.6.4 (4 Dec 2026): the LATE rows are kept in columns (LateStore, about 45 bytes a row instead of about 384 as a dict), so the shadow no longer grows by about 2 GB a day until the seal; the checkpoint holds them as plain arrays; pyarrow uses the system malloc (ARROW_DEFAULT_MEMORY_POOL=system).
V1.6.3 (4 Dec 2026): the shadow re-executes itself once with MallocMediumZone=0, so memory it frees goes back to macOS (V1.6.2's relief call does not reach the medium zone).
V1.6.2 (4 Dec 2026): once a minute the live layer hands memory it has freed back to macOS (malloc_zone_pressure_relief); 1.7 GB of freed-but-held memory showed as used.
V1.6.1 (3 Dec 2026): the day before's last hour (export_23) is sealed to parquet at midnight; V1.6 left it an Arrow part (no data lost).
V1.6 (27 Nov 2026): the export is also written as typed binary (Arrow hour parts sealed to parquet, ll_l4_store_v2); LL_TEXT=0 then turns the text off.

V1.5.1 (26 Nov 2026): the export carries PRICE.tl beside PRICE.px/hi/lo/n (bins with trades), for the model inputs' alarms (P3, A02P, P6).

Edition: LIVE_LIVE_LAYER_V1_5 (LIVE4, 26 Nov 2026; built from LIVE_LIVE_LAYER_V1_4_2): the A02N alarm setting a02n_G1_Q30 added (CHANGELOG V1.5).

> The live values of the owner's live side (paper research: nothing trades). One service, the shadow, follows the feed's live parts and
> computes PRICE, A1, the alarms C0, A01, A02, the indicators, flow and bands every 0.25 s; it checkpoints every 60 s and seals each day
> into live lab days. Owner seat: LIVE4. Every command and output, exact: `TOOL.json`. Every file and field it writes:
> `DATA_DICTIONARY.tsv`. How to add a block, an alarm, a coin, a stream, a setting or a module: `REGISTER.tsv` (LL-R1 to LL-R21).

## V1.5: A02N live (26 Nov 2026)
- The alarms module (code/livelayer_v1_alarms_v5.py) runs three A02 settings on one state: card_G3_Q15, main_G2_Q30 and a02n_G1_Q30 (G 1, D 0.10,
  Q 30 s; card A02N_CARD_V2, status BUILT, run as paper and labelled BUILT). Its fires are sealed as FIRE.A02.a02n_G1_Q30.<field> in ALARM_LIVE.
  Entry code/livelayer_v1_shadow_v21.py, engine code/livelayer_v1_engine_v17.py. Proof: tests/ll/test_a02n_v5.py (133 of 133 fires = the research N0 on
  real live inputs, 4 days), tests/ll/test_v15_live_set.py.

## V1.4: independent of research
- Inputs: the recorder (LIVE), this release (RELEASE: code, `settings/data/` rosters, `history/` band seed), its own stores (OWN). A
  settings path under OUTSIDE_ROOTS, the BUILT lab_days, or a research env name refuses the start (`code/ll_l1_inputs.py`, LL-R17).
- Rosters: `settings/data/coin_roster/`, `settings/data/a1_roster/` (copied once; a week with no A1 file: the newest earlier week).
- Sealed each day, new: FLOW_LIVE (B1-B3 as used) and BAND_LIVE (the bands and their table days), written before PRICE and A1.
- Bands: the live layer's OWN table, made after its own seal by a child at nice 10 from its own days (`code/ll_l4_bandtable.py`,
  LL-R19); a metric with fewer than 14 own days uses the seed's rows (the research table of 5 Nov, copied once, LL-R21). The STATUS
  part `BANDS table <T> own ... seed ...` names it; `ALARM BANDS` after 03:00Z when the table is older than yesterday.
- V1.4.2 (data only): the V1.4.1 code; seed DAYS 20261006-20261106 in a new OWN store (`SEED_DAYS` .../seed_days_v142, new manifest) and its own band cache (`BANDS_CACHE` .../pct_cache_v142), so B1-B3 take day 20261106 (sealed by V1_3_6 without FLOW_LIVE) from the seed days.
- V1.4.1 R1: strict start on the live kit's rule with `LIVE_ROOTS`/`OWN_ROOTS` allow lists; STATUS `band_newest_day=N; band_table_day=O` (oldest data day used), hourly ALARM BANDS; a hole carries the newest own rows (`code/ll_l4_bandtable.py`, LL-R23, LL-R24).
- V1.4.1: the band table rolls from the first night on the seed DAYS, an OWN store (`SEED_DAYS`, copied once by `bin/seed_days_v1.py`, manifest `history/SEED_DAYS_MANIFEST.tsv` in the release, checked at every start); the G1 fixture is a TEST store (`TEST_FIXTURES/g1`).
  a code's day comes from the own store when it has rows there, else from the seed days (LL-R22).
- Memory: the follower's hours before the last whole one are freed once an hour (V1_3_6 kept them all: 265 MB in a slot).

## In one line
One launchd service (`com.volat.livelayer_shadow`, script `code/livelayer_v1_shadow_v18.py`) writes into four data folders (settings
keys OUT_ROOT, STATE_DIR, SPILL_DIR, LOG_DIR); one command, `live_layer.sh`, checks, tests, proves and renders it from this folder.

## The service
| what | how |
|---|---|
| runs | LaunchAgent, KeepAlive (no root); the plist and its settings json made by `render` |
| every 0.25 s | poll the feed's live parts, feed the engine, advance to now |
| every 60 s | a STATUS line; a checkpoint slot (A, B in turn) written by a forked child |
| at D+1 00:05 UTC | the seal child writes day D into OUT_ROOT (V1.4: FLOW_LIVE, BAND_LIVE first; then PRICE, A1, LATE, METRICS_LIVE, ALARM_LIVE, IND_LIVE) |
| after the seal | V1.4: the table child (nice 10) makes the band table of day D from the own days; taken when whole (a minute look); the old table until then |
| at a start | WARM from the newer slot if at most 120 s old (7,200 s after a planned-stop note), else COLD |

## Use it when
- You read a sealed live day: `OUT_ROOT/day=<D>/<PART>/` (which code sealed it: `REGISTER.tsv` LL-R12).
- You read the live state between seals: the checkpoint slots and spill hours (UI2's Live cache does; LL-R13).
- You check the shadow is healthy: the STATUS lines of `LOG_DIR/shadow.out.log`.
- You add or change something: `REGISTER.tsv` first (the files, the functions, the test, what never to do).

## Do not use it for
- recording market data or the gate (feed), the built lab days (LAB1's build), showing values (UI2);
- changing an alarm threshold by hand (only a new card edition, LL-R8), or installing the service by hand (`PROTOCOL_LIVE_V1.md`).

## Run it
From the release folder (`~/volat_release/Live/live_layer/current`), as a runner job, settings `settings/SETTINGS_MAC_MINI.env`
(every key documented in `settings/SETTINGS_EXAMPLE.env`):

| command | does |
|---|---|
| `bash live_layer.sh check <settings>` | python, data folders, roster, newest slot, fingerprints, path scan |
| `bash live_layer.sh units <settings>` | every suite on planted data, the agent files' guard, the scenario twice equal; ISOLATION |
| `bash live_layer.sh equal <settings> <old edition>` | the change gate: old edition and this home on the same planted world |
| `bash live_layer.sh render <settings>` | the settings json and the plist for this machine (nothing installed) |
| `bash live_layer.sh release <settings> <NAME>` | units, then RELEASE_<NAME>.json (dev home only) |
| `bash live_layer.sh read <settings> <run folder>` | print a finished run's RESULT.txt |
| `bash live_layer.sh submit <settings> units <claim>` | queue units as a runner job |

Exit 0 done, 2 refused before any output, 3 a check or a suite failed (RESULT.txt says which).

## What you get
| file | is |
|---|---|
| `<OUT_ROOT>/day=<D>/<PART>/` | the day's values as used, by lab3 (index.json: sources, seal) |
| `<STATE_DIR>/shadow_ckpt_A.pkl`, `_B.pkl` | the checkpoint slots (a WARM start; UI2 reads them) |
| `<STATE_DIR>/tx/`, `seal/`, `downtime/` | transport frames, seal snapshots and logs, stop records |
| `<SPILL_DIR>/METRICS_ALARMS_<h>.npz` | each closed hour of the alarms' metrics (UI2 reads them) |
| `<LOG_DIR>/shadow.out.log` | SHADOW START, STATUS every 60 s, SEALED, ALARM RAM |

- `<EXPORT_DIR>/day=<D>/export_<HH>.tsv` (V1.3, off unless export_dir is set): every reading as computed, plain text; read by `ll_l4_export.read_rows` rule: whole lines only, first of each key wins (DATA_DICTIONARY.tsv).

## Limits
- **Memory, units:** peaked 8,965 MB on the Mac on 31 Oct (LIVE4's figure). `submit` still declares `MEM_MB: 4000` in the job header.
- **Memory, service:** `ram_alarm_mb` 2048 on the process footprint: every STATUS above it adds `ALARM RAM`; the service runs on.
- **Restart:** WARM from its checkpoint; 31 Oct's switch was down 44 s (`PROTOCOL_LIVE_V1.md` section 6). A gap over 120 s is COLD.
- **Install window:** never 23:50-00:40 UTC (the day's seal; risk R3, `ARCHITECTURE.md` 19).

## Know before you use it
- **Two kinds of code.** `code/` is this home's own (ll_ modules by layer, and V1.2 copies of the chain: `tests/ll/copies_v1.py`).
  `tree/` holds exact copies of other teams' code and V1.1's files: change the dev tree first, then vendor.
- **The checkpoint holds class names** (LL-R13): renaming a module that defines a pickled class makes the next start COLD.
- **A behaviour change is its own edition**; a refactor keeps `live_layer.sh equal` EQUAL.
- **Machine paths only in `settings/`** (the path scan fails the check otherwise).
- **The agent files are guarded:** `tests/test_register_v1.py` (run by units) fails when REGISTER.tsv, TOOL.json, DATA_DICTIONARY.tsv,
  this card or the area pages (with `--area`) name a file, a function, a command or a test that is not there.

## Check it worked
`check` prints CHECK OK; RESULT.txt ends `UNITS PASS | <run folder>` (or `EQUAL PASS`) and says `ISOLATION OK`. After a switch: the new
pid runs the release's file, a STATUS line every 60 s, `start WARM`, the Live cache under 180 s old (`PROTOCOL_LIVE_V1.md` section 6).

## Where everything is
| what | where |
|---|---|
| release (run) | `~/volat_release/Live/live_layer/current` -> `<RELEASE>` |
| GitHub (read) | `~/Documents/GitHub/Trading/Live/live_layer` |
| dev home (change here, then release) | `~/dev/TradingPlatform_repo/volat-agent/forensics/team/LIVE4/homes/live_layer` |
| why it is built so | `ARCHITECTURE.md`, `CHANGELOG.md` |
