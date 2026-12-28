# TRUTH_PATH: the card (edition 10)

**Edition 10 (ARC for the JUDGE, 7 Oct 2026, board spA; FOR ARC 12:31:06Z (3): the Book lean, peak 6 GB at most)** = CARD_TRUTH_PATH_V8.md (b61e9282422d9d59) with ONE change, the producer EDITION 5, MEMORY ONLY: code/prod_TRUTH_PATH_v5.py 6fce73b298e7facf = edition 4 (prod_TRUTH_PATH_v4.py 9544f3f6109adf50, imported whole and checked by its sha16) with rule 5's Book built lean (LeanBook): the same arithmetic on the same elements in the same order, day by day on each pack's good rows only (kg = the later of stamp and arrival, per day), each day's pack dropped from its reader as soon as its good rows are taken, every temporary freed once used (the mid sums joined after the sort), and the freed pages given back to the system after each day and each Book (libmalloc's malloc_zone_pressure_relief: macOS otherwise keeps them in the RSS the build samples; probe 8959: 2,853 MB in use against 6,803 MB RSS); day() and at() are edition 1's steps line for line on LeanBook (edition 5's own coin_job, so a spawned worker imports edition 5). Every rule, value, row, flag, order and stamp unchanged. The day driver: work_ARC/speed/tp5/drive_l0b_TRUTH_PATH_v9.py 9ffbadd286bf6d86 (= work_ARC/tp/drive_l0b_TRUTH_PATH_v5.py d290ea7c182b0d94 imported whole, with the keep of the keep driver v6 and the day() its chain calls by name = edition 5's; the keep is named by the sha16 of the TRUTH_PATH edition in force, TPKEEP_<D>_6fce73b298e7facf, as its readers drive_fid_TRUTH_GN_v5 look for it; its rows are edition 4's rows byte for byte).

| test | job | result |
|---|---|---|
| T2 | job 8994: edges_check_v14 --card CARD_TRUTH_PATH_V8 --selftest (the rules and cases unchanged): all expectations hold | PASS |
| T1 | job 8994: prove_TRUTH_PATH_v6 cf02030fc60c41ca (TP3's prover 4 through edition 5): 45 cases of EDGES_TRUTH_PATH_V4, the built form and the one clock on 48,085 rows of 41 cases | PASS |
| BREAKS | job 8994: the control clean on 19 cases; BG1 to BG5 (the one clock) caught; the LeanBook's own lines: BL1 a bad row stands (E13, E14), BL2 bid plus bid (E24 to E30), BL3 a row stands by its stamp (per-day kg line; E5, E7), BL4 the first row stands (E6), BL5 a day with no file present (E3, E19): all caught | PASS |
| T3 | the T5 file is the built edition 4 part, whole text: edition 4's T3 (job 8377) holds for it as it is | PASS (carried) |
| T4 | job 8994: t4_TP3_v2 on both T5 files: every row stamped | PASS |
| T5 whole text | job 8994, through drive_db2_ruled_v1 and the driver v8, the pool's banner: 20 Jul r7 f3ca0e1859720330 = built f3ca0e1859720330, 21 Jul r7 7e4373dd7a66fb17 = built 7e4373dd7a66fb17; the keeps made | PASS |
| keep and readers | job 9025 (exit 0, edition 5 in force in a test register, DB2_PE work_ARC/speed/tp5/pe_tp5/PRODUCER_EDITIONS_TP5_TEST.tsv 8397074ab4e97f7b): TRUTH_PATH through the driver v9 (20 Jul r7 f3ca0e1859720330, 21 Jul r7 7e4373dd7a66fb17 = built; keeps TPKEEP_<D>_6fce73b298e7facf), then TRUTH_GRADE and TRUTH_NET through drive_fid_TRUTH_GN_v5 --keep: TPKEEP USED, 20 Jul 3a5a623f5ff10857 and 46569082ab498c1a, 21 Jul d4e1a0001a1d796e and c75f2423b1dc6a33 = built | PASS |
| cost | job 8994 (driver 8, the same day()): 20 Jul max RSS 3,770 MB, cpu 71.2 s, wall 67.1 s; 21 Jul 3,167 MB, cpu 58.0 s, wall 56.5 s (edition 4 with the keep driver, job 8896: 12,620 and 10,507 MB; pool 8834: 14,505 MB) | peak under 6 GB |

Edition 8 follows.

# TRUTH_PATH: the card (edition 6)

**Edition 6 (TP3, the JUDGE lane, 6 Oct 2026, board item p1)** = edition 5 (CARD_TRUTH_PATH_V5.md ebab20ac2ffd593c) with only the results of edition 5's tests written in part 5 (the last table, jobs 8376 and 8377, every test PASS); text only: no rule, case, value, setting, producer or file changed.

**Edition 5 (TP3, the JUDGE lane, 6 Oct 2026, board item p1: option A on the one clock)** = edition 4 (CARD_TRUTH_PATH_V4.md da55b615a0a8b68a, ruled YES by the JUDGE, hb/JUDGE.txt FOR TP3 12:08:28Z) with the built day on the one clock: every row of the built day stands at the first mark of the 5-second base grid at or after the moment it is known, and is known at that same mark; every row keeps its own moment in its flags as AT:<us>, right after its STEP (a path point as in edition 4; ENTRY, FILLED and an empty PATH now too, since their stamp is no longer their moment). Why: the owner (quoted in hb/JUDGE.txt FOR CLK 14:10:50Z):; the JUDGE's one-clock rule (the same line:; the owner's confirmation pending) and FOR TP3 . The fires are not on that grid (volat_l0b/20260720 = 20260720_r4, TRUTH_PATH.tsv.gz: 0 of 230 ENTRY rows on a 5 s mark, the engine's times in 10 ms steps; 20260917: 2 of 426), so edition 4's e + W is not either. Changed, nothing else: rule 14 (the one clock; AT on every row); rule 17 (AT on every row); part 2 (the stamps table: as_of, known_at; the built day); part 1 (How to read it); part 4 (the built day's time: E38 and E41 read the AT of ENTRY, FILLED and PATH; new cases E42 to E45, off the grid and across 00:00); part 5 (the T4 row; edition 4's results; the tests of this edition). Unchanged: every value, setting, empty reason, flag code and stamp of a value, and day, at and fire_rows (day's T5 digest unchanged: 17 Sep 4f6094264f374dc1, 20 Jul b3a0e087d71daeed); the producer code/prod_TRUTH_PATH_v4.py = code/prod_TRUTH_PATH_v3.py (938818ccf644cf8e) imported whole and checked by its sha16 at import, each of its l0b rows moved onto the grid by one function, grid(t); the reading code/oracle_TRUTH_PATH_v2.py (8dcd2d196d04e8ec) and SETTINGS_TRUTH_PATH_V1.tsv unchanged. The crossing left outside this producer: the readers that call day (TRUTH_GRADE, TRUTH_NET, TRUTH_MINUTE, WORDS, TRUTH_TRAIL) still get e + W and write their own rows off the grid; each moves onto the grid at its own door (the one-clock rule's editions). A reader at a mark T sees the same values either way (t <= T exactly when grid(t) <= T); only the written stamps differ, and the checker's joins of WORDS rows to this file's S03 marks show that difference until WORDS is on the grid too (part 5, readers).

**Edition 4 (TP3, the JUDGE lane, 6 Oct 2026, board item p1: option A)** = edition 3 (CARD_TRUTH_PATH_V3.md 07fd3b2cfc3c5614) with one time law in the built day: every row stands at the end of what it reads and is known then; a path point's own moment is kept in its flags as AT:<us>, right after its STEP. Changed, nothing else: rule 14 (part 3: the built day's time; edition 3's exception is gone); rule 17 (the flags form with AT; the key); part 2 (the built day's rows; the stamps table); part 1 (How to read it); part 4 (new structure cases E38 to E41, read in the built form, at l0b); part 5 (the T4 row; the tests of this edition, at the end). Unchanged: every value, setting, empty reason, flag code and stamp of a value, and day, at and fire_rows: the producer code/prod_TRUTH_PATH_v3.py = edition 2 (prod_TRUTH_PATH_v2.py f079b2198f9a1d24) imported whole and checked by its sha16 at import, with l0b written anew (its point rows only); its l0b driver ${DATA_DRIVE}/judge_scratch/work_TP3/drive_l0b_TRUTH_PATH_v3.py = FID's work_FID/drive_fid_TRUTH_PATH_v1.py (22e2e885e517912e) calling edition 3 and reading a point's moment from AT in its checks; the reading code/oracle_TRUTH_PATH_v2.py (8dcd2d196d04e8ec) and SETTINGS_TRUTH_PATH_V1.tsv unchanged; day's T5 digest unchanged (17 Sep 4f6094264f374dc1, 20 Jul b3a0e087d71daeed): only the written text of the built day changes. The rulings written in: the owner unparked option A to run now (6 Oct 2026 10:1xZ; board PLAN_v58 c7eb4e9598dbf7c3 item p1); TP3's option paper (work_TP3/OPTION_A_FOR_THE_OWNER_V1.md 61f1fdea212ed34c, kept in /Volumes/Expansion/judge_scratch_archive/work_TP3.tar.gz since 6 Oct 08:03Z): and. The owner's ruling 16 stands (one row per path point, in the l0b file form); what changes is TP1's OPEN 1 A (rider 4 line 30: a point at its own time, known at e + W), ruled on 5 Oct with TP1's choices.

