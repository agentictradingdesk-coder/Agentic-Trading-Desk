# Z3 funding_clock: the card (edition 2)

**Register edition 4** (BED for the JUDGE, 8 Oct 2026, PAPER F258; the JUDGE 20:11:48Z (2)). This is CARD_Z3_V3.md 489703d6618c4e30 with ONLY this head and, at its end, the pass line of THE DRIVER EDITION: work_BED/drive_l0b_Z3_v3_day.py c62c131b1a830501 (where the JUDGE places it; made by work_BED/mk_drive_l0b_Z3_v3_v2.py b64ede7daccc3b13, its diff from edition 2 work_BED/DIFF_Z3_DRIVER_V2_V3.txt c0e9026f1ff43c2e). Z3 READS E1's day instead of computing it inside its member (the owner's rule, one computation per quantity; DAY_BUILD_PROCESS_V15 1.9 R2 and R3): E1's S03 rows of D come from E1's built day file <root>/<D>/E1.tsv.gz (the member's row: needs E1, argv '{D} --l0b-root={ROOT}', packs_style script, no packs) and are handed to prod_Z3_v2.day as e1= (rule 11 below: built on E1's day() rows, passed as e1= or computed); the manifest text is E1's day file and its sha16. The producer edition code/prod_Z3_v2.py 545c9a2eb58b98ee and every rule, setting, value and name of this card are unchanged.

**Its test**, job 10190 (work_BED/bed_z3_v3_unit_v1.py 620077025fde6fc1; its table work_BED/z3v3_unit/UNIT_Z3V3.tsv d30985009734f6d1): the 6 planted cases PASS (one coin, 21 Jul: P1 the coin's lines EQUAL to the built Z3 and the manifest naming the planted E1 file and its sha16; P2 one S03 value 1 h later: exactly one line differs, by 60 minutes; P3 a missing S03 row STOPS; P4 a file not in the writer's form STOPS; P5 no day folder under the root, and an unknown argument, STOP with nothing written; P6 an empty S03: Z3's S01 empty with E1's reason and stale, known at the minute end, no flag); then on 20 Jul and 3 Aug (Mondays), 21 Jul and 4 Aug every line of Z3's day file EQUAL, byte for byte as text, to the built Z3 of the sealed day (108,000 rows a day), E1's S03 read from E1's sealed day file; T5's digest differs by its manifest only (E1's day file in place of E1.day()'s manifest). Measured: E1's file read 0.2 s, day() 0.6 s, wall 1.06 to 1.13 s, max RSS 136 to 139 MB, one process (edition 2's driver ran E1 edition 2's whole day inside: its row 71.3 s and 3,600 MB).

**The pass line** of this register edition is the LAST line of this file, after CARD_Z3_V3's text (the install takes the last matching line): the list's form for an edition whose rows are proven byte-equal, 'IMPORT FAST PATH PASS', jobs 8608 and 8668 (the import-only edition, as before) and 10190 (the driver edition); the JUDGE may name another form. CARD_Z3_V3's text follows unchanged: its line L is this file's line L + 10.

---

# Z3 funding_clock: the card (edition 2)

**Edition 3 (ARC for the JUDGE, 6 Oct 2026, board im; FOR ALL 21:41:50Z: an import-only edition)** = CARD_Z3_V2.md (a3f15eafc9eb0c00) with this one line: E1 is loaded through the one loader, code/edition_loader_v1.py 175ef84d1e97c41a (EL.load('E1'): the newest row of E1 in registers/PRODUCER_EDITIONS.tsv), never prod_E1_v1 by name; the roster of the week is the one E1 in force reads (E1 edition 2 reads it through edition 1); producer code/prod_Z3_v2.py 545c9a2eb58b98ee; its day driver work_ARC/im_ed/drivers/drive_l0b_Z3_v2_day.py. Every rule, value, setting, case and name unchanged.

Edition 2 (the JUDGE lane, T agent, 5 Oct 2026 04:1xZ) = edition 1 (CARD_Z3_V1.md f513ee53ad59112d) with the test results in part 5; no rule, case or answer changed.

