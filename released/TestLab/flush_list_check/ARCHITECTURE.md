# ARCHITECTURE: flush_list_check V0.1 (BUILDER4, 8 Dec 2026; B7 and B8 by BUILDER2; status: registered at B8, equal to src/ after lab owner rulings 1 to 9)

## 1. Identity
| field | value |
|---|---|
| tool | flush_list_check (testlab/tools/flush_list_check), V0.1, test lab, owner seat BUILDER4, status DRAFT |
| reviewers | tester4 T1-T3, judge J1 (testlab/keeper/flow_one.toml) |
| asked by | STRATEGY, ASK.md; the owner's go (20:24:43Z); addendum C6 yes (20:32:36Z); lab owner rulings testlab/rulings/flush_list_check_1.md (8 Dec 10:45Z) , flush_list_check_2.md (8 Dec 13:30Z), flush_list_check_3.md (8 Dec 13:57Z, units) and flush_list_check_4.md (8 Dec 13:59Z, cost in percent) |
| related | checks EVENTCLOCK_MAG.parquet (sha16 3b8f5c3b73f42eaf), the list flush_entry reads; imports guard_v9g (tool_v4) from the --guard path and reads the table, the numbers store and prices only through it; runs testlab/tools/receipt as its own command |

## 2. Purpose and scope
2.1 Question: is the flush list right before any study uses it: checks C1 rebuild, C2 look, C3 missing, C4 size, C5 room, C6 keep, each with its pass line fixed before the run (ASK.md, addendum).
2.2 Not done: fix, re-pick or replace the list; decide whether a failed list is used (STRATEGY and the owner); find entry times (flush_entry); read any day outside the guard's allowed coin-days or from 1 Jun 2026; open the ONE_PLACE table, the numbers store or a price file other than through guard_v9g; read the old scripts; write a text document (SCOPE.md).
2.3 Users: STRATEGY runs the one command and reads summary.parquet and the C2 page (c2_look, c2_verdict); the owner receives any FAIL as it is; flush_entry uses the list only when C1-C5 pass.
2.4 Done: tester4's tests pass, the test_real_ ones on the real stores through the real guard: each check gives its known answer, a planted disallowed day (planted guard) and a planted sha16 mismatch each stop with a non zero exit and no result table, and a re-run gives the same rows.

## 3. Requirements
| id | the tool must (tests: tester4, T2) |
|---|---|
| F1 | check the sha16 of EVENTCLOCK_MAG, EVENTCLOCK, FLUSHALL_ROOM2, the floor rule and the keep list before any check; a mismatch stops, no result tables |
| F2 | read MAIN words (open_table), forced dollars (open_numbers) and prices only through guard_v9g; a guard refusal or a day on or after 1 Jun 2026 stops with an error, never a skip |
| F3 | C1: rebuild flush minutes and episodes from the written rule by separate code; c1_rebuild.parquet lists every difference with its reason |
| F4 | C2: 5 named + 5 seeded flushes, minutes -10..+5, dollars bn_l.v1 hl_l.v1 mk_l.v1, words from MAIN, the _l side test at t0; c2_look and c2_verdict |
| F5 | C3: 10 seeded very-large+ minutes not at any t0, each with its reason or empty, c3_missing |
| F6 | C4: per coin and part the 10 smallest by that part .v1 at t0, beside its .p10 and .p90 as stored, agrees by WORD_BANDS; FAIL "no word definition given" when --word-bands is absent |
| F7 | C5: room_before recount vs FLUSHALL_ROOM2 room_before within abs 1e-9 (EVENTCLOCK_MAG room_before never read), rescue minute recount for the rescued |
| F8 | C6: own3, small, late, keep from EVENTCLOCK (flush_id, m) vs the keep list, c6_keep; minute_missing never filled with 0 |
| F9 | summary.parquet one row per check; one receipt per check through the receipt tool run as a command |
| F10 | never change an input; never overwrite an output |
Non-functional: minutes per run (R11); 1 core; same rows in the same order on a re-run (fixed sort, stamped seed); memory: one coin-day of MAIN or numbers at a time, named columns only. Availability N/A (not a service).
Constraints: testlab/.venv, pyarrow 25.0.0; imports set at B4: pyarrow, pyarrow.parquet, pyarrow.compute, subprocess, random (the guard import needs more: section 19).
Owner laws: RULES.md R1-R14; lessons CL01-CL05, TL01-TL05, L-007-L-010, L-012 (set at B2).

