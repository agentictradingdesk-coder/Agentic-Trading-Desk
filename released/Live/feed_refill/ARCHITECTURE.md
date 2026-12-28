# ARCHITECTURE: feed_refill V1.2 (LIVE4, 31 Oct 2026; status: DRAFT)

Made from `~/volat_release/Templates/ARCHITECTURE_TEMPLATE_V1.md` (87a291abad6aca53) with LIVE4's review readings (afd79acf945a429b).
The design of record is FEED_SCOPE_ARCH_V1_6 s6 and 3.4 (the raw trade row; trade_holes) and the vision_refill_v1 notes (docs/):
V1.2 changes the code's structure only, not what the refill does. Third tool made by the template (after news_feed, news_class).

## 1. Identity
| field | value |
|---|---|
| tool | feed_refill (`volat_release/Live/feed_refill`) |
| version | V1.2 (CHANGELOG.md); parent V1.1 = RELEASE_LIVE_FEED_REFILL_V1_1.json d41e4e6dcf75e840 (current since 31 Oct 00:31Z) |
| area | Live |
| owner seat | LIVE4 (the recorder's owner; runners written by LIVE4 27 Oct, the signed library by FEED's release V17.2) |
| reviewers | 2 seats, asked by a REVIEW ASK board line before `current` moves |
| status | DRAFT |
| asked by | |
| related | the recorder (FEED-A) writes the marks file and the gate; Binance publishes the daily files; the parts wait for a reviewed move into sealed/ |

## 2. Purpose and scope
### 2.1 The question it answers
Which of the recorder's missing trade and aggTrade ids of one UTC day can be filled from Binance's published daily files, and with what rows?
### 2.2 What it does NOT do
| a reader might expect | done by |
|---|---|
| live gap refill (REST, during the day) | the recorder (FEED-A) |
| moving the parts into sealed/ | a separate reviewed step (the refill never writes inside _feed_ssd or sealed/) |
| deciding which day to refill | LIVE4 (one runner job a day after Binance publishes, from about 08:00Z) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| LIVE4 | a runner job per day (`feed_refill.sh refill <settings> <YYYYMMDD>`) | REFILL_REPORT_<D>.json, REFILL_REPORT_AGG_<D>.json, the INCIDENT notes |
| research (later) | the parts once moved into sealed/ | hour=<HH>.refill.parquet |
### 2.4 Done means
V1.2 does what V1.1 does: the change gate (12.4) EQUAL (38 files: 28 byte-identical, the 10 reports equal but the code that wrote them);
units PASS from the install with ISOLATION OK; the next day's refill runs from the V1.2 install.

## 3. Requirements
### 3.1 Functional (tests/test_run_vision_refill_v1.py 12, tests/test_run_vision_aggrefill_v1.py 7: LIVE4 27 Oct, written with the runners)
| id | the tool must | tests |
|---|---|---|
| F1 | fill only the ids inside a hole, each row into the hour of its trade time | fills_only_hole_ids_into_their_hour, fills_hole_rows_exact |
| F2 | write the sealed columns + feed_known_ns (trade 21, aggTrade 22) | schema_is_sealed_trade_plus_feed_known_ns, schema_sealed_agg_plus_known |
| F3 | a file not published = open (rc 3, retry); ids absent from a read file = unfillable (vision_missing) | not_published_is_open_rc3, ids_absent_are_vision_missing, unpublished_open_and_missing |
| F4 | a daily zip used only when its sha256 is the CHECKSUM; else raise and write nothing | checksum_mismatch_raises_and_writes_nothing, checksum_and_refusals |
| F5 | a hole seen in the first hour reads the day before too | first_hour_hole_reads_day_before |
| F6 | the gate before every daily file | gate_before_every_daily_file |
| F7 | the seen-time window; a rerun gives the same bytes and no double row | seen_window_picks_gaps, rerun_same_bytes_no_double, window_and_rerun |
| F8 | refuse an output inside the live feed or sealed/, a bad day | refuses_live_tree_and_sealed, bad_day_refused |
| F9 | E-notation decimals exact (Decimal, never float) | scientific_decimals_exact |
| F10 | the report: rows, files, open, unfillable, parts with sha16, the code | report_written |
| F11 | aggTrade holes = GAP minus the ids FILLED or PARTIAL live | holes_minus_filled |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | never load the live Mac | the gate before every file; nice 10 in the job | F6; the job's header |
| N2 | same output every time | a rerun replaces the parts with the same bytes | F7; `units` planted_run_twice_equal |
| N3 | disk | zips cached once on SEAGATE8; parts on WDBLACK | the settings |
| N4 | memory | a daily zip read as a stream, never whole | the library's rows_from_zip; rows_from_zip_agg |
### 3.3 Constraints
Mac mini; Python 3.11 with pyarrow; network to data.binance.vision for a refill (none for units); runner jobs (refill declares 45-120 min).
### 3.4 Owner laws that apply
- ; 31 Oct 00:23 Berlin "100% from the release folder"; the template and the refactor (31 Oct 08:10 Berlin).
- One definition per quantity; small planted tests; never delete; only the owner installs (no service here: a runner job a day).

