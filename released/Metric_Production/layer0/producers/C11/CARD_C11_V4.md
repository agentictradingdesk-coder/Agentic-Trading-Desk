# C11 level_distance: the card (edition 4)

**Edition 4 (CLK for the JUDGE, 7 Oct 2026; FOR CLK 13:48:05Z: C13's speed edition prod_C13_v3 50cb8805e367d376 in force since row 94, whose parts edition 3 refused: its list of C13's editions named prod_C13_v1 and prod_C13_v2 only)** = edition 3 (registers/CARD_C11_V3.md b8b03eaf471714e0) with only the producer edition: code/prod_C11_v5.py 9a3a013dd3f910bd (= prod_C11_v4.py 6a0cfad4d674faf1 with ONE change: the editions of C13 whose parts are read are the ones named and every edition of that producer with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions), so no later installed edition of C13 is refused; nothing else). It is its own driver, as edition 3 (style parts, the same argv). No rule, case, setting or value changes: the rows written are edition 3's, byte for byte (C13 v3's parts are C13 v2's, T5 job 8999).


**Edition 3 of the card (LYD for the JUDGE, 6 Oct 2026, board gL; FOR LYD 21:42:06Z, FOR ALL 21:41:50Z and 21:53:22Z): AN IMPORT-ONLY EDITION, no rule changed.** The producer code/prod_C11_v4.py (6a0cfad4d674faf1) is the in-force code/prod_C11_v2.py (2f6862733cabf8bc, card edition 2) with only its imports changed: it wraps the core code/prod_C11_v3.py (aadf2404d260d521), which is code/prod_C11_v1.py (fb99dca5e0bc155e) with ONE line changed, 'import prod_C13_v1 as C13' becomes 'C13 = EL.load("C13")' through code/edition_loader_v1.py (175ef84d1e97c41a), so C13 is the edition in force (prod_C13_v2.py, whose code is prod_C13_v1.py's), never prod_C13_v1.py. Its prover code/prove_C11_v2.py (474f765539069add) is code/prove_C11_v1.py (935722721e06c94a) with only its two imports changed the same way. Why: DB2's import guard (day_build_v36 and v37) stops a member that imports another producer's file that is not its newest row (work_DB2/v36/t1/guard_pairs_1.txt). Proof, THE FAST PATH for an import-only edition (part 5): on 20 and 21 Jul the new wrapper's rows digest equals the in-force edition's on the same inputs, and itself run again (T5). Every other line of this card is card edition 2's.

**Edition 2 (DB2 for the JUDGE, 5 Oct 2026, board 4g, the owner's optimisation).** The producer code/prod_C11_v2.py (2f6862733cabf8bc) is edition 1 (code/prod_C11_v1.py fb99dca5e0bc155e) IMPORTED UNCHANGED (day(), at(), stamp_rows() and every rule line) with ONE change: where C13's rows come from (rule 13). Edition 1's driver computed C13 again inside the C11 job: 22.2 GB (member peak; 9.9 GB the job) and about 70 s for 1.8 s of C11's own compute. Edition 2 reads C13's built parts of D and D-1, the same way as C10 edition 2 (CARD_C10_V2.md rule 20). Its rows are the same: part 5. Every other line of this card is edition 1's.


Producer C11: 8 metrics in 8 settings. Built on C13 minute_price (CARD_C13_V1.md, proven 5 Oct 2026): it reads C13's rows of D-1 and D, never a stream. Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 5 Oct 2026). Built on it: none. THE BRIEF GIVES THE EIGHT NAMES AND NOTHING ELSE (no description, no reader, no window, no stream doc): every definition below is read from the metric's own name, each choice the name leaves open is an OPEN choice ruled in this lane, and no number is added (the ATR's window is the day's own, O1).

## 1. Purpose and meaning

**What it is.** For one coin at a minute end e: how far the close is from the day's high and from the day's low so far (in percent of the close, and in units of the day's average true range), from the nearer of the two (signed by its side), and from the prior day's high and low; and whether today has already crossed the prior day's high or low, and on which side last.

**What it is used for.** Is price at today's edge or in the middle, has it broken out of yesterday's range, and how far a move to a day level would be against the day's typical minute range. Nobody reads these values today.

**How to read it.**
- dist dayhigh pct = 100 x (day high - close) / close, 0 at the day's high; dist daylow pct = 100 x (close - day low) / close, 0 at the day's low. Neither is ever negative.
- the atr settings: the same distances over the day's average true range (the mean, over the day's minutes so far, of each minute's true range: from the lower of its low and the previous close to the higher of its high and the previous close); empty NO_RANGE when the day has had no range at all.
- dist extreme side pct: the distance to the nearer day extreme, + when it is the high, - when it is the low (a tie reads +).
- dist pdhigh pct = 100 x (prior day high - close) / close: positive under it, negative above it (a breakout); dist pdlow pct = 100 x (close - prior day low) / close: negative below it.
- pd extreme crossed side: +1 when today's high has passed the prior day's high, -1 when today's low has passed the prior day's low, 0 when neither; when both, the side crossed later.
- "The day" is C13's 1,440 minute ends of D (00:00 to 23:59, the producers' day); the prior day is those of D-1; a minute C13 has empty is not read.
- At a fire, every setting shows the last full minute; beside, the day's minutes with C13's 60 s ending at the fire as the newest, switched off.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)







**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** The registry's blanks are the level (day high, day low, the nearer day extreme, prior day high, prior day low, the prior day's extreme crossed) and the unit (pct or atr).

