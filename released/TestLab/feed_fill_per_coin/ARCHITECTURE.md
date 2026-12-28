# ARCHITECTURE: feed_fill_per_coin V0.1 (builder, 2026-12-10; status: REGISTERED at B8, equal to src/ as built at B7 round 3)

The command (answers.toml):

```
/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B testlab/tools/feed_fill_per_coin/src/feed_fill_per_coin.py fill D --out-root DIR --feed FEED_V2_ROOT --refill-tool FEED_REFILL_SH --settings SETTINGS_ENV [--now UTC] | check D --out-root DIR [--now UTC]
```

The card's command, word for word:

```
/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B testlab/tools/feed_fill_per_coin/src/feed_fill_per_coin.py fill D --out-root DIR --feed FEED_V2_ROOT --refill-tool FEED_REFILL_SH --settings SETTINGS_ENV [--now UTC] | check D --out-root DIR [--now UTC] (design step 1: the parent edition feed_fill_before_build command line unchanged, two calls, D as YYYYMMDD, no new argument. Every path is a caller argument, none in the code, rule R7: --feed the recorder feed_v2 root holding sealed/day=<D>/, --refill-tool the released feed_refill.sh run as released, --settings its settings file, from which REFILL_OUT and CACHE_TRADES are read. --now stands for the clock in tests, default the UTC time of the call)
```

Files of src/: src/feed_fill_per_coin.py (the only file; sha16 a4d6fa52b77e2545 in .keeper/state.json snap B8).

## 1. Identity
| field | value |
|---|---|
| tool | feed_fill_per_coin (testlab/tools/feed_fill_per_coin) |
| version | V0.1, the next edition of feed_fill_before_build (DESIGN Closest existing tool) |
| area | Daily_Build |
| owner seat | builder |
| reviewers | the keeper's independent review and the tester (T2, T3, V1), the fresh agent (X1) |
| status | REGISTERED (B8) |
| asked by | Baker's REQUEST (ops/baker/requests/feed_fill_per_coin/REQUEST.md), DESIGN by the lab owner 2026-12-10 16:13Z, under the standing rule of 10 Dec 2026 (AGENTS.md Always) |
| related | build_fill_step (build_day_v1 through fill_gate_v1.sh) calls it; it runs the released feed_refill (--refill-tool); feedunion_v2 reads its feed/ |