## 4. Context
EVENTCLOCK_MAG + EVENTCLOCK + FLUSHALL_ROOM2 + FLOOR_RULE (sha16 only) + FLUSH_KEEP_V2 + optional WORD_BANDS, and guard_v9g (open_table MAIN, open_numbers NUM_COIN_dim6_forced in guard.NUM, prices, ALLOWED_CD) -> [flush_list_check] -> OUT_DIR c1..c6 parquets, summary.parquet, receipts -> STRATEGY, the owner, flush_entry. Contracts: answers.toml (B5, after ruling 2); receipt DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py.

## 5. Data
5.1 Inputs: every file an argument (answers.toml command and input), read as stored, never copied; each must exist and have its columns, else refused before any output. The numbers store path is the guard's own folder guard.NUM plus NUM_COIN_dim6_forced.parquet. MAIN and numbers column names and types are those of the real files (real_sample; keeper copy receipts/real_sample_schema.parquet), never assumed.
5.2 Outputs: c1_rebuild, c2_look, c2_verdict, c3_missing, c4_size, c5_room, c6_keep, summary (columns and keys as in answers.toml output_row and key_columns).
5.3 Time: UTC; minute keys int64 unix seconds of the minute end; t0 as stored; a coin-day is the guard's (d0, d0+86400], so a minute ending at 00:00 belongs to the day before; the close of the minute ending at t is the guard price of the 3 s bin ending at t (the last bin of the minute), and that price is already ln price (PX_COIN.npy, ruling 3 point 2).
5.3b Units (rulings 3 and 4): cost is read as stored in percent of price (0.17 = 0.17 %, HYPE 0.13), never turned into a fraction; move_pct(k) = 100 x |ln close(k) - ln close(k-1)|; a move in costs = move_pct / cost (0.34 % on a 0.17 coin = 2 costs); C2 price in costs = 100 x (ln close(m) - ln close(t0)) / cost, signed; never exp(), never close ratio - 1. room_before uses closes t0-61 .. t0-1 only; EVENTCLOCK minute k is its row m = k; nothing on or after 1 Jun 2026.
5.4 Empty and refused: no difference gives an empty reason; a missing stored value, numbers row or EVENTCLOCK row is a fail row, never 0; a stop writes REFUSED on stderr and no result table.

## 6. Design
6.1 Layers (names as in src/flush_list_check.py): L1 settings N/A (all arguments, R7, R13; constants at the top cite their source); L2 readers sha16, check_sha16, read_cols, read_flushes, by_id, read_eventclock, read_bands, load_guard (import from the --guard folder), and class Store (Store.words: guard.open_table per coin-day, layer MAIN, with MAIN_FILTER pushed into the guard read; Store.numbers_at: guard.open_numbers per coin-day, named columns, a coin with no NUM file gives empty dollars, 5.4; Store.close and Store.load_closes: guard.prices, one call per run of allowed days; Store.check_day: the 1 Jun 2026 cutoff); L3 compute word and level (each distinct text parsed once), is_flush_minute, episodes, window_ok, move_pct, room_before, rescue_t, class World (words of every allowed coin-day, flush minutes, episodes, a minute -> episode map ep_at, why_not_kept, kept), c1_rebuild, c2_look (the side test inside), c3_missing, c4_size, c5_room, percentile, c6_keep, summary_row, phase (one stderr timing line per phase, ruling 6), compute, to_table; L4 writers write_parquet (never overwrite), find_receipt_tool, input_fp, write_receipt (the receipt tool as a child process); L5 parse_args, main.
6.2 Flow: parse args, sha16 checks, load guard, coin-days needed (flush days, look-back, C3 draws) checked against guard.ALLOWED_CD and read one at a time, C1 .. C6 in order on all 2,735 flushes, write the 8 tables, 6 receipts, exit.
6.3 Quantity register:
| quantity | defined in | source |
|---|---|---|
| very-large+ | is_vlplus | decisions.toml flush word |
| flush minute | flush_minutes | decisions.toml flush minute |
| episode, t0 | episodes | decisions.toml episode and t0 |
| room_before, kept | room_before | decisions.toml room_before and kept |
| rescued, rescue_t | rescue | decisions.toml rescued |
| usd_bn, usd_hl, usd_mkt | read_numbers | decisions.toml C2 forced selling dollars |
| side_ok | side_test | decisions.toml C2 side |
| usual_p10, usual_p90, agrees | c4_size | decisions.toml C4 |
| own3, floor, small, late, keep | c6_keep | decisions.toml C6; percentile between two flushes: section 19 |
6.4 One process; the guard imported once in it; one child per receipt through subprocess; no threads.
6.5 Exit codes: 2 bad or missing input; 3 sha16 mismatch, guard refusal, output exists or receipt tool fails; 0 written (a FAIL check still exits 0, its FAIL written as it is).
6.6 Named columns only; per coin sorted arrays; no caches on disk.
6.7 Each table sorted by its key columns; seeded draws from random.Random(SEED); no wall clock in the tables.
6.8 Extension: a new check is one more function and one more table and summary row; nothing shared changes.