| Setting | Level | Unit | Scope | Aggregate | Metrics |
|---|---|---|---|---|---|
| S01 | day high | pct | coin | 100 x (day high - close) / close | S.dist_dayhigh_pct |
| S02 | day low | pct | coin | 100 x (close - day low) / close | S.dist_daylow_pct |
| S03 | day high | atr | coin | (day high - close) / ATR | S.dist_dayhigh_atr |
| S04 | day low | atr | coin | (close - day low) / ATR | S.dist_daylow_atr |
| S05 | nearer day extreme | pct | coin | + S01 when S01 <= S02, else - S02 | S.dist_extreme_side_pct |
| S06 | prior day high | pct | coin | 100 x (prior day high - close) / close | S.dist_pdhigh_pct |
| S07 | prior day low | pct | coin | 100 x (close - prior day low) / close | S.dist_pdlow_pct |
| S08 | prior day extreme crossed | side | coin | +1, -1 or 0 | S.pd_extreme_crossed_side |

**The scale and the limits.** Filled by the test run (T6): no measured number is written in step 1.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Days read |
|---|---|---|
| C13 S01 close, S02 high, S03 low of every roster coin | prod_C13_v1.day() rows, passed as arguments (inputs={'C13': {D-1: rows, D: rows}}) | D-1 (the prior day, and the previous close of 00:00) and D |
| at a fire e: C13's trades rows of the coin at the minute ends of D up to e and at e | prod_C13_v1's Coin (trades_at), called by C11 when no inputs are given | D-1 and D |
| roster | knowledge/roster/ROSTER_<monday>.csv (through C13) | the week of D |