## 4. Context
```
 recorder FEED_ROOT/marks/marks_<day>.tsv --> [ feed_refill ] <-- data.binance.vision daily trades / aggTrades (+ CHECKSUM)
 recorder gate GATE_FILE (RUN/PAUSE) -----------^      |--> CACHE_TRADES, CACHE_AGG (zips, SEAGATE8)
                                                        |--> REFILL_OUT/day=<D>/{trade,aggTrade}/hour=<HH>.refill.parquet + REFILL_REPORT*_<D>.json
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| the recorder | in | GAP, FILLED, PARTIAL marks rows | marks_<day>.tsv (utc_ns, kind, stream, symbol, from_id, to_id, count, detail) | LIVE4 |
| the gate | in | RUN or PAUSE | GATE_FILE (BACKFILL_GATE.txt), read by gate_wait_v1 | LIVE4 |
| Binance | in | daily zips and CHECKSUM files | data.binance.vision/data/futures/um/daily/{trades,aggTrades} | Binance |
| the signed library | in (code) | trade_holes, days_for, Ranges, fetch, rows_from_zip, refill_day, dec | tree/team/FEED/release_v17_2/feed_v16_refill.py, pin 15699ac599a971e2 | FEED release V17.2 |

## 5. Data
### 5.1 Inputs
| input | argument / setting | checked |
|---|---|---|
| the marks file | `--marks` (FEED_ROOT/marks/marks_<day>.tsv) | the command refuses a missing file |
| the day | `--day YYYYMMDD` | day_start_ns refuses another form |
| the daily files | network (gated), cache folder | sha256 = the CHECKSUM, else IOError |
| the gate | FEED_GATE_FILE (GATE_FILE) | a missing or unreadable gate = PAUSE (wait) |
### 5.2 Outputs (never inside _feed_ssd or sealed/)
| output | where | format |
|---|---|---|
| hour parts | REFILL_OUT/day=<D>/trade/hour=<HH>.refill.parquet, .../aggTrade/... | parquet zstd, the sealed columns + feed_known_ns |
| reports | REFILL_OUT/REFILL_REPORT_<D>.json, REFILL_REPORT_AGG_<D>.json | json: day, marks, symbols, gaps, ids, rows, files, open, unfillable, parts (path, sha16, rows), code, started_ns, ended_ns |
| the zip cache | CACHE_TRADES, CACHE_AGG | Binance's files as published |
### 5.3 Time
A row's hour is its trade time T (ms, UTC); feed_known_ns is the time the file was checked (injected clock); E null, no receive time.
### 5.4 Empty values and refusals
A not-published file: open (rc 3); an id absent: unfillable vision_missing; an output in the live tree or sealed/: REFUSED (rc 2).

## 6. Design
### 6.1 Layers (imports go down only; guard S01)
| layer | modules (code/) | holds |
|---|---|---|
| L0 base | fr_l0_base.py | the paths (the library and the gate in tree/), the pin, FORBIDDEN, the column lists, the aggTrade URL, sha16, code_sha16, day_start_ns |
| L1 settings | the runners' argparse (`main`) | the command line: marks, day, cache, out, the window |
| L2 inputs | fr_l2_inputs.py | the library loader (pin checked), the gated opener, the aggTrade holes from the marks, the aggTrade fetch and zip reader |
| L3 rules | fr_l3_rules.py | dec_plain (E notation exact), check_out (never the live tree), pick (the window) |
| L4 writers | fr_l4_store.py | the hour parts (parquet, .part then rename), the report |
| L5 entries | run_vision_refill_v1.py, run_vision_aggrefill_v1.py | run (the day) and main (rc 0/3/2/1) |
### 6.2 The quantity register (one definition each; guard S02)
| quantity | defined in |
|---|---|
| trade holes, the days to read, the id ranges | the signed library (trade_holes, days_for, Ranges) |
| aggTrade holes | fr_l2_inputs.agg_holes |
| a row's hour | the library's refill_day (trade); run_vision_aggrefill_v1.run (aggTrade): time.gmtime(T // 1000) |
| the code identity | fr_l0_base.code_sha16 |
### 6.3 Errors and exit codes
rc 0 every hole read; 3 a daily file not published yet (rerun later); 2 refused (bad arguments, the live tree); 1 an error (a checksum).
### 6.4 Same output every time
Rows sorted per hour; parts replaced whole; the same marks, files and clock give the same bytes (`units` planted_run_twice_equal).

## 7. Interfaces
| subcommand | does | writes | exit |
|---|---|---|---|
| check | settings, python + pyarrow, data folders, the gate, copies, path scan | nothing | 0 / 3 |
| units | the 19 tests, 6 structure guards, 14 mutants, the planted run twice EQUAL; isolation | OUT/feed_refill_units_<stamp>/ | 0 / 3 |
| equal <old edition> | the change gate (12.4) and the verbatim proof | OUT/feed_refill_equal_<stamp>/ | 0 / 3 |
| refill <YYYYMMDD> | the day's trade then aggTrade refill (network) | REFILL_OUT, CACHE_*, OUT run folder | 0 / 3 |
| read, release, submit | as every home | | |

## 8. Implementation
Python 3.11, pyarrow, standard library. pyright 1.1.414 on code/: 0 errors (V1.1's two runners: 4). Copies in tree/ (exact, H3):
| copy | source | role |
|---|---|---|
| tree/team/FEED/release_v17_2/feed_v16_refill.py | team/FEED/release_v17_2 | the signed library, loaded by path, pin 15699ac599a971e2 |
| tree/team/FEED/code/gate_wait_v1.py | team/FEED/code | the gate wait (1 patch: GATE from FEED_GATE_FILE, PATCHES_V1.json) |
| bin/home_v1.py, bin/path_scan_v1.py, bin/isolation/sitecustomize.py, tests/test_home_kit_v1.py | team/RESEARCH/tools/home_kit | the home kit V1.0 |

## 9. Where everything is placed
```
feed_refill/
  feed_refill.sh  README.md SCOPE.md ARCHITECTURE.md REQUIREMENTS.md CHANGELOG.md TOOL_CHECKLIST.md TOOL_CARD.md TOOL.json
  VENDOR_PLAN.tsv VENDOR.tsv PATCHES_V1.json PATH_ALLOW.tsv pyrightconfig.json  settings/  bin/  .twins/
  code/   fr_l0_base fr_l2_inputs fr_l3_rules fr_l4_store run_vision_refill_v1 run_vision_aggrefill_v1 (.py)
  tests/  test_run_vision_refill_v1.py, test_run_vision_aggrefill_v1.py, test_structure_v1.py, run_mutants_real_v1.py,
          equality_scenario_v1.py, equality_gate_v1.py, verbatim_v1.py, compare_refill_runs_v1.py, test_feed_refill_home_v1.py, test_home_kit_v1.py
  tree/   the recorder's signed library and gate (exact copies)
  docs/   the V1.1 vision_refill notes (ARCHITECTURE, README, SCOPE, TOOL_CHECKLIST), BASELINE, TESTS_RESULT