## 7. Interfaces
The answers.toml command: testlab/.venv/bin/python -B testlab/tools/flush_list_check/src/flush_list_check.py with --flushes --guard --eventclock --room-list --floor-rule --keep-list, optional --word-bands, --seed --out. No --numbers: the guard names its numbers folder. GUARD_V9_RUNID from the environment. TOOL.json N/A: the lab card holds the command.

7.1 The card's one command, word for word (B8):

testlab/.venv/bin/python -B testlab/tools/flush_list_check/src/flush_list_check.py --flushes EVENTCLOCK_MAG.parquet --guard GUARD_V9G.py --eventclock EVENTCLOCK.parquet --room-list FLUSHALL_ROOM2.parquet --floor-rule FLOOR_RULE_20261207T203258Z.txt --keep-list FLUSH_KEEP_V2_20261207T203258Z.parquet [--word-bands WORD_BANDS.parquet] --seed SEED --out OUT_DIR (lab owner rulings 1 and 2, testlab/rulings/flush_list_check_1.md points 1-4 and flush_list_check_2.md points 1-5: every input is a store as it is. Real values: the five handoff files in ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/, --guard ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py. The tool imports guard_v9g from the folder of that path, which turns on its open hook, and reads the table words (guard.open_table, layer MAIN), the forced dollars (guard.open_numbers on the guard numbers store NUM_COIN_dim6_forced.parquet in the guard folder guard.NUM, ruling 2 point 1) and the closes (guard.prices) only through it: no --words, --closes, --numbers or --allowed-days, the allowed coin-days are the guard ALLOWED_CD. GUARD_V9_RUNID is taken from the environment as the guard does. --word-bands is optional: with none, C4 is FAIL "no word definition given" (ruling 1 point 4, ruling 2 point 3). SEED is the integer stamped before the run for the C2 and C3 draws (ask: a seed stamped first). Before any check the tool compares the sha16 of EVENTCLOCK_MAG (3b8f5c3b73f42eaf), EVENTCLOCK (b17998a205a80f66), FLUSHALL_ROOM2 (114867ebfe0a8d9d), the floor rule (e30d771e482857fb) and the keep list (c6c7f38d5e9fb243) and stops with an error, a non zero exit and no result tables on a mismatch (addendum: "Check both sha16 before use", ruling 1 point 3, ruling 2 point 4). The floor rule file is read only for its sha16, its rule is coded from its written words (decisions C6). The receipt tool testlab/tools/receipt is run as its own command through subprocess, never imported)

7.2 Files of src/: src/flush_list_check.py (the one file; entry main(argv), run by the command above).

7.3 Checks passed, each with its step and receipt:
- tests, coverage, planted faults and speed: proven at B7 and T3, receipt receipts/receipts.parquet.
- real days, both halves (real_first 1.0, real_second 1.0, 20:20Z, ruling 9): proven at V1, receipt receipts/receipts.parquet (verdicts receipts/REAL_FIRST.parquet and receipts/REAL_SECOND.parquet).