**Outputs**, per setting and per roster coin: a value at each of the 1,440 minute ends of D and at any moment the caller names: a percent or an ATR multiple rounded once to 12 decimal places, or a side (+1, -1, 0); or empty with its reason. With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | C11, C13, their readers and the stamper, each with sha16 |
| source | every file C13 read, each with sha16 |
| as_of | e |
| known_at | the latest known_at of the C13 rows the value reads; empty: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s |
| stale | true when the value is empty because a feed went quiet or thin (C13's TRADES_HOLE or THIN_FEED at e) |
| empty_reason | none, or the reason |

- Beside, switched off: at a fire, every setting with C13's 60 s ending at the fire as the day's newest minute (<setting>.fire_second_off).
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, NO_RANGE, NO_PRIOR_DAY.
- Flags: DUPLICATE_ROW, NO_RATE_BASE.

C13's reasons and flags pass through; NO_RANGE as C8's (the day has had no range: its ATR is 0); NO_PRIOR_DAY is new (no minute of D-1 has a value).

## 3. Where the information comes from, and how it is processed

**Source.** C13's rows (CARD_C13_V1.md): close, high and low of the 60 s ending at each minute end, received by it (a minute with no trade at its carried price), with C13's known_at, stale, reason and flags. C11 takes them as arguments (STEP2_BUILD_SKILL_V2) and calls C13 itself only when none are given.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The day's minutes at e: C13's rows of the coin at the minute ends of D from 00:00 to e that C13 has valued (a minute C13 has empty is not read; a minute with no trade counts at its carried price); the prior day's minutes: those of D-1, 00:00 to 23:59 [C13 rule 5; OPEN O3].
2. A value at e is empty with C13's reason when C13's close at e is empty (stale as C13's) [A1 rule 7].
3. The day high = the largest C13 high of the day's minutes, the day low = the smallest C13 low; the close = C13's close at e.
4. S01 = 100 x (day high - close) / close; S02 = 100 x (close - day low) / close [the names: distance to the day high, to the day low, in pct].
5. A day minute's true range = max(its high, pc) - min(its low, pc), pc the close of the day's previous minute read, for the day's first minute the prior day's last minute read, and with none the minute's own high - low; ATR = the mean true range of the day's minutes; S03 = (day high - close) / ATR, S04 = (close - day low) / ATR; empty NO_RANGE when ATR = 0 [the names: in ATR; OPEN O1].
6. S05 = S01 when S01 <= S02, else -S02 [the name: the extreme's side; OPEN O2].
7. The prior day high and low = the largest high and the smallest low of the prior day's minutes; S06 = 100 x (prior day high - close) / close; S07 = 100 x (close - prior day low) / close; S06, S07 and S08 empty NO_PRIOR_DAY when the prior day has no minute read [the names].
8. S08: the first day minute whose high is above the prior day high crosses up, the first whose low is below the prior day low crosses down; +1 when only up has come, -1 when only down, 0 when neither; with both, the side of the later first crossing, and 0 when both came in one minute [the name: the prior day's extreme crossed, its side; OPEN O4].
9. Every quotient exact, rounded once to 12 decimal places, half up, a tie away from zero [C8 O1].
10. Flags: those of C13's row at e (DUPLICATE_ROW, NO_RATE_BASE); an empty value carries none; known_at = the latest known_at of the day's minutes read; empty: e [A1 rule 10, S4].
11. At a fire e, every setting gives the last full minute; beside, switched off, the same rules over the day's minutes through the last minute end strictly before e with C13's 60 s ending at e as the newest minute (its close the close): at a fire exactly at a minute end the two are the same [A1 rule 12].
12. The coins are the week's roster's, by their Binance symbols; a coin off the roster is ignored; a changed file stops the run (C13 rule 17); the day call: every setting at each of the 1,440 minute ends of D, the inputs C13's day rows of D-1 and D [A1].
13. C13's rows from its built parts (edition 2, board 4g): (a) a part is used only when its banner names producer C13 and prod_C13_v1.py or prod_C13_v2.py and the sha256 of its whole text equals the text_sha16 of the manifest part beside it, else REFUSED; (b) the rows of the names index() reads (S01, S02, S03) are restored exactly as C13 gave them: as_of and known_at int, value Decimal (S04 an int, 0 or 1), stale True for 1, the empty reason or None, the flags string; (c) D: every such row of D's part; D-1: the rows of D-1's part at the 1,440 minute ends of D-1 of every coin of D's roster; (d) a coin of D's roster without all those rows in D-1's part, another symbol in D-1's roster, or no D-1 part: its D-1 rows computed as edition 1 did (prove_C11_v1.c13_prev on the packs of D-1); (e) the manifest names each part read (file and text sha16, C13's edition) and the files (d) read; the rows of day() do not depend on it [the owner 5 Oct 19:0xZ; the JUDGE DB2_V4 ruling 3 and 19:59:58Z: T5 EQUAL of a cut].

**OPEN choices** (the recommended one first, applied; the JUDGE rules in this lane):
- O1 The ATR. A (applied): the mean true range of the day's minutes so far: its window is the day, the level's own, and no number is added. B: not produced until the owner names its period (the common 14 is a number the brief does not give).
- O2 The nearer extreme's sign. A (applied): + for the day high, - for the day low, a tie the high. B: unsigned, the side lost.
- O3 The day. A (applied): the producers' day, C13's minute ends 00:00 to 23:59 (the first holds the last minute before midnight), so every minute belongs to one day. B: the clock day, minute ends 00:01 to 24:00.
- O4 Both prior extremes crossed. A (applied): the side crossed later (a minute crossing both: 0). B: 0 whenever both were crossed.

## 4. Edge cases

Each case is a small planted input and its exact answer, in the grammar of code/plant_Q1_v2.py, read through C13 (D-1 and D) and then C11. Roster BTC and ETH, m = 12:00 of 21 Aug 2026, the answer for BTC, unless said otherwise; "the minute m - k at p": BTC's trades of the minute ending k minutes before m all at p (D-1 18:00 is m - 1080, D-1 06:00 is m - 1800, D-1 23:59 is m - 721). The background: a trade every whole second at 100, so a day with nothing planted is flat at 100. THE LEVELS L: the prior day at 103 (D-1 18:00) and at 98 (D-1 06:00); today 104 at m - 120 and 97 at m - 60; the close 100. Over the 721 minutes of D up to m the true ranges are 4, 4, 3, 3 and 0 elsewhere: ATR 14/721.

**Shared: the input cases of a producer built on another (C13 is the input), with C11's answers** (C11 has no market: no ALL_COINS_EMPTY and no coin unseen; no floor but the crossing, N3):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty: NO_FILE | BTC's trades file of D missing | S01 empty NO_FILE, not stale |
| N1b | input empty: TRADES_HOLE | BTC's trades stop at -61 | S01 empty TRADES_HOLE, stale |
| N1c | input empty: THIN_FEED | BTC thin | S01 empty THIN_FEED, stale |
| N1d | input empty: BAD_INPUT | a BTC trade of unknown side at -30 | S01 empty BAD_INPUT, not stale |
| N1f | input empty: NO_ROSTER | no roster file | every setting empty NO_ROSTER |
| N2 | the input with no range | nothing planted | S01 0, S02 0, S03 and S04 empty NO_RANGE, S05 0, S06 0, S07 0, S08 0 |
| N3a | the crossing, exactly at | D-1 18:00 at 103; m - 60 at 103 | S08 0 (not above), S06 3, S01 3 |
| N3b | the crossing, just above | D-1 18:00 at 103; m - 60 at 103.01 | S08 1, S06 3, S01 3.01 |
| N4 | across 00:00 | m = 00:00; D-1 18:00 at 103, D-1 06:00 at 97; the minute ending at 00:00 at 101 | the day is that one minute: S01 0, S02 0, S03 0 (its true range 1 from D-1's close 100), S06 1.980198019802, S07 3.960396039604, S08 0 |
| N5 | the read at a fire | L; a trade at +20 s at 105; a fire at +30 | the last full minute: S01 4; beside, with the 60 s ending at the fire as the newest minute: S01 5 |
| N5b | a fire exactly at m | L; a fire at +0 | S01 4; beside 4 |
| N6 | too little history | BTC's trades file of D-1 missing | S06, S07 and S08 empty NO_PRIOR_DAY; S01 0 flagged NO_RATE_BASE:BTC; S03 empty NO_RANGE |
| N8 | an input after e | L; a trade at -0.5 s at 110 received at +5 s | S01 4: unchanged |

**C11's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's trades file of D changed after the expected list | every setting REFUSED, nothing written |
| E401 | the levels | L | S01 4, S02 3, S03 206, S04 154.5, S05 -3, S06 3, S07 2, S08 -1 (down crossed later); S01 known_at -0.95 |
| E402 | one side crossed | D-1 18:00 at 103, D-1 06:00 at 98; m - 60 at 104 | S08 1, S06 3, S07 2 |
| E403 | the true range across 00:00 | D-1 23:59 at 90; m - 60 at 104 | the first minute's true range 10 (from 90): ATR 18/721, S03 160.222222222222; S07 10; S08 1 |
| E404 | a tie of the extremes | m - 120 at 104, m - 60 at 96 | S01 4, S02 4, S05 4 (the high) |
| E405 | a skipped minute | D-1 18:00 at 103; m - 60 at 104 with a trade of unknown side (C13 empty there) | S01 0, S08 0 (the 104 is never read) |
| E408 | both crossed in one minute | D-1 18:00 at 103, D-1 06:00 at 98; the minute m - 60 with high 104, low 97 | S08 0, S01 4, S02 3 |
| E409 | a flag | L with a trade at -30 s written twice (one id) | S01 4 flagged DUPLICATE_ROW:BTC |
| E410 | off the roster | a SOL trade at -0.5 s | no SOL row |
| E411 | a full day | a whole day | 1,440 rows of S01 per coin |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_Q1_v2.py, a new folder per run on the SSD), read through prod_C13_v1.py (D-1 and D) and then prod_C11_v1.py: day() for a case read at m, at() for a case read at a fire | every setting the case is about gives its exact answer, flags, stated stamps and stated variants; a changed file stops the run |
| T2 Two readings | each case through the independent reading code/oracle_C11_v1.py (C13's reading oracle_C13_v3.py, then C11's rules; edges_check_v14.py --card, before building) | it equals the hand answer |
| T3 Real day | 17 Sep 2026: every setting of the 48 coins at every minute end | every value equals the independent reading on the day's rows (oracle_C11_v1.py on C13's trades reading of every roster coin, 16 and 17 Sep, from packs of its own, on the runner); every difference explained to the row |
| T4 Stamps and empties | every value of T3's day() | the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() of 17 Sep run twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 (a later edition) |

**Edition 2 results (5 Oct 2026, runner jobs 6857 and 6858, test roots work_DB2/opt/c13cons_<D>_<job>).**

| Test | Result |
|---|---|
| T3 rows text (every line after the banner) against the built part | 20 Jul: edition 2 0528ba719e49cd87, the built part 0528ba719e49cd87: SAME (4 coins of 20 Jul's roster not in 19 Jul's part computed by rule 13d). 17 Sep: 0e58a5363c6fa5c7 SAME (no 16 Sep part: the 48 coins' D-1 rows computed by rule 13d) |
| T4 stamps | 20 Jul: 576,000 rows stamped, 0 faults; 17 Sep: 552,960 rows, 0 faults; the stamper refused 2 of 2 planted faults: PASS |
| T5 same bytes | day() twice: 20 Jul 28ff32fc9f12ea05 twice, 17 Sep e69ef3861cd12daf twice: SAME. Rows digest (the manifest left out): 20 Jul b265bb981bc7f01b, 17 Sep e5bc0a44bdcad0a2; set beside edition 1's rows digest computed the old way (jobs 6859, 6860: hb/DB2.txt) |
| Breaks of rule 13 (20 Jul) | value read as float: CAUGHT; stale inverted: CAUGHT; D-1 window one minute end short: CAUGHT |
| Measure | 20 Jul: 4.9 s (read 1.6 s, day() 3.2 s), peak 551 MB. 17 Sep: 5.6 s (the 48 coins' D-1 rows computed, warm packs), largest worker 2,334 MB. Edition 1: 22.2 GB (member peak; 9.9 GB the job) and about 70 s for 1.8 s of C11's own compute |
| T1 and T2 | edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again through edition 2 and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt |

**Card edition 3 results: THE FAST PATH for an import-only edition (6 Oct 2026; runner jobs 8667 (20 Jul) and 8651 (21 Jul), both exit 0; first runs 8623, 8649, 8657).** Recipe, each run in its own process, workers 1, on the finals' inputs (volat_l0b/<D>/C13.tsv.gz and the day before's, and the packs of the final's own job: work_DB2/20260720/links_C11_7028, work_DB2/20260721/links_C11_7030_r2; on 20 Jul 4 coins' D-1 rows are computed from packs, rule 17d): run_day of the in-force edition, of the new wrapper, and of the new wrapper again; the rows digest is the build's T5 (the digest of run_day's rows, the manifest left out, day_build_v35 line 1719).

| Day | in-force | new | new again | rows | the final's recorded t5_hash | record |
|---|---|---|---|---|---|---|
| 20 Jul (job 8667) | 0977f086ab896755 | 0977f086ab896755 | 0977f086ab896755 | 576,000 | 0977f086ab896755 | EQUAL |
| 21 Jul (job 8651) | c7628e5caf97419e | c7628e5caf97419e | c7628e5caf97419e | 576,000 | c7628e5caf97419e | EQUAL |

Modules loaded by the new wrapper: prod_C11_v4, prod_C11_v3, prove_C11_v2 (when rule 17d computes) and prod_C13_v2 only. Measure (job 8667, 20 Jul): 2.9 s, peak 629 MB, as the in-force edition.
T1, T2, T3 and T4 are card edition 2's: every rule line is the same code.

INSTALL PASS C11 prod_C11_v4.py 6a0cfad4d674faf1 IMPORT FAST PATH PASS jobs 8667,8651

## Edition 4: its tests (CLK, 7 Oct 2026; job 9102, parts13_t_v1.py 3b38e160fa699f14, 20 Jul, workers 1)

- T1 (the edition against the one before): run_day on the final parts (C13 of 20 Jul r7 and 19 Jul r6, made by prod_C13_v2): the same rows as prod_C11_v4's.
- T2 (the reason and a planted break): on C13 v3's parts (job 8999's T5 files of 20 and 19 Jul) prod_C11_v4 refuses them (PartError), prod_C11_v5 reads them and gives the same rows; the planted break (the editions with a row not consulted) refuses them again: caught.
- T3 (the values): no value changes: T5 gives the body of the final part byte for byte.
- T4 (stamps): job 9102 (t4_speed_v2.py e640348e326d69be): every row of the T5 file through prod_C11_v5's stamp_rows(): 426,240 rows stamped, 0 refused.
- T5 (byte-identical to the final part, on C13 v3's parts): prod_C11_v5 written by l0b_write_v2, the banner line apart: 20 Jul 022f58caccdd1fff = volat_l0b/20260720_r7/C11.tsv.gz (426,241 lines). The T5 file: work_CLK/speed/t5_9102/20260720/C11.tsv.gz.

INSTALL PASS C11 prod_C11_v5.py 9a3a013dd3f910bd T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9102
