# WORDS: the card (edition 12)

**Edition 12 (BED for the JUDGE, 8 Oct 2026, PAPER F258; the JUDGE 20:53:14Z (1): the N10 row's card and ARCH_WORDS_V4 are BED's to write; 20:59:35Z: ONE VERSION A DAY, inputs edition 6, producer edition 18, driver edition 24)** = CARD_WORDS_V11.md (41d3cabeb2ba926f) with ONE addition, rule 62: THE MARKET WORDS OF L05's MODULE AT EVERY MINUTE END OF D (N10, 'ONE DEFINITION, TWO MOMENTS': the JUDGE 14:46:52Z (18), 15:12:58Z (B), 15:54:29Z, 15:57:47Z, 16:09:16Z (1)). Rules 1 to 61 stand word for word; every edition 13 name keeps its rule, row and order, except the MOVING values rule 62 (c) names. CARD_WORDS_V11's text follows unchanged from this card's line 25: CARD_WORDS_V11's line L (L of 3 or more) is this card's line L + 22. The tests of edition 12 and its INSTALL PASS line are at the end.

62. THE MARKET WORDS OF THE MODULE (N10) [the JUDGE 14:46:52Z (18) to 16:09:16Z (1); 20:59:35Z]:
  (a) WHAT: at each of the 1,440 minute ends P of D, for each family F that L05's module writes (work_L05/code/words_rules_l05_v3.py d84b37e5ae81e800, its FAMILIES: 8 families), the module's own family_rows(M, values, scales, floors, F, P=P): the names F, F.nostate_off, F.nums and F/<label> per rule, on MARKET: 48 names, 1,440 rows each (job 10125 on 13 Sep: 398 names, 298,868 rows; job 10207: 69,120 rows a day).
  (b) ONE DEFINITION, never a value computed here: the values are each measure's own row at P, read from D's parts; the scales are D's own LEVELS and FIFTHS rows; the floors are the module's floors_of_day on the percent populations: minute-base from the finals of the 14 days before D, fires-base the producer's FILL value at every engine fire of those 14 days (the fill folder of work_LV5/fill chosen by D's sealed '.n' and '.n_empty' counts, each fill file checked by the sha16 D's sealed LEVELS names); MOVING's ratio only by the module's move_range.
  (c) REPLACES: edition 13's MOVING names that the module writes (MOVING, MOVING.nostate_off, MOVING.nums, MOVING/<label>): the values change, the names stay; MOVING.firenorm_off stays edition 13's. A module with no move_range (words_rules_l05_v3 has none): MOVING is not written by rule 62 and edition 13's MOVING stands, named in the manifest ('MOVING: edition 13, the module has no move_range'). Any other name both write STOPS; a module name edition 13 writes for another meaning is refused (the module writes TREND-LEG, never TREND).
  (d) WHERE D IS READ (inputs edition 6): D itself through the row's links root WRD_L0B: in a pool <WRD_L0B>/<D> is the version being built, read after the row's needs (edition 13's, plus FIFTHS, C6, D3, B1, E1 and C1), each part of D checked against its own parts/<P>.manifest.tsv (its producer, its file <P>.tsv.gz, its file_sha16) in place of D's SEAL, which a version has only after its close; so WORDS reads LEVELS, FIFTHS and E1 of its own version. The days before D through WRD_N10_ROOT (volat_l0b) by their SEAL. WRD_L0B unset: D by its SEAL (edition 16, the same rows: T3).
  (e) THE PINS: L05's module is pinned IN THE PRODUCER'S CODE by its constant path (work_L05/code/words_rules_l05_v3.py) and sha16 (d84b37e5ae81e800), loaded by that constant path so the import guard names it and scans it (day_build edition 37 (N)); N10_MODULE and N10_MODULE_SHA16, when set (the driver's own defaults), must name that same file and sha16, else STOP. N10_FILL_ROOT (work_LV5/fill) and WRD_N10_ROOT (volat_l0b) are the driver's defaults (a test may set them).
  (f) STOPS, never an empty in their place: a family where no rule holds and none is else (the module's ValueError naming F and P); a module or sha16 other than the pin; a part of D with no manifest, or a manifest naming another producer or file, or a file not of its manifest's sha16; <WRD_L0B>/<D> missing; a fill file not of the sha16 D's sealed LEVELS names. An empty word carries the module's own reason, passed on unchanged (rule 5).
  (g) THE MANIFEST: the module file and its sha16, the inputs builder and its sha16 ('inputs_n10_v6.py@<sha16>'), the producer ('prod_WORDS_v18.py@<sha16>'), every part read (D's by its manifest, the days before by their SEAL), the floors with their sources, the inputs' notes ('D <D> read through the links root ...').
  (h) THE CODE: code/prod_WORDS_v18.py c8a8d0851f748bb3 = edition 17 (prod_WORDS_v17.py 4f308081e5545895, its text whole) with the module pinned in its code (e); 17 = edition 16 (code/prod_WORDS_v16.py 14c08fe69340c0ed, its text whole) with n10_day(D, root, d_root) on inputs edition 6; edition 16 = 15 with inputs edition 5; 15 = 14 with inputs edition 4; 14 = edition 13 (code/prod_WORDS_v13.py e02da6fd9de8fdad) imported whole by its sha16, plus n10_day and merge. Inputs: code/inputs_n10_v6.py 785a753aaf1377e0 (edition 5, code/inputs_n10_v5.py bcd2244acd0859a8, imported whole by its sha16; on code/inputs_n10_v2.py c89d6ecf7b46c84a and code/inputs_n10_v1.py ed2ba3d3f75a67ca). Day driver drive_l0b_WORDS_v24.py 6c39c229541441e5 (= edition 23 f84478e7294aafdf naming edition 18): edition 13's three processes and a fourth, n10_day(D, WRD_N10_ROOT, WRD_L0B); the rows merged by name under (c).

| piece (edition 12) | file | sha16 |
|---|---|---|
| producer | code/prod_WORDS_v18.py | c8a8d0851f748bb3 |
| its lower editions (text whole, or imported by sha16) | work_BED/n10v6/prod_WORDS_v17.py; code/prod_WORDS_v16.py; code/prod_WORDS_v13.py; code/prod_WORDS_v12.py | 4f308081e5545895; 14c08fe69340c0ed; e02da6fd9de8fdad; bded1eb02fa432ee |
| inputs of rule 62 | code/inputs_n10_v6.py (on v5, v2, v1) | 785a753aaf1377e0 (bcd2244acd0859a8, c89d6ecf7b46c84a, ed2ba3d3f75a67ca) |
| the module | work_L05/code/words_rules_l05_v3.py | d84b37e5ae81e800 |
| settings, edge cases (unchanged) | registers/SETTINGS_WORDS_V6.tsv; registers/EDGES_WORDS_V9.tsv | f11d9c6b6adc4fa8; 7eea197a45025282 |
| day driver | work_BED/n10v7/drive_l0b_WORDS_v24.py (where the JUDGE places it) | 6c39c229541441e5 |
| inputs of edition 13's families (unchanged) | work_LAYERS/words_pop/inputs_WORDS_v12.py; work_WRD7/guard/inputs_WORDS_v10.py | 71575c05ab0b4627; a69719ed28249898 |

**Edition 11 (the JUDGE, 8 Oct 2026 04:1xZ, PAPER F258; ARC and WRD7 silent, the JUDGE takes over; a card edition, the producer and its driver unchanged)** = CARD_WORDS_V10.md (446eee8ee250e75c) with ONE change, on the two 'Empty reasons' lines: they name the reasons WORDS passes on unchanged from Z2 (the news batches: STAMP_MISSING, a GDELT batch never fetched; BASELINE_HOLE; NO_ROWS; FLAT) and from the engine list's readers (LIST_SILENT: the engine list silent past its normal gap; Y3, COIN_C10, TRUTH_MINUTE), as edition 7 named NO_HISTORY (Y2) and NO_WAVE (A4) under rule 5 (a word whose source row is empty is empty with that source's reason, passed on unchanged). Found by the day check of 7 to 19 Aug r4 (chain 9487): HEALTH EMPTY on WORDS, NEWS and its variants empty STAMP_MISSING at every minute where Z2 had no batch (7 Aug 1,425 of 1,440 minutes of Z2 S01; 12 Aug all), WHY-DRIVER-W the same, BASELINE_HOLE on 19 Aug, LIST_SILENT on CROWD, PACE, REFIRE and REFIRE-W (9 and 16 Aug).

**Edition 10 (ARC for the JUDGE, 6 Oct 2026, board im; FOR ALL 21:41:50Z, FOR ARC 23:06:02Z (A) and 23:17:09Z: an import-only edition with ONE ruled pin)** = CARD_WORDS_V9.md (487621cd787f4bc8) with this one line: A1, A4, C1, C4 and C7 are loaded through the one loader, code/edition_loader_v1.py 175ef84d1e97c41a (EL.load(P): the newest row of P in registers/PRODUCER_EDITIONS.tsv), and LEVELS stays LEVELS edition 2 by name, code/prod_LEVELS_v2.py f881596d6423fce3, the RULED pin (registers/GUARD_PINS_RULED_V1.tsv da19d97825450f33: WORDS's classes are LEVELS edition 2's quartile cuts; LEVELS edition 9 gives the fifths); the inputs builder is inputs_WORDS_v8.py 3ebca2116fb819ae beside the driver (the A1 keeps' key of the LEVELS in force, as WRD7's keeps37 are named); producer code/prod_WORDS_v13.py e02da6fd9de8fdad on its core code/prod_WORDS_v12.py bded1eb02fa432ee; its day driver work_ARC/im_ed/drivers/drive_l0b_WORDS_v13.py. Every rule, value, setting, case and name unchanged.

Edition 9 (6 Oct 2026, CLK for the JUDGE lane, PAPER F258, board p4): edition 8 (CARD_WORDS_V8.md b6de4d16376ca5eb, its text kept below, every rule of it standing word for word) with ONE change, rule 61: the day rows of the truth families EXIT, SHAPE and SEQUENCE stand on the one clock. The ruling: the owner (6 Oct 2026 14:4xZ, quoted in the JUDGE's FOR CLK 14:10:50Z): "I would prefer to keep one clock. Crossing clocks is never a good idea"; the JUDGE's one-clock rule (FOR CLK 14:10:50Z: one 5-second base grid aligned to 00:00:00 UTC, every as_of on that grid); FOR CLK 15:55:15Z ("Add WORDS's EXIT, SHAPE and SEQUENCE rows onto the 5 s grid to your one-clock editions if they are not there yet (TP3 14:25:33Z and 14:59:58Z), so the finals never hold that crossing"); FOR CLK 16:36:26Z (2) (this edition: "YES, for the clean rebuild") and (3) (every other fire row: the same rule, staged, each producer at its next edition).

Built as prod_WORDS_v9.py (340c2e48617a0bc9) = prod_WORDS_v7.py (93ed817a926c1e12, edition 8 of this card) imported whole and checked by its sha16 at import, with day()'s rows of the 3 families re-stamped (lines marked '# M:r61..'); nothing else (prod_WORDS_v8.py fe02f4ac9de2bdd3 is its first draft, never used: it did not hand edition 7's other names through). Tested with oracle_WORDS_v8.py (4628378395dff897 = oracle_WORDS_v7.py d507628073814c2f imported whole by its sha16, rule 61 written from this card) and prove_WORDS_v10.py (2344e02926574d9f = prove_WORDS_v9.py 645ac2a2dd0b6280 with rule 61 checked on every row a case reads, AT compared in the case's seconds, and rule 61's breaks) on EDGES_WORDS_V9.tsv (7eea197a45025282: edition 8's 344 cases, 13 of them re-answered in their flags only, and E345 to E351), settings SETTINGS_WORDS_V6.tsv (f11d9c6b6adc4fa8, unchanged).

Sources, read only: the rulings above; CARD_WORDS_V8.md; prod_TRUTH_PATH_v4.py (TP3: every path point on the grid, its moment in AT:<us>, M:r14); lah_lookahead_v2.py (4e9db102c2a5130c), the WS join; the WORDS rows of the final 20 and 21 Jul (read only, to measure: part 5).

## 1. Purpose and meaning (edition 9)

As edition 8. What changes is only WHEN three truth words are stamped.

EXIT, SHAPE and SEQUENCE say what a fade did over its 240 minutes. Each can be made only when the fade's path closes: at t = the fire's t + 14,400 s. A fire comes at any second, so edition 8 stamped these rows at any second: a second clock beside the 5 s grid that every other row lives on. TRUTH_PATH edition 4 (TP3) puts its path points on the 5 s grid, so a truth row stamped at t read a path point stamped at the next mark, after it: a clock crossing. lah_lookahead_v2's WS join measured it on TP3's test root: 861 rows on 20 Jul and 675 on 21 Jul with edition 8 (exact look-ahead).

Edition 9 stamps each such row at the first mark of the 5 s grid at or after t: never before the row is made, at most 4.999999 s after. The moment t is kept in the flag AT:<t>, so nothing is lost. A reader of the time law (a value is used at T only when its as_of and its known_at are at or before T) then reads these rows on the same clock as everything else, and the WS join finds 0 crossings (part 5).

## 2. Inputs and outputs (edition 9)

Inputs as edition 8. Outputs as edition 8: no name, value, empty reason, stale or order changes. The day rows of the 3 families change their as_of_us and known_at_us (to the mark) and carry one flag more.
- Flags: edition 8's, and one more on every day row of the three families: AT:<t>, the moment the row was made, in microseconds (rule 61).

## 3. Rule 61 (edition 9)

Rules 1 to 60 of edition 8 (with 11b, 20b, 33b, 33c, 39b, 50b and 52b) stand word for word. Rule 61 is added.

61. THE ONE CLOCK [the owner 14:4xZ; the JUDGE's one-clock rule 14:10:50Z; FOR CLK 15:55:15Z and 16:36:26Z (2)]: the base clock is the 5 s grid aligned to 00:00:00 UTC. Every day row (day()) of EXIT, SHAPE and SEQUENCE (the family word, its .nums row, its /<label> rules and its .<variant>_off names) that edition 8 stamps at t (its as_of: the fire's t + 14,400 s) is written at as_of = known_at = grid(t), the first mark at or after t, with the flag AT:<t> (t in microseconds since 1970-01-01 00:00:00 UTC) among its flags (sorted, as fid=<fid> is); its value, empty reason and stale are edition 8's. A row at the fire (at(): HINDSIGHT at the fire's own second) and every row of every other family are edition 8's: fire rows are staged (the JUDGE 16:36:26Z (3)), each producer at its next edition.

**Open choice of edition 9** (built as A, for the owner to rule):
- OPEN X, AT on a row already on a mark. A: AT on every day row of the 3 families, moved or not (TRUTH_PATH edition 4 keeps AT on every row, its M:r14): one form for every reader, and a row says its own moment. B: AT only on a row that moved. A.

## 4. Edge cases (edition 9: E345 to E351; the 25 targets of E291, E293 to E302, E313 and E322 re-answered in their flags; every other case of editions 4 to 8 below stands)

The plant of each case is in EDGES_WORDS_V9.tsv (its grammar: oracle_WORDS_v7.py docstring; a fire at k minutes and s seconds after m is fire:<fid>:<coin>:<k>+<s>:<side>). Moments are in the case's seconds from m, a minute end (so a mark of the grid). The 13 cases read at f:<fid> on the 3 families keep their plants, values and stamps: their fires stand on a minute end, so t is a mark and as_of = t; each of their 25 targets gains the flag AT:<t>: AT:14400 (E295: AT:3729600, its fire 61,920 minutes after m: 61,920 x 60 + 14,400). E292 (at the fire) is unchanged.

| Case | Edge | The exact answers | Beside |
|---|---|---|---|
| E345 | EXIT OFF THE MARK: E291 with its fire 3 s after the minute end: the word is made at t = 14,403 s, stands at the next mark | EXIT=FAST_EXIT_WINS; EXIT/FAST-EXIT-WINS=TRUE; EXIT/HOLD-WINS=FALSE; EXIT/NEITHER=TRUE (as E291) | every target: as_of = known_at = 14405, flags AT:14403; the breaks grid_none, grid_floor, known_at_kept, no_AT and AT_grid fail it |
| E346 | SHAPE OFF THE MARK: E297 with its fire 3 s after the minute end | SHAPE=ONE_WAY; SHAPE/ONE-WAY=TRUE; SHAPE/CHOPPY=FALSE; SHAPE/SHAPE-MID=TRUE (as E297) | as_of = known_at = 14405, flags AT:14403 |
| E347 | SEQUENCE OFF THE MARK: E299 with its fire 3 s after the minute end; its empty label moves too | SEQUENCE=PAID_THEN_RUN_OVER; SEQUENCE/PAID-THEN-RUN-OVER=TRUE; SEQUENCE/RUN-OVER-FIRST=EMPTY:NO_HEAT; SEQUENCE/CLEAN=TRUE (as E299) | as_of = known_at = 14405, flags AT:14403; the break two_families fails it |
| E348 | ON A MARK THAT IS NO MINUTE END: the fire 5 s after the minute end: t = 14,405 s is a mark, the row stays at t | EXIT=FAST_EXIT_WINS | as_of = known_at = 14405, AT:14405 |
| E349 | THE MOST LAG OF A WHOLE SECOND: the fire 6 s after the minute end: t = 14,406 s stands at 14,410 s, 4 s after t (under 5 s) | EXIT=FAST_EXIT_WINS | as_of = known_at = 14410, AT:14406; grid_floor gives 14405, before t |
| E350 | BELOW A SECOND: the fire 0.5 s after the minute end: t = 14,400.5 s stands at 14,405 s, the microseconds kept in AT | EXIT=FAST_EXIT_WINS | as_of = known_at = 14405, AT:14400.5 |
| E351 | DAY ROWS ONLY: E292 (EXIT at the fire, a:F0) with its fire 3 s after the minute end: at() is edition 8's, at the fire's own second, no AT | EXIT=EMPTY:HINDSIGHT; EXIT/FAST-EXIT-WINS=EMPTY:HINDSIGHT | as_of = known_at = 3, no flags (a fire row: staged) |

Checked on every row a case reads (prove_WORDS_v10, rule 61): a day row of the 3 families holds ONE AT:<t> and stands at as_of = known_at = the first mark at or after t; every other row holds no AT.

The breaks of rule 61 (prove_WORDS_v10 BREAKS, each written into prod_WORDS_v9.py; each must fail T1 on the cases above): grid_none (the row stays at t), grid_floor (the mark before t: a row known before it is made), known_at_kept (known_at left at edition 8's), no_AT (the moment lost), AT_grid (AT holds the mark, not t), two_families (SEQUENCE left off the grid). Edition 8's 28 breaks live in prod_WORDS_v7.py, which edition 9 imports whole by its sha16 (WRD7, jobs 7291 to 7297: 28 of 28 caught).

## 5. Test cases (edition 9): the results (6 Oct 2026, runner jobs; logs work_CLK/JOB<id>.log)

The producer tested is prod_WORDS_v9.py 340c2e48617a0bc9 (in code/), which the JUDGE's lines call WORDS edition 8 (this card's edition 9; its edition 8 is prod_WORDS_v7.py).
- T2, the hand answers against the reading (job 8482): edges_check_v14 --card (this card's draft e153238bb40f79c1: the same case rows and code lines) --selftest on EDGES_WORDS_V9.tsv (7eea197a45025282, 351 cases) with oracle_WORDS_v8.py (4628378395dff897): SELFTEST: ALL EXPECTATIONS HOLD; EDGES WORDS: 351 cases, 308 settings: PASS (31.1 s). Before it, in the shell: the reading gives the 44 hand answers of the 21 cases of rule 61 (values, flags, stamps), 0 differ.
- T1, every case through the producer (job 8482): prove_WORDS_v10.py (2344e02926574d9f), 2 workers: T1 WORDS: 351 cases: PASS (394.1 s); rule 61 checked on every row a case reads. Job 8435 had run the producer on EDGES_WORDS_V8: it failed on exactly the 25 AT flags V8 does not list (values, as_of and known_at all equal); V9 re-answers them.
- The breaks (job 8482, the 21 cases of rule 61, each written into prod_WORDS_v9.py): 6 of 6 CAUGHT: grid_none 34 failures, grid_floor 34, known_at_kept 24, no_AT 80, AT_grid 14, two_families 26. Edition 8's 28 breaks live in prod_WORDS_v7.py, imported whole by its sha16 (WRD7, jobs 7291 to 7297: 28 of 28 caught).
- T3, the real days (job 8435; test work_CLK/tests/clk1_WORDS_v1.py 7f8394484c4bb12d): on 20 and 21 Jul every name outside EXIT, SHAPE and SEQUENCE is equal to edition 8's row for row (326 of 326 names, both days); the rows of the 3 families are exactly edition 8's re-stamped at grid(t) with AT:<t>: 2,760 (20 Jul) and 2,400 (21 Jul), every one moved to the next mark, 0 not as the rule says; 0 rows of the 3 families off the grid. No value changes, so edition 8's T3 (0 differences against oracle_WORDS_v7 on the real rows) carries to every value.
- The crossing: lah_lookahead_v2.py (4e9db102c2a5130c), the WS join, on test roots holding TRUTH_PATH edition 4 (TP3's root_8377): exact look-ahead rows 0 (20 Jul) and 0 (21 Jul) with this edition; 861 and 675 with edition 8; rows known after their as_of 0.
- T4, the stamps (job 8435): 168,775 (20 Jul) and 164,980 (21 Jul) rows stamped, 0 refused; the fire id form 0 rows wrong.
- T5, the same bytes (job 8435): day() twice: 20 Jul 8288f626d3eda091, 21 Jul 66abc842735108d8, each twice the same (prove_WORDS_v2.digest), manifests equal.
- The build: the driver work_CLK/drivers/drive_l0b_WORDS_v9.py (9473d204fd402399) = L0B_EDITIONS_V24's work_WRD7/drive_l0b_WORDS_v7.py (345e0d3bb485a53b) with only its producer import changed, beside a byte copy of inputs_WORDS_v6.py (70b92078ae2e06b2); WORDS reads the version being built through E1R's links root (env WRD_L0B), inputs_WORDS_v6 unchanged (the JUDGE's FOR CLK 18:57:27Z). A candidate for the build of 20 Jul to today: inputs_WORDS_v7.py (work_CLK/drivers, 76513b631c4866d6: a part of the day being built read from the version root, the register's patch column), I1 to I4 PASS on 20 and 21 Jul (jobs 8517 and 8551: with no version it gives edition 6's digest; with a version every part of D read from it while volat_l0b/<D> points to the old final; the same digest as edition 6 on the links root; and on a version whose C13 S05 of D is planted out, 6,495 and 5,621 rows differ from the old final's).

# WORDS: the card (edition 8, the text kept)

Edition 8 (6 Oct 2026, WRD7 for the JUDGE lane, PAPER F258, board 15r): edition 7 (CARD_WORDS_V7.md d22c56c4c56873bb, its text kept below, every rule of it standing word for word) with ONE change: BOOK values an OPEN fade only from data known at the moment it is read. The ruling: LAH's fix F1 and option O2 A (registers/LOOKAHEAD_CENSUS_20260720_21_V1.md 50413aefa5dee1ce, lines 116 and 123), ruled by the JUDGE on the owner's word:; OWNER_RULINGS_20261006_MORNING_V1.md eba975b8541b1a16 item 4: every value's known_at is at or after the time of the newest data it used). WHY: edition 7 (prod_WORDS_v6.py 8f13667fee772831, value_at, lines 1038 to 1049) valued an open fade from its TRUTH_PATH S03 path, a path that exists only when its whole 240-minute window has been read (CARD_TRUTH_PATH_V3.md 07fd3b2cfc3c5614 rule 9) and is known at e + 240 min (rule 14), and stamped the value e + 60 k: the word knew, at the fire, whether a feed hole would come before the fade closed. LAH's census: 6,543 of 168,775 WORDS rows on 20 Jul and 5,645 of 164,980 on 21 Jul are look-ahead, all of them BOOK, up to 240 min ahead (work_LAH/out_WORDS_BOOK/BOOK2_LOOKAHEAD_ROWS_<D>.tsv). WHERE the change is: rules 33, 33b and 20b (the BOOK lines), rule 60's inputs, and the input CL widened to the 14 days before D (part 2); rule 33c is new. Every other rule of edition 7 stands word for word: closed fades, STREAK's rule 44, the '.closed_off' and '.touch_off' rows, every word outside BOOK.

Built as prod_WORDS_v7.py (= prod_WORDS_v6.py 8f13667fee772831 plus edition 8's BOOK lines, each marked '# M:r33..'; nothing else), tested with oracle_WORDS_v7.py (= oracle_WORDS_v6.py 496da4d4828de326 plus edition 8's BOOK reading and the plant items top:, entry:, pathflag3:) and prove_WORDS_v9.py (= prove_WORDS_v8.py 280ae94d75470e53 plus the same plant items fed as the inputs CL and TRUTH_PATH S01, and the breaks of edition 8) on EDGES_WORDS_V8.tsv (edition 7's 328 cases, 3 of them re-planted or re-answered as part 4 says: E215, E216, E243; and E329 to E344), settings SETTINGS_WORDS_V6.tsv (f11d9c6b6adc4fa8, unchanged).

Sources, read only: the rulings above; CARD_WORDS_V7.md; CARD_TRUTH_PATH_V3.md rules 3, 5, 7, 8, 9, 10, 14; CARD_C13_V3.md (31397049ec05cd5a) rules 9 to 13 and 16; LOOKAHEAD_CENSUS_20260720_21_V1.md parts 3.2 and 5; the TRUTH_PATH and C13 rows of the built days (read only, to measure: part 2).

## 1. Purpose and meaning (edition 8)

As edition 7, and BOOK said plainly here.

**What BOOK is.** BOOK is the part of WORDS that looks at our own fades. Each fire is a fade: a trade against the fire's move, held 240 minutes (TRUTH_PATH: the fade of a LONG fire buys). At a fire, BOOK asks how many fades are open, how they are doing now, and how the fades of the last 4 hours, day and week paid. Its 23 numbers (the piece WB, S01 to S23) feed 13 fire families. A fade is OPEN at a moment t while it was entered less than 240 minutes before (e + 14,400 s > t) and CLOSED once its 240 minutes are over (e + 14,400 s <= t).

**What edition 8 changes.** An open fade is valued from the top of book at the fire: the mid of its coin's best bid and ask at the fire's last full minute end, against its entry price, less the 0.09 fee; the way a trading engine marks an open position. Edition 7 took the same kind of number from the fade's finished path, which is known only 240 minutes after the entry; so the word knew whether that coin's feed would break before the fade closed. A closed fade is valued as before: its close at 240 minutes, known when it closed, before the fire.

**Why each BOOK word must use only what is known at the fire.** The words are read at the fire to decide: enter or not, which side, fade or ride. A word that uses even one later fact makes every test built on it look better than live trading can be, and nothing in the word shows it: the census found it only by joining each row to the rows it read. So every BOOK word reads: a closed fade at its close, an open fade at the top of book at the fire's last full minute end, a count at the fire.

| Family | Numbers (WB) | What it says to a reader at the fire | Why only what is known then |
|---|---|---|---|
| OURBOOK | S01 ff_open_n, S02 ff_open_in_profit_share | How all our open fades (every coin) are doing right now: none open (BOOK-EMPTY); mostly in profit (BOOK-GREEN: share at least 0.6 and in the top two fifths of the same-side fires of the 14 days before); mostly under water (BOOK-BLEEDING: at most 0.4 and in the bottom two fifths); else BOOK-MIXED. Read as: is the book already hurting before one more fade is added? | An open fade's later price, and a feed hole that will later empty its path, are not known at the fire. Edition 7 left such fades out of the share before it could know (census: every OURBOOK row with an open fade). |
| STREAK | S03 ff_streak_failed_any | How many of our latest closed fades failed in a row (close at 240 below 0); STREAK-FAILED-3 at 3 or more, else STREAK-OK. Read as: fading has stopped working for now. | Only fades closed by the fire count; a fade without a path is skipped, and that is known when its path is known (e + 240 min), never at its entry. |
| LONGRESULT-4H, -1D, -7D | S04 to S09: the long fades entered in the last 4 h, 1 day, 7 days: their count and mean value (an open one at the top of book now, a closed one at its close) | Did fading LONG fires pay lately: FADE-PAYS (mean at least 0.2 points), RIDE-PAYS (mean at most -0.38: riding would have paid), NEITHER, THIN (fewer than 8 fades). Read as: is fading this side working this hour, this day, this week? | The mean mixes open and closed fades (the owner's O8 A); an open fade's value at the fire is its value then, not its later close. |
| SHORTRESULT-4H, -1D, -7D | S10 to S15: the same for SHORT fires | as LONGRESULT, for shorts | as LONGRESULT |
| SIDEPAY-1D, -7D | S06, S12 (counts), S16 gap_1d, S17 gap_7d (the long mean less the short mean) | Which side's fades paid more over the last day or week: LONGS-LEAD or SHORTS-LEAD (the gap beyond the gap_lead level: the top 30 percent of gap sizes among the fires of the 14 days before), SIDES-EVEN, SIDES-THIN | The gap and its level are both made of BOOK values: a level cut on values that knew the future moves the line itself (rule 60). |
| SIDETURN | S06, S08, S12, S14, S16, S17 | Is the side that pays this day the opposite of the week's (SIDE-TURNING), else SIDE-STEADY, or SIDE-TURN-THIN | as SIDEPAY |
| LONGBOOK, SHORTBOOK | S18 to S23: the open fades of the side: count, mean value now, share in profit | How our open longs (shorts) are doing now: NONE-OPEN; OPEN-GREEN (mean above 0 and at least 0.6 of them green); OPEN-UNDERWATER (mean below 0 and at most 0.4 green); OPEN-MIXED | as OURBOOK (census: LONGBOOK and SHORTBOOK rows with an open fade) |

**The populations.** OURBOOK's fifth (qc of S02) and the gap_lead levels of SIDEPAY and SIDETURN are cut on the same numbers of the fires of the 14 days before D (rule 60). Edition 8 makes those numbers the same way (each open fade from the top of book at its own fire's minute end), so the cuts hold no look-ahead either.

## 2. Inputs and outputs (edition 8)

**Inputs** as edition 7, with two changes:

| Input | What | Days |
|---|---|---|
| CL | each coin's C13 S05, THE TOP OF BOOK: the mid of the coin's best bid and ask in force at a minute end. Producer C13, code/prod_C13_v2.py (391178e37f7f9c76), its l0b file <day>/C13.tsv.gz of each final day; card CARD_C13_V3.md (31397049ec05cd5a): rule 9 (line 106: the top in force at e is the last good book_ticker row stamped at or before e and received by e), rule 10 (line 107: mid = (best bid + best ask) / 2, exact), rule 11 (line 108: empty NO_FILE, or BOOK_HOLE and stale when no row stands at e or the row in force was stamped more than 30 s before e), rule 12 (line 109: SKIPPED_BAD_ROW:<coin>), rule 13 (line 110: KNOWN_AT = the arrival of the row in force; an empty value at its minute end), rule 15 (a coin off the roster has no row) | D and EACH OF THE 14 DAYS BEFORE D (edition 7: D only, with the last 10 minute ends of D-1 for own_newlow, which keeps them) |
| TP | TRUTH_PATH S01, THE ENTRY: the mid of the top in force at e, exact (TRUTH_PATH rule 7), known at e (rule 14), empty NO_FILE or FEED_HOLE (stale) at e; and S03, the path, read now for CLOSED fades and SWINGS only | as edition 7 |

Why C13 is the source. It reads the same stream as TRUTH_PATH (book_ticker), with the same "row in force" rule (C13 rule 9; TRUTH_PATH rule 5) and the same 30 s hole (C13 rule 11; TRUTH_PATH rule 7): at a minute end it gives the top of book a TRUTH_PATH point would use there, but it is KNOWN AT THAT ROW'S ARRIVAL (C13 rule 13), not at e + 240 min. It is already a WORDS input (CL, rule 50). Measured on the final days (read only, 6 Oct 2026 07:4xZ): every final day of 6 to 21 Jul holds C13 S05 (prod_C13_v2 391178e37f7f9c76) for 50 coins at all 1,440 minute ends; empty only BOOK_HOLE: 11 Jul 2 rows, 14 Jul 594 rows (12:31 to 12:59Z, the outage behind the 99 FEED_HOLE paths of TP_20260714); no flag on any row. The fire coins JUP, ICP, BEAT, OP and DEXE have no C13 row (off C13's roster); their entries are empty NO_FILE too (52 of 3,088 fires of 6 to 21 Jul). The fade's side: SIDE S01 (LONG +1, SHORT -1) equals the TRUTH_PATH path's sign on 2,937 of 2,937 paths of 6 to 21 Jul; the path's fee is 9/100 on all of them; every entry is known at its e. C13 files read: 20260706_r3 8b0efb1b707a2d31, 0707 0de0ae2c6ab0bb47, 0708 2c61f66607329b35, 0709 8e864f0e6b8c1e14, 0710 b829e5b7013331b9, 0711 5022767e48896e55, 0712 4c1089ec37ecf0a0, 0713 545b334ea0ea7efd, 0714 3fdd89e311e19dde, 0715 4ac01e577755f5ac, 0716 af3574743d512f4b, 0717 bc088e8b34ce6a81, 0718 d0b8f1adec3fb570, 0719 b756ceb8c844dc9b, 20260720_r2 24f0e32f63aee96f, 20260721_r4 90ea7e0d17a2a51f. 17 Sep: the 14 days before it hold no built C13 file (no l0b day of 3 to 16 Sep): their open fades are left out NO_FILE (part 5, gaps).

**Outputs** as edition 7: no name, row, form or stamp field changes. The BOOK families' values change where an open fade is valued (part 5 counts them).

- Empty reasons: NO_FADE, NO_PAY, NO_HEAT, NO_PLAN, NO_FIELD, NO_FIRE, NO_FILE, NOT_FILLED, FEW_VALUES, NOT_YET, UNDEFINED, HINDSIGHT, BAD_INPUT, NO_HISTORY, NO_WAVE, FEED_HOLE, NO_ROSTER, TRADES_HOLE, THIN_FEED, BOOK_HOLE, TOP_HOLE, ALL_COINS_EMPTY, STAMP_MISSING, BASELINE_HOLE, NO_ROWS, FLAT, LIST_SILENT
- Why each reason (edition 8 adds to edition 7's list, whose every line stands): BOOK_HOLE: also a BOOK window whose every fade is left out, the first for its top (C13 S05 BOOK_HOLE at the minute end read: the book silent more than 30 s; stale) (rule 33b, case E333). NO_FILE: also an open fade whose coin has no C13 row at that minute end (no book file, or off C13's roster) or whose entry is empty NO_FILE (rule 33b, cases E335, E215, E216). FEED_HOLE: also an open fade whose entry is empty FEED_HOLE (TRUTH_PATH rule 7; rule 33b, case E336); edition 7's FEED_HOLE of an open fade's later path is gone.
- Flags: PATH_LEFT_OUT, OFF_ROSTER, DUPLICATE_ROW, NO_RATE_BASE, USDC_MISSING, BAD_INPUT, BAD_ROW, SKIPPED_BAD_ROW
- Why each flag (edition 8 adds to edition 7's): SKIPPED_BAD_ROW:<coin> carried from the C13 row of an open fade (C13 rule 12; rule 20; case E337); PATH_LEFT_OUT:<n> now counts every fade left out of a share or a mean (rule 33b): a closed fade without a path, an open fade without its entry or its top; an open fade carries the flags of its entry row (TRUTH_PATH S01: OFF_ROSTER, BAD_INPUT of a bad row in [e - 30 s, e]) and of its C13 row, never its path's (a path's BAD_INPUT may name a bad row after the fire: case E338).

## 3. Rules 33, 33b, 33c, 20b and 60 (edition 8)

Rules 1 to 60 of edition 7 (with 11b, 20b, 39b, 50b and 52b) stand word for word, except the lines below, which replace rule 33, rule 33b and the BOOK clauses of rule 20b, add rule 33c, and say rule 60's inputs. Each line is a requirement; its ruling in brackets.

33 (edition 8). BOOK [ruling, piece BOOK: BV L7 to 10; edition 8: LAH's F1 and O2 A, LOOKAHEAD_CENSUS_20260720_21_V1 lines 116 and 123]: a fire g is entered at its e (its fire's t; TRUTH_PATH S01 is its entry price). At a moment t, read at m0, the last full minute end at or before t (rule 52; A1 rule 12), g is OPEN while e + 14,400 s > t and CLOSED once e + 14,400 s <= t.
 (a) A closed fade's value is its close at 240: TRUTH_PATH S03 at k = 240, known at e + 14,400 s (the path's own known_at, TRUTH_PATH rule 14).
 (b) An open fade entered before m0 (e < m0) is valued from THE TOP OF BOOK IN FORCE AT m0: side x (mid - entry) / entry x 100 - 0.09, where mid is C13 S05 of g's coin at m0 (CARD_C13_V3 rules 9 and 10), entry is TRUTH_PATH S01 of g, and side is +1 for a LONG fade and -1 for a SHORT one (SIDE S01; TRUTH_PATH rules 3 and 8); known at the later of that C13 row's known_at (the arrival of the row in force at m0, C13 rule 13) and e (the entry's).
 (c) An open fade entered at or after m0 (m0 <= e <= t: inside the fire's own minute) is valued at its entry, -0.09 (no top of the fade after its entry is known at t), known at e.
 (d) An open fade's path (TRUTH_PATH S03) is never read: not its value, not its being empty, not its flags.
 Values are in points net of the 0.09 fee, exact fractions; the fire being read is never in its own book.

33b (edition 8). A fade left out [as edition 7's 33b; CARD_QC_V1 rule 3, LEVELS rule 5]: a closed fade whose path is empty; an open fade whose entry is empty (TRUTH_PATH S01 empty: NO_FILE, or FEED_HOLE and stale); an open fade entered before m0 whose side is empty (SIDE S01 empty: its sign is unknown) or whose top at m0 is empty (C13 S05 empty: BOOK_HOLE and stale, NO_FILE, or any reason it carries) or missing (no C13 row of its coin at m0: NO_FILE, as rule 50 reads a minute end with no close). The entry is checked first, then the side, then the top. A fade left out is left out of a share or a mean and counted: the flag PATH_LEFT_OUT:<n>, n every fade left out. It is known at the known_at of the row that left it out: a closed fade's empty path at that row's own known_at, e + 14,400 s (TRUTH_PATH rule 14: an empty path is one row at e + W, known then), NEVER at e; an empty entry at e; an empty side at the SIDE row's known_at; an empty top at the C13 row's known_at (its minute end); a missing top at m0. A window with no fade: empty NO_FADE; a window whose every fade is left out: empty with the first one's reason and stale (the window's order: time, then the list's order).

33c. THE FEED-HOLE RULE LOOKS BACK ONLY [LAH's F1: "a feed-hole rule that looks back from t only"]: whether an open fade is valued is decided only by rows known at m0: its entry (known at e) and its coin's top at m0 (C13 rule 11: BOOK_HOLE when no row stands at m0 or the row in force was stamped more than 30 s before m0). A feed hole after m0, which will empty the fade's 240-minute path (TRUTH_PATH rule 9), changes nothing at m0: the fade is valued from the top at m0. It is left out only once it is closed with its path empty (33b), from e + 14,400 s on.

20b (edition 8, the BOOK clauses; every other clause of 20b stands word for word): an open fade's value is known at the later of its C13 row's known_at and e (33 b); a fade entered at or after m0 at e (33 c); a closed fade's at e + 14,400 s; a fade left out at the known_at of the row that left it out (33b): so a fade without a path is known at e + 14,400 s, not at its e. This holds wherever a fade's path is read: BOOK, STREAK (rule 44, both laws: a fade without a path is skipped, known then), the RESULT families and their '.closed_off' rows. A share or a mean that left a fade out is known at t; a piece that read no row (a count of fires) at the fire's t (both unchanged).

60 (edition 8, its inputs): the population columns of each day d of the 14 before D are made by the same functions as day() with d's own inputs, CL of d among them (part 2): an open fade of a population fire is valued from the top of book at that fire's own m0 (rule 33). A day d with no built C13 file gives no C13 row: its open fades are left out NO_FILE.

**Open choices of edition 8** (the recommended first; built as A, for the owner to rule):
- OPEN T, the hole rule. A: the top at m0 must stand (C13's own rule 11 at m0): an open fade is valued whenever the book is alive at the fire, as the engine would mark it, even if its feed broke earlier in its life (its path will be empty once it closes). B: also every minute end from e to m0 must hold a C13 value (a hole seen since the entry leaves the fade out until it closes: the minute-end form of TRUTH_PATH rule 9 cut at m0; it still misses a hole of 30 to 90 s that covers no minute end). A: the ruling's own words (O2 A: "data up to the fire, like the engine would know"), one row read per fade.
- OPEN U, a fade entered inside the fire's own minute (e at or after m0). A: valued at its entry, -0.09, known at e (TRUTH_PATH's own value at k = 0; edition 7 gave -0.09 there too). B: left out until the next minute end (counted). A: the fade is in the book (ff_open_n counts it) and its value then is known.
- OPEN V, the flag of a fade left out. A: one flag, PATH_LEFT_OUT:<n>, for every fade left out, the empty reason saying why. B: a second flag TOP_LEFT_OUT:<n> for the open ones. A: no new code for the readers.
- OPEN W, the moment of the top. A: the last full minute end m0 (rule 52's P; C13 S05 is handed in at minute ends; A1 rule 12 and C13 rule 16: at a fire every setting gives the last full minute). B: the fire second t (C13's S05.fire_second_off, the row in force at t), which no input holds today for the other coins' fades: a new input (C13 at() at every fire for every coin with an open fade). A now; B in a later edition if the owner wants the second.

## 4. Edge cases (edition 8: E329 to E344; E215, E216 re-planted, E243 re-answered; every other case of editions 4 to 7 below stands)

The plant of each case is in EDGES_WORDS_V8.tsv (its grammar: oracle_WORDS_v7.py docstring); every answer exact. Edition 8's plant items and world:
- top:<coin>:<k>:<mid>|EMPTY@<REASON>[:ka=<s>][:flag=<FLAG>]: the C13 S05 row of the coin at the minute end m + k min: its mid, known at that minute end (or at m + s seconds when ka is given), or empty with the reason (BOOK_HOLE stale, any other not stale; known at the minute end); its flag. cl:<k>:<v> (edition 6) is the same row for the case's first fire's coin.
- A minute end of a coin with no top: (or cl:) item: the mid 100, known at the minute end, for every coin but the case's first fire's coin, which has no row there (NO_FILE), as edition 6's own_newlow cases read it.
- entry:<fid>:<price>|EMPTY@<REASON>: the TRUTH_PATH S01 row of the fire, known at its e (FEED_HOLE stale). Not planted: 100 when the fire's coin has a top: item at the reading minute end m0 (the last full minute end of the case's at fire), or the fire has no path or an empty one; else the entry that gives, from the top 100 at m0, the fade's planted path value at the last whole minute k with e + 60 k <= m0: 100 / (1 + side x (v + 0.09) / 100), side +1 LONG, -1 SHORT. So edition 7's cases keep their values: an open fade is worth its planted path value at m0.
- pathflag:<fid>:<FLAG> (edition 6): a flag on both TRUTH_PATH rows of the fire, S01 and S03, as OFF_ROSTER is on every row of an off-roster coin (measured: 13 Sep, 6 fires, OFF_ROSTER:ATOM on S01 and S03 alike). pathflag3:<fid>:<FLAG>: a flag on the S03 path row only (a bad book row inside the window after the fire).

Edition 7's cases under edition 8: E215 and E216 (an open fade whose path is EMPTY@NO_FILE) now plant top:BBB:0:EMPTY@NO_FILE as well: the coin's book file is missing, so its top is missing too; their answers stand. E243: G2 is entered at the fire's own minute end (e = m0): rule 33 c values it at its entry, -0.09, where edition 7 read its planted path value at k = 0, 0.1, which no real path holds (TRUTH_PATH: every path starts at -0.09): LONGBOOK = LONGS_OPEN_UNDERWATER (edition 7: LONGS_OPEN_MIXED). Every other case keeps its plant and its answer.

| Case | Edge | The exact answers | Beside |
|---|---|---|---|
| E329 | THE LOOK-AHEAD CASE: one long fade G1 open at the fire (entered 60 min before), its path later emptied by a feed hole (path EMPTY@FEED_HOLE); BBB's top at m0 stands at 100.59 (entry 100): valued 0.5 from the top (rules 33 b, 33c); edition 7 left it out, knowing the hole to come | LONGBOOK=LONGS_OPEN_GREEN; OURBOOK=BOOK_GREEN | LONGBOOK nums v:open_long_n=1 v:open_long_mean=0.5 v:open_long_green=1 d:open_green_share=0.6, known_at 0, stale false; the break path_open fails it (edition 7: EMPTY:FEED_HOLE) |
| E330 | an open fade entered inside the fire's own minute, after m0 (F0 at m + 30 s, G1 at m + 10 s; BBB's top at m0 100.59): valued at its entry, -0.09 (33 c) | LONGBOOK=LONGS_OPEN_UNDERWATER | known_at 30 |
| E331 | the boundary: G1 entered exactly at m0 (F0 at m + 30 s): its entry, -0.09 (33 c: e at or after m0) | LONGBOOK=LONGS_OPEN_UNDERWATER | the break entry_gt (e after m0 only) fails it |
| E332 | just before it: G1 entered 1 s before m0: from the top at m0, 100.59: 0.5 (33 b) | LONGBOOK=LONGS_OPEN_GREEN | known_at 30 |
| E333 | THE CLOSE AT 240 EXACTLY: 8 long fades of the last day, L0 entered exactly 14,400 s before the fire (closed: its close 0.3 from its path) and BBB's top at m0 99.09 (it would give -1): mean 0.3 (33 a) | LONGRESULT-1D=LONGS_D_FADE_PAYS | the break closed_from_top fails it |
| E334 | the same with L0 entered 14,399 s before the fire (open by 1 s): valued from the top, -1: mean (7 x 0.3 - 1) / 8 = 0.1375 (33 b) | LONGRESULT-1D=LONGS_D_NEITHER | edition 7 gave LONGS_D_FADE_PAYS (the path at k = 239) |
| E335 | the top at m0 is a feed hole (BBB's C13 S05 EMPTY@BOOK_HOLE): G1 left out, every fade left out: the first one's reason (33b, 33c) | LONGBOOK=EMPTY:BOOK_HOLE | stale true |
| E336 | no C13 row: G1's coin is the case's first fire's coin, no row at m0: NO_FILE (33b) | LONGBOOK=EMPTY:NO_FILE | stale false |
| E337 | the entry is empty: G1's TRUTH_PATH S01 EMPTY@FEED_HOLE (and its path), BBB's top 100.59: left out FEED_HOLE (33b: the entry first) | LONGBOOK=EMPTY:FEED_HOLE | stale true |
| E338 | the top's flag: BBB's C13 row at m0 flagged SKIPPED_BAD_ROW:BBB (C13 rule 12): carried (rule 20) | LONGBOOK=LONGS_OPEN_GREEN | flags SKIPPED_BAD_ROW:BBB |
| E339 | a path's flag after the fire: G1's path row (S03 only) flagged BAD_INPUT:BBB: an open fade never reads its path (33 d): no flag | LONGBOOK=LONGS_OPEN_GREEN | no flags; the break open_path_flags fails it |
| E340 | STREAK meets a closed fade without a path (H4, EMPTY@NO_FILE, closed 10 min before the fire): skipped, known at its e + 240 min, not at its e (20b), then 3 failed and one paid | STREAK=STREAK_FAILED_ | known_at -600 (edition 7: -3600); the break empty_at_e fails it |
| E341 | the side: a SHORT fade, BBB's top at m0 99.41 (entry 100): -1 x (99.41 - 100) / 100 x 100 - 0.09 = 0.5 | SHORTBOOK=SHORTS_OPEN_GREEN | nums v:open_short_n=1 v:open_short_mean=0.5 v:open_short_green=1 d:open_green_share=0.6; the break side_lost fails it |
| E342 | the top, not the path: G1's path says 0.5, BBB's top at m0 99.71 (entry 100): -0.38 | LONGBOOK=LONGS_OPEN_UNDERWATER | the break path_open fails it |
| E343 | the top at m0, not the fade's own last whole minute: F0 at m + 50 s, G1 entered at m - 90 s, its path 0.5 at minute 1 and -0.2 from minute 2 (m + 30 s): the book at m0 is minute 1's: 0.5 | LONGBOOK=LONGS_OPEN_GREEN | edition 7 read minute 2 (k = floor(140 / 60)): UNDERWATER |
| E344 | an open fade whose side is empty (SIDE S01 EMPTY@NO_FILE): its sign is unknown, it is left out with that reason (33b) | OURBOOK=EMPTY:NO_FILE | |

## 5. Test cases (edition 8): the results (6 Oct 2026, runner jobs; logs work_WRD7/JOB<id>.log)

The producer tested is prod_WORDS_v7.py 93ed817a926c1e12 (installed in code/ byte for byte), in the test tree work_WRD7/jt (links to the repo code, the drafts linked under their names).
- T2, the hand answers against the reading (job 7289): edges_check_v14 --selftest on this card (draft1 4663058b12acb87a: the same case rows and code lines) and EDGES_WORDS_V8.tsv (52cfd62cda36fa51, 344 cases) with oracle_WORDS_v7.py (d507628073814c2f): SELFTEST: ALL EXPECTATIONS HOLD; EDGES WORDS: 344 cases, 308 settings: PASS (68.1 s). Before it, in the shell: the reading gives the hand answers of E329 to E344, E215, E216 and E243 (19 of 19: values, flags, known_at, stale, numbers).
- T1, every case through the producer (job 7290): prove_WORDS_v9.py (645ac2a2dd0b6280), 8 workers: T1 WORDS: 344 cases: PASS (286.6 s); every fire row holds one fid=, its own.
- The breaks (jobs 7291 to 7297, the cases of the new families, 6 workers, each patched in every worker by load()): 28 of 28 CAUGHT. Edition 7's 20 still in the code (failures: own_book 5, before_le 1, left_out_stops 2, streak_order 5, swings_neither_splits 2, qc_anyside 5, pct_top_bottom 2, mkt_95 4, news_status 1, session_utc 2, filled_15 2, best_tie_last 1, drift_sum 1, up_int 8, median_low 1, closed_lt 1, m0_fire 61, fid_kept 1, fid_other_dropped 1, lab_market_next 11) and edition 8's 8 (path_open 24, entry_gt 1, closed_from_top 2, side_lost 14, open_path_flags 1, empty_at_e 1 (both lines it lives in: value_at and STREAK's touch walk), top_hole_ignored 5, entry_unchecked 1: a crash, E337 TypeError, caught but not counted case by case). open_minute (edition 7's open fade line) is gone with its line.
- T3, the real days (jobs 7306 to 7313: work_WRD7/t3_WORDS_v7.py 1a92507b7946a9f8, the reading oracle_WORDS_v7 run on the real rows, part A: all 34 fire families at every fire): 20 Jul 29,095 values (13,570 + 2,645 + 8,050 + 4,830), 0 differences; 21 Jul 25,300 values (11,800 + 2,300 + 7,000 + 4,200), 0 differences. Every row outside BOOK equals edition 6's byte for byte (157,390 of 157,390 on 20 Jul, 155,080 of 155,080 on 21 Jul), so edition 6's T3 (parts B and C) carries to them. 17 Sep was not run: job 7791 stopped, its A1 keeps (judge_scratch/words_job5016/keep) are no longer at their path.
- T4, the stamps (jobs 7275 and 7276): every row through stamp_rows: 20 Jul 168,775, 21 Jul 164,980, 0 refused; the fire id form 0 rows wrong.
- T5, the same bytes (jobs 7275 and 7276): day() twice: 20 Jul 8d890b23e1218b17, 21 Jul c98ed948a9f12838 (prove_WORDS_v2.digest), each twice the same, manifests equal.
- T6, the scale (edition 6's sealed rows against edition 7's, every row; registers/LOOKAHEAD_WORDS_V7_PROOF_V1.md part 3): BOOK rows that differ 2,679 of 11,385 (20 Jul) and 2,102 of 9,900 (21 Jul); family words changed 32 and 29 (OURBOOK 9 and 6, LONGRESULT-4H 4 and 5, SHORTRESULT-4H 8 and 4, SIDEPAY-1D 0 and 2, LONGBOOK 0 and 3, SHORTBOOK 11 and 9). Why: no fade of these days lost its path to a later hole; the changes come from the one moment of the top (m0) where edition 6 read each fade at its own last whole minute, from the populations made the same way (rule 60: e.g. gap_lead_1d of 21 Jul 0.681328 to 0.716821), and from the stamps (a value known at its C13 row's arrival; STREAK's empty paths at e + 240 min: 10 rows of 21 Jul). Peak memory 838 MB (20 Jul) and 821 MB (21 Jul), 122 s and 120 s a day (board/PEAKS_20261006.tsv).
- THE LOOK-AHEAD PROOF (registers/LOOKAHEAD_WORDS_V7_PROOF_V1.md): code/lah_lookahead_v2.py (4e9db102c2a5130c) on edition 7's parts of 20 and 21 Jul in work_WRD7/troot (job 7300): 0 LOOK-AHEAD rows on both days; on the sealed finals (edition 6, job 7299) it finds LAH's 6,543 and 5,645 BOOK rows again. 14 Jul: the 99 FEED_HOLE fades read open 9,084 times, all left out by edition 6, 8,942 valued by edition 7 (work_WRD7/notes/FEEDHOLE_FADES_20260714.tsv 3a56bcb155f72213).


# WORDS: the card (edition 7, the text kept)

Edition 7 (6 Oct 2026, WRD for the JUDGE lane, PAPER F258, board 1f2): edition 6 (CARD_WORDS_V6.md e9bafe398a2c51ab, its text kept below, every rule of it standing) with ONE change, rule 52b, ONE FID PER ROW (the JUDGE's ruling of 5 Oct 2026 23:5xZ under the owner's overnight leave, judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_OVERNIGHT_V1.md 5d8b7ef46c127ff0), and the Empty reasons and Flags lines of part 2 made complete (the JUDGE's line of 6 Oct 00:53:53Z, XDAY's J6). WHY the change: LEVELS edition 8 (prod_LEVELS_v8.py 77af5d261ecd6322) writes 'fid=<fid>' in the flags of its fire rows; the input builder inputs_WORDS_v5.py keeps LEVELS' fire rows whole (lv7(), line 194: no strip_fid there, as by_fid does for TN and Y2), so a word reading E1.disp_15m or E1.depth carried LEVELS' fid (rule 20) and rule 52 added its own: DB2's test 7024 (hb/DB2.txt 23:23:33Z, WORDS edition 5 on LEVELS 8, 20 Jul) found 1,093 rows with the fid twice (WHY-DRIVER-W, e.g. flags 'NO_RATE_BASE:AERO,...,fid=AAVE_1784506231,fid=AAVE_1784506231'), and the day driver stopped. WHERE the change is: in the producer (join(), the one place every fire row's flags are made), not in the input builder: it covers every input, and T1 tests it on planted rows.

Built as prod_WORDS_v6.py (= prod_WORDS_v5.py 477bee53293feee9 plus rule 52b in join() and its docstring; nothing else), tested with oracle_WORDS_v6.py (= oracle_WORDS_v5.py 8795a9ec04a48c02 plus the plant item prowflag: and rule 52b on a fire word's flags) and prove_WORDS_v8.py (= prove_WORDS_v7.py febc617bc73b2c59 plus prowflag:, the check of ONE fid per fire row and none on a market row, and two breaks of rule 52b) on EDGES_WORDS_V7.tsv (328 cases: V6's 322 and E323 to E328), settings SETTINGS_WORDS_V6.tsv (f11d9c6b6adc4fa8, unchanged). The input builder of a real day is inputs_WORDS_v5.py (f09e2adc69e7d1bc, unchanged); the day driver work_WRD/h6/drive_l0b_WORDS_v6.py (= drive_l0b_WORDS_v5.py 1a1e5a29c89d22ff with the producer's name changed, nothing else).

Sources, read only: the rulings above; CARD_WORDS_V6.md; hb/LV8.txt line 25 (LEVELS edition 8 writes fid=<fid> in its fire rows' flags); the fire id form of FID's package (fid=<fid> after the flags, one per fire row).


## 1. Purpose and meaning (edition 7)

As edition 6. A fire family's row holds ONE fid, its own fire's, whatever the rows it read carry; a market row holds none.


## 2. Inputs and outputs (edition 7)

**Inputs** as edition 6. LV7 is read from LEVELS edition 8 on every day built from 6 Oct 2026 (its fire rows carry fid=<fid> in their flags; edition 7's carried none): the input builder keeps those rows whole, so the fid reaches the word by rule 20 and rule 52b takes it off. A same-second pair (two fids at one coin and t) takes its LEVELS rows in the map's order (inputs_WORDS_v5.lv7 docstring): a row carrying the other fire's fid there is a STOP (rule 52b), never a silent swap. Measured before the change (read only, 6 Oct 00:29Z): LEVELS 8's E1.disp_15m and E1.depth rows carry the fid the map gives at 213 of 213 fires of 17 Sep and 115 of 115 of 20 Jul (same-second groups included), 0 another fire's, 0 none.

**Outputs** as edition 6; a fire family's flags hold 'fid=<fid>' once, its own fire's (rule 52b, then rule 52); a market row holds none.

- Empty reasons: NO_FADE, NO_PAY, NO_HEAT, NO_PLAN, NO_FIELD, NO_FIRE, NO_FILE, NOT_FILLED, FEW_VALUES, NOT_YET, UNDEFINED, HINDSIGHT, BAD_INPUT, NO_HISTORY, NO_WAVE, FEED_HOLE, NO_ROSTER, TRADES_HOLE, THIN_FEED, BOOK_HOLE, TOP_HOLE, ALL_COINS_EMPTY, STAMP_MISSING, BASELINE_HOLE, NO_ROWS, FLAT, LIST_SILENT
- Why each reason (edition 7: every reason WORDS writes; checked against prod_WORDS_v6.py, where the machine writes a reason itself, and against every row prod_WORDS_v6 wrote on 20 Jul and 17 Sep; any other reason of an input passes on unchanged, rule 5):
  - NO_FADE: no fade in the window (rule 33b, line 1097), or one side has none (rule 36, line 1066).
  - NO_PAY: the fade path never pays (rule 38, line 924). NO_HEAT: no heat before the first pay (rule 38, lines 929 and 935).
  - NO_PLAN: none of the 80 plans nets above 0 (rule 30, line 632).
  - NO_FIELD: the engine wrote no such field (rule 49, line 1161).
  - NO_FIRE: no row of a per-fire input for the fire (rule 46, line 1180), or no fire at e (rule 52, line 1458).
  - NO_FILE: a day without its engine list (rules 34 and 44, lines 1029 and 1115), a close with no row (line 649); and passed on: a fade with no path file (TRUTH_PATH), an input producer's file missing on a day (the input builder reads it as every minute end empty with this reason).
  - NOT_FILLED: the walk reached D-7 (rule 44, line 1133); a population or a percent level not filled before the record (rules 39 and 55, lines 1258 and 1282); and an input's, passed on.
  - FEW_VALUES: a population under 100 fires (rule 39, line 860); a norm under 5,040 values (rule 43, line 1236); a percent level with too few (rule 55, line 1294).
  - NOT_YET: a row known after the moment (rule 4, line 445); a clock not passed (rule 15, line 577).
  - UNDEFINED: a family with a rule the dialect cannot read, at every moment (rule 2, line 743); own_newlow above c = 0 (rule 50, line 641).
  - HINDSIGHT: a truth label read at the fire (rule 13, line 745).
  - BAD_INPUT: a value that is no decimal (rule 28, line 405); a norm of 0 (rule 43, line 1219); and passed on (a fire side that is empty with it).
  - NO_HISTORY: passed on from Y2 S10 (ff_done_stopped15_share: Y2 has no history before the day); the word DAY and its rows: 20 Jul 35 fires (210 rows), 17 Sep 11 fires (66 rows). On no Empty reasons line of CARD_WORDS_V6: added (case E326).
  - NO_WAVE: passed on from A4 S03 (min_since_wave: A4 saw no wave in its window); the words HOW-FRESH and HOW-FRESH-W and their rows: 20 Jul 69 fires (690 rows), 17 Sep 147 fires (1,470 rows). On no Empty reasons line of CARD_WORDS_V6: added (case E327).
  - FEED_HOLE: passed on from TRUTH_PATH or TRUTH_NET (a feed with a hole).
  - NO_ROSTER, TRADES_HOLE, THIN_FEED, BOOK_HOLE, TOP_HOLE, ALL_COINS_EMPTY: the basic producers' reasons, passed on by edition 4's families (edition 4's part 2 below).
  - NOT_DEFINED (line 1166) is raised for g_r60_sig, which no rule reads: never written.
  - Written on 17 Sep: NO_FILE 7,065 rows, FEW_VALUES 1,821, NOT_FILLED 1,812, NO_WAVE 1,470, NO_FIELD 670, NO_HEAT 447, NO_FIRE 240, NO_HISTORY 66, NO_PAY 55, NO_FADE 8, NO_PLAN 3; on 20 Jul: FEW_VALUES 1,285, NO_WAVE 690, NO_FIELD 379, NO_HEAT 261, NO_HISTORY 210, NO_FADE 12.
- Flags: PATH_LEFT_OUT, OFF_ROSTER, DUPLICATE_ROW, NO_RATE_BASE, USDC_MISSING, BAD_INPUT, BAD_ROW
- Why each flag (edition 7; every flag WORDS writes): PATH_LEFT_OUT:<n> is the machine's own (rule 33b: n fades left out of a share or a mean for want of a path); every other one is a flag of a row read, carried (rule 20): OFF_ROSTER:<coin> (a truth path row of a coin that left the roster; 17 Sep 3,636 rows: the 7-day result families and SIDETURN; on no Flags line of CARD_WORDS_V6: added, case E328), DUPLICATE_ROW:<coin> (20 Jul 6,012 rows), NO_RATE_BASE:<coin> (20 Jul 996 rows), USDC_MISSING, BAD_ROW and BAD_INPUT as a coin's reason (edition 4's part 2). 'fid=<fid>' is no flag code: it is the fire row's key (rules 52 and 52b).


## 3. Rule 52b (edition 7)

Rules 1 to 60 of edition 6 (with 11b, 20b, 39b and 50b) stand. One rule is added:

52b. ONE FID PER ROW (the JUDGE, 5 Oct 2026 23:5xZ, the owner's overnight leave): before rule 52 joins the fire's own 'fid=<fid>' to a fire family's flags, a 'fid=' among the flags of the rows read (rule 20; LEVELS edition 8 writes one on each of its fire rows) is taken off when it names the row's own fire, so the row holds the one fid WORDS writes; a 'fid=' that names another fire, or any 'fid=' on a MARKET row, refuses the machine with the row's flags (a STOP, never dropped silently). The order of the other flags is kept. In prod_WORDS_v6.py, join(), lines 770 to 779 (the body quoted):

    774    xs = [x for x in (fl or '').split(',') if x]
    775    other = [x for x in xs if x.startswith('fid=') and x != tag]
    776    if other:
    777        raise Refused('rule 52b: a row of %s carries %s from a row it read (flags %s)' % (tag or 'MARKET', ','.join(other), fl))   # M:r52b_another_fire_refused
    778    fl = ','.join(x for x in xs if not x.startswith('fid='))                               # M:r52b_its_own_fid_dropped
    779    return ','.join(x for x in (fl, tag) if x)                                             # M:r52_fid_joined_by_the_l0b_comma

The reading (oracle_WORDS_v6.py, fid52b()) applies the rule to a fire word's flags from the card alone: a fid= naming the fire dropped, one naming another fire (or any at a market word) REFUSED. The prover (prove_WORDS_v8.py) checks that a fire row holds exactly one fid= and a market row none (prove_WORDS_v7 took every fid= off before it compared the flags, so it could not see a second one). Where the rows of a real day hold no copied fid (LEVELS edition 7), prod_WORDS_v6 gives every row of prod_WORDS_v5 unchanged (part 5: 17 Sep and 20 Jul equal at every row).

## 4. Edge cases (edition 7: E323 to E328; edition 6's E170 to E322 and edition 5's N1 to N8 and E1 to E169 below stand)

The plant of each case is in EDGES_WORDS_V7.tsv (its grammar: oracle_WORDS_v6.py docstring, prowflag: added); every answer exact. The prover checks the fid of each fire row (one, its own) on every case.

| Case | Edge | The exact answers | Beside |
|---|---|---|---|
| E323 | WHY-DRIVER-W: the fire's LEVELS row E1.disp_15m carries NO_RATE_BASE:AERO and fid=F0 (LEVELS edition 8 writes the fire's id on its fire rows): the word carries NO_RATE_BASE:AERO, its row the ONE fid=F0 WORDS writes (rule 52b: a copied fid of its own fire dropped): QUIET-FLAT | WHY-DRIVER-W=QUIET_FLAT | flags NO_RATE_BASE:AERO; stale false; the break fid_kept fails it |
| E324 | WHY-DRIVER-W: the fire's LEVELS row E1.disp_15m carries fid=G1, the id of another fire (as a same-second pair read in the wrong order would): never dropped silently, the machine is refused (rule 52b) | WHY-DRIVER-W=REFUSED | the break fid_other_dropped fails it |
| E325 | WHY-DRIVER-W: the fire's LEVELS row E1.disp_15m carries NO_RATE_BASE:AERO and no fid (LEVELS edition 7's form): the word carries the flag, its row the one fid=F0, as prod_WORDS_v5 gave (rule 52b changes nothing there) | WHY-DRIVER-W=QUIET_FLAT | flags NO_RATE_BASE:AERO; stale false |
| E326 | DAY: the fire's Y2 S10 row is empty NO_HISTORY: the word is empty with Y2's reason, passed on unchanged (rule 5; 20 Jul wrote it at 35 fires, 17 Sep at 11) | DAY=EMPTY:NO_HISTORY | the Empty reasons line of edition 7 |
| E327 | HOW-FRESH: A4 S03 (min_since_wave) at the fire's minute is empty NO_WAVE: the word is empty with A4's reason, passed on unchanged (147 fires of 17 Sep, 69 of 20 Jul) | HOW-FRESH=EMPTY:NO_WAVE | the Empty reasons line of edition 7 |
| E328 | LONGBOOK: one long open at 0.5 whose TRUTH_PATH row carries OFF_ROSTER: the word carries the flag (rule 20; 17 Sep wrote OFF_ROSTER:ATOM on 3,636 rows): LONGS-OPEN-GREEN | LONGBOOK=LONGS_OPEN_GREEN | flags OFF_ROSTER; the Flags line of edition 7 |

## 5. Test cases (edition 7): the results (6 Oct 2026, runner jobs; logs work_WRD/JOB<id>.log)

- T4, the stamps, and the fire id form (jobs 7046 and 7047, prod_WORDS_v6 as its draft 8f13667fee772831, installed byte for byte, by drive_l0b_WORDS_v6.py t45, LEVELS edition 8 in place: 17 Sep LEVELS.tsv.gz 94eacf8b7632b331, 20 Jul sealed 3f3b9d3cb82a2293): every row through stamp_rows: 17 Sep 193,569 rows, 20 Jul 168,775; 0 refused; the fire id form (one fid= on a fire row, none on a market row) 0 rows wrong on each day. WORDS edition 5 on LEVELS 8 gave 1,093 rows wrong on 20 Jul (DB2's test 7024).
- T5, the same bytes (jobs 7046 and 7047): day() twice: 17 Sep 5ce8db8d6b4ce840, 20 Jul 90412d48ec6fb0fd: the same digests prod_WORDS_v5 (card edition 6) recorded on LEVELS edition 7 (prove_WORDS_v2.digest: every row's 7 fields of every name).
- prod_WORDS_v6 against prod_WORDS_v5, every row (read only, 6 Oct 01:36Z): 17 Sep, the rows of job 7046 (runs/WORDS5_20260917_8f13667fee772831_t45.pkl.gz 4f667e152ea3b00e) written as l0b_write_v1 writes them, against the built part ${DATA_DRIVE}/volat_l0b/20260917/WORDS.tsv.gz 4f809e1b078d8aca (prod_WORDS_v5 on LEVELS 7): 193,569 and 193,569 rows, 0 rows differ in any of the 8 fields; 20 Jul, the rows of job 7047 (974453576f600a05) against prod_WORDS_v5's build rows (runs/WORDS5_20260720_477bee53293feee9_build.pkl.gz, written as the part 241e535e133a8ee1): 168,775 and 168,775, 0 differ. prod_WORDS_v5's T3 (card edition 6: 0 differences on both days) therefore carries to these rows; T3 of prod_WORDS_v6 against oracle_WORDS_v6 follows as its own line.
- The reading on the new cases (6 Oct 01:3xZ and 01:4xZ, in the shell): oracle_WORDS_v6.py gives the hand answers of E323 to E328 (6 of 6).
- T2, T1 and the breaks: jobs 7056 (T2: edges_check_v14 --selftest on this card's part 4 and lines, EDGES_WORDS_V7 328 cases, oracle_WORDS_v6), 7057 (T1: the 328 cases through prod_WORDS_v6 by prove_WORDS_v8), 7058 to 7064 (the 21 breaks: edition 6's 19 and fid_kept and fid_other_dropped of rule 52b, each patched into the producer and run on the cases of the new families: each must fail).


# WORDS: the card (edition 6, the text kept)

Edition 6 (5 Oct 2026, WRD for the JUDGE lane, PAPER F258): edition 5 (CARD_WORDS_V5.md 7182e9c437a81e57, its text kept below) with the owner's WORDS ruling of 5 Oct 2026 (judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_WORDS_V1.md 8f355683a386ff06): the 5 shared pieces (FIRES, BOOK, QC, Q, SWINGS), the 37 families (three of them in both tables: REFIRE, WHY-SCOPE and HOW-FRESH; the E1_WHY_LABELS_V1 ones named <FAMILY>-W, and WHY-DRIVER of E1_WHY_LABELS_V1 as WHY-DRIVER-W), the new family NEWS, the floors (41 of the owner's numbers kept, 9 restored with their percent rule beside switched off, 17 percent rules re-measured on the 14 days before D, never the old record's value). Rules 1 to 30 of edition 5 stand; rules 31 to 60 are new, with 11b, 20b, 39b and 50b added after the first T3 (part 3, end). The clock (board 1j, OWNER_RULINGS_20261005_CLOCK_V1.md 4746a192316f94e1, METRIC_CLOCK_FIFTHS_V1): the market families at every minute end, the fire families at each fire; WORDS has no fifths of its own (its QC and Q fifths are cut on the fires of the 14 days before D, the fires base the ruling names). Built as prod_WORDS_v5.py, tested with oracle_WORDS_v5.py and prove_WORDS_v7.py on EDGES_WORDS_V6.tsv (322 cases), settings SETTINGS_WORDS_V6.tsv (f11d9c6b6adc4fa8; SETTINGS_WORDS_V5.tsv e605860034245921 is its first draft, read by no producer). The input builder of a real day is inputs_WORDS_v5.py and its day driver drive_l0b_WORDS_v5.py (work_WRD/h5, part 2).

Sources, read only: the ruling above; WORD_FAMILIES_TO_RULE_V2.md (2d6f4a3110158b5e); CARD_QC_V1, CARD_OUTCOME_V1, CARD_NEWLOW_V1, CARD_SIDE_V4 (lane WI); CARD_Y3_V9 (Y3 S22 to S26), CARD_C1_V7 (C1 S25), CARD_Y2_V7 (Y2 S10), CARD_TRUTH_PATH_V1, CARD_TRUTH_NET (the 80 plans, SETTINGS_TRUTH_NET_V1), CARD_LEVELS_V8 (the fires-base fifths E1.disp_15m and E1.depth), CARD_Z1 and CARD_Z2 (S12, S04, S05); testbed/e1_market_weather/E1_LABELS_V2.tsv, E1_WHY_LABELS_V1.tsv, E1_LABEL_DIALS_V2.json (e869d81d911e965b, read, never edited), E1_WHY_DIALS_V1.json, E1_MEASURES_V2.tsv (187b040cbbb3e0e9); registers/WORDS_NEWS_LABELS_V1.tsv (80ebf553e9484caf) and WORDS_NEWS_DIALS_V1.json (419c291f84e0c502), the NEWS table and its floor as the owner ruled them (11:53Z). Never the old record or the old labels code.

## 1. Purpose and meaning (edition 6)

**What it is.** As edition 5: a word is the owner's name for a state; a family is the owner's list of rules, its word the label of the first rule that holds. Edition 6 reads 48 families: the 7 of edition 5 and 41 new. Three kinds: a market family (14: the 7 of edition 5 and NEWS, MKT-1D, MKT-7D, MKT-14D, MKTTURN, CONTEXT-DAYS, MOVING; PATH-FUEL and PATH-BTCTURN are its two truth labels, as edition 5 reads them) at each of the 1,440 minute ends; a fire word (29 families, one row per fire, as of the fire's t); a fire truth label (5 families: EXIT, SHAPE, SEQUENCE, BESTPLAN, PATH-BTC: what the fire's next 240 minutes did, as of e + 240 min, never a word at the fire).

**What it is used for.** At a fire: what kind of alarm it was (TRIGGER, TREND, ALARM-KIND, REFIRE, CROWD, PACE, SESSION, PERIOD, HYGIENE), how our own fades are doing now (OURBOOK, STREAK, the six RESULT, SIDEPAY, SIDETURN, LONGBOOK, SHORTBOOK, DAY), why the price moved and how far the move is spent (WHY-DRIVER-W, WHY-SCOPE, HOW-FRESH, each with its E1_WHY twin), and the market around it (NEWS, MKT, MOVING). After it, for grading only: EXIT, SHAPE, SEQUENCE, BESTPLAN, PATH-BTC.

**How to read it.** A word, or empty with its reason (the reading met an empty input: rule 5; never the else word). A fire row is keyed by its coin, its t and its fire id: 'fid=<fid>' in its flags (THE FIRE ID FORM). A family's '.nums' row holds every number its word read; each variant the owner ruled beside is a row of its own, '<family>.<variant>_off', switched off (no reader takes it).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)










**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings** (registers/SETTINGS_WORDS_V6.tsv, f11d9c6b6adc4fa8): one row per family (its table, its family name in the table, the names it maps to a producer's setting, its scope, its variants beside), one per rule (its order, its label, the sha16 of the table's text, the ruled text when the owner ruled one, a variant's own text), one per floor (rules 53 to 55), the row CODES and PLANTED (edition 5). The families of edition 6, in the order the machine reads them (a family read by lab() above its reader):

| Family | Scope | Table | Its rules, in order (the owner's labels) | Names read (name=producer.setting) | Beside, switched off |
|---|---|---|---|---|---|
| FUEL | market | E1_LABELS_V2 | SHORT-SQUEEZE, LONG-FLUSH, NO-FUEL, FUEL-SOME | short_liq_60s=A1.S13 long_liq_60s=A1.S12 wave_min_15m=A4.S01 | nostate_off only |
| PATH-FUEL | market (truth label) | E1_LABELS_V2 | FUEL-GONE-{c}, FLUSH-GONE-{c}, FUEL-NA | short_liq_60s=A1.S13 long_liq_60s=A1.S12 wave_min_15m=A4.S01 | nostate_off only |
| BTC | market | E1_LABELS_V2 | BTC-UP-ALL, BTC-DOWN-ALL, BTC-BOUNCE, BTC-PULLBACK, BTC-MIXED | btc_15m=C1.S16 btc_30m=C1.S17 btc_1h=C1.S18 btc_3h=C1.S19 btc_6h=C1.S20 btc_day=C1.S21 | nostate_off only |
| EXTREME | market | E1_LABELS_V2 | EXTREME-UP, EXTREME-DOWN, NOT-EXTREME | btc_15m=C1.S16 btc_30m=C1.S17 btc_1h=C1.S18 btc_3h=C1.S19 btc_6h=C1.S20 btc_day=C1.S21 | nostate_off only |
| PATH-BTCTURN | market (truth label) | E1_LABELS_V2 | BTC-TURNED-DOWN-{c}, BTC-TURNED-UP-{c}, BTC-NO-TURN | btc_15m=C1.S16 btc_30m=C1.S17 btc_1h=C1.S18 btc_3h=C1.S19 btc_6h=C1.S20 btc_day=C1.S21 | nostate_off only |
| HOW-BIG | market | E1_LABELS_V2 | EXTREME, LARGE, NORMAL, SMALL | dial_15m=C7.S04 | nostate_off only |
| CONTEXT-HOURS | market | E1_LABELS_V2 | UPTREND-HOURS, DOWNTREND-HOURS, RANGE-HOURS | btc_3h=C1.S19 btc_6h=C1.S20 er_3h_signed=C4.S09 | nostate_off only |
| NEWS | market | WORDS_NEWS_V1 | MACRO-PRINT-15M, NEWS-BURST-15M, NO-NEWS | news_print_15m=Z1.S12 news_burst_z=Z2.S04 (its reason from Z2.S05) | fifth_off |
| MKT-1D | market | E1_LABELS_V2 | BTC-1D-NO-DATA, BTC-1D-UP, BTC-1D-DOWN, BTC-1D-FLAT | btc_chg_1d=WM.S01 | nostate_off only |
| MKT-7D | market | E1_LABELS_V2 | BTC-7D-NO-DATA, BTC-7D-UP, BTC-7D-DOWN, BTC-7D-FLAT | btc_chg_7d=WM.S02 | nostate_off only |
| MKT-14D | market | E1_LABELS_V2 | BTC-14D-NO-DATA, BTC-14D-UP, BTC-14D-DOWN, BTC-14D-FLAT | btc_chg_14d=WM.S03 | nostate_off only |
| MKTTURN | market | E1_LABELS_V2 | BTC-WEEK-DAY-NO-DATA, BTC-WEEKUP-DAYDOWN, BTC-WEEKDOWN-DAYUP, BTC-WEEK-DAY-SAME, BTC-WEEK-DAY-NONE | btc_chg_1d=WM.S01 btc_chg_7d=WM.S02 | nostate_off only |
| CONTEXT-DAYS | market | E1_LABELS_V2 | UPTREND-DAYS, DOWNTREND-DAYS, RANGE-DAYS | none (lab() only) | nostate_off only |
| MOVING | market | E1_LABELS_V2 | MOVING-NO-DATA, MOVING-CALM, MOVING-WILD, MOVING-NORMAL | move_range_1h_x7d=WM.S04 | firenorm_off |
| SESSION | fire | E1_LABELS_V2 | SESSION-{s}, SESSION-UNKNOWN | session=WF.S01 | utc_off |
| PERIOD | fire | E1_LABELS_V2 | {s}, PERIOD-UNKNOWN | period=WF.S02 | nostate_off only |
| TRIGGER | fire | E1_LABELS_V2 | BAND-{s}, BAND-UNKNOWN | g_band_official=WF.S03 | nostate_off only |
| TREND | fire | E1_LABELS_V2 | TREND-{s}, TREND-UNKNOWN | g_trend=WF.S04 | flow_off, l15_off |
| HYGIENE | fire | E1_LABELS_V2 | WINDOW-NOT-FILLED, WORDS-ABSENT-MANY, CLEAN-ROW | filled=WF.S05 | nostate_off only |
| ALARM-KIND | fire | E1_LABELS_V2 | BURST, DRIFT | g_ret_60s=C1F.S25 g_ret_60s_engine=C1F.S25.engine_off g_r60_sig=WF.S06 | pct_off, engine_off |
| REFIRE | fire | E1_LABELS_V2 | REFIRE, FRESH-COIN | ff_same_coin_60m=Y3.S22 | present_off |
| REFIRE-W | fire | E1_WHY_LABELS_V1 | RE-FIRE, FRESH | g_refire_n45=Y3.S23 | present_off |
| CROWD | fire | E1_LABELS_V2 | CROWDED, CROWD-MID | crowd_30m_n=Y3.S24 | present_off, learn_off |
| PACE | fire | E1_LABELS_V2 | MANY-FIRES-NOW, FIRST-AFTER-QUIET, PACE-MID | ff_fires_30m=Y3.S25 ff_fires_60m=Y3.S26 | present_off, learn_off |
| DAY | fire | E1_LABELS_V2 | DAY-BLEEDING, DAY-PAYING, DAY-MIXED | ff_done_stopped15_share=Y2.S10 | pct_off, learn_off |
| OURBOOK | fire | E1_LABELS_V2 | BOOK-EMPTY, BOOK-GREEN, BOOK-BLEEDING, BOOK-MIXED | ff_open_n=WB.S01 ff_open_in_profit_share=WB.S02 | learn_off |
| STREAK | fire | E1_LABELS_V2 | STREAK-FAILED-3, STREAK-OK | ff_streak_failed_any=WB.S03 | touch_off |
| LONGRESULT-4H | fire | E1_LABELS_V2 | LONGS-4H-THIN, LONGS-4H-FADE-PAYS, LONGS-4H-RIDE-PAYS, LONGS-4H-NEITHER | res_long_n_4h=WB.S04 res_long_mean_4h=WB.S05 | closed_off |
| LONGRESULT-1D | fire | E1_LABELS_V2 | LONGS-1D-THIN, LONGS-1D-FADE-PAYS, LONGS-1D-RIDE-PAYS, LONGS-1D-NEITHER | res_long_n_1d=WB.S06 res_long_mean_1d=WB.S07 | closed_off |
| LONGRESULT-7D | fire | E1_LABELS_V2 | LONGS-7D-THIN, LONGS-7D-FADE-PAYS, LONGS-7D-RIDE-PAYS, LONGS-7D-NEITHER | res_long_n_7d=WB.S08 res_long_mean_7d=WB.S09 | closed_off |
| SHORTRESULT-4H | fire | E1_LABELS_V2 | SHORTS-4H-THIN, SHORTS-4H-FADE-PAYS, SHORTS-4H-RIDE-PAYS, SHORTS-4H-NEITHER | res_short_n_4h=WB.S10 res_short_mean_4h=WB.S11 | closed_off |
| SHORTRESULT-1D | fire | E1_LABELS_V2 | SHORTS-1D-THIN, SHORTS-1D-FADE-PAYS, SHORTS-1D-RIDE-PAYS, SHORTS-1D-NEITHER | res_short_n_1d=WB.S12 res_short_mean_1d=WB.S13 | closed_off |
| SHORTRESULT-7D | fire | E1_LABELS_V2 | SHORTS-7D-THIN, SHORTS-7D-FADE-PAYS, SHORTS-7D-RIDE-PAYS, SHORTS-7D-NEITHER | res_short_n_7d=WB.S14 res_short_mean_7d=WB.S15 | closed_off |
| SIDEPAY-1D | fire | E1_LABELS_V2 | SIDES-1D-THIN, LONGS-LEAD-1D, SHORTS-LEAD-1D, SIDES-EVEN-1D | res_long_n_1d=WB.S06 res_short_n_1d=WB.S12 gap_1d=WB.S16 | closed_off |
| SIDEPAY-7D | fire | E1_LABELS_V2 | SIDES-7D-THIN, LONGS-LEAD-7D, SHORTS-LEAD-7D, SIDES-EVEN-7D | res_long_n_7d=WB.S08 res_short_n_7d=WB.S14 gap_7d=WB.S17 | closed_off |
| SIDETURN | fire | E1_LABELS_V2 | SIDE-TURN-THIN, SIDE-TURNING, SIDE-STEADY | res_long_n_1d=WB.S06 res_short_n_1d=WB.S12 res_long_n_7d=WB.S08 res_short_n_7d=WB.S14 gap_1d=WB.S16 gap_7d=WB.S17 | closed_off |
| LONGBOOK | fire | E1_LABELS_V2 | LONGS-NONE-OPEN, LONGS-OPEN-GREEN, LONGS-OPEN-UNDERWATER, LONGS-OPEN-MIXED | open_long_n=WB.S18 open_long_mean=WB.S19 open_long_green=WB.S20 | nostate_off only |
| SHORTBOOK | fire | E1_LABELS_V2 | SHORTS-NONE-OPEN, SHORTS-OPEN-GREEN, SHORTS-OPEN-UNDERWATER, SHORTS-OPEN-MIXED | open_short_n=WB.S21 open_short_mean=WB.S22 open_short_green=WB.S23 | nostate_off only |
| WHY-DRIVER-W | fire | E1_WHY_LABELS_V1 | NEWS-SHOCK, CASCADE-DOWN, SQUEEZE-UP, CASCADE-DOWN-MILD, SQUEEZE-UP-MILD, TREND-SELLING, TREND-BUYING, TREND-SELLING-MILD, TREND-BUYING-MILD, ALT-MOVE, AIR-POCKET, CHOP, QUIET-FLAT | long_liq_60s=A1.S12 short_liq_60s=A1.S13 wave_min_15m=A4.S01 btc_15m=C1.S16 btc_30m=C1.S17 btc_1h=C1.S18 disp_15m=LV7.E1.disp_15m alt_excess_1h=C2.S08 dial_5m=C7.S02 depth=LV7.E1.depth liq_latch=D5.S01 dial_15m=C7.S04 | nostate_off only |
| WHY-SCOPE | fire | E1_LABELS_V2 | ALT-ROTATION, MARKET-WIDE, BTC-LED, THIS-COIN-ALONE | disp_15m=LV7.E1.disp_15m alt_excess_1h=C2.S08 part_dn_1h=C5.S06 part_up_1h=C5.S05 share_near_btc=C2.S09 btc_15m=C1.S16 side=SIDE.S01 | pct_off |
| WHY-SCOPE-W | fire | E1_WHY_LABELS_V1 | ALT-ROTATION, MARKET-WIDE, BTC-LED, THIS-COIN-ALONE | disp_15m=LV7.E1.disp_15m alt_excess_1h=C2.S08 part_dn_1h=C5.S06 part_up_1h=C5.S05 share_near_btc=C2.S09 btc_15m=C1.S16 up=SIDE.S02 | nostate_off only |
| HOW-FRESH | fire | E1_LABELS_V2 | STARTING, FLOW-RUNNING, PRICE-RUNNING, DONE, PAUSED | min_since_wave=A4.S03 wave_min_15m=A4.S01 long_liq_60s=A1.S12 short_liq_60s=A1.S13 btc_15m=C1.S16 side=SIDE.S01 | nostate_off only |
| HOW-FRESH-W | fire | E1_WHY_LABELS_V1 | STARTING, FLOW-RUNNING, PRICE-RUNNING, DONE, PAUSED | min_since_wave=A4.S03 wave_min_15m=A4.S01 long_liq_60s=A1.S12 short_liq_60s=A1.S13 btc_15m=C1.S16 up=SIDE.S02 own_newlow=WN.S00 | nostate_off only |
| EXIT | fire (truth label) | E1_LABELS_V2 | FAST-EXIT-WINS, HOLD-WINS, NEITHER | giveback=WS.S03 pay1_min=WS.S06 close240=WS.S01 | pct_off, learn_off |
| SHAPE | fire (truth label) | E1_LABELS_V2 | ONE-WAY, CHOPPY, SHAPE-MID | n_swings=WS.S04 | pct_off, learn_off |
| SEQUENCE | fire (truth label) | E1_LABELS_V2 | PAID-THEN-RUN-OVER, RUN-OVER-FIRST, CLEAN | pay1=WS.S05 maxheat=WS.S07 maxheat_min=WS.S08 pay1_min=WS.S06 heat_b4=WS.S09 | pct_off, learn_off |
| BESTPLAN | fire (truth label) | E1_LABELS_V2 | BEST-{s}, BEST-UNKNOWN | best_plan=TN.S00 | nostate_off only |
| PATH-BTC | fire (truth label) | E1_LABELS_V2 | BTC-HELD, BTC-FLIPPED, BTC-MOVED | btc_15m=C1.S16 btc_30m=C1.S17 btc_1h=C1.S18 btc_3h=C1.S19 btc_6h=C1.S20 btc_day=C1.S21 drift=WD.S01 | sum_off |

Each family also has its no-state word beside ('.nostate_off', rule 5). A ruled text read in place of the table's (rule 56): ALARM-KIND/BURST: abs(v('g_ret_60s')) >= d('alarm_burst_ret').

**The floors** (rules 53 to 58; one row per dial of the three dials files: 87 rows; RULED 61, RESTORED 9, PERCENT 17):

| Dial | Table | Kind | The owner's number | The percent rule (base) | Its measure |
|---|---|---|---|---|---|
| air_range_pct | E1_LABELS_V2 | RULED | 0.6 | none | none named |
| alarm_burst_ret | E1_LABELS_V2 | RESTORED | 0.0025 | ABS-TOP 30 percent (fires) | g_ret_60s=C1F.S25 |
| alarm_burst_sig | E1_LABELS_V2 | RESTORED | 200 | ABS-TOP 30 percent (fires) | g_r60_sig=WF.S06 |
| alt_lag_pts | E1_LABELS_V2 | PERCENT | none: the level of the rule | ABS-TOP 20 percent (minutes) | none named |
| alt_move_pts | E1_LABELS_V2 | RULED | 0.5 | none | none named |
| big_extreme | E1_LABELS_V2 | RULED | 1.2 | none | none named |
| big_large | E1_LABELS_V2 | RULED | 0.6 | none | none named |
| big_normal | E1_LABELS_V2 | RULED | 0.3 | none | none named |
| book_bleed_share | E1_LABELS_V2 | RULED | 0.4 | none | none named |
| book_green_share | E1_LABELS_V2 | RULED | 0.6 | none | none named |
| btc_14d_pct | E1_LABELS_V2 | RULED | 5 | none | none named |
| btc_1d_pct | E1_LABELS_V2 | RULED | 1 | none | none named |
| btc_7d_pct | E1_LABELS_V2 | RULED | 3 | none | none named |
| btc_all_day | E1_LABELS_V2 | PERCENT | none: the level of the rule | ABS-TOP 25 percent (minutes) | btc_day=C1.S21 |
| chop_range_pct | E1_LABELS_V2 | RESTORED | 0.3 | TOP 25 percent (minutes) | dial_15m=C7.S04 |
| close240_pp | E1_LABELS_V2 | RULED | 0.5 | none | none named |
| context_hours_pct | E1_LABELS_V2 | RULED | 1.0 | none | none named |
| crowd_n | E1_LABELS_V2 | PERCENT | none: the level of the rule | TOP 20 percent (fires) | crowd_30m_n=Y3.S24 |
| day_bleed_share | E1_LABELS_V2 | RULED | 0.5 | none | none named |
| day_pay_share | E1_LABELS_V2 | RESTORED | 0.25 | BOTTOM 30 percent (fires) | ff_done_stopped15_share=Y2.S10 |
| disp_hi | E1_LABELS_V2 | PERCENT | none: the level of the rule | TOP 20 percent (fires) | none named |
| disp_lo | E1_LABELS_V2 | PERCENT | none: the level of the rule | BOTTOM 20 percent (fires) | none named |
| extreme_6h | E1_LABELS_V2 | PERCENT | none: the level of the rule | ABS-TOP 5 percent (minutes) | btc_6h=C1.S20 |
| extreme_day | E1_LABELS_V2 | PERCENT | none: the level of the rule | ABS-TOP 5 percent (minutes) | btc_day=C1.S21 |
| fresh_btc_pct | E1_LABELS_V2 | RULED | 0.10 | none | none named |
| fresh_done_min | E1_LABELS_V2 | RULED | 5 | none | none named |
| fresh_newlow_min | E1_LABELS_V2 | RULED | 3 | none | none named |
| funding_near_min | E1_LABELS_V2 | RULED | 15 | none | none named |
| gap_lead_1d | E1_LABELS_V2 | PERCENT | none: the level of the rule | ABS-TOP 30 percent (fires) | gap_1d=WB.S16 |
| gap_lead_7d | E1_LABELS_V2 | PERCENT | none: the level of the rule | ABS-TOP 30 percent (fires) | gap_7d=WB.S17 |
| giveback_pp | E1_LABELS_V2 | RESTORED | 0.5 | TOP 30 percent (fires) | giveback=WS.S03 |
| giveback_small_pp | E1_LABELS_V2 | RULED | 0.2 | none | none named |
| heat_b4_pp | E1_LABELS_V2 | RULED | -0.5 | none | none named |
| hot_dial_2h | E1_LABELS_V2 | PERCENT | none: the level of the rule | TOP 10 percent (minutes) | none named |
| hot_heat | E1_LABELS_V2 | PERCENT | none: the level of the rule | TOP 10 percent (minutes) | none named |
| liq_extreme_usd | E1_LABELS_V2 | RULED | 1000000 | none | none named |
| liq_mild_usd | E1_LABELS_V2 | RULED | 50000 | none | none named |
| liq_strong_usd | E1_LABELS_V2 | RULED | 250000 | none | none named |
| maxheat_deep_pp | E1_LABELS_V2 | RESTORED | -1.0 | BOTTOM 25 percent (fires) | maxheat=WS.S07 |
| moving_calm | E1_LABELS_V2 | RULED | 0.7 | none | none named |
| moving_wild | E1_LABELS_V2 | RULED | 1.5 | none | none named |
| open_green_share | E1_LABELS_V2 | RULED | 0.6 | none | none named |
| open_underwater_share | E1_LABELS_V2 | RULED | 0.4 | none | none named |
| pace_many | E1_LABELS_V2 | PERCENT | none: the level of the rule | TOP 20 percent (fires) | ff_fires_30m=Y3.S25 |
| pay1_fast_min | E1_LABELS_V2 | RESTORED | 30 | BOTTOM 30 percent (fires) | pay1_min=WS.S06 |
| pay1_pp | E1_LABELS_V2 | RULED | 0.3 | none | none named |
| pos_bottom | E1_LABELS_V2 | RULED | 0.1 | none | none named |
| pos_top | E1_LABELS_V2 | RULED | 0.9 | none | none named |
| pos_z | E1_LABELS_V2 | RULED | 1.0 | none | none named |
| quiet_dial_2h | E1_LABELS_V2 | PERCENT | none: the level of the rule | BOTTOM 20 percent (minutes) | none named |
| refire_60m | E1_LABELS_V2 | RULED | 1 | none | none named |
| res_fade_pays | E1_LABELS_V2 | RULED | 0.2 | none | none named |
| res_min_n | E1_LABELS_V2 | RULED | 8 | none | none named |
| res_ride_pays | E1_LABELS_V2 | RULED | -0.38 | none | none named |
| scope_near_btc | E1_LABELS_V2 | RESTORED | 0.85 | TOP 25 percent (minutes) | share_near_btc=C2.S09 |
| scope_wide_share | E1_LABELS_V2 | RULED | 0.30 | none | none named |
| streak_failed | E1_LABELS_V2 | RULED | 3 | none | none named |
| swings_few | E1_LABELS_V2 | RULED | 1 | none | none named |
| swings_many | E1_LABELS_V2 | RESTORED | 4 | TOP 25 percent (fires) | n_swings=WS.S04 |
| taker_high | E1_LABELS_V2 | PERCENT | none: the level of the rule | TOP 20 percent (fires) | none named |
| taker_low | E1_LABELS_V2 | PERCENT | none: the level of the rule | BOTTOM 20 percent (fires) | none named |
| thick_z | E1_LABELS_V2 | RULED | -1.0 | none | none named |
| thin_z | E1_LABELS_V2 | RULED | 1.0 | none | none named |
| trend_push_15m | E1_LABELS_V2 | RULED | 0.30 | none | none named |
| trend_push_1h | E1_LABELS_V2 | RULED | 0.50 | none | none named |
| whale_high | E1_LABELS_V2 | PERCENT | none: the level of the rule | TOP 20 percent (fires) | none named |
| whale_low | E1_LABELS_V2 | PERCENT | none: the level of the rule | BOTTOM 20 percent (fires) | none named |
| news_burst_z | WORDS_NEWS_V1 | RULED | 3 | none | none named |
| air_range_pct | E1_WHY_LABELS_V1 | RULED | 0.6 | none | none named |
| alarm_burst_ret | E1_WHY_LABELS_V1 | RULED | 0.0025 | none | none named |
| alarm_burst_sig | E1_WHY_LABELS_V1 | RULED | 200 | none | none named |
| alt_move_pts | E1_WHY_LABELS_V1 | RULED | 0.5 | none | none named |
| big_extreme | E1_WHY_LABELS_V1 | RULED | 1.2 | none | none named |
| big_large | E1_WHY_LABELS_V1 | RULED | 0.6 | none | none named |
| big_normal | E1_WHY_LABELS_V1 | RULED | 0.3 | none | none named |
| chop_range_pct | E1_WHY_LABELS_V1 | RULED | 0.3 | none | none named |
| context_hours_pct | E1_WHY_LABELS_V1 | RULED | 1.0 | none | none named |
| fresh_btc_pct | E1_WHY_LABELS_V1 | RULED | 0.1 | none | none named |
| fresh_done_min | E1_WHY_LABELS_V1 | RULED | 5 | none | none named |
| fresh_newlow_min | E1_WHY_LABELS_V1 | RULED | 3 | none | none named |
| liq_mild_usd | E1_WHY_LABELS_V1 | RULED | 50000 | none | none named |
| liq_strong_usd | E1_WHY_LABELS_V1 | RULED | 250000 | none | none named |
| pos_z | E1_WHY_LABELS_V1 | RULED | 1.0 | none | none named |
| scope_near_btc | E1_WHY_LABELS_V1 | RULED | 0.85 | none | none named |
| scope_wide_share | E1_WHY_LABELS_V1 | RULED | 0.4 | none | none named |
| trend_push_15m | E1_WHY_LABELS_V1 | RULED | 0.3 | none | none named |
| trend_push_1h | E1_WHY_LABELS_V1 | RULED | 0.5 | none | none named |

## 2. Inputs and outputs (edition 6)

**Inputs**, for a day D, as arguments (STEP2 skill 5; the machine computes no input of edition 6 itself: a fire input missing from the arguments stops it). Edition 5's inputs stand (part 2 of edition 5 below: A1, A4, C1, C4, C7, LEVELS edition 2's scales, COLS, at). Edition 6 adds:

| Input | What | Days |
|---|---|---|
| FIRES | {d: ({'has', 'fires'}, manifest)}: the day's engine list holds a file (has) and its fires (the FIRES piece, rule 31): fid, coin, t, trigger_type, the engine fields l1.regime_v2, flow.regime, l15.state, flow.ret_60s as the engine wrote them (absent kept absent) | D-21 to D (the 7-day windows and the walk of rule 44 reach D-7; the populations' days reach D-21) |
| SIDE | prod_SIDE_v1 S01 (the fire's side, LONG or SHORT) and S02 (up: 1 for a SHORT fire, 0 for a LONG) by fid | as FIRES |
| TP | prod_TRUTH_PATH_v1 S01 (the entry) and S03 (the 240-minute fade path, a Path of exact integers) by fid | as FIRES, for every day whose fires a reading values |
| Y3 | prod_Y3_v4 S22 to S26 and their '.present_off' rows by fid (REFIRE, REFIRE-W, CROWD, PACE) | D (and each population day) |
| Y2 | prod_Y2_v4 S10 (ff_done_stopped15_share, DAY) by fid | D |
| C1F | prod_C1_v3 S25 (g_ret_60s: the coin's mid return over the 60 s ending at t, a fraction) and S25.engine_off (the engine's flow.ret_60s) at each fire, by fid | D |
| LV7 | LEVELS edition 7's fires-base fifths E1.disp_15m and E1.depth of each fire (read as LEVELS wrote them: a fifth, no scale read here) by fid | D |
| TN | prod_TRUTH_NET S01 to S80 (the net of each of the 80 plans on the fire) by fid | D |
| CL | each coin's C13 S05 (the mid of the top of book in force at a minute end, C1's rules: CARD_NEWLOW_V1 rule 2) by minute end | D, with the last minute ends of D-1 |
| C2, C5, D5, Z1, Z2 | C2 S08 (alt_excess_1h), S09 (share_near_btc); C5 S05 (part_up_1h), S06 (part_dn_1h); D5 S01 (liq_latch); Z1 S12 (a print in [u - 15 min, u]); Z2 S04 (burst_z), S05 (its status) at the minute ends | D; D-14 to D-1 for the scales of the names read by f() (Z1: D only) |
| C1 S16, C7 S06 | the market pieces' rows (rules 42 and 43): C1 S16 at u and every 15 min before, C7 S06 of the 7 days before D | D-14 to D; D-7 to D |
| POP | {d: (columns(d), manifest)}: the population columns of each day d of the 14 before D (rule 60) | D-14 to D-1 |

The fid=<fid> of a per-fire input row is its key: the input builder takes it off the row's flags, and a word carries its own fire's id once (rule 52). The day builder of a real day is inputs_WORDS_v5.py (its docstring names the file of each input: the l0b files of the input producers, read back exactly; the keeps of this package for FIRES, SIDE, TP, Y3, C1F and the BTC rows of C1 and C4, A1's market rows and C7's days), and its driver drive_l0b_WORDS_v5.py.

**Outputs.** As edition 5 for the market families (one row per minute end, MARKET). A fire family: one row per fire of D (day(D)), its who the fire's coin, its as_of the fire's t for a word and e + 240 min for a truth label, its flags holding 'fid=<fid>' (joined to the rule's own flags by a comma, the l0b form). Per family F: F, 'F.nums', 'F.nostate_off', 'F/<label>' per rule, 'F.<variant>_off' per variant of the settings. at(e, coin, fid): the market words at the last full minute of e, and the fire families of the fire named by fid (else the coin's fire at e exactly; none: empty NO_FIRE); a fire truth label empty HINDSIGHT. columns(D): the per-fire values of the population columns of D (rule 60).

- Empty reasons: NO_FADE, NO_PAY, NO_HEAT, NO_PLAN, NO_FIELD, NO_FIRE, FEED_HOLE
- The reasons of edition 6: NO_FADE (no fade in the window, rule 33b), NO_PAY and NO_HEAT (SWINGS, rule 38), NO_PLAN (no plan nets above 0, rule 30), NO_FIELD (the engine wrote no such field, rule 49), NO_FIRE (no row of a per-fire input for the fire, or no fire at e), FEED_HOLE (TRUTH_PATH's reason for a path whose feed has a hole, passed on); every reason of an input passes on unchanged (Y2's NO_HISTORY, TRUTH_PATH's NO_FILE among them). NOT_DEFINED (g_r60_sig) is read by no rule.
- Flags: PATH_LEFT_OUT
- PATH_LEFT_OUT:<n> is edition 6's flag: n fades of a window left out of a share or a mean for want of a path (rule 33b). The flags of the rows read pass on as edition 5 says (rule 20).

## 3. Rules 31 to 60 (edition 6)

Each line is a requirement; its ruling in brackets. Rules 1 to 30 (edition 5, below) stand for every family. The 5 pieces (31 to 44), the per-fire inputs and the facts (45 to 50), the fire layer (51, 52), the floors (53 to 59), the populations (60).

31. FIRES [ruling, piece FIRES: ruling 1 A, CARD_Y3_V4 rule 1]: the fires of a day are the engine's recorded CUSUM EXHAUSTION triggers (trigger_type CUSUM, CUSUM_W30, CUSUM_W40: base, W30 and W40 each a fire), neither bad nor repeated, read through prod_reader_fire_list_v1 (handed in, part 2), in time order then the list's order; a fire's side and up are prod_SIDE_v1 S01 and S02 of its fid. The NEWS table is registers/WORDS_NEWS_LABELS_V1.tsv, its floor news_burst_z in WORDS_NEWS_DIALS_V1.json.
31b. A name whose empty value takes its reason from another setting [the JUDGE's edge rule for NEWS, ruling 11:53Z]: news_burst_z (Z2 S04) empty while Z2 S05 holds a status other than OK is empty with that status (NO_FILE on 17 Sep: no GDELT file that day).
32. The pieces computed here [ruling, the 5 pieces]: WB (BOOK), WS (SWINGS), WF (the facts of the fire), WD (drift), WN (own_newlow), WM (the market pieces), each once per fire (per minute end for WM) and variant; a piece whose reading meets an empty input is empty with that input's reason (rule 5).
33. BOOK [ruling, piece BOOK: BV L7 to 10 on the new paths]: a fire g is entered at its e (TRUTH_PATH S01); at a moment t its fade value is TRUTH_PATH S03's value at the last whole minute k with e + 60 k <= t while it is open (e + 14,400 s > t), else its close at 240 (k = 240); values in points net of the 0.09 fee (-0.09 at entry); the value at k is known at e + 60 k (the book in force at that minute, TRUTH_PATH rule 10); the fire being read is never in its own book.
33b. A fade without a path (TRUTH_PATH S03 empty) is left out of a share or a mean and counted: the flag PATH_LEFT_OUT:<n> [as CARD_QC_V1 rule 3 and LEVELS rule 5 leave out an empty value]; a window with no fade: empty NO_FADE; a window whose every fade has no path: empty with the first one's reason.
34. OURBOOK [ruling, group 1, O1 A]: ff_open_n (WB S01) = the fires of every coin entered in (t - 14,400 s, t), strictly before t, the fire itself never; ff_open_in_profit_share (WB S02) = the share of them whose value at t is above 0, among those valued (rule 33b). A day the window reaches with no engine file stops the reading NO_FILE.
35. LONGBOOK, SHORTBOOK [ruling, group 2]: open_<side>_n, open_<side>_mean, open_<side>_green (WB S18 to S23) = the fires of the side entered in (t - 14,400 s, t] (a fire at t with another fid is entered by t), the fire itself never: their count, the mean of their values at t, the share above 0.
36. The six RESULT families, SIDEPAY, SIDETURN [ruling, step 3, O8 A, BV L16]: res_<side>_n_W and res_<side>_mean_W (WB S04 to S15) = the fires of the side entered in (t - W, t] (W 14,400 s, 86,400 s, 604,800 s), the fire itself never, each at its BOOK value at t (open its current value, closed its close at 240): their count and the exact mean of the valued; gap_W (WB S16, S17) = the long mean less the short mean, empty NO_FADE when either side has no fire. Beside, '.closed_off' (O8 B): the closed fades only (e + 14,400 s <= t).
37. SWINGS [ruling, piece SWINGS: CARD_OUTCOME_V1 rules 1 to 10]: v(k) = the fade's value at e + k min, k = 1 to 240 (TRUTH_PATH S03 at whole minutes, exact); the gross g(k) = v(k) + 0.09; a minute is pay when g > 0, heat when g < 0, neither when g = 0, and neither is skipped (OPEN-2 A: it neither ends a run nor starts one); a run is the minutes of one kind in a row; a fire without a path has every column empty with the path's reason; a value is written to 6 decimals, a half away from zero.
38. The columns [CARD_OUTCOME_V1]: S01 close240 = v(240); S02 best = the highest v(1..240); S03 giveback = best - close240; S04 n_swings = the number of runs; S05 pay1 and S06 pay1_min = the highest value of the first pay run and its first minute (no pay run: NO_PAY); S07 maxheat and S08 maxheat_min = the lowest value of every heat minute and its first minute (no heat: NO_HEAT); S09 heat_b4 = the lowest heat value before the first pay run (no pay run: every heat, OPEN-3 A; none: NO_HEAT); all known at e + 240 min.
39. QC [ruling, piece QC: CARD_QC_V1 rules 1 to 10, O3 A]: qc(col) of a fire family = the fire's value of col classed by LEVELS rule 10 (no none class: a size at or under cut 1 is 2, a value exactly at a cut in the lower fifth, minus for a negative value) with the cuts of col among the fires of the fire's side of the 14 days before D (LEVELS rules 7 to 9 on the sizes, min_count 100: FEW_VALUES under); an empty value is left out; the cuts are known when their latest value is; NOT_FILLED when D-14 is before the record (29 Sep 2025, LEVELS rule 2); the fire's side empty: its reason.
40. Q [ruling, piece Q]: q(col) = rule 39 on an OUTCOME column (hindsight: rule 13). Beside, '.learn_off' (O3 B, for QC and Q): the learning fires only (PERIOD LEARN).
41. PATH-BTC's drift [ruling, group 4, O6 A]: drift(240, 'BTC direction') of a fire = the mean, over the group's six members (C1 S16 to S21) with a fifth at both moments, of the size of the change of the member's fifth from the fire's minute m0 to m0 + 240 min (each with the cuts of its own UTC day, rule 14); empty with the first empty fifth's reason when no member has both; its fifth among every fire (both sides) of the 14 days before D (rule 39's cuts on WD S01). Beside, '.sum_off' (O6 B): the sum of the changes, cut on WD S01.sum.
42. MKT-1D, MKT-7D, MKT-14D, MKTTURN, CONTEXT-DAYS [ruling, group 3]: btc_chg_1d, 7d, 14d (WM S01 to S03) at the minute end u = (the product of (1 + C1 S16 / 100) over the 96, 672 or 1,344 values at u and every 15 min before it) - 1, times 100, computed with 60 significant digits and written to 6 decimals, a half away from zero; empty with the reason of the first empty value; a market piece has no fire-second form (at a fire it is read at the last full minute).
43. MOVING [ruling, group 4, O7 A]: move_range_1h_x7d (WM S04) at u = C7 S06 at u over the median of C7 S06 over the 10,080 minute ends of the 7 days before D (known at D's 00:00; an even count: the mean of the two middle values), 6 decimals; empty FEW_VALUES when fewer than 5,040 of them hold a value; a median of 0 is no number: BAD_INPUT. Beside, '.firenorm_off' (O7 B): the 10,080 minute ends before u.
44. STREAK [ruling, group 1, O5 A]: ff_streak_failed_any (WB S03) = walking back from t over every coin's fades closed by t (e + 14,400 s <= t), in the order they closed then the fid, the count of the latest ones in a row whose result (the close at 240) is below 0; the walk goes day by day from D back to D-7; a fade without a path is skipped; a day it reaches with no engine file stops it NO_FILE; reaching the start of D-7 without a fade that did not fail gives NOT_FILLED. Beside, '.touch_off' (O5 B): failed = the path's lowest value reached -1.5 within its 240 minutes.
45. REFIRE, REFIRE-W, CROWD, PACE [ruling, group 1, O1 A]: their counts are Y3 edition 4's S22 to S26 of the fire (WIN, INPUT READY 13:24:47Z); beside, '.present_off' (O1 B, the fire itself counted) reads Y3's '.present_off' rows. CROWD and PACE read their QC fifth (rule 39).
46. The per-fire inputs [rule 1 of edition 6's settings]: a name mapped to Y3, Y2, C1F, LV7, TN or SIDE is the row of that producer for the fire, by its fid (never a row of another fire); no row for the fire: empty NO_FIRE (C1 S25 is given for a roster coin only, CARD_C1_V7 rule 11). LV7's two fifths are read as LEVELS edition 7 wrote them (their own fires-base cuts): f() of them reads the value, no scale here.
47. SESSION [ruling, step 2, 11:23Z]: the session of the fire's UTC minute: ASIA from 00:00 (Tokyo, no summer time), EUROPE from London's 08:00, US from New York's 09:30 to its 16:00, LATE after it; each range holds its start, not its end; each boundary on its exchange's own clock (London summer time from the last Sunday of March 01:00 UTC to the last Sunday of October 01:00 UTC; New York from the second Sunday of March 07:00 UTC to the first Sunday of November 06:00 UTC). Beside, '.utc_off': the summer hours fixed in UTC all year.
48. PERIOD [ruling, step 2, 11:30Z, edition 1]: LEARN for a fire of 20 Jul to 19 Sep 2026, FORWARD from 20 Sep 2026, no period before 20 Jul (PERIOD-UNKNOWN); filled (HYGIENE) = 1 when D-14 is on or after the record's first day (29 Sep 2025, LEVELS rule 2), else 0 (ruling 5, DO row 3; group 4).
49. TRIGGER, TREND, ALARM-KIND [ruling, step 2, 11:46Z to 11:51Z]: g_band_official = the fire's trigger_type as the engine wrote it; g_trend = l1.regime_v2 as written, empty NO_FIELD on a fire whose engine row holds no such field (a W30 or W40 fire); beside, '.flow_off' flow.regime and '.l15_off' l15.state; g_ret_60s = C1F S25 (beside, '.engine_off': the engine's flow.ret_60s); g_r60_sig empty NOT_DEFINED, read by no rule (BURST reads the return alone).
50. own_newlow(c, n) [ruling, group 5: CARD_NEWLOW_V1 rules 1 to 9]: at c = 0 (the word at the fire): 1 when the fire's ALARM-KIND word is BURST; else the coin's close at m0 (CL) at or beyond, the alarm's way, every close of the n minute ends before it (up 0, a down alarm: at or below; up 1: at or above), true or false; a close empty stops the reading with its reason (a minute end with no close: NO_FILE); c above 0 is not built (UNDEFINED). up = SIDE S02 of the fire, true when 1; the names up and c of E1_WHY_LABELS_V1 are defined in a fire family that maps up.
51. lab() in edition 6: a fire family reading a market family reads its word at the fire's minute end m0; reading a fire family, that family's word at the same fire; under a variant, the other family's main word (no family of the settings reads lab() under a variant today).
52. The fire layer: day(D) gives every fire family at every fire of D: a word evaluated at P = m0 (the fire's last full minute: A1 rule 12), as of the fire's t; a truth label evaluated at e + 240 min and as of it; its row keyed by the fire's coin and t, 'fid=<fid>' in its flags (joined to the rule's own flags by a comma: the l0b form). at(e, coin, fid) gives the same rows by the same function (the fire named by fid, else the coin's fire at e exactly; none: NO_FIRE); a fire truth label at the fire is empty HINDSIGHT.
53. The floors [ruling, the floors, 12:06Z]: every dial of the three dials files is a floor row of the settings; RULED = the owner's number, equal to the file's target 'RULED <n>' and its value; a floor missing from its file, or a settings row and its file disagreeing, stops the run: REFUSED.
54. RESTORED [ruling]: the 9 the JUDGE changed on 1 Oct (target_was 'RULED <n>') read the owner's number; their percent rule is beside, switched off ('.pct_off'), its level re-measured as rule 55 says.
55. PERCENT [ruling]: the 17 percent rules read their level re-measured on the 14 days before D, never the file's value: base minutes, the minute ends of the floor's measure (min_count 2,016); base fires, the measure's values at every fire of both sides (min_count 100); FEW_VALUES under; NOT_FILLED when D-14 is before the record.
56. A ruled text in place of the table's text (the owner's rulings name it; the table's text is still checked by its sha16, rule 1).
57. The level of a percent rule [LEVELS rule 9]: TOP n = the (1 - n/100) quantile of the values, BOTTOM n = the n/100 quantile of the values, ABS-TOP n = the (1 - n/100) quantile of the sizes; x(j) + f (x(j+1) - x(j)) with h = (count - 1) q, exact.
58. A level is known at D's 00:00, or at its latest value's known_at when later.
59. Each variant the settings name is a row beside, '<family>.<variant>_off', switched off; a variant changes only what it names (the empty law of rule 5 holds under every variant but the no-state law); 59b: a variant's own rule text is checked against the dialect like any rule (rule 2).
60. The populations [the day builder]: the populations of QC, Q, drift and the fires-base percent levels of D are the population columns (columns(d): WB S02, S16, S17, WS S01 to S09, WD S01, WD S01.sum, Y3 S24, S25, Y2 S10, C1F S25) of each day d of the 14 before D, computed by the same functions as day() with d's own inputs, handed in as POP; a column whose producer is not handed in for d holds no value on d.

**Rules added after T3** (5 Oct 2026 20:0xZ; the JUDGE's yes 19:48:32Z and 19:59:58Z; T3 of 20 Jul and 17 Sep, jobs 6832 and 6833, explained kind by kind in part 5):

11b. A computed number in a word's numbers (a share, a mean, a gap, a percent level: an exact fraction) is written to 6 decimals, a half away from zero (TRUTH_PATH rule 11, as rules 37 and 42 write theirs); a value read from a row is written as its producer wrote it; every comparison stays exact (rule 8).
20b. The known_at of a piece (rules 32 to 50) is the latest known_at of the rows it read: a fade value at minute k at e + 60 k (rule 33), a fade without a path at its e (rule 33b), a closed fade at e + 240 min (rules 38 and 44), a day without its engine file at that day's 00:00 (rules 34 and 44), a walk reaching D-7 at D-7's 00:00 (rule 44). A share or a mean that left a fade out is known at t (its flag PATH_LEFT_OUT is the window's at t). A piece that read no row (a count of fires) is known at the fire's t. The facts of the fire (WF) are known at the fire's t. SWINGS (WS, rules 37 and 38) is known at e + 240 min, whether the fire's path holds a value or not (T3 of 17 Sep, job 6856: oracle d10 gave an empty path the fire's t; d11, case E322). A per-fire producer's row (rule 46: SIDE, Y3, Y2, C1F, LV7, TN) is known at its own known_at, its flags carried when it holds a value; the flags of every TRUTH_PATH row whose value is read are carried (rule 20). A word's known_at is the latest of its pieces' (rule 20), so a fire word that reads a count is never known before the fire's t [the JUDGE 19:48:32Z: the producer is right; a count over a window ending at t cannot be known before t].
39b. The cuts of rule 39 are kept exact (LEVELS rules 8 and 9 on the sizes, as exact fractions); a value exactly at a cut falls in the lower fifth (LEVELS rule 10) whatever the cut, also one that is no finite decimal (1/3, 4/3) [T3 of 17 Sep: draft d4 took LEVELS v2's cuts(), whose num() writes such a cut as a 28-digit decimal a hair under it, and put a drift of exactly 4/3 in fifth 5; draft d5 keeps the cuts exact; case E321].
50b. own_newlow's numbers: each close it read, 'close:<j>=<the close j minute ends before m0>' (j = 0 to n), in the order read (rule 11).

**Open choices of edition 6**, the recommended first; each built as A, for the owner to rule (the owner's WORDS ruling decided O1 to O9; these are the choices no record decides):
- OPEN P, own_newlow at a fire in the first minutes of D (its n closes before m0 reach D-1): A. the closes of D-1's last minute ends are read (the input CL of D holds them); B. D's closes only (the closes before 00:00 empty NO_FILE). A: CARD_NEWLOW_V1 rule 3 says the closes "reach before m0 when c < n", whatever the day.
- OPEN Q, the populations of DAY's qc (Y2 S10) and of alarm_burst_ret's percent rule beside (C1 S25 at the fires): A. built when those producers are built on the 14 days before D (Y2 needs Y1 of each day; C1 S25 at each fire needs the day's packs): until then their population holds no value and DAY's qc is empty FEW_VALUES (DAY empty on both built days); B. cut on the days that hold them. A: a fifth cut on fewer than the 14 days would not be the ruled fifth.
- OPEN R, rule 51's variant branch: A. kept as written (a family under a variant reads the other family's main word) though no family of the settings reads lab() under a variant today; B. dropped. A: it costs nothing and a family added later may need it; its break (lab_variant) is out of reach, lab_market_next is the break of rule 51 instead.
- OPEN S, an input day whose producer is not built (17 Sep's 14 days before hold no C2, C5, D5, Z2 files): A. every minute end empty NO_FILE, so a scale of those names is FEW_VALUES on 17 Sep and a word reading their fifth is empty; B. wait for those days. A: the owner's order, "whatever lands late is edition 6, never a wait of the whole package".

Edition 6's choices ruled by the owner's WORDS ruling (5 Oct 2026, quoted in the ruling file): O1 A (the window before t, the fire itself never counted), O2 A (BOOK values at whole minutes), O3 A (QC and Q on the same-side fires of the 14 days before D), O5 A (STREAK failed = result below 0), O6 A (drift the mean), O7 A (MOVING over the 7 days before D), O8 A (RESULT at the BOOK value at t), O9 A (TRIGGER and TREND the engine fields); each B beside, switched off (rules 34 to 45, 49). CARD_OUTCOME_V1's OPEN-2 A (neither skipped) and OPEN-3 A (no pay run: every heat counts as before it) are the card's, applied as recommended (the owner ruled every recommendation of today's packages at 10:5xZ).

## 4. Edge cases (edition 6: E170 to E322; edition 5's N1 to N8 and E1 to E169 below stand, E1, E2 and E75 answering every setting of SETTINGS_WORDS_V6 REFUSED)

The plant of each case is in EDGES_WORDS_V6.tsv (its grammar: oracle_WORDS_v5.py docstring); every answer exact.

| Case | Edge | The exact answers | Beside |
|---|---|---|---|
| E170 | SESSION at 06:59: ASIA (EUROPE starts 07:00 in summer) | SESSION=SESSION_ASIA; SESSION/SESSION-{s}=TRUE; SESSION/SESSION-UNKNOWN=TRUE |  |
| E171 | SESSION at 07:00 exactly: EUROPE (a range holds its start) | SESSION=SESSION_EUROPE |  |
| E172 | SESSION at 13:29:59.5: the fire minute 13:29 is EUROPE | SESSION=SESSION_EUROPE |  |
| E173 | SESSION at 13:30: US | SESSION=SESSION_US |  |
| E174 | SESSION at 20:00: LATE (US ends at New York close) | SESSION=SESSION_LATE |  |
| E175 | SESSION in winter (29 Nov 2026, 07:30): London opens 08:00 UTC, so ASIA; the summer hours beside say EUROPE | SESSION=SESSION_ASIA | SESSION:V-UTC=SESSION_EUROPE |
| E176 | SESSION in winter at 14:00: New York opens 14:30 UTC, so EUROPE; the summer hours say US | SESSION=SESSION_EUROPE | SESSION:V-UTC=SESSION_US |
| E177 | PERIOD of a fire of 21 Aug 2026: LEARN | PERIOD=LEARN; PERIOD/{s}=TRUE; PERIOD/PERIOD-UNKNOWN=TRUE |  |
| E178 | PERIOD of 19 Sep 2026, the last learning day: LEARN | PERIOD=LEARN |  |
| E179 | PERIOD of 20 Sep 2026: FORWARD | PERIOD=FORWARD |  |
| E180 | PERIOD of 19 Jul 2026, before edition 1: no period, PERIOD-UNKNOWN | PERIOD=PERIOD_UNKNOWN; PERIOD/{s}=FALSE |  |
| E181 | TRIGGER: the trigger_type CUSUM | TRIGGER=BAND_CUSUM; TRIGGER/BAND-{s}=TRUE; TRIGGER/BAND-UNKNOWN=TRUE |  |
| E182 | TRIGGER of a W30 fire: BAND-CUSUM_W30 (spelled BAND_CUSUM_W, its digits dropped) | TRIGGER=BAND_CUSUM_W |  |
| E183 | TREND: l1.regime_v2 CHOP; flow.regime and l15.state beside | TREND=TREND_CHOP; TREND/TREND-{s}=TRUE; TREND/TREND-UNKNOWN=TRUE | TREND:V-FLOW=TREND_STORM_UP; TREND:V-L15=TREND_LIVE |
| E184 | TREND of a W30 fire: no l1 block, empty NO_FIELD; the no-state law says TREND-UNKNOWN | TREND=EMPTY:NO_FIELD; TREND/TREND-{s}=EMPTY:NO_FIELD | TREND:V-NOSTATE=TREND_UNKNOWN |
| E185 | HYGIENE: filled 1 (D-14 in the record); 68 of the 78 members unmapped: WORDS-ABSENT-MANY | HYGIENE=WORDS_ABSENT_MANY; HYGIENE/WINDOW-NOT-FILLED=FALSE; HYGIENE/WORDS-ABSENT-MANY=TRUE; HYGIENE/CLEAN-ROW=TRUE |  |
| E186 | HYGIENE of a fire on 1 Oct 2025: D-14 is before 29 Sep 2025, filled 0: WINDOW-NOT-FILLED | HYGIENE=WINDOW_NOT_FILLED |  |
| E187 | ALARM-KIND: g_ret_60s exactly 0.0025 is BURST; the engine return 0.001 beside DRIFT; the percent level 0.004 beside DRIFT | ALARM-KIND=BURST; ALARM-KIND/BURST=TRUE; ALARM-KIND/DRIFT=TRUE | ALARM-KIND:V-ENGINE=DRIFT; ALARM-KIND:V-PCT=DRIFT |
| E188 | ALARM-KIND: 0.0024999 is DRIFT | ALARM-KIND=DRIFT; ALARM-KIND/BURST=FALSE |  |
| E189 | ALARM-KIND: -0.003 is BURST (its size) | ALARM-KIND=BURST |  |
| E190 | ALARM-KIND: g_ret_60s empty NO_FILE: empty; the no-state law says DRIFT | ALARM-KIND=EMPTY:NO_FILE; ALARM-KIND/BURST=EMPTY:NO_FILE | ALARM-KIND:V-NOSTATE=DRIFT |
| E191 | ALARM-KIND: no C1 row for the fire: empty NO_FIRE | ALARM-KIND=EMPTY:NO_FIRE |  |
| E192 | REFIRE: S22 = 1 is at the floor: REFIRE | REFIRE=REFIRE; REFIRE/REFIRE=TRUE; REFIRE/FRESH-COIN=TRUE |  |
| E193 | REFIRE: S22 = 0, FRESH-COIN; the fire itself counted beside (present) makes it REFIRE | REFIRE=FRESH_COIN | REFIRE:V-PRESENT=REFIRE |
| E194 | REFIRE-W: S23 = 1: RE-FIRE | REFIRE-W=RE_FIRE; REFIRE-W/RE-FIRE=TRUE; REFIRE-W/FRESH=TRUE |  |
| E195 | REFIRE-W: S23 = 0: FRESH; present beside RE-FIRE | REFIRE-W=FRESH | REFIRE-W:V-PRESENT=RE_FIRE |
| E196 | REFIRE: S22 empty NO_FILE | REFIRE=EMPTY:NO_FILE | REFIRE:V-NOSTATE=FRESH_COIN |
| E197 | CROWD: S24 = 5, its QC fifth 5 (cuts 2, 3, 4), the level of crowd_n TOP 20 percent is 4: CROWDED | CROWD=CROWDED; CROWD/CROWDED=TRUE; CROWD/CROWD-MID=TRUE |  |
| E198 | CROWD: S24 = 4 is exactly at cut 3 (fifth 4) and at the level 4: CROWDED | CROWD=CROWDED |  |
| E199 | CROWD: S24 = 3 is fifth 3: CROWD-MID; present beside counts 5 | CROWD=CROWD_MID; CROWD/CROWDED=FALSE | CROWD:V-PRESENT=CROWDED |
| E200 | CROWD: 99 same-side values: FEW_VALUES (min_count 100); the no-state law says CROWD-MID | CROWD=EMPTY:FEW_VALUES; CROWD/CROWDED=EMPTY:FEW_VALUES | CROWD:V-NOSTATE=CROWD_MID |
| E201 | CROWD: the population is the same side only: 101 SHORT values do not cut a LONG fire | CROWD=EMPTY:FEW_VALUES |  |
| E202 | CROWD on 3 Oct 2026: the 14 days before hold 1 Oct (FORWARD); the learning fires beside are none: FEW_VALUES | CROWD=CROWDED | CROWD:V-LEARN=EMPTY:FEW_VALUES |
| E203 | PACE: S25 = 5 (fifth 5, level 4): MANY-FIRES-NOW | PACE=MANY_FIRES_NOW; PACE/MANY-FIRES-NOW=TRUE; PACE/FIRST-AFTER-QUIET=FALSE; PACE/PACE-MID=TRUE |  |
| E204 | PACE: S25 = 1, S26 = 0: FIRST-AFTER-QUIET | PACE=FIRST_AFTER_QUIET; PACE/MANY-FIRES-NOW=FALSE | PACE:V-PRESENT=PACE_MID |
| E205 | PACE: S25 = 1, S26 = 2: PACE-MID | PACE=PACE_MID |  |
| E206 | DAY: share 0.7 (fifth 5) and 0.5 or more: DAY-BLEEDING | DAY=DAY_BLEEDING; DAY/DAY-BLEEDING=TRUE; DAY/DAY-PAYING=FALSE; DAY/DAY-MIXED=TRUE |  |
| E207 | DAY: share 0.2 (fifth 2) at most 0.25 (restored): DAY-PAYING; the percent rule BOTTOM 30 percent beside, level 0.05 (every side): DAY-MIXED | DAY=DAY_PAYING; DAY/DAY-PAYING=TRUE | DAY:V-PCT=DAY_MIXED |
| E208 | DAY: share 0.25 is fifth 3 (above cut 1, at most cut 2): DAY-MIXED | DAY=DAY_MIXED |  |
| E209 | DAY: the fire side empty: qc empty with SIDE reason BAD_INPUT | DAY=EMPTY:BAD_INPUT |  |
| E210 | OURBOOK: no fire before: BOOK-EMPTY | OURBOOK=BOOK_EMPTY; OURBOOK/BOOK-EMPTY=TRUE; OURBOOK/BOOK-GREEN=EMPTY:NO_FADE; OURBOOK/BOOK-BLEEDING=EMPTY:NO_FADE; OURBOOK/BOOK-MIXED=TRUE |  |
| E211 | OURBOOK: one fire 2 h before at 0.5 at t: share 1, fifth 4 (cut 3 is 1): BOOK-GREEN | OURBOOK=BOOK_GREEN; OURBOOK/BOOK-EMPTY=FALSE |  |
| E212 | OURBOOK: two fires, one at 0.5 and one at -0.3: share 0.5 (fifth 2) but not 0.4 or less: BOOK-MIXED | OURBOOK=BOOK_MIXED |  |
| E213 | OURBOOK: a fire exactly 4 h before is closed (e + 14,400 s = t), one 1 s later is open: n 1 | OURBOOK=BOOK_BLEEDING |  |
| E214 | OURBOOK: a fire at the same moment as the fire is not before it: BOOK-EMPTY | OURBOOK=BOOK_EMPTY |  |
| E215 | OURBOOK: a fire without a path is left out of the share and counted (PATH_LEFT_OUT:1): the share of the other one | OURBOOK=BOOK_BLEEDING |  |
| E216 | OURBOOK: the only fire before has no path: the share is empty with its reason | OURBOOK=EMPTY:NO_FILE | OURBOOK:V-NOSTATE=BOOK_MIXED |
| E217 | OURBOOK at 01:00: the 4 h window reaches D-1, which has no list: NO_FILE | OURBOOK=EMPTY:NO_FILE |  |
| E218 | OURBOOK on 3 Oct 2026: the population on 1 Oct (FORWARD) cuts the main, the learning fires beside none | OURBOOK=BOOK_GREEN | OURBOOK:V-LEARN=EMPTY:FEW_VALUES |
| E219 | STREAK: the three latest closed fades failed, the one before paid: 3, STREAK-FAILED-3 | STREAK=STREAK_FAILED_; STREAK/STREAK-FAILED-3=TRUE; STREAK/STREAK-OK=TRUE |  |
| E220 | STREAK: the latest closed fade paid: 0, STREAK-OK; a fade still open is not read | STREAK=STREAK_OK |  |
| E221 | STREAK: two fades close at the same moment: the fid orders them (A before B); B paid: 0 | STREAK=STREAK_OK |  |
| E222 | STREAK: the same moment, B failed and A paid: the walk counts B, then stops at A: 1 | STREAK=STREAK_OK; STREAK/STREAK-FAILED-3=FALSE |  |
| E223 | STREAK: a fade that paid at 240 but touched -1.6: the touch variant counts it failed (3) | STREAK=STREAK_OK | STREAK:V-TOUCH=STREAK_FAILED_ |
| E224 | STREAK: no closed fade from D-7 on: NOT_FILLED | STREAK=EMPTY:NOT_FILLED | STREAK:V-NOSTATE=STREAK_OK |
| E225 | STREAK: every closed fade of D failed and D-1 has no list: NO_FILE | STREAK=EMPTY:NO_FILE |  |
| E226 | LONGRESULT-4H: 8 long fires in (t - 4 h, t] at 0.3: n 8 is not thin, mean 0.3 at least 0.2: FADE-PAYS | LONGRESULT-4H=LONGS_H_FADE_PAYS; LONGRESULT-4H/LONGS-4H-THIN=FALSE; LONGRESULT-4H/LONGS-4H-FADE-PAYS=TRUE; LONGRESULT-4H/LONGS-4H-RIDE-PAYS=FALSE; LONGRESULT-4H/LONGS-4H-NEITHER=TRUE | LONGRESULT-4H:V-CLOSED=LONGS_H_THIN |
| E227 | LONGRESULT-4H: 7 fires: THIN | LONGRESULT-4H=LONGS_H_THIN |  |
| E228 | LONGRESULT-4H: mean exactly -0.38: RIDE-PAYS | LONGRESULT-4H=LONGS_H_RIDE_PAYS |  |
| E229 | LONGRESULT-4H: a fire exactly 4 h before is out, a fire at t (another fid) is in at -0.09, the fire itself never: n 8, mean 0.2 - so FADE-PAYS needs 0.2: (7 x 0.24 - 0.09) / 8 = 0.19875: NEITHER | LONGRESULT-4H=LONGS_H_NEITHER |  |
| E230 | LONGRESULT-1D: 8 long fires closed earlier in the day at 0.3 (their close at 240): FADE-PAYS; closed beside the same | LONGRESULT-1D=LONGS_D_FADE_PAYS; LONGRESULT-1D/LONGS-1D-THIN=FALSE; LONGRESULT-1D/LONGS-1D-FADE-PAYS=TRUE; LONGRESULT-1D/LONGS-1D-RIDE-PAYS=FALSE; LONGRESULT-1D/LONGS-1D-NEITHER=TRUE |  |
| E231 | LONGRESULT-1D: a fire exactly 1 day before is out: 7, THIN | LONGRESULT-1D=LONGS_D_THIN |  |
| E232 | LONGRESULT-7D: 8 long fires on D-3 at -0.5: RIDE-PAYS | LONGRESULT-7D=LONGS_D_RIDE_PAYS; LONGRESULT-7D/LONGS-7D-THIN=FALSE; LONGRESULT-7D/LONGS-7D-FADE-PAYS=FALSE; LONGRESULT-7D/LONGS-7D-RIDE-PAYS=TRUE; LONGRESULT-7D/LONGS-7D-NEITHER=TRUE |  |
| E233 | LONGRESULT-7D: the week reaches D-7, which has no list: NO_FILE | LONGRESULT-7D=EMPTY:NO_FILE |  |
| E234 | SHORTRESULT-4H: 8 short fires at 0.25: FADE-PAYS | SHORTRESULT-4H=SHORTS_H_FADE_PAYS; SHORTRESULT-4H/SHORTS-4H-THIN=FALSE; SHORTRESULT-4H/SHORTS-4H-FADE-PAYS=TRUE; SHORTRESULT-4H/SHORTS-4H-RIDE-PAYS=FALSE; SHORTRESULT-4H/SHORTS-4H-NEITHER=TRUE |  |
| E235 | SHORTRESULT-1D: 8 short fires at 0.1: NEITHER; long fires are not counted | SHORTRESULT-1D=SHORTS_D_NEITHER; SHORTRESULT-1D/SHORTS-1D-THIN=FALSE; SHORTRESULT-1D/SHORTS-1D-FADE-PAYS=FALSE; SHORTRESULT-1D/SHORTS-1D-RIDE-PAYS=FALSE; SHORTRESULT-1D/SHORTS-1D-NEITHER=TRUE |  |
| E236 | SHORTRESULT-7D: no short fire in the week: THIN | SHORTRESULT-7D=SHORTS_D_THIN; SHORTRESULT-7D/SHORTS-7D-THIN=TRUE; SHORTRESULT-7D/SHORTS-7D-FADE-PAYS=EMPTY:NO_FADE; SHORTRESULT-7D/SHORTS-7D-RIDE-PAYS=EMPTY:NO_FADE; SHORTRESULT-7D/SHORTS-7D-NEITHER=TRUE |  |
| E237 | SIDEPAY-1D: 8 longs at 0.5, 8 shorts at 0.1: gap 0.4, at least the level 0.3 of gap_lead_1d (ABS-TOP 30 percent): LONGS-LEAD-1D | SIDEPAY-1D=LONGS_LEAD_D; SIDEPAY-1D/SIDES-1D-THIN=FALSE; SIDEPAY-1D/LONGS-LEAD-1D=TRUE; SIDEPAY-1D/SHORTS-LEAD-1D=FALSE; SIDEPAY-1D/SIDES-EVEN-1D=TRUE | SIDEPAY-1D:V-CLOSED=SIDES_D_THIN |
| E238 | SIDEPAY-1D: 7 shorts: THIN | SIDEPAY-1D=SIDES_D_THIN |  |
| E239 | SIDEPAY-1D: the level from 99 values: FEW_VALUES | SIDEPAY-1D=EMPTY:FEW_VALUES | SIDEPAY-1D:V-NOSTATE=SIDES_EVEN_D |
| E240 | SIDEPAY-7D: shorts lead by 0.4 over the week: SHORTS-LEAD-7D | SIDEPAY-7D=SHORTS_LEAD_D; SIDEPAY-7D/SIDES-7D-THIN=FALSE; SIDEPAY-7D/LONGS-LEAD-7D=FALSE; SIDEPAY-7D/SHORTS-LEAD-7D=TRUE; SIDEPAY-7D/SIDES-EVEN-7D=TRUE |  |
| E241 | SIDETURN: longs lead the day by 0.4, shorts lead the week: the week shorts on D-3 at 2: SIDE-TURNING | SIDETURN=SIDE_TURNING; SIDETURN/SIDE-TURN-THIN=FALSE; SIDETURN/SIDE-TURNING=TRUE; SIDETURN/SIDE-STEADY=TRUE |  |
| E242 | LONGBOOK: one long open at 0.5: mean above 0 and green 1: LONGS-OPEN-GREEN | LONGBOOK=LONGS_OPEN_GREEN; LONGBOOK/LONGS-NONE-OPEN=FALSE; LONGBOOK/LONGS-OPEN-GREEN=TRUE; LONGBOOK/LONGS-OPEN-UNDERWATER=FALSE; LONGBOOK/LONGS-OPEN-MIXED=TRUE |  |
| E243 | LONGBOOK: longs at -0.2 and 0.1: mean -0.05, green 0.5 (not 0.4 or less): MIXED; a long at the same moment as the fire is open (BOOK: entered by t) | LONGBOOK=LONGS_OPEN_MIXED |  |
| E244 | LONGBOOK: no long open (a short is): LONGS-NONE-OPEN | LONGBOOK=LONGS_NONE_OPEN |  |
| E245 | SHORTBOOK: shorts at -0.3 and -0.1: mean below 0, green 0: SHORTS-OPEN-UNDERWATER | SHORTBOOK=SHORTS_OPEN_UNDERWATER; SHORTBOOK/SHORTS-NONE-OPEN=FALSE; SHORTBOOK/SHORTS-OPEN-GREEN=FALSE; SHORTBOOK/SHORTS-OPEN-UNDERWATER=TRUE; SHORTBOOK/SHORTS-OPEN-MIXED=TRUE |  |
| E246 | MKT-1D: one S16 value 1.000001 at m, every other 0: 1.000001 percent over the day, above 1: BTC-1D-UP | MKT-1D=BTC_D_UP; MKT-1D/BTC-1D-NO-DATA=FALSE; MKT-1D/BTC-1D-UP=TRUE; MKT-1D/BTC-1D-DOWN=FALSE; MKT-1D/BTC-1D-FLAT=TRUE |  |
| E247 | MKT-1D: exactly 1 percent is not above the floor: FLAT | MKT-1D=BTC_D_FLAT |  |
| E248 | MKT-1D: two values 0.6 and 0.5 15 min apart: (1.006 x 1.005 - 1) x 100 = 1.103: UP | MKT-1D=BTC_D_UP |  |
| E249 | MKT-1D: -1.5 at m: DOWN | MKT-1D=BTC_D_DOWN |  |
| E250 | MKT-1D: the 96th value (m - 1,425 min) empty BOOK_HOLE: empty; the 97th is not read | MKT-1D=EMPTY:BOOK_HOLE; MKT-1D/BTC-1D-NO-DATA=EMPTY:BOOK_HOLE | MKT-1D:V-NOSTATE=BTC_D_NO_DATA |
| E251 | MKT-1D: the 97th value empty is outside the day: FLAT | MKT-1D=BTC_D_FLAT |  |
| E252 | MKT-7D: 4.3 at m - 10,065 min (the 672nd) and -1.1 at m: 3.1527 over the week, -1.1 over the day: BTC-WEEKUP-DAYDOWN; CONTEXT-DAYS: RANGE-DAYS | MKT-7D=BTC_D_UP; MKT-7D/BTC-7D-NO-DATA=FALSE; MKT-7D/BTC-7D-UP=TRUE; MKT-7D/BTC-7D-DOWN=FALSE; MKT-7D/BTC-7D-FLAT=TRUE; MKTTURN=BTC_WEEKUP_DAYDOWN; MKTTURN/BTC-WEEK-DAY-NO-DATA=FALSE; MKTTURN/BTC-WEEKUP-DAYDOWN=TRUE; MKTTURN/BTC-WEEKDOWN-DAYUP=FALSE; MKTTURN/BTC-WEEK-DAY-SAME=FALSE; MKTTURN/BTC-WEEK-DAY-NONE=TRUE; CONTEXT-DAYS=RANGE_DAYS |  |
| E253 | MKT-7D and MKT-1D both up: UPTREND-DAYS, BTC-WEEK-DAY-SAME | CONTEXT-DAYS=UPTREND_DAYS; CONTEXT-DAYS/UPTREND-DAYS=TRUE; CONTEXT-DAYS/DOWNTREND-DAYS=FALSE; CONTEXT-DAYS/RANGE-DAYS=TRUE; MKTTURN=BTC_WEEK_DAY_SAME |  |
| E254 | MKT-7D: -3.5 at m - 10,000 min and -1.2 at m: both down: DOWNTREND-DAYS | CONTEXT-DAYS=DOWNTREND_DAYS; MKT-7D=BTC_D_DOWN |  |
| E255 | MKT-14D: 5.000001 at m - 20,145 min (the 1,344th, on D-14): BTC-14D-UP; its 1,345th is not read | MKT-14D=BTC_D_UP; MKT-14D/BTC-14D-NO-DATA=FALSE; MKT-14D/BTC-14D-UP=TRUE; MKT-14D/BTC-14D-DOWN=FALSE; MKT-14D/BTC-14D-FLAT=TRUE |  |
| E256 | MKTTURN: the week down, the day up: BTC-WEEKDOWN-DAYUP | MKTTURN=BTC_WEEKDOWN_DAYUP |  |
| E257 | MOVING: C7 S06 0.5 at m over the median 0.5 of the 7 days before: 1, MOVING-NORMAL | MOVING=MOVING_NORMAL; MOVING/MOVING-NO-DATA=FALSE; MOVING/MOVING-CALM=FALSE; MOVING/MOVING-WILD=FALSE; MOVING/MOVING-NORMAL=TRUE |  |
| E258 | MOVING: 0.34 over 0.5 is 0.68, under 0.7: CALM | MOVING=MOVING_CALM |  |
| E259 | MOVING: 0.35 over 0.5 is exactly 0.7: not under: NORMAL | MOVING=MOVING_NORMAL |  |
| E260 | MOVING: 0.750001 over 0.5 is 1.500002, above 1.5: WILD; 0.75 would be 1.5, NORMAL | MOVING=MOVING_WILD |  |
| E261 | MOVING: 5,041 of the 10,080 minute ends before D empty: 5,039 valued, FEW_VALUES | MOVING=EMPTY:FEW_VALUES; MOVING/MOVING-NO-DATA=EMPTY:FEW_VALUES | MOVING:V-NOSTATE=MOVING_NO_DATA |
| E262 | MOVING: 5,040 empty: 5,040 valued, the median holds: NORMAL | MOVING=MOVING_NORMAL |  |
| E263 | MOVING: the norm of the 10,080 minute ends before m beside: D-7 morning 0.1, the week 0.4 and 0.6, D morning 1.0; 0.62 is 1.55 of 0.4 (WILD), 1.033333 of 0.6 beside (NORMAL) | MOVING=MOVING_WILD | MOVING:V-FIRENORM=MOVING_NORMAL |
| E264 | NEWS: a print in the 15 minutes (Z1 S12 1): MACRO-PRINT-15M | NEWS=MACRO_PRINT_M; NEWS/MACRO-PRINT-15M=TRUE; NEWS/NEWS-BURST-15M=FALSE; NEWS/NO-NEWS=TRUE |  |
| E265 | NEWS: no print, burst z exactly 3: NEWS-BURST-15M | NEWS=NEWS_BURST_M; NEWS/NEWS-BURST-15M=TRUE |  |
| E266 | NEWS: burst z 2.9999: NO-NEWS; beside, its fifth among the 14 days before is 5 (cuts 0.1, 0.3, 0.6): NEWS-BURST-15M | NEWS=NO_NEWS | NEWS:V-FIFTH=NEWS_BURST_M |
| E267 | NEWS: Z1 S12 empty NO_FILE: empty | NEWS=EMPTY:NO_FILE; NEWS/MACRO-PRINT-15M=EMPTY:NO_FILE | NEWS:V-NOSTATE=NO_NEWS |
| E268 | NEWS: no print, Z2 S04 empty TOP_HOLE while Z2 S05 says NO_FILE: empty with S05 reason | NEWS=EMPTY:NO_FILE |  |
| E269 | NEWS: Z2 S04 empty TOP_HOLE with S05 OK: its own reason | NEWS=EMPTY:TOP_HOLE |  |
| E270 | WHY-DRIVER-W: a macro print at the fire minute: NEWS-SHOCK first | WHY-DRIVER-W=NEWS_SHOCK; WHY-DRIVER-W/NEWS-SHOCK=TRUE; WHY-DRIVER-W/CASCADE-DOWN=TRUE; WHY-DRIVER-W/SQUEEZE-UP=FALSE; WHY-DRIVER-W/CASCADE-DOWN-MILD=TRUE; WHY-DRIVER-W/SQUEEZE-UP-MILD=FALSE; WHY-DRIVER-W/TREND-SELLING=FALSE; WHY-DRIVER-W/TREND-BUYING=FALSE; WHY-DRIVER-W/TREND-SELLING-MILD=FALSE; WHY-DRIVER-W/TREND-BUYING-MILD=FALSE; WHY-DRIVER-W/ALT-MOVE=FALSE; WHY-DRIVER-W/AIR-POCKET=FALSE; WHY-DRIVER-W/CHOP=FALSE; WHY-DRIVER-W/QUIET-FLAT=TRUE |  |
| E271 | WHY-DRIVER-W: no news, 300,000 dollars of longs liquidated (fifth 5): CASCADE-DOWN | WHY-DRIVER-W=CASCADE_DOWN |  |
| E272 | WHY-DRIVER-W: every input at its default (0), disp_15m fifth 2: QUIET-FLAT | WHY-DRIVER-W=QUIET_FLAT |  |
| E273 | WHY-DRIVER-W: the 15-minute range 0.3: CHOP (the WHY dials number) | WHY-DRIVER-W=CHOP |  |
| E274 | WHY-DRIVER-W: no fires-base fifth of disp_15m for the fire: ALT-MOVE stops: NO_FIRE | WHY-DRIVER-W=EMPTY:NO_FIRE | WHY-DRIVER-W:V-NOSTATE=QUIET_FLAT |
| E275 | WHY-SCOPE: disp_15m fifth 5 and the alts 0.5 points from BTC: ALT-ROTATION | WHY-SCOPE=ALT_ROTATION; WHY-SCOPE/ALT-ROTATION=TRUE; WHY-SCOPE/MARKET-WIDE=FALSE; WHY-SCOPE/BTC-LED=FALSE; WHY-SCOPE/THIS-COIN-ALONE=TRUE |  |
| E276 | WHY-SCOPE: a LONG fire, part_dn_1h 0.7 (fifth 5) and 0.3 or more: MARKET-WIDE | WHY-SCOPE=MARKET_WIDE |  |
| E277 | WHY-SCOPE: a SHORT fire reads part_up_1h, not part_dn_1h: THIS-COIN-ALONE | WHY-SCOPE=THIS_COIN_ALONE |  |
| E278 | WHY-SCOPE: share_near_btc 0.85 (the restored owner number): BTC-LED; beside, its percent rule TOP 25 percent has no 14 days of minute ends: FEW_VALUES | WHY-SCOPE=BTC_LED | WHY-SCOPE:V-PCT=EMPTY:FEW_VALUES |
| E279 | WHY-SCOPE-W: a SHORT fire (up 1), part_up_1h 0.4 (fifth 4) at the WHY floor 0.4: MARKET-WIDE | WHY-SCOPE-W=MARKET_WIDE; WHY-SCOPE-W/ALT-ROTATION=FALSE; WHY-SCOPE-W/MARKET-WIDE=TRUE; WHY-SCOPE-W/BTC-LED=FALSE; WHY-SCOPE-W/THIS-COIN-ALONE=TRUE |  |
| E280 | WHY-SCOPE-W: BTC 0.3 over 15 min with disp_15m fifth 2: BTC-LED | WHY-SCOPE-W=BTC_LED |  |
| E281 | WHY-SCOPE-W: the fire side empty: up empty, MARKET-WIDE stops: BAD_INPUT | WHY-SCOPE-W=EMPTY:BAD_INPUT |  |
| E282 | HOW-FRESH: a wave this minute, 1 wave minute, 50,000 dollars of longs on a LONG fire: STARTING | HOW-FRESH=STARTING; HOW-FRESH/STARTING=TRUE; HOW-FRESH/FLOW-RUNNING=TRUE; HOW-FRESH/PRICE-RUNNING=FALSE; HOW-FRESH/DONE=FALSE; HOW-FRESH/PAUSED=TRUE |  |
| E283 | HOW-FRESH: 2 minutes since the wave: FLOW-RUNNING | HOW-FRESH=FLOW_RUNNING |  |
| E284 | HOW-FRESH: 3 minutes, no flow, a BURST alarm: PRICE-RUNNING | HOW-FRESH=PRICE_RUNNING |  |
| E285 | HOW-FRESH: 5 minutes (the floor), no flow, BTC not against: DONE | HOW-FRESH=DONE |  |
| E286 | HOW-FRESH: 3 minutes, a DRIFT alarm: PAUSED | HOW-FRESH=PAUSED |  |
| E287 | HOW-FRESH-W: 3 minutes, a BURST alarm: own_newlow at c = 0 is 1: PRICE-RUNNING | HOW-FRESH-W=PRICE_RUNNING; HOW-FRESH-W/STARTING=FALSE; HOW-FRESH-W/FLOW-RUNNING=FALSE; HOW-FRESH-W/PRICE-RUNNING=TRUE; HOW-FRESH-W/DONE=FALSE; HOW-FRESH-W/PAUSED=TRUE |  |
| E288 | HOW-FRESH-W: a DRIFT alarm, the close 99 at or below the 3 before (100): a new low the alarm way: PRICE-RUNNING | HOW-FRESH-W=PRICE_RUNNING |  |
| E289 | HOW-FRESH-W: a DRIFT alarm, the close 101 above one of the 5 before, 5 minutes since the wave: DONE | HOW-FRESH-W=DONE |  |
| E290 | HOW-FRESH-W: a DRIFT alarm with no close at m0 - 2: NO_FILE | HOW-FRESH-W=EMPTY:NO_FILE |  |
| E291 | EXIT: giveback 0.5 (fifth 5, at the restored floor 0.5), the first pay at minute 1 (fifth 2, under 30): FAST-EXIT-WINS | EXIT=FAST_EXIT_WINS; EXIT/FAST-EXIT-WINS=TRUE; EXIT/HOLD-WINS=FALSE; EXIT/NEITHER=TRUE |  |
| E292 | EXIT at the fire: a truth label is never a word at the fire: HINDSIGHT | EXIT=EMPTY:HINDSIGHT; EXIT/FAST-EXIT-WINS=EMPTY:HINDSIGHT |  |
| E293 | EXIT: a path that closes at its best (no giveback, a close of 0.5 fifth 5): HOLD-WINS | EXIT=HOLD_WINS |  |
| E294 | EXIT: the percent rule beside for giveback_pp (TOP 30 percent of every side, level 0.9 with 101 SHORT values at 0.9): FAST-EXIT fails, NEITHER | EXIT=FAST_EXIT_WINS | EXIT:V-PCT=NEITHER |
| E295 | EXIT: the outcome fifths cut on the learning fires beside: the population of 1 Oct (FORWARD) for a fire of 3 Oct: none, FEW_VALUES | EXIT=FAST_EXIT_WINS | EXIT:V-LEARN=EMPTY:FEW_VALUES |
| E296 | EXIT: the fire without a path (FEED_HOLE): every outcome column empty, stale | EXIT=EMPTY:FEED_HOLE |  |
| E297 | SHAPE: one run (fifth 2), at most swings_few 1: ONE-WAY | SHAPE=ONE_WAY; SHAPE/ONE-WAY=TRUE; SHAPE/CHOPPY=FALSE; SHAPE/SHAPE-MID=TRUE |  |
| E298 | SHAPE: 4 runs (fifth 4, at the restored 4): CHOPPY; the percent rule TOP 25 percent beside, level 9 with 101 SHORT at 9: SHAPE-MID; a minute at -0.09 exactly is neither and skipped | SHAPE=CHOPPY | SHAPE:V-PCT=SHAPE_MID |
| E299 | SEQUENCE: a first pay of 0.5 (fifth 5) at minute 1, then the deepest heat -1.2 at minute 10 (fifth -3, under -1.0): PAID-THEN-RUN-OVER | SEQUENCE=PAID_THEN_RUN_OVER; SEQUENCE/PAID-THEN-RUN-OVER=TRUE; SEQUENCE/RUN-OVER-FIRST=EMPTY:NO_HEAT; SEQUENCE/CLEAN=TRUE |  |
| E300 | SEQUENCE: the restored maxheat_deep_pp -1.0 beside as BOTTOM 25 percent of every side (level -1.5): not deep enough; RUN-OVER-FIRST reads heat_b4: no heat before the first pay, NO_HEAT | SEQUENCE=PAID_THEN_RUN_OVER | SEQUENCE:V-PCT=EMPTY:NO_HEAT |
| E301 | SEQUENCE: heat first (-0.6 from minute 1), never a pay: no pay run: pay1 empty NO_PAY | SEQUENCE=EMPTY:NO_PAY |  |
| E302 | SEQUENCE: heat -0.6 first (heat_b4 -0.6, fifth -5), then a small pay of 0.2: not a real first pay: RUN-OVER-FIRST | SEQUENCE=RUN_OVER_FIRST |  |
| E303 | BESTPLAN: two plans net 0.4, the highest: the first in the settings order (S05, net_fade_0.5_1_60): BEST | BESTPLAN=BEST; BESTPLAN/BEST-{s}=TRUE; BESTPLAN/BEST-UNKNOWN=TRUE |  |
| E304 | BESTPLAN: no plan nets above 0: empty NO_PLAN; the no-state law says BEST-UNKNOWN | BESTPLAN=EMPTY:NO_PLAN; BESTPLAN/BEST-{s}=EMPTY:NO_PLAN | BESTPLAN:V-NOSTATE=BEST_UNKNOWN |
| E305 | BESTPLAN: a plan net empty FEED_HOLE stops the reading | BESTPLAN=EMPTY:FEED_HOLE |  |
| E306 | PATH-BTC: every BTC window fifth 2 at the fire minute and 240 min after: drift 0 (fifth 2): BTC-HELD | PATH-BTC=BTC_HELD; PATH-BTC/BTC-HELD=TRUE; PATH-BTC/BTC-FLIPPED=FALSE; PATH-BTC/BTC-MOVED=TRUE |  |
| E307 | PATH-BTC: btc_15m 0.7 (fifth 5) 240 min after: one change of 3 over 6 windows, the mean 0.5 (fifth 4): BTC-FLIPPED; the sum 3 beside (fifth 2): BTC-HELD | PATH-BTC=BTC_FLIPPED | PATH-BTC:V-SUM=BTC_HELD |
| E308 | PATH-BTC: btc_1h empty BOOK_HOLE 240 min after: that window is dropped, the other five drift 0: BTC-HELD | PATH-BTC=BTC_HELD |  |
| E309 | PATH-BTC at the fire: HINDSIGHT | PATH-BTC=EMPTY:HINDSIGHT |  |
| E310 | PATH-BTC: 99 fires in the population: FEW_VALUES | PATH-BTC=EMPTY:FEW_VALUES |  |
| E311 | HYGIENE of a fire on 13 Oct 2025: D-14 is 29 Sep 2025, the first record day: filled 1, WORDS-ABSENT-MANY | HYGIENE=WORDS_ABSENT_MANY; HYGIENE/WINDOW-NOT-FILLED=FALSE |  |
| E312 | HYGIENE of a fire on 12 Oct 2025: D-14 is 28 Sep 2025, before the record: filled 0 | HYGIENE=WINDOW_NOT_FILLED; HYGIENE/WINDOW-NOT-FILLED=TRUE |  |
| E313 | SHAPE: a minute at -0.09 (gross 0, neither) inside the one pay run is skipped, the run goes on: one run (fifth 2): ONE-WAY | SHAPE=ONE_WAY; SHAPE/ONE-WAY=TRUE; SHAPE/CHOPPY=FALSE; SHAPE/SHAPE-MID=TRUE |  |
| E314 | MOVING: the 10,080 minute ends of the 7 days before D, 5,040 at 0.4 and 5,040 at 0.6: an even count, the median the mean of the two middle values, 0.5; 0.36 over 0.5 is 0.72: MOVING-NORMAL; the norm before m beside (4,320 at 0.4, 720 at 0.5, 5,040 at 0.6: 0.55) gives 0.654545: CALM | MOVING=MOVING_NORMAL | MOVING:V-FIRENORM=MOVING_CALM |
| E315 | LONGRESULT-1D: 8 long fires at 0.3, one entered exactly 4 h before t (it closes exactly at t: closed by t): FADE-PAYS; the closed fades beside count it too: FADE-PAYS | LONGRESULT-1D=LONGS_D_FADE_PAYS | LONGRESULT-1D:V-CLOSED=LONGS_D_FADE_PAYS |
| E316 | OURBOOK: one fire open whose value at t was known before t (e + 120 s = 20 s; the fire at 30 s): the count of fires is known at the fire's t, so the word is known at 30 (rule 20b) | OURBOOK=BOOK_GREEN |  |
| E317 | LONGBOOK: three longs open at 0.5, -0.2 and -0.2: the mean 1/30 and the green share 1/3 written 0.033333 and 0.333333 in the numbers (rule 11b): LONGS-OPEN-MIXED | LONGBOOK=LONGS_OPEN_MIXED |  |
| E318 | HOW-FRESH-W: a DRIFT alarm, a new low the alarm way: the closes own_newlow read are in its numbers (rule 50): PRICE-RUNNING | HOW-FRESH-W=PRICE_RUNNING |  |
| E319 | LONGBOOK: one long open at 0.5 whose TRUTH_PATH row carries DUPLICATE_ROW: the word carries the flag (rule 20: the flags of every row read): LONGS-OPEN-GREEN | LONGBOOK=LONGS_OPEN_GREEN |  |
| E320 | BESTPLAN: a plan net empty FEED_HOLE stops the reading; the word is known when that TRUTH_NET row is (the fire's t in a plant; rule 20) | BESTPLAN=EMPTY:FEED_HOLE |  |
| E321 | OURBOOK: three fires open, one green: the share 1/3 sits exactly at the population's cut 1 (1/3, no finite decimal): fifth 2, the lower (LEVELS rule 10; the cuts kept exact, rule 39): BOOK-BLEEDING | OURBOOK=BOOK_BLEEDING |  |
| E322 | EXIT: the fire's own path empty NO_FILE: the SWINGS columns empty with its reason, and the word known at e + 240 min (rule 38, rule 20b: SWINGS is known at e + 240 min, a path or none) | EXIT=EMPTY:NO_FILE |  |

## 5. Test cases (edition 6): the results (5 Oct 2026, runner jobs; logs work_WRD/JOB<id>.log)

- T2, the hand answers against the reading (job 6877, 20:58Z): edges_check_v14.py (e19171305bb52189) --producer WORDS --tag WORDS --card (this card's part 4) --edges EDGES_WORDS_V6.tsv (e0788bc788c128be) --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES WORDS: 322 cases, 308 settings: PASS; the reading oracle_WORDS_v5.py (8795a9ec04a48c02). Before it, job 6844 with draft d10 and 321 cases: PASS.
- T1, every case through the producer (job 6878): prove_WORDS_v7.py (febc617bc73b2c59): 322 of 322 cases through prod_WORDS_v5.py (477bee53293feee9): PASS (165.1 s). Job 6845: 321 of 321 PASS; the draft d4 (f9c55c67fa505a62) on E316 to E321: E321 fails (BOOK_MIXED, qc 3: the fault of rule 39b), the five others pass.
- Breaks (jobs 6846 to 6848; each patched into the producer in every worker; run on the 152 cases of the new families): 19 of 19 caught: own_book (rule 36) 24 failures, before_le (34) 1, left_out_stops (33b) 2, streak_order (44) 3, swings_neither_splits (37) 2, qc_anyside (39) 5, pct_top_bottom (57) 2, mkt_95 (42) 4, news_status (31b) 1, session_utc (47) 2, filled_15 (48) 2, best_tie_last (30) 1, drift_sum (41) 1, up_int (50) 8, open_minute (33) 3, median_low (43) 1, closed_lt (36) 1, m0_fire (52) 56, lab_market_next (51) 7.
- T3, the first run (jobs 6832 and 6833: draft d4, oracle draft d9, t3_WORDS_v5d 986a5c50cab0743f): 20 Jul 4,145 of 29,095 fire values differed, 17 Sep 8,657 of 53,889; the market families 0 of 23,040 on each day; part C crashed (the T3 script's fault: a level handed as a fraction to edition 4's hand recompute). Each kind explained to the row: (1) the known_at of a word that reads a count of fires: the producer gives the count the fire's t, the reading gave it none (rule 20b: the producer right; the JUDGE 19:48:32Z); (2) a computed fraction in the numbers: the producer 6 decimals, the reading 28 digits (rule 11b: the reading wrong); (3) own_newlow's closes missing from the reading's numbers (rule 50b); (4) the flags of a fade's TRUTH_PATH row (OFF_ROSTER:ATOM) dropped by the reading (rule 20); (5) BESTPLAN empty: the reading took e + 240 min, not the TRUTH_NET row's known_at (rule 20); (6) a value exactly at a cut that is no finite decimal (a drift of 4/3): the draft d4 put it a fifth too high through LEVELS v2's num() (rule 39b: the producer wrong, fixed in d5). The second run (job 6856, d10) found (7): SWINGS on a fire whose path is empty, known at e + 240 min (rule 38), given the fire's t by d10 (fixed in d11). Cases E316 to E322, one per kind.
- T3 (the producer d5; the reading d11, and d10 for the families that do not read SWINGS, where d10 and d11 are the same; t3_WORDS_v5e 0547210001b8b898; the rows of jobs 6849 and 6850): 20 Jul PASS (jobs 6851, 6852, 6879): the 34 fire families at the 115 fires, 29,095 values, 0 differences; the 7 market families at the 1,440 minute ends, 23,040 values, 0; edition 4's 7 families and CODES, 11,520 values, 0; the three percent levels recomputed equal (btc_all_day 1.250401, extreme_6h 1.763568, extreme_day 2.558772). 17 Sep PASS (jobs 6853 to 6856, 6880): the 34 fire families at the 213 fires, 53,889 values, 0 differences; 23,040, 0; 11,520, 0; the levels 1.216059, 1.665737, 2.888515.
- T4, the stamps (jobs 6849 and 6850): every row through stamp_rows: 20 Jul 168,775, 17 Sep 193,569; 0 refused; the fire id form 0 wrong.
- T5, the same bytes: day() twice: 20 Jul 90412d48ec6fb0fd (equal to d4's: no value of 20 Jul sits at a cut that is no finite decimal), 17 Sep 5ce8db8d6b4ce840.
- 1p (board 1p): the population columns of 6 to 19 Jul (rule 60), counted in work_WRD/1p/WORDS_POP_20260706_20260719_V1.tsv (ebb47f99ddc95872); Y2 S10 and C1 S25 hold no value on those days (OPEN Q).


# WORDS: the card (edition 5, the text kept)


Edition 5 (5 Oct 2026, WD1 for the JUDGE lane, PAPER F258): edition 4 (CARD_WORDS_V4.md 038f54187b7a15f8) with the two names of the word rules that DEFINITIONS_OWED_20261005.md (bf5c67a0c8af4b52) gives and the owner ruled K (5 Oct 2026 08:50Z, OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100, ruling 5): codes() (its row 3; rule 29: built) and best_plan() (its row 2; rule 30: defined, UNDEFINED until a producer of the plans' nets per fire is carded, none is today), and the row CODES (codes() at each minute end and at a fire). No family is added: HYGIENE reads codes() and also s('filled'), which has no producer (WORD_FAMILIES_TO_RULE_V2.md row 15); BESTPLAN reads best_plan() (row 13); both are built after the owner's corrections of the word families. Every rule, case and answer of edition 4 stands. Built as prod_WORDS_v4.py, tested with oracle_WORDS_v4.py and prove_WORDS_v6.py on EDGES_WORDS_V5.tsv (169 cases: E1, E2 and E75 answer CODES too, REFUSED), settings SETTINGS_WORDS_V4.tsv. EDGES_WORDS_V4.tsv (b3aea2f7f011c451) is superseded: its T2 (job 6038) found 5 faults of the hand file (E1, E2, E75 without the CODES answer; E156, E157 one-letter words).

# WORDS: the card (edition 4, the text kept)

Edition 4 (5 Oct 2026, the JUDGE lane W2: WORDS edition 3, a draft on the SSD, not in the repo): edition 3 (CARD_WORDS_V3.md 5dd2db6fabe0377e) with rule 28 (OPEN K ruled A: a value its producer writes as a decimal string, as C4 and C7 do, is read as that decimal by raw(), v(), f(), fc(), g(), qc() and the scales, and as written by s()), and the families HOW-BIG (C7 S04 dial_15m) and CONTEXT-HOURS (C1 S19, S20; C4 S09 er_3h_signed), whose inputs passed at 03:00 (the JUDGE's review row of Q3: C4, C6, C7 PASS). Both families are also in E1_WHY_LABELS_V1 with the same rule texts (sha16 equal) and the same floors (E1_WHY_DIALS_V1.json: big_extreme 1.2, big_large 0.6, big_normal 0.3, context_hours_pct 1.0): OPEN E ruled one family each, read from E1_LABELS_V2. Every rule, case and answer of edition 3 stands; E1, E2 and E75 now answer every setting of SETTINGS_WORDS_V3 (REFUSED). Built as prod_WORDS_v3.py, tested with oracle_WORDS_v3.py and prove_WORDS_v4.py on EDGES_WORDS_V3.tsv (153 cases), all under ${DATA_DRIVE}/judge_scratch/words2_e3/va/ (code/ and registers/, beside links to the repo's files); the repo holds edition 2 only, so that its check (EDGES_WORDS_V2, CARD_WORDS_V3) still runs: edges_check_v14 takes the newest settings and reading, and publishing this edition makes it the current one.

Producer WORDS, the word machine: one producer that evaluates every word family of the owner's two rule tables, the families being settings rows, from its inputs' rows. Families of this edition: FUEL, PATH-FUEL (edition 1), BTC, EXTREME, PATH-BTCTURN (edition 2), HOW-BIG, CONTEXT-HOURS (edition 3). Status: defined, built and tested by the JUDGE lane W2 (5 Oct 2026, PAPER F258). Sources: registers/BRIEF_WORDS_V1.md; CARD_WORDS_V2.md; testbed/e1_market_weather/E1_LABELS_V2.tsv (header lines 1 and 2; the rows of FUEL, PATH-FUEL, BTC, EXTREME, PATH-BTCTURN), E1_WHY_LABELS_V1.tsv (header lines 1 to 3), E1_LABEL_DIALS_V2.json (liq_mild_usd, btc_all_day, trend_push_15m, context_hours_pct, extreme_6h, extreme_day), E1_MEASURES_V2.tsv (columns group, order, status, baseline, none_value, min_count, signed; 187b040cbbb3e0e9); SETTINGS_C1_V1.tsv (S16 to S21: old_names btc_15m to btc_day); SETTINGS_C4_V1.tsv (S09: er_3h_signed), SETTINGS_C7_V1.tsv (S04: dial_15m); E1_WHY_LABELS_V1.tsv and E1_WHY_DIALS_V1.json (HOW-BIG and CONTEXT-HOURS: the same rules and floors); SETTINGS_LEVELS_V2.tsv; registers/BASIC_NUMBERS_V1.tsv and each producer's SETTINGS old_names (the map of every input name); the JUDGE's NIGHT_LOG_20261004.md review rows (the producers passed). Old values and old code are never a source: code/labels_v4.py is not read.

## 1. Purpose and meaning

**What it is.** A word is the owner's name for the state of the market at a moment. A family is a list of rules (one row of the table each); its word is the label of the first rule that is true, read in the table's order; the last rule is 'else'. "A word = its fifth condition AND its floor; the fifth says 'high for now', the floor says 'a lot'" (E1_LABELS_V2 line 1). The machine reads the tables as data and gives each family's word at a moment from its inputs' values (their producers' rows) and their fifths (LEVELS). It adds nothing: every rule is the owner's text, every floor the owner's number.

**What it is used for.** The market's words at each minute and at a fire (FUEL: is forced flow running now; BTC: which way BTC is going over its six windows; EXTREME: is the move extreme), and apart from them the truth labels, for grading only, never at the fire (PATH-FUEL: when the fuel was gone; PATH-BTCTURN: when BTC turned).

**How to read it.**
- A word, or empty with its reason. Empty is never the else word: when an input the reading needs is empty, the word is empty with that input's reason.
- FUEL and PATH-FUEL: as edition 1 (CARD_WORDS_V2 part 1).
- BTC (the six windows btc_15m, btc_30m, btc_1h, btc_3h, btc_6h, btc_day, the group 'BTC direction'): BTC-UP-ALL = every window at fifth 4 or 5 (rising, in the top half of the 14 days' sizes) and BTC up 1.088475 percent or more since 00:00; BTC-DOWN-ALL = every window at fifth 2 or less (a fall is a negative fifth, so any fall counts, and so does a rise in the lowest quarter of the sizes: OPEN H) and BTC down 1.088475 percent or more since 00:00; BTC-BOUNCE = 15 min, 30 min and 1 h at 4 or more, 6 h and the day at 2 or less, up 0.3 percent or more in 15 min and down 1 percent or more over 6 h; BTC-PULLBACK the mirror; BTC-MIXED anything else. Read in this order.
- EXTREME: EXTREME-UP = every window at fifth 4 or 5, up 1.822085 percent or more over 6 h and 3.08223 percent or more since 00:00; EXTREME-DOWN the mirror at fifth 2 or less; NOT-EXTREME else.
- PATH-BTCTURN (a truth label): after BTC-UP-ALL at the fire, BTC-TURNED-DOWN-c = the first clock c (15, 30, ... 240 minutes after the fire's minute) at which the 15 min, 30 min and 1 h fifths are all 2 or less; after BTC-DOWN-ALL, BTC-TURNED-UP-c = the first clock at which all three are 4 or more; BTC-NO-TURN = no such word at the fire, or no turn within 240 minutes.
- HOW-BIG (the median roster coin's 15-minute high-low range, C7 S04, percent): EXTREME = 1.2 percent or more; LARGE = 0.6 or more; NORMAL = 0.3 or more; SMALL else. No fifth: the floors alone decide (raw() only).
- CONTEXT-HOURS: UPTREND-HOURS = BTC's 3 h and 6 h returns and the signed 3-hour efficiency ratio (C4 S09: how straight BTC's path was, signed by its net move) all at fifth 4 or 5, and BTC up 1 percent or more over 6 h; DOWNTREND-HOURS the mirror at fifth 2 or less and down 1 percent or more; RANGE-HOURS else. The ratio has no none value (E1_MEASURES_V2), so a 0 is classed by its size.
- Thin: a fifth needs a scale (2,016 values in the 14 days before, LEVELS). BTC's returns have no none value (E1_MEASURES_V2 none_value empty): a 0 is classed by its size like any value (fifth 2 when the cuts are above it), and with no scale every fifth of BTC is empty NOT_FILLED or FEW_VALUES.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)








**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings** (registers/SETTINGS_WORDS_V2.tsv): one row per family and one per rule, in the order the machine reads them (a family read by lab() above its reader). A family row gives the word; a rule row gives that rule's own value at the moment. Rows 1 to 9 and PLANTED are edition 1's (PLANTED now maps the six BTC names too).

| Setting | Kind | Rule (the owner's text, E1_LABELS_V2) | Metrics |
|---|---|---|---|
| FUEL, its 4 rules | family (word) | edition 1 | FUEL, nums_FUEL |
| PATH-FUEL, its 3 rules | family (truth label) | edition 1 | PATH-FUEL, nums_PATH-FUEL |
| BTC | family (word), 5 rules | the first true of the 5 below | BTC, nums_BTC |
| BTC/BTC-UP-ALL | rule 1 | min(g('BTC direction')) >= 4 and raw('btc_day') >= d('btc_all_day') | |
| BTC/BTC-DOWN-ALL | rule 2 | max(g('BTC direction')) <= 2 and raw('btc_day') <= -d('btc_all_day') | |
| BTC/BTC-BOUNCE | rule 3 | min([f('btc_15m'), f('btc_30m'), f('btc_1h')]) >= 4 and max([f('btc_6h'), f('btc_day')]) <= 2 and raw('btc_15m') >= d('trend_push_15m') and raw('btc_6h') <= -d('context_hours_pct') | |
| BTC/BTC-PULLBACK | rule 4 | max([f('btc_15m'), f('btc_30m'), f('btc_1h')]) <= 2 and min([f('btc_6h'), f('btc_day')]) >= 4 and raw('btc_15m') <= -d('trend_push_15m') and raw('btc_6h') >= d('context_hours_pct') | |
| BTC/BTC-MIXED | rule 5 | else | |
| EXTREME | family (word), 3 rules | the first true of the 3 below | EXTREME, nums_EXTREME |
| EXTREME/EXTREME-UP | rule 1 | min(g('BTC direction')) >= 4 and raw('btc_6h') >= d('extreme_6h') and raw('btc_day') >= d('extreme_day') | |
| EXTREME/EXTREME-DOWN | rule 2 | max(g('BTC direction')) <= 2 and raw('btc_6h') <= -d('extreme_6h') and raw('btc_day') <= -d('extreme_day') | |
| EXTREME/NOT-EXTREME | rule 3 | else | |
| PATH-BTCTURN | family (truth label), 3 rules | the first true of the 3 below | PATH-BTCTURN, nums_PATH-BTCTURN |
| PATH-BTCTURN/BTC-TURNED-DOWN-{c} | rule 1 | first_clock(lambda c: max([fc(c, 'btc_15m'), fc(c, 'btc_30m'), fc(c, 'btc_1h')]) <= 2) if lab('BTC') == 'BTC-UP-ALL' else None | |
| PATH-BTCTURN/BTC-TURNED-UP-{c} | rule 2 | first_clock(lambda c: min([fc(c, 'btc_15m'), fc(c, 'btc_30m'), fc(c, 'btc_1h')]) >= 4) if lab('BTC') == 'BTC-DOWN-ALL' else None | |
| PATH-BTCTURN/BTC-NO-TURN | rule 3 | else | |
| HOW-BIG | family (word), 4 rules | the first true of the 4 below | HOW-BIG, nums_HOW-BIG |
| HOW-BIG/EXTREME | rule 1 | raw('dial_15m') >= d('big_extreme') | |
| HOW-BIG/LARGE | rule 2 | raw('dial_15m') >= d('big_large') | |
| HOW-BIG/NORMAL | rule 3 | raw('dial_15m') >= d('big_normal') | |
| HOW-BIG/SMALL | rule 4 | else | |
| CONTEXT-HOURS | family (word), 3 rules | the first true of the 3 below | CONTEXT-HOURS, nums_CONTEXT-HOURS |
| CONTEXT-HOURS/UPTREND-HOURS | rule 1 | f('btc_3h') >= 4 and f('btc_6h') >= 4 and f('er_3h_signed') >= 4 and raw('btc_6h') >= d('context_hours_pct') | |
| CONTEXT-HOURS/DOWNTREND-HOURS | rule 2 | f('btc_3h') <= 2 and f('btc_6h') <= 2 and f('er_3h_signed') <= 2 and raw('btc_6h') <= -d('context_hours_pct') | |
| CONTEXT-HOURS/RANGE-HOURS | rule 3 | else | |
| CODES | value (edition 5, rule 29) | codes(): the fire's code strings (DEFINITIONS_OWED_20261005 row 3, ruled K) | CODES (nobody reads it yet: HYGIENE waits for filled) |
| PLANTED | the test family: its rules are planted by a case | (the case's rules) | none: no reader |

The floors (E1_LABEL_DIALS_V2.json, the owner's, never changed): btc_all_day 1.088475 percent, trend_push_15m 0.3, context_hours_pct 1.0, extreme_6h 1.822085, extreme_day 3.08223, big_extreme 1.2, big_large 0.6, big_normal 0.3 percent, liq_mild_usd 50,000 dollars.

**The families not added, and what each waits for** (the inputs mapped through BASIC_NUMBERS_V1.tsv and each producer's SETTINGS old_names; the producers passed are those of the JUDGE's review rows, 03:07 UTC):

| Family (table) | Waits for |
|---|---|
| ALTS | its 14-day minute scale: C2 S08 on 3 to 16 Sep needs every roster coin's book_ticker packs of 12 days (C2 reads C1's coin rows); not built tonight |
| POSITIONING (both), FLOW, STRETCH, REGIME, BOOKS | a fires-base fifth (LEVELS v2 rows E1.funding_z, E1.taker, E1.whale_net, E1.pos_6h, E1.disp_15m, E1.depth_thin_z have producer 'none yet': no source of the input at the fires of 14 days); REGIME also C5, BOOKS also D3; E1 S07 is ZERO_SPREAD all of 17 Sep |
| HEAT, PATH-HEAT | heat (C6 S07 is NO_INPUT: not wired to C7); dial_2h (C7 S07) is now readable (rule 28) |
| WHY-DRIVER (both), WHY-SCOPE (both) | dial_5m, dial_15m (C7, readable now: rule 28), depth (D3 and a fires base), liq_latch (no producer), disp_15m, part_up_1h, part_dn_1h (C5), side (no producer), the NEWS family (none) |
| HOW-FRESH (both) | side, up and own_newlow (no producer; OPEN F), ALARM-KIND |
| ALARM-KIND (both), REFIRE (both), TRIGGER, TREND | g_ret_60s, g_r60_sig, g_refire_n45, ff_same_coin_60m, g_band_official, g_trend: no producer names them |
| OURBOOK, CROWD, DAY, PACE | qc(): the as-of fifth over the same-side fires of the days before has no producer (DAY's v() input is Y2 S10); ff_open_n, crowd_30m_n, ff_fires_30m, ff_fires_60m have none |
| STREAK, SESSION, FUNDINGCLOCK, PERIOD, HYGIENE, MOVING, MKT-1D, MKT-7D, MKT-14D, MKTTURN, CONTEXT-DAYS (both), the six RESULT, two SIDEPAY, SIDETURN, LONGBOOK, SHORTBOOK | their inputs (ff_streak_failed_any, session, min_to_funding, period, filled (codes() is built: rule 29), move_range_1h_x7d, btc_chg_1d, 7d, 14d, res_*, gap_*, open_*) have no producer |
| EXIT, SHAPE, SEQUENCE, BESTPLAN, PATH-BTC | the outcome fifths q() and drift() (truth producers not passed), best_plan() (defined, rule 30: UNDEFINED until a producer of the plans' nets per fire is carded) |
| the 37 families of WORD_FAMILIES_TO_RULE_V2.md | the owner's corrections of their inputs' definitions (ruling 8), then their own launch |

**The scale and the limits** (T6, 17 Sep 2026, job 5053). The cuts of BTC's six returns from the 14 days before (20,160 values each, every minute present), percent: btc_15m 0.033013, 0.0744805, 0.149069; btc_30m 0.04715925, 0.106131, 0.21236525; btc_1h 0.06255875, 0.1482085, 0.296355; btc_3h 0.1053055, 0.2573115, 0.51602475; btc_6h 0.149868, 0.3595555, 0.71456325; btc_day 0.154163, 0.5125755, 1.21605875 (fifth 5 above the third). At the 1,440 minute ends BTC is BTC-MIXED 1,438 and BTC-UP-ALL 2; EXTREME is NOT-EXTREME 1,440; PATH-BTCTURN is BTC-NO-TURN 1,438 and BTC-TURNED-DOWN-c 2; FUEL and PATH-FUEL as edition 1 (FUEL-SOME 830, NO-FUEL 410, SHORT-SQUEEZE 141, LONG-FLUSH 59). At the 109 fires BTC-MIXED 108, BTC-UP-ALL 1, NOT-EXTREME 109, BTC-NO-TURN 108, BTC-TURNED-DOWN-c 1; at the 12 sample fires' windows ending at e BTC-MIXED 12, NOT-EXTREME 12. 17 Sep was a quiet BTC day: the rules' other branches are proven by the cases of part 4 only.

## 2. Inputs and outputs

**Inputs**, for a day D. A family row's inputs column (SETTINGS_WORDS_V2.tsv) maps each name it reads to a producer's setting ('btc_15m=C1.S16'); a name's value is that setting's row, its fifth LEVELS edition 2 on that setting's LEVELS row (rule 24).

| Name | Value, raw() | Fifth, f() and fc() | Days read |
|---|---|---|---|
| long_liq_60s, short_liq_60s | A1 S12, S13 (prod_A1_v1.py) | LEVELS v2 rows A1.S12, A1.S13 (SETTINGS_LEVELS_V2: minute end, 14 days, none 0, min_count 2,016) | as edition 1 |
| wave_min_15m | A4 S01 (prod_A4_v1.py) | the row made from E1_MEASURES_V2 wave_min_15m (minute end, 14 days, none 0, min_count 2,016, signed no) | as edition 1 |
| btc_15m, btc_30m, btc_1h, btc_3h, btc_6h, btc_day | C1 S16 to S21 (prod_C1_v1.py: BTC's mid return over 15 min, 30 min, 1 h, 3 h, 6 h and since 00:00 UTC, percent, a Decimal of 6 places; scope BTC, minute end) | the rows made from E1_MEASURES_V2 (minute end, 14 days, no none value, min_count 2,016, signed yes) | BTC, EXTREME: D; PATH-BTCTURN: D and D+1 (a clock after 24:00); the scales: D-14 to D (D+1's scale reads D-13 to D) |
| the groups | E1_MEASURES_V2.tsv column group: its ACTIVE rows in the order of the column order ('BTC direction' = btc_15m, btc_30m, btc_1h, btc_3h, btc_6h, btc_day) | | |
| dial_15m | C7 S04 (prod_C7_v1.py: the median roster coin's 15-minute high-low range, percent, written as a decimal string; market, minute end; flags BAD_ROW:<coin> for a counted coin's bad row) | none read (raw() only) | D |
| er_3h_signed | C4 S09 (prod_C4_v1.py: BTC's 3-hour efficiency ratio signed by its net move, a decimal string; scope BTC, minute end) | the row made from E1_MEASURES_V2 (minute end, 14 days, no none value, min_count 2,016, signed yes) | D; its scale D-14 to D-1 |
| a register column | the producer setting the family row maps it to (v(), s()) | qc(): the record 'qc:<P>.<S>' the caller hands in | the day of the moment |
| the floors and rules | E1_LABEL_DIALS_V2.json; E1_LABELS_V2.tsv, each rule checked against its sha16 in the settings; E1_MEASURES_V2.tsv against 187b040cbbb3e0e9 | | |
| at a fire e | each producer's at(e) rows of the windows ending at e ('<S>.fire_second_off', or the setting's own row for a fire-second setting) | with D's cuts | the day of e |

The inputs come as arguments (STEP2 skill 5): inputs = {'<P>': {d: (rows, manifest)} for each producer P a family maps, 'LEVELS': {d: ({'<P>.<S>': record, 'qc:<P>.<S>': record}, manifest)}, 'COLS': {column: {as_of_us: row}} (PLANTED's planted columns), 'at': {'<P>': (at() rows, manifest)}}; a record is LEVELS v2's lv_for(): (cuts or reason, few_off cuts, min_count_off cuts, counts, known_at). When inputs is None the machine calls A1, A4 and C1 (MODULES) and LEVELS v2's functions itself, only for the days and scales a reading asks. C1's history days may come from C1's own BTC job (prod_C1_v1._run with no roster, the job its day() runs for BTC whatever the roster, C1 rule 10): on 17 Sep its 20,160 BTC rows equal C1.day()'s (job 5040).

**Outputs**, per setting, for the market (MARKET):
- day(D): every family at the 1,440 minute ends m of D (00:00 to 23:59), every rule's value, the numbers ('<family>.nums') and the no-state word beside ('<family>.nostate_off'); a word family as of m; a truth label of a fire whose last full minute is m, evaluated at m + 240 min and as of it.
- at(e, coin): a word family at the last full minute of e, '<family>.fire_second_off' beside; a truth label empty HINDSIGHT; the market's words whatever coin is named.
- truth(e0, P): every truth label of the fire e0 at P (at or after e0; when not given m0 + 240 min).
- The row CODES (edition 5, rule 29): codes() at each of the 1,440 minute ends (day) and at the last full minute of a fire (at), with 'CODES.fire_second_off' beside (the windows ending at e, as of e); its value the list of the 14 code strings ('[222222 ---2--- --- -- -------- --------- --- ----- 11-------1 --- ----- ----- ------ ------]'); no reason but NOT_YET (rule 4).
- families= in each call: the families computed (default all); a family read by lab() is read when needed (rule 25).
- A row is (MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags). A word is a string: the owner's label, its clock filled in (BTC-TURNED-DOWN-15). A rule row's value is TRUE, FALSE or a clock. The numbers are a string (rule 11), a group's fifths as a list ('g:BTC direction=[4 4 4 4 4 5]').
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | WORDS (prod_WORDS_v2.py), A1, A4, C1, LEVELS v2, their readers and stamper, the settings files, each with sha16 |
| source | the two rule tables, the two dials files, E1_MEASURES_V2.tsv, and every file the inputs read for the days read, each with sha16 |
| as_of | m for a word at a minute end; e for the fire-second variant; for a truth label the moment P it is evaluated at |
| known_at | the latest known_at of the rows the reading read (a fifth's is LEVELS's: the later of its value's and its cuts'); when none is read, as_of |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s (A1's: a word is as fresh as its inputs) |
| stale | the stale of the empty input that stopped the reading; false when a word is given |
| empty_reason | none, or the reason |

- Beside, switched off: '<family>.nostate_off' (rule 5); '<family>.fire_second_off' (rule 18).
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, FEW_VALUES, NOT_FILLED, HINDSIGHT, NOT_YET, UNDEFINED, BOOK_HOLE, TOP_HOLE
- The first six are A1's, BOOK_HOLE C1's (a stale reason: no top of book standing within 30 s), TOP_HOLE C4's and C7's (a stale reason, C4 rule 4), BAD_INPUT also the machine's for a string that is no decimal (rule 28), FEW_VALUES and NOT_FILLED LEVELS's, passed on from the input that stopped the reading; HINDSIGHT, NOT_YET and UNDEFINED the machine's (edition 1).
- Flags: USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT, BAD_ROW
- These are A1's, passed on through A4 and LEVELS on the rows the reading read (C1's BTC rows carry none; C7's and C4's rows carry BAD_ROW:<coin> for a counted coin's bad row); an empty word carries none (A1 rule 10). WORDS adds no flag.

## 3. Where the information comes from, and how it is processed

**Source.** The owner's tables, read as data: E1_LABELS_V2.tsv (columns family, block, label, rule, definition, inputs, floors, minute) and E1_WHY_LABELS_V1.tsv (family, minute, label, rule, meaning); their floors E1_LABEL_DIALS_V2.json (key 'dials', each dial's 'value') and E1_WHY_DIALS_V1.json (each dial's 'value'). The inputs are their producers' rows: A1 (prod_A1_v1.py), A4 (prod_A4_v1.py), C1 (prod_C1_v1.py) and LEVELS edition 2 (prod_LEVELS_v2.py); the groups and each name's scale rulings from E1_MEASURES_V2.tsv. Never the old record, never the old labels code.

**Processing.** Each line is a requirement; its ruling is in brackets. The machine (1 to 12 and 1b), the clocks (13 to 16), the calls (17 to 22), edition 2's (23 to 27).

1. The families are settings rows. Each family row names its table and family and maps every name it reads (a measure or a register column) to a producer's setting ('btc_15m=C1.S16'); each rule row holds its order, its label and the sha16 of its text, and the floors it reads with their values. A rule missing from the table, a rule whose text differs from its sha16, a floor missing from the dials file or whose value differs from the settings stops the run: nothing is given (REFUSED) [brief section 2: the floors are the owner's numbers, never changed; A1 rule 15].
1b. The table of groups and LEVELS rows, E1_MEASURES_V2.tsv, is checked against its sha16 (187b040cbbb3e0e9) when the machine loads: a changed table stops the run, nothing is given (REFUSED) [as rule 1: a group's members and a name's scale rulings are the owner's rows; E75].
2. The dialect is the table's (E1_LABELS_V2 line 2, E1_WHY_LABELS_V1 line 2). A rule is an expression of Python's grammar limited to: and, or, not; the comparisons <, <=, ==, !=, >=, >, in, not in; + and -; numbers, strings, lists, tuples; 'x if c else y'; 'lambda c:' as the argument of first_clock; one generator inside sum, min or max; the functions of rule 3; str.count. The text 'else' is a rule that always holds. Anything else, a name the dialect does not define, a floor the dials file does not have, lab() of a family not above it, f() or fc() of a name the family row does not map or that has no LEVELS row (rule 24), raw() of a name not mapped, g() of a group not in E1_MEASURES_V2.tsv or with an ACTIVE member not mapped, v(), s() or qc() of a column neither mapped nor planted, q() or drift() of a column not planted, makes the family empty UNDEFINED at every moment, decided when the table is loaded, before any input is read.
3. The functions, each reading its row at the moment of the reading (rule 4):
   - f('m'): LEVELS edition 2's fifth of the setting m is mapped to (rule 24): 1 for the setting's none value (0 for A1 and A4; BTC's returns have none: OPEN I), else 2 to 5 for the quarters of the sizes, negative for a negative value [LEVELS rule 10; OPEN H].
   - raw('m'): the value of the setting m is mapped to (dollars, a count, a percent).
   - d('name'): the floor's value in the table's own dials file (E1_LABEL_DIALS_V2.json for E1_LABELS_V2, E1_WHY_DIALS_V1.json for E1_WHY_LABELS_V1).
   - lab('F'): the word given to family F at the same moment; in a truth label, F's word at the fire (rule 16).
   - g('group'): the list of the fifths of the group's members: the rows of E1_MEASURES_V2.tsv whose column group is the group and whose status is ACTIVE, in the order of the column order (OPEN G), each read through the setting the family row maps it to; a member whose fifth is empty dropped, its known_at, stale and flags with it [the dialect: NONE members dropped]; when every member is empty, empty with the first member's reason and stale. A planted group of PLANTED (group:) is read the same way.
   - v('col'), s('col'): the value of the row of the setting the family row maps the column to, at the moment, its known_at gated as every row (rule 4); at a fire, in the fire-second variant, that producer's row of the window ending at e (OPEN J). qc('col'): that row classed by LEVELS rule 10 with the as-of record 'qc:<P>.<S>' the caller hands in (the same-side fires of the days before: no producer gives it tonight, so no family reading qc() is added). A planted column of PLANTED ('*=COLS', not mapped) is read as edition 1 read it.
   - q('col'): the outcome fifth of the fire (hindsight): the column's row of the fire.
   - fc(c, 'm'): the fifth of measure m at clock c (hindsight, rule 14); drift(c, 'group'): the group's drift row at clock c (hindsight).
   - first_clock(cond): rule 15.
   - abs, min, max, sum: as Python; a list's members are read left to right.
   - codes(): rule 29 (edition 5). best_plan(): rule 30 (edition 5).
   - own_newlow(c, n), and the names side, up and c of E1_WHY_LABELS_V1: UNDEFINED until their producers are carded (OPEN F).
4. The moment of the reading: a word at a minute end m reads the rows of m; at a fire it reads the rows of the last full minute (A1 rule 12), and its variant the rows of the windows ending at e; a truth label reads the fire's rows and the clocks. A row whose known_at is after the moment P the family is evaluated at is never read: the reading stops, NOT_YET.
5. The order and the empty law: a rule is read left to right, the Python way: the part after 'and' only when the part before holds, after 'or' only when it does not, 'x if c else y' reads c first. When the reading meets an empty input (a value, a fifth, a word read by lab(), a row at a clock), it stops: the family's word is empty with that input's reason and stale [the JUDGE, PAPER F258: a word whose input is empty is empty with the input's reason; OPEN A]. Beside, switched off, '.nostate_off': the table header's no-state law ("a missing fifth fails every comparison"): an empty input is a missing value that fails every comparison (== and != too), a list holding one has a missing max, min, sum and abs, and the reading goes on to the else word; lab() reads the other family's '.nostate_off' word.
6. First true: the rules are read in the table's order; the word is the label of the first rule that holds; a rule holds when its value is neither False nor None (True, a clock); 'else' always holds [E1_LABELS_V2 line 1; OPEN B].
7. A label with '{c}' takes the rule's value: FUEL-GONE-{c} with the clock 15 is FUEL-GONE-15.
8. Comparisons are exact: the values and the floors as decimals (A1's dollars are whole; the floor 50000.0 of the dials file is 50,000; C1's returns are Decimals of 6 places and the floor 1.088475 is that decimal), a fifth an integer [A1 rule 2].
9. At a floor: '>=' holds at the floor exactly: 50,000 dollars is at least liq_mild_usd; 49,999 is not.
10. At a cut: the fifth is LEVELS's, and a value exactly at a cut falls in the lower fifth [LEVELS rule 10, OPEN E]: a value exactly at the middle cut is fifth 3, so not '>= 4'; a value exactly at cut 1 is fifth 2, so '<= 2'.
11. The numbers of a word ('<family>.nums'): every input the reading read, once each, in the order first read, written 'fn:args=value' and separated by one space (f:short_liq_60s=5 raw:short_liq_60s=60000 d:liq_mild_usd=50000); a list as [a b]; empty, with the word's reason, when the word is empty [REST_CLASSES_V1 W1; E1_WHY_LABELS_V1 line 3: every word is written with its numbers].
12. The rule rows ('<family>/<label>'): each rule read alone at the moment, not in the order: TRUE, FALSE, a clock, or empty with the reason where its own reading stops (rule 5).

The clocks:

13. Hindsight: a family is a truth label when one of its rules calls q(), fc() or drift(), or lab() of a truth label. A truth label is never a word at the fire: at(e) gives it, and each of its rule rows, empty HINDSIGHT without reading any input; only day() and truth() evaluate it, at a moment after the fire [brief section 1: a rule that reads hindsight is a truth label, never a word at the fire]. FUEL, BTC and EXTREME are words; PATH-FUEL and PATH-BTCTURN are truth labels (fc).
14. A clock: c is 15, 30, 45, ... 240 minutes, 16 clocks [E1_LABELS_V2 PATH-FUEL: "the first clock (15, 30, ... 240)"]. The fire's minute m0 is its last full minute end (A1 rule 12; m0 = e0 for a fire exactly at a minute end). Clock c is the minute end m0 + c min; fc(c, 'm') is LEVELS's fifth of m's minute-end row at m0 + c min, with the cuts of the UTC day of m0 + c min [LEVELS rule 11; OPEN D].
15. Never past the moment: a truth label evaluated at P reads clock c only when m0 + c min is at or before P, and a row only when its known_at is at or before P. first_clock(cond) reads the clocks in order, 15 first: at a clock not yet passed at P the reading stops, NOT_YET; where cond's reading stops on an empty input, the word is empty (rule 5); the first clock where cond holds is the value; when all 16 have passed and none holds, the value is None (the rule does not hold).
16. lab('FUEL') (and lab('BTC')) in a truth label is that family's word at the fire: FUEL at m0, the row day() gives at m0 and at() gives at the fire.

The calls:

17. day(D): every family at the 1,440 minute ends m of D: a word family evaluated at P = m; a truth label for a fire whose last full minute is m, evaluated at P = m + 240 min and as of P (OPEN C); the clocks after 24:00 read D+1's rows and D+1's cuts.
18. at(e, coin): a word family at the last full minute m_r of e: the same function on the same rows as day() at m_r, so the two cannot disagree; beside, switched off, '.fire_second_off': the family read on the windows ending at e (each mapped producer's row of the window ending at e: its '.fire_second_off' row, or its own row for a fire-second setting; their fifths with the cuts of D, LEVELS rule 11), as of e; a truth label empty HINDSIGHT (rule 13). The market's words whatever coin is named.
19. truth(e0, P): every truth label of the fire e0 at P; P before e0 is refused (an error); when P is not given, m0 + 240 min.
20. Stamps: known_at the latest known_at of the rows read, as_of as in rules 17 to 19; stale and flags as part 2 (an empty word carries no flag; a word carries the flags of every row it read) [A1 rule 10]; the 8 stamps through A1's stamper, which refuses a value beside a reason and a known_at after as_of.
21. A changed input file stops the run (A1 rule 15), and so does a changed rule or floor (rule 1): REFUSED, nothing given.
22. The same inputs give the same rows: no clock, no randomness, no file written.
23. PLANTED, the test family: its rules, floors, groups and extra names ('map:<name>:<P>.<S>') come from the case; its planted columns ('*=COLS') are read as edition 1 read them; 'cols:off' takes them away. It is loaded only when a case plants it; it has no reader.
24. The LEVELS row of a mapped name: SETTINGS_LEVELS_V2.tsv's row '<P>.<S>' when it has one (A1.S12, A1.S13); else one made from the name's E1_MEASURES_V2 row when that row is ACTIVE with baseline minutes or fires: base minute end (minutes) or fires (fires), 14 days, its none_value (empty: no none class), min_count and signed; else none (a register column: no fifth, so f() and fc() of it are UNDEFINED). A day's scale is LEVELS v2's levels_of() and lv_for() on the setting's rows of the 14 days before (rule 1 of LEVELS: D-14 to D-1), a fifth its class_row() [LEVELS v2 rules 1 to 13; edition 1's A4.S01 row is now made the same way, with the same fields]. A fires base needs the input's value at each fire of the 14 days (LEVELS rule 18); the machine has no such source, so a family reading a fires-base fifth is not added (part 1).
25. families= names the families a call computes; the default is every family of the settings; a family read by lab() is read when needed, named or not; a family's rows are the same whichever others are named.
26. With no inputs the machine calls an input producer itself, only that of a row or scale a reading asks for (A1, A4 and C1: their day() and at()), never the old record.
28. A value its producer writes as a decimal string (C4 and C7 write '0.995033', '1') is read as that decimal by raw(), v(), f(), fc(), g() and qc() and in the scales of LEVELS; a string that is no finite decimal is no number: empty BAD_INPUT, its stale kept; s() reads the row as written [OPEN K, A: C4 and C7 cards; LEVELS v2's functions and the comparisons take numbers].
27. The order of the families is the settings'; a truth label stands below every family its lab() reads (PATH-FUEL below FUEL, PATH-BTCTURN below BTC), so lab() of a family not above is UNDEFINED (rule 2).

Edition 5's rules:

29. codes() [DEFINITIONS_OWED_20261005 row 3, ruled K, ruling 5: "The fire's code strings, one per E1 group, one character per ACTIVE measure: its fifth 1 to 5 from LEVELS (passed), '-' when empty, so L:84 counts the absent fifths as written (its 10 is the owner's)"]:
   a. The groups: every group of E1_MEASURES_V2.tsv (column group), in the order of each group's first row in the table [OPEN N, A]; 14 today: BTC direction, BTC trend quality, BTC stretch, BTC volatility, Market volatility, Breadth, Alts vs BTC, Dispersion / regime, Liquidations, Whale flow, Taker flow, Funding / basis, Liquidity, Our alarms.
   b. The members of a group: its ACTIVE rows in the order of the column order (rule 3); 78 today.
   c. A member's character: when the row CODES maps it to a producer setting with a LEVELS row (rule 24), its fifth read as f() reads it (rule 3: LEVELS's class_row on the row of the moment and the cuts of the day of the minute; at a fire, in the fire-second variant, the window ending at e), written by its size, 1 to 5 (a fifth -3 is written 3) [OPEN O, A]; '-' when that fifth is empty (an empty value, FEW_VALUES, NOT_FILLED, any reason) or the row CODES does not map the member [OPEN L, A].
   d. An empty fifth never stops the reading: the dash is the value (the empty law of rule 5 does not apply to it, nor the no-state law); a row known after the moment stops it, NOT_YET (rule 4).
   e. The value: the list of the strings, written as rule 11 writes a list ('[222222 ---2--- ...]'); its numbers 'codes=[...]'; known_at the latest known_at of every member row read (a dash's row too); the flags those of the members with a fifth (rule 20).
   f. codes() takes no argument (with one it is UNDEFINED, rule 2) and reads the map of the row CODES, whoever calls it, never the calling family's.
   g. The row CODES: codes() at the 1,440 minute ends of D (day) and at the last full minute of a fire (at), with CODES.fire_second_off beside (rule 18); computed when families= is not given or names CODES (rule 25). Its map (SETTINGS_WORDS_V4): long_liq_60s A1 S12, short_liq_60s A1 S13, wave_min_15m A4 S01, btc_15m to btc_day C1 S16 to S21, er_3h_signed C4 S09: the names whose 14-day scales WORDS reads today. dial_15m is a dash (its scale is not among WORDS's inputs: HOW-BIG reads its raw value only); every other member waits for its producer and its scale.
30. best_plan() [DEFINITIONS_OWED_20261005 row 2, ruled K: "The name of the fixed plan with the highest net on this fire, empty when no plan nets above 0 (L:70's own words); built once a producer of the plans' nets per fire (FIRE_PLANS) is carded: none is today"]: defined so; a rule that calls it is UNDEFINED at every moment (rule 2) until a producer of the plans' nets per fire is carded and the family row maps it; when built it reads hindsight (rule 13).

**Open choices**, the recommended first, ruled by the JUDGE (4 Oct 2026, PAPER F258), each kept beside the others:
- OPEN A, the empty law: A. the reading stops at the first empty input it meets in its order (rule 5), so a word decided before an empty input is given (LONG-FLUSH when only the wave's fifth is empty); B. the word is empty when any input the family names is empty, whatever the order; C. the table header's no-state law: an empty input fails every comparison, so the else word is given. Ruled A. C is carried beside ('.nostate_off'); B is written here. A and B differ only where a later rule's input is empty and an earlier rule holds (on the standard days: a missing scale, FEW_VALUES or NOT_FILLED).
- OPEN B, a rule's truth: A. a rule holds when its value is neither False nor None; B. Python's truth (a value 0 would not hold). Ruled A. No rule of FUEL or PATH-FUEL gives 0: a clock is 15 to 240.
- OPEN C, PATH-FUEL in day(): A. at each minute end m, the label of a fire at m, evaluated at m + 240 min and as of it; B. at each minute end m, the label of the fire at m - 240 min, evaluated at m. Ruled A: a row stands for its fire minute and its stamp says when it is known.
- OPEN D, the cuts at a clock: A. the cuts of the UTC day of the clock (LEVELS rule 11); B. the cuts of the fire's day. Ruled A: one fifth per minute whoever reads it. Case N4 is where they differ.
- OPEN E, a family in both tables (WHY-DRIVER has 12 rows in E1_LABELS_V2 and 13 in E1_WHY_LABELS_V1): the family row names its table; ruled family by family when it is added; the machine never merges two tables. Not used by FUEL, PATH-FUEL, BTC, EXTREME or PATH-BTCTURN.
- OPEN F, the names without a definition the machine can follow (best_plan(), codes()) or without a producer of their inputs (own_newlow, side, up, the minute c of E1_WHY_LABELS_V1): UNDEFINED until the owner defines them. Not used by FUEL, PATH-FUEL, BTC, EXTREME or PATH-BTCTURN. Edition 5: the owner defined both names (ruling 5): codes() is rule 29, best_plan() rule 30; own_newlow, side and up are carded by the JUDGE lane WI (CARD_NEWLOW_V1, CARD_SIDE_V4) and join with their families.

Edition 2's open choices, the recommended first, ruled by the JUDGE lane W2 (5 Oct 2026, PAPER F258):
- OPEN G, a group's members: A. the group's ACTIVE rows of E1_MEASURES_V2.tsv, in the order of the column order; B. every row of the group, a row with no fifth (WORD, NO-READING, DROPPED-DUPLICATE-OF) empty and dropped by g(). Ruled A: the table's header says "ACTIVE has a fifth". They differ where a row that is not ACTIVE is not mapped: B makes the group UNDEFINED (E64; the break group_all).
- OPEN H, the owner's '<= 2' and '>= 4' on a signed measure: A. LEVELS's fifth, as edition 1 ruled (the sign kept: a fall of any size is -2 to -5, so it is at most 2; a rise in the lowest quarter of the sizes is 2, so it counts as at most 2 too); B. a 1 to 5 scale over the signed values (1 the deepest fall), which the owner's dialect line ("the fifth, 1..5") may mean but no record defines. Ruled A (no record defines B; the floors in real units carry the size: BTC-DOWN-ALL needs the day down 1.088475 percent). E82 is where they differ; B is not built.
- OPEN I, a 0 of a measure with no none value: A. classed by its size (LEVELS v2 rule 6), so 0 is fifth 2 under a scale and empty without one; B. fifth 1 as for the dollars. Ruled A (E1_MEASURES_V2: none_value empty for BTC's returns). E84, E90.
- OPEN J, a mapped register column at a fire: A. in the fire-second variant the producer's row of the window ending at e, as raw() reads it; B. the last full minute's row in both (edition 1's reading note G5). Ruled A for a mapped column (its producer has that row); B stays for a planted column. E73.
- OPEN K, a value its producer writes as a decimal string (C4 and C7 write '0.995033'): A. read as that decimal by raw(), v(), f(), fc(), g() and the scales, and as written by s(); B. as written, so a comparison with a floor cannot run. Ruled A (edition 3, rule 28): it is what HOW-BIG and CONTEXT-HOURS need; E110 to E113, the breaks decimal_raw and decimal_s.
- OPEN E for HOW-BIG and CONTEXT-HOURS: the rows of E1_WHY_LABELS_V1 have the same rule texts (sha16 fb2b3abd12bacee0, 513bdaef472a6e40, cfa899648069f420; 7d4b3362e032a58e, 7dfa7a3762a3a1c1) and E1_WHY_DIALS_V1.json the same floors: A. one family each, read from E1_LABELS_V2; B. two families of the same name (the machine keys a family by its name, so B needs a second name). Ruled A.

Edition 5's open choices, the recommended first (WD1 for the JUDGE lane, 5 Oct 2026, PAPER F258; built as A, for the JUDGE to rule):
- OPEN L, an ACTIVE member the row CODES does not map: A. a dash (absent), so L:84 counts it, as the ruled text says ("'-' when empty ... counts the absent fifths"); B. codes() UNDEFINED until every ACTIVE member is mapped. A: under B HYGIENE could never be read while 68 of the 78 members wait. E155 to E157 are where they differ.
- OPEN M, best_plan() when no plan nets above 0: A. the ruled text, empty (no name); B. 'SKIP' (E1_LABELS_V2 line 70: "SKIP when none is positive"), so the word is BEST-SKIP. Not built today: put to the owner when a plans producer is carded.
- OPEN N, the order of the groups: A. each group's first row in E1_MEASURES_V2.tsv; B. by name. They differ in CODES's value and the numbers only (E155, E163); the count of dashes is the same.
- OPEN O, a negative fifth's character: A. its size (-3 written 3: "its fifth 1 to 5"); B. a sign mark. A: a '-' for the sign would count a fall as an absent digit in L:84 (E158).

## 4. Edge cases

Each case is a planted input and its exact answer. Two kinds of plant:
- **rows** (most cases): the inputs' rows are fed straight to the machine, since the machine's edges need values and fifths that A1 and LEVELS give only through 14 days of planted history: day D = 21 Aug 2026, m = 12:00 unless said; every minute end of D and D+1 holds long_liq_60s 0, short_liq_60s 0 and wave_min_15m 0, each known at its minute end, no flag; the cuts of D and of D+1 are 300, 2,000, 12,000 dollars for long and short and 1, 2, 4 for the wave count, known at the day's 00:00; each fifth is LEVELS's own function (class_row) on the row and the cuts. So with the planted cuts: 0 is fifth 1, 1 to 300 dollars fifth 2, 301 to 2,000 fifth 3, 2,001 to 12,000 fifth 4, more fifth 5; a wave count 1 is fifth 2, 2 fifth 3, 3 and 4 fifth 4. At a fire the windows ending at e hold the last full minute's values unless planted. "Minute k" is the minute end m + k min.
- **files** (E50 to E57): raw liquidation rows planted as Tardis files (plant_A1_v1.py, with LEVELS's history items of prove_LEVELS_v1.py), so that A1, A4 and LEVELS run underneath. The history H is 2,016 long and 2,016 short rows of BTC, one a minute from D-3 00:00:30, of 100, 200, 300, 400 dollars in turn: the market cuts of both sides are 175, 250 and 325 (LEVELS N7); no minute of the 14 days reaches 100,000 dollars, so the wave count's scale is empty FEW_VALUES (n 0).

In the EDGES file a word is written for the checker (edges_check_v14 takes capitals and '_' only): '-' as '_', and a clock word without its clock, which its rule row and its numbers give (FUEL-GONE-15 is PATH-FUEL=FUEL_GONE with PATH-FUEL/FUEL-GONE-{c}=15). Times are seconds from m.

**Shared by every producer built on another producer (the input cases N1 to N8 of the skill):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty, NO_FILE | short empty NO_FILE | FUEL empty NO_FILE, not stale; beside, no-state: FUEL-SOME |
| N1b | input empty, TRADES_HOLE | short empty TRADES_HOLE | FUEL empty TRADES_HOLE, stale |
| N1c | input empty, THIN_FEED | short empty THIN_FEED | FUEL empty THIN_FEED, stale |
| N1d | input empty, BAD_INPUT | short empty BAD_INPUT | FUEL empty BAD_INPUT, not stale |
| N1e | input empty, ALL_COINS_EMPTY | short empty ALL_COINS_EMPTY, stale (both coins out by staleness) | FUEL empty ALL_COINS_EMPTY, stale |
| N1f | input empty, NO_ROSTER | the three measures empty NO_ROSTER | FUEL and PATH-FUEL empty NO_ROSTER |
| N1g | an empty word carries no flag | short 0 flagged NO_RATE_BASE:BTC; long empty BAD_INPUT | FUEL empty BAD_INPUT, no flag |
| N2 | the input 0 | nothing planted | NO-FUEL; rules FALSE, FALSE, TRUE, TRUE; numbers f:short_liq_60s=1 f:long_liq_60s=1 f:wave_min_15m=1; known_at 0 |
| N3a | at the floor | short 50,000 (fifth 5) | SHORT-SQUEEZE |
| N3b | just under the floor | short 49,999 | FUEL-SOME; FUEL/SHORT-SQUEEZE FALSE; numbers f:short_liq_60s=5 raw:short_liq_60s=49999 d:liq_mild_usd=50000 f:long_liq_60s=1 f:wave_min_15m=1 |
| N3c | long at the floor | long 50,000 | LONG-FLUSH |
| N3d | long just under | long 49,999 | FUEL-SOME; FUEL/LONG-FLUSH FALSE |
| N4 | a window crossing 00:00: clocks on D+1 | m 23:00; short 60,000 at m; 400 at the clocks 15, 30, 45 and 60; D+1's short cuts 500, 2,000, 12,000 | FUEL-GONE-60: at 23:15 to 23:45 400 is fifth 3 with D's cuts, at D+1 00:00 fifth 2 with D+1's (OPEN D); known_at 3,600; as of 14,400 |
| N5 | the read at a fire | short 60,000 at m; the window ending at the fire (m + 30 s) 0 | FUEL SHORT-SQUEEZE (the last full minute), known_at 0; beside, the fire second: NO-FUEL; PATH-FUEL empty HINDSIGHT |
| N6a | too little history | the cuts of the three measures empty NOT_FILLED; short 500 | FUEL empty NOT_FILLED, not stale |
| N6b | too little history, every value 0 | the same cuts; nothing else | NO-FUEL (a 0 is fifth 1 without a scale) |
| N7a | a market input with a coin unseen | short 60,000 flagged BAD_INPUT:BTC (BTC out, ETH counted) | SHORT-SQUEEZE, flagged BAD_INPUT:BTC |
| N7b | the flags of the rows read only | long 70,000 flagged DUPLICATE_ROW:ETH and USDC_MISSING:BTC; wave 0 flagged NO_RATE_BASE:BTC | LONG-FLUSH, flagged DUPLICATE_ROW:ETH and USDC_MISSING:BTC (the wave is never read) |
| N7c | a flag on a row only NO-FUEL reads | wave 0 flagged NO_RATE_BASE:BTC | NO-FUEL, flagged NO_RATE_BASE:BTC |
| N8a | an input that arrives after e | a fire at m + 30 s; short 60,000 at minute 1 | FUEL at the fire NO-FUEL: minute 1 is not read |
| N8b | a row known after the moment | PLANTED MANY: v('crowd_30m_n') >= 3, FEW: else; crowd_30m_n 5 at m, known at +30 | PLANTED empty NOT_YET at m |

**The machine's own cases (rows):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed rule | FUEL rule 1's text differs from its sha16 | every setting REFUSED, nothing given |
| E2 | a changed floor | liq_mild_usd 60,000 in the dials file | every setting REFUSED |
| E3 | the first true wins | short 60,000, long 70,000 | SHORT-SQUEEZE; rules TRUE, TRUE, FALSE, TRUE; numbers f:short_liq_60s=5 raw:short_liq_60s=60000 d:liq_mild_usd=50000 |
| E4 | the else word | short 1,000 (fifth 3) | FUEL-SOME; rules FALSE, FALSE, FALSE, TRUE; numbers f:short_liq_60s=3 f:long_liq_60s=1 f:wave_min_15m=1 |
| E5 | f(): the fifth | PLANTED HIGH: f('long_liq_60s') >= 4, LOW: else; long 2,001 | HIGH; numbers f:long_liq_60s=4 |
| E6 | raw(): the value | PLANTED BIG: raw('long_liq_60s') >= 1000, SMALL: else; long 999 | SMALL; numbers raw:long_liq_60s=999 |
| E7 | d(): a floor | PLANTED OVER: raw('long_liq_60s') >= d('test_floor'), UNDER: else; test_floor 500; long 500 | OVER; numbers raw:long_liq_60s=500 d:test_floor=500 |
| E8 | lab(): a word above | PLANTED SAW: lab('FUEL') == 'SHORT-SQUEEZE', NOT_SAW: else; short 60,000 | SAW; numbers lab:FUEL=SHORT-SQUEEZE |
| E9 | lab() of an empty word | the same; short empty THIN_FEED | FUEL and PLANTED empty THIN_FEED, stale; beside, no-state: FUEL FUEL-SOME, PLANTED NOT_SAW |
| E10 | g(): an empty member dropped | PLANTED ALL_HIGH: min(g('grp')) >= 4, NOT_ALL: else; grp = long, short, wave; long 5,000, short 500 with its cuts empty FEW_VALUES, wave 3 | ALL_HIGH; numbers g:grp=[4 4] |
| E11 | g(): every member empty | the same; grp = long, short; long empty NO_FILE, short empty BAD_INPUT | PLANTED empty NO_FILE, not stale; beside, no-state: NOT_ALL |
| E12 | v() | PLANTED MANY: v('crowd_30m_n') >= 3, FEW: else; crowd_30m_n 3 | MANY; numbers v:crowd_30m_n=3 |
| E13 | s() | PLANTED ASIA: s('session') == 'ASIA', ELSEWHERE: else; session ASIA | ASIA; numbers s:session=ASIA |
| E14 | qc() | PLANTED BUSY: qc('ff_fires_30m') >= 4, CALM: else; its as-of fifth 3 | CALM; numbers qc:ff_fires_30m=3 |
| E15 | q() at the fire | PLANTED GAVE_BACK: q('giveback') >= 4, KEPT: else; the outcome 5, known at +3,600; a fire at +30 | PLANTED empty HINDSIGHT, not stale, known_at 30 |
| E16 | q() before its row is known | the same; truth at +1,800 | empty NOT_YET, known_at 1,800 |
| E17 | q() once known | the same; truth at +7,200 | GAVE_BACK, known_at 3,600; numbers q:giveback=5 |
| E18 | drift() at its clock | PLANTED HELD: drift(240, 'grp') <= 2, MOVED: else; the drift of grp 2 at minute 240; truth at +14,400 | HELD, known_at 14,400; numbers drift:240:grp=2 |
| E19 | drift() before its clock | the same; truth at +14,399 | empty NOT_YET |
| E20 | best_plan(): no definition | PLANTED BEST: best_plan() != '', NONE: else | empty UNDEFINED |
| E21 | a name outside the dialect | PLANTED BAD: len([1]) >= 1, NONE: else | empty UNDEFINED |
| E22 | a floor the dials file does not have | PLANTED X: raw('long_liq_60s') >= d('no_such_floor'), NONE: else | empty UNDEFINED |
| E23 | lab() of a family not above | PLANTED X: lab('PLANTED') == 'X', NONE: else | empty UNDEFINED |
| E24 | the grammar: list, max, min, abs, sum, a generator, + and - | PLANTED ALL_OK: max([raw('long_liq_60s'), raw('short_liq_60s')]) >= 300 and min([1, 2]) == 1 and abs(-5) == 5 and sum(x for x in [1, 2, 3]) == 6 and 2 + 3 - 1 == 4, NO: else; long 300 | ALL_OK; numbers raw:long_liq_60s=300 raw:short_liq_60s=0 |
| E25 | the order: 'or' stops where a part holds; not; in | PLANTED QUIET_OR_EU: (not raw('long_liq_60s') >= 1) or s('session') in ['ASIA', 'EU'], NO: else; session EU | QUIET_OR_EU; numbers raw:long_liq_60s=0 (the session never read) |
| E26 | the reading stops at the first empty input | short 60,000; long empty TRADES_HOLE | SHORT-SQUEEZE, not stale (long never read); FUEL/LONG-FLUSH and FUEL/NO-FUEL empty TRADES_HOLE, stale; FUEL/FUEL-SOME TRUE |
| E27 | OPEN A: a word before an empty fifth | long 150,000; wave 1 with its cuts empty FEW_VALUES | LONG-FLUSH (rule 3 not read; B would give empty FEW_VALUES); FUEL/NO-FUEL empty FEW_VALUES; numbers f:short_liq_60s=1 f:long_liq_60s=5 raw:long_liq_60s=150000 d:liq_mild_usd=50000 |
| E28 | exactly at the middle cut | long cuts 10,000, 60,000, 100,000; long 60,000 | FUEL-SOME: fifth 3, so FUEL/LONG-FLUSH FALSE although over the floor |
| E29 | just above the middle cut | the same cuts; long 60,001 | LONG-FLUSH (fifth 4) |
| E30 | exactly at cut 1 | short 300 (fifth 2) | NO-FUEL; FUEL/NO-FUEL TRUE |
| E31 | just above cut 1 | short 301 (fifth 3) | FUEL-SOME; FUEL/NO-FUEL FALSE |
| E32 | the wave at fifth 2 | wave 1 | NO-FUEL |
| E33 | the wave at fifth 3 | wave 2 | FUEL-SOME; FUEL/NO-FUEL FALSE |

**PATH-FUEL's own cases (rows):** the fire at m unless said; a day() row at m is evaluated at m + 14,400 s.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E34 | gone at the first clock | short 60,000 at m | FUEL-GONE-15; rules 15, FALSE, TRUE; known_at 900, as of 14,400; numbers lab:FUEL=SHORT-SQUEEZE fc:15:short_liq_60s=1 fc:15:wave_min_15m=1 |
| E35 | the wave keeps the fuel | short 60,000 at m; wave 3 at minute 15 | FUEL-GONE-30 (clock 15: short fifth 1, wave fifth 4); known_at 1,800 |
| E36 | the fuel never leaves | short 60,000 at m; 5,000 (fifth 4) at every clock | FUEL-NA; FUEL/FUEL-GONE-{c} FALSE; known_at 14,400 |
| E37 | the last clock counts | short 60,000 at m; 5,000 at the clocks 15 to 225 | FUEL-GONE-240 |
| E38 | only the clocks are read | short 60,000 at m; 5,000 at minute 15; 0 at minute 16 | FUEL-GONE-30 (minute 16 is no clock) |
| E39 | after a LONG-FLUSH | long 60,000 at m | FLUSH-GONE-15; FUEL/FUEL-GONE-{c} FALSE; numbers lab:FUEL=LONG-FLUSH fc:15:long_liq_60s=1 fc:15:wave_min_15m=1 |
| E40 | no fuel word at the fire | nothing planted (NO-FUEL) | FUEL-NA; both clock rules FALSE; known_at 0; numbers lab:FUEL=NO-FUEL |
| E41 | a truth label at the fire | short 60,000; a fire at +30 | PATH-FUEL and its three rules empty HINDSIGHT, known_at 30; FUEL SHORT-SQUEEZE |
| E42 | before the first clock | short 60,000; truth at +600 | empty NOT_YET, known_at 0; FUEL/FLUSH-GONE-{c} FALSE, FUEL-NA TRUE |
| E43 | exactly at clock 15 | the same; truth at +900 | FUEL-GONE-15 |
| E44 | 1 s before clock 15 | the same; truth at +899 | empty NOT_YET |
| E45 | between two clocks | short 60,000 at m, 5,000 at minute 15; truth at +1,200 | empty NOT_YET (clock 30 not passed); known_at 900 |
| E46 | a fire inside a minute | short 60,000 at m; the fire at +30; truth at +900 | FUEL-GONE-15: the clocks count from the fire's last full minute m, not from the fire second |
| E47 | an input empty at a clock | short 60,000 at m; short empty TRADES_HOLE at minute 15 | PATH-FUEL empty TRADES_HOLE, stale; beside, no-state: FUEL-GONE-30 |
| E48 | lab('FUEL') empty | short empty THIN_FEED at m | PATH-FUEL and both clock rules empty THIN_FEED, stale; FUEL-NA TRUE; beside, no-state: FUEL-NA |
| E49 | a full day | a whole day | 1,440 rows of FUEL and of PATH-FUEL |
| E50 | the end of the day | m 23:59; short 60,000 at m | FUEL SHORT-SQUEEZE; PATH-FUEL FUEL-GONE-15 from D+1 00:14, as of 14,400 |

**Through the files (A1, A4 and LEVELS underneath):** roster BTC and ETH; H = the history of the plant paragraph.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E51 | a changed input file | a BTC row at -30; BTC's USDT file of D changed after the list | every setting REFUSED |
| E52 | SHORT-SQUEEZE from raw rows | H; ETH buy 100 x 600 at -30 | SHORT-SQUEEZE: A1 S13 60,000 dollars, fifth 5; known_at -30; numbers f:short_liq_60s=5 raw:short_liq_60s=60000 d:liq_mild_usd=50000 |
| E53 | at a fire, the two windows | H; BTC sell 100 x 600 at -30; ETH buy 100 x 700 at +20, received +21; a fire at +30 | LONG-FLUSH (the last full minute), known_at 0 (the short row of m, read first, has none); beside, the window ending at the fire: SHORT-SQUEEZE (the long row at e - 60 s is out) |
| E54 | quiet | H; no row near m | NO-FUEL, known_at 0; PATH-FUEL FUEL-NA |
| E55 | an input empty | BTC's and ETH's trades stop 61 s before m | FUEL empty TRADES_HOLE, stale; beside, no-state: FUEL-SOME |
| E56 | PATH-FUEL from raw rows | H; ETH buy 100 x 600 at -30 | FUEL-GONE-15, known_at 900 |
| E57 | the same at a fire | the same; a fire at +30 | FUEL SHORT-SQUEEZE; PATH-FUEL empty HINDSIGHT |
| E58 | a wave minute and its empty fifth | H; BTC sell 100 x 1,500 at -30 | LONG-FLUSH (150,000 dollars, fifth 5); FUEL/NO-FUEL empty FEW_VALUES (the wave count 1 has no scale); PATH-FUEL FLUSH-GONE-15 |

**Edition 2's rows plant** (the grammar in oracle_WORDS_v2.py's docstring): every minute end of D and D+1 also holds 0 for the six BTC returns btc_15m, btc_30m, btc_1h, btc_3h, btc_6h and btc_day (known at its minute end, no flag); any other mapped name has no row but the planted ones; the cuts of every name but edition 1's three are 0.1, 0.3, 0.6 unless planted, and the as-of cuts of qc() too, known at the day's 00:00; new items: map:<name>:<P>.<S> (an extra name of PLANTED), cols:off (PLANTED without its planted columns), qcuts:<name>:... (the as-of cuts), measures:changed (a copy of E1_MEASURES_V2.tsv with the orders of btc_15m and btc_30m swapped); BOOK_HOLE is a stale reason like TRADES_HOLE. Seconds are from m; a fifth is written as LEVELS gives it (-5 to 5).

**Edition 2, the machine: an input case of C1, the groups, the register columns, the clock check alone, the measures table (rows):**

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| N1h | input empty, NO_FILE (C1) | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day empty NO_FILE | BTC=EMPTY:NO_FILE; BTC:stale=false |
| E59 | g(): the members of a group from E1_MEASURES_V2, in its order column | LOW: min(g('BTC direction')) <= -5; NOT_LOW: else; btc_15m 0.1; btc_30m 0.2; btc_1h -0.4; btc_3h 0.7; btc_6h 0.05; btc_day -1.5 | PLANTED=LOW; PLANTED:known_at=0,nums=g:BTC direction=[2 3 -4 5 2 -5] |
| E60 | g(): an empty member dropped, its reason and stale with it | ALL_UP: min(g('BTC direction')) >= 4; NOT_ALL: else; btc_15m 0.4; btc_30m 0.4; btc_1h 0.4; btc_3h empty BOOK_HOLE; btc_6h 0.4; btc_day 0.4 | PLANTED=ALL_UP; PLANTED:stale=false,nums=g:BTC direction=[4 4 4 4 4] |
| E61 | g(): every member empty | ALL_UP: min(g('BTC direction')) >= 4; NOT_ALL: else; btc_15m empty BOOK_HOLE; btc_30m empty BOOK_HOLE; btc_1h empty BOOK_HOLE; btc_3h empty BOOK_HOLE; btc_6h empty BOOK_HOLE; btc_day empty BOOK_HOLE | PLANTED=EMPTY:BOOK_HOLE; PLANTED:stale=true; PLANTED:beside, no-state=NOT_ALL |
| E62 | g(): a group not in E1_MEASURES_V2 | X: max(g('No such group')) >= 4; NONE: else | PLANTED=EMPTY:UNDEFINED |
| E63 | g(): a group with a member not mapped | X: max(g('Alts vs BTC')) >= 4; NONE: else | PLANTED=EMPTY:UNDEFINED |
| E64 | g(): a row of the group that is not ACTIVE is no member | whale_net mapped to B1.S15; whale_net_1000t mapped to B1.S16; whale_flow mapped to B1.S17; FLOWING: max(g('Whale flow')) >= 4; STILL: else; whale_net 0.2; whale_net_1000t -0.1; whale_flow 0.5 | PLANTED=FLOWING; PLANTED:nums=g:Whale flow=[3 -2 4] |
| E65 | v(): a register column mapped to a producer setting | min_to_next mapped to Z1.S01; SOON: v('min_to_next') <= 30; LATER: else; min_to_next 30 | PLANTED=SOON; PLANTED:known_at=0,nums=v:min_to_next=30 |
| E66 | v(): the mapped row known after the moment | min_to_next mapped to Z1.S01; SOON: v('min_to_next') <= 30; LATER: else; min_to_next 30 known at +1 | PLANTED=EMPTY:NOT_YET |
| E67 | v(): the mapped row empty | min_to_next mapped to Z1.S01; SOON: v('min_to_next') <= 30; LATER: else; min_to_next empty NO_FILE | PLANTED=EMPTY:NO_FILE; PLANTED:stale=false; PLANTED:beside, no-state=LATER |
| E68 | s(): a string column mapped | next_kind mapped to Z1.S02; CPI_NEXT: s('next_kind') == 'CPI'; OTHER: else; next_kind CPI | PLANTED=CPI_NEXT; PLANTED:nums=s:next_kind=CPI |
| E69 | qc(): the as-of fifth of a mapped column | funding_persist_h mapped to E1.S08; LONG_RUN: qc('funding_persist_h') >= 4; SHORT_RUN: else; funding_persist_h 7; the as-of cuts of funding_persist_h 2, 4, 6 | PLANTED=LONG_RUN; PLANTED:nums=qc:funding_persist_h=5 |
| E70 | qc(): a value exactly at cut 2 | funding_persist_h mapped to E1.S08; LONG_RUN: qc('funding_persist_h') >= 4; SHORT_RUN: else; funding_persist_h 4; the as-of cuts of funding_persist_h 2, 4, 6 | PLANTED=SHORT_RUN; PLANTED:nums=qc:funding_persist_h=3 |
| E71 | qc(): its as-of scale empty | funding_persist_h mapped to E1.S08; LONG_RUN: qc('funding_persist_h') >= 4; SHORT_RUN: else; funding_persist_h 7; the as-of cuts of funding_persist_h FEW_VALUES | PLANTED=EMPTY:FEW_VALUES; PLANTED:stale=false; PLANTED:beside, no-state=SHORT_RUN |
| E72 | a column not mapped and no planted columns | no planted columns; SOON: v('min_to_next') <= 30; LATER: else | PLANTED=EMPTY:UNDEFINED |
| E73 | at a fire: a mapped column read on its window ending at e beside | min_to_next mapped to Z1.S01; SOON: v('min_to_next') <= 29; LATER: else; min_to_next 30; min_to_next 29 in the window ending at the fire; read at fire+30 | PLANTED=LATER; PLANTED:known_at=0; PLANTED:beside, the fire second=SOON |
| E74 | the clock check alone: clock rows known before their minute end | short_liq_60s 60000; short_liq_60s 0 known at +840 at minute 15; wave_min_15m 0 known at +840 at minute 15; read at truth+899 | PATH-FUEL=EMPTY:NOT_YET; PATH-FUEL:known_at=0 |
| E75 | a changed measures table | the measures table changed | every setting REFUSED |

**BTC's own cases (rows):** the six returns 0 at every minute end unless planted, their cuts 0.1, 0.3, 0.6 percent unless planted.

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E76 | BTC-UP-ALL: six windows at fifth 4 or 5, btc_day exactly at the floor | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.088475 | BTC=BTC_UP_ALL; BTC/BTC-UP-ALL=TRUE; BTC/BTC-DOWN-ALL=FALSE; BTC/BTC-BOUNCE=FALSE; BTC/BTC-PULLBACK=FALSE; BTC/BTC-MIXED=TRUE; BTC:known_at=0,stale=false,nums=g:BTC direction=[4 4 4 4 4 5] raw:btc_day=1.088475 d:btc_all_day=1.088475 |
| E77 | BTC-UP-ALL: btc_day just under the floor | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.088474 | BTC=BTC_MIXED; BTC/BTC-UP-ALL=FALSE; BTC:nums=g:BTC direction=[4 4 4 4 4 5] raw:btc_day=1.088474 d:btc_all_day=1.088475 f:btc_15m=4 f:btc_30m=4 f:btc_1h=4 f:btc_6h=4 f:btc_day=5 |
| E78 | BTC-UP-ALL: a window exactly at the middle cut | btc_15m 0.31; btc_30m 0.31; btc_1h 0.3; btc_3h 0.31; btc_6h 0.31; btc_day 1.2 | BTC=BTC_MIXED; BTC/BTC-UP-ALL=FALSE |
| E79 | BTC-UP-ALL: the window just above the middle cut | btc_15m 0.31; btc_30m 0.31; btc_1h 0.300001; btc_3h 0.31; btc_6h 0.31; btc_day 1.2 | BTC=BTC_UP_ALL; BTC/BTC-UP-ALL=TRUE |
| E80 | BTC-DOWN-ALL: six windows falling, btc_day exactly at minus the floor | btc_15m -0.31; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -0.31; btc_day -1.088475 | BTC=BTC_DOWN_ALL; BTC/BTC-UP-ALL=FALSE; BTC/BTC-DOWN-ALL=TRUE; BTC/BTC-BOUNCE=FALSE; BTC/BTC-PULLBACK=FALSE; BTC/BTC-MIXED=TRUE; BTC:nums=g:BTC direction=[-4 -4 -4 -4 -4 -5] raw:btc_day=-1.088475 d:btc_all_day=1.088475 |
| E81 | BTC-DOWN-ALL: btc_day just inside minus the floor | btc_15m -0.31; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -0.31; btc_day -1.088474 | BTC=BTC_MIXED; BTC/BTC-DOWN-ALL=FALSE |
| E82 | BTC-DOWN-ALL: a small rise is fifth 2, so at most 2 | btc_15m 0.05; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -0.31; btc_day -1.2 | BTC=BTC_DOWN_ALL; BTC/BTC-DOWN-ALL=TRUE; BTC:nums=g:BTC direction=[2 -4 -4 -4 -4 -5] raw:btc_day=-1.2 d:btc_all_day=1.088475 |
| E83 | BTC-DOWN-ALL: a window at fifth 3 | btc_15m 0.2; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -0.31; btc_day -1.2 | BTC=BTC_MIXED; BTC/BTC-DOWN-ALL=FALSE |
| E84 | BTC-BOUNCE at its two floors | the cuts of btc_15m 0.05, 0.1, 0.2; btc_15m 0.3; btc_30m 0.31; btc_1h 0.31; btc_3h 0; btc_6h -1.0; btc_day -0.5 | BTC=BTC_BOUNCE; BTC/BTC-UP-ALL=FALSE; BTC/BTC-DOWN-ALL=FALSE; BTC/BTC-BOUNCE=TRUE; BTC/BTC-PULLBACK=FALSE; BTC/BTC-MIXED=TRUE; BTC:nums=g:BTC direction=[5 4 4 2 -5 -4] f:btc_15m=5 f:btc_30m=4 f:btc_1h=4 f:btc_6h=-5 f:btc_day=-4 raw:btc_15m=0.3 d:trend_push_15m=0.3 raw:btc_6h=-1 d:context_hours_pct=1 |
| E85 | BTC-BOUNCE: btc_15m just under the push floor | the cuts of btc_15m 0.05, 0.1, 0.2; btc_15m 0.299999; btc_30m 0.31; btc_1h 0.31; btc_3h 0; btc_6h -1.0; btc_day -0.5 | BTC=BTC_MIXED; BTC/BTC-BOUNCE=FALSE |
| E86 | BTC-BOUNCE: btc_6h just inside minus the hours floor | the cuts of btc_15m 0.05, 0.1, 0.2; btc_15m 0.3; btc_30m 0.31; btc_1h 0.31; btc_3h 0; btc_6h -0.999999; btc_day -0.5 | BTC=BTC_MIXED; BTC/BTC-BOUNCE=FALSE |
| E87 | BTC-PULLBACK at its two floors | the cuts of btc_15m 0.05, 0.1, 0.2; btc_15m -0.3; btc_30m -0.31; btc_1h -0.31; btc_3h 0; btc_6h 1.0; btc_day 0.5 | BTC=BTC_PULLBACK; BTC/BTC-PULLBACK=TRUE |
| E88 | BTC-PULLBACK: btc_15m just inside minus the push floor | the cuts of btc_15m 0.05, 0.1, 0.2; btc_15m -0.299999; btc_30m -0.31; btc_1h -0.31; btc_3h 0; btc_6h 1.0; btc_day 0.5 | BTC=BTC_MIXED; BTC/BTC-PULLBACK=FALSE |
| E89 | an empty member: g() drops it, raw() of it stops the reading | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day empty BOOK_HOLE | BTC=EMPTY:BOOK_HOLE; BTC/BTC-UP-ALL=EMPTY:BOOK_HOLE; BTC/BTC-DOWN-ALL=FALSE; BTC/BTC-BOUNCE=EMPTY:BOOK_HOLE; BTC/BTC-PULLBACK=FALSE; BTC/BTC-MIXED=TRUE; BTC:known_at=0,stale=true; BTC:beside, no-state=BTC_MIXED |
| E90 | the scales not filled: every member's fifth empty | the cuts of btc_15m NOT_FILLED; the cuts of btc_30m NOT_FILLED; the cuts of btc_1h NOT_FILLED; the cuts of btc_3h NOT_FILLED; the cuts of btc_6h NOT_FILLED; the cuts of btc_day NOT_FILLED | BTC=EMPTY:NOT_FILLED; BTC:stale=false; BTC:beside, no-state=BTC_MIXED |
| E91 | at a fire: the last full minute, the windows ending at e beside | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; btc_15m 0.05 in the window ending at the fire; read at fire+30 | BTC=BTC_UP_ALL; BTC:known_at=0; BTC:beside, the fire second=BTC_MIXED |

**EXTREME's own cases (rows):**

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E92 | EXTREME-UP at both floors | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 1.822085; btc_day 3.08223 | EXTREME=EXTREME_UP; EXTREME/EXTREME-UP=TRUE; EXTREME/EXTREME-DOWN=FALSE; EXTREME/NOT-EXTREME=TRUE; EXTREME:known_at=0,stale=false,nums=g:BTC direction=[4 4 4 4 5 5] raw:btc_6h=1.822085 d:extreme_6h=1.822085 raw:btc_day=3.08223 d:extreme_day=3.08223 |
| E93 | EXTREME-UP: btc_6h just under its floor | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 1.822084; btc_day 3.08223 | EXTREME=NOT_EXTREME; EXTREME/EXTREME-UP=FALSE |
| E94 | EXTREME-UP: btc_day just under its floor | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 1.822085; btc_day 3.082229 | EXTREME=NOT_EXTREME; EXTREME/EXTREME-UP=FALSE |
| E95 | EXTREME-DOWN at both floors | btc_15m -0.31; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -1.822085; btc_day -3.08223 | EXTREME=EXTREME_DOWN; EXTREME/EXTREME-DOWN=TRUE |
| E96 | EXTREME-DOWN: btc_day just inside minus its floor | btc_15m -0.31; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -1.822085; btc_day -3.082229 | EXTREME=NOT_EXTREME; EXTREME/EXTREME-DOWN=FALSE |
| E97 | EXTREME-UP: a window at fifth 3 | btc_15m 0.3; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 1.9; btc_day 3.1 | EXTREME=NOT_EXTREME; EXTREME/EXTREME-UP=FALSE |

**PATH-BTCTURN's own cases (rows):** the fire at m unless said; a day() row at m is evaluated at m + 14,400 s; UP = btc_15m to btc_6h 0.31 (fifth 4) and btc_day 1.2 (fifth 5) at m: BTC-UP-ALL.

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E98 | BTC-TURNED-DOWN at the first clock | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2 | PATH-BTCTURN=BTC_TURNED_DOWN; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=15; PATH-BTCTURN/BTC-TURNED-UP-{c}=FALSE; PATH-BTCTURN/BTC-NO-TURN=TRUE; PATH-BTCTURN:known_at=900,stale=false,as_of=14400,nums=lab:BTC=BTC-UP-ALL fc:15:btc_15m=2 fc:15:btc_30m=2 fc:15:btc_1h=2 |
| E99 | the turn at a later clock | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; btc_15m 0.31 at minute 15 | PATH-BTCTURN=BTC_TURNED_DOWN; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=30; PATH-BTCTURN:known_at=1800,nums=lab:BTC=BTC-UP-ALL fc:15:btc_15m=4 fc:15:btc_30m=2 fc:15:btc_1h=2 fc:30:btc_15m=2 fc:30:btc_30m=2 fc:30:btc_1h=2 |
| E100 | BTC never turns within 240 minutes | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; btc_15m 0.31 at minutes 15 to 240 every 15 | PATH-BTCTURN=BTC_NO_TURN; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=FALSE; PATH-BTCTURN/BTC-NO-TURN=TRUE; PATH-BTCTURN:known_at=14400 |
| E101 | the last clock counts | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; btc_15m 0.31 at minutes 15 to 225 every 15 | PATH-BTCTURN=BTC_TURNED_DOWN; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=240; PATH-BTCTURN:known_at=14400 |
| E102 | after BTC-DOWN-ALL: BTC-TURNED-UP | btc_15m -0.31; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -0.31; btc_day -1.2; btc_15m 0.31 at minute 15; btc_30m 0.31 at minute 15; btc_1h 0.31 at minute 15 | PATH-BTCTURN=BTC_TURNED_UP; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=FALSE; PATH-BTCTURN/BTC-TURNED-UP-{c}=15; PATH-BTCTURN/BTC-NO-TURN=TRUE; PATH-BTCTURN:nums=lab:BTC=BTC-DOWN-ALL fc:15:btc_15m=4 fc:15:btc_30m=4 fc:15:btc_1h=4 |
| E103 | no BTC-UP-ALL or BTC-DOWN-ALL at the fire | m 12:00 | PATH-BTCTURN=BTC_NO_TURN; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=FALSE; PATH-BTCTURN/BTC-TURNED-UP-{c}=FALSE; PATH-BTCTURN:known_at=0,nums=lab:BTC=BTC-MIXED |
| E104 | a truth label at the fire | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; read at fire+30 | BTC=BTC_UP_ALL; PATH-BTCTURN=EMPTY:HINDSIGHT; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=EMPTY:HINDSIGHT; PATH-BTCTURN/BTC-TURNED-UP-{c}=EMPTY:HINDSIGHT; PATH-BTCTURN/BTC-NO-TURN=EMPTY:HINDSIGHT; PATH-BTCTURN:known_at=30,stale=false |
| E105 | before the first clock | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; read at truth+600 | PATH-BTCTURN=EMPTY:NOT_YET; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=EMPTY:NOT_YET; PATH-BTCTURN/BTC-TURNED-UP-{c}=FALSE; PATH-BTCTURN/BTC-NO-TURN=TRUE; PATH-BTCTURN:known_at=0,stale=false |
| E106 | a clock row empty | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; btc_15m empty BOOK_HOLE at minute 15 | PATH-BTCTURN=EMPTY:BOOK_HOLE; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=EMPTY:BOOK_HOLE; PATH-BTCTURN:stale=true; PATH-BTCTURN:beside, no-state=BTC_TURNED_DOWN |
| E107 | the clocks past midnight read D+1's rows and cuts | m 23:00; btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; btc_15m 0.2 at minutes 15 to 60 every 15; D+1's cuts of btc_15m 0.25, 0.5, 0.75 | PATH-BTCTURN=BTC_TURNED_DOWN; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=60; PATH-BTCTURN:known_at=3600,as_of=14400 |
| E108 | lab('BTC') empty | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day empty BOOK_HOLE | PATH-BTCTURN=EMPTY:BOOK_HOLE; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=EMPTY:BOOK_HOLE; PATH-BTCTURN/BTC-TURNED-UP-{c}=EMPTY:BOOK_HOLE; PATH-BTCTURN/BTC-NO-TURN=TRUE; PATH-BTCTURN:stale=true; PATH-BTCTURN:beside, no-state=BTC_NO_TURN |
| E109 | a full day | m 12:00 | BTC=rows=1440; EXTREME=rows=1440; PATH-BTCTURN=rows=1440 |

**Edition 3: rule 28, a value written as a decimal string (rows; dial_15m and er_3h_signed 0 at every minute end, written as their producers write them):**

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E110 | raw() of a decimal string (C7 writes 0.6 as a string) | BIG: raw('dial_15m') >= 0.6; NOT_BIG: else; dial_15m 0.6 | PLANTED=BIG; PLANTED:nums=raw:dial_15m=0.6 |
| E111 | s() reads the string as written | SAME: s('dial_15m') == '0.6'; OTHER: else; dial_15m 0.6 | PLANTED=SAME; PLANTED:nums=s:dial_15m=0.6 |
| E112 | a string that is no decimal | BIG: raw('dial_15m') >= 0.6; NOT_BIG: else; dial_15m x1 | PLANTED=EMPTY:BAD_INPUT; PLANTED:stale=false; PLANTED:beside, no-state=NOT_BIG |
| E113 | f() of a decimal string (C4) | HIGH: f('er_3h_signed') >= 4; LOW: else; er_3h_signed 0.31 | PLANTED=HIGH; PLANTED:nums=f:er_3h_signed=4 |

**HOW-BIG's own cases (rows):** the floors 1.2, 0.6 and 0.3 percent.

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E114 | HOW-BIG EXTREME at its floor | dial_15m 1.2 | HOW-BIG=EXTREME; HOW-BIG/EXTREME=TRUE; HOW-BIG/LARGE=TRUE; HOW-BIG/NORMAL=TRUE; HOW-BIG/SMALL=TRUE; HOW-BIG:known_at=0,stale=false,nums=raw:dial_15m=1.2 d:big_extreme=1.2 |
| E115 | HOW-BIG just under the extreme floor | dial_15m 1.199999 | HOW-BIG=LARGE; HOW-BIG/EXTREME=FALSE; HOW-BIG:nums=raw:dial_15m=1.199999 d:big_extreme=1.2 d:big_large=0.6 |
| E116 | HOW-BIG LARGE at its floor | dial_15m 0.6 | HOW-BIG=LARGE; HOW-BIG/LARGE=TRUE |
| E117 | HOW-BIG just under the large floor | dial_15m 0.599999 | HOW-BIG=NORMAL; HOW-BIG/LARGE=FALSE |
| E118 | HOW-BIG NORMAL at its floor | dial_15m 0.3 | HOW-BIG=NORMAL; HOW-BIG/NORMAL=TRUE |
| E119 | HOW-BIG just under the normal floor | dial_15m 0.299999 | HOW-BIG=SMALL; HOW-BIG/NORMAL=FALSE; HOW-BIG/SMALL=TRUE; HOW-BIG:nums=raw:dial_15m=0.299999 d:big_extreme=1.2 d:big_large=0.6 d:big_normal=0.3 |
| E120 | HOW-BIG: its input empty, TOP_HOLE | dial_15m empty TOP_HOLE | HOW-BIG=EMPTY:TOP_HOLE; HOW-BIG:stale=true; HOW-BIG:beside, no-state=SMALL |
| E121 | HOW-BIG: the flag of the row read | dial_15m 0.7:fl=BAD_ROW@ETH | HOW-BIG=LARGE; HOW-BIG=BAD_ROW:ETH |
| E122 | HOW-BIG at a fire: the window ending at e beside | dial_15m 0.7; dial_15m 1.3 in the window ending at the fire; read at fire+30 | HOW-BIG=LARGE; HOW-BIG:known_at=0; HOW-BIG:beside, the fire second=EXTREME |
| E123 | HOW-BIG: a full day | m 12:00 | HOW-BIG=rows=1440 |

**CONTEXT-HOURS's own cases (rows):** the cuts of btc_3h, btc_6h and er_3h_signed 0.1, 0.3, 0.6 unless planted; the floor 1 percent.

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E124 | UPTREND-HOURS at the hours floor | btc_3h 0.31; btc_6h 1.0; er_3h_signed 0.31 | CONTEXT-HOURS=UPTREND_HOURS; CONTEXT-HOURS/UPTREND-HOURS=TRUE; CONTEXT-HOURS/DOWNTREND-HOURS=FALSE; CONTEXT-HOURS/RANGE-HOURS=TRUE; CONTEXT-HOURS:known_at=0,stale=false,nums=f:btc_3h=4 f:btc_6h=5 f:er_3h_signed=4 raw:btc_6h=1 d:context_hours_pct=1 |
| E125 | UPTREND-HOURS: btc_6h just under the floor | btc_3h 0.31; btc_6h 0.999999; er_3h_signed 0.31 | CONTEXT-HOURS=RANGE_HOURS; CONTEXT-HOURS/UPTREND-HOURS=FALSE |
| E126 | UPTREND-HOURS: er_3h_signed at the middle cut | btc_3h 0.31; btc_6h 1.0; er_3h_signed 0.3 | CONTEXT-HOURS=RANGE_HOURS; CONTEXT-HOURS/UPTREND-HOURS=FALSE |
| E127 | DOWNTREND-HOURS at minus the floor | btc_3h -0.31; btc_6h -1.0; er_3h_signed -0.31 | CONTEXT-HOURS=DOWNTREND_HOURS; CONTEXT-HOURS/DOWNTREND-HOURS=TRUE; CONTEXT-HOURS:nums=f:btc_3h=-4 f:btc_6h=-5 f:er_3h_signed=-4 raw:btc_6h=-1 d:context_hours_pct=1 |
| E128 | DOWNTREND-HOURS: btc_6h just inside minus the floor | btc_3h -0.31; btc_6h -0.999999; er_3h_signed -0.31 | CONTEXT-HOURS=RANGE_HOURS; CONTEXT-HOURS/DOWNTREND-HOURS=FALSE |
| E129 | CONTEXT-HOURS: er_3h_signed empty, TOP_HOLE | er_3h_signed empty TOP_HOLE | CONTEXT-HOURS=EMPTY:TOP_HOLE; CONTEXT-HOURS/UPTREND-HOURS=FALSE; CONTEXT-HOURS:stale=true; CONTEXT-HOURS:beside, no-state=RANGE_HOURS |
| E130 | CONTEXT-HOURS: the ratio's scale too few | btc_3h 0.31; btc_6h 1.0; er_3h_signed 0; the cuts of er_3h_signed FEW_VALUES | CONTEXT-HOURS=EMPTY:FEW_VALUES; CONTEXT-HOURS:stale=false |
| E131 | CONTEXT-HOURS: a full day | m 12:00 | CONTEXT-HOURS=rows=1440 |

**Edition 5: codes() and best_plan()'s own cases (rows):** E1, E2 and E75 also answer CODES (REFUSED: nothing is given). The planted rows as above (every minute end holds 0 for the eleven names, the default cuts); PLANTED's planted rules read codes(); a word written for the checker ('-' as '_'); the numbers 'codes=[...]' are checked exactly.

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E154 | the row CODES: a full day | m 12:00 | CODES=rows=1440 |
| E155 | codes() on the planted rows | rule HIT: '222222' in codes() | PLANTED=HIT; PLANTED:known_at=0,nums=codes=[222222 ---2--- --- -- -------- --------- --- ----- 11-------1 --- ----- ----- ------ ------] |
| E156 | the dashes: exactly 68, at 68 | rule HOLDS: the count of dashes >= 68 | PLANTED=HOLDS |
| E157 | the dashes: one over | rule HOLDS: the count of dashes >= 69 | PLANTED=FAILS |
| E158 | a negative fifth written by its size (OPEN O) | btc_15m -0.7 (fifth -5); rule HIT: '522222' in codes() and 68 dashes | PLANTED=HIT; nums codes=[522222 ...] |
| E159 | an empty fifth is a dash, no stop | btc_30m empty BOOK_HOLE; rule HIT: '2-2222' in codes() | PLANTED=HIT; PLANTED:stale=false |
| E160 | a member without a scale is a dash | the cuts of btc_1h FEW_VALUES; rule HIT: '22-222' in codes() | PLANTED=HIT |
| E161 | a member row known after the moment (rule 4) | btc_1h known 30 s after m | PLANTED=EMPTY:NOT_YET; CODES=EMPTY:NOT_YET |
| E162 | the members in the order column | btc_15m 0.05, btc_30m 0.2, btc_1h 0.5, btc_3h 0.7, btc_6h -0.05 | PLANTED=HIT ('234522'); nums codes=[234522 ...] |
| E163 | the groups in the order of their first rows (OPEN N) | long_liq_60s 2,500 (fifth 4), short_liq_60s 13,000 (fifth 5) | PLANTED=HIT ('45-------1' the ninth string) |
| E164 | the map of the row CODES, not the family's | PLANTED maps dial_15m (fifth 2); rule HIT: f('dial_15m') == 2 and '--------' in codes() | PLANTED=HIT |
| E165 | at a fire, the windows ending at e beside | btc_15m 0.7 in the window ending at e; read at fire+30 | PLANTED=MISS; PLANTED:known_at=0; PLANTED:beside, the fire second=HIT |
| E166 | best_plan() (rule 30) | rule B: best_plan() != '' | PLANTED=EMPTY:UNDEFINED |
| E167 | codes() with an argument | rule B: codes(1) == 1 | PLANTED=EMPTY:UNDEFINED |
| E168 | the owner's HYGIENE rule text (L:84) | rule WORDS-ABSENT-MANY: the count of dashes >= 10 | PLANTED=WORDS_ABSENT_MANY |
| E169 | a member's flag carried | long_liq_60s 2,500 with USDC_MISSING:BTC | PLANTED=HIT; flags PLANTED=USDC_MISSING:BTC |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case through the producer (prove_WORDS_v3.py): a rows case with its rows as the inputs' arguments (every mapped name in its producer's rows), a files case planted as real files and read through A1, A4 and LEVELS; day() at m, at() at a fire, truth() at a moment; each case computes its targets' families (rule 25) | every target gives its exact answer, flags, stated stamps and variants; a changed file, rule, floor or measures table is REFUSED |
| T2 Two readings | each case through the independent reading code/oracle_WORDS_v2.py (written from this card; Python's own evaluator in a closed namespace), checked by edges_check_v14.py --card | it equals the hand answer |
| Breaks | one rule changed in memory (prove_WORDS_v3.py --break) on the 123 rows cases: floor_gt, last_true, empty_missing, clock_early (edition 1's); clock_only (the clock check alone: edition 1's gap, now separated by E74); group_order (g() backwards), group_all (every row of a group a member), reg_gate (a mapped register column without the known_at gate) | every break fails |
| T3 The real day | 20260917: every family at the 1,440 minute ends, the truth labels at the 109 fires through truth(), BTC and EXTREME and their fire second at 12 sample fires through at(); FUEL and PATH-FUEL against edition 1's recompute (prove_WORDS_v2.py, class Hand), BTC, EXTREME and PATH-BTCTURN against a recompute written apart (prove_WORDS_v3.py, class HandB: the cuts from C1's BTC rows of the 14 days before, the fifths and the three families by the owner's text); the scales of 17 and 18 Sep against the recompute's cuts | every value equal; every difference explained to the row |
| T4 Stamps and empties | every row of T3 through stamp_rows | the 8 stamps filled; empty never a word; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() run twice | identical hash |
| T6 The scale | from T3 | the cuts and the counts of each word on 20260917, written into part 1 |

**Results** (5 Oct 2026, the JUDGE lane W2; the inputs by job 5040, the tests by job 5053 on the runner, 77 s):
- T2: edges_check_v14.py --producer WORDS --tag WORDS --edges ../registers/EDGES_WORDS_V2.tsv --card ../registers/CARD_WORDS_V3.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD (8 of 8 planted faults caught); EDGES WORDS: 131 cases, 24 settings: PASS, with oracle_WORDS_v2.py (a75d566e1c9b9719). The 52 new hand answers agreed with the reading at the first run.
- T1: T1 WORDS: 131 cases run through prod_WORDS_v2 (66e9236bb6f3df3b) from EDGES_WORDS_V2.tsv: PASS (28.9 s); 123 rows cases fed as arguments, 8 files cases planted as Tardis files in one process before the pool.
- Breaks, on the 123 rows cases, each FAIL: floor_gt 62, last_true 13, empty_missing 46, clock_early 17, clock_only 2 (E74: edition 1's untested clock check now caught alone), group_order 8, group_all 2 (E64), reg_gate 1 (E66).
- T3, 17 Sep 2026 (prove_WORDS_v3.py 672def110dc38536): 0 differences in value, reason, stale, known_at, flags and numbers for FUEL, PATH-FUEL, BTC, EXTREME and PATH-BTCTURN at the 1,440 minute ends; PATH-BTCTURN and PATH-FUEL at the 109 positions through truth(), each equal to day()'s row at m0; BTC and EXTREME at 12 sample fires through at(), equal to day()'s row at the last full minute, and their fire second equal to the recompute on C1's own rows of the windows ending at e; the 12 scales (six returns, 17 and 18 Sep) EQUAL to the recompute's cuts and known_at. Nothing to explain. C1's BTC rows of 3 to 18 Sep came from C1's own BTC job (job 5040, c1btc_days_v1.py 200f682944e1ab3b on the SSD), checked equal to C1.day() on 17 Sep (20,160 rows of 14 names: EQUAL); A1's rows from job 5016's keep.
- T4: 49,092 rows stamped; the stamper refused 2 of 2 planted faults; no word outside the owner's labels, no value beside a reason, known_at never after as_of: PASS.
- T5: day() twice: fe0ca9186fdd4f19 and fe0ca9186fdd4f19, the manifests equal: PASS.
- day(): 47,520 rows (33 names x 1,440) in 0.9 s with the inputs given.
- T6: part 1, the scale and the limits.
- Limits: 17 Sep was a quiet BTC day (BTC-UP-ALL at 2 minutes, never EXTREME), so T3 proves the reading on real rows mostly through BTC-MIXED and NOT-EXTREME; every other branch is proven by the cases of part 4 only. E1 S07 (funding_z) is ZERO_SPREAD all of 17 Sep (the T lane's finding), one more reason POSITIONING waits.

**Results of edition 3** (5 Oct 2026, the JUDGE lane W2; the inputs by job 5064, the tests by jobs 5066, 5069 and 5070 on the runner; the files under ${DATA_DRIVE}/judge_scratch/words2_e3/va/):
- T2: edges_check_v14.py --producer WORDS --tag WORDS --edges ../registers/EDGES_WORDS_V3.tsv --card ../registers/CARD_WORDS_V4.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD (8 of 8 planted faults caught); EDGES WORDS: 153 cases, 33 settings: PASS, with oracle_WORDS_v3.py; the 22 new hand answers agreed with the reading at the first run.
- T1: 153 cases through prod_WORDS_v3 from EDGES_WORDS_V3.tsv: PASS (30.0 s, job 5069, prove_WORDS_v5.py).
- Breaks, on the 145 rows cases, each FAIL: floor_gt 75, last_true 22, empty_missing 52, clock_early 17, clock_only 2, group_order 8, group_all 2, decimal_raw 20 (each a crash of the producer: a string compared with a floor; caught, not counted case by case), decimal_s 3 (E111 and the two edition 1 cases reading s()), reg_gate 1 (E66; job 5070). prove_WORDS_v4.py's reg_gate wrapper took no text argument and crashed on E13, E68 and E111 (job 5066): a fault of the prover, fixed in prove_WORDS_v5.py.
- T3, 17 Sep 2026: 0 differences for FUEL, PATH-FUEL, BTC, EXTREME, PATH-BTCTURN, HOW-BIG and CONTEXT-HOURS at the 1,440 minute ends, the truth labels at the 109 fires through truth(), the four words and their fire second at 12 sample fires through at() (C4's at() and C7's own rows of the windows ending at e); the scales of er_3h_signed on 17 and 18 Sep EQUAL to the recompute (cuts 0.026098, 0.054742, 0.09536525 on 17 Sep, 20,160 values). HOW-BIG at the minute ends: EXTREME 8, LARGE 370, NORMAL 1,044, SMALL 18; at the 109 fires EXTREME 4, LARGE 66, NORMAL 39. CONTEXT-HOURS: UPTREND-HOURS 35, RANGE-HOURS 1,405 (at the fires 5 and 104).
- T4: 67,992 rows stamped, 2 of 2 planted faults refused: PASS. T5: 63cd570d8763ea8e twice: PASS. day(): 66,240 rows (46 names x 1,440) in 1.0 s with the inputs given.
- Edition 2 on the other two standard days (job 5061, prod_WORDS_v2 and prove_WORDS_v3, the same recomputes): 28 Jul 0 differences (BTC-DOWN-ALL 16 minutes, BTC-MIXED 1,201, empty BOOK_HOLE 223 in the book outage; PATH-BTCTURN BTC-TURNED-UP-c 16; 64 fires), 19 Aug 0 differences (BTC-UP-ALL 197, BTC-PULLBACK 36, EXTREME-UP 147; PATH-BTCTURN BTC-TURNED-DOWN-c 197; 123 fires); T4 and T5 PASS on both. Only BTC-BOUNCE and EXTREME-DOWN never occur on the three days: the cases prove them.

**Results of edition 5** (5 Oct 2026, WD1 for the JUDGE lane; jobs 6038, 6039, 6040, 6075, 6079 and 6080 on the runner; code/prod_WORDS_v4.py ad759d8b1df353ec, oracle_WORDS_v4.py fd092cf7c7269694, prove_WORDS_v6.py a33f3c5ef9e51af8; registers/SETTINGS_WORDS_V4.tsv 911df6b1e9ff6906, EDGES_WORDS_V5.tsv 33d00747dfa90207):
- T2: edges_check_v14.py --producer WORDS --tag WORDS --edges ../registers/EDGES_WORDS_V5.tsv --card (this card) --selftest: SELFTEST: ALL EXPECTATIONS HOLD (8 of 8 planted faults caught); EDGES WORDS: 169 cases, 34 settings: PASS (job 6075). The first run, on EDGES_WORDS_V4 (job 6038), found 5 faults of the hand file, fixed in V5: E1, E2 and E75 (targets ALL) had no answer for the new setting CODES (now REFUSED); E156 and E157 used the one-letter words A and B (now HOLDS and FAILS). The 16 new hand answers agreed with the reading and the producer at the first run (checked in the workspace before the jobs).
- T1: 169 cases through prod_WORDS_v4 from EDGES_WORDS_V5.tsv: PASS (31.6 s, job 6075). On V4 (job 6039): 166 PASS; the 3 failures were the hand file's (E1, E2, E75: the producer REFUSED CODES, as rules 1 and 21 say).
- Breaks, on the 160 rows cases (job 6039), each FAIL: floor_gt 79, last_true 25, empty_missing 55, clock_early 22, clock_only 5, group_order 24, group_all 16, reg_gate 4, decimal_raw 37 (crashes: a string compared with a floor; caught, not counted case by case), decimal_s 6; and rule 29's six: codes_sign 7 (a negative fifth written with its sign), codes_stop 7 (an empty fifth stops the reading), codes_gate 5 (codes() without the known_at gate), codes_order 16 (the members backwards), codes_group_sorted 9 (the groups by name), codes_family_map 12 (codes() through the calling family's map). Every break is applied inside every worker (breaks() runs in one()).
- T3, 17 Sep 2026 (job 6040, prove_WORDS_v6.py): 0 differences for FUEL, PATH-FUEL, BTC, EXTREME, PATH-BTCTURN, HOW-BIG and CONTEXT-HOURS at the 1,440 minute ends, the truth labels at the 109 fires through truth(), the four words and their fire second at 12 sample fires; the row CODES at the 1,440 minute ends against a recompute written apart (codes_h: the 14 groups and 78 members read from E1_MEASURES_V2.tsv, each fifth by the hands of FUEL, BTC and CONTEXT-HOURS): 0 differences in value, known_at, stale, reason and flags; the 14 scales of 17 and 18 Sep EQUAL to the recompute.
- T4: 69,432 rows stamped; the stamper refused 2 of 2 planted faults; no word outside the owner's labels (CODES is a value, left out of the words); no value beside a reason; known_at never after as_of: PASS.
- T5: day() twice on 17 Sep: 87d7ac859429cdb2 and 87d7ac859429cdb2, the manifests equal: PASS. day(): 67,680 rows (47 names x 1,440) in 2.2 s with the inputs given.
- T6: CODES has 68 dashes at all 1,440 minute ends of 17 Sep and of 20 Jul: the 10 members the row maps always had a fifth; 10 of the 78 members are read today.
- Built: 20260917 rebuilt (job 6079): 67,680 rows, 47 names, file 362bd31364dd003e, T5 EQUAL 87d7ac859429cdb2; edition 3's file moved to _superseded (WORDS.tsv.gz.prod_WORDS_v3_4b13cc3f02f5e96c), and the new file's 66,240 lines of the 46 old names are byte-equal to it. 20260720 built (job 6080): 67,680 rows, 47 names, file e8454220313a510c, T5 day() twice 9e43f6b87f1e66b0 EQUAL; its inputs as the 17 Sep build had them: A1's market rows of 5 to 21 Jul (5 to 11 Jul by job 6076, 12 to 21 Jul from W2's keep), C1's BTC rows of 6 to 21 Jul (6 to 13 Jul by job 6077), C4's BTC rows of 6 to 20 Jul (job 6078), C7.day(20 Jul) in the job. 20 Jul at the 1,440 minute ends: BTC-MIXED 1,370, BTC-UP-ALL 31, BTC-DOWN-ALL 31, BTC-BOUNCE 4, BTC-PULLBACK 4 (the first BOUNCE and PULLBACK on a built day); NOT-EXTREME 1,440; FUEL-SOME 676, NO-FUEL 629, SHORT-SQUEEZE 75, LONG-FLUSH 60; HOW-BIG NORMAL 991, LARGE 294, SMALL 147, EXTREME 8; CONTEXT-HOURS RANGE-HOURS 1,071, UPTREND-HOURS 238, DOWNTREND-HOURS 131.
- Limits: T3 ran on 17 Sep only (the recompute's inputs are kept for that day); no family reads codes() yet (HYGIENE waits for filled), so CODES is rule 29's only real-day output; best_plan() is UNDEFINED by design (rule 30).

### ARC, 6 Oct 2026: the tests of edition 10 (code/prod_WORDS_v13.py e02da6fd9de8fdad: an import-only edition with the ruled LEVELS pin, THE FAST PATH of FOR ALL 21:41:50Z; logs and results in ${DATA_DRIVE}/judge_scratch/work_ARC/imf/JOB8688.log, R8688_20260720.tsv, R8688_20260721.tsv)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases and reading as edition 9 (code/prod_WORDS_v9.py; only the import lines differ) | as the card above |
| day() byte-equal | job 8688 (exit 0, 398 s, 1 core, peak 864 MB): the inputs of 20 and 21 Jul built once by the in-force builder inputs_WORDS_v6 on the inputs that exist today (the 50-coin finals and keeps), then day() of the edition in force (prod_WORDS_v9) and of this edition on them: 168,775 and 164,980 rows, 350 names, 0 differ, manifests equal. On the 37 coins the inputs of D need the day's built parts (Y2, Z1, Z2 of D: job 8694 stopped 'no l0b file Y2 of 20260721'), so the 37-coin check is WRD7's WORDS T3 after each seal (FOR WRD7 22:20:39Z) | SAME: PASS |
| T5 | job 8688: day() twice per day: 8288f626d3eda091 and 66abc842735108d8 both times, manifests equal | PASS |

INSTALL PASS WORDS prod_WORDS_v13.py e02da6fd9de8fdad IMPORT FAST PATH PASS jobs 8688

### BED, 8 Oct 2026: the tests of edition 12 (code/prod_WORDS_v18.py c8a8d0851f748bb3, rule 62; day driver drive_l0b_WORDS_v24.py 6c39c229541441e5)

| test | what | result |
|---|---|---|
| T1 | the rules on planted cases: LAYERS' unit of edition 16 (job 10128: W1 8 families, 48 names, 1,440 rows each on MARKET; W2 no TREND name; W3 the merge: edition 13 names kept, MOVING kept as edition 13's and named, a non-MOVING overlap STOPS; W4 a wrong module sha16 STOPS; W5 no row known after its minute end; W6 the fires-base populations from the fills; 0 faults); BED's unit of inputs edition 6 (job 10206 on 21 Jul, 4 Aug and 13 Sep: U1 edition 5 equal with no d_root; U2 through a links root; U3 through a version folder with no SEAL, 61 part links and their manifests; U4 a part not of its sha16, U5 a part with no manifest, U6 a manifest naming another producer, U7 no folder of D: each STOPS; U8 edition 5's readers its own after the STOPs: 30 of 30); the pin of edition 18 (job 10220: P1 N10_MODULE naming another file STOPS; P2 another sha16 STOPS; P3 the pin alone loads the module); the import guard on a copy of the list with the WORDS row of edition 18: 0 stops (BED's dry run, day_build_v58 guard WORDS; edition 17 stopped there, line 65) | PASS |
| T2 | an independent reading of every input n10_day takes (work_BED/bed_n10_t245_v2.py), D through a links root as in a pool, EQUAL to inputs edition 6's, and the module's rows on it EQUAL line by line (job 10207: 21 Jul 49 checks, 4 Aug 52, 13 Sep 52; 0 not equal) | PASS |
| T3 | the sealed days: edition 17 through a links root and through a version folder gives edition 16's text by the SEAL byte for byte (job 10206: 21 Jul 99de995241483b6f, 4 Aug 563e555dd5f23c15, 13 Sep 10fabea29ecdcd50); edition 18 gives those same texts (job 10220); 13 Sep: every edition 13 name SAME as 9953's part, MOVING too, the 48 market names new (job 10125, the whole driver edition 21) | PASS |
| T4 | n10_day twice, each in its own process: texts EQUAL (job 10207, edition 17; job 10220, edition 18, once with the driver's N10 environment and once without it); the whole driver edition 24 twice on 21 Jul in TEST mode, D through work_E1R/wrd_l0b_20260721: parts EQUAL (job 10263) | PASS |
| T5 | the digests: n10_day's texts (job 10207, the sha16 of T3); the whole driver edition 24 on 13 Sep with 10125's inputs: its part EQUAL to 10125's (74cef3dcc6d07dd2): every line after the banner (298,870 lines, cc487297267b24d0), the digest f8d1ddadc357681c, and the banner but the producer's file and sha16 (v18 against 10125's v16), with 10125's VOLAT_STORE, VOLAT_PACKS and VOLAT_FOR (job 10263, compared by work_BED/bed_words_part_cmp_v1.py; before it, job 10215 ran 13 Sep without 10125's VOLAT_STORE and was stopped by BED, and job 10258's compare let only the builder differ in the banner); 4 Aug: every floor filled and EQUAL to D's (job 10120); the populations' test pool (job 9953) | PASS |

INSTALL PASS WORDS prod_WORDS_v18.py c8a8d0851f748bb3 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9953,10120,10125,10128,10206,10207,10220,10263