**Edition 3 (TP3, the JUDGE lane, 5 Oct 2026, board item 1y)** = edition 2 (CARD_TRUTH_PATH_V2.md 25c91858a93f8cc7) with the built day written as it is built, as ruled; text only: rule 14 (part 3) names the built day's time form, THE ONE EXCEPTION, and says day() and at() keep as_of = known_at = e + W; rule 17 and the built day's rows (part 2) give a row's key with its STEP, (name, coin, as_of_us, fid, STEP); part 1's "How to read it" and the stamps table (part 2) point to rule 14; the T4 note (part 5, at the end). No value, setting, case, answer, producer, reading or file changed: the producer stays code/prod_TRUTH_PATH_v2.py (f079b2198f9a1d24), whose built rows already have this form (TP3's reading: ${DATA_DRIVE}/judge_scratch/work_TP3/STEP1_TP3_V1.md 521a503a6970bd1c), so edition 2's tests stand. The rulings written in: the owner's ruling 16 (judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100 line 20: "TRUTH_PATH IN THE BUILT DAYS: one row per path point, in the l0b file form"); TP1's choices, ruled as recommended (OWNER_RULINGS_20261005_RULED_V2.md 4e2f678c75f811eb item 2: "ruled as each agent recommended (A where an A is named)"), among them TP1's OPEN 1 A (DRAFT_UI_INTERFACE_V1_50_RIDER4_TRUTH_PATH.md 0b93ba1f435ced35 line 30: "e + W, the path's own known_at (hindsight; the one exception to V1.50's rule above)"); the JUDGE's overnight ruling on the owner's leave (OWNER_RULINGS_20261005_OVERNIGHT_V1.md 5d8b7ef46c127ff0; JUDGE_JOURNAL.tsv line 156, 2026-10-05T21:19:23Z: "the ruled exception STANDS tonight (TP3's C: a path point at its own time, known_at e + W ...) and the key holds STEP (B)"). TP3's option A (every row at e + W, the point's own moment in a flag AT:<us>) is not in this edition: it goes to the owner's morning review (${DATA_DRIVE}/judge_scratch/work_TP3/OPTION_A_FOR_THE_OWNER_V1.md). The checker's side is XDAY's (board 6k).

**Edition 2 (FID, the JUDGE lane, 5 Oct 2026, package FID, board item 1g)** = CARD_TRUTH_PATH_V1.md (95ca19edd6927cf4) plus THE FIRE ID FORM, nothing else changed: rule 17 (part 3), the built day's rows (part 2), case E37 (part 4), the tests of this edition (part 5, at the end). Producer: code/prod_TRUTH_PATH_v2.py (f079b2198f9a1d24) = code/prod_TRUTH_PATH_v1.py (c470cd10d20d1e55) imported whole and checked by its sha16 at import (every value, row, call and stamp of that edition unchanged), plus l0b(out, fires); the form's one helper code/l0b_fire_form_v1.py (ddabd763d8519738). Settings registers/SETTINGS_TRUTH_PATH_V1.tsv and the reading code/oracle_TRUTH_PATH_v2.py unchanged (the new case is a structure case: its exact flags are checked by T1).


Producer TRUTH_PATH: the path of a fire after its entry, the base of every truth number. 1 metric of the census (filled) and the path itself in 6 settings. Streams: the fire list through prod_reader_fire_list_v1.py (bd163d9fe632c1b3; spec SOURCE_SPEC_fire_list_V2.md), the top of book through prod_reader_book_ticker_v2.py (188dc357dba91bd1; spec SOURCE_SPEC_book_ticker_V2.md), quotes beside, switched off, through prod_reader_quotes_v2.py (ffaced29df3c7b2c). Brief: BRIEF_TRUTH_V1.md. Definitions: the owner's THOUGHT_PROCESS_V2.md (0d4e3bf9bf621462) s1 and s2. Status: defined; build and test next. No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** For one fire (one row of a fire list: a coin, an entry moment e, a side), the price after the entry: the mid of the coin's top of book at every moment from e to e + 60 minutes and to e + 240 minutes, in points (percent of the entry price), net of the fee, for the fade (the fire's side: a LONG fire buys) and for the ride (its mirror). Beside it the entry price, and filled.

**What it is used for.** Every truth number is built on it: TRUTH_GRADE (the offer, the heat before it, the line, the verdict) and TRUTH_NET (the money ladder) read its rows. It is hindsight: what the price did after the fire. It is never an input at the fire (the hindsight law, CARD_WORDS_V2 rule 13; brief s6).

**How to read it.**
- A path value is points net of fee. For the fade of a LONG fire: (mid now / mid at entry - 1) x 100 - 0.09. At the entry both paths stand at -0.09: every path starts at minus the fee.
- The ride is exactly the fade's mirror less two fees: ride = -fade - 2 x 0.09 (s2).
- 0.41 on the fade means the mid stood 0.5 percent above the entry for a LONG fire: the offer of +0.5 is not reached yet (+0.5 is net: 0.59 percent of price).
- Empty = the book was not there: no file, or silent longer than 30 s inside the span read (a feed hole, never a quiet market, SOURCE_SPEC_book_ticker_V2 F7). The reason says which. Never read empty as 0.
- Known at the end of its window, e + 60 or e + 240 minutes, never at the fire. In the built day every row keeps that law on the one clock: each point of a path stands at the first 5 s mark at or after e + W and is known then; its own moment is in its flags, AT:<microseconds> (rule 14). Read the file by as_of or by known_at: the same rows. Draw a path by AT.
- Thin: a coin off the week's roster may have no book_ticker file (17 Sep: ALGO, FET, OP, STX and TIA have quotes files and no book_ticker file); its fires have no path, their quotes path is beside.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)








**The five decisions.** None at the fire: a path is hindsight. After the fact every decision is scored against it: entry by the offer and the heat (TRUTH_GRADE on S03, S05), side and fade or ride by S03 against S05, exit by the ladder (TRUTH_NET on S02 to S05), why: none.

**The settings.** Blanks: the entry (fade: the fire's side; ride: the mirror), the window W, what is given.

| Setting | Entry | Window | What | Metrics |
|---|---|---|---|---|
| S01 | both | the moment e | the entry price: the mid of the top in force at e, USDT | none (the base of the paths) |
| S02 | fade | 60 min | the fade's path from e to e + 60 min | none (read by TRUTH_NET, W 60) |
| S03 | fade | 240 min | the fade's path from e to e + 240 min | none (read by TRUTH_GRADE and TRUTH_NET, W 240) |
| S04 | ride | 60 min | the ride's path from e to e + 60 min | none (read by TRUTH_NET, W 60) |
| S05 | ride | 240 min | the ride's path from e to e + 240 min | none (read by TRUTH_GRADE and TRUTH_NET, W 240) |
| S06 | both | the fire | filled: 1, or empty with its reason | filled |

The census holds no path metric: the old record kept the paths in a store (POOL_all.npz, old values, never a source). Every metric of the brief's family is in exactly one setting of the three truth producers: filled here, the 38 gradings in TRUTH_GRADE, the 80 nets in TRUTH_NET.

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for the fires of a day D:

| Input | File | Days read |
|---|---|---|
| the fires | the caller's argument: the list's rows, made by fire_rows(kind, D) from prod_reader_fire_list_v1.py's pack (positions: rows_<D>.jsonl and rows_<D+1>.jsonl; engine: layer2_fires_<D>.jsonl; replay: FIRES_<D>.tsv of the chain's index) | D |
| the top of book | book_ticker_<SYMBOL>_<day>.csv.gz through prod_reader_book_ticker_v2.py | D; D+1 when a window reaches 24:00; D-1 when e is within 30 s after 00:00 |
| quotes (beside) | quotes_<SYMBOL>_<day>.csv.gz through prod_reader_quotes_v2.py | the same |
| the roster | knowledge/roster/ROSTER_<monday>.csv: the coin's Binance symbol (A1 rule 14) | the week of D |
| the fee | testbed/e1_market_weather/E1_DIALS_V1.json, fee_pp (980cdc5c5d09d9bf: 0.09) | |

Store: the Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures; the fire lists under the forensics root.

**Outputs**, per setting, for every fire of the rows given, keyed by the fire's fid (positions: the position's pid, coin|second|side):
- S01: the entry price, USDT, exact (half the bid plus the ask of the row in force at e).
- S02 to S05: the path of the window: its value at each whole minute (k = 0 to W/60: the row in force at e + 60k s) and every new high and new low (each row in force in (e, e + W] whose value is above, or below, every value since e, with its moment). Read out as: the close (the value at e + W, the row's value), the value at a minute, the highest and the lowest value, and the seconds after e when each was first reached. Points, written to 6 decimals.
- S06: 1, or empty with its reason.
- at(e', fire): the read at a moment e': empty NOT_YET before the setting's known_at, else the day's row.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | TRUTH_PATH, its readers and stamper, each with sha16 |
| source | every file read (book_ticker, quotes, the roster, the dials, the fire list's sources), each with sha16 |
| as_of | the end of what the value reads: e + W for S02 to S05, e for S01, the card's resolved_t for S06; in the built day every row at the first 5 s mark at or after that moment (the one clock), its own moment in AT:<us> (rule 14) |
| known_at | as_of: a truth number is known at the end of what it reads (brief s6); in the built day the same mark as as_of on every row, no exception (rule 14) |
| age_at_entry | e less as_of: -3,600 s or -14,400 s for a path (hindsight), 0 for S01 |
| max_staleness | 30 s, the book's normal gap (SOURCE_SPEC_book_ticker_V2 O2) |
| stale | true when the value is empty because the book went silent (FEED_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off: every setting S01 to S05 on the quotes stream (V-QUOTES, named <setting>.quotes_off), the JUDGE's ruling of 4 Oct.
- Empty reasons: NO_FILE, FEED_HOLE, NOT_YET, NO_CARD.
- Flags: BAD_INPUT, OFF_ROSTER.
- A changed file: REFUSED, nothing written (A1 rule 15).

- **The built day (FID, rule 17; editions 4 and 5, rule 14)**: l0b(out, fires) gives the rows the l0b driver writes, one row per path point (ruling 16), TP1's form with this edition's time: every row's flags 'FIRE:<fid>,STEP:<step>,AT:<us>[,<the producer's flags>],fid=<fid>' (STEP M<k>, H<j>, L<j>, ENTRY, FILLED or PATH); every row stands on the one clock, at the first 5 s mark at or after the moment it is known, and is known then, its own moment in AT (rule 14); the key of a row is (name, coin, as_of_us, fid, STEP): every point of a path shares one as_of_us (rule 17). Every row of a fire carries 'fid=<fid>' after its flags; the fid is the row's key and AT a row's moment, neither a code of its value, so the reasons and flags lines of this part are unchanged.

## 3. Where the information comes from, and how it is processed

**Source.**
- The top of book (SOURCE_SPEC_book_ticker_V2, quoted there word for word): one row per message of Binance's bookTicker channel, the best bid and the best ask; timestamp = the message's event time E, local_timestamp = its arrival at Tardis; the file of a day reads as cut by arrival (F4); the reader keeps every row and marks a bad one (why 1 FIELDS, 2 STAMP, 3 NOT_NUMBER, 4 NOT_POSITIVE, 5 EMPTY_SIDE, 6 CROSSED); a silence over 30 s is a feed hole, never a quiet market (F7, O2).
- The fire list (SOURCE_SPEC_fire_list_V2): a position is one (coin, second of t, trade_dir) of the cards, t the card's entry (1 decimal), resolved_t when it closed, trade_dir our side (the owner's LONG = we buy), every position of the 6 days an EXHAUSTION card that resolved; a trigger (engine, replay) has t, dir (the trigger's side), mode and trigger_type, and no card. No field of either list says filled.
- The fee: fee_pp of E1_DIALS_V1.json (E2_DEFINITION_V3.md line 33 names it the fee), an owner's number.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The fires are the rows the caller gives (the list's rows as an argument). fire_rows(kind, D) makes them through the fire list reader: positions: one per position of D, neither bad nor repeated (p_bad, p_dup), fid its pid, e its p_t, side its trade_dir, its card's resolved_t; engine and replay: one per row of trigger_type CUSUM, CUSUM_W30 or CUSUM_W40, neither bad nor repeated, fid its fid, e its t, side the opposite of its dir (a fade trades against its trigger, Q-L1). [brief s5 OPEN-1: the list is an argument; Y3 rule 1 for the trigger types; OPEN-L]
2. The entry moment e is the fire's t, exact to the microsecond. [spec OPEN-2 A; OPEN-P2]
3. The fade trades the fire's side (+1 buys, -1 sells), the ride the mirror. [s1; brief s2]
4. The book: the coin's book_ticker rows through the reader, the symbol from the week's roster (binance_symbol: PEPE is 1000PEPEUSDT), else <COIN>USDT flagged OFF_ROSTER:<COIN>. Days read: D; D+1 when e + W is at or after 24:00 of D; D-1 when e is within 30 s after 00:00 of D. [the JUDGE's ruling of 4 Oct: book_ticker is the top of book; A1 rule 14]
5. A row stands for a moment u when it is good (the reader's bad is false), stamped at or before u and received by u; the row in force at u is the last such row in file order, the files of D-1, D and D+1 read as one in that order (the book does not reset at midnight). Its standing moment is max(stamp, arrival). A bad row never stands. [the readers' in_force rule; SOURCE_SPEC_book_ticker_V2 O4 A]
6. The price of a row is its mid, (bid + ask) / 2: exact as q = bid_px + ask_px in the file's price units. [OPEN-P3 A]
7. The entry price (S01) is the mid of the row in force at e. It stands when that row's standing moment is at most 30 s before e; else S01 and every path are empty FEED_HOLE, stale. No row in force: FEED_HOLE. [spec F7, O2]
8. The fade at a moment u is side x (q(u) - q(e)) / q(e) x 100 - fee; the ride is -side x (q(u) - q(e)) / q(e) x 100 - fee, which is -fade - 2 fee (s2). fee = 0.09 points, never changed. [s2; brief s2]
9. A path of window W (60 or 240 minutes) has a value only when its span [e, e + W] is read whole: every file it needs is there, else empty NO_FILE (not stale); and the book is never silent over 30 s inside it: two standing moments in a row more than 30 s apart from the entry's row on, or the last standing moment more than 30 s before e + W, is empty FEED_HOLE (stale). NO_FILE before FEED_HOLE. A file with no row is there: the book is silent. [as rule 7; A1 E26 for the empty file]
10. A path holds its value at each whole minute of its window (k = 0 to W/60: the row in force at e + 60k s) and its new highs and new lows: each row in force at a moment of (e, e + W] whose value is above (below) every value since e, the entry's included, with its moment. The read-outs: the close at e + W; the value at a minute; the highest and the lowest value and the seconds after e when each was first reached (0 when it is the entry's).
11. Values in points are exact fractions, written rounded once to 6 decimals, a half away from zero; a producer built on this one compares levels on the exact integers, never on the written value. S01 is exact (q / 2 at the file's price scale).
12. A bad row (any why) stamped inside a span read, [e - 30 s, e] for S01 and [e - 30 s, e + W] for a path, leaves the value as rule 5 gives it and flags it BAD_INPUT:<COIN>; a bad row with no valid stamp flags every value whose span touches its file's day. An empty value carries no flag. [A1 rule 10, A1 O8; Y3 rule 15]
13. filled (S06): 1 for a fire of the positions list (a card: a paper position the engine opened at t and closed at resolved_t), as_of and known_at the card's resolved_t; empty NO_CARD for a fire of a trigger list. [OPEN-F A]
14. Time: as_of = known_at = the end of what the value reads: e + W for S02 to S05, e for S01, resolved_t for S06. at(e', fire) is empty NOT_YET when e' is before that moment (as_of and known_at e', not stale), else the day's row. [brief s6] day() and at() keep this law: one row per path, at e + W, known at e + W. **The built day keeps it on every row, on the one clock (edition 4, option A; edition 5, the 5 s grid):** l0b(out, fires) writes one row per path point (S02 to S05 and their quotes beside) and one row for ENTRY, FILLED and an empty PATH; a row whose value is known at the moment t (e + W for a path point and an empty PATH; e for ENTRY; for FILLED the as_of of day()'s row: the card's resolved_t, or e for an empty NO_CARD) stands at as_of_us = known_at_us = grid(t), the first mark of the 5-second base grid at or after t: grid(t) = ceil(t / 5,000,000) x 5,000,000 microseconds since 1970-01-01 00:00:00 UTC (t itself when t is on a mark; every UTC day starts on a mark). So a row is never stamped before it is known, and at most 4.999999 s after. Every row keeps its own moment in its flags as AT:<microseconds since 1970-01-01 UTC>, right after its STEP: of M<k>, e + 60k s; of H<j> and L<j>, the moment that record first stood (rule 10; H0 and L0 at e); of the close M<W>, e + W; of ENTRY, e; of FILLED, t; of an empty PATH, e + W. So no row of the built day is known after its as_of: the rows dated by a moment T (as_of_us <= T) and the rows known by T (known_at_us <= T) are the same rows, and neither holds a point of a path whose window is still open at T. A reader at a mark T sees the same rows as with the exact moments (t <= T exactly when grid(t) <= T); only the written stamps move. A row's own moment is read from AT, never from as_of_us. W is a whole number of 5 s marks, so grid(e + W) = grid(e) + W: the points of a path stand W after its ENTRY row. A fire less than 5 s before 00:00 has its ENTRY at 00:00:00 of D+1, in D's file (E45). [the owner, 6 Oct 2026 10:1xZ, option A unparked to run now: board PLAN_v58 c7eb4e9598dbf7c3 item p1, "TRUTH_PATH option A (every path point at e + W)"; TP3's option paper OPTION_A_FOR_THE_OWNER_V1.md 61f1fdea212ed34c: "Every row at e + W: as_of = known_at = e + W" and "The point's own time kept in a flag, AT:<microseconds>"; it replaces edition 3's exception, TP1's OPEN 1 A (rider 4 line 30); the owner, quoted in hb/JUDGE.txt FOR CLK ; the JUDGE's one-clock rule there (the owner's confirmation pending) and FOR TP3 ]
15. Beside S01 to S05, switched off: the same rules 4 to 14 on the quotes stream through prod_reader_quotes_v2.py (V-QUOTES, <setting>.quotes_off). [the JUDGE's ruling of 4 Oct]
16. Every file is checked against its expected sha16 when the caller gives the list: a changed file stops the run, REFUSED, and nothing is written. [A1 rule 15]

**Choices no record decides** (OPEN, the recommended option first; the JUDGE applies A until the owner rules):
- OPEN-F filled. The fire list gives no fill: no field of a card or a trigger says filled (17 Sep: 646 cards, 109 positions, every one an EXHAUSTION card that resolved, outcomes CLK_CLOSE, LOSS_STOP, TIME, TRAIL_EXIT; the triggers carry none). The record's flag (TRUTH_REGISTER_V2: 3,914 of 4,917 filled) is old code and not defined in the owner's words. A: what the list gives: 1 for a position (a card is a position the engine opened), empty NO_CARD for a trigger, known at the card's resolved_t. B: 1 when the entry has a price (rule 7), else 0.
- OPEN-P1 The path's resolution. A: every row in force, exact to the microsecond: a target and a stop inside one second are told apart by their moments, and two rows at one moment by the file order (the last stands). B: one value a second (the row in force at each whole second), which misses what the top did between seconds.
- OPEN-P2 The entry moment. A: the list's t as written (positions: the card's t, 1 decimal). B: its whole second.
- OPEN-P3 The price. A: the mid, (bid + ask) / 2: it keeps s2's ride = -fade - 2 fee exact, and the replay's own price is the mid of book_ticker (spec Q-R2). B: the side's own: the fade of a LONG fire buys at the ask and is valued at the bid, which pays the spread twice on top of the fee and breaks the mirror. Listed, not built.
- OPEN-L Which rows of a trigger list are fires. A: every CUSUM row of both modes (Y3 rule 1), its fade against its dir. B: the EXHAUSTION rows only (213 of 2,385 engine CUSUM rows on 17 Sep).
- OPEN-H A hole late in the window. A: the window's path is empty (rule 9), so a 60-minute path can stand while the 240-minute one is empty. B: the path up to the hole, flagged. Listed, not built.

17. **The fire id form** (FID): flags carries fid=<fid> of the row's fire: every row of the built day that belongs to a fire carries 'fid=<fid>' after any flag already there, comma joined (l0b_fire_form_v1.join), an empty row too (the row's key, not a word about its value), exactly one per row; the fid exactly as prod_reader_fire_list_v1.py writes it (the engine log's fid: <COIN>_<whole second>, with _w30 or _w40 for CUSUM_W30 and CUSUM_W40); a reader keys a fire row (name, coin, as_of_us, fid, STEP): the STEP tag of ruling 16's form (M<k>, H<j>, L<j>, ENTRY, FILLED, PATH) is part of the key, since every point of a path stands at one mark, grid(e + W), with one fid (rule 14, editions 4 and 5; before it, M0, H0 and L0 shared the entry's moment) (part 2, the built day). The FIRE and STEP tags of ruling 16 stay first, then the row's AT:<us> (rule 14: a path point's since edition 4, every row's since edition 5); the fid comes after them and after the producer's own flags. [the JUDGE's fire id form for every package, 5 Oct 2026, board item 1g; the owner's ruling 17 (both rows kept) now for every producer; DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md; the key with STEP (edition 3): that rider's line 5 (012d62fe22dd258e: "its key is (name, coin, as_of_us, fid, STEP)") and the JUDGE's overnight ruling of 5 Oct 2026 ]

## 4. Edge cases

Each case is a small planted input and its exact answer (the grammar of code/plant_TR_v1.py, read again by oracle_TRUTH_PATH_v1.py). Day D = 2026-08-21 (a Friday, roster week 2026-08-17), m = 12:00 unless said; times are seconds after m. The fire f1 is a LONG position of ETH at m (a card resolved 7,200 s later) unless said. The book of each coin named is one row at every whole second of D-1, D and D+1, bid 99.95 and ask 100.05 (mid 100), received 2 ms after its stamp; a level sets the bid and ask of those rows; the fee is 0.09. With the entry at mid 100, a LONG fade is mid - 100.09 and its ride 99.91 - mid. A path's answer is its close (the value at e + W) unless the case reads another read-out: at p+<s> (the value at e + s), max, min (the highest, the lowest), tmax, tmin (the seconds after e when first reached); read+<s> is the call at() at e + s.

**The stream cases (TRUTH_PATH reads the book and the fire list itself; A1's stream cases are of the liquidation stream and do not apply):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed book file | ETH's book_ticker of D gets one row after the expected list is taken | every setting REFUSED |
| E2 | a changed fire-list file | rows_<D>.jsonl gets one line after the expected list is taken | every setting REFUSED |
| E3 | no book file | ETH's book_ticker of D missing | S01 to S05 empty NO_FILE, not stale; S06 1; quotes beside: S01 100, S03 -0.09 |
| E4 | an empty book file | a 20-byte gzip with no row | S01 and S03 empty FEED_HOLE, stale |
| E5 | a row received after e | mid 102 stamped at -0.5, received at +0.5 | S01 100: it stands only from +0.5 |
| E6 | two rows at one moment | at +300 mid 100.59, then mid 100, both stamped and received at +300 | the highest S03 -0.09: the first never stands |
| E7 | a row at the minute mark | mid 100.59 from the row stamped at +1,800 to +1,810 | S03 at +1,800: -0.09 (that row stands from +1,800.002) |
| E8 | a silence of exactly 30 s | no background row stamped in (+100, +131), one row at +130.002 | S02 -0.09, S03 -0.09: whole |
| E9 | a silence of 30.000001 s | the same with the row at +130.002001 | S01 100; S02 to S05 empty FEED_HOLE, stale |
| E10 | the entry inside a silence | no row stamped in (-40, +10) | S01, S02, S03 empty FEED_HOLE, stale (the row in force is 39.998 s old) |
| E11 | the feed stops 31 s before the hour ends | background rows to +3,569 | S02 and S03 empty FEED_HOLE |
| E12 | the feed stops 30 s before | background rows to +3,570 | S02 -0.09; S03 empty FEED_HOLE |
| E13 | an empty price row inside the window | a row at +600 with no ask | S01 100, no flag; S02 and S03 -0.09, flagged BAD_INPUT:ETH |
| E14 | a crossed top inside the window | a row at +600, bid 100.10 above ask 100.00 | the highest S03 -0.09, flagged BAD_INPUT:ETH: the bad row never stands |
| E15 | a window crossing 00:00 | m 22:00; mid 100.99 on D+1 from 00:58:20 to 01:01:40 | at +10,800 (01:00 of D+1): S03 0.9, S05 -1.08 |
| E16 | the window passes the end of the data | m 22:00; D+1's book file missing | S02 -0.09, S04 -0.09; S03 and S05 empty NO_FILE, not stale |
| E17 | a window ending at 24:00 | m 23:00; D+1's book file missing | S02 empty NO_FILE (e + 60 min is 00:00 of D+1) |
| E18 | an entry 1 ms after 00:00 | m 00:00, the card at +0.001 | S01 100, S02 -0.09: the last row of D-1 is in force |
| E19 | the same without D-1 | D-1's book file missing | S01 and S02 empty NO_FILE |
| E20 | a coin off the roster | roster BTC, the fire on ETH | S01 100 and S03 -0.09, flagged OFF_ROSTER:ETH |
| E21 | a 1000-symbol coin | roster PEPE as 1000PEPEUSDT, the fire on PEPE | S01 100 (read from 1000PEPEUSDT) |
| E22 | one row per fire | two positions, +0 LONG and +300 SHORT | S03: 2 rows |
| E23 | a replay trigger | the replay list, an up trigger at +0, mid 100.59 from +600 to +700 | at +660: S02 -0.68 (the fade sells against an up trigger); S06 empty NO_CARD |

**TRUTH_PATH's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E24 | the fee | a flat book | S01 100; S02 to S05 -0.09; S06 1; known_at S01 0, S02 3,600 s, S03 14,400 s, S06 7,200 s |
| E25 | the entry price, and the rounding | mid 102 from the row stamped at -20 to the one at 0 | S01 102; S02 and S03 -2.050784 (-1.96078431... - 0.09); S04 and S05 1.870784 |
| E26 | the highest value | E5's row | S03 1.91; S05 -0.09 (the ride's highest is its entry) |
| E27 | when the highest is first reached | E5's row | S03 0.5 s; S05 0 |
| E28 | the lowest value | E5's row | S05 -2.09; S03 -0.09 |
| E29 | when the lowest is first reached | E5's row | S05 0.5 s; S03 0 |
| E30 | the value at a minute | mid 100.59 from the row at +1,790 to +1,810 | at +1,800: S02 and S03 0.5; S04 and S05 -0.68 |
| E31 | a SHORT position | the card SHORT; mid 100.59 from +600 to +700 | at +660: S02 -0.68, S04 0.5 |
| E32 | the quotes beside | a quotes row of mid 102 at -0.5 | S01 100; quotes beside 102 |
| E33 | an unfilled fire | the engine list, a down trigger at +0, no card; mid 100.59 from +600 to +700 | at +660: S02 0.5 (the fade buys against a down trigger); S06 empty NO_CARD |
| E34 | filled is known at the card's close | the card resolved 5,000 s after its entry | S06 1, known_at 5,000 s |
| E35 | the read 1 microsecond before the hour | at() at e + 3,599.999999 s | S01 100; S02 and S06 empty NOT_YET, not stale |
| E36 | the read at the hour | at() at e + 3,600 s | S02 -0.09; S03 empty NOT_YET |


The fire id form (FID):

| case | edge | planted | expected |
|---|---|---|---|
| E37 | two fires of one coin at one second and microsecond (CUSUM_W30 and CUSUM_W40) | list:engine; fire:f1:ETH:0.94:down:EXH:w30:E; fire:f2:ETH:0.94:down:EXH:w40:E; level:ETH:600:700:100.54:100.64 | S01 rows=2 (ENTRY 100 twice), S02 one path per fire (M0 -0.09 twice ...): every point twice, equal but FIRE:<fid> and fid=<fid>: ETH_1787313600_w30 and ETH_1787313600_w40 |

The built day's time (editions 4 and 5, rule 14). Structure cases read in the built form, at l0b: the rows l0b() writes for the case's fire; rows=<n> counts that fire's rows of the setting; times are seconds after e. In every case of this part (E1 to E45) the prover also checks each built row: every row on the one clock, as_of_us = known_at_us = grid(t), t the moment it is known (a path point and an empty PATH e + W), a multiple of 5 s, at most 4.999999 s after t; AT:<its moment> right after its STEP on every row (M<k> at e + 60k s, H0 and L0 at e, the last H at e + tmax with the highest value, the last L at e + tmin with the lowest; ENTRY e; FILLED t; an empty PATH e + W); each row equal to prod_TRUTH_PATH_v3's but its as_of_us, its known_at_us and the AT of ENTRY, FILLED and PATH; the key (name, coin, as_of_us, fid, STEP) once.

| case | edge | planted | expected |
|---|---|---|---|
| E38 | the time of a path point: a flat book | E24's: card:f1:ETH:0:LONG | S01 rows=1 (ENTRY 100 at e, known at e, AT e); S02 rows=63 (M0 to M60, H0, L0) and S03 rows=243 (M0 to M240, H0, L0), every one at as_of_us = known_at_us = e + W (3,600 s; 14,400 s: e is on a mark, so grid(e + W) = e + W), value -0.09, AT of M<k> e + 60k s, AT of H0 and L0 e; S06 rows=1 (FILLED 1 at 7,200 s, known then, AT 7,200 s) |
| E39 | a record at a moment that is not a whole second | E5's: a row of mid 102 stamped at -0.5, received at +0.5 | S03 rows=244 (241 M, H0 and H1, L0): H1 1.91 at as_of_us e + 14,400 s, AT e + 0.5 s (E26, E27); S05 rows=244 (241 M, H0, L0 and L1): L1 -2.09 at e + 14,400 s, AT e + 0.5 s (E28, E29) |
| E40 | a window crossing 00:00 | E15's: m 22:00; mid 100.99 from +10,700 to +10,900 | S03 rows=244 (241 M, H0 and H1, L0), every one at 02:00 of D+1 (14,400 s) in D's file; H1 0.9 with AT e + 10,700.002 s (00:58:20.002 of D+1: the level's first row stands 2 ms after its stamp, as E7); S05 rows=244, L1 -1.08 with the same AT; S02 rows=63, at 23:00 of D |
| E41 | the rows with no path point (an empty path, ENTRY, FILLED) | E3's: ETH's book_ticker of D missing | S01 rows=1 (ENTRY, empty NO_FILE, at e, known at e, AT e); S02 rows=1 and S03 rows=1 (one PATH row each, empty NO_FILE, at e + W, known then, AT e + W); S06 rows=1 (FILLED 1 at 7,200 s, AT 7,200 s); beside, S03.quotes_off 243 points at 14,400 s with AT (the quotes file is there) |
| E42 | the one clock: an entry 0.3 s after a mark | card:f1:ETH:0.3:LONG (E38's flat book) | S01 rows=1 (ENTRY 100 at grid(e) = 4.7 s, known then, AT e); S02 rows=63 at 3,604.7 s and S03 rows=243 at 14,404.7 s (grid(e + W)), AT of M0 e, of M1 60 s, of M60 3,600 s, of M240 14,400 s, of H0 and L0 e; S06 rows=1 (FILLED 1 at grid(e + 7,200 s) = 7,204.7 s, AT 7,200 s) |
| E43 | the one clock: an engine fire 0.01 s before a mark | list:engine; fire:f1:ETH:4.99:down:EXH:base:E | S01 rows=1 (ENTRY at 0.01 s, AT e); S02 rows=63 at 3,600.01 s, AT of M0 e, of M60 3,600 s; S06 rows=1 (FILLED, empty NO_CARD, at 0.01 s, AT e) |
| E44 | the one clock: an engine fire 0.01 s after a mark | list:engine; fire:f1:ETH:5.01:down:EXH:base:E | S01 rows=1 (ENTRY at 4.99 s: the next mark, never the one before, AT e); S02 rows=63 at 3,604.99 s, AT of M0 e, of M60 3,600 s; S06 rows=1 (FILLED, empty NO_CARD, at 4.99 s, AT e) |
| E45 | the one clock across 00:00: an entry 2.5 s before midnight | m:23:59; card:f1:ETH:57.5:LONG | S01 rows=1 (ENTRY at 00:00:00 of D+1, 2.5 s, in D's file, AT e); S02 rows=63 at 01:00:00 of D+1 (3,602.5 s), AT of M60 3,600 s; S03 rows=243 at 04:00:00 of D+1 (14,402.5 s), AT of M240 14,400 s; S06 rows=1 (FILLED 1 at 02:00:00 of D+1, 7,202.5 s, AT 7,200 s) |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (code/plant_TR_v1.py: the book_ticker and quotes files, the fire list's files, the roster), the fires made by fire_rows(), run through day() (a path read out as the case says) or at() at the case's moment | every setting the case is about gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading (code/oracle_TRUTH_PATH_v1.py), before building: edges_check_v14.py --card | it equals the hand answer |
| T3 Real day | 20260917: every fire of the positions list (109) and of the engine list (its CUSUM rows), fade and ride: S01, every minute of S02 to S05, their highest and lowest and when, S06, the quotes beside, against the reading run on the readers' rows (written apart from the producer) | every value equal, every difference explained |
| T4 Stamps and empties | every value of T3 through stamp_rows; a built day: every row through the stamper (edition 4 on: none set apart) | the 8 stamps filled; empty never 0; known_at never after as_of; a built day: every row stamped, path points included (as_of = known_at = grid(t), on the 5 s grid: rule 14), 0 refused, 0 set apart |
| T5 Same bytes | the day built twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 |

### FID, 5 Oct 2026: the tests of edition 2

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer TRUTH_PATH --tag TRUTH_PATH --card ../registers/CARD_TRUTH_PATH_V2.md --selftest, job 6666 | in hb/FID.txt and the package return |
| T1 | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E37 through prod_TRUTH_PATH_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the producer's flags, fid); P4 keys unique); the cases before E37: edition 1's T1 stands, day() and at() are its own function objects (identity printed True) | E37 PASS |
| breaks | job 6636: FB1 2503 failures; FB2 1268 failures; FB3 54 failures | FB1 CAUGHT, FB2 CAUGHT, FB3 CAUGHT |
| T3 20260917 | job 6623 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 664329 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 1 pairs at one coin and microsecond; F4 again by t3_fid_v6 in job 6659 (the FIRE tag left out with the fid): PASS | PASS |
| T3 20260720 | job 6624 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 305729 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 3 pairs at one coin and microsecond; F4 again by t3_fid_v6 in job 6659: PASS | PASS |
| T4 20260917 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 759 rows stamped, 0 refused, 0 without a fid, 663570 hindsight path points apart (known at e + W): PASS |
| T4 20260720 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 345 rows stamped, 0 refused, 0 without a fid, 305384 hindsight path points apart (known at e + W): PASS |
| T5 20260917 | day() hash in job 6623, against the recorded T5 | 4f6094264f374dc1 EQUAL (recorded 4f6094264f374dc1); the written text 41fcba31faecd9ba (the rebuild must give the same text) |
| T5 20260720 | day() hash in job 6624, against the recorded T5 | b3a0e087d71daeed NO_T5 (recorded None); the written text 6a031923e89813db (the rebuild must give the same text) |
| scale (T6) | unchanged: part 1 of edition 1 | the values are edition 1's |

### TP3, 5 Oct 2026: edition 3 (text only)

| test | how | result |
|---|---|---|
| T1, T2, breaks, T3, T5, scale | not run again: edition 3 changes no code, value, setting, case or answer | edition 2's results above stand |
| T4 note: the path points apart | the stamper (code/prod_stamper_v2.py 3dbca3dc161f813a, lines 56 and 57) refuses a known_at after as_of, so T4 of a built day sets every path point (STEP M<k>, H<j>, L<j>) apart before it, as FID's T4 did (work_FID/t4_fid_v1.py b32c2f67d5eafa11, lines 3, 4 and 20; job 6659) | 20 Jul 345 rows stamped, 305,384 path points apart; 17 Sep 759 rows stamped, 663,570 apart (FID's T4 rows above) |
| T4 note: the 20 Jul points read | TP3's reading of the built file (work_TP3/STEP1_TP3_V1.md 521a503a6970bd1c, line 53; volat_l0b/20260720/TRUTH_PATH.tsv.gz 11edff4bf95d47d8) | 304,464 points known after their as_of, each with known_at_us = e + W exactly and e <= as_of_us < e + W (rule 14's exception); the other 920 points are the closes (M60 or M240), at e + W, known then |
| the key | the same reading, line 56 | (name, coin, as_of_us, fid, STEP): 0 keys twice; without STEP: 1,840 rows repeat a key (H0 and L0 on M0's key, 920 paths x 2) |

### TP3, 6 Oct 2026: the tests of edition 4 (option A)

| test | how | passes when |
|---|---|---|
| T2 | edges_check_v14.py --producer TRUTH_PATH --tag TRUTH_PATH --card ../registers/CARD_TRUTH_PATH_V4.md --selftest (the newest EDGES, EDGES_TRUTH_PATH_V3.tsv = V2 with E38 to E41; the reading oracle_TRUTH_PATH_v2 unchanged) | ALL EXPECTATIONS HOLD; EDGES TRUTH_PATH: ... PASS |
| T1 | code/prove_TRUTH_PATH_v3.py --root <a new folder under work_TP3>: every case E1 to E41 planted (plant_TR_v1.py) and run through edition 3 (day(), at(): edition 1's answers, as before); every day() case also through l0b() of editions 3 and 2: each point row of edition 3 equal to edition 2's but its as_of_us (e + W) and AT:<edition 2's as_of_us> after its STEP, every other row the same; M<k> with AT e + 60k s, H0 and L0 with AT e; the last H and L with the highest and lowest value at e + tmax and e + tmin, against the producer's read-outs and, at l0b, the reading's (oracle_TRUTH_PATH_v2); the key once; at l0b (E38 to E41) the rows= and the stated times (the EDGES stamps column: as_of, known_at, AT_<step> in seconds after e) | every case PASS |
| breaks | prove_TRUTH_PATH_v3.py --breaks: one rule line of l0b() changed in memory (a minute point at its own time again; AT dropped from the highs; AT of a low at e; AT after the producer's flags; a point known at its own time), each run on the cases it touches | each CAUGHT |
| T3 | 20260917, 20260720, 20260721: the driver drive_l0b_TRUTH_PATH_v3.py into a test root under work_TP3 (never volat_l0b); its file against the built day's TRUTH_PATH file of edition 2 (volat_l0b/<D>), read apart by work_TP3/t3_TP3_v1.py: row for row the same but a path point's as_of_us (its known_at_us) and AT:<edition 2's as_of_us> after its STEP | 0 differences |
| T4 | the test root's files, every row through prod_stamper_v2 with this edition's producer files (work_TP3/t4_TP3_v1.py) | every row stamped, 0 refused, 0 set apart |
| T5 | the driver's T5 call: day()'s digest against the recorded (17 Sep 4f6094264f374dc1; 20 Jul b3a0e087d71daeed; 21 Jul the t5_hash of its edition 2 build); the two calls' written text the same | EQUAL; THE SAME TEXT; each day's text sha16 written with the results |
| results | the test run fills them in the next edition of this card (part 5 only) | |

### TP3, 6 Oct 2026: the results of edition 4 (option A; job 8331, the planted cases)

| test | how | result |
|---|---|---|
| T2 | edges_check_v14.py --producer TRUTH_PATH --tag TRUTH_PATH --card ../registers/CARD_TRUTH_PATH_V4.md --selftest, job 8331 (${DATA_DRIVE}/judge_scratch/work_TP3/JOB8331.log) | SELFTEST ALL EXPECTATIONS HOLD; EDGES TRUTH_PATH: 41 cases, 6 settings: PASS (42.9 s) |
| T1 | code/prove_TRUTH_PATH_v3.py (8132935418c2a178), job 8331, 2 workers | 41 of 41 cases PASS; the built form checked on 43,177 rows of 37 cases (25.8 s) |
| breaks | prove_TRUTH_PATH_v3.py --breaks, job 8331 | control CLEAN; BA1 10,805, BA2 63, BA3 16, BA4 4,944, BA5 4,802 failures: each CAUGHT |
| T3, T4, T5 | not run on edition 4: the owner's stop (12:2xZ) came before the day jobs; edition 5 moved the built day onto the one clock | run on edition 5 |

### TP3, 6 Oct 2026: the tests of edition 5 (the one clock)

| test | how | passes when |
|---|---|---|
| T2 | edges_check_v14.py --producer TRUTH_PATH --tag TRUTH_PATH --card ../registers/CARD_TRUTH_PATH_V5.md --selftest (the newest EDGES, EDGES_TRUTH_PATH_V4.tsv = V3 with the AT stamps of E38 and E41 and cases E42 to E45; the reading oracle_TRUTH_PATH_v2 unchanged) | ALL EXPECTATIONS HOLD; EDGES TRUTH_PATH: ... PASS |
| T1 | code/prove_TRUTH_PATH_v4.py --root <a new folder under work_TP3>: every case E1 to E45 planted (plant_TR_v1.py) and run as prove_TRUTH_PATH_v3 runs it (day() and at(): edition 1's answers; the built form check A1 to A7 on prod_TRUTH_PATH_v3's rows), then THE ONE CLOCK CHECK on prod_TRUTH_PATH_v4's rows: G1 the same names, rows and order as v3's; G2 each row = v3's row with as_of_us = known_at_us = grid(t), t v3's as_of_us, and AT:<t> after the STEP of an ENTRY, FILLED or PATH row, nothing else changed; G3 every as_of_us a multiple of 5,000,000 and 0 <= as_of_us - t < 5,000,000; G4 every row with AT right after its STEP; G5 the key once; at l0b (E38 to E45) the rows= and the stated times (the EDGES stamps column: as_of, known_at, AT_<step>, in seconds after e) and the reading's highest and lowest | every case PASS |
| breaks | prove_TRUTH_PATH_v4.py --breaks: one rule line of prod_TRUTH_PATH_v4 changed in memory (the mark before t; no grid; no AT on ENTRY, FILLED and PATH; known_at left at t), each run on the cases it touches | each CAUGHT, the control clean |
| T3 | 20260917, 20260720, 20260721: the driver work_TP3/drive_l0b_TRUTH_PATH_v4.py into a test root under work_TP3 (never volat_l0b); its file against the built day's TRUTH_PATH file of prod_TRUTH_PATH_v2 (volat_l0b/<D>), read apart by work_TP3/t3_TP3_v2.py: as a multiset of whole rows, the v2 file moved by rule 14 alone (as_of_us = known_at_us = grid(v2's known_at_us); AT:<v2's as_of_us> right after the STEP of every row); the order; every as_of_us on the grid; M<k> by AT at e + 60k s, e the ENTRY row's AT | 0 differences |
| T4 | the test root's files, every row through prod_stamper_v2 with this edition's producer files (work_TP3/t4_TP3_v2.py) | every row stamped, 0 refused, 0 set apart |
| T5 | the driver's T5 call: day()'s digest against the recorded (17 Sep 4f6094264f374dc1; 20 Jul b3a0e087d71daeed; 21 Jul 04f67715a7632e11); the two calls' written text the same | EQUAL; THE SAME TEXT; each day's text sha16 written with the results |
| readers | read only, by t3_TP3_v2.py on the test root's file: the checker's TRUTH_PATH join (lah_lookahead_v2.py 4e9db102c2a5130c lines 321 to 347: a point's known_at less its ENTRY row's as_of = W) on every path; WORDS's EXIT, SHAPE and SEQUENCE rows of the built day (volat_l0b/<D>/WORDS.tsv.gz), which the checker joins to the S03 last point (its WS piece, line 521): how many are known before that point's mark | the join holds on every path; the WORDS count written, for the one-clock editions |
| results | the test run fills them in the next edition of this card (part 5 only) | |

### TP3, 6 Oct 2026: the results of edition 5 (the one clock; jobs 8376 and 8377)

| test | how | result |
|---|---|---|
| T2 | edges_check_v14.py --producer TRUTH_PATH --tag TRUTH_PATH --card ../registers/CARD_TRUTH_PATH_V5.md --selftest, job 8376 (${DATA_DRIVE}/judge_scratch/work_TP3/JOB8376.log) | SELFTEST ALL EXPECTATIONS HOLD; EDGES TRUTH_PATH: 45 cases, 6 settings: PASS (50.0 s) |
| T1 | code/prove_TRUTH_PATH_v4.py (01f887e4e690a60c), job 8376, 2 workers | 45 of 45 cases PASS; the built form and the one clock checked on 48,085 rows of 41 cases (29.2 s) |
| breaks | prove_TRUTH_PATH_v4.py --breaks, job 8376 | control CLEAN; BG1 (the mark before t) 14,784, BG2 (no grid) 14,784, BG3 (no AT on ENTRY, FILLED, PATH) 34, BG4 (known_at left at t) 22,130, BG5 (the nearest mark) 4,922 failures: each CAUGHT |
| T3 20260917 | job 8377 (${DATA_DRIVE}/judge_scratch/work_TP3/JOB8377.log): work_TP3/drive_l0b_TRUTH_PATH_v4.py (01fc4d4e6d850983) into work_TP3/root_8377 (A FORM, GRID FORM, CLOCK and read back: PASS), then work_TP3/t3_TP3_v2.py (e9a4e5c627e2afef) against volat_l0b/20260917/TRUTH_PATH.tsv.gz (7cf582f59580d778) | 664,329 rows; R1 0 differences; R2 to R5 0 faults; 0 rows off the grid: PASS |
| T3 20260720 | the same, against volat_l0b/20260720 (= 20260720_r4) TRUTH_PATH.tsv.gz (11edff4bf95d47d8) | 305,729 rows; R1 0 differences; R2 to R5 0 faults: PASS |
| T3 20260721 | the same, against volat_l0b/20260721 (= 20260721_r6) TRUTH_PATH.tsv.gz (219bcd3c9bf210a9) | 242,850 rows; R1 0 differences; R2 to R5 0 faults: PASS |
| T4 | work_TP3/t4_TP3_v2.py (7b465d81ee1460b5), job 8377 | 17 Sep 664,329, 20 Jul 305,729, 21 Jul 242,850 rows stamped; 0 refused, 0 set apart, 0 without a fid: PASS |
| T5 | the driver's T5 call, job 8377 | day()'s digest EQUAL: 17 Sep 4f6094264f374dc1 (recorded, and the edition 2 build), 20 Jul b3a0e087d71daeed and 21 Jul 04f67715a7632e11 (the edition 2 builds); the two calls THE SAME TEXT (17 Sep e6bd5b587909b81c, 20 Jul 82850a153fa6002e, 21 Jul 410e14753a2eec4e); the test root's files: 17 Sep file cbd7061b6cb7d3a1 text 0cc2c9671f5c3590; 20 Jul file 94bea9bb8ef658c3 text 6847ee05cabf208f; 21 Jul file d5838b827e03041b text 63fb36b1375c3b7d (a build of these days must give the same text) |
| readers | work_TP3/t3_TP3_v2.py, job 8377, read only | the checker's join (a row's known_at less its fire's ENTRY row's as_of = W, S02 to S05 and beside): 17 Sep 663,690, 20 Jul 305,384, 21 Jul 242,550 rows ok, 0 not; WORDS's EXIT, SHAPE and SEQUENCE rows (24 per fire) known before this file's S03 last point: with the edition 2 file 0 of 5,112, 2,760 and 2,400; with the edition 4 file 5,088 of 5,112 (17 Sep: the other 24 are the one fire whose e is on a mark), 2,760 of 2,760 (20 Jul), 2,400 of 2,400 (21 Jul): WORDS stamps them at e + 14,400 s, off the grid, the crossing the edition 5 paragraph names, closed when WORDS writes on the grid too |
| scale (T6) | unchanged | the values are edition 1's |
| resources | measured (${DATA_DRIVE}/judge_scratch/board/PEAKS_20261006.tsv) | job 8376: 108 s, 2.0 cores, peak 2,900 MB; job 8377 (the 3 days one after another): 231 s, 2.0 cores, peak 17,698 MB; per day 17 Sep 113 s, 20 Jul 68 s, 21 Jul 55 s |

**Edition 7 (ARC for the JUDGE, 7 Oct 2026; FOR ARC 11:00:02Z (B))** = edition 6 (CARD_TRUTH_PATH_V6.md 3a792fb520e40fea) with only the 21 Jul digest of the driver: the day driver work_ARC/tp/drive_l0b_TRUTH_PATH_v5.py d290ea7c182b0d94 = work_TP3/drive_l0b_TRUTH_PATH_v4.py 01fc4d4e6d850983 (imported whole, untouched) with 20260721 recorded 81477c2623433142 in place of edition 2's 04f67715a7632e11; producer edition 4 (code/prod_TRUTH_PATH_v4.py 9544f3f6109adf50) and every rule, case, value and setting unchanged. Why: OP (in the 21 Jul engine fire list, off the 37-coin roster) had no book_ticker pack when job 8377 recorded 04f67715a7632e11 (its rows were NO_FILE); the raw files arrived 6 Oct 17:43Z and the pack packs_l0b/book_ticker_v2/OPUSDT/20260721.npz 78dfad4b6d30c754 was written at 21:56Z, so pool 8834 (21 Jul r7) computed 81477c2623433142 and stopped. Job 8843 (exit 0): the v5 driver on 21 Jul into a test root, T5 81477c2623433142 EQUAL, 245,646 rows (file ec8270399dee3f2e, text 46df6c994bb2f453), ONE CLOCK, READBACK PASS; TP3's T3 (t3_TP3_v2.py e9a4e5c627e2afef) against the edition 2 file volat_l0b/20260721_r6/TRUTH_PATH.tsv.gz 219bcd3c9bf210a9: 2,836 differences, every one of them OP's (4 fids: 2,816 rows only in edition 4, the values; 20 only in edition 2, its NO_FILE rows), 0 in every other coin; R2 to R6 0 faults; T4 (t4_TP3_v2.py) 245,646 rows stamped, 0 refused: PASS.

INSTALL PASS TRUTH_PATH prod_TRUTH_PATH_v4.py 9544f3f6109adf50 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8376,8377,8843

**Edition 8 (ARC for the JUDGE, 7 Oct 2026; board spA, SPEED S1: the TRUTH_PATH keep)** = edition 7 (CARD_TRUTH_PATH_V7.md 3bed30a644d0c48d) with only the day driver: work_ARC/speed/drive_l0b_TRUTH_PATH_v6.py 10abafd60577084f = work_ARC/tp/drive_l0b_TRUTH_PATH_v5.py d290ea7c182b0d94 (imported whole, untouched) which, given a 4th argument (the day build's {PKL}), keeps the two day() results it already computes (every engine fire; the EXHAUSTION fires) as TPKEEP_<D>_<prod_TRUTH_PATH_v4 sha16>.pkl.gz (fire list, rows, manifest, prove_TRUTH_PATH_v5 digest of each call; opened xb) for TRUTH_GRADE and TRUTH_NET (drive_fid_TRUTH_GN_v5). Producer edition 4 and every rule, case, value and setting unchanged; the rows written are edition 7's. Job 8857 (exit 0, through drive_db2_ruled_v1 as the builder runs it): the file's rows (the text after its banner) equal to the built part's: 20 Jul r7 1bade67744594302 (cpu 66.9 s, max RSS 12,862 MB), 21 Jul 75699aef0de55cf0 (job 8843's file; cpu 56.2 s, 10,876 MB); the keeps 20 Jul 434424f7c43a9afb, read and used by jobs 8857 and 8874.

INSTALL PASS TRUTH_PATH prod_TRUTH_PATH_v4.py 9544f3f6109adf50 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8376,8377,8843,8857

INSTALL PASS TRUTH_PATH prod_TRUTH_PATH_v5.py 6fce73b298e7facf T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8377,8994,9025