```

## 10. Settings
PYTHON, FEED_ROOT (marks), GATE_FILE, CACHE_TRADES, CACHE_AGG, REFILL_OUT, OUT, FORBID, QUEUE, MAX_JOB_MIN (settings/*.env, read as
text, unknown keys refused). The isolation proof allows the home, the run folder and the settings' data (FEED_ROOT, GATE_FILE).

## 11. Running it on the Mac
Not a service. One runner job a day after Binance publishes (from about 08:00Z): `bash feed_refill.sh refill <settings> <YYYYMMDD>`
from the installed edition (`~/volat_release/Live/feed_refill/current`), Q_V21, nice 10; rc 3 = rerun later.

## 12. Tests
### 12.1 Unit tests: F1-F11 above (planted marks, planted zips on a planted web, an injected gate and clock: no network, seconds).
### 12.2 Proof of meaning: the 28, 29 and 30 Oct refills (J20263848, J20264301, J20264987) on real data; V1.1 is the gate's reference.
### 12.3 Guards
| guard | how |
|---|---|
| paths | bin/path_scan_v1.py; isolation in every run |
| direction, one definition, nothing unused, one import style, never the live tree | tests/test_structure_v1.py S01-S06 |
| type check | pyright, code/: 0 errors |
| mutants | tests/run_mutants_real_v1.py: 14 planted faults on a copy of code/, each must fail a test |
| verbatim | tests/verbatim_v1.py: the V1.1 definitions moved as they were (the listed ones changed by design) |
### 12.4 Change and refactor gate
`feed_refill.sh equal <settings> <old edition>`: equality_scenario_v1.py (planted marks of 4 symbols with GAP, FILLED, PARTIAL, first-hour
holes and overlaps; a planted web with E-notation prices, absent ids, a day not published, a bad checksum; the window; a rerun; the
refusals; the aggTrade holes of the real marks files of 27-30 Oct) through the old edition's code and this home's, then
equality_gate_v1.py. Workspace: 38 files, 28 byte-identical (the parts, the zips, the holes, the refusals, the logs), 10 reports equal but
their `code` field, each side naming its own code. On real data, the ship job refills 30 Oct again from the V1.2 install into a scratch
folder and compare_refill_runs_v1.py compares it with V1.1's refill of that day (J20264987: 505,520 rows), column by column.

## 13. Release and install
The seven steps of the template (13): edit (twin first), release (units), install, test from the install (check, units, equal vs V1.1),
current, GitHub, the owner's commit. No service to switch: the next refill job runs from `current`.

## 14. Operations
Watch the job's RESULT.txt and the reports; a rc 3 day is rerun later; an INCIDENT note records each day's refill (team/FEED).

## 15. Safety
Never inside _feed_ssd or sealed/; never delete; the gate before every download; checksums before use.

## 16. Documents
README.md, SCOPE.md, ARCHITECTURE.md, REQUIREMENTS.md, CHANGELOG.md, TOOL_CHECKLIST.md, TOOL_CARD.md, TOOL.json; docs/ (V1.1 notes).

## 17. Decisions
| id | decision | why |
|---|---|---|
| D1 | the runners' own code moves from tree/team/FEED/vision_refill_v1 to code/; the home is its only source | template 9.1, review R1 |
| D2 | the reports' `code` keeps V1.1's keys (each runner file's sha16, the pin) and adds code_sha16 (the whole code/) | after the move a runner file no longer holds all the code; no key removed |
| D3 | the signed library and the gate stay exact copies in tree/ (the library pinned) | another release's signed file; the same bytes keep the gate exact |
| D4 | one parquet writer for both streams (columns and folder as arguments); one report writer | one definition (V1.1 had the same body twice) |
| D5 | module names carry the prefix fr_ | tools' modules may meet in one process (news_class D5) |
| D6 | the refill run's isolation allows the settings' data (FEED_ROOT, GATE_FILE) | V1.1 reported ISOLATION FAILED on the 30 Oct refill for reading the marks and the gate: data, never code |

## 18. Words used
hole: ids the recorder missed (a GAP row); open: a hole whose daily file is not published yet; unfillable (vision_missing): an id absent
from a published file; part: one hour's refilled rows; the gate: RUN or PAUSE, written by the recorder's gatekeeper.

## 19. Risks, open questions
| item | when |
|---|---|
| test_bad_day_refused did not cover a 7-digit day (the mutant day_check_dropped survived): one assertion added in V1.2 | done (V1.2) |
| the parts' move into sealed/ is not built (a reviewed step) | the owner's word |

## 20. Release checklist (TOOL_CHECKLIST.md)
- [ ] every section filled; [ ] tests pass from the install; [ ] guards and mutants; [ ] change gate EQUAL from the install vs V1.1;
- [ ] isolation OK; [ ] docs; [ ] 2 reviews; [ ] RUN_PROOF.md, the same RELEASE sha16 in home, install and GitHub
