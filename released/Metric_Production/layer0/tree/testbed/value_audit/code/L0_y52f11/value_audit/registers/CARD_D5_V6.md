# D5 liquidity_latch: the card (edition 1)

**Edition 6 (ARC for the JUDGE, 7 Oct 2026; FOR ARC 13:48:05Z and 14:00:37Z, the BANNER SCAN: D2 v2 installed (row 147, CLK) while D-1's D2 part of 19 Jul r6 names prod_D2_v1.py: edition 5's list named the loader's edition only)** = edition 5 (registers/CARD_D5_V5.md 1e390999f0600b6d) with only the producer edition code/prod_D5_v6.py a09a53ce9f37e842 (= prod_D5_v5.py 05d4c0c8ed014b3d with ONE change: rule 14a's lists of editions are the editions named and every edition of that producer with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions, CLK's, prod_COIN_C1_v5.py 4d5813bbdd5a735e, copied)). No rule, value or stamp changed: the T5 body (every line after the banner) equal to the built part, in the r8 situation (the part of D by the new edition, of D-1 by the old), and the old edition stops there.

| test | result |
|---|---|
| D5 v6 | job 9130: 20260719 rc 0: body a7fa3b74eedb27f3 built a7fa3b74eedb27f3, wall 0.96 s cpu 0.9 s maxrss 226 MB |
| D5 v6 | job 9130: 20260720 rc 0: body d59cc7e7f046c5c8 built d59cc7e7f046c5c8, wall 0.98 s cpu 0.9 s maxrss 234 MB |
| CONTROL D5 v5 | job 9130: 20260720 rc 1: PASS (stops on D-1's v1 part): prod_D5_v5.PartError: ${DATA_DRIVE}/volat_l0b/20260719_r6/D2.tsv.gz is not a D2 part of 20260719: [b'# era TARDIS; l0b builder 42623d6e674bd988; producer D2  |

Edition 5 follows.


**Edition 4 (ARC for the JUDGE, 6 Oct 2026, board im; FOR ALL 21:41:50Z: an import-only edition)** = CARD_D5_V1.md (45ef41c0cb8c3c3b) with this one line: D2 and D3 are loaded through the one loader (the editions in force, prod_D2_v1 and prod_D3_v3 at the proof), never prod_D2_v1 or prod_D3_v2 by name. (Cards V2 and V3 are DB2's OPT editions 2 and 3, never installed; this edition is on edition 1, FOR ARC 21:01:05Z.), code/edition_loader_v1.py 175ef84d1e97c41a (EL.load(P): the newest row of P in registers/PRODUCER_EDITIONS.tsv); producer code/prod_D5_v4.py 29fe9ba33e368cc8; its day driver work_ARC/im_ed/drivers/drive_l0b_D5_v4_day.py. Every rule, value, setting, case and name unchanged.

Producer D5: 1 metric in 1 setting. Built on D2 top_of_book (its S05, spread_z) and D3 book_depth (its S17, depth_thin_z): it reads no stream itself and takes their rows as arguments (the JUDGE's ruling: a producer built on another takes its rows as arguments); with no rows given it calls D2's and D3's day() and at(). Its value is a state: a latch that steps through the minute ends from 00:00 of D-1 to e. Beside, switched off, the same latch on D2's and D3's quotes-beside rows. The JUDGE lane (the Q4 agent), 5 Oct 2026. PAPER F258.

## 1. Purpose and meaning

**What it is.** A market-wide alarm that the books are not liquid: it is set (1) at the first moment the market spread is three robust deviations wider than over its last 24 hours, or the market's top-of-book depth three robust deviations thinner, and it stays set, whatever happens next, until both have stayed under one robust deviation for 30 minutes; then it is released (0). The record: "1 while the market liquidity latch is set (depth or spread z of 3 or more; released after both stay under 1 for 30 min)".

**What it is used for.** To tell a fire that the market's books are stressed or have not yet calmed after a stress: a flush in thin books may be air, not selling.

**How to read it.**
- 1 = latched: at some step since the stress the spread z (D2 S05) or the depth z (D3 S17) was 3 or more, and the two have not yet both stayed under 1 for 30 min. 0 = not latched, with both inputs read at e.
- It holds its 1 through anything but a calm half hour: a value between 1 and 3, or an empty input, keeps it set.
- Empty = it is not latched and an input at e is empty, so the missing input might have set it (O4); the reason is the input's. Never read empty as 0.
- The scale is filled by the test run (T6): no measured number is written in step 1.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)










**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every metric of the brief is in exactly one setting.

| Setting | Measure | Scope | Read at | Metrics |
|---|---|---|---|---|
| S01 | the latch: 1 set, 0 released | market | fire second | liq_latch |

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D (rows: who, as_of, value or empty, known_at, stale, empty_reason, flags):

| Input | From | Rows read |
|---|---|---|
| D2 top_of_book S05 (spread_z: + = the market spread wider than over its 24 h) and S05.quotes_off | prod_D2_v1.day(D-1), day(D); at(e) at a fire | the 1,440 minute ends of D-1 and of D up to e, and e at a fire |
| D3 book_depth S17 (depth_thin_z: + = the market's top-of-book dollars thinner than over its 24 h) and S17.quotes_off | prod_D3_v2.day(D-1), day(D); at(e) at a fire | the same |
| the moment e | each minute end of D, or a moment the caller names (a fire) | |

D-1's rows are the latch's warm-up (O1); they read D-2's files through D2 and D3 (their 24 h), never through D5.

**Outputs**: for the market, S01 at each of the 1,440 minute ends of D and at any moment e the caller names: 1, 0, or empty with its reason. With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | D5 and the producers it calls (D2, D3, their readers and stamper), each with sha16 |
| source | every file the inputs read, each with sha16 (their manifests) |
| as_of | e |
| known_at | the latest known_at of the input values read at the steps up to e (rule 8); e for an empty value |
| age_at_entry | at a fire: the fire moment less as_of |
| max_staleness | 30 s (D2's spread gap, the wider of the two inputs) |
| stale | true exactly when the value is empty and the input row that gives its reason is stale |
| empty_reason | none, or the reason |

- Beside, switched off: S01 on the quotes-beside rows of the inputs ('S01.quotes_off': D2's S05.quotes_off and D3's S17.quotes_off; V-QUOTES in the edge cases).
- Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, ALL_COINS_EMPTY, THIN_HISTORY, FLAT_HISTORY.
- They pass through from the inputs (A1's NO_ROSTER, NO_FILE, BAD_INPUT, ALL_COINS_EMPTY; D1's BOOK_HOLE; D2's THIN_HISTORY and FLAT_HISTORY); D5 adds none.
- Flags: none of its own.

## 3. Where the information comes from, and how it is processed

**Source.** D2's S05 (CARD_D2_V1.md rule 12: the robust z of the market's median spread against the minute ends of the 24 h before e, + = wider) and D3's S17 (CARD_D3_V3.md rule 14: minus the robust z of the market's median top-of-book dollars, + = thinner), each 4 decimals, read as the exact decimals they show; their quotes-beside rows for the variant. Their own cards hold their streams, their empty reasons and their stamps.

**Processing.** Each line is a requirement; its ruling is in brackets. Times are whole microseconds; a step is a moment at which both inputs are read.
1. Inputs: the rows of S05 and S17 at every minute end of D-1 and D, and at e when e is a fire, given as arguments; with none given, D5 takes them from prod_D2_v1 and prod_D3_v2 (day(D-1), day(D), and at(e) for a fire) [the JUDGE's ruling: a producer built on another takes its rows as arguments].
2. The steps: the minute ends from 00:00 of D-1 to the last one at or before e, in time order, then e when it is not a minute end. The latch is released before the first step [O1 A].
3. Set: at a step where the latch is released and S05 >= 3 or S17 >= 3 (an input with a value; 3 itself sets) [the record: "depth or spread z of 3 or more"; O5 A].
4. Calm: a step where S05 and S17 both have values and both are under 1 (1 itself is not calm) [the record: "both stay under 1"; O3 A: an empty input is not calm].
5. Release: at a step u where the latch is set and every step from c to u is calm with u - c >= 30 min, c the first step of the calm run that reaches u (on the minute ends: 31 calm steps) [the record: "released after both stay under 1 for 30 min"; O2 A].
6. Nothing else changes the latch: a value from 1 up to 3, or an empty input, holds it as it is; an empty input never sets it [O3 A].
7. The value at e: 1 when the latch is set after the step at e; 0 when it is released and both inputs have values at e; else empty with the reason of S05 at e when S05 is empty, otherwise S17's [O4 A].
8. known_at: the latest known_at among the input values (not the empty ones) read at the steps up to e; e for an empty value [A1 S4].
9. stale: true exactly when the value is empty and the input row whose reason it carries is stale [D2 rule 13, D3 rule 15].
10. max_staleness 30 s.
11. Beside, switched off: S01.quotes_off by rules 2 to 10 on S05.quotes_off and S17.quotes_off [the JUDGE's ruling: quotes beside].
12. day(D) gives the 1,440 minute ends of D; at(e) reads at e (A1 rule 13: every setting reads at e). One function gives both.
13. A refused input (a file whose sha16 differs) passes through: nothing is returned [A1 rule 15]; NO_ROSTER passes through rule 7.

**OPEN choices** (the recommended one first, applied; the JUDGE's lane rules them and the ruling is the A):
- O1 Where the latch starts. A: released at 00:00 of D-1, stepped through D-1 and D (24 h of warm-up; D2 and D3 read D-2 for D-1's z). B: released at 00:00 of D (a latch set before midnight is lost).
- O2 "Under 1 for 30 min". A: 30 min from the first calm step (the minute ends m - 30 to m all calm). B: 30 calm minute ends (m - 29 to m).
- O3 An empty input. A: not calm and never sets (it holds the latch). B: counted as calm.
- O4 Released and an input empty at e. A: empty with the input's reason. B: 0.
- O5 Far from usual. A: one side, the stressed one: S05 >= 3 (wider) or S17 >= 3 (thinner). B: |S05| >= 3 or |S17| >= 3.

## 4. Edge cases

Each case is a small planted input and its exact answer; EDGES_D5_V1.tsv holds them as data in the grammar of code/plant_Q4_v5.py (its docstring; oracle_D5_v1.py parses the same): the plant is the rows of the inputs, passed to D5 as its arguments (rule 1), never files. m = 12:00 of D (21 Aug 2026) unless said; "m - k" is the minute end k minutes before m. THE BACKGROUND: at every minute end u of D-1 and D, S05 0.0000 known at u - 0.5 s and S17 0.0000 known at u - 0.25 s, not stale; at a fire e, the same at e; the quotes-beside rows equal to them unless planted. On the background the latch is released at every step: S01 0, known_at -0.25 (S17's, the later).

**Shared with every producer built on another (the N cases):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | the input empty at e: NO_FILE | S05 empty NO_FILE at m | S01 empty NO_FILE, not stale |
| N1b | the input empty: BOOK_HOLE | S05 empty BOOK_HOLE, stale, at m | S01 empty BOOK_HOLE, stale |
| N1c | the input empty: BAD_INPUT | S17 empty BAD_INPUT at m | S01 empty BAD_INPUT, not stale |
| N1d | the input empty: ALL_COINS_EMPTY | S17 empty ALL_COINS_EMPTY at m | S01 empty ALL_COINS_EMPTY |
| N1e | the input empty: THIN_HISTORY | S05 empty THIN_HISTORY at m | S01 empty THIN_HISTORY |
| N1f | the input empty: FLAT_HISTORY | S17 empty FLAT_HISTORY at m | S01 empty FLAT_HISTORY |
| N1g | the input empty: NO_ROSTER | both inputs empty NO_ROSTER at every minute end of D-1 and D | S01 empty NO_ROSTER |
| N1h | both inputs empty while latched (rule 6) | S05 3.0000 at m - 5; both inputs empty BOOK_HOLE, stale, at m | S01 1, not stale, known_at -60.25 (S17's at m - 1) |
| N2 | the inputs 0 | the background | S01 0, known_at -0.25 |
| N3a | the set floor exactly (rule 3) | S05 3.0000 at m | S01 1 |
| N3b | just under it | S05 2.9999 at m | S01 0 |
| N3c | the depth's floor exactly | S17 3.0000 at m | S01 1 |
| N3d | just under it | S17 2.9999 at m | S01 0 |
| N3e | the calm floor exactly (rule 4) | S05 3.0000 at m - 40; S17 1.0000 at m - 20 | S01 1 (1 is not calm: the calm run m - 19 to m is 19 min) |
| N3f | just under it | S05 3.0000 at m - 40; S17 0.9999 at m - 20 | S01 0 (calm from m - 39, released at m - 9) |
| N4a | a latch held across 00:00 (O1) | m 00:10; S05 3.0000 at 23:50 of D-1 | S01 1 (calm from 23:51: 19 min) |
| N4b | released across 00:00 | m 00:10; S05 3.0000 at 23:39 of D-1 | S01 0 (calm from 23:40, released at 00:10 exactly) |
| N5 | the read at a fire (rule 2) | the fire's S05 3.0000; a fire at +30 s | S01 1, known_at 29.75 (the fire's S17) |
| N6 | too little history before e | both inputs empty THIN_HISTORY at every minute end from 00:00 of D-1 to m | S01 empty THIN_HISTORY, not stale |
| N8 | an input after e | S05 3.0000 at m + 1 | S01 0 at m |

N7 (a market input with some coins unseen) does not apply: D5 reads the inputs' market values, whose coverage is their own cases' (D2 E32, D3 E39).

**D5's own cases (every boundary of part 3):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a value between 1 and 3 holds the latch (rule 6) | S05 3.0000 at m - 40; S05 2.0000 at m - 20 | S01 1 (calm from m - 19) |
| E2 | values between 1 and 3 never set it (rule 3) | S05 2.0000 and S17 2.5000 at m | S01 0 |
| E3 | both at once (rule 3) | S05 3.0000 and S17 3.0000 at m | S01 1 |
| E4 | the depth while set by the spread (rules 3, 5) | S05 3.0000 at m - 40; S17 4.0000 at m - 20 | S01 1 (calm from m - 19) |
| E5 | released exactly at 30 min (rule 5, O2) | S05 3.0000 at m - 31 | S01 0 (calm m - 30 to m) |
| E6 | one minute short (rule 5, O2) | S05 3.0000 at m - 30 | S01 1 (calm m - 29 to m, 29 min; O2 B would give 0) |
| E7 | an empty input breaks the calm (rule 4, O3) | S05 3.0000 at m - 40; S17 empty THIN_HISTORY at m - 20 | S01 1 (calm from m - 19; O3 B would release at m - 9) |
| E8 | a tight spread and thick books (O5) | S05 -3.0000 and S17 -5.0000 at m | S01 0 (O5 B would give 1) |
| E9 | released, both empty: S05's reason first (rule 7) | S05 empty NO_FILE and S17 empty THIN_HISTORY at m | S01 empty NO_FILE |
| E10 | set at the first step (rule 2, O1) | m 00:00; S05 3.0000 at 00:00 of D-1; both inputs empty THIN_HISTORY from 00:01 of D-1 to m | S01 1, known_at -86,400.25 (S17's at 00:00 of D-1) |
| E11 | known_at, the later input (rule 8) | S17 at m known at -3 s | S01 0, known_at -0.5 (S05's) |
| E12 | known_at with an input empty, latched (rule 8) | S05 3.0000 at m - 5; S17 empty BOOK_HOLE, stale, at m | S01 1, known_at -0.5 (S05's at m), not stale |
| E13 | a fire one microsecond before the release (rule 5) | S05 3.0000 at m - 30; a fire at +59.999999 s | S01 1 (calm 29 min 59.999999 s) |
| E14 | the release at a read at e (rules 5, 12) | S05 3.0000 at m - 30; a read at +60 s (the minute end m + 1) | S01 0 (calm m - 29 to m + 1: 30 min) |
| E15 | the quotes beside (rule 11) | the quotes-beside S05 3.0000 at m | S01 0; quotes beside: S01 1 |
| E16 | a full day (rule 12) | a whole day | 1,440 rows for S01 and for its quotes beside |
| E17 | two calls (rule 12) | S05 3.0000 at m - 10; a fire exactly at m | S01 1, known_at -0.25 (the minute end's) |
| E18 | the depth's reason and its stale (rules 7, 9) | S05 0.5000 and S17 empty BOOK_HOLE, stale, at m | S01 empty BOOK_HOLE, stale |
| E19 | S05's reason and its stale first (rules 7, 9) | S05 empty THIN_HISTORY and S17 empty BOOK_HOLE, stale, at m | S01 empty THIN_HISTORY, not stale |
| E20 | set while the other input is empty (rule 3) | S05 3.0000 and S17 empty FLAT_HISTORY at m | S01 1 |
| E21 | released, then set again (rules 3, 5) | S05 3.0000 at m - 40; S17 3.0000 at m | S01 1 (released at m - 9, set at m) |

## 5. Test cases (run in the test step)

| Test | For D5 |
|---|---|
| T1 | every case of part 4 through the producer: its rows built from the plant by code/plant_Q4_v5.py and passed to prod_D5_v1.day(D, inputs) (a case at m) or at(e, inputs) (a fire); the value, the stated stamps and the quotes beside equal the hand answers; then each break of the producer (one rule changed in memory) fails a case |
| T2 | the independent reading oracle_D5_v1.py (from this card only) gives every hand answer: edges_check_v14.py --producer D5 --tag D5 --card ../registers/CARD_D5_V1.md --selftest prints ALL EXPECTATIONS HOLD and PASS |
| T3 | on 17 Sep 2026 (D-1 16 Sep), on the runner: S01 and its quotes beside at the 1,440 minute ends from prod_D5_v1.day(D) (its inputs from prod_D2_v1 and prod_D3_v2) against oracle_D5_v1.real_day: the latch stepped apart over the independent readings of D2 (oracle_D2_v2.real_day) and D3 (oracle_D3_v2.real_day) on the raw rows of the 48 roster coins, D-1 and D; the value, the reason, known_at and stale, every difference explained |
| T4 | every row stamped (the 8 stamps), a value never beside a reason, empty never 0, known_at never after as_of, max_staleness 30 s |
| T5 | day(D) twice: the same sha16 |
| T6 | the scale and the limits written into part 1: the share of minutes latched, the longest hold |

### ARC, 6 Oct 2026: the tests of edition 4 (code/prod_D5_v4.py 29fe9ba33e368cc8: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs and results in ${DATA_DRIVE}/judge_scratch/work_ARC/imf/JOB8646.log and R8646.tsv)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases and reading as the edition in force (code/prod_D5_v1.py; only the import lines differ) | as the card above |
| day() byte-equal | job 8646 (exit 0, 1,001 s, 2 cores, peak 701 MB parent, 7,276 MB worker): day(D, packs) of 20 and 21 Jul on the 37 coins, the same links, the edition in force (prod_D5_v1 on D2 v1, D3 v2) against this edition (D3 v3 through the loader): 2,880 rows each day, 2 names, 0 differ, manifests equal | SAME: PASS |
| T5 | job 8646: day() twice per day: c23357d606744f29 and 42bb878f0f9fcf24 both times | PASS |

INSTALL PASS D5 prod_D5_v4.py 29fe9ba33e368cc8 IMPORT FAST PATH PASS jobs 8646

### E1R, 7 Oct 2026: edition 5 (code/prod_D5_v5.py 05d4c0c8ed014b3d; board spR, SPEED): rule 14, no rule changed

Edition 5 = edition 4 (every line above unchanged, its line numbers too) with rule 14 of prod_D5_v3.py (DB2, 6 Oct 2026, its text in
prod_D5_v5.py unchanged but for its imports, its EDITIONS and its NAMES named NAMES14): D2's and D3's rows of D-1 and D (S05,
S05.quotes_off, S17, S17.quotes_off) come from their built parts, run_day(D, part_D2_0, part_D2_1, part_D3_0, part_D3_1, packs, workers):
14a a part is used only when its banner names the producer, the edition the loader names now (prod_D2_v1.py, prod_D3_v3.py) and the day,
and the sha256 of its whole text equals the text_sha16 of its manifest part, else PartError; 14b the rows restored exactly (the value the
text as written, as D2 and D3 give it); 14c every row of D-1 then D in the part's order (edition 1's order); 14d a part missing or refused:
that producer-day computed as edition 4 does; 14e the manifest names the parts read; 14f a part is used only when its S01 coins are the
roster that day's D2 or D3 reads now. The T5 digest: prod_D5_v5.digest(out, ''), prove_D5_v3's lines copied (no prover imported).

| Test | What runs | Result |
|---|---|---|
| T1 Edge cases | edition 4's (edition 5's day(), step(), run() are edition 4's lines; rule 14 changes where the inputs come from, not a value) | edition 4's PASS stands |
| T2 Two readings | edition 4's (the same) | edition 4's PASS stands |
| T3 Real days | every row of 20 Jul (final r7) and 19 Jul (final r6) of run_day as day_build's member_parts runs it, the pool's VOLAT_FOR (37 coins), D2.day and D3.day replaced by a stop so no part may be refused (job 9024; work_E1R/spD5/t1/t1_t5.py 2ce895cf5785b28e) | the four parts read each day, none computed, no other roster; 2,880 rows each day |
| T4 Stamps and empties | the rows are edition 4's rows (T3) | edition 4's PASS stands |
| T5 Same bytes | the day file against edition 4's built file, every line after the banner (job 9024) | 20 Jul body d59cc7e7f046c5c8 SAME; 19 Jul body a7fa3b74eedb27f3 SAME |
| Speed | 20 Jul, the group's peak sampled each 0.5 s (job 9024); 21 Jul r7 pool 8834 for edition 4 | wall 1.1 s (was 119.7), cpu 0.9 s (was 222.2), peak 165 MB (was 17,985) |

INSTALL PASS D5 prod_D5_v5.py 05d4c0c8ed014b3d T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9024

INSTALL PASS D5 prod_D5_v6.py a09a53ce9f37e842 IMPORT FAST PATH PASS jobs 9130