## 8. Implementation
Python 3.11, pyarrow 25.0.0 (parquet read and write, compute for sorts and joins), random for the seeded draws, subprocess for the receipt tool (B3, B4); guard_v9g imported by path as flush_entry and trade_sim do. R13: with for every open, no bare except, no machine path in src (the guard path is an argument, the numbers folder is the guard's), -B, ruff and pyright clean. C1 and C5 are separate code from the written rule; the old scripts are never read. Shared code N/A.

## 9. Where everything is placed
Home testlab/tools/flush_list_check: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/flush_list_check.py, tests/. Outside: inputs, the guard and OUT_DIR from arguments.

## 10. Settings
N/A: all arguments (R7, R13).

## 11. Running it on the Mac
N/A: run directly in the lab with the guard's store mounted, minutes.

## 12. Tests
Tester4's tests at T2. Proof of meaning: planted tables and a planted guard with guard_v9g's names (NUM, open_numbers included), hand-known answers per check; test_real_ runs on the real stores through the real guard, one on the guard's day edge, one asserting C4 FAIL with no --word-bands. Guards: paths at B7 level 1, mutants at T3. Change gate N/A.

## 13. Release and install
N/A: test lab tool; B8 registers it.

## 14. Operations
Watch the exit code, summary.parquet and the receipts. Runbook: the section 7 command on the real inputs with the stamped seed, once the tests pass.

## 15. Safety
Inputs read only; never overwrites; writes only in OUT_DIR (the guard writes its own OPENLOG_V9); stops before any check on a guard refusal or a sha16 mismatch.

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, testlab/rulings/flush_list_check_1.md to flush_list_check_9.md (5: real days yes; 6: the 900 s real run, phase timing; 7 and 8: the V1 judge on coins with no NUM file; 9: the X1 door).

## 17. Decisions (each in decisions.toml)
| id | decision | source |
|---|---|---|
| D1 | very-large+ = very large, huge or extreme |, PICK_RULE.md |
| D2 | flush minute rule, episodes joined at gap 5 min or less, t0 first flush minute | |
| D3 | room_before over closes t0-61..t0-1, kept at 0.35 inclusive; rescued at 3 costs within 3 min; moves 100 x abs log move in percent, cost in percent as stored; C2 price in costs signed |, ruling flush_list_check_3.md |
| D4 | C1-C5 samples and pass lines; C4 bands from WORD_BANDS (optional), .p10/.p90 printed as stored; C5 stored values from FLUSHALL_ROOM2 only |, ruling flush_list_check_2.md |
| D5 | C2 dollars bn_l.v1 hl_l.v1 mk_l.v1 through open_numbers; the _l side tested at t0, never switched to _s | ruling flush_list_check_2.md |
| D6 | input sha16 stamps, five files, checked before use | ruling flush_list_check_2.md |
| D7 | C6 own3, small, late, keep from EVENTCLOCK (flush_id, m) and its pass line | |
| D8 | any FAIL written as it is; the list never fixed | |

## 18. Words used
flush: one row of EVENTCLOCK_MAG. very-large+: a forced word very large, huge or extreme. flush minute: a coin minute meeting the PICK_RULE point 1 rule. episode: flush minutes of one coin joined at gap 5 min or less. t0: close of the first flush minute of an episode. cost: the round trip in percent of price as stored (0.17 = 0.17 %). move_pct: 100 x abs(ln close(k) - ln close(k-1)). allowed coin-day: a member of guard_v9g.ALLOWED_CD. part: bn (Binance), hl (Hyperliquid), mk (market). own3: bn_l + hl_l summed over m = 0, 1, 2.

## 19. Risks, open questions, what to revisit
| item | kind | who |
|---|---|---|
| how the coin 10th percentile of own3 falls between two flushes (interpolation): not in the floor rule | question | judge at B7, or STRATEGY |
| the order of C3 reasons when more than one fits | question | judge at B7 |
| C4 "10 smallest by forced $": ruling 2 names "that column" but not which part ranks; builder reads it per coin and per part | question | judge at B7, or lab owner |
| the B4 imports leave out hashlib (sha16), argparse, sys and importlib (the guard import by path); the code also uses datetime, math, re, time, types, pathlib and typing (stdlib); B7 level 1 passed with them | settled at B7 | keeper |
| SOL and HYPE have no NUM_COIN_dim6_forced.parquet: their C2 and C4 rows are fail rows with empty dollars (5.4, ruling 7) | data gap | STRATEGY |
| the MAIN and numbers column names were not opened by the builder (shell refused, Read refuses parquet); they come from ruling 2's facts and the keeper's real_sample schema copy | risk | builder at B7, from that copy |
| WORD_BANDS is not handed over; without it C4 is FAIL with a note (rulings 1 and 2) | risk | STRATEGY |
| importing guard_v9g may be refused in the sandbox (its OPENLOG_V9 write) | risk | TESTLAB seat (ruling 1) |
| receipt pass_line_utc: when decisions.toml was stamped | question | judge at B7 |
| ruling 4 writes the move as 100 x abs(p1/p0 - 1) / cost, ruling 3 as the log move (guard prices are ln price, only it meets 1e-9); the design follows ruling 3, same unit and example | question | lab owner |

## 20. Release checklist
N/A: not released; the keeper's steps stand in for it.
