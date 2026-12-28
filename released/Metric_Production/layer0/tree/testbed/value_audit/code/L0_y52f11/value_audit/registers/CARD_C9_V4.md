# C9 range_register: the card (edition 4)

**Edition 4 (CLK for the JUDGE, 7 Oct 2026; FOR CLK 13:48:05Z: C13's speed edition prod_C13_v3 50cb8805e367d376 in force since row 94, whose parts edition 3 refused: its list of C13's editions named prod_C13_v1 and prod_C13_v2 only)** = edition 3 (registers/CARD_C9_V3.md 00f2cd93a4e48e37) with only the producer edition: code/prod_C9_v5.py d8a46ee26caf5f20 (= prod_C9_v4.py 13094e38e366fa72 with ONE change: the editions of C13 whose parts are read are the ones named and every edition of that producer with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions), so no later installed edition of C13 is refused; nothing else). It is its own driver, as edition 3 (style parts, the same argv). No rule, case, setting or value changes: the rows written are edition 3's, byte for byte (C13 v3's parts are C13 v2's, T5 job 8999).


**Edition 3 of the card (LYD for the JUDGE, 6 Oct 2026, board gL; FOR LYD 21:42:06Z, FOR ALL 21:41:50Z and 21:53:22Z): AN IMPORT-ONLY EDITION, no rule changed.** The producer code/prod_C9_v4.py (13094e38e366fa72) is the in-force code/prod_C9_v2.py (e4ae3036f86cea47, card edition 2) with only its imports changed: it wraps the core code/prod_C9_v3.py (2adf496d20e1b288), which is code/prod_C9_v1.py (5b29eefa9b6b374b) with ONE line changed, 'import prod_C13_v1 as C13' becomes 'C13 = EL.load("C13")' through code/edition_loader_v1.py (175ef84d1e97c41a), so C13 is the edition in force (prod_C13_v2.py, whose code is prod_C13_v1.py's), never prod_C13_v1.py. Its prover code/prove_C9_v2.py (b1a45949d4f690e5) is code/prove_C9_v1.py (467fd348776f1219) with only its two imports changed the same way. Why: DB2's import guard (day_build_v36 and v37) stops a member that imports another producer's file that is not its newest row (work_DB2/v36/t1/guard_pairs_1.txt). Proof, THE FAST PATH for an import-only edition (part 5): on 20 and 21 Jul the new wrapper's rows digest equals the in-force edition's on the same inputs, and itself run again (T5). Every other line of this card is card edition 2's.

**Edition 2 (DB2 for the JUDGE, 5 Oct 2026, board 4g, the owner's optimisation).** The producer code/prod_C9_v2.py (e4ae3036f86cea47) is edition 1 (code/prod_C9_v1.py 5b29eefa9b6b374b) IMPORTED UNCHANGED (day(), at(), stamp_rows() and every rule line) with ONE change: where C13's rows come from (rule 17). Edition 1's driver computed C13 again inside the C9 job: 17.8 GB (member peak; 10.1 GB the job) and about 82 s for 7.3 s of C9's own compute. Edition 2 reads C13's built parts of D and D-1, the same way as C10 edition 2 (CARD_C10_V2.md rule 20). Its rows are the same: part 5. Every other line of this card is edition 1's.


Producer C9: 51 metrics in 30 settings. Built on C13 minute_price (CARD_C13_V1.md, proven 5 Oct 2026): it reads C13's rows of D and D-1, never a stream. Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 5 Oct 2026). Built on it: none. No number in this card is measured: the windows 60, 120 and 240 minutes, the edge band 0.10 and the dial's 120 minutes are the brief's.

## 1. Purpose and meaning

**What it is.** For one coin at a minute end e, over the window of the last W minutes (W = 60, 120 or 240, the window closing at e): the highest high and the lowest low (C13's), the width between them in percent of the close and in units of the market's 2-hour dial, where the close sits in the window, how many separate times the minutes touched the top tenth and the bottom tenth of the width, and how many minutes ago each edge was last set. For the market: the median position and the median width in dials over the roster, and the share of coins whose window is tight (under 1 dial). The record's "market" metrics of the other quantities are BTC's own values.

**What it is used for.** Is the coin (or the market) in a range or on a leg, how wide is it against the market's usual 2 hours, is price at an edge or in the middle, and has the range been tested at its edges.

**How to read it.**
- width pct = 100 x (high - low) / close; width dials = width pct / dial, the dial being the median 120-minute width pct of the roster's coins at e: under 1 a window tighter than the market's usual 2 hours (chop territory), over 2 a window that is a leg (the brief's words, hypotheses for the test bed).
- pos = (close - low) / (high - low): 0 at the window low, 1 at its high; empty NO_RANGE when the window has one price.
- touches high: the runs of consecutive minutes whose high reaches the top tenth of the width, each run counted once; a range tested at both edges several times is one the market respects. touches low the same at the bottom.
- min since high: the minutes since the latest minute whose high is the window high (0: the minute ending at e set it); min since low the same.
- A window reads its valued minutes: a minute C13 has empty is skipped and the value is flagged SHORT_WINDOW (fewer than W minutes read). The value at e is empty when C13 is empty at e.
- At a fire, every setting shows the last full minute; the window of the W minutes ending at the fire is beside, switched off.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)














**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** The registry's blanks are the window (60, 120, 240 minutes) and the scope (coin or market); the quantity is the range part. The record's market metrics of the seven coin quantities (m7w<W>_mkt_<quantity>) are BTC's coin values: they sit with their coin setting, read for BTC.

| Setting | Quantity | Window | Scope | Aggregate | Metrics |
|---|---|---|---|---|---|
| S01, S08, S15 | width pct | 60, 120, 240 | coin | 100 x (high - low) / close | coin.m7w<W>_width_pct; m7w<W>_mkt_width_pct (BTC) |
| S02, S09, S16 | width dials | 60, 120, 240 | coin | width pct / dial | coin.m7w<W>_width_dials; m7w<W>_mkt_width_dials (BTC) |
| S03, S10, S17 | pos | 60, 120, 240 | coin | (close - low) / (high - low) | coin.m7w<W>_pos; m7w<W>_mkt_pos (BTC) |
| S04, S11, S18 | touches high | 60, 120, 240 | coin | runs of minutes in the top tenth | coin.m7w<W>_touches_high; m7w<W>_mkt_touches_high (BTC) |
| S05, S12, S19 | touches low | 60, 120, 240 | coin | runs of minutes in the bottom tenth | coin.m7w<W>_touches_low; m7w<W>_mkt_touches_low (BTC) |
| S06, S13, S20 | min since high | 60, 120, 240 | coin | minutes since the window high was last set | coin.m7w<W>_min_since_high; m7w<W>_mkt_min_since_high (BTC) |
| S07, S14, S21 | min since low | 60, 120, 240 | coin | minutes since the window low was last set | coin.m7w<W>_min_since_low; m7w<W>_mkt_min_since_low (BTC) |
| S22, S25, S28 | pos median | 60, 120, 240 | market | the median of the coins' pos | m7w<W>_mkt_pos_median |
| S23, S26, S29 | width dials median | 60, 120, 240 | market | the median of the coins' width dials | m7w<W>_mkt_width_dials_median |
| S24, S27, S30 | tight share | 60, 120, 240 | market | the share of coins with width dials under 1 | m7w<W>_mkt_tight_share |

(<W> is 060, 120 or 240; the settings file names each of the 51 metrics in its row.)

**The scale and the limits.** Filled by the test run (T6): no measured number is written in step 1.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Days read |
|---|---|---|
| C13 S01 close, S02 high, S03 low, S04 no trade of every roster coin | prod_C13_v1.day() rows, passed as arguments (inputs={'C13': {D: rows, D-1: rows}}) | D; D-1 for the windows of the first 239 minutes of D |
| at a fire e: C13's trades rows of every roster coin at e - k x 60 s, k = 0 to 239 | prod_C13_v1's Coin (trades_at), called by C9 when no inputs are given | the day of each moment |
| roster | knowledge/roster/ROSTER_<monday>.csv (through C13) | the week of D |

**Outputs**, per setting: for each roster coin (S01 to S21) or the market (S22 to S30), a value at each of the 1,440 minute ends of D and at any moment the caller names: a share or a percent rounded once to 12 decimal places (S01 to S03 and their windows, S22 to S30), a count or a number of minutes (S04 to S07 and their windows), or empty with its reason. With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | C9, C13, their readers and the stamper, each with sha16 |
| source | every file C13 read, each with sha16 |
| as_of | e |
| known_at | the latest known_at of the C13 rows the value reads (the window's minutes; for the width dials also the dial's coins); the market: the latest of the coins counted; empty: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s |
| stale | true when the value is empty because a feed went quiet or thin (C13's TRADES_HOLE or THIN_FEED at e; the market when every coin's reason is one of them) |
| empty_reason | none, or the reason |

- Beside, switched off: at a fire, every setting over the W minutes ending at the fire (<setting>.fire_second_off); the market's coverage (<setting>.coverage: the count of coins with a value).
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, NO_RANGE, NO_DIAL.
- Flags: DUPLICATE_ROW, NO_RATE_BASE, SHORT_WINDOW, BAD_INPUT.

C13's reasons and flags pass through with C13's meaning; NO_RANGE as C8's (one price); BAD_INPUT is also a market flag naming a coin taken out while others count (A1 rule 10). NO_DIAL (no coin has a 120-minute width at e, or the dial is 0) and SHORT_WINDOW (the window read fewer than W minutes: the record's SHORT-WINDOW) are new.

## 3. Where the information comes from, and how it is processed

**Source.** C13's rows (CARD_C13_V1.md): close, high and low of the 60 s ending at a minute end, received by it; no trade 1 when the coin is seen with no trade in that window (the price carried, high = low = close); each row with C13's known_at, stale, reason and flags. C9 takes them as arguments (STEP2_BUILD_SKILL_V2) and calls C13 itself only when none are given.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The window of e for W minutes: C13's rows of the coin at the W minute ends e - (W - 1) x 60 s, ..., e - 60 s, e; for the first W - 1 minutes of D it reaches into D-1's rows [the brief: the minutes [m - W + 1, m], the window reaching into D-1].
2. A coin's value at e is empty with C13's reason when C13's close at e is empty (stale as C13's). A minute of the window C13 has empty is skipped; a minute with no trade counts at its carried price. A window that reads fewer than W minutes is flagged SHORT_WINDOW:<coin> [the brief: it reads its valued minutes, named SHORT-WINDOW; OPEN O1].
3. high = the largest C13 high of the minutes read; low = the smallest C13 low [the brief].
4. width pct = 100 x (high - low) / close, the close being C13's close at e [the brief's UNIT line].
5. pos = (close - low) / (high - low); empty NO_RANGE when high = low [the brief: NaN when high = low].
6. The dial at e = the median of the 120-minute width pct (rule 4, W = 120) over the roster coins with one at e; width dials = width pct / dial; empty NO_DIAL when no roster coin has a 120-minute width pct at e or the dial is 0 [the brief: the market's 2-hour dial, the median coin 2-hour range; OPEN O2].
7. touches high = the number of runs of consecutive window minutes (minute ends 60 s apart) whose high is at or above high - 0.10 x (high - low); a skipped minute ends a run; touches low the same with lows at or below low + 0.10 x (high - low) [the brief: TOUCH_X 0.10, a touch counted once per run].
8. min since high = (e - the latest window minute end whose high equals the window high) / 60 s; min since low the same with the low [the brief].
9. Every quotient exact, rounded once to 12 decimal places, half up, a tie away from zero; a median from the exact values, rounded once [C8 O1, A1 R2].
10. Flags of a coin value: the flags of every C13 row of its window (DUPLICATE_ROW, NO_RATE_BASE), each naming the coin, and SHORT_WINDOW:<coin>; an empty value carries no flag [A1 rule 10, O8].
11. known_at: the latest known_at of the C13 rows the value reads (for the width dials also those of the dial's coins); empty: e [A1 S4].
12. The market settings: S22, S25, S28 the median of the coins' pos; S23, S26, S29 the median of the coins' width dials; S24, S27, S30 the share of the coins with a width dials value whose width dials is under 1; over the roster coins with a value, the median as C8's (the middle one, or the mean of the two middle ones); the coverage beside [the brief: the roster median of width dials and of pos, the share of coins with width dials under 1].
13. A market value with no coin valued is empty with the coins' common reason, else ALL_COINS_EMPTY; stale when every coin's reason is stale; flags: the coins counted's, and BAD_INPUT:<coin> for a coin taken out by a bad row while others count; without a roster every value is empty NO_ROSTER [A1 rules 8, 10].
14. At a fire e, every setting gives the last full minute; beside, switched off, the same rules over C13's windows ending at e, e - 60 s, ..., e - (W - 1) x 60 s (the dial too) [A1 rule 12].
15. The coins are the week's roster's, by their Binance symbols; a coin off the roster is ignored; a changed file stops the run (C13 rule 17) [A1 rules 14, 15].
16. The day call: every setting at each of the 1,440 minute ends of D; the inputs are C13's day rows of D and D-1 [A1].
17. C13's rows from its built parts (edition 2, board 4g): (a) a part is used only when its banner names producer C13 and prod_C13_v1.py or prod_C13_v2.py and the sha256 of its whole text equals the text_sha16 of the manifest part beside it, else REFUSED; (b) the rows of the names index() reads (S01, S02, S03, S04) are restored exactly as C13 gave them: as_of and known_at int, value Decimal (S04 an int, 0 or 1), stale True for 1, the empty reason or None, the flags string; (c) D: every such row of D's part; D-1: the rows of D-1's part at the last 239 minute ends of D-1 of every coin of D's roster; (d) a coin of D's roster without all those rows in D-1's part, another symbol in D-1's roster, or no D-1 part: its D-1 rows computed as edition 1 did (prove_C9_v1.c13_prev on the packs of D-1); (e) the manifest names each part read (file and text sha16, C13's edition) and the files (d) read; the rows of day() do not depend on it [the owner 5 Oct 19:0xZ; the JUDGE DB2_V4 ruling 3 and 19:59:58Z: T5 EQUAL of a cut].

**OPEN choices** (the recommended one first, applied; the JUDGE rules in this lane):
- O1 A minute missing inside the window. A (applied): the window reads its valued minutes, flagged SHORT_WINDOW (the record's own rule); a skipped minute ends a touch run. B: the value empty when any minute of the window is missing (a 2-hour window across the 28 Jul outage would then be empty for hours).
- O2 The dial. A (applied): the median 120-minute width pct of the roster's coins at e, known at e, computed here from C13's rows (the brief's words: the median coin 2-hour range; the record's own dial is old code and is never a source). B: the same at e - 60 s (the record's row convention, the dial of the minute before).

## 4. Edge cases

Each case is a small planted input and its exact answer, in the grammar of code/plant_Q1_v1.py, read through C13 (D and D-1) and then C9. Roster BTC and ETH, m = 12:00 of 21 Aug 2026, the answer for BTC, unless said otherwise; times are seconds before (-) or after m; "the minute m - k" is the minute ending k minutes before m, and a trade "at m - k" is stamped 0.5 s before that minute end (t = -(60k + 0.5) s). The background of every coin: a trade every whole second at 100, received 50 ms late: every minute has high = low = close = 100. The range R of a coin: a trade at 104 at m - 30 and a trade at 96 at m - 10 (close 100 at m): at every W, high 104, low 96, width pct 8, pos 0.5, touches 1 and 1, min since high 30, min since low 10; with ETH flat the dial is the median of 8 and 0, 4, so BTC's width dials are 2.

**Shared: the input cases of a producer built on another (C13 is the input), with C9's answers:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty at e: NO_FILE | BTC's trades file of D missing; ETH R | BTC S01 empty NO_FILE, not stale; S22 0.5, S23 1 (the dial is ETH's own 8), S24 0, coverage 1 |
| N1b | input empty: TRADES_HOLE | BTC's trades stop at -61; ETH R | BTC S01 empty TRADES_HOLE, stale; S22 0.5 |
| N1c | input empty: THIN_FEED | BTC thin; ETH R | BTC S01 empty THIN_FEED, stale; S22 0.5 |
| N1d | input empty: BAD_INPUT | a BTC trade of unknown side at -30; ETH R | BTC S01 empty BAD_INPUT; S22 0.5 and S23 1, flagged BAD_INPUT:BTC |
| N1e | input empty: ALL_COINS_EMPTY | BTC's trades stop at -61, ETH thin | S22, S23, S24 empty ALL_COINS_EMPTY, stale |
| N1f | input empty: NO_ROSTER | no roster file | every setting empty NO_ROSTER |
| N2 | the input with no range | nothing planted | S01 0, S02 empty NO_DIAL (the dial is 0), S03 empty NO_RANGE, S04 1, S05 1 (every minute is at both edges: one run), S06 0, S07 0; S22 empty NO_RANGE, S23 and S24 empty NO_DIAL |
| N3 | the floors: the edge band, at and under | 104 at m - 30, 103.2 at m - 20 (exactly at 104 - 0.10 x 8), 103.1 at m - 15 (under), 96 at m - 10 | S04 2 (103.2 touches, 103.1 does not), S06 30; the tight 1: see E210 (width dials exactly 1 is not tight) |
| N4 | a window across 00:00 | m = 00:30; a trade at 104 at m - 40 (23:50 of D-1), 96 at m - 10 | S01 8, S03 0.5, S06 40, S07 10 (D-1's minutes read) |
| N5 | the read at a fire | R; a trade at +20 s at 106; a fire at +30 | the last full minute: S01 8, S03 0.5, S06 30; beside, the 60 windows ending at the fire: S01 10, S03 0.4, S06 0 |
| N5b | a fire exactly at m | R; a fire at +0 | S01 8; beside 8 |
| N6 | too little history | m = 00:30; BTC's trades file of D-1 missing; 96 at m - 10 | the 31 minutes of D-1 and 00:00 are empty, 30 read: S01 4, S03 1, S07 10, each flagged NO_RATE_BASE:BTC and SHORT_WINDOW:BTC |
| N7 | a coin unseen | ETH's trades stop at -61; BTC R | S02 1 (the dial is BTC's own 8); S22 0.5, S23 1, S24 0, coverage 1 |
| N8 | an input after e | R; a trade at -0.5 s at 110 received at +5 s | S01 8: unchanged |

**C9's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's trades file of D changed after the expected list | every setting REFUSED, nothing written |
| E201 | the range, every setting | BTC R | at 60, 120 and 240: width pct 8, width dials 2, pos 0.5, touches 1 and 1, min since high 30, min since low 10; S01 known_at -0.95; the market at every W: pos median 0.5 (ETH has no range), width dials median 1 (2 and 0), tight share 0.5 |
| E201b | a flat coin | the same, read for ETH | ETH S01 0, S02 0, S03 empty NO_RANGE, S04 1, S05 1, S06 0, S07 0 |
| E202a | the 60-minute edge, inside | a trade at 104 at m - 59 | S01 4, S03 0, S06 59, S07 0 |
| E202b | the 60-minute edge, outside | a trade at 104 at m - 60 | S01 0, S03 empty NO_RANGE; S08 4, S13 60 |
| E202c | the 240-minute edge | a trade at 104 at m - 239 | S15 4, S20 239; S08 0 |
| E203 | the edge band | 104 at m - 30 and m - 29 (one run), 103.2 at m - 20 (exactly at 104 - 0.10 x 8), 103.1 at m - 15 (under), 96 at m - 10 | S04 2, S05 1, S06 29, S01 8 |
| E204 | a skipped minute ends a run | 104 at m - 30, m - 29 and m - 28, a trade of unknown side at -1740.3 s (C13 empty at m - 29), 96 at m - 10 | S04 2 (the runs m - 30 and m - 28), S06 28, S01 8, each flagged SHORT_WINDOW:BTC |
| E205 | the minute at e sets the high | 104 at -0.5 s (the close), 96 at m - 10 | S01 7.692307692308, S03 1, S06 0, S07 10 |
| E206 | two equal highs | 104 at m - 30 and m - 20, 96 at m - 10 | S04 2, S06 20 |
| E207 | a minute with no trade | no trade stamped between -420 s and -360 s, a trade at -420 s at 97 (C13 at m - 6: no trade 1, close 97 carried); 104 at m - 30 | S01 7, S03 0.428571428571, S05 1 (m - 7 and m - 6, one run), S07 6 |
| E210 | the tight share and its 1 | roster BTC, ETH, SOL: BTC R; ETH 102 at m - 30 and 98 at m - 10; SOL flat | the dial 4; width dials 2, 1 and 0: S24 and S27 0.333333333333 (ETH's 1 is not under 1), S23 and S26 1, S22 and S25 0.5 |
| E211 | a flag counted | BTC R with the trade at m - 30 written twice (one id) | S01 8 and S22 0.5, flagged DUPLICATE_ROW:BTC |
| E212 | flags of a coin left out | BTC: the repeated row and a trade of unknown side at -20 s; ETH R | S22 0.5 flagged BAD_INPUT:BTC only |
| E213 | flags beside an empty value | roster BTC: the repeated row and a trade of unknown side at -20 s | S22 empty BAD_INPUT, no flag |
| E214 | no rate base, counted | BTC's trades file of D-1 missing; BTC R | S01 8 and S22 0.5, flagged NO_RATE_BASE:BTC |
| E215 | no rate base, left out | BTC's trades file of D-1 missing (BTC flat); ETH R | S22 0.5, no flag (BTC has no range); S23 1 flagged NO_RATE_BASE:BTC (BTC's 0 counts) |
| E216 | no rate base, empty | roster BTC, its trades file of D-1 missing, flat | S22 empty NO_RANGE, no flag |
| E217 | a short window, left out | BTC: a trade of unknown side at -1740.3 s, flat; ETH R | S22 0.5, no flag; S23 1 flagged SHORT_WINDOW:BTC |
| E218 | a short window, empty | roster BTC: a trade of unknown side at -1740.3 s, flat | S22 empty NO_RANGE, no flag |
| E219 | off the roster | a SOL trade at -0.5 s | no SOL row |
| E220 | a full day | a whole day | 1,440 rows of S01 per coin and of S22 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_Q1_v1.py, a new folder per run on the SSD), read through prod_C13_v1.py (D and D-1) and then prod_C9_v1.py: day() for a case read at m, at() for a case read at a fire | every setting the case is about gives its exact answer, flags, stated stamps and stated variants; a changed file stops the run |
| T2 Two readings | each case through the independent reading code/oracle_C9_v1.py (C13's reading oracle_C13_v2.py, then C9's rules; edges_check_v14.py --card, before building) | it equals the hand answer |
| T3 Real day | 17 Sep 2026: every setting at every minute end, the coin settings of the 48 coins and the market | every value equals the independent reading on the day's rows (oracle_C9_v1.py on C13's trades reading of every roster coin, D-1 included, from packs of its own, on the runner); every difference explained to the row |
| T4 Stamps and empties | every value of T3's day() | the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() of 17 Sep run twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 (a later edition) |

**Edition 2 results (5 Oct 2026, runner jobs 6857 and 6858, test roots work_DB2/opt/c13cons_<D>_<job>).**

| Test | Result |
|---|---|
| T3 rows text (every line after the banner) against the built part | 20 Jul: edition 2 0002c4bbfb3b05e0, the built part 0002c4bbfb3b05e0: SAME (4 coins of 20 Jul's roster not in 19 Jul's part computed by rule 17d). 17 Sep: 0e59bb9b3d692178 SAME (no 16 Sep part: the 48 coins' D-1 rows computed by rule 17d) |
| T4 stamps | 20 Jul: 1,537,920 rows stamped, 0 faults; 17 Sep: 1,477,440 rows, 0 faults; the stamper refused 2 of 2 planted faults: PASS |
| T5 same bytes | day() twice: 20 Jul adb916409a8ff753 twice, 17 Sep c24e9c9609d59f28 twice: SAME. Rows digest (the manifest left out): 20 Jul e9ea694998c0c6ad, 17 Sep 72442363fd6bac49; set beside edition 1's rows digest computed the old way (jobs 6859, 6860: hb/DB2.txt) |
| Breaks of rule 17 (20 Jul) | value read as float: CAUGHT (a crash, AttributeError: not counted case by case); stale inverted: CAUGHT; D-1 window one minute end short: CAUGHT |
| Measure | 20 Jul: 4.8 s (read 0.8 s, day() 4.0 s), peak 776 MB. 17 Sep: 13.4 s (the 48 coins' D-1 rows computed, warm packs), largest worker 2,327 MB. Edition 1: 17.8 GB (member peak; 10.1 GB the job) and about 82 s for 7.3 s of C9's own compute |
| T1 and T2 | edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again through edition 2 and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt |

**Card edition 3 results: THE FAST PATH for an import-only edition (6 Oct 2026; runner jobs 8667 (20 Jul) and 8651 (21 Jul), both exit 0; first runs 8623, 8649, 8657).** Recipe, each run in its own process, workers 1, on the finals' inputs (volat_l0b/<D>/C13.tsv.gz and the day before's, and the packs of the final's own job: work_DB2/20260720/links_C9_7028, work_DB2/20260721/links_C9_7030_r2; on 20 Jul 4 coins' D-1 rows are computed from packs, rule 17d): run_day of the in-force edition, of the new wrapper, and of the new wrapper again; the rows digest is the build's T5 (the digest of run_day's rows, the manifest left out, day_build_v35 line 1719).

| Day | in-force | new | new again | rows | the final's recorded t5_hash | record |
|---|---|---|---|---|---|---|
| 20 Jul (job 8667) | 7b7a38af80115fe0 | 7b7a38af80115fe0 | 7b7a38af80115fe0 | 1,537,920 | 7b7a38af80115fe0 | EQUAL |
| 21 Jul (job 8651) | 8814fe5345024e9d | 8814fe5345024e9d | 8814fe5345024e9d | 1,537,920 | 8814fe5345024e9d | EQUAL |

Modules loaded by the new wrapper: prod_C9_v4, prod_C9_v3, prove_C9_v2 (when rule 17d computes) and prod_C13_v2 only. Measure (job 8667, 20 Jul): 12.3 s, peak 826 MB, as the in-force edition.
T1, T2, T3 and T4 are card edition 2's: every rule line is the same code.

INSTALL PASS C9 prod_C9_v4.py 13094e38e366fa72 IMPORT FAST PATH PASS jobs 8667,8651

## Edition 4: its tests (CLK, 7 Oct 2026; job 9102, parts13_t_v1.py 3b38e160fa699f14, 20 Jul, workers 1)

- T1 (the edition against the one before): run_day on the final parts (C13 of 20 Jul r7 and 19 Jul r6, made by prod_C13_v2): the same rows as prod_C9_v4's.
- T2 (the reason and a planted break): on C13 v3's parts (job 8999's T5 files of 20 and 19 Jul) prod_C9_v4 refuses them (PartError), prod_C9_v5 reads them and gives the same rows; the planted break (the editions with a row not consulted) refuses them again: caught.
- T3 (the values): no value changes: T5 gives the body of the final part byte for byte.
- T4 (stamps): job 9102 (t4_speed_v2.py e640348e326d69be): every row of the T5 file through prod_C9_v5's stamp_rows(): 1,144,800 rows stamped, 0 refused.
- T5 (byte-identical to the final part, on C13 v3's parts): prod_C9_v5 written by l0b_write_v2, the banner line apart: 20 Jul a26d2571602e4ea3 = volat_l0b/20260720_r7/C9.tsv.gz (1,144,801 lines). The T5 file: work_CLK/speed/t5_9102/20260720/C9.tsv.gz.

INSTALL PASS C9 prod_C9_v5.py d8a46ee26caf5f20 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9102
