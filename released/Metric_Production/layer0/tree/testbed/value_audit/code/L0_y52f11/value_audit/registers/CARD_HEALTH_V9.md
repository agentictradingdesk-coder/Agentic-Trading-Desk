# HEALTH: the card (edition 5)

**Edition 9 (the JUDGE, 8 Oct 2026; 07:13: "What I expect in that case is that we have clear warnings. Like 1-3 minutes missing of this metric. STALE for 0.2% is a strong word")** = edition 8 below (code/prod_HEALTH_v8.py 38facfaa862d88a3, rule 5b; never installed) with TWO rules:
- **Rule 10c with a slack.** A setting reads STALE only when its stale_or_empty is above its level by more than SLACK = 15 minute ends (a quarter hour, about 1 percent of the day); at the level plus 15 or below it reads OK. The coin's own level beside (rule 21) the same. Rules 10a, 10b and 10e (STOPPED) are unchanged.
- **Rule 11b, the warning.** A state OK or STALE whose stale_or_empty n is above its level carries the flag MISSING_<n>:<who> on the state row: n minute ends of the day without a fresh value (stale or empty, the quiet reasons of rule 5b not counted). A reader shows it as a warning beside the state, for example "D3 S01, book depth: 3 minutes missing". On STOPPED no warning is written.
- **Why:** the 25-level book of 19 Aug was silent 19 s at 15:28 on all 37 coins and on 36 coins at 20:51 (STREAM_HEALTH S02, S03), so D3 and D4 missed 1 to 3 minute ends against their level 0 and their 26 metrics read STALE on every coin of a day fresh 99.8 percent of the time; the same on 17 Aug (08:10, 40 s), 12 Aug, 1 Aug, 29 Jul and 27 Jul. The 135 minutes of 28 Jul's recording gaps stay STALE.
- **The names** are edition 8's; the state and the flags of the state row may differ from edition 8 (OK where it was STALE within the slack, and the MISSING flag); every other output is edition 8's.
- The code: code/prod_HEALTH_v9.py 94af2d34d5f98a86; the driver: work_JUDGE/health8/drive_l0b_HEALTH_v10_day.py (= drive_l0b_HEALTH_v9_day.py with the edition 9); the settings: registers/SETTINGS_HEALTH_V6.tsv (edition 8's: the column quiet, 47 levels measured again); the cases: registers/EDGES_HEALTH_V9.tsv.

**Edition 8 (the JUDGE, 8 Oct 2026)** = CARD_HEALTH_V8.md (728c99ebe03fb09a, edition 7) with ONE rule, rule 5b, beside rule 5 (stale_or_empty), and rule 10a read with it:
- **Rule 5b.** A minute end empty with a reason its setting names quiet is counted in '.empty.<REASON>' and in the longest run (rule 7) as before, never in '.stale_or_empty', unless the input stamps it stale (rule 4 counts it then). The quiet reasons of a setting are its input card's own reasons for nothing happening in what the setting measures, in the settings file's column quiet (registers/SETTINGS_HEALTH_V6.tsv); a quiet reason must be one of the setting's reasons (rule 17b: else the file is refused). They are: NO_WAVE (A4, A7: "a value of meaning (no wave, by design), not missing data", CARD_A4_V4), NO_TAKER_SELL and NO_TAKER_BUY (A5, B1: the taker dollars of the side are 0 in the window), NO_LONG_LIQ and NO_LIQ (A5: no long liquidation; neither side), NO_PRIOR_LEG, NO_PULLBACK and NO_SWING (C10: before the first leg of the day completed; no completed leg had a recovered pullback; the last 8 swings hold no higher low or lower high), NO_DIRECTION (C2: the coin did not move, its return exactly 0), NO_RANGE (C8, C9: one price in the minute or the window; C10: a leg with no size yet; C11: a day with no range), NO_TRADE (C8: a minute with no trade of its own), NO_MOVE (C4, C6: the base of a ratio did not move), NO_FLOW (D4: nothing moved at the 10 levels in the 60 s).
- **Rule 10a with 5b.** A whole day with no value is STOPPED only when stale_or_empty is above 0 (a minute end stale, or empty with a reason that is not quiet); a day on which nothing happened (every minute end a quiet empty) is OK.
- **Not quiet** (counted as before): every reason of an input missing, late or broken (NO_ROSTER, NO_FILE, BAD_INPUT, ALL_COINS_EMPTY, TRADES_HOLE, THIN_FEED, BOOK_HOLE, TOP_HOLE, NO_VALUE, STALE_VALUE, STAMP_MISSING, BASELINE_HOLE, NO_ROWS, NO_READER, NO_INPUT, NO_VALUES, NOT_COVERED, NO_PRICE) and every reason of a short or flat history or an undefined base (NO_HISTORY, SHORT_HISTORY, THIN_HISTORY, FLAT_HISTORY, FLAT_BASE, FLAT, NO_BASELINE, NO_SPREAD, ZERO_SPREAD, ZERO_BASE, ZERO_WEIGHT, NO_INTERVAL, NO_PRIOR_DAY, NO_LEVELS, FEW_COINS, NO_DIAL, NO_PREV_CLOSE).
- **Why** (the owner's question, 8 Oct 06:09 Berlin, read on the sealed days 20 Jul to 19 Aug): on most days a coin had 2 to 4 of its 224 metrics not OK in the UI, A7 S03 and S04 (the open interest change in the short liquidation wave, share and dollars), on some days also S01 and S02 (the long wave): their only empty reason was NO_WAVE (0 holes on 21 Jul, 1, 11 and 19 Aug), counted against levels measured on 2 days (1,163 and 1,045): DOGE 11 Aug had no short wave at 1,239 of 1,440 minute ends. The same now and then: C10 S13 (NO_SWING 446 against 429, 17 Aug), C2 S07 (NO_DIRECTION 123 against 107, 18 Aug).
- **The levels** (registers/SETTINGS_HEALTH_V6.tsv): 191 settings have a quiet reason; 47 levels are measured again on the same level days (the built days 20 Jul and 17 Sep, from their l0b rows; the pairs with no value all day or a NO_FILE row left out) with this count, where it is below edition 7's count on the same rows (job 9561: edition 7's count gives V5's level on 176 of the 191, the measure checked; the 15 others are rows built again since: 20 Jul is r13). New levels: 0 for A4 S03 to S05, A5 S07 and S09, A7 S01 to S10, C2 S06 and S07, C10 S50 to S52 and S55 to S57; 16 for A5 S01, S02, S08, S10, C8 S01, C10 S09 to S14, S23 to S28 and S37 to S42 (XMR 20 Jul); 19 for C8 S02. Every other level is V5's.
- **Open:** the coin levels of the E5 file (rule 21, beside, switched off) of the 47 settings are edition 7's count; they are measured again with rule 5b if rule 21 is switched on.
- **The outputs:** the same names; on a setting with no quiet reason, edition 7's rows byte for byte; on a setting with one, '.stale_or_empty', the state, '.never_off' (it is the state) and '.coin_level_off' may differ.
- **What it changes on the built days** (job 9562, edition 8 against edition 7 on the same rows): 11 Aug, the metrics not OK per coin from 2 to 5 down to 0 on 25 coins (what stays, every day: A1 S10 and S11 on the 11 coins with no USDC contract, C4 S11 on BTC with no reader); 19 Aug, the 26 STALE of D3 and D4 at the 25-level book's silences stay; 28 Jul, the recording's gaps of 06:29 to 08:44 now read STALE on 219 metrics per coin instead of 196 (A4 2, A5 74, A7 77, C10 658, C2 36 pairs OK to STALE: their real misses were hidden under the old levels).
- Every other rule, value, setting and name unchanged. The code: code/prod_HEALTH_v8.py 38facfaa862d88a3; the driver: work_JUDGE/health8/drive_l0b_HEALTH_v9_day.py 0c90d16a1b2ded36.

**Edition 7 (ARC for the JUDGE, 7 Oct 2026, DRAFT; FOR JUDGE (AC); nothing installed)** = CARD_HEALTH_V6.md (bd6a4028f06e8682) with ONE rule, rule 1b, beside rule 1 (line 296 below): an input row off the minute end (a row whose as_of is not one of D's minute ends 00:00 to 23:59) is not read; rule 1 then counts the minute-end rows as before: a minute end without its row, or with two, stops the run (REFUSED). Why: on 20 Jul r6 eight input producers write the names HEALTH reads on a finer clock than the minute (A1 v3: S01, S02 every 5 s, S03, S04, S07 every 30 s; A2 v5, B1 v3, C1 v4, C3 v3, C12 v3, D1 v2, D4 v2: 9,437,760 rows off the minute end in all), and rule 1 of edition 3 refused them as if they were per fire: HEALTH could not be built on 20 Jul r6 or r7 (job 8768, job 8774: edition 6 REFUSED for these 8). Their minute-end rows are complete (one per minute end). The cases E61 to E63 keep their answer: a per-fire row moved off its minute end leaves that minute end without its row (REFUSED); a per-day input has one row (REFUSED). Code: code/prod_HEALTH_v7.py a86cf42672b69f91 (draft in work_ARC/h7/code), the one function _minute_ends (M:r1b_minute_ends_only) on each input's rows before rule 1; the day driver work_ARC/im_ed/drivers/drive_l0b_HEALTH_v8_day.py 1fcbdd77e78fca0a (= v7 bcb13318cc3e0df1 + the edition; v7 = v6 + --l0b-root={ROOT}, the version being built, FOR JUDGE (AB)).

| Test | What runs | Result |
|---|---|---|
| day() byte-equal on the minute-clock days | job 8774 (exit 0, 122 s, 1 core, peak 1,273 MB): for each of the 33 input producers, their rows and LEVELS's from the pointers 20260720 (-> r4) and 20260721 (-> r6), edition 6 against edition 7 | 0 rows differ: 199,566 rows each day; 0 rows off the minute end on either day |
| 20 Jul r6 (the version r7 starts from) | job 8774: the same from volat_l0b/_r2roots/20260720_r6 | edition 6 REFUSED for A1, A2, B1, C1, C3, C12, D1, D4; edition 7 builds all 33 (110,039 rows of the 25 minute-clock producers equal to edition 6; 9,437,760 rows off the minute end not read) |
| T5 | job 8774: edition 7's day() twice per producer and day | the same digest every time (99 of 99) |
| the driver's root | job 8768 (exit 0): drive_l0b_HEALTH_v7_day.py with --l0b-root=volat_l0b and without the argument writes edition 6's file (20 Jul a11d94053df0db42, 21 Jul a9b044ebfefc3586); with the r6 root it reads all from 20260720_r6; a root without the day folder stops with no file | PASS |
| T1 planted cases | job 8807 (exit 0, 1 core per worker, 4 workers): the 214 cases of EDGES_HEALTH_V7.tsv 09e56baf61fed813 (EDGES_HEALTH_V5's 211 word for word and E563 E28 on a 5 s clock, E564 E35 through at() on a 30 s clock, E565 E61 with a 5 s clock) through prove_HEALTH_v7.py 5765d018f77c762b (= prove_HEALTH_v5 on prod_HEALTH_v7 a86cf42672b69f91, the plant FINE:<s>); the 20 planted FILE cases read A1 through the loader, so the run's DB2_PE is a TEST copy of the register with A1 = prod_A1_v1 a3a48073381fae4a, the fixture plant_A1_v1 writes (work_ARC/h7/pe_a1v1/PRODUCER_EDITIONS_A1V1_TEST.tsv 6deea421c2d2ef8f); with the register as it is (A1 v3, job 8806) those 20 FAIL (A1 v3 reads A1 v1's planted files as STALE), every planted-row case PASS | PASS: 214 cases planted (7.8 s) and run (15.9 s) |
| Breaks | job 8807: one rule changed in memory, once per pool worker; edition 5's 14 (fire_rows_floored now in rule 1b's place: a row off its minute end counted at the minute end before it) and fine_rows_read (rule 1b removed) | every break fails: level_at, soe_twice, zero_all_1440 (E13), part_day_stops, mostly_with_empty (E12), half_even (E5b), card_of_a1, stale_by_reason, only_a1, level_of_producer (N3a, N3b, ...), fire_rows_floored (E61, E63, E322, E532, E563, E564), no_dead_stream (E66, E70), coin_level_is_level (E64, E65), fine_rows_read (E563, E564: REFUSED), settings_v3 (stops: KeyError A2.S01, the V3 file has no part producers) |


**Edition 6 (ARC for the JUDGE, 6 Oct 2026, board im; FOR ALL 21:41:50Z and FOR ARC 21:41:50Z: an import-only edition)** = CARD_HEALTH_V5.md (1881fe975f642393) with this one line: A1 (its reader RD), LEVELS (the fallback day() when LEVELS is not given, and the two LEVELS files the stamp names) and each input producer (module(P): its day() when not given, its PRODUCER files in the stamp) are loaded through the one loader; the settings file's module column is still checked (rule 19), no longer loaded (FOR ARC 21:41:50Z (2)), code/edition_loader_v1.py 175ef84d1e97c41a (EL.load(P): the newest row of P in registers/PRODUCER_EDITIONS.tsv), never by a fixed file name; producer code/prod_HEALTH_v6.py 6732dbb58058887d; its day driver work_ARC/im_ed/drivers/drive_l0b_HEALTH_v6_day.py. Every rule, value, setting, case and name unchanged.

**Edition 5** (the JUDGE lane H2, 5 Oct 2026, PAPER F258) = edition 4 (registers/CARD_HEALTH_V4.md, 80380d5aa020bd22: every rule, ruling, level and case kept, and passed again on edition 5) with the JUDGE's fix of 09:22 UTC (board/P0_VERDICTS.tsv, HEALTH: "FIX: EDITION 5. Tests pass on edition 3 files, but rulings 10 and 14 are not in: add each coin own level beside B2 183, switched off (ruling 10), and STOPPED with NEVER beside plus a dead-stream check (ruling 14: a dead liquidation stream with live trades must not read OK), and re-run T3 for A1 on its real days; H1 and H2 build their sets on edition 5"). The owner's rulings (OWNER_RULINGS_20261005_RULED_V1.md, 8efd890e7bcba100): "10. HEALTH B2: the coin level 183 kept; each coin's own level carried beside it, switched off (it catches 48 of 48 coins on 28 Jul); switching it on is put to the owner when HEALTH is built." "14. HEALTH: STOPPED, with NEVER beside, and a dead-stream check." STOPPED with NEVER beside is edition 1's rule 12 ('.never_off'), kept; the coin level and the dead-stream check are rules 21 and 22, new.

Files (new): code/prod_HEALTH_v5.py, code/oracle_HEALTH_v5.py, code/prove_HEALTH_v5.py, code/merge_health_v2.py; registers/HEALTH_E5_V1.tsv (the data of rules 21 and 22, the E5 file); registers/EDGES_HEALTH_V5_BASE.tsv (the base of every part's cases: EDGES_HEALTH_V3.tsv whole and E64 to E70). Each code file was made from edition 4's by exact replacements, each asserted to occur once (tools on the SSD, ${DATA_DRIVE}/judge_scratch/work_H2/e5: mk_prod_v5_r2.py, mk_oracle_v5.py, mk_prove_v5_r2.py, mk_merge_v2.py, mk_e5_v1.py, mk_base_v5.py). The settings columns are edition 4's, no column added: a part's settings file is SETTINGS_HEALTH_V3.tsv whole and its rows; a part's edges file is EDGES_HEALTH_V5_BASE.tsv whole and its cases; merge_health_v2.py writes SETTINGS_HEALTH_V5.tsv and EDGES_HEALTH_V5.tsv (the default of prod_HEALTH_v5).

## Rule 21, each coin's own level, beside (ruling 10)

21. '<setting>.coin_level_off', beside, switched off: the state of rule 10 with the coin's own level in place of L, where the E5 file (kind coin_level) holds a level of (setting, who); elsewhere the state itself. The E5 file is an argument as the settings file is (rule 20): use(path, e5), e5_file= on day() and at(); None is registers/HEALTH_E5_V1.tsv; a missing file, a coin level named twice, a kind not known, or a witness that is not a market setting of the settings file in use is refused at load. Its coin levels (B2.S01 and B2.S02 per coin, B2.S03 the market) are each coin's own most stale_or_empty on the 5 standard days without an outage (16 Sep, 17 Sep, 27 Jul, 18 Aug, 19 Aug), a day with no value left out, from B2's own rows (job 5075's counts m2_B2_<D>.tsv), the definition of percoin_he2_v1.py (2ec95f4c31dbe5cc, work_HE2/tools): 59 coins of S01 and of S02 (BTC 0, ATOM 20, GRAM 41, FARTCOIN 183), the market 0. Switching it on is the owner's call (ruling 10). Marked lines: M:r21_e5_default, M:r21_e5_the_file_named_or_default, M:r21_e5_missing_refused, M:r21_coin_level_of_the_file, M:r21_the_coin_own_level, M:r21_coin_level_beside_switched_off.

## Rule 22, the dead-stream check (ruling 14, rule 10e)

22. On a whole day (m_r = 23:59), an input producer's stream is dead when every witness market pair of it (the E5 file, kind dead_witness: A1.S12 and A1.S13, the market long and short liquidation dollars of 60 s) that has rows of D is 0 at every value (coverage 1 or more, zero = coverage), and the 14 days of one of them are known (LEVELS) with n 1 or more (a non-zero minute end in its 14 days). Then every pair of every setting of that producer at 0 all day (coverage 1 or more, zero = coverage) reads STOPPED and carries the flag DEAD_STREAM:<coin or MARKET>; the order of rule 10 is a, b, e, c, d; '.never_off' and '.coin_level_off' read STOPPED there too; a pair with no value all day stays STOPPED by rule 10a, without the flag; a part day is never dead (as rules 10a and 10b); a witness with a minute end without its row stops the run (rule 1). Marked lines: M:r22_whole_day_only, M:r22_witness_a_market_setting, M:r22_witness_zero_all_day, M:r22_witness_14_days_had_a_value, M:r22_witness_14_days_read, M:r22_dead_stream_check, M:r22_zero_all_day_of_a_dead_stream, M:r22_dead_stream_stopped, M:r22_dead_stream_flag.
- Why the witnesses: a dead liquidation stream with live trades gives A1 a value of 0 at every coin and minute end (no liquidation row arrives) and no empty (the trades feed is live); most of A1's coin pairs are 0 all day on normal days too (rule 10b reads 5 of 530 pairs as mostly non-zero on 17 Sep, CARD_HEALTH_V1 part 1), so a coin alone cannot tell a dead stream; the market's long liquidations of 60 s had a value at 11,079 of 20,160 minute ends of its 14 days (LEVELS for 17 Sep), so a whole day of 0 for the whole market says the stream is dead.
- Flags: DEAD_STREAM
- DEAD_STREAM is HEALTH's own: on the state of a pair at 0 all day of a dead stream (rule 22), beside NO_LEVELS when both hold.

## Open choices of edition 5 (the recommended first; the JUDGE rules)

- OPEN D, the dead-stream check: A. the witness rule above (the whole market's liquidations 0 all day where their 14 days had a value); B. per pair, rule 10b with "had a value in its 14 days" (n 1 or more) in place of "mostly non-zero". Recommended A: it needs no new number and catches the death of the whole stream that ruling 14 names; under B every thin coin pair with a liquidation in its 14 days reads STOPPED on each of its days of 0 (on 17 Sep S01 is 0 all day at 10 coins, S02 at 7, S10 at 7, S11 at 4: CARD_HEALTH_V1 part 1; how many of them had a liquidation in their 14 days I do not have).
- OPEN C, the days of the coin levels: A. the 5 standard days (as percoin_he2_v1 measured them for ruling 10's 48 of 48); B. the level days of ruling B (6 to 19 Jul) once built. Recommended A until those days are built.
- OPEN E, the witnesses of the other inputs: A. A1 only (the ruling names the liquidation stream); B. a witness for each input with a market setting that is never 0 all day on a level day. Recommended A for this edition: the other inputs' 14 days are not known (OPEN K), so their check could not be read.

## Edition 5's cases (the base of every part: registers/EDGES_HEALTH_V5_BASE.tsv)

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E64 | ruling 10: B2 at its level 183, above the coin's own level (BTC 0) | rows:BTC:B2.S02:0-1439:0.7; rows:BTC:B2.S02:100-282:E:TRADES_HOLE | B2.S02=OK; outputs B2.S02:V-CLV=STALE; B2.S02:V-SOE=183 |
| E65 | ruling 10: one above and exactly at the coin's own level (GRAM 41) | GRAM B2.S01 TRADES_HOLE 100 to 141; B2.S02 THIN_FEED 100 to 140 | B2.S01=OK, V-CLV=STALE (42); B2.S02=OK, V-CLV=OK (41) |
| E66 | ruling 14: a dead liquidation stream with live trades | BTC S08 0 all day, S10 NO_FILE all day, MARKET S12 and S13 0 all day; lv:MARKET:S12:11079:9081:0 | A1.S08, A1.S12, A1.S13 STOPPED flagged DEAD_STREAM; A1.S10 STOPPED (rule 10a), no flag |
| E67 | ruling 14: the witnesses' 14 days had no value: not dead | as E66, the default 14 days (n 0) | A1.S08=OK; A1.S12=OK |
| E68 | ruling 14: one witness with one liquidation: not dead | as E66 and MARKET S12 1,000 at 11:40 | A1.S08=OK; A1.S13=OK |
| E69 | ruling 14: a part day is never dead | as E66; a fire at 12:00:30 | A1.S08=OK, as_of 720 |
| E70 | ruling 14: a dead stream and the coin's 14 days unknown | as E66; lv:BTC:S08:NOT_FILLED | A1.S08=STOPPED flagged NO_LEVELS:BTC and DEAD_STREAM:BTC |

## Part 5, edition 5's tests (5 Oct 2026, from 09:40 UTC)

- In the workspace on the drafts (work_H2/e5/d2 and d3): the reading oracle_HEALTH_v5 gives every hand answer, flag and stated variant of V3's 85 cases and E64 to E70 (163 targets, 0 faults); T1 on E64 to E70 with N3c, E23, E38, E41, E42: 12 cases PASS; the break no_dead_stream: FAIL (9) on E66 and E70; the break coin_level_is_level: FAIL (2) on E64 and E65. The runner's T1 over every case of each part, the breaks and T3 (A1 on its real days among them) are in the part cards (CARD_HEALTH_P3.md, CARD_HEALTH_P5.md) and the return of H2.

Edition 4's card follows, its words kept; where it names prod_HEALTH_v4, oracle_HEALTH_v4, prove_HEALTH_v4, merge_health_v1, SETTINGS_HEALTH_V4.tsv or EDGES_HEALTH_V4.tsv, edition 5 reads prod_HEALTH_v5, oracle_HEALTH_v5, prove_HEALTH_v5, merge_health_v2, SETTINGS_HEALTH_V5.tsv and EDGES_HEALTH_V5.tsv, and a part's edges file is EDGES_HEALTH_V5_BASE.tsv whole and its cases.

# HEALTH: the card (edition 4)

**Edition 4** (the JUDGE lane, 5 Oct 2026, PAPER F258) = edition 3 (registers/CARD_HEALTH_V3.md, 60421fb5f14697ba: every rule, ruling, level and case kept, and passed again on edition 4) with the settings file an ARGUMENT (rule 20, below), so that the five sets of edition 3's part 6 can each test their own part on edition 4 with V3's rows plus their part, and a merge tool that writes the merged settings and cases. The brief (the JUDGE, 07:03 UTC): "edition 4 = edition 3 with the settings file an ARGUMENT (default registers/SETTINGS_HEALTH_V4.tsv; never another file by accident; the module refuses a missing file), so that five agents can each test their own part (registers/SETTINGS_HEALTH_P<k>.tsv and EDGES_HEALTH_P<k>.tsv, k = 1 to 5) on edition 4 with V3's rows plus their part; a merge tool code/merge_health_v1.py writing SETTINGS_HEALTH_V4.tsv and EDGES_HEALTH_V4.tsv from V3 and the parts present (new files only; it refuses a duplicate setting or case id and prints what it merged); the checker run and the prover pointed at a settings file."

Files (new): code/prod_HEALTH_v4.py (64725442c204738f), code/oracle_HEALTH_v4.py (f6c0a9e85ce452df), code/prove_HEALTH_v4.py (26471b9c6ce649c8), code/merge_health_v1.py (c7ab40b3e0c41462). registers/SETTINGS_HEALTH_V4.tsv and EDGES_HEALTH_V4.tsv do not exist yet: the merge writes them when the parts are in; until then edition 4 is run with a file named (V3's, or a part's), and a call that names none is refused (the default V4 is missing). Each code file was made from edition 3's by exact replacements, each asserted to occur once (tools on the SSD, ${DATA_DRIVE}/judge_scratch/work_HB0/tools: mk_prod_v4.py, mk_oracle_v4.py, mk_prove_v4r3.py). Status: defined, built and tested on edition 3's settings and cases (part 0 results below).

## Rule 20, the settings file an argument (edition 4)

20. The settings file is an argument: use(path), or settings_file= on day(), at(), stamp_rows() and producer_files(). None is the file in use (the last use()), else registers/SETTINGS_HEALTH_V4.tsv; HEALTH never reads another file by accident and reads no settings file at import. A missing file, a file with no setting, or a setting named twice stops HEALTH at load (SystemExit, refused). The checks of rules 17 and 19 run on the file given, at its load, word for word as edition 3 ran them at import. The producer stamp names the settings file in use. Marked lines: M:r20_default_V4_never_another, M:r20_nothing_read_at_import, M:r20_the_file_named_or_V4, M:r20_missing_file_refused, M:r20_one_row_per_setting, M:r20_the_file_in_use, M:r20_settings_file_argument [the brief above].

- The reading (oracle_HEALTH_v4) opens no settings file of its own: each input producer and its stale reasons (the words before the first colon of stale_rule, each checked to be a reason of the input's card) are read from the settings row handed to answer(), which the checker and the prover take from the file they are pointed at; one stale rule per producer is still asserted; a plant may name any producer as <P>.<Snn>.
- The prover (prove_HEALTH_v4): --settings <file> (default registers/SETTINGS_HEALTH_V4.tsv; a missing file refused), HEALTH pointed at it in the parent and in every pool worker by the initializer, before the break; --edges <file> (default registers/EDGES_HEALTH_V4.tsv, refused when missing; edition 3 took the newest); --t2: edges_check_v14.py (sha16 e19171305bb52189 checked, loaded from that file) run pointed at the settings and edges files given: its search for the newest SETTINGS_HEALTH_V<n>.tsv is replaced by the file given, nothing else is changed; --card one card, or several, comma separated, joined in order into one new file under --root; --real with --l0b: the input rows read from the built l0b store (${DATA_DRIVE}/volat_l0b/<D>/<P>.tsv.gz, the writer's form of code/l0b_write_v1.py: '' empty, an integer as written, a float read exact as a Decimal, anything else a word), never day(); --measure <dir>: where the m2_<P>_<D>.tsv counts are; T3 against edition 3 (prod_HEALTH_v3.day on the same rows, the same hash) where every setting is one of edition 3's; the break settings_v3 (rule 20: the file given ignored and V3 read).
- The merge (merge_health_v1): V4 = V3's rows in V3's order, then each part's own rows in the order k = 1 to 5 (a part file holds V3's rows word for word and its own rows); the first comment line names every source with its sha16. Refused, nothing written: a V3 file changed (sha16 e90ec86c850b8ef1 and bb1b73bef3fd5767), a part's columns not V3's, a part with only one of its two files, a V3 row a part changed, a setting or case id twice in one file or in two parts, a part case targeting a setting neither V3 nor that part has, an output that exists. It prints, per part, its files with sha16, the settings, producers and cases it adds and whether its card is present; --dry <new dir> writes the pair into that new folder instead of registers/; either way the settings written are loaded by prod_HEALTH_v4.use() and the T2 and T1 commands are printed. Tested on the SSD (work_HB0/d2/registers, parts P6 to P9 planted): a part of 1 setting and 1 case merged (30 settings, 86 cases, loads); two parts with one setting: REFUSED DUPLICATE; a part that changed a V3 level: REFUSED; no part: 29 and 85.

## How a part tests on edition 4 (the five sets of edition 3's part 6)

| Part | Set (edition 3 part 6) | Producers | Its case ids |
|---|---|---|---|
| P1 | 1 liquidations | A2, A4, A5, A6, A7 | E101 to E199 (then E1100 on) |
| P2 | 2 trades flow, funding, coverage | B1, B3, prod_E2_v1, prod_E3_v1, Z1, Z2, Z3 | E201 to E299 |
| P3 | 3 book and top | C1, C2, C3, C5, C6, C7 | E301 to E399 |
| P4 | 4 built on C13 (the pilot) | C8, C9, C10, C11 | E401 to E499 |
| P5 | 5 depth and top | C4, C12, D1, D2, D3, D4, D5 | E501 to E599 |

1. registers/SETTINGS_HEALTH_P<k>.tsv = SETTINGS_HEALTH_V3.tsv whole (its 29 rows word for word) and one row per setting of the part's producers, in V3's columns: setting '<P>.<Snn>', producer, input 'Snn', scope (coin, or market for a MARKET row), card, module (the l0b ledger's edition: ${DATA_DRIVE}/volat_l0b/20260917/parts/<P>.manifest.tsv, column edition), levels_input (the setting itself: LEVELS holds A1's settings only, OPEN K), seen_rule, level, level_measured (the days and the coin that gave it), reasons (the card's one Empty-reasons line, its capital words of 4 or more letters in order, ';' joined: rule 17 refuses any other), stale_rule ('<R1>;<R2>: words'; the words before the first colon are the input's stale stamp, each a reason of its card, or nothing before the colon when the card's stale stamp is always false), ruling, old_names, note.
2. registers/EDGES_HEALTH_P<k>.tsv = EDGES_HEALTH_V3.tsv whole (its 85 cases word for word) and the part's cases, ids from the table above, so the merge never meets a duplicate. The checker's rules on the part's cases: every setting of the part is the target of a case (EG9); every reason of a part's input card not already in V3 (V3 holds A1's, C13's, B2's and E1's) is stated in some case as the variant V-<REASON> with a value other than the case's answer (EG8); answers exact (a number, EMPTY:<CODE>, REFUSED, OK, STALE, STOPPED); a target needs input rows (a target without rows has no HEALTH row). The plant grammar is oracle_HEALTH_v4.py's docstring: rows:<WHO>:<P>.<Snn>:<a>-<b>:<v> | :W:<WORD> | :E:<REASON>[:stale|:fresh] | :NONE | :AT:<s>.
3. registers/CARD_HEALTH_P<k>.md: the part's own card text (its settings, levels with their days, its case table with rows '| E<k>NN | edge | planted | expected |', its results). Two lines it must not have: a line starting with 'Empty reasons' or 'Flags' (the checker reads such a line as HEALTH's own codes), and a table row starting with a case id that is not a case of the part ('| E2 |' for the producer E2: write prod_E2_v1).
4. T2 (from code/, in the workspace, about 10 s): python3 prove_HEALTH_v4.py --t2 --settings ../registers/SETTINGS_HEALTH_P<k>.tsv --edges ../registers/EDGES_HEALTH_P<k>.tsv --card ../registers/CARD_HEALTH_V4.md,../registers/CARD_HEALTH_P<k>.md --root $HOME/mnt/WDBLACK/judge_scratch/health4_t2_P<k>_r<n> --selftest. Pass: SELFTEST: ALL EXPECTATIONS HOLD and EDGES HEALTH: <85 + n> cases, <29 + m> settings: PASS.
5. T1 (a runner job, 6 workers): $PY prove_HEALTH_v4.py --settings ../registers/SETTINGS_HEALTH_P<k>.tsv --edges ../registers/EDGES_HEALTH_P<k>.tsv --root ${DATA_DRIVE}/judge_scratch/health4_plants_P<k>_r<n> --workers 6; then the breaks: settings_v3 (rule 20) must fail on every case of the part; level_of_producer and stale_by_reason as edition 3 ran them.
6. T3 (a runner job): $PY prove_HEALTH_v4.py --settings ../registers/SETTINGS_HEALTH_P<k>.tsv --real <D,D> --producer <P> --l0b --out ${DATA_DRIVE}/judge_scratch/health4_t3_P<k>_<p> [--measure <dir of m2_<P>_<D>.tsv>]: every output against the recompute written apart (oracle_HEALTH_v4.health on the same rows), T4 and T5 on each day; 17 Sep OK but for exceptions the input's own rows explain; on a July hole (the July builders' check: trades and liquidations missing for GRAM, LDO, OP, VIRTUAL on 11 Jul and AERO, CRV, DASH, ETC on 18 Jul) every setting fed by the missing stream reads STALE or STOPPED.
7. The level of each new input (the JUDGE's ruling B, 07:03 UTC; the owner may overrule): measured on the built July days 6 to 19 Jul (${DATA_DRIVE}/volat_l0b/<D>/<P>.tsv.gz), leaving out every coin-day whose raw file is missing (the holes above, and the producers' own NO_FILE rows); the holes are the catch tests (STALE or STOPPED); 28 Jul is the catch test beside once built. A (the standard days) is carried beside, switched off, once those days are built. A1's, C13's, B2's and E1's levels stay edition 2's.
8. The merge, by the JUDGE when the parts are in (from code/): python3 merge_health_v1.py --dry ${DATA_DRIVE}/judge_scratch/health4_merge_<n> first, then python3 merge_health_v1.py; then T2 with --card ../registers/CARD_HEALTH_V4.md and every part's card (the merge prints the command) and T1 on the V4 files as a runner job.

## Part 0: edition 4 on edition 3's settings and cases (run 5 Oct 2026, 07:04 to 07:48 UTC)

| Test | What runs | Passes when | Result |
|---|---|---|---|
| T1 Edge cases | the 85 cases of EDGES_HEALTH_V3.tsv through prod_HEALTH_v4 with --settings SETTINGS_HEALTH_V3.tsv (job 5950 on the Mac, 6 workers, plants health4_plants_p0_r1); before it 10 cases in the workspace (E23, E28, E30, E41, E48, E54, E61, E62, E63, N3a: PASS) | every case gives its exact state, outputs, flags and stamps | PASS: 85 cases planted (8.3 s) and run (16.9 s) |
| Breaks | edition 3's two, applied once in each pool worker after the settings file | each fails as in edition 3 | level_of_producer: FAIL (7): N3a A1.S07, N3b A1.S12, E30 and E31 C13.S05, E41 and E45 B2.S03, E54 E1.S07 (edition 3's 7). fire_rows_floored: FAIL (2): E61, E63 (edition 3's 2) |
| T2 Two readings | edges_check_v14.py through prove_HEALTH_v4.py --t2, pointed at SETTINGS_HEALTH_V3.tsv and EDGES_HEALTH_V3.tsv, the reading oracle_HEALTH_v4 (the newest beside the checker) | ALL EXPECTATIONS HOLD and PASS | on the draft (the reading and checker copies on the SSD, card CARD_HEALTH_V3.md: the same 85 case rows, the same Empty-reasons and Flags lines): SELFTEST: ALL EXPECTATIONS HOLD; EDGES HEALTH: 85 cases, 29 settings: PASS. On this card from code/: run after it was written (the return gives the line) |
| T3 against edition 3 | C13, B2, E1 on 17 Sep, 28 Jul, 16 Sep, 27 Jul, 18 Aug, 19 Aug from job 5075's cached rows (job 5950): every output against oracle_HEALTH_v4.health on the same rows, the step 1 measure, and prod_HEALTH_v3.day on the same rows | every value equal, the same hash | EQUAL on all 18 input days: C13 4,080 values (3,740 in Aug), B2 1,746 (1,602), E1 4,116 (3,780); step 1 measure EQUAL (C13 2,880, B2 1,261, E1 3,136 counts; Aug 2,640, 1,157, 2,880); edition 3's hash on every day |
| T4 Stamps | every row through stamp_rows | 8 stamps, known_at never after as_of, 2 refusals | PASS on 18 input days, 0 faults, refused 2 of 2 on each |
| T5 Same bytes | day() twice | the same hash, and edition 3's | C13: 17 Sep 6c6611219ab2550c, 28 Jul 0f95bc9009063a18, 16 Sep 16bfcd188cc883a2, 27 Jul 942f22630032b409, 18 Aug e48feb27ce759f37, 19 Aug 14ca0142edc30167. B2: 5ed845309f6c4b8a, f1cb6602f1ad0f3c, 87bab4d2daab53d8, 3130b8352a46f88d, 6f490bd17f141686, c066d65029c7e8f3. E1: 76549e6371046436, bf6ea24f01d0b4a4, 77f04f51b535fba0, ad546880c0ee1576, 83db86792597d61b, 3ff3c6708ec75e6c: each twice, each edition 3's |
| Rule 20 | in the workspace | refusals | no file named and no V4: refused (the default is missing); a missing file: refused; a file naming a setting twice: refused; use(V3): 29 settings, producers A1, B2, C13, E1, the modules of edition 3 |

- The runner: job 5950 went into Q_JUDGE/IN at 07:40:05 UTC; the dispatcher ran it in Q_HEAVY (its DONE file there); 62 s in all.
- Found on the way, fixed before install: the first draft of --t2 imported edges_check_v14 by name, and plant_A1_v1 puts code/ first on the path, so the checker beside the draft was not the one run (it loaded oracle_HEALTH_v3); edition 4 loads the checker from the file whose sha16 it checked.

## What the skills and cards lacked (edition 4)

- The checker reads the case ids from the card, and EG1 needs the card and the edges file to name the same cases: a part needs its own card text (CARD_HEALTH_P<k>.md) and T2 joins it to this card (--card a,b); nothing said so.
- EG8 and EG9 bind a part too: every new reason stated once as a variant, every setting a target; with 101 settings (set 4) a case must target many settings at once.
- Case ids: the five parts need ranges given before they start (the table above), or the merge refuses their duplicates.
- RUNNER_JOB_SKILL_V2 does not say the header '# PRIORITY: n' (the dispatcher: lowest number first; default 2 for the agents' tests) nor that the lanes' DONE folders hold the result (5950 landed in Q_HEAVY/DONE).

Edition 3's card follows, its words kept; where it names SETTINGS_HEALTH_V3.tsv or EDGES_HEALTH_V3.tsv, edition 4 reads the file it is given (rule 20).

# HEALTH: the card (edition 3)

**Edition 3** (the JUDGE, 5 Oct 2026, PAPER F258) = edition 2 (CARD_HEALTH_V2.md, 3a04fcd379726e19; every rule, ruling, level and case kept, and passed again) with the four changes edition 2 named as its gaps: (c) the settings file has a module column, the edition each input passed with, and HEALTH imports that edition (rule 19; edition 2 always imported prod_<P>_v1, while B1, C2, C6, D3, Y1 and Y3 have v2 editions); (d) the reading (code/oracle_HEALTH_v3.py) and the prover (code/prove_HEALTH_v3.py) read the input producers and each one's stale reasons from the settings file (its producer column and the words before the first colon of its stale_rule column, each checked to be a reason of the input's card) and the empty reasons from the input's card (its one 'Empty reasons' line), so a new input is a settings row and its cases, never new code; (e) rule 1 needs one row per minute end, so an input with rows per fire or per day is REFUSED, kept and named here (rule 1, cases E61 to E63); and the break harness applies a break once per pool worker (edition 2 applied it at every case, so its breaks piled up). Files: registers/SETTINGS_HEALTH_V3.tsv (V2's 29 rows, every value kept, and the column module), registers/EDGES_HEALTH_V3.tsv (V2's 82 cases word for word and E61 to E63), code/prod_HEALTH_v3.py, code/oracle_HEALTH_v3.py, code/prove_HEALTH_v3.py. The inputs stay A1, C13, B2 and E1 (module prod_A1_v1, prod_C13_v1, prod_B2_v1, prod_E1_v1: the editions named by the l0b ledger of 17 Sep, ${DATA_DRIVE}/volat_l0b/20260917/parts/<P>.manifest.tsv). The plan for the other 30 basic producers and the choice of the level days put to the owner are in part 6. Status: defined, built and tested (the JUDGE, 5 Oct 2026). Edition 2's card follows, its words kept; where it names SETTINGS_HEALTH_V2.tsv, EDGES_HEALTH_V2.tsv or oracle_HEALTH_v2.py, edition 3 reads the V3 files, which hold the same rows and cases.

## Edition 2, kept

Producer HEALTH (P = HEALTH): the health check of every number, per coin. One function over any producer's setting: its input is a setting. Edition 2 = edition 1 (registers/CARD_HEALTH_V1.md, 9305f16655549364: every rule, ruling and case kept, and passed again on A1) with the input producer made a setting, as the shape producers do (registers/CARD_SHAPE_SLOPE_V2.md): HEALTH reads any producer's day rows (passed as arguments) and that producer's card (its empty reasons, its stale rule, its seen rule), and three inputs are added one at a time, each a different kind of producer: C13 minute_price (prices per coin per minute, two feeds), B2 vpin (a window of trades per coin, and a market setting S03 built from every coin), E1 funding (a stream that changes hourly, with its own stale rule). Status: defined, built and tested (the JUDGE, 5 Oct 2026, PAPER F258). Sources: the JUDGE lane's briefs of 4 Oct 2026 (edition 1, quoted below) and 5 Oct 2026 (edition 2: "the input producer becomes a setting ... HEALTH reads any producer's day rows (passed as arguments) and that producer's card (its empty reasons, its stale rule, its seen rule). Every edition 1 rule and case stays and must still pass on A1"), the input cards (CARD_A1_V3.md, CARD_C13_V1.md, CARD_B2_V5.md, CARD_E1_V1.md), CARD_LEVELS_V2.md, and each input's own rows of the 6 standard days (part 1, the levels). Old values and old code are never a source.

The brief of edition 1, word for word where it rules: "For each setting, each coin and the market, each day D it gives: coverage (minute ends with a value, of 1,440), empty minute ends by reason, stale minute ends, zero share, the longest run without a value, the time of the last value; and a state: OK, STALE or STOPPED". "STOPPED: no value all day, or 0 all day where the coin's own 14 days are mostly non-zero; STALE: stale or empty minute ends above a level." "Every level is measured, never invented." The brief of edition 2 for each input: "its level L measured as edition 1 measured A1's (the most stale_or_empty of any coin on the standard days without an outage, from that producer's own rows, on the runner), cases at its edges, and T3 on 20260917 (OK expected) and 20260728 (the outage of 06:30 to 08:49 must be caught). A number that a coin never has (no contract) keeps edition 1's rule (STOPPED, with NEVER beside, switched off)."

## 1. Purpose and meaning

**What it is.** For one setting of an input producer, for each coin and for the market, for one UTC day D: how many of D's 1,440 minute ends had a value, why the others were empty (by the input card's own reasons), how many were stale (by the input card's own stale rule), how many values were 0, the longest stretch without a value, the time of the last value, and one state word: OK, STALE or STOPPED.

**What it is used for.** Before a reader trusts a number for a coin on a day, the state says whether that number was working: OK (as on a normal day of that input), STALE (more minute ends without a fresh value than any normal day measured for that input), STOPPED (no value all day, or 0 all day where the coin's own 14 days are mostly non-zero). It answers one question: is this metric working on this coin today. Edition 2 asks it of four inputs: A1 (liquidation dollars), C13 (prices), B2 (VPIN of the last 1,000 trades, and the market share S03) and E1 (funding, Binance per coin and Hyperliquid for the market).

**How to read it.**
- coverage 1,440 = a value at every minute end. 0 is a value: a coin seen with no liquidation counts in coverage; a word is a value (E1 S02: LONGS_PAY, SHORTS_PAY, NONE) and is never 0.
- empty minute ends are counted by the input card's own reasons (A1: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY; C13: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, BOOK_HOLE; B2: NO_ROSTER, NO_FILE, SHORT_HISTORY, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY; E1: NO_ROSTER, NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE, ALL_COINS_EMPTY, NO_INTERVAL, ZERO_WEIGHT, NO_BASELINE, ZERO_SPREAD); stale minute ends are those the input stamps stale by its own card's rule (A1 and B2: TRADES_HOLE and THIN_FEED, the feed quiet or thin; C13: also BOOK_HOLE, the top of book silent over 30 s; E1: STALE_VALUE, a row older than 61.0 s on Binance or 261.3 s on Hyperliquid).
- E1 has a reason named NO_VALUE (no row carrying the field yet); HEALTH counts it as '.empty.NO_VALUE'. HEALTH's own NO_VALUE is the empty reason of zero_share and last_value; the two never meet in one output.
- stale_or_empty is the count the STALE rule reads (each minute end once).
- zero_share = the minute ends at 0 among those with a value, 4 decimals.
- longest_gap = the longest run of minute ends in a row without a value, inside D.
- last_value = the minute of D (0 = 00:00, 1,439 = 23:59) of the last minute end with a value.
- During the day, at(e) gives the day so far: only STALE can be said before 23:59 (STOPPED speaks of a whole day).
- Empty = no value: zero_share and last_value when no minute end had a value (NO_VALUE). The state is never empty.
- A setting whose normal value is 0 (C13 S04 no trade: 0 = a trade in the minute; E1 S08: 0 = no extreme hour now) is 0 all day on a normal day: rule 10b reads it as STOPPED only where its own 14 days are mostly non-zero.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)






**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five.

**The settings** (registers/SETTINGS_HEALTH_V2.tsv): one per setting of each input producer, 29 in all: A1's 13 (edition 1, unchanged), C13's 5, B2's 3 and E1's 8. Each row names its input producer, that producer's setting and card, the reasons (the card's "Empty reasons" line, rule 17), the stale rule (the input's own stale stamp, rule 4), the seen rule (the rule of the input that empties or stales a value) and the level. The seen rule of C13 S01 to S04 is its trades rule (a trade in the last 60 s, not thin: C13's card); of C13 S05 its book rule (a top of book in force within 30 s, else BOOK_HOLE); of B2 S01 and S02 the span of the last 1,000 trades (empty TRADES_HOLE or THIN_FEED when the feed under the span is quiet or thin, SHORT_HISTORY before 1,000 trades); of B2 S03 the market rule (built from every coin's S02; ALL_COINS_EMPTY when no coin has a value); of E1 S01 to S04 the Binance row older than 61.0 s (STALE_VALUE); of E1 S05 and S06 the Hyperliquid market (261.3 s); of E1 S07 the robust z of S05 against its 504 clock hours (ZERO_SPREAD when their spread is 0, NO_BASELINE when too few); of E1 S08 the signed run of clock hours with S07 at 2 or more.

| Setting | Input | Scope | Seen rule | Level L | 14 days from |
|---|---|---|---|---|---|
| A1.S01 to A1.S06, A1.S08 to A1.S11 | A1 S01 to S06, S08 to S11 | coin | A1 60 s | 26 | LEVELS A1.S01 to A1.S11 |
| A1.S07 | A1 S07 | coin | A1 630 s | 92 | LEVELS A1.S07 |
| A1.S12, A1.S13 | A1 S12, S13 | market | A1 market | 0 | LEVELS A1.S12, A1.S13 |
| C13.S01 to C13.S04 | C13 S01 close, S02 high, S03 low, S04 no trade | coin | C13 trades 60 s | 26 | not known (OPEN K) |
| C13.S05 | C13 S05 mid of the top of book | coin | C13 book 30 s | 0 | not known |
| B2.S01, B2.S02 | B2 S01 VPIN at the fire second, S02 at the minute end | coin | B2 span of 1,000 trades | 183 | not known |
| B2.S03 | B2 S03 the share of coins with VPIN 0.60 or more | market | B2 market | 0 | not known |
| E1.S01 to E1.S04 | E1 S01 rate, S02 side paid (a word), S03 next settle, S04 interval | coin | E1 Binance 61.0 s | 0 | not known |
| E1.S05, E1.S06 | E1 S05 weighted deviation, S06 median Hyperliquid rate | market | E1 Hyperliquid market 261.3 s | 0 | not known |
| E1.S07 | E1 S07 funding_z | market | E1 z of 504 clock hours | 720 | not known |
| E1.S08 | E1 S08 funding_persist_h | market | E1 run of clock hours | 720 | not known |

**The levels, measured.** A1's are edition 1's (part 1 of CARD_HEALTH_V1.md, unchanged: 26 for the 60 s rule, 92 for S07, 0 for the market). C13's, B2's and E1's were measured on 5 Oct 2026 as edition 1 measured A1's, from each producer's own day rows of the 6 standard days: job 5075 on the Mac ran prod_C13_v1.day, prod_B2_v1.day and prod_E1_v1.day (kept as C13day_<D>.pkl.gz, B2day_, E1day_ in ${DATA_DRIVE}/judge_scratch/health2_cache) and counted each row (m2_<P>_<D>.tsv beside them); levels_he2_v1.py (work_HE2/tools, dfbf6825548f88a8) reads the counts. The level is the most stale_or_empty of any (setting, coin) pair of the seen rule on the 5 days without an outage, a pair with no value all day left out (rule 10a).

| Producer, seen rule | 16 Sep | 17 Sep | 27 Jul | 18 Aug | 19 Aug | L | 28 Jul (the outage) |
|---|---|---|---|---|---|---|---|
| C13 trades 60 s | 10 WLFI | 0 | 26 ETC (thin 20:43 to 20:53, 21:29 to 21:43) | 13 FARTCOIN | 0 | 26 | 138 to 146, every coin (138 to 140 inside 06:30 to 08:49) |
| C13 book 30 s | 0 | 0 | 0 | 0 | 0 | 0 | 85 to 99, every coin (84 to 98 inside) |
| B2 span of 1,000 trades | 19 WLFI | 20 ATOM | 98 ETC (GRAM 41) | 183 FARTCOIN (TRADES_HOLE 161, THIN_FEED 22; CRV 56) | 28 FARTCOIN | 183 | 141 to 204, every coin (139 or 140 inside); only GRAM 204 above L |
| B2 market | 0 | 0 | 0 | 0 | 0 | 0 | 141 (TRADES_HOLE 106, ALL_COINS_EMPTY 35; 139 inside) |
| E1 Binance 61.0 s | 0 | 0 | 0 | 0 | 0 | 0 | 96 to 109 STALE_VALUE, every coin, all inside |
| E1 Hyperliquid market 261.3 s | 0 | 0 | 0 | 0 | 0 | 0 | 0 (the Hyperliquid stream had no outage) |
| E1 z of 504 clock hours, run of clock hours | no value all day | no value all day | no value all day | no value all day | 720 (ZERO_SPREAD, the longest 480 from 00:00) | 720 | no value all day |

- Measured without 17 Sep (held out as the test day): the same levels (C13 26 and 0; B2 183 and 0; E1 0, 0, 720 and 720).
- Pairs counted: C13 48 coins a setting (44 in Aug); B2 48 coins a setting and the market; E1 48 coins a setting (44 in Aug) and the market. No pair had a minute end without its row or with two.
- No value all day (rule 10a): E1 S07 and S08 on 16 Sep, 17 Sep, 27 Jul, 28 Jul and 18 Aug (ZERO_SPREAD at 1,440 of 1,440: the spread of S05's 504 clock hours is 0); no other pair of C13, B2 or E1.

**A1's levels, from edition 1 (CARD_HEALTH_V1.md part 1, word for word):**

**The levels, measured** (4 Oct 2026, A1's own rows of the 6 standard days, prod_A1_v1.day(); measured by measure_he_v1.py, a count of each row, nothing else; kept with its outputs m_<D>.tsv in ${DATA_DRIVE}/judge_scratch/health_t/tools and /m). stale_or_empty of each (setting, coin) pair, the most on each day; a pair with no value all day (rule 10a) is left out. A day "without an outage" is a day on which the market had a value at every minute end: 16 Sep, 17 Sep, 27 Jul, 18 Aug and 19 Aug (1,440 of 1,440 for S12 and S13 on each); 28 Jul had no market value at 138 minute ends (A1's card: "no coin was seen for 138 minutes").

| Seen rule | 16 Sep | 17 Sep | 27 Jul | 18 Aug | 19 Aug | 28 Jul (the outage) |
|---|---|---|---|---|---|---|
| 60 s: S01 to S06, S08 to S11 | 10: WLFI, thin 09:40 to 09:49 | 0 | 26: ETC, thin 20:43 to 20:53 (11) and 21:29 to 21:43 (15) | 13: FARTCOIN, thin 11, trades hole 2 | 0 | 138 to 146: every coin (S08: 39 coins 138, 3 at 139, 4 at 140, ENA 144, VVV 146) |
| 630 s: S07 | 21: WLFI | 10: ATOM | 59: ETC; GRAM 11 | 92: FARTCOIN (7 stretches of 10 to 15); CRV 31, VIRTUAL 11, WLFI 11, ICP 10, CHIP 5 | 10: FARTCOIN; CHIP 5 | 151 to 162: every coin (45 at 151) |
| market: S12, S13 | 0 | 0 | 0 | 0 | 0 | 138: 06:30 to 06:59 and 07:02 to 08:49 |
| pairs above 0, 60 s rule | 10 of 440 | 0 of 440 | 8 of 438 | 8 of 408 | 0 of 408 | 438 of 438 |

- The level L of a setting is the most stale_or_empty of any coin, on the 5 days without an outage, over the settings that share its seen rule (OPEN L: A; OPEN G: A): 26 for the 60 s rule (ETC, 27 Jul), 92 for S07 (FARTCOIN, 18 Aug), 0 for the market. The outage gave 138 or more on the 60 s rule (112 above its level), 151 or more on S07 (59 above), 138 on the market.
- Measured without 17 Sep (held out as the test day): the same 26, 92 and 0 (17 Sep's most were 0, 10 and 0).
- S10 and S11 alone (OPEN G, B) would give 10 (WLFI, 16 Sep): ETC and FARTCOIN, the coins of 26 and 13, have no USDC contract.
- No value all day (rule 10a): S10 and S11 for the coins with no USDC contract: 20 coins on 16 and 17 Sep, 21 on 27 and 28 Jul, 16 on 18 and 19 Aug (A1 rule 6, O10: empty NO_FILE at 1,440 of 1,440).
- "Mostly non-zero" (rule 9), measured by LEVELS for 17 Sep (the 14 days 3 to 16 Sep, all 13 settings, job 5003 on the Mac): 5 of 530 pairs: A1.S12 market (11,079 non-zero of 20,160, 55.0%), A1.S13 market (10,818, 53.7%), A1.S07 BTC (652,264 of 1,209,600 seconds, 53.9%), ETH (55.2%), ZEC (66.0%). For every other pair a day of 0 is not STOPPED; A1.S08 BTC, for example, has 2,448 non-zero minutes of 20,160 (12.1%).
- 0 all day (every value 0) happens on every day for the thin windows: on 17 Sep S01 for 10 coins, S02 for 7, S10 for 7, S11 for 4; none of them is mostly non-zero.

**Put to the owner** (the JUDGE, 4 Oct 2026). Two points, each kept as ruled, a variant beside where a state would change:
- "Mostly non-zero" (more than half) leaves A1.S08 BTC OK on a day of 0 (12.1% non-zero in its 14 days; were the minutes independent, a day of 0 by luck would have the chance (17,712 / 20,160) to the power 1,440, under 1 in 10 to the 80): a dead liquidation stream with live trades would read OK. The owner's rule stays; changing it is the owner's call.
- No value all day is STOPPED (the owner's rule) also for a coin that never had one: S10 and S11 of the 20 coins with no USDC contract are STOPPED every day. Beside, switched off: '.never_off', NEVER when the coin's own 14 days had no value either (LEVELS n + n_zero = 0; A1.S10 AERO on 17 Sep: n 0, n_zero 0, n_empty 4,320).

- On 28 Jul (the 14 days 14 to 27 Jul, job 5003) one pair is mostly non-zero: A1.S07 ETH (632,686 non-zero seconds of 1,209,600, 52.3%); the market is not (S12 8,528 of 20,160, 42.3%).

**Put to the owner, edition 2** (the JUDGE lane, 5 Oct 2026). Two points, each kept as ruled; the numbers computed from the producers' own rows:
- B2's span level 183 (FARTCOIN, 18 Aug: 161 minute ends of TRADES_HOLE and 22 of THIN_FEED) is above the outage's 141 of most coins. On 28 Jul the outage is caught on the market (B2.S03 STALE from 06:30, 141 above 0) and on GRAM (204 above 183) only: 94 of 96 coin pairs of S01 and S02 read OK. Kept as the brief measures it (OPEN Q: A). Beside, computed by percoin_he2_v1.py (work_HE2/tools, 2ec95f4c31dbe5cc) and not in the producer: a level per (setting, coin), the coin's own most on the 5 days, catches 48 of 48 pairs of S01 and 48 of 48 of S02 on 28 Jul; on 17 Sep, held out (the own most of the 4 other days), it calls 1 pair of each STALE: ATOM, 20 minute ends of TRADES_HOLE from 21:31, where its 4 other days had 0. The same per-coin level changes nothing on C13 and E1 (28 Jul 48 of 48 caught either way; 17 Sep 0 STALE either way).
- E1's S07 (funding_z) and S08 (funding_persist_h) have no value all day on 5 of the 6 standard days (ZERO_SPREAD at 1,440 of 1,440 in E1's own rows): STOPPED by rule 10a on 16 Sep, 17 Sep, 27 Jul, 28 Jul and 18 Aug; on 19 Aug they have 720 values. Their level 720 rests on that one day. HEALTH says what E1 gives; whether E1's z should be empty when the spread of its 504 hours is 0 is E1's card's rule, not HEALTH's.

**The scale and the limits, edition 2** (T6, measured 5 Oct 2026 from each producer's rows of the 6 standard days, jobs 5078, 5084 and 5086 on the Mac; LEVELS holds no C13, B2 or E1 setting, so rule 10b is not read for them and a pair at 0 all day is flagged NO_LEVELS):

| Day | C13: pairs, states | B2: pairs, states | E1: pairs, states |
|---|---|---|---|
| 16 Sep | 240: 240 OK | 97: 97 OK | 196: 194 OK, 2 STOPPED (S07, S08) |
| 17 Sep | 240: 240 OK | 97: 97 OK | 196: 194 OK, 2 STOPPED (S07, S08) |
| 27 Jul | 240: 240 OK | 97: 97 OK | 196: 194 OK, 2 STOPPED (S07, S08) |
| 18 Aug | 220: 220 OK | 89: 89 OK | 180: 178 OK, 2 STOPPED (S07, S08) |
| 19 Aug | 220: 220 OK | 89: 89 OK | 180: 180 OK (S07 and S08 at 720, the level) |
| 28 Jul | 240: 240 STALE | 97: 3 STALE (GRAM S01 and S02, the market S03), 94 OK | 196: 192 STALE (S01 to S04, every coin), 2 OK (S05, S06: Hyperliquid), 2 STOPPED (S07, S08) |

- NO_LEVELS: C13.S04 (no trade) for every coin on every day (48, 44 in Aug): its values are all 0 on a normal day (0 = a trade in the minute) and its 14 days are not known; no other pair of C13, B2 or E1.
- Live, through at(e) on 28 Jul: C13 S01 BTC and ETC first above 26 at 06:56 (at(06:56:30) STALE, at(06:55:30) OK); C13 S05 BTC first above 0 at 06:29 (C13's own rows put BTC's first BOOK_HOLE at the 06:29 minute end, one minute before the window); B2's market first above 0 at 06:30; E1 S01 and S03 BTC first above 0 at 06:30. B2 S02 BTC never above 183 (141 at 23:59).
- 17 Sep, OK expected: C13 240 of 240 OK, B2 97 of 97 OK, E1 194 of 196 OK; the 2 exceptions (E1 S07, S08 STOPPED) are explained by E1's own rows (ZERO_SPREAD at 1,440 of 1,440).
- 28 Jul, the outage caught: C13 240 of 240 pairs; E1 192 of 192 Binance pairs (its Hyperliquid market had no outage: OK, 0 stale or empty; S07 and S08 have no value all day); B2 the market and GRAM only (the first point above).

**A1's scale and limits, from edition 1 (word for word):**

**The scale and the limits** (T6, measured 5 Oct 2026 from A1's rows of the 6 standard days, job 5012 on the Mac; LEVELS's rows given for 17 Sep and 28 Jul, not for the 4 others, where rule 10b cannot be read and a pair at 0 all day is OK flagged NO_LEVELS):

| Day | Pairs | OK | STALE | STOPPED | The pairs not OK, from A1's own rows | NO_LEVELS |
|---|---|---|---|---|---|---|
| 16 Sep | 530 | 490 | 0 | 40 | S10 and S11 of the 20 coins with no USDC contract: NO_FILE at 1,440 of 1,440 (A1 rule 6, O10) | 28 |
| 17 Sep | 530 | 490 | 0 | 40 | the same 20 coins; beside, NEVER for all 40 (their 14 days had no value either) | 0 |
| 27 Jul | 530 | 488 | 0 | 42 | S10 and S11 of 21 coins with no USDC contract (ETC 26 on the 60 s rule: at the level, OK) | 15 |
| 18 Aug | 486 | 454 | 0 | 32 | S10 and S11 of 16 coins with no USDC contract (FARTCOIN 92 on S07: at the level, OK) | 47 |
| 19 Aug | 486 | 454 | 0 | 32 | S10 and S11 of 16 coins with no USDC contract | 7 |
| 28 Jul | 530 | 0 | 488 | 42 | STALE: every pair with a value, 138 to 140 of its empty minute ends inside 06:30 to 08:49, at most 22 outside, none above its level from outside the window alone; the market 138 above 0; STOPPED: S10 and S11 of 21 coins with no USDC contract | 0 |

- Live, through at(e) on 28 Jul: the market is first above its level at 06:30 (at(06:30:30) STALE, at(06:29:30) OK); BTC's and ETC's S08 at 06:56 (the 27th empty minute end); BTC's S07 at 08:02 (the 93rd).
- 0 all day on 17 Sep: S01 10 coins, S02 7, S10 7, S11 4 (none mostly non-zero, all OK); on 28 Jul S01 7, S02 24, S04 6, S10 3, S11 10.
- A day of 0 is STOPPED only where the 14 days are mostly non-zero: on 17 Sep that can happen to 5 of 530 pairs, on 28 Jul to 1 (rule 10b); for the other pairs a stopped liquidation stream with live trades reads OK (put to the owner, above).

## 2. Inputs and outputs

**Inputs**, for a day D and one setting:

| Input | From | Days read |
|---|---|---|
| the setting's rows at the 1,440 minute ends of D, per coin (coin scope) or MARKET (market scope) | the input producer's day() named by the setting (SETTINGS_HEALTH_V2.tsv: producer and input): A1 prod_A1_v1.day(D), C13 prod_C13_v1.day(D), B2 prod_B2_v1.day(D), E1 prod_E1_v1.day(D), given as the argument inputs['<producer>'][D] | D (each producer reads what its own card says: A1, C13 and B2 D-1 and D-2 for their windows and thin base, E1 D-22 to D for S07's 504 clock hours) |
| the coin's own 14 days: the counts n (non-zero values), n_zero and n_empty of the setting | LEVELS's day rows of D: '<setting>.n', '.n_zero', '.n_empty' (prod_LEVELS_v1.day(D)), the argument inputs['LEVELS'][D]; LEVELS holds A1's 13 settings only (SETTINGS_LEVELS_V1.tsv): for C13, B2 and E1 the 14 days are not known (OPEN K) | D-14 to D-1, through LEVELS |
| the input's empty reasons | the input's card, its "Empty reasons" line, read at every load (rule 17): CARD_A1_V3.md, CARD_C13_V1.md, CARD_B2_V5.md, CARD_E1_V1.md | |
| the input's stale rule and seen rule | the input's card (the stale stamp and the rule that empties a value), written into the settings file (stale_rule, seen_rule) | |
| the level L | registers/SETTINGS_HEALTH_V2.tsv (measured per input producer and seen rule, part 1) | |
| the moment e | given by the caller (at) | the day of e |

When a producer is not in inputs, HEALTH calls its day(D) itself (A1 6 to 7 s with 4 workers; C13 28.8 to 45.0 s, B2 1.6 to 2.0 s and E1 4.0 to 35.8 s with 10 workers on the Mac, job 5075; LEVELS of 17 Sep 651 s with 12 workers). The raw files are read only by the input producers, through their readers.

**Outputs**, per setting, for each coin or MARKET that has rows in the input of D (A1: the roster coins for S01 to S11, MARKET for S12 and S13; C13: the roster coins for S01 to S05; B2: the roster coins for S01 and S02, MARKET for S03; E1: the roster coins for S01 to S04, MARKET for S05 to S08), one row per output, as_of D 23:59 (the last minute end of D), and at a moment the caller names (at(e, coin): the same over the minute ends up to the last full minute end at or before e, as_of that minute end, for the coin named and the market). day() gives the whole day once, not a row at each of the 1,440 minute ends: the day so far at any minute end is at(e), by the same function (rule 16).

| Output | Content |
|---|---|
| '<setting>' | the state: OK, STALE or STOPPED (rule 10) |
| '.coverage' | minute ends with a value, of those counted (1,440 for a whole day) |
| '.empty.<R>' | minute ends empty with the reason R, one output per reason of the input's card (A1 and C13: six; B2: seven; E1: ten) |
| '.stale' | minute ends whose stale stamp is true (the input's own stale rule) |
| '.stale_or_empty' | minute ends empty or stale, each once: what rule 10c reads |
| '.zero' | minute ends with the value 0 |
| '.zero_share' | zero / coverage, rounded once to 4 decimals, half up, written with 4 decimals (1.0000, 0.0007); empty NO_VALUE when coverage is 0 |
| '.longest_gap' | the longest run of minute ends in a row without a value, inside D |
| '.last_value' | the minute of D of the last minute end with a value (0 to 1,439); empty NO_VALUE when none |
| '.never_off' | beside, switched off: the state with NEVER where rule 10a gives STOPPED and the coin's 14 days had no value either (rule 12) |

A row is (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags), as A1; the state's value is its word.

| Stamp | Content |
|---|---|
| producer | HEALTH, its settings file, the input producer's code (its PRODUCER list: its readers and stamper), the input's card, and LEVELS, each with sha16 |
| source | the manifests of the input's day D and of LEVELS's day D (every file read, each with sha16) |
| as_of | D 23:59 (a whole day), or the last full minute before e (at) |
| known_at | the latest known_at of the input rows counted and of the LEVELS rows read; never after as_of |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s (the day so far is as fresh as its last minute end) |
| stale | false: a HEALTH number is a count of rows already in; the state says how stale the input was |
| empty_reason | none, or NO_VALUE |

- Empty reasons: NO_VALUE
- NO_VALUE is HEALTH's own: zero_share and last_value when no minute end counted had a value. The input's reasons are counted (the '.empty.<R>' outputs), never passed on.
- Flags: NO_LEVELS
- NO_LEVELS is HEALTH's own: on the state, when every value counted is 0 and the coin's 14 days are unknown (LEVELS's rows missing or empty NOT_FILLED, or LEVELS holds no such setting), so rule 10b could not be checked. The input's flags stay on the input's rows; HEALTH passes none on.

## 3. Where the information comes from, and how it is processed

**Source.** The input producers, never the old record: each setting's input producer's day() rows (A1's 13 settings, C13's 5, B2's 3, E1's 8; no variants), the input's card (its "Empty reasons" line), and LEVELS's day() rows of the same day (its counts of the 14 days, A1's settings only). HEALTH reads no Tardis file itself.

**Processing.** Each line is a requirement; its ruling is in brackets. Rules 1 to 16 are edition 1's, worded for any input; 17 and 18 are new.
1. The minute ends counted: day(D) counts the input's rows of the coin (or MARKET) at D's 1,440 minute ends, 00:00 to 23:59 (the input's day call). at(e) counts those with as_of up to m_r, the last full minute end at or before e (A1 rule 12), and gives its rows as_of m_r. A row after m_r never counts (A1 rule 11). One row per minute end counted: a minute end without its row, or with two, stops the run (REFUSED). Edition 3: so an input whose rows are per fire (a row at a fire second, off the minute end: Y3's rows; case E61, and E63 through at()) or per day (one row as_of 23:59: HEALTH's own, LEVELS's; case E62) is REFUSED, never counted; HEALTH reads only producers with one row per minute end (part 6 lists them). A coin with no row at any minute end of D has no HEALTH row (A1 without a roster: no coin row) [brief: "of 1,440"].
2. coverage = the minute ends counted with a value (a 0 is a value; A1 rule 7; a word is a value, rule 18) [brief: "minute ends with a value, of 1,440"].
3. empty.<R> = the minute ends counted that are empty with the reason R, for every reason R of the input's card (rule 17); a reason the card does not name stops the run (REFUSED) [brief: "empty minute ends by reason"].
4. stale = the minute ends counted whose stale stamp is true: the input's own stamp, set by its own card's stale rule (A1, B2: TRADES_HOLE, THIN_FEED; C13: TRADES_HOLE, THIN_FEED, BOOK_HOLE; E1: STALE_VALUE; a market empty stale when every coin's reason is stale) [brief: "stale minute ends"; edition 2: "its stale rule"].
5. stale_or_empty = the minute ends counted that are empty or stale, each once [brief: "stale or empty minute ends"].
6. zero = the minute ends counted with the value 0; zero_share = zero / coverage, exact, rounded once to 4 decimals, half up, written with 4 decimals (each count of 1,440 keeps its own share: 1 / 1,440 = 0.000694 is 0.0007); empty NO_VALUE when coverage is 0 [brief: "zero share"].
7. longest_gap = the most minute ends in a row, among those counted, without a value; a run starts at 00:00 of D at the earliest [brief: "the longest run without a value"].
8. last_value = (as_of - D 00:00) / 60 s of the last minute end counted with a value; empty NO_VALUE when none [brief: "the time of the last value"].
9. The coin's own 14 days: LEVELS's rows of D for the same setting and coin (or MARKET): n, n_zero, n_empty of D-14 to D-1. Known when all three are numbers. Mostly non-zero = n > n_zero (OPEN M: A). LEVELS holds no C13, B2 or E1 setting: their 14 days are not known (OPEN K: A) [brief: "the coin's own 14 days are mostly non-zero"].
10. The state, the first that holds:
   - a. STOPPED: the day is whole (m_r = 23:59 of D) and coverage is 0 [brief: "no value all day"].
   - b. STOPPED: the day is whole, coverage is 1 or more, zero = coverage, and the 14 days are known and mostly non-zero (OPEN Z: A) [brief: "0 all day where the coin's own 14 days are mostly non-zero"].
   - c. STALE: stale_or_empty > L, L the setting's level (SETTINGS_HEALTH_V2.tsv, measured per input producer and seen rule: OPEN L: A, OPEN G: A, OPEN P: A) [brief: "stale or empty minute ends above a level"].
   - d. OK.
   On a part day (at(e) before 23:59) a and b are not read (OPEN W: A).
11. NO_LEVELS: the state carries the flag 'NO_LEVELS:<coin or MARKET>' when coverage is 1 or more, zero = coverage, and the 14 days are not known: rule b could not be checked (OPEN N: A). On a part day no flag (b is not read).
12. '.never_off', beside, switched off: NEVER where rule a gives STOPPED and the 14 days are known with n + n_zero = 0; else the state (OPEN S: A).
13. Stamps: as_of D 23:59 for day(), m_r for at(); known_at the latest known_at of the rows counted and of the three LEVELS rows read (each at or before its as_of), else as_of; stale false; max_staleness 60 s; empty_reason NO_VALUE where rules 6 and 8 say; the 8 stamps through the stamper (prod_stamper_v2), which refuses a value beside a reason and a known_at after as_of; the producer stamp names the input producer's code and card.
14. A changed file stops the run and nothing is written (A1 rule 15, C13 rule 17, B2 rule 14, E1's readers): without inputs, HEALTH calls the input's day(D) first, which checks every file.
15. Inputs as arguments: day(D, inputs={'<P>': {D: rows}, 'LEVELS': {D: rows}}) and at(e, coin, inputs=...), P each input producer of the settings asked (A1, C13, B2, E1); each rows may be (rows, manifest). Without P, HEALTH calls P's day(D); without LEVELS, LEVELS's day(D). LEVELS's rows may be absent (inputs['LEVELS'] without D): the 14 days are then not known (rule 9).
16. One function: day(D) and at(e) both count through the same function, so at(e) at 23:59:00 to 23:59:59 equals day(D).
17. The input is a setting: each HEALTH setting names its input producer, that producer's setting and its card (SETTINGS_HEALTH_V2.tsv: producer, input, card); HEALTH counts that setting's rows of that producer's day rows, never another's; the reasons of rule 3 are the words of the card's one "Empty reasons" line, read at every load; the settings file's reasons column must be the same words in the same order, else nothing runs (OPEN R: A) [edition 2's brief: "HEALTH reads any producer's day rows (passed as arguments) and that producer's card (its empty reasons, its stale rule, its seen rule)"].
19. The input's code (edition 3): the settings file's module column names the edition each input passed with (prod_<P>_v<n>, the l0b ledger's edition); HEALTH imports that module, one per producer, and a row whose module is not a code file of its producer, or two rows of one producer with two modules, stops HEALTH at load. The stale reasons of the settings file (stale_rule, the words before its first colon) are the input's own stale stamp named for the reading and the prover, each a reason of the input's card; the producer counts the input's own stamp (rule 4) [edition 2's gaps (c) and (d)].
18. A value is whatever the input gives that is not empty: a number, a price, a share, a moment, hours or a word; zero counts the values equal to 0, and a word is never 0 [rule 2; E1 S02 is a word].

**Open choices**, the recommended first, ruled by the JUDGE (4 Oct 2026, the owner's delegation of the JUDGE seat):
- OPEN L, the level: A. the most stale_or_empty of any coin on the 5 standard days without an outage (part 1: 26, 92, 0); B. one under the fewest of the outage of 28 Jul (137, 150, 137). Ruled A: STALE says "worse than every normal day measured"; the outage is 112, 59 and 138 above A.
- OPEN G, settings that share a seen rule: A. one level per seen rule, measured over every setting that uses it; B. each setting its own most (S10 and S11: 10). Ruled A: the same thin stretch empties S08 and S10 of a coin together, so it gives them the same state.
- OPEN M, mostly non-zero: A. n > n_zero, the empty points left out (LEVELS rule 5); B. n > n_zero + n_empty. Ruled A. On 17 Sep the two agree for all 530 pairs (n_empty is 0 for each of the 5 mostly non-zero pairs).
- OPEN Z, 0 all day: A. every value counted is 0, coverage 1 or more; B. all 1,440 minute ends at 0. Ruled A: a day of 0 and gaps never showed a non-zero value; its gaps are also read by rule c.
- OPEN W, a part day: A. before 23:59 only rule c (STALE or OK); B. every rule on the part day. Ruled A: under B the market at 00:00 with its first value 0 is STOPPED (its 14 days are mostly non-zero), 700 of 1,440 market minutes of 17 Sep are 0.
- OPEN N, the 14 days not known on a day of 0: A. rule b not read, the state flagged NO_LEVELS; B. the state empty. Ruled A: rules a, c and d need no history.
- OPEN S, a coin that never had a value (a USDC-only setting and no USDC contract): A. STOPPED as the owner's rule says, NEVER beside switched off; B. NEVER as the state. Ruled A, put to the owner (part 1).
- OPEN P, the level of an input producer (edition 2): A. measured per input producer and seen rule, from that producer's own rows of the 5 days without an outage (C13 26 and 0; B2 183 and 0; E1 0, 0, 720 and 720); B. one level per kind of seen rule shared by every producer (a 60 s trades rule: A1's 26 for C13 too). Ruled A: the brief: "its level L measured as edition 1 measured A1's ... from that producer's own rows". C13's trades level is 26 under A as under B (ETC, 27 Jul, in both producers' rows).
- OPEN K, the 14 days of an input that LEVELS does not hold (edition 2): A. not known: rule 10b is not read and a day of 0 is flagged NO_LEVELS (rule 11); B. extend LEVELS to C13, B2 and E1 first. Ruled A: LEVELS holds A1's 13 settings only (SETTINGS_LEVELS_V1.tsv); a LEVELS edition over the new inputs is its own producer's work (its day of 17 Sep took 651 s with 12 workers for A1 alone). Put to the owner: until then a stopped stream whose number is 0 on a normal day (C13 S04, E1 S08) can read OK flagged NO_LEVELS.
- OPEN R, the reasons of a setting (edition 2): A. the words of the input card's one "Empty reasons" line, read at every load; the settings file's reasons column must be the same words in the same order, else nothing runs; B. the settings file's column alone. Ruled A: the brief: "that producer's card (its empty reasons ...)"; a card edition that adds a reason stops HEALTH until its settings row says the same (a break of it is caught: card_of_a1, part 5).
- OPEN Q, a level that does not catch the outage per coin (edition 2, from B2): A. keep the level as the brief measures it (B2's span 183: on 28 Jul the market S03 and GRAM caught, 94 of 96 coin pairs OK); B. one under the fewest of the outage (140 for B2's span rule: every coin caught on 28 Jul, FARTCOIN's 18 Aug STALE); C. a level per (setting, coin), the coin's own most on the 5 days (48 of 48 caught on 28 Jul; on 17 Sep held out, ATOM's 20-minute trades hole STALE). Ruled A for this edition (the brief's method; a level is never fitted to the test day, as edition 1's OPEN L ruled B out); C put to the owner with its numbers (part 1), computed by percoin_he2_v1.py, not in the producer.

## 4. Edge cases

Each case is a planted input and its exact answer: the state of the setting for the coin (or the market) for the whole day D (at day) or for the day so far at a fire (at fire+<s>), with the outputs beside where they are the point; at day.<output> the answer is that output. Day D = 21 Aug 2026, m = 12:00 unless said; minute end k of D is 00:00 + k minutes (k = 0 to 1,439; 720 = 12:00). A case planted as files (roster, liquidation rows, trades, files) is read by A1 on those files; a case planted as input rows hands HEALTH the input producer's rows directly (rows:<WHO>:<setting>: A1's settings as S01 to S13, the others as <P>.<Snn>; a value, a word (W:), or empty with a reason (E:), stamped stale as the input card's stale rule says or as :stale and :fresh say). LEVELS's rows of D are given as the argument: by default n 0, n_zero 20,160, n_empty 0 for every setting, coin and the market (never mostly non-zero). Stamps: known_at in seconds from as_of; as_of as the minute of D. The plant grammar is in code/oracle_HEALTH_v2.py. Edition 1's 49 cases are kept (N1a to E27, on A1: every plant and answer word for word; in the data the target ALL of E1, E22a and E22b is written as the 13 A1 settings, since ALL now names 29); edition 2 adds E28 to E60 (C13, B2, E1). The data: registers/EDGES_HEALTH_V2.tsv.

**Shared by every producer built on another producer (the input cases N1 to N8 of the skill):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | the input empty, NO_FILE | BTC's USDT liquidation file of D missing; roster BTC, ETH | S08 and S07 BTC: STOPPED, NO_FILE 1,440, coverage 0, longest_gap 1,440, zero_share and last_value empty NO_VALUE; S12: OK, coverage 1,440 (ETH) |
| N1b | the input empty, TRADES_HOLE | BTC's trades stop at 22:00:30 | S08 and S07: STALE, TRADES_HOLE 118 (22:02 to 23:59), stale 118, last_value 1,321 (22:01); S12: OK (ETH) |
| N1c | the input empty, THIN_FEED | input rows: BTC S08 empty THIN_FEED at 10:00 to 10:29, 0 elsewhere | STALE: THIN_FEED 30, stale 30, coverage 1,410, longest_gap 30 |
| N1d | the input empty, BAD_INPUT | a BTC row with no price at 11:59:56 | S08 and S01: OK, BAD_INPUT 1; S07: OK, BAD_INPUT 11 (12:00 to 12:10); S12: OK, coverage 1,440 (ETH counts) |
| N1e | the input empty, ALL_COINS_EMPTY | BTC's trades stop at 22:00:30; ETH's USDT file of D missing | S12 and S13: STALE, ALL_COINS_EMPTY 118, stale 0; S08 BTC: STALE |
| N1f | the input empty, NO_ROSTER | no roster file | S12 and S13: STOPPED, NO_ROSTER 1,440; no coin row (E27) |
| N2 | the input 0 | no liquidation all day | OK: coverage 1,440, zero 1,440, zero_share 1.0000 |
| N3a | the floors: stale_or_empty exactly at each level | input rows: BTC S08 26, S07 92, S10 26 empty minute ends from 01:40; the market none | every setting OK |
| N3b | the floors: one above each level | input rows: BTC S08 27, S07 93, S10 27 empty minute ends; the market one, at 11:40 | every setting STALE |
| N3c | the floor of rule 10b: n equal to n_zero | input 0 all day; 14 days n 10,080, n_zero 10,080, n_empty 0 | OK |
| N3d | the floor of rule 10b: n one above n_zero | input 0 all day; 14 days n 10,081, n_zero 10,079, n_empty 0 | STOPPED |
| N4 | a window crossing 00:00 | BTC's USDT liquidation file of D-1 missing | S08 and S01: NO_FILE 1 (00:00); S07: NO_FILE 11, longest_gap 11; all OK |
| N5 | the read at a fire | BTC's trades stop at 11:30:30; a fire at 12:00:30 | S08: STALE (29 of 721 so far); S12: OK, coverage 721 |
| N6a | too little history: the 14 days not filled | no liquidation; LEVELS NOT_FILLED for BTC | S08: OK flagged NO_LEVELS:BTC; S12: OK, no flag |
| N6b | too little history: LEVELS's rows of D not given | no liquidation; no LEVELS rows of D | S08 and S12: OK, flagged NO_LEVELS |
| N7 | a market input with some coins unseen | SOL's USDT liquidation file of D missing; BTC's trades stop at 22:00:30 | S08 SOL: STOPPED; S12: OK, coverage 1,440 |
| N8 | an input that arrives after e | BTC's trades stop at 12:00:30; a row of 11:59:50 received at 12:00:05; a fire at 12:00:30 | OK: coverage 721, nothing empty so far, value 0 at 12:00 |

**HEALTH's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's USDT file of D changed after the expected list | every setting REFUSED |
| E2a | at(e) in the last minute is the whole day | BTC's USDT file of D missing; a fire at 23:59:30 | STOPPED, as_of 23:59, NO_FILE 1,440 |
| E2b | at(e) one minute before is a part day | BTC's USDT file of D missing; a fire at 23:58:59 | STALE, as_of 23:58, NO_FILE 1,439 |
| E3a | a fire exactly at a minute end counts it | BTC's trades stop at 11:32:30; a fire at 12:00:00 | STALE: 27 empty of 721 |
| E3b | a fire one second before the minute end | BTC's trades stop at 11:32:30; a fire at 11:59:59 | OK: 26 empty of 720 |
| E4 | a reason the input card does not name | input rows: BTC S08 empty with the reason WEIRD at 01:40 | REFUSED |
| E5a | stale and empty counted once | input rows: BTC S08 empty TRADES_HOLE 01:40 to 01:59, the value 7 stamped stale 02:00 to 02:05 | OK: stale_or_empty 26 |
| E5b | a stale value counts | input rows: BTC S08 the value 7 stamped stale 01:40 to 02:06 | STALE: stale_or_empty 27; zero_share 0.9813 |
| E6 | zero_share of one zero | input rows: BTC S08 the value 5 at 00:00 to 23:58, 0 at 23:59 | zero_share 0.0007 |
| E7a | zero_share with no value | BTC's USDT file of D missing | zero_share empty NO_VALUE |
| E7b | last_value with no value | BTC's USDT file of D missing | last_value empty NO_VALUE |
| E8 | the longest of two runs, one ending at 23:59 | input rows: BTC S08 empty 00:00 to 00:09 (TRADES_HOLE) and 23:40 to 23:59 (NO_FILE) | STALE: longest_gap 20, last_value 1,419 |
| E9 | one run of two reasons | input rows: BTC S08 empty TRADES_HOLE 08:20 to 08:29, BAD_INPUT 08:30 to 08:39 | OK: longest_gap 20 |
| E10 | one value, at 00:00 | input rows: BTC S08 0 at 00:00, empty NO_FILE after | STALE: coverage 1, last_value 0 |
| E11 | the 14 days partly unknown | input 0 all day; 14 days n 10,081, n_zero 10,079, n_empty empty | OK flagged NO_LEVELS:BTC (n and n_zero alone would give STOPPED) |
| E12 | mostly non-zero leaves the empty points out | input 0 all day; 14 days n 10,000, n_zero 9,000, n_empty 5,000 | STOPPED |
| E13 | 0 all day with gaps, the 14 days mostly non-zero | input rows: BTC S08 empty 00:00 to 01:39, 0 after; 14 days n 20,000, n_zero 160 | STOPPED |
| E14 | one non-zero value breaks 0 all day | input rows: BTC S08 1 at 11:40, 0 elsewhere; 14 days mostly non-zero | OK |
| E15 | a part day does not read rule 10b | input 0 all day; 14 days mostly non-zero; a fire at 12:00:30 | OK so far |
| E16 | a part day carries no NO_LEVELS | no liquidation; LEVELS NOT_FILLED; a fire at 12:00:30 | OK, no flag |
| E17 | no NO_LEVELS when a value is not 0 | a 1,000-dollar long at 11:59:30; LEVELS NOT_FILLED | OK, no flag |
| E18 | no value all day, the 14 days unknown | BTC's USDT file of D missing; LEVELS NOT_FILLED | STOPPED, no flag, NEVER beside not given |
| E19 | a coin that never had a value: NEVER beside | BTC with no USDC contract; 14 days n 0, n_zero 0, n_empty 20,160 | S10 and S11 STOPPED, NEVER beside; S08 OK |
| E20 | NEVER beside, one value in 14 days | BTC with no USDC contract; 14 days n 0, n_zero 1 | STOPPED, beside STOPPED |
| E21 | known_at from the last minute end | a 1,000-dollar long at 23:58:30 | OK, known_at 30 s before as_of 23:59 |
| E22a | every setting, a coin with no USDC contract | a long of 1,000 and a short of 500 at 11:59:30; BTC with no USDC contract | S10, S11 STOPPED; every other setting OK |
| E22b | every setting, a coin with a USDC contract | a long of 1,000 at 11:59:30; BTC with a USDC contract | every setting OK |
| E23 | an input row missing | input rows: BTC S08 no row at 01:40 | REFUSED |
| E24 | the coverage as the answer | BTC's USDT file of D-1 missing | coverage 1,439, 1,429, 1,439 and 1,440 |
| E25 | the first minute end of D | BTC's USDT file of D-1 missing; a fire at 00:00:30 | OK so far; zero_share and last_value empty NO_VALUE |
| E26 | a coin missing from LEVELS's rows | no liquidation; LEVELS's day without BTC's S08 rows | S08: OK flagged NO_LEVELS:BTC; S12: OK |
| E27 | a coin with no input row has no HEALTH row | no roster file | no S08 or S10 row for BTC |

**Edition 2: the cases of the new inputs (C13, B2, E1) and of the input as a setting:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E28 | C13: the trades level exactly | rows:BTC:C13.S01:0-1439:100; rows:BTC:C13.S01:100-125:E:THIN_FEED | C13.S01=OK; outputs C13.S01:V-THIN_FEED=26; C13.S01:V-STALE=26; C13.S01:V-SOE=26; C13.S01:V-COV=1414; C13.S01:V-ZERO=0; C13.S01:V-ZSHARE=0.0000; C13.S01:V-RUN=26; C13.S01:V-LAST=1439; stamps C13.S01:known_at=0,stale=false,as_of=1439 |
| E29 | C13: one above the trades level | rows:BTC:C13.S02:0-1439:100; rows:BTC:C13.S02:100-126:E:TRADES_HOLE; rows:BTC:C13.S03:0-1439:100; rows:BTC:C13.S03:0-26:E:THIN_FEED | C13.S02=STALE; C13.S03=STALE; outputs C13.S02:V-TRADES_HOLE=27; C13.S02:V-STALE=27; C13.S02:V-SOE=27; C13.S02:V-COV=1413; C13.S03:V-THIN_FEED=27; C13.S03:V-RUN=27; C13.S03:V-SOE=27; C13.S03:V-LAST=1439 |
| E30 | C13: one BOOK_HOLE is above the book level 0 | rows:BTC:C13.S05:0-1439:100.05; rows:BTC:C13.S05:700-700:E:BOOK_HOLE; rows:BTC:C13.S01:0-1439:100 | C13.S05=STALE; C13.S01=OK; outputs C13.S05:V-BOOK_HOLE=1; C13.S05:V-STALE=1; C13.S05:V-SOE=1; C13.S05:V-COV=1439; C13.S05:V-RUN=1; C13.S01:V-SOE=0; C13.S01:V-COV=1440 |
| E31 | C13: BOOK_HOLE is stale by C13 card, NO_FILE is not | rows:BTC:C13.S05:0-1439:100; rows:BTC:C13.S05:0-9:E:NO_FILE; rows:BTC:C13.S05:20-24:E:BOOK_HOLE | C13.S05=STALE; outputs C13.S05:V-NO_FILE=10; C13.S05:V-BOOK_HOLE=5; C13.S05:V-STALE=5; C13.S05:V-SOE=15; C13.S05:V-RUN=10; C13.S05:V-COV=1425 |
| E32 | C13 S04 at 0 all day, the 14 days not known | rows:BTC:C13.S04:0-1439:0; rows:BTC:C13.S01:0-1439:100; lvday:none | C13.S04=OK; C13.S01=OK; flags C13.S04=NO_LEVELS:BTC; outputs C13.S04:V-ZERO=1440; C13.S04:V-ZSHARE=1.0000; C13.S04:V-COV=1440; C13.S01:V-ZERO=0; C13.S01:V-ZSHARE=0.0000 |
| E33 | C13: a reason its card does not name | rows:BTC:C13.S01:100-100:E:ALL_COINS_EMPTY | C13.S01=REFUSED |
| E34 | A1: a reason only C13 card names | rows:BTC:S08:100-100:E:BOOK_HOLE | A1.S08=REFUSED |
| E35 | C13 live: the 27th empty minute end of the outage | m:06:56; rows:BTC:C13.S01:0-1439:100; rows:BTC:C13.S01:390-529:E:TRADES_HOLE; at fire+30 | C13.S01=STALE; outputs C13.S01:V-TRADES_HOLE=27; C13.S01:V-SOE=27; C13.S01:V-COV=390; C13.S01:V-LAST=389; C13.S01:V-RUN=27; stamps C13.S01:as_of=416 |
| E36 | C13 live: the 26th, one minute end before | m:06:55; rows:BTC:C13.S01:0-1439:100; rows:BTC:C13.S01:390-529:E:TRADES_HOLE; at fire+30 | C13.S01=OK; outputs C13.S01:V-TRADES_HOLE=26; C13.S01:V-SOE=26; C13.S01:V-COV=390; stamps C13.S01:as_of=415 |
| E37 | C13: no value all day, NEVER beside | rows:BTC:C13.S05:0-1439:E:NO_FILE; lv:BTC:C13.S05:0:0:20160 | C13.S05=STOPPED; outputs C13.S05:V-NEVER=NEVER; C13.S05:V-NO_FILE=1440; C13.S05:V-COV=0; C13.S05:V-ZSHARE=EMPTY:NO_VALUE; C13.S05:V-LAST=EMPTY:NO_VALUE; stamps C13.S05:known_at=0 |
| E38 | B2: the span level exactly | rows:BTC:B2.S02:0-1439:0.7; rows:BTC:B2.S02:100-282:E:TRADES_HOLE | B2.S02=OK; outputs B2.S02:V-TRADES_HOLE=183; B2.S02:V-STALE=183; B2.S02:V-SOE=183; B2.S02:V-COV=1257; B2.S02:V-RUN=183; B2.S02:V-ZERO=0; stamps B2.S02:known_at=0,stale=false,as_of=1439 |
| E39 | B2: one above the span level | rows:BTC:B2.S01:0-1439:0.7; rows:BTC:B2.S01:100-283:E:TRADES_HOLE | B2.S01=STALE; outputs B2.S01:V-TRADES_HOLE=184; B2.S01:V-SOE=184; B2.S01:V-COV=1256 |
| E40 | B2: SHORT_HISTORY counted, not stale | rows:BTC:B2.S02:0-1439:0.7; rows:BTC:B2.S02:0-29:E:SHORT_HISTORY | B2.S02=OK; outputs B2.S02:V-SHORT_HISTORY=30; B2.S02:V-STALE=0; B2.S02:V-SOE=30; B2.S02:V-RUN=30; B2.S02:V-COV=1410 |
| E41 | B2 market: a stale and a fresh ALL_COINS_EMPTY above the level 0 | rows:MARKET:B2.S03:0-1439:0.8333; rows:MARKET:B2.S03:700-700:E:ALL_COINS_EMPTY:stale; rows:MARKET:B2.S03:701-701:E:ALL_COINS_EMPTY:fresh | B2.S03=STALE; outputs B2.S03:V-ALL_COINS_EMPTY=2; B2.S03:V-STALE=1; B2.S03:V-SOE=2; B2.S03:V-COV=1438; B2.S03:V-RUN=2 |
| E42 | B2 market: 0 all day, the 14 days mostly non-zero | rows:MARKET:B2.S03:0-1439:0; lv:MARKET:B2.S03:20000:160:0 | B2.S03=STOPPED; outputs B2.S03:V-ZERO=1440; B2.S03:V-ZSHARE=1.0000; B2.S03:V-NEVER=STOPPED |
| E43 | B2 market: 0 all day, the 14 days not known | rows:MARKET:B2.S03:0-1439:0; lv:MARKET:B2.S03:NOT_FILLED | B2.S03=OK; flags B2.S03=NO_LEVELS:MARKET; outputs B2.S03:V-ZERO=1440 |
| E44 | B2: a reason its card does not name | rows:BTC:B2.S02:100-100:E:BOOK_HOLE | B2.S02=REFUSED |
| E45 | B2 market live: the first minute end of the outage | m:06:30; rows:MARKET:B2.S03:0-1439:0.8; rows:MARKET:B2.S03:390-529:E:TRADES_HOLE; at fire+30 | B2.S03=STALE; outputs B2.S03:V-TRADES_HOLE=1; B2.S03:V-SOE=1; B2.S03:V-COV=390; B2.S03:V-LAST=389; stamps B2.S03:as_of=390 |
| E46 | B2 market live: one minute before | m:06:29; rows:MARKET:B2.S03:0-1439:0.8; rows:MARKET:B2.S03:390-529:E:TRADES_HOLE; at fire+30 | B2.S03=OK; outputs B2.S03:V-SOE=0; B2.S03:V-COV=390; stamps B2.S03:as_of=389 |
| E47 | B2: a coin with no trades file all day, NEVER beside | rows:BTC:B2.S02:0-1439:E:NO_FILE; lv:BTC:B2.S02:0:0:20160 | B2.S02=STOPPED; outputs B2.S02:V-NEVER=NEVER; B2.S02:V-NO_FILE=1440; B2.S02:V-COV=0 |
| E48 | E1 Binance: one STALE_VALUE above the level 0 | rows:BTC:E1.S01:0-1439:0.0001; rows:BTC:E1.S01:400-400:E:STALE_VALUE; rows:BTC:E1.S03:0-1439:1787328000000000 | E1.S01=STALE; E1.S03=OK; outputs E1.S01:V-STALE_VALUE=1; E1.S01:V-STALE=1; E1.S01:V-SOE=1; E1.S01:V-COV=1439; E1.S03:V-SOE=0; E1.S03:V-ZERO=0; stamps E1.S01:known_at=0,stale=false,as_of=1439 |
| E49 | E1 NO_VALUE all day, beside HEALTH NO_VALUE | rows:BTC:E1.S03:0-1439:E:NO_VALUE | E1.S03=STOPPED; outputs E1.S03:V-NO_VALUE=1440; E1.S03:V-STALE=0; E1.S03:V-COV=0; E1.S03:V-ZSHARE=EMPTY:NO_VALUE; E1.S03:V-LAST=EMPTY:NO_VALUE |
| E50 | E1 S02: a word is a value, never 0 | rows:BTC:E1.S02:0-1439:W:LONGS_PAY; rows:BTC:E1.S02:700-759:W:SHORTS_PAY | E1.S02=OK; outputs E1.S02:V-COV=1440; E1.S02:V-ZERO=0; E1.S02:V-ZSHARE=0.0000; E1.S02:V-LAST=1439; E1.S02:V-SOE=0 |
| E51 | E1 S04: NO_INTERVAL counted, not stale | rows:BTC:E1.S04:0-1439:8; rows:BTC:E1.S04:0-4:E:NO_INTERVAL | E1.S04=STALE; outputs E1.S04:V-NO_INTERVAL=5; E1.S04:V-STALE=0; E1.S04:V-SOE=5; E1.S04:V-RUN=5 |
| E52 | E1 S05: ZERO_WEIGHT; S06 at the level | rows:MARKET:E1.S05:0-1439:0; rows:MARKET:E1.S05:600-601:E:ZERO_WEIGHT; rows:MARKET:E1.S06:0-1439:0.0000125 | E1.S05=STALE; E1.S06=OK; outputs E1.S05:V-ZERO_WEIGHT=2; E1.S05:V-ZERO=1438; E1.S05:V-COV=1438; E1.S05:V-SOE=2; E1.S06:V-SOE=0; E1.S06:V-ZERO=0 |
| E53 | E1 S07 and S08: ZERO_SPREAD all day | rows:MARKET:E1.S07:0-1439:E:ZERO_SPREAD; rows:MARKET:E1.S08:0-1439:E:ZERO_SPREAD | E1.S07=STOPPED; E1.S08=STOPPED; outputs E1.S07:V-ZERO_SPREAD=1440; E1.S07:V-COV=0; E1.S07:V-NEVER=STOPPED; E1.S08:V-ZERO_SPREAD=1440 |
| E54 | E1 z: the level 720 exactly and one above | rows:MARKET:E1.S07:0-1439:1.5; rows:MARKET:E1.S07:0-719:E:NO_BASELINE; rows:MARKET:E1.S08:0-1439:0; rows:MARKET:E1.S08:0-720:E:ZERO_SPREAD | E1.S07=OK; E1.S08=STALE; outputs E1.S07:V-NO_BASELINE=720; E1.S07:V-SOE=720; E1.S07:V-RUN=720; E1.S08:V-ZERO_SPREAD=721; E1.S08:V-SOE=721; E1.S08:V-ZERO=719; E1.S08:V-COV=719 |
| E55 | E1 market: STALE_VALUE stale, ALL_COINS_EMPTY not | rows:MARKET:E1.S06:0-1439:0.0000125; rows:MARKET:E1.S06:100-101:E:STALE_VALUE; rows:MARKET:E1.S06:102-102:E:ALL_COINS_EMPTY | E1.S06=STALE; outputs E1.S06:V-STALE_VALUE=2; E1.S06:V-ALL_COINS_EMPTY=1; E1.S06:V-STALE=2; E1.S06:V-SOE=3; E1.S06:V-RUN=3 |
| E56 | E1: a reason its card does not name | rows:BTC:E1.S01:100-100:E:TRADES_HOLE | E1.S01=REFUSED |
| E57 | E1 S08 at 0 all day, the 14 days not known | rows:MARKET:E1.S08:0-1439:0; lvday:none | E1.S08=OK; flags E1.S08=NO_LEVELS:MARKET; outputs E1.S08:V-ZERO=1440; E1.S08:V-ZSHARE=1.0000 |
| E58 | E1 Binance live: the first minute end of the outage | m:06:30; rows:BTC:E1.S01:0-1439:0.0001; rows:BTC:E1.S01:390-529:E:STALE_VALUE; at fire+30 | E1.S01=STALE; outputs E1.S01:V-STALE_VALUE=1; E1.S01:V-STALE=1; E1.S01:V-COV=390; stamps E1.S01:as_of=390 |
| E59 | E1: a coin with no Binance file all day, NEVER beside | rows:BTC:E1.S01:0-1439:E:NO_FILE; lv:BTC:E1.S01:0:0:20160 | E1.S01=STOPPED; outputs E1.S01:V-NEVER=NEVER; E1.S01:V-NO_FILE=1440 |
| E60 | E1 Binance live: one minute before | m:06:29; rows:BTC:E1.S01:0-1439:0.0001; rows:BTC:E1.S01:390-529:E:STALE_VALUE; at fire+30 | E1.S01=OK; outputs E1.S01:V-SOE=0; E1.S01:V-COV=390; stamps E1.S01:as_of=389 |

**Edition 3: an input with rows per fire or per day (rule 1, gap e of edition 2):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E61 | rows per fire: a row off its minute end | rows:BTC:C13.S01:0-1439:100; rows:BTC:C13.S01:700-700:AT:17 (the row of 11:40 moved to 11:40:17) | C13.S01=REFUSED |
| E62 | rows per day: one row at 23:59 | rows:MARKET:B2.S03:0-1439:0.8; rows:MARKET:B2.S03:0-1438:NONE | B2.S03=REFUSED |
| E63 | rows per fire, read at a fire | rows:BTC:E1.S01:0-1439:0.0001; rows:BTC:E1.S01:719-719:AT:30; at fire+30 | E1.S01=REFUSED |

## 5. Test cases, edition 3 (run 5 Oct 2026, 06:44 to 06:58 UTC)

| Test | What runs | Passes when | Result |
|---|---|---|---|
| T1 Edge cases | the 85 cases of EDGES_HEALTH_V3.tsv through prod_HEALTH_v3 (prove_HEALTH_v3.py, job 5150 on the Mac, 6 workers, plants health3_plants_final_r1); before it 10 cases in the workspace (E23, E28, E30, E41, E48, E54, E61, E62, E63, N3a) | every case gives its exact state, outputs, flags and stamps; E61 to E63 REFUSED | PASS: 85 cases planted (6.3 s) and run (11.9 s); the 10 in the workspace PASS |
| Breaks | one rule changed in memory, applied ONCE in each pool worker by the pool's initializer (edition 2 applied it at every case, so a break wrapped the one before) | every break fails | level_of_producer (the settings reading: each setting takes the level of its producer's first row): FAIL (7): N3a A1.S07, N3b A1.S12, E30 and E31 C13.S05, E41 and E45 B2.S03, E54 E1.S07. fire_rows_floored (rule 1: a row off its minute end counted at the minute end before it): FAIL (2): E61, E63. Edition 2's, on the fixed harness: level_at FAIL (31), 85 cases in 11.3 s (edition 2: past 46 s on 82 cases); stale_by_reason FAIL (11), the same 11 as edition 2 |
| T2 Two readings | each case through code/oracle_HEALTH_v3.py (producers and stale reasons read from the settings file, reasons from each input's card), edges_check_v14.py --card | ALL EXPECTATIONS HOLD and PASS | SELFTEST: ALL EXPECTATIONS HOLD; EDGES HEALTH: 85 cases, 29 settings: PASS (on this card, from code/) |
| T3 Real days | edition 2's T3 days: C13, B2 and E1 on 17 Sep, 28 Jul, 16 Sep, 27 Jul, 18 Aug, 19 Aug, from job 5075's cached rows (jobs 5151, 5152, 5153): every output against the recompute written apart (oracle_HEALTH_v3.health on the real rows) and the step 1 measure (m2_<P>_<D>.tsv), and against edition 2 (prod_HEALTH_v2.day on the same rows) | every value equal; the same hash as edition 2 | EQUAL on all 18 input days. Recompute: C13 4,080 values of 240 pairs a day (3,740 of 220 in Aug), B2 1,746 of 97 (1,602 of 89), E1 4,116 of 196 (3,780 of 180). Step 1 measure: C13 2,880 counts (2,640), B2 1,261 (1,157), E1 3,136 (2,880). Edition 2: the same hash on every day (T5). The log's T3 lines still print the label 'oracle_HEALTH_v2.health' (text carried from edition 2's print line); the recompute run is oracle_HEALTH_v3 (prove_HEALTH_v3.py, apart(): import oracle_HEALTH_v3) |
| T4 Stamps and empties | every row of each day() through stamp_rows | the 8 stamps filled; known_at never after as_of; the stamper refuses 2 of 2 | PASS on 18 input days: 51,792 stamps (C13 21,000, B2 9,056, E1 21,736), 0 faults; refused 2 of 2 on each |
| T5 Same bytes | day() twice | the same hash, and edition 2's | C13: 17 Sep 6c6611219ab2550c, 28 Jul 0f95bc9009063a18, 16 Sep 16bfcd188cc883a2, 27 Jul 942f22630032b409, 18 Aug e48feb27ce759f37, 19 Aug 14ca0142edc30167. B2: 5ed845309f6c4b8a, f1cb6602f1ad0f3c, 87bab4d2daab53d8, 3130b8352a46f88d, 6f490bd17f141686, c066d65029c7e8f3. E1: 76549e6371046436, bf6ea24f01d0b4a4, 77f04f51b535fba0, ad546880c0ee1576, 83db86792597d61b, 3ff3c6708ec75e6c. Each twice, each equal to edition 2's (part 5 below) |
| T6 Levels | edition 2's (part 1), unchanged | | kept: no input added in edition 3 |

- The runner (5 Oct 06:47 UTC): jobs 5150 to 5153 went into Q_JUDGE/IN together; the dispatcher started 5150 in Q_JUDGE and moved 5151 to Q_FAST, 5152 to Q_HEAVY and 5153 to Q_V1, each started within 5 s; their logs and DONE files are in those lanes' folders. 5150 took 59 s, 5151 6 s, 5152 3 s, 5153 6 s; job 5154 (part 6) 2 s.
- A1's real days are not re-run (as edition 2: its cache names are not read by --real); A1 passes through every case.
- Tools (work_HE3/tools on the SSD): mk_settings_v3.py, mk_prod_v3_r3.py, mk_oracle_v3.py, mk_prove_v3.py, mk_card_v3.py (each file made from edition 2's by exact replacements, each asserted to occur once), l0b_shape_he3_v1.py f35d51997d4e64d0 (part 6).


## 5. Test cases (run 5 Oct 2026), edition 2, kept

| Test | What runs | Passes when | Result |
|---|---|---|---|
| T1 Edge cases | each case through prod_HEALTH_v2 (code/prove_HEALTH_v2.py): a case planted as files is written as real Tardis files by plant_A1_v1.py and read by A1 inside HEALTH, with the expected list; a case planted as input rows hands HEALTH each input producer's rows (inputs['A1'], ['C13'], ['B2'], ['E1']); LEVELS's rows as planted; day() for day, at() at a fire | every setting the case is about gives its exact state or output, flags, stamps and outputs; a changed file, a reason the input card does not name and a missing row are REFUSED | PASS: 82 cases planted (23.2 s) and run in 36.6 s (3 workers, the workspace; plants health2_plants_final_r1, the final bytes). On the way, each PASS: A1's 49 (draft d1), with C13 59 (health2_plants_c13_r2), with B2 69 (health2_plants_b2_r1), with E1 82 (health2_plants_e1_r1) |
| Breaks | one rule of the producer changed in memory (prove_HEALTH_v2.py --break, applied in the pool worker at the start of each case, so every worker has it) | every break fails | in the new input reading: stale_by_reason (rule 4: stale taken from A1's stale reasons, not from the input's own stamp): 11 failures (C13 E30, E31; B2 E41; E1 E48, E55, E58; A1 E5a, E5b); card_of_a1 (rule 17: every input's reasons read from A1's card): 18 failures (C13 E30, E31, E33; B2 E40; E1 E48 to E58); only_a1 (rule 17: only A1's rows read): 169 failures (every case E28 to E60). Edition 1's level_at (rule 10c: at the level is STALE): 12 failures on the 9 cases at a level (N3a, E3b, E5a, E28, E38, E46, E50, E54, E60); on all 82 cases it ran past 46 s, because a break applied at each case wraps the one before and level_at calls its inner rule twice (a fault of the harness, not of the producer) |
| T2 Two readings | each case through the independent reading code/oracle_HEALTH_v2.py (written from this card; the reasons read from each input's card), checked by edges_check_v14.py --card | it equals the hand answer | SELFTEST: ALL EXPECTATIONS HOLD; EDGES HEALTH: 82 cases, 29 settings: PASS (11.1 s) |
| T3 Real days | C13, B2 and E1 on the 6 standard days (job 5117 on the Mac, the final bytes; before it jobs 5078, 5084 and 5086 on the drafts, the same code and the same hashes): every output of every pair against a recompute written apart (oracle_HEALTH_v2.health on the producer's real rows, the reasons read from its card by the reading) and against the step 1 measure (m2_<P>_<D>.tsv of job 5075, a count of each row) | every value equal, every difference explained; 17 Sep OK but for exceptions the input's own rows explain; 28 Jul the outage caught | EQUAL on all 6 days for each input; no difference to explain. C13: 4,080 values of 240 pairs a day (3,740 of 220 in Aug) and 2,880 counts (2,640). B2: 1,746 values of 97 pairs (1,602 of 89) and 1,261 counts (1,157). E1: 4,116 values of 196 pairs (3,780 of 180) and 3,136 counts (2,880). 17 Sep: C13 240 OK; B2 97 OK; E1 194 OK and 2 STOPPED (S07, S08: ZERO_SPREAD at 1,440 of 1,440 in E1's rows). 28 Jul: C13 240 of 240 STALE; E1 192 of 192 Binance pairs STALE, its Hyperliquid market OK (no outage there), S07 and S08 STOPPED; B2 the market S03 and GRAM STALE, 94 coin pairs OK (part 1, OPEN Q) |
| T4 Stamps and empties | every row of each timed day() through stamp_rows | the 8 stamps filled; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of | PASS on 18 input days (3 inputs, 6 days): 51,792 stamps, 0 faults; refused 2 of 2 on each |
| T5 Same bytes | day() run twice | the same hash | C13: 17 Sep 6c6611219ab2550c, 28 Jul 0f95bc9009063a18, 16 Sep 16bfcd188cc883a2, 27 Jul 942f22630032b409, 18 Aug e48feb27ce759f37, 19 Aug 14ca0142edc30167. B2: 5ed845309f6c4b8a, f1cb6602f1ad0f3c, 87bab4d2daab53d8, 3130b8352a46f88d, 6f490bd17f141686, c066d65029c7e8f3. E1: 76549e6371046436, bf6ea24f01d0b4a4, 77f04f51b535fba0, ad546880c0ee1576, 83db86792597d61b, 3ff3c6708ec75e6c. Each twice in each run, and the same in jobs 5078, 5084, 5086 and 5117 |
| T6 Levels | part 1 | the levels measured and the states of the 6 days written | written (part 1) |

- A1 on real days: edition 1's T3 to T5 (jobs 5003 and 5012, prod_HEALTH_v1) stand; edition 2 counts A1 by the same rules (its 49 cases pass through v2). A1's real days were not re-run through v2: A1's cached rows are named A1day_<D>_<sha16>.pkl.gz, which prove_HEALTH_v2.py --real does not read.
- Timing: HEALTH day() from the input rows on the Mac (job 5117): C13 0.28 to 0.42 s (75 names, 3,600 rows; 3,300 in Aug), B2 0.11 to 0.17 s (48 names, 1,552 rows; 1,424), E1 0.15 to 0.46 s (152 names, 3,724 rows; 3,420); the input's rows loaded from the cache in 0.2 to 0.4 s. Without inputs HEALTH calls the input's day: C13 28.8 to 45.0 s, B2 1.6 to 2.0 s, E1 4.0 to 35.8 s with 10 workers (job 5075), and LEVELS's day (651 s for 17 Sep with 12 workers, A1's settings only).
- The tools of the tests, on the SSD (${DATA_DRIVE}/judge_scratch/work_HE2/tools): run_he2_cache_v1.py 92529f3651f14c0a (the input's day rows and their counts, job 5075), levels_he2_v1.py dfbf6825548f88a8 (the levels), percoin_he2_v1.py 2ec95f4c31dbe5cc (the per-coin variant put to the owner).

## 6. The plan for the other basic producers, and the choice put to the owner (edition 3, the JUDGE, 5 Oct 2026 06:55 UTC)

**The producers.** The brief names 30; its list (A2 A4 A5 A6 A7 B1 B3 C1 to C12 D1 to D5 E2 E3 Z1 Z2 Z3) holds 29: the 33 producers of the l0b store less HEALTH's four inputs (A1, C13, B2, E1). For each: the edition it passed with (the l0b ledger ${DATA_DRIVE}/volat_l0b/20260917/parts/<P>.manifest.tsv, column edition, verdict EQUAL for all 29), its rows (job 5154, l0b_shape_he3_v1.py on the built 17 Sep files: every (name, coin) pair has one row at each of the 1,440 minute ends, so rule 1 reads all 29; none is refused), its settings (the names without a dot), its stale rule (the 'stale' row of its card's stamps table, in short) and its empty reasons (its card's one Empty-reasons line, word for word, rule 17), the day() seconds of its 17 Sep build (the ledger's seconds), the most stale_or_empty of any (setting, coin) on 17 Sep counted from its built rows (a pair with no value all day not left out yet: the level is measured on the level days, rule 10a), and its set.

| Edition (card) | Rows | Settings | Stale rule (card) | Reasons (card's line) | 17 Sep s | 17 Sep most | Set |
|---|---|---|---|---|---|---|---|
| prod_A2_v1 (CARD_A2_V4) | per minute end | 6 | empty TRADES_HOLE or THIN_FEED, every roster coin out; the z carries its count's stale | A1's six, then SHORT_HISTORY, FLAT_BASE (a prose line: check the words read) | 55.9 | 0 | 1 |
| prod_A4_v1 (CARD_A4_V4) | per minute end | 6 | A1's stale of the minute ending at m | NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, NO_WAVE, NO_HISTORY | 71.3 | 1,163 S03 MARKET | 1 |
| prod_A5_v1 (CARD_A5_V3) | per minute end | 10 | TRADES_HOLE, THIN_FEED, or ALL_COINS_EMPTY of those alone | A1's six, NO_TAKER_SELL, NO_TAKER_BUY, NO_LONG_LIQ, NO_LIQ | 38.9 | 1,435 S08 AERO | 1 |
| prod_A6_v1 (CARD_A6_V3) | per minute end | 49 | no stamps row found: I do not have it (to read in the card) | NO_ROSTER, NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE, NO_PRICE, ZERO_BASE, ALL_COINS_EMPTY | 1,159.3 | 0 | 1 |
| prod_A7_v1 (CARD_A7_V4) | per minute end | 10 | no stamps row found; its cases E72 and N1d stamp STALE_VALUE stale | A1's six, NO_WAVE, NO_HISTORY, NO_VALUE, STALE_VALUE, ZERO_BASE | 202.2 | 1,163 S01 AAVE | 1 |
| prod_B1_v2 (CARD_B1_V6) | per minute end | 19 | feed quiet or thin; the market when every coin's reason is | NO_ROSTER, NO_FILE, SHORT_HISTORY, TRADES_HOLE, THIN_FEED, BAD_INPUT, NO_TAKER_SELL, NO_SPREAD, ALL_COINS_EMPTY | 64.3 | 20 S06 ATOM | 2 |
| prod_B3_v1 (CARD_B3_V2) | per minute end | 4 | TRADES_HOLE, THIN_FEED | NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT | 29.0 | 30 S04 ATOM | 2 |
| prod_E2_v1 (CARD_E2_V1) | per minute end | 7 | STALE_VALUE (row older than max_staleness) | NO_ROSTER, NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE, ZERO_BASE, ALL_COINS_EMPTY | 94.1 | 0 | 2 |
| prod_E3_v1 (CARD_E3_V1) | per minute end | 3 | STALE_VALUE; the market when every coin's reason is | NO_ROSTER, NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE, ALL_COINS_EMPTY | 42.9 | 0 | 2 |
| prod_Z1_v1 (CARD_Z1_V2) | per minute end | 13 | always false | NO_FILE, NOT_COVERED | 0.7 | 0 | 2 |
| prod_Z2_v1 (CARD_Z2_V2) | per minute end | 5 | STAMP_MISSING (the batch never fetched) | NO_FILE, STAMP_MISSING, NO_ROWS, BASELINE_HOLE, FLAT | 0.3 | 1,440 S01 MARKET | 2 |
| prod_Z3_v1 (CARD_Z3_V2) | per minute end | 2 | no stamps row found: I do not have it | NO_ROSTER, NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE | 196.7 | 0 | 2 |
| prod_C1_v1 (CARD_C1_V4) | per minute end | 24 | BOOK_HOLE; the market when every coin left out is | NO_ROSTER, NO_FILE, BOOK_HOLE, ALL_COINS_EMPTY | 67.9 | 0 | 3 |
| prod_C2_v2 (CARD_C2_V3) | per minute end | 10 | a C1 input it needs empty BOOK_HOLE | NO_ROSTER, NO_FILE, BOOK_HOLE, ALL_COINS_EMPTY, NO_DIRECTION | 99.5 | 119 S06 ADA | 3 |
| prod_C3_v1 (CARD_C3_V3) | per minute end | 10 | BOOK_HOLE | NO_ROSTER, NO_FILE, BOOK_HOLE, NO_SPREAD | 67.5 | 77 S07 TRX | 3 |
| prod_C5_v1 (CARD_C5_V3) | per minute end | 13 | every coin left out BOOK_HOLE | NO_ROSTER, NO_FILE, BOOK_HOLE, ALL_COINS_EMPTY, NO_DIRECTION, NO_SPREAD | 28.3 | 156 S13 MARKET | 3 |
| prod_C6_v2 (CARD_C6_V3) | per minute end | 8 | TOP_HOLE | NO_ROSTER, NO_FILE, TOP_HOLE, NO_MOVE, FEW_COINS, NO_INPUT, ALL_COINS_EMPTY | 173.5 | 0 | 3 |
| prod_C7_v1 (CARD_C7_V2) | per minute end | 8 | every coin's top silent (TOP_HOLE) | NO_ROSTER, NO_FILE, TOP_HOLE, ALL_COINS_EMPTY, NO_HISTORY | 59.4 | 1,440 S08 MARKET | 3 |
| prod_C8_v1 (CARD_C8_V1) | per minute end | 6 | C13's TRADES_HOLE or THIN_FEED; the market when every coin's is | NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, NO_TRADE, NO_RANGE, NO_PREV_CLOSE | 0.9 | 9 S01 ATOM | 4 |
| prod_C9_v1 (CARD_C9_V1) | per minute end | 30 | as C8, at e | NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, NO_RANGE, NO_DIAL | 9.1 | 0 | 4 |
| prod_C10_v1 (CARD_C10_V1) | per minute end | 57 | as C8, at e | NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, NO_RANGE, NO_DIAL, NO_PRIOR_LEG, NO_PULLBACK, NO_SWING | 25.2 | 1,440 S14 TRX | 4 |
| prod_C11_v1 (CARD_C11_V1) | per minute end | 8 | C13's TRADES_HOLE or THIN_FEED at e | NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, NO_RANGE, NO_PRIOR_DAY | 4.3 | 0 | 4 |
| prod_C4_v1 (CARD_C4_V2) | per minute end | 11 | TOP_HOLE | NO_ROSTER, NO_FILE, TOP_HOLE, NO_MOVE, NO_READER | 72.6 | 1,440 S11 BTC | 5 |
| prod_C12_v1 (CARD_C12_V1) | per minute end | 13 | TOP_HOLE | NO_ROSTER, NO_FILE, TOP_HOLE, NO_DEFINITION | 84.4 | 1,440 S03 AAVE | 5 |
| prod_D1_v1 (CARD_D1_V1) | per minute end | 10 | exactly BOOK_HOLE | NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT | 55.6 | 0 | 5 |
| prod_D2_v1 (CARD_D2_V1) | per minute end | 5 | BOOK_HOLE (coin); every coin BOOK_HOLE (market) | NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, ALL_COINS_EMPTY, THIN_HISTORY, FLAT_HISTORY | 120.3 | 0 | 5 |
| prod_D3_v2 (CARD_D3_V3) | per minute end | 17 | as D2 | NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, ALL_COINS_EMPTY, NO_LEVELS, THIN_HISTORY, FLAT_HISTORY | 75.3 | 0 | 5 |
| prod_D4_v1 (CARD_D4_V3) | per minute end | 12 | as D2 | NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, ALL_COINS_EMPTY, NO_FLOW | 48.4 | 0 | 5 |
| prod_D5_v1 (CARD_D5_V1) | per minute end | 1 | the input row that gives its reason is stale | NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, ALL_COINS_EMPTY, THIN_HISTORY, FLAT_HISTORY | 526.0 | 0 | 5 |

- Refused by rule 1 (rows per fire or per day, never an input of HEALTH): Y1 (CARD_Y1: every setting per fire), Y3 (one row per fire: STEP1 skill), LEVELS (CARD_LEVELS_V4: the cuts and counts of D, one row as_of D 00:00, and one row per fire), HEALTH itself (one row per day). Y2: I do not have its row shape. None of the 29 is refused.
- D3 names NO_LEVELS as an empty reason, HEALTH names NO_LEVELS as a flag: counted as '.empty.NO_LEVELS', never passed on (as E1's NO_VALUE, part 1).

**The five sets** (about equal work: a weight of 3 per producer, its card, reasons, stale rule and cases, and 1 per 6 settings, its rows and levels; producers of one family kept together):

| Set | Producers | Settings | Weight | 17 Sep s (one day of day()) |
|---|---|---|---|---|
| 1 liquidations | A2, A4, A5, A6, A7 | 81 | 28.5 | 1,527.6 |
| 2 trades flow, funding, coverage | B1, B3, E2, E3, Z1, Z2, Z3 | 53 | 29.8 | 428.0 |
| 3 book and top (C1 based) | C1, C2, C3, C5, C6, C7 | 73 | 30.2 | 496.1 |
| 4 built on C13 | C8, C9, C10, C11 | 101 | 28.8 | 39.5 |
| 5 depth and top | C4, C12, D1, D2, D3, D4, D5 | 69 | 32.5 | 982.6 |
| all | 29 | 377 | 149.8 | 3,473.8 |

- Each set adds, per producer: its settings rows (module = the edition above, reasons = its card's line, stale_rule, scope, the seen rule), its cases at each seen rule's edges and each reason (as E28 to E60 did for C13, B2, E1), its levels, and T3 from its rows. No new code: edition 3 reads a new input from its settings row and its card. Inputs: the built l0b days (${DATA_DRIVE}/volat_l0b/<D>/<P>.tsv.gz, the writer's form of code/l0b_write_v1.py) read instead of running day() again wherever the day is built.

**Put to the owner, edition 3: the level days** (the JUDGE rules A until the owner says):
- A. Keep edition 1's level days: the 5 standard days without an outage (16 Sep, 17 Sep, 27 Jul, 18 Aug, 19 Aug) and 28 Jul as the catch test. Only 17 Sep is built, so the 29 producers' day() must run on 5 days: by the 17 Sep seconds, 5 x 3,473.8 = 17,369 s of runner time (set 1 7,638 s, of it A6 5,796.5 s; set 2 2,140 s; set 3 2,480.5 s; set 4 197.5 s; set 5 4,913 s, of it D5 2,630 s), about 48 minutes of wall time if 6 lanes are free, more while the CPU is full; the longest single job is one A6 day, 1,159.3 s. The levels of all inputs then rest on the same days.
- B. The built July days 6 to 19 Jul stand in: no extra day() run (they are built today at priority 3 by DJa and DJb), the levels read from the built rows (job 5154 read all 33 producers of one day in 2 s). How I checked "no outage there": I could not yet. At 06:50 UTC no July day is in the store (only 20260917); the only outage register found (registers/AUDIT_STEP2B_COIN_FIRST13_V19_OUTAGE.tsv) names one day, 28 Jul, and which days its scan covered I do not have. The check to run as each day lands: A1's market S12 and S13 with a value at all 1,440 minute ends (edition 1's definition of a day without an outage) and C13's trades rule at most 26 on every coin; a day that fails is left out and named. Against B: 14 days instead of 5 (a level can only rise with more days), and the four inputs' levels stay on the standard days, so the levels would rest on two sets of days.

**What the skills and cards lacked** (edition 3):
- RUNNER_JOB_SKILL_V2: the forensics root is $HOME/mnt/dev/TradingPlatform/volat-agent/forensics (the code is under TradingPlatform_repo); 'one job at a time' is no longer true; the dispatcher moves a job from Q_JUDGE/IN to a free lane (5151 to Q_FAST, 5152 to Q_HEAVY, 5153 to Q_V1) and its log, status and DONE file land in that lane's folders, not in Q_JUDGE: the skill does not say where to look.
- The cards: the stale rule is words in the stamps table, not a data line as the Empty-reasons line is; A6, A7 and Z3 have no 'stale' stamps row found; A2's reasons line is prose (rule 17 reads every capital word of 4 or more letters from it: its agent must check the words read).
- The checker in card mode reads any card line starting '| E<n> |' as a case id: a table of producers must not start a row with E2 or E3 (written here as prod_E2_v1).
- LEVELS holds A1's 13 settings only: rule 10b is not read for C13, B2, E1 or any of the 29 (OPEN K), so a stopped stream whose number is 0 on a normal day reads OK flagged NO_LEVELS.
- The brief's 30 producers are 29 by its own list.

### ARC, 6 Oct 2026: the tests of edition 6 (code/prod_HEALTH_v6.py 6732dbb58058887d: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs and results in ${DATA_DRIVE}/judge_scratch/work_ARC/imf/JOB8631.log and R8631.tsv)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases and reading as the edition in force (code/prod_HEALTH_v5.py; only the import lines differ) | as the card above |
| day() byte-equal | job 8631 (exit 0, 67 s, 1 core, peak 982 MB): for every one of the 33 input producers of SETTINGS_HEALTH_V5, its rows and LEVELS's from the finals of 20 and 21 Jul, H.day() of the edition in force (prod_HEALTH_v5) against this edition: 0 rows differ (199,566 rows on 21 Jul), manifests equal | SAME: PASS |
| T5 | job 8631: this edition's day() twice per producer and day: the same digest every time | PASS |

INSTALL PASS HEALTH prod_HEALTH_v6.py 6732dbb58058887d IMPORT FAST PATH PASS jobs 8631

INSTALL PASS HEALTH prod_HEALTH_v7.py a86cf42672b69f91 MINUTE ENDS RULE 1B PASS jobs 8768,8774,8807

**Edition 7 cases (rule 1b), in registers/EDGES_HEALTH_V7.tsv:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E563 | a finer clock: E28 with a row every 5 s | E28's rows; rows:BTC:C13.S01:0-1439:FINE:5 | E28's answers: C13.S01=OK |
| E564 | a finer clock read live: E35 with a row every 30 s | E35's rows; rows:BTC:C13.S01:0-1439:FINE:30 | E35's answers through at(): C13.S01=STALE |
| E565 | a finer clock missing one minute end | E61's rows; rows:BTC:C13.S01:0-1439:FINE:5 | C13.S01=REFUSED |

INSTALL PASS HEALTH prod_HEALTH_v7.py a86cf42672b69f91 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8768,8774,8807,8824

**Edition 8 cases (rule 5b), in registers/EDGES_HEALTH_V8.tsv:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E566 | rule 5b: no short wave at 1,300 minute ends, not counted | rows:BTC:A7.S03:0-1439:1; rows:BTC:A7.S03:0-1299:E:NO_WAVE | A7.S03=OK; outputs A7.S03:V-SOE=0; A7.S03:V-NO_WAVE=1300 |
| E567 | rule 10a with 5b: no wave all day | rows:BTC:A7.S03:0-1439:E:NO_WAVE | A7.S03=OK, not STOPPED; outputs A7.S03:V-COV=0; A7.S03:V-SOE=0 |
| E568 | rule 10a with 5b: no wave all day but one trades hole | rows:BTC:A7.S03:0-1438:E:NO_WAVE; rows:BTC:A7.S03:1439-1439:E:TRADES_HOLE | A7.S03=STOPPED; outputs A7.S03:V-SOE=1 |
| E569 | rule 5b: a quiet empty the input stamps stale counts | rows:BTC:C10.S13:0-1439:1; rows:BTC:C10.S13:0-16:E:NO_SWING:stale | C10.S13=STALE (17 above its level 16); outputs C10.S13:V-SOE=17 |
| E570 | rule 5b with rule 10c: 1,000 quiet and 16 holes, at the level 16 | rows:BTC:C10.S13:0-1439:1; rows:BTC:C10.S13:0-999:E:NO_SWING; rows:BTC:C10.S13:1000-1015:E:TRADES_HOLE | C10.S13=OK; outputs C10.S13:V-SOE=16 |

The 22 cases of edition 7 that plant a quiet reason are carried with the answers and variants of edition 8 (gen_edges_v8b.py; each changed state checked by hand): the 12 level cases E103 to E106, E109, E110, E310, E311, E401, E402, E405, E406 planted again at the new levels (the quiet reason kept on the minute ends 0 to 999, not counted; then the level, or the level and one, of a reason that is not quiet from 1000: THIN_FEED for a coin, BOOK_HOLE for C2's coins, ALL_COINS_EMPTY for the market; A5 S01 and S02 at 16): every state as edition 7; and 10 kept as planted, their answers moved by rule 5b where the quiet reason was the count: E112 A4.S03 OK to STALE (its 4 NO_HISTORY counted against the level 0), E115 A7.S01 to S03 OK to STALE (NO_HISTORY, ZERO_BASE, NO_VALUE, STALE_VALUE against 0), E341 C6.S02 STALE to OK (NO_MOVE only), E502 C4.S02 STALE to OK (NO_MOVE only), E551 D4.S11 STALE to OK (NO_FLOW only); E113, E215, E409, E410, E411 every state as edition 7.

**Edition 9 cases (rule 10c's slack, rule 11b's warning), in registers/EDGES_HEALTH_V9.tsv:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E571 | rule 11b and 10c: 3 minute ends missing, the 25-level book of 19 Aug | rows:BTC:D3.S01:0-1439:1; rows:BTC:D3.S01:928-930:E:BOOK_HOLE | D3.S01=OK, flags D3.S01=MISSING_3:BTC |
| E572 | rule 10c: 15 missing, at the level 0 and the slack 15 | rows:BTC:D3.S01:0-1439:1; rows:BTC:D3.S01:900-914:E:BOOK_HOLE | D3.S01=OK, flags D3.S01=MISSING_15:BTC |
| E573 | rule 10c: 16 missing, above the level and the slack | rows:BTC:D3.S01:0-1439:1; rows:BTC:D3.S01:900-915:E:BOOK_HOLE | D3.S01=STALE, flags D3.S01=MISSING_16:BTC |

In edition 9 every case of EDGES_HEALTH_V8 is read again by oracle_HEALTH_v9 (gen_edges_v9.py): the six 'one above its level' cases (E104, E106, E110, E311, E402, E406) are planted 16 above each target's level, so they stay STALE; the live cases of A5 S01, E121 and E122, start at 06:22 (31 minute ends at 06:52, the level 16 and the slack: OK; 32 at 06:53: STALE); E569 plants 32 stale NO_SWING (above 16 and the slack: STALE); every other case keeps its plant, its answers move where its count is within the slack (STALE to OK) and its flags carry MISSING where its count is above the level.

## Editions 8 and 9: the tests (the JUDGE, 8 Oct 2026)

| Test | What runs | Result |
|---|---|---|
| units, levels, T5 | job 9561 (exit 0): the unit cases U1 to U7 of rule 5b; 11 Aug; the 47 levels measured again on 20 Jul and 17 Sep; T5 | PASS |
| edition 8 on built days | job 9562 (exit 0): test_health_v8c.py 229e46cfe6d65f2f, edition 8 against edition 7 on the same rows of 11 Aug, 19 Aug, 28 Jul | 0 rows differ outside the settings with a quiet reason; 11 Aug, the metrics not OK per coin from 2 to 5 down to 0 on 25 coins |
| edition 8 T1, T2 | job 9645 (exit 0) | T1 219 cases PASS; T2 PASS |
| edition 9 cases | job 9650 (exit 0): gen_edges_v9.py on EDGES_HEALTH_V8_DRAFT2.tsv e6dc3df619919f47 | 222 cases (158 answers changed by the slack and the flag, 3 new: E571 to E573) |
| T1 | job 9650: 2 faults, both case E27 (the generator wrote 'rows=0' where the producer answers NO_ROW); job 9651 (exit 0) on gen_edges_v9b.py 01e1aa09a0919efa's cases = registers/EDGES_HEALTH_V9.tsv 4743e5aec89d2acf | PASS (9651) |
| breaks | job 9650: 17 breaks, one rule changed in memory each (settings_v3 left out: a settings file with no quiet column is refused at load, rule 17b; jobs 9644 and 9646 hung there and were stopped); the new ones quiet_counted, no_slack, no_missing_flag | 17 of 17 fail (rc 1), each on its own cases |
| T2 | jobs 9650 and 9651: edges_check_v14.py e19171305bb52189 on this card and the five part cards | 222 cases, 396 settings: PASS |
| T5 | job 9650 on 11 Aug, 19 Aug, 28 Jul, every input producer | 99 of 99 SAME |
| T3V7 | job 9650: edition 9 against edition 7 on the same rows | 99 of 99 EQUAL outside the state, '.coin_level_off' and '.never_off' (the slack) and '.stale_or_empty' of the settings with a quiet reason |
| T3 | job 9650 by prove_HEALTH_v9.py 17560816f3cf28e0: 24 of 99 not EQUAL (A1, A2, B1, C1, C3, C12, D1, D4 on the 3 days; zero, zero_share and known_at only), because the recompute apart() read the rows off the minute end that rule 1b leaves out (the producer's _minute_ends); job 9656 by prove_HEALTH_v10.py ff3d9c6cc5aaee05 (rule 1b in the recompute) | 99 of 99 EQUAL (9656) |
| T4 | jobs 9650 and 9656 | 0 faults of 99 in each job; the stamper refused 2 of 2 planted bad stamps every time |

INSTALL PASS HEALTH prod_HEALTH_v9.py 94af2d34d5f98a86 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9561,9562,9645,9650,9651,9656
