# TRUTH_PATH: the card (edition 3)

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
- Known at the end of its window, e + 60 or e + 240 minutes, never at the fire. In the built day each point of a path stands at its own time but is known at e + W: read that file by known_at, never by as_of (rule 14).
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
| as_of | the end of what the value reads: e + W for S02 to S05, e for S01, the card's resolved_t for S06; in the built day, a path point's own time (rule 14) |
| known_at | as_of: a truth number is known at the end of what it reads (brief s6); in the built day, a path point is known at e + W, after its own time: THE ONE EXCEPTION (rule 14) |
| age_at_entry | e less as_of: -3,600 s or -14,400 s for a path (hindsight), 0 for S01 |
| max_staleness | 30 s, the book's normal gap (SOURCE_SPEC_book_ticker_V2 O2) |
| stale | true when the value is empty because the book went silent (FEED_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off: every setting S01 to S05 on the quotes stream (V-QUOTES, named <setting>.quotes_off), the JUDGE's ruling of 4 Oct.
- Empty reasons: NO_FILE, FEED_HOLE, NOT_YET, NO_CARD.
- Flags: BAD_INPUT, OFF_ROSTER.
- A changed file: REFUSED, nothing written (A1 rule 15).

- **The built day (FID, rule 17)**: l0b(out, fires) gives the rows the l0b driver writes, one row per path point (ruling 16), TP1's form (work_TP1/drive_l0b_TRUTH_PATH_v2.py e73fb6c79042e0c6, its expand() moved into the producer unchanged): flags 'FIRE:<fid>,STEP:<step>[,<the producer's flags>],fid=<fid>'; the key of a row is (name, coin, as_of_us, fid, STEP) (M0, H0 and L0 stand at the entry; rule 17); each point stands at its own time and is known at e + W, THE ONE EXCEPTION (rule 14). Every row of a fire carries 'fid=<fid>' after its flags; the fid is the row's key, not a code of its value, so the reasons and flags lines of this part are unchanged.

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
14. Time: as_of = known_at = the end of what the value reads: e + W for S02 to S05, e for S01, resolved_t for S06. at(e', fire) is empty NOT_YET when e' is before that moment (as_of and known_at e', not stale), else the day's row. [brief s6] day() and at() keep this law: one row per path, at e + W, known at e + W. **The built day (rule 17), THE ONE EXCEPTION:** l0b(out, fires) writes one row per path point (S02 to S05 and their quotes beside), each at its own time and known at the end of its window: as_of_us of M<k> is e + 60k s; of H<j> and L<j>, the moment that record first stood (rule 10; H0 and L0 at e); known_at_us of every point is e + W, the path's own known_at. So every point whose time is before e + W is known after its as_of: the one exception to the law "known_at never after as_of" (V1.50, the l0b file form; the stamp law, STEP3_TEST_SKILL_V4 line 22), and it is meant. The other rows of the built day keep the law: ENTRY at e, known at e; FILLED at its as_of, known then; an empty path, one PATH row at e + W, known then. Read the built file by known_at_us, never by as_of_us: the rows known by t (known_at_us <= t) hold no point of a path whose window is still open; the rows dated by t (as_of_us <= t) do, which is hindsight. [; TP1's OPEN 1 A, ruled with TP1's choices (OWNER_RULINGS_20261005_RULED_V2 item 2): "e + W, the path's own known_at" (rider 4 line 30); rider 4 line 13: "THE ONE EXCEPTION to V1.50's "known_at_us never after as_of_us", and it is meant: a reader that keeps only the rows known by a moment t sees no point of a path before its window has closed"; the JUDGE's overnight ruling, 5 Oct 2026 ]
15. Beside S01 to S05, switched off: the same rules 4 to 14 on the quotes stream through prod_reader_quotes_v2.py (V-QUOTES, <setting>.quotes_off). [the JUDGE's ruling of 4 Oct]
16. Every file is checked against its expected sha16 when the caller gives the list: a changed file stops the run, REFUSED, and nothing is written. [A1 rule 15]

**Choices no record decides** (OPEN, the recommended option first; the JUDGE applies A until the owner rules):
- OPEN-F filled. The fire list gives no fill: no field of a card or a trigger says filled (17 Sep: 646 cards, 109 positions, every one an EXHAUSTION card that resolved, outcomes CLK_CLOSE, LOSS_STOP, TIME, TRAIL_EXIT; the triggers carry none). The record's flag (TRUTH_REGISTER_V2: 3,914 of 4,917 filled) is old code and not defined in the owner's words. A: what the list gives: 1 for a position (a card is a position the engine opened), empty NO_CARD for a trigger, known at the card's resolved_t. B: 1 when the entry has a price (rule 7), else 0.
- OPEN-P1 The path's resolution. A: every row in force, exact to the microsecond: a target and a stop inside one second are told apart by their moments, and two rows at one moment by the file order (the last stands). B: one value a second (the row in force at each whole second), which misses what the top did between seconds.
- OPEN-P2 The entry moment. A: the list's t as written (positions: the card's t, 1 decimal). B: its whole second.
- OPEN-P3 The price. A: the mid, (bid + ask) / 2: it keeps s2's ride = -fade - 2 fee exact, and the replay's own price is the mid of book_ticker (spec Q-R2). B: the side's own: the fade of a LONG fire buys at the ask and is valued at the bid, which pays the spread twice on top of the fee and breaks the mirror. Listed, not built.
- OPEN-L Which rows of a trigger list are fires. A: every CUSUM row of both modes (Y3 rule 1), its fade against its dir. B: the EXHAUSTION rows only (213 of 2,385 engine CUSUM rows on 17 Sep).
- OPEN-H A hole late in the window. A: the window's path is empty (rule 9), so a 60-minute path can stand while the 240-minute one is empty. B: the path up to the hole, flagged. Listed, not built.

17. **The fire id form** (FID): flags carries fid=<fid> of the row's fire: every row of the built day that belongs to a fire carries 'fid=<fid>' after any flag already there, comma joined (l0b_fire_form_v1.join), an empty row too (the row's key, not a word about its value), exactly one per row; the fid exactly as prod_reader_fire_list_v1.py writes it (the engine log's fid: <COIN>_<whole second>, with _w30 or _w40 for CUSUM_W30 and CUSUM_W40); a reader keys a fire row (name, coin, as_of_us, fid, STEP): the STEP tag of ruling 16's form (M<k>, H<j>, L<j>, ENTRY, FILLED, PATH) is part of the key, since M0, H0 and L0 of a path stand at its entry's moment with one value and one fid (part 2, the built day). The FIRE and STEP tags of ruling 16 stay first; the fid comes after them and after the producer's own flags. [the JUDGE's fire id form for every package, 5 Oct 2026, board item 1g; the owner's ruling 17 (both rows kept) now for every producer; DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md; the key with STEP (edition 3): that rider's line 5 (012d62fe22dd258e: "its key is (name, coin, as_of_us, fid, STEP)") and the JUDGE's overnight ruling of 5 Oct 2026 ]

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

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (code/plant_TR_v1.py: the book_ticker and quotes files, the fire list's files, the roster), the fires made by fire_rows(), run through day() (a path read out as the case says) or at() at the case's moment | every setting the case is about gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading (code/oracle_TRUTH_PATH_v1.py), before building: edges_check_v14.py --card | it equals the hand answer |
| T3 Real day | 20260917: every fire of the positions list (109) and of the engine list (its CUSUM rows), fade and ride: S01, every minute of S02 to S05, their highest and lowest and when, S06, the quotes beside, against the reading run on the readers' rows (written apart from the producer) | every value equal, every difference explained |
| T4 Stamps and empties | every value of T3 through stamp_rows; a built day: every row, its path points (STEP M<k>, H<j>, L<j>) set apart before the stamper | the 8 stamps filled; empty never 0; known_at never after as_of; a built day: ENTRY, FILLED and an empty PATH stamped, every path point counted apart, never stamped as a live value (known at e + W, after its own time: rule 14) |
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