Producer Z3: 2 metrics in 2 settings. Built on E1 (S03, the coin's Binance funding_timestamp in force at each minute end: CARD_E1_V1 rules 1 to 6 and 10) and the clock. Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, T agent, 5 Oct 2026). Written from registers/BRIEF_Z3_V1.md (its section 6 ignored), registers/CARD_E1_V1.md, the two source specs (SOURCE_SPEC_derivative_ticker_V2.md, SOURCE_SPEC_hl_derivative_ticker_V2.md) and the example of A1 (registers/CARD_A1_V3.md). No measured level is written here: the scale and the limits come from the test run (T6).

## 1. Purpose and meaning

**What it is.** The funding clock: how many minutes are left, at the minute end m, before the next funding settle, the moment the longs and the shorts pay each other. On Binance (S01) each coin settles at its own funding_timestamp, every 8 h for most roster coins and every 4 h for 15 or 16 (F10); S01 is the minutes from m to the coin's funding_timestamp in force (E1's S03), as the file gives it. On Hyperliquid (S02) funding "is paid every hour" (HL Q-H2), the same for every coin; S02 is the minutes from m to the next whole UTC hour (the minute of the hourly settle is in neither the files nor the quoted doc: OPEN O5).

**What it is used for.** How close the next payment is: a position held across a settle pays (or receives) the funding of the rate in force (E1's S01, S02), so the minutes left tell whether that payment lies inside a planned holding time. Nobody reads it yet (the brief finds no reader). Built on it: none.

**How to read it.**
- 240 = the next settle is 4 hours away; 0 = the settle is due at this minute end (E1's S03 at 16:00:00 is 16:00: Binance moves funding_timestamp to the next settle 1 s after a settle, F10).
- A 4 h coin reads at most 240 on S01, an 8 h coin at most 480; the coin's interval is E1's S04. The 8 h clock of the name (00:00, 08:00, 16:00 UTC) is beside, switched off (OPEN O1).
- Below 0 (S01): the funding_timestamp in force lies before m: the settle has passed and the feed has not yet moved it (F10: on 28 Jul the 08:00 settle moved 42 to 167 s late on all 48 coins) (OPEN O2).
- Empty is never 0: S01 is empty when E1's S03 is (NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE), or NO_ROSTER.
- At a fire every setting shows the last full minute end, with the value at the fire second beside (OPEN O4).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)







**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.**

| Setting | Venue | Measure | Scope | Read at | Aggregate | Metrics |
|---|---|---|---|---|---|---|
| S01 | Binance | minutes to settle | coin | minute end | (the coin's funding_timestamp in force at m, E1's S03, less m) / 60 s | L.min_to_settle_8h |
| S02 | Hyperliquid | minutes to settle | market | minute end | (the first whole UTC hour at or after m, less m) / 60 s | L.min_to_settle_1h |

How a 4 h coin enters the number named 8h (L.min_to_settle_8h): by its own next settle, its funding_timestamp from the Binance reader (the task's ruling; E1's S03): at most 240 minutes; the 8 h clock (the minutes to 00:00, 08:00 or 16:00 UTC whatever the coin's interval) is beside, switched off (S01.clock_8h_off, OPEN O1). S02 is Hyperliquid only and never set beside a Binance number.

**The scale and the limits:** filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Days read |
|---|---|---|
| the coin's funding_timestamp in force at each minute end (value in microseconds, reason, flags, known_at, stale) | E1's S03 rows, passed as arguments, else prod_E1_v1.day(); at a fire E1's at(e) (S03 at the last full minute end and S03.fire_second_off at e) | D (E1 reads D-1's file at 00:00, its rule 1) |
| the clock | the moment itself (no stream) | |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |

**Outputs**, per setting: for each coin (S01) or the market (S02), a value at each of the 1,440 minute ends of D and at any moment the caller names (the last full minute end, with the value at the moment beside). A value is minutes, exact, rounded once, half away from zero, to 4 decimals (whole at a minute end when the settle is a whole minute), or empty with its reason. With every value the 8 stamps (A1's table): known_at is, for S01, E1's known_at of S03 (the arrival of the funding_timestamp's row), for S02 and the 8 h clock the moment itself (a clock is known at its moment); max_staleness 61.0 s for S01 (Binance, E1's), 0.0 s for S02 (no input); stale true when S01 is empty STALE_VALUE.
- Beside, switched off: the 8 h clock (S01.clock_8h_off); the value at the fire second for a read at a fire (S01.fire_second_off, S02.fire_second_off).
- Empty reasons: NO_ROSTER, NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE.
- Flags: DUPLICATE_ROW.

All are E1's (A1's NO_ROSTER, NO_FILE, BAD_INPUT; E2's NO_VALUE, STALE_VALUE) and pass through from E1's S03. No new reason.

## 3. Where the information comes from, and how it is processed

**Source.** E1's S03 at each minute end of D: Binance's T "Next funding time" (Q-B1), the funding_timestamp in microseconds since 1970 on the last good row received by m (CARD_E1_V1 rules 1 to 6 and 10: the readers' rulings, a value's time is its arrival, the value at a moment is the last row received by then, after a restart the last known value stands with its age, one silence level per stream, 61.0 s); it moves to the next settle 1 s after each settle (F10). Hyperliquid: "The funding rate on Hyperliquid is paid every hour" (HL Q-H2); "There is no settle time in the files: the doc says every hour, not at which minute" (SOURCE_SPEC_hl_derivative_ticker_V2).

**Processing.** Each line is a requirement; its ruling is in brackets. m is a minute end of D.
1. S01 reads T = E1's S03 of the coin at m. E1's S03 empty: S01 empty with its reason, stale when E1's is (STALE_VALUE) (E1 rules 1 to 6 and 10).
2. S01 = (T - m) / 60 s, exact, rounded once, half away from zero, to 4 decimals (OPEN O3). A 4 h coin enters with its own next settle (the task's ruling; OPEN O1).
3. T before m: S01 below 0, as it is (OPEN O2).
4. Beside S01, switched off (S01.clock_8h_off): the minutes from m to the first of 00:00, 08:00 and 16:00 UTC at or after m (0 at those moments), whatever the coin's interval, rounded as rule 2; a clock: never empty but by rule 9 (OPEN O1 b).
5. S02 = the minutes from m to the first whole UTC hour at or after m: 0 at hh:00:00, 59 at hh:01 (OPEN O5, O6), rounded as rule 2; never empty but by rule 9, never stale.
6. known_at: S01 that of E1's S03 at m (the arrival of the row the funding_timestamp is read from); S02 and the 8 h clock: m. An empty value: m.
7. Flags: S01 carries E1's S03 flags (DUPLICATE_ROW:<coin>, E1 rule 15); S02 and the clock none. An empty value carries no flag (A1 rule 10).
8. At a fire e: both settings give the last full minute end, with the value at e beside (.fire_second_off): S01's is (T_e - e) / 60 s with T_e E1's S03 at e (E1's at(e): S03.fire_second_off), empty with its reason; S02's the minutes from e to the first whole UTC hour at or after e (E1 rule 16; OPEN O4).
9. The roster: D's week, by Binance symbols; without a roster file every value is empty NO_ROSTER (A1 rules 8 and 14).
10. A changed file stops the run (REFUSED), nothing written (A1 rule 15, through E1 rule 18).
11. Built on E1: day(D, ..., e1=None) takes E1's day() output of D (rows, manifest); at(e_us, coin, ..., e1=None) E1's at(e_us, coin) output; each is computed when not passed (the step 2 skill).

**Open choices (OPEN: the recommended one first, applied).**
- O1 How a 4 h coin enters L.min_to_settle_8h (the name says 8h). (a) APPLIED: the minutes to the coin's own next settle, its funding_timestamp from the Binance reader (the task's ruling: "Z3's next settle is each coin's own funding_timestamp from the Binance reader"): a 4 h coin reads at most 240. (b) beside, switched off (S01.clock_8h_off): the minutes to the next 8 h settle of the clock (00:00, 08:00, 16:00 UTC), which for a 4 h coin skips its settles at 04:00, 12:00 and 20:00.
- O2 A funding_timestamp in force before m (the settle passed, the feed not yet moved: F10, 28 Jul). (a) APPLIED: the value as it is, below 0. (b) the settle after it, T plus the coin's interval (E1's S04).
- O3 The unit. (a) APPLIED: minutes, exact, rounded once, half away from zero, to 4 decimals (0.0001 minute is 6 ms). (b) whole minutes, rounded down.
- O4 The read at a fire. (a) APPLIED: the last full minute end, with the value at the fire second beside (as E1's S03, a minute-end setting). (b) the value at the fire second.
- O5 The minute of Hyperliquid's hourly settle (not in the files, not in the quoted doc: an assumption the owner rules). (a) APPLIED: the whole UTC hour, hh:00:00. (b) S02 left empty until a source gives the minute.
- O6 S02 at a whole hour. (a) APPLIED: 0 (the settle due now), as S01 reads 0 at a Binance settle (E1's S03 at 16:00:00 is 16:00, F10). (b) 60 (the next hour).
- O7 S02's scope. (a) APPLIED: one value for the market per minute end (every Hyperliquid perpetual settles on the same hour). (b) one per coin, the same number for each.

## 4. Edge cases

Each case is a small planted input and its exact answer (the plant grammar: code/plant_E_v4.py's docstring; the data: registers/EDGES_Z3_V1.tsv). Roster BTC and ETH unless said otherwise; times are seconds before (-) or after the minute end m (12:00 of 21 Aug 2026 unless said); a coin-scope answer is BTC's. The background (plant_E_v1, kept in v4): every roster coin's Binance file has a row stamped at every whole second of D-1 and D, received 0.05 s later (the last by m at -0.95 s), its funding_timestamp the first settle strictly after its stamp less 1 s (every 8 h from 00:00 UTC; every 4 h with fund4h), so it moves 1 s after a settle: at m 12:00 it is 16:00 of D (1787328000000000).

**Shared with every producer built on another (the N cases) and A1's stream cases (by A1's ids):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's Binance ticker file of D changed | every setting refused, nothing written |
| E30 | no roster | no roster file | every setting empty NO_ROSTER |
| N1 | the input missing | m 00:00; BTC's Binance file of D-1 missing | S01 empty NO_FILE, not stale; S02 0 |
| N1b | a bad row | a bad row of BTC (open interest -1) at -0.5 s | S01 empty BAD_INPUT, not stale |
| N1c | no value yet | m 00:00; BTC's Binance file of D-1 only its header | S01 empty NO_VALUE, not stale |
| N1d | stale | no BTC row received after -62 s | S01 empty STALE_VALUE, stale |
| N4 | across 00:00 | m 00:00 | S01 0 (the settle 00:00 of D, from D-1's last row), known_at -0.95; S02 0; the 8 h clock beside 0 |
| N5 | the read at a fire | a fire at +30 s | S01 240, beside 239.5; S02 0, beside 59.5 |
| N8 | an input after e | a BTC message at +10 s setting the funding_timestamp to m + 600 s | S01 240 |
| E50 | a full day | a whole day | 1,440 rows per coin (S01) and for the market (S02) |

N2 (the input 0): a funding_timestamp of 0 is a bad row (the reader's rule: a whole number above 0), N1b. N3 (a floor): Z3 uses none. N6 (too little history): Z3 reads no history but E1's carry into D-1 (N1, N1c, N4). N7 (coins unseen): no setting aggregates coins (S02 is the venue's clock).

**Z3's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E60 | a quiet minute end on a whole hour | none | S01 240, known_at -0.95, not stale; S02 0, known_at 0; the 8 h clock beside 240 |
| E61 | a 4 h coin at its settle | BTC settles every 4 h | S01 0 (its settle 12:00 is due now); the 8 h clock beside 240 |
| E62 | a 4 h coin between settles | m 17:00; BTC every 4 h | S01 180 (20:00); the 8 h clock beside 420 (00:00 of D+1); S02 0 |
| E63 | just after a whole hour | m 12:01 | S01 239; S02 59 |
| E64 | the last minute before an 8 h settle | m 15:59 | S01 1; S02 1; the 8 h clock beside 1 |
| E65 | the settle passed, not yet moved | m 16:01; no BTC row received after -59.9 s (the last, stamped 16:00:00, holds 16:00) | S01 -1, known_at -59.95, not stale; S02 59 |
| E66 | rounding, a half up | BTC's funding_timestamp m + 30.003 s from -30 s | S01 0.5001 (exactly 0.50005) |
| E67 | rounding below 0 | BTC's funding_timestamp m - 30.003 s from -40 s | S01 -0.5001 |
| E68 | a restart | BTC's funding_timestamp empty on every row from -30 s | S01 240, known_at -30.95, not stale |
| E69 | a repeated row | BTC's last row by m written twice | S01 240, flagged DUPLICATE_ROW:BTC |
| E70 | a settle inside the minute, read at a fire | m 16:00; a fire at +30 s | S01 0, beside 479.5 (00:00 of D+1: the funding_timestamp moved 1 s after the settle); S02 0, beside 59.5; the 8 h clock beside 0 |
| E71 | the last minute of the day | m 23:59 | S01 1 (00:00 of D+1); S02 1 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_E_v4.py), run through code/prod_Z3_v1.py: day() at m, at() at a fire (code/prove_Z3_v1.py) | every setting the case is about gives its exact answer, flags, stated stamps and variants; a changed file stops the run (REFUSED) |
| T2 Two readings | each case through the independent reading (code/oracle_Z3_v1.py on oracle_E1_v2), before building: code/edges_check_v14.py --card | it equals the hand answer; the checker's self-test holds |
| T3 Real day | 17 Sep 2026: S01 (and its 8 h clock) of BTC, PEPE and HYPE (HYPE a 4 h coin, F10) and S02, at every minute end | every value equals the independent reading (the funding_timestamp read from the raw Binance files apart from the reader by E1's rules 1 to 6, the clock computed apart); every difference explained to the row |
| T4 Stamps and empties | every value of the real day | the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of |
| T5 Same bytes | day() of 17 Sep run twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 (not in this pass) |

Breaks (step 3): one rule of the producer changed in memory, the cases it touches run; every break must fail.

**Results (5 Oct 2026, the JUDGE lane, T agent):**
- T2: edges_check_v14.py --card ../registers/CARD_Z3_V1.md --selftest (oracle_Z3_v1, then v2 which imports it whole): SELFTEST: ALL EXPECTATIONS HOLD; EDGES Z3: 22 cases, 2 settings: PASS.
- T1: prove_Z3_v1.py --root $HOME/mnt/WDBLACK/judge_scratch/plants_Z3_r1 --workers 4 (the workspace): T1 Z3: 22 cases planted (9.2 s) and run through prod_Z3_v1 from EDGES_Z3_V1.tsv: PASS (32.1 s).
- Breaks (the workspace, plants_Z3_brk1 and _brk2): half_even (rule 2) caught, 2 differences (E66, E67); own_settle_8h (rule 2, O1) caught, 1 (E61: 240 for 0); no_negative (rule 3) caught, 1 (E65: 0 for -1); hour_after (rules 4 and 5) caught, 1 (E60: S02 60 for 0); fire_at_e (rule 8) caught, 1 (N5: 239.5 for 240); known_at_m (rule 6) caught, 1 (E68: known_at 0 for -30.95).
- T3 (job 5068, 17 Sep 2026): 10,080 values (S01 and S01.clock_8h_off of BTC, PEPE, HYPE; S02) against oracle_Z3_v2.real_day (the funding_timestamp read from the raw Binance files apart from the reader, the clocks computed apart): 0 differ: EQUAL. Every value present (no empty at a minute end); S01 from 0 to 479 for BTC and PEPE (8 h), 0 to 239 for HYPE (4 h, F10); the 8 h clock 0 to 479 for all three; S02 0 to 59; no value below 0.
- T4: 139,680 rows stamped through stamp_rows, 0 faults: PASS.
- T5: day() on E1's rows and day() computing them: 96b553745232c984 twice: PASS.
- Time: day() 2.9 s computing its input (E1 of D), 0.3 s on the input, 8 workers, 139,680 rows; E1's day() alone 14.5 s.
- T6: not in this pass.

### ARC, 6 Oct 2026: the tests of edition 3 (code/prod_Z3_v2.py 545c9a2eb58b98ee: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs and results in ${DATA_DRIVE}/judge_scratch/work_ARC/imf/JOB8608.log, R8608.tsv, JOB8668.log, R8668.tsv)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases and reading as edition 2 (code/prod_Z3_v1.py; only the import lines differ) | as the card above |
| day() byte-equal | job 8608 (exit 0, 18 s, 2 cores, peak 412 MB parent, 748 MB worker) for 20 Jul and job 8668 (exit 0, 73 s, peak 392 MB, 521 MB worker) for 21 Jul, on the 37 coins, the same links: the edition in force (prod_Z3_v1 on E1 edition 1, as its driver) against this edition (on prod_E1_v2 through the loader): 108,000 rows each day, 3 names, 0 differ, manifests equal | SAME: PASS |
| T5 | day() twice per day: 1fea061192dd63b7 (20 Jul) and 3afb49ff6788d348 (21 Jul) both times | PASS |

INSTALL PASS Z3 prod_Z3_v2.py 545c9a2eb58b98ee IMPORT FAST PATH PASS jobs 8608,8668

---

**Register edition 4: the pass line of the driver edition** (drive_l0b_Z3_v3_day.py c62c131b1a830501; job 10190 exit 0, jobs 8608 and 8668 exit 0):

INSTALL PASS Z3 prod_Z3_v2.py 545c9a2eb58b98ee IMPORT FAST PATH PASS jobs 8608,8668,10190