## 2. Purpose and scope
### 2.1 The question it answers
The same fill as feed_fill_before_build (the same trade hours, CAUGHT_<D>.tsv byte for byte, FILLED/WAIT, B0 line, exit codes), with the work done one coin at a time, so that the peak memory is at most 4 GB, against 26.8 GB (ASK Job, Accepted when).
### 2.2 What it does NOT do
SCOPE.md: it does not change what is filled, the B0 line, the exit codes or the WAIT/LATE rule (the parent's rulings, decisions.toml); it does not change fill_gate_v1.sh or the tick (testlab, later); it does not download (feed_refill, cache_every_coin_zip); it never writes into sealed/, marks, lab days or recorder files.
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| build_fill_step | `fill D` each night | exit code |
| Baker (P2) | `check D` | the B0 line, CAUGHT_<D>.tsv, the `# peak_rss_gb` line |
### 2.4 Done means
Ruling feed_fill_per_coin_1 (ASK Accepted when, last clause removed by ruling 3): a fill of 20261209 into a test root gives CAUGHT_20261209.tsv byte-identical to ${DATA_DRIVE}/judge_scratch/work_LAYERS/fill_proof_mem/fill_20261209/, the same trade rows (sorted by symbol, t), B0 fill OK, and a peak RSS of at most 4.0 GB by both the 2 s ps samples and the FILLED line. Proven at V1, receipt .keeper/state.json run "verdict on real days" real_first and real_second at 2026-12-10T18:56:28Z (score 1.0000 each, line 1.0).

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
| id | the tool must | function(s) in src/feed_fill_per_coin.py |
|---|---|---|
| F1 | keep the parent's arguments, feed_refill run, part sha16 check and missing-zip WAIT, all before anything is written (DESIGN steps 1-2) | parser, run_refill, read_report, checked_parts, first_open_coin, zip_paths, used_symbols, write_wait, do_fill |
| F2 | split pass: read the key columns (symbol, t, T) of each of the 26 sealed hour files once and of the refill parts, and write them under .work/keys/ with the coin as an int32 code and one row group per coin (DESIGN step 3) | split_pass, read_keys, symbol_codes, write_by_coin, key_hour_file |
| F3 | coin pass over the union of D's sealed symbols, refill symbols and zip coins, sorted; per coin: drops, added rows, CAUGHT rows, written to .work/coin/<code>.parquet, then freed (DESIGN step 4, meaning 6) | coin_pass, read_unit, unit_keys, unit_added, caught_lines, streamed_counts, counted_lines, pct_text |
| F4 | hour pass: each hour of D streamed in batches, drops taken out, added rows appended in (T, t) order (r order kept by the stable sort) with recv_wall_ns = T x 1,000,000 and arrival_seq after the last kept sealed one (DESIGN step 5, meaning 7) | hour_pass, refill_full, added_for_hour |
| F5 | hours moved from .work/hours/ into feed/; link_others; CAUGHT_<D>.tsv once, the parent's header and number format, coins in sorted order; FILLED_<D>.ok last with the parent's sha16 lines then `# peak_rss_gb <x>`; .work/ removed (DESIGN step 6) | finish, link, link_others, remove_work, rss_gb |
| F6 | stderr line per coin `coin <C> rows <n> rss_gb <x>` (DESIGN step 7) | coin_pass |
| F7 | check as the parent, skipping FILLED lines starting with `#` (DESIGN step 8) | do_check, check_filled, check_wait |
| F8 | nothing outside .work/ until every coin passed (DESIGN meaning 2); a leftover .work/ of the same day is emptied first (DESIGN Hazards) | do_fill, remove_work |
| F9 | refill rows with a null symbol are their own unit: the last code, len(coins), after every coin; no stderr line and no CAUGHT row for it (DESIGN meaning 9). Sealed rows with a null symbol are not keyed (filtered out by is_valid in split_pass) and stay in their hour as stored, as the parent keeps them | split_pass, coin_pass |
All of F1-F9: proven at T3, receipt .keeper/state.json run "level 2 known answers and planted inputs" 74 of 74 passed and "lines of src/ run by a test" 100 % at 2026-12-10T18:44:32Z.
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | tool's own part under 300 s for one day, apart from feed_refill (DESIGN Speed budget) | the tester's speed test: proven at T3, receipt .keeper/state.json run "speed" 1 of 1 passed at 2026-12-10T18:44:32Z |
| N2 | memory peak | at most 4.0 GB RSS (ASK Accepted when) | ru_maxrss in FILLED, ps every 2 s: proven at B7, receipt .keeper/state.json run "real sample: test_real_*" 6 passed at 2026-12-10T17:57:27Z (test_real_peak_rss_both_ways), and at V1 (section 2.4) |
| N3 | disk written per run | .work/ about one day of keys, removed at the end (DESIGN Hazards) | the run |
| N4 | cores | 1 | one process |
| N5 | same output every time | same rows as the parent, CAUGHT byte-identical (DESIGN meaning 11) | proven at T3, receipt .keeper/state.json run "level 4 equal to the separate recount" 3 of 3 passed at 2026-12-10T18:44:32Z |
| N6 | availability | N/A: not a service | |
| N7 | live sealed/ byte-identical before and after (DESIGN Generic) | unchanged | T2 tests, run at T3 (receipt as F1-F9) |
### 3.3 Constraints
The build python /Library/Frameworks/Python.framework/Versions/3.11/bin/python3 with pyarrow; the Mac mini, run while free memory may be under 50 % (ASK Accepted when; checked by the lab owner after release, ruling 3).
### 3.4 Owner laws that apply (quote each with its date)
asked for by the owner (DESIGN Speed budget). Standing rule 10 Dec 2026: measure one unit, cut it at the source (AGENTS.md Always).

## 4. Context
```
sealed/day=<D> + feed_refill parts + CACHE_TRADES zips --> [ feed_fill_per_coin ] --> OUT_ROOT/fill_<D>/{feed/, CAUGHT_<D>.tsv, FILLED_<D>.ok | WAIT_<D>.txt} --> feedunion_v2, Baker P2
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| sealed feed_v2 | in | trade hours | receipts/real_sample_schema.parquet | recorder |
| feed_refill (released) | in | REFILL_REPORT_<D>.json, refill parts | as written | testlab |
| feedunion_v2 / Baker | out | filled feed/, CAUGHT, FILLED | the parent's files | Baker |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
As answers.toml input: FEED/sealed/day=<D>/trade/hour=<HH>.parquet (24), day P hour 23, day D+1 hour 00; REFILL_OUT report and parts; CACHE_TRADES zips (id, time). Paths only from arguments and the settings file (R7, read_settings). A missing sealed hour or a part sha16 mismatch is refused (Refused, exit 3) before any write, as the parent.
### 5.2 Outputs
Under OUT_ROOT/fill_<D>/ only (R12): feed/sealed/day=<D>/trade/hour=<HH>.parquet, CAUGHT_<D>.tsv, FILLED_<D>.ok, WAIT_<D>.txt; .work/ during the run only:
- .work/keys/hour_NN.parquet (NN = h+1, 00 for day P hour 23, 01-24 for D's hours, 25 for D+1 hour 00): columns c (int32 coin code), t, T, pos (int64), one row group per coin code;
- .work/keys/parts.parquet: c, t, T, r, one row group per coin code (null symbol = code len(coins));
- .work/coin/<code, 5 digits>.parquet: kind (int8, 0 drop, 1 added), a (hour or r), b (pos or t);
- .work/hours/hour=HH.parquet: the filled hour, moved into feed/ at the end.
### 5.3 Time
T int64 unix ms; hour HH of D = [D0 + 3600 HH, D0 + 3600 (HH+1)) s x 1000 (hour_of, in_day_mask); key hour h: 0-23 for D, -1 for P23, 24 for D+1 00 (KEY_HOURS). --now as the parent (parse_now).
### 5.4 Empty values and refusals
As the parent: a missing zip with recorder rows is WAIT, never a zero row; FILL_MISSING when neither table nor WAIT line; a partly moved day has no FILLED, so check says FILL_MISSING (DESIGN meaning 2).

## 6. Design
### 6.1 Layers (calls go down only; each layer one job; every def of src/feed_fill_per_coin.py named once)
| layer | holds | contract |
|---|---|---|
| L0 helpers | sha16, day_start, shift, utc_text, parse_day, parse_now, call, is_in, in_day_mask, hour_of, whole, first_in_runs, filled_with, rss_gb, class Refused | pure, no file written |
| L1 settings and names | read_settings, trade_file, key_hour_file, fill_root, caught_name, mark_name, wait_name | the only place paths enter |
| L2 readers | run_refill, read_report, first_open_coin, checked_parts, read_keys, used_symbols, symbol_codes, zip_paths, read_zip_ids, zip_batches, read_unit | read only |
| L3 compute | unit_keys, unit_added, hour_counts, pct_text, add_counts, streamed_counts, caught_lines, counted_lines, refill_full, added_for_hour | one coin or one hour at a time |
| L4 passes and writers | write_by_coin, split_pass, coin_pass, hour_pass, link, link_others, write_wait, remove_work, finish | only under fill_<D>/ |
| L5 entry | do_fill, check_filled, check_wait, do_check, parser, main | refuses before any output |
### 6.2 Components
```
main -> do_fill -> pa.set_memory_pool(system) -> run_refill -> [rc 3: write_wait] -> checked_parts -> 24 hours present
     -> zip_paths, used_symbols -> [missing zip: write_wait] -> remove_work(.work) 
     -> split_pass (26 hours + parts -> .work/keys/, row group per coin)
     -> coin_pass (per code: unit_keys, drops, rec_t, unit_added, caught_lines -> .work/coin/, stderr line)
     -> hour_pass (refill_full once, 24 hours streamed -> .work/hours/)
     -> finish (move hours, link_others, CAUGHT, FILLED last with # peak_rss_gb, remove_work) -> stdout FILLED line
main -> do_check -> check_filled ('#' lines skipped) | check_wait | FILL_MISSING
```
### 6.3 The quantity register (one definition each)
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| ids_binance, ids_recorder, ids_after_fill | streamed_counts (or caught_lines' whole-file way), counted_lines | ids | one coin's rec_t, added t and zip | decisions.toml rows 1-3 |
| pct_after_fill | pct_text (the parent's) | % | the counts | decisions.toml row 3 |
| peak_rss_gb | rss_gb | GB, one decimal | ru_maxrss, bytes on macOS, KB on Linux | DESIGN meaning 4 |
### 6.4 Processes, threads and limits
One process; one feed_refill child, waited for, as the parent.
### 6.5 Errors, refusals and exit codes
The parent's, unchanged (decisions.toml rows 7-8): 0 done or OK/FILL_WAITING; 2 bad argument; 3 WAIT, refusal (Refused), FILL_SHORT, DAY_LATE, FILL_MISSING, FILL_BAD; feed_refill rc 1/2 passed through.
### 6.6 Speed and memory design (as built at B7 round 3)
- The coin is an int32 code (symbol_codes) on every key row, never text; the key files hold one row group per code, found again from the row group statistics, so no writer is open per coin (open-file limit).
- pa.system_memory_pool() is set in do_fill, and release_unused() runs after each hour and coin, so RSS follows what is held.
- The zip is streamed in csv blocks of ZIP_BLOCK = 8 MiB (zip_batches); each block is matched only against the coin's rec_t in its id range (streamed_counts). A zip whose ids are not strictly ascending falls back to the whole-file way (read_zip_ids, caught_lines).
- Sealed hours and refill parts are streamed in batches of BATCH_ROWS = 2^20 rows in the hour pass (iter_batches into a ParquetWriter); refill_full keeps only the taken rows.
- The DESIGN's split of one coin by hour of T was not needed: the busiest coin's stderr line stays under 4.0 GB (test_real_* receipt, N2).
### 6.7 Same output every time
Coins in sorted order; drops in (hour, pos) (stable sort_indices); added one per t with the smallest r, then (T, t) by stable sort in r order; CAUGHT lines in coin order then hour; no wall clock in parquet or table; FILLED last.
### 6.8 Extension
A new count is one dict in streamed_counts and one column in counted_lines.

## 7. Interfaces
### 7.1 The one command
The command above; fill and check as the parent (DESIGN step 1). Proven at X1, receipt .keeper/state.json run "trial by a fresh agent" at 2026-12-10T18:58:15Z (.keeper/x1_trial_20261210T185815Z.json, command named in the reply: True).
### 7.2 Files and APIs other tools read
The parent's files; FILLED_<D>.ok adds `# peak_rss_gb <x>`, so this edition's fill and check go together (DESIGN Hazards).
### 7.3 TOOL.json
N/A: the command is in answers.toml and the keeper's card.

## 8. Implementation
### 8.1 Language, runtime and packages
Python 3.11 (build python); pyarrow, pyarrow.compute, pyarrow.csv, pyarrow.parquet; stdlib argparse, hashlib, json, os, resource, shutil, subprocess, sys, zipfile, datetime (B4 list; every one is imported at lines 15-29 of src/feed_fill_per_coin.py).
### 8.2 Code rules
docs/CODING.md and the B2 rules: -B, pyright clean, every B4 module used, no machine path in code. Proven at B7, receipt .keeper/state.json runs "level 1 ruff" and "level 1 pyright" (0 errors) at 2026-12-10T17:57:27Z.
### 8.3 Shared code and copies (H1-H3, H17, 0d)
src/feed_fill_per_coin.py started at B7 as a copy of testlab/tools/feed_fill_before_build/src/feed_fill_before_build.py (DESIGN Reuses); kept from it: argument parsing, run_refill, read_settings, read_report, checked_parts, read_zip_ids, pct_text, link_others, write_wait and the check. The fill's data steps were rewritten as split_pass, coin_pass, hour_pass and finish.

## 9. Where everything is placed
testlab/tools/feed_fill_per_coin/: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/feed_fill_per_coin.py, tests/ (conftest.py, test_feed_fill_per_coin.py, test_extra_t3_inprocess.py, test_extra_t3_streamed.py, test_extra_t3_last11.py), judge/recount_real.py, receipts/. Run outputs only in OUT_ROOT/fill_<D>/.

## 10. Settings
Arguments as the parent; from the settings file only REFILL_OUT and CACHE_TRADES (read_settings).

## 11. Running it on the Mac
N/A: build_fill_step calls it; no service.

## 12. Tests (written first; small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
The tester's at T2 (tests/test_feed_fill_per_coin.py) and T3 (tests/test_extra_t3_*.py), planted tables copying receipts/real_sample_schema.parquet. Proven at T3, receipt .keeper/state.json at 2026-12-10T18:44:32Z: level 2 74 of 74, level 3 2 of 2, lines 100 %.
### 12.2 Proof of meaning
DESIGN Generic: the parent's planted feed root and cache through both editions, same rows and CAUGHT bytes; plus two coins' refill rows with the same T and t in one hour. Proven at T3 (level 4, receipt in N5).
### 12.3 Guards (each contract of section 6 as a test)
test_real_* on the 20261209 sealed hours, the day edge included; sealed/ byte-identical; pyright clean. Proven at T3, receipt .keeper/state.json run "real sample: test_real_*" 6 passed at 2026-12-10T18:44:32Z.
### 12.4 Change and refactor gate
The parent and this edition side by side on the same inputs, every output equal (DESIGN meaning 11); planted faults: proven at T3, receipt .keeper/state.json run "level 5 planted faults" 60 planted, 4 survived, 4 named, at 2026-12-10T18:44:32Z.
### 12.5 Performance
Peak RSS and time on 20261209 (ASK example 1): see N1, N2 and section 2.4.

## 13. Release and install (H20-H22, the seven steps of H21)
N/A: registered at B8 by the keeper; the release swaps fill and check together (DESIGN Hazards).

## 14. Operations
### 14.1 Watching it
check's line, CAUGHT, FILLED's peak_rss_gb, stderr coin lines.
### 14.2 Failure modes
The parent's; plus a crash leaves .work/, emptied by the next run of the same day (remove_work in do_fill).
### 14.3 Runbook
The command above; a re-run is the same command.

## 15. Safety
Reads sealed/, marks and cache only; writes only OUT_ROOT/fill_<D>/; no secrets.

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions (one row per decision; the reasoning kept)
The meanings are the parent's, in decisions.toml, each sourced to ruling feed_fill_before_build_4. The memory shape (work files, passes, orders) is the DESIGN's steps 3-6 and meanings 1-9. Built differently from the DESIGN's words, same outputs: key work files are one per sealed hour with a row group per coin (not one file per coin: open-file limit), and the null unit is a code, not a file named `_null_`.

## 18. Words used (one definition each)
coin: one symbol value of the sealed hours, refill parts or zips. code: a coin's place in the sorted coin list (int32). work file: a file under fill_<D>/.work/. drops: own-hour rows whose t came earlier. added: refill rows with T in D whose t the recorder lacks. r: a refill row's place in the parts as the report lists them.

## 19. Risks, open questions, what to revisit
| item | kind | when | who |
|---|---|---|---|
| a coin alone over 4 GB would need the split by hour | risk, not seen on 20261209 | each night's stderr line | Baker |
| a parent-edition check reading this FILLED says FILL_BAD | risk | release | testlab |
| the run under 50 % free memory | open | after release (ruling 3) | lab owner |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
- [x] Every section filled or N/A with its reason
- [x] Every requirement has a test that passed: proven at T3, receipt .keeper/state.json 2026-12-10T18:44:32Z
- [x] test_real_* pass at B7 and T3: proven at B7 (2026-12-10T17:57:27Z) and T3 (2026-12-10T18:44:32Z), receipt .keeper/state.json
- [ ] Registered at B8 (testlab/k check writes the row)
