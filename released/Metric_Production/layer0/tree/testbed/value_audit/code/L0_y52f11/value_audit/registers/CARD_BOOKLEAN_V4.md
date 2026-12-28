# BOOKLEAN book_lean: the card (edition 3)

**Edition 4 (ARC for the JUDGE, 6 Oct 2026, board im; FOR ALL 21:41:50Z and FOR ARC 21:41:50Z: an import-only edition)** = CARD_BOOKLEAN_V3.md (b0e83e3c4280e5bf) with this one line: D2 and Y1 are loaded through the one loader (edition 3, the core = edition 1 with only that change; edition 4 = edition 2 wrapping edition 3; FOR ARC 21:41:50Z (1)), code/edition_loader_v1.py 175ef84d1e97c41a (EL.load(P): the newest row of P in registers/PRODUCER_EDITIONS.tsv), never by a fixed file name; producer code/prod_BOOKLEAN_v4.py 5f23840e89e5cc2f on its core code/prod_BOOKLEAN_v3.py 5c8d09661f7f7d9c; its day driver work_ARC/im_ed/drivers/drive_db2_BOOKLEAN_anyday_v2.py. Every rule, value, setting, case and name unchanged.

**Edition 3 (FID, the JUDGE lane, 5 Oct 2026, package FID, board item 1g)** = CARD_BOOKLEAN_V2.md (3ff12032fbdca2f3) plus THE FIRE ID FORM, nothing else changed: rule 9 (part 3), the built day's rows (part 2), case E15 (part 4), the tests of this edition (part 5, at the end). Producer: code/prod_BOOKLEAN_v2.py (503b834aa1488df3) = code/prod_BOOKLEAN_v1.py (6a93bf47336a2b71) imported whole and checked by its sha16 at import (every value, row, call and stamp of that edition unchanged), plus l0b(out, coins); the form's one helper code/l0b_fire_form_v1.py (ddabd763d8519738). Settings registers/SETTINGS_BOOKLEAN_V1.tsv and the reading code/oracle_BOOKLEAN_v1.py unchanged (the new case is a structure case: its exact flags are checked by T1).


**Edition 2 (P2A, 5 Oct 2026)** = edition 1 (CARD_BOOKLEAN_V1.md c16dcdd098c7dfd1) with the test results of edition 1 written at the end of part 5; no rule, setting, case, answer or OPEN changed.

Producer BOOKLEAN (P2A, the JUDGE lane, 5 Oct 2026): 1 metric, BOOKLEAN_OUR_WAY (S01), and the number it is read from (S02), at every engine fire. Built on D2 top_of_book (registers/CARD_D2_V1.md, code/prod_D2_v1.py, passed and built on 17 Sep and 20 Jul: its S03 ob_imb at the fire second) and on the fire list (Y1 rule 1, the function prod_Y1_v3.fires; prod_reader_fire_list_v1.py). The owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52 row 50, K) keeps it with its recommended definition: "WITH when D2's top-of-book bid share at the fire second is above 0.5 for a LONG or below 0.5 for a SHORT, AGAINST the reverse, BALANCED at 0.5 (CD:257's words; 0.5 is a share's middle, no new level); waits for D2 to pass." The record's words (CELL_DICTIONARY_V2 CD:257): "Whether the top-of-book bid share leans our trade's way (WITH / AGAINST / BALANCED)." The fires are the engine's recorded CUSUM EXHAUSTION triggers (ruling 1 of 5 Oct 2026). Producer code/prod_BOOKLEAN_v1.py, reading code/oracle_BOOKLEAN_v1.py, prover code/prove_BOOKLEAN_v1.py, cases registers/EDGES_BOOKLEAN_V1.tsv, settings registers/SETTINGS_BOOKLEAN_V1.tsv. No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** At an engine fire, whether the dollars resting at the top of the book of the fire's coin lean our trade's way: the bid share of the top's dollars, P^b q^b / (P^b q^b + P^a q^a), against its middle 0.5, for our side (the fade: LONG against a down trigger, SHORT against an up trigger). WITH: more dollars on the side that pushes the price our way (bids for a LONG, asks for a SHORT); AGAINST: the reverse; BALANCED: equal dollars.

**What it is used for.** Is the book behind the fade at the moment it fires, or leaning against it.

**How to read it.**
- A word, or empty with its reason: D2 had no value at the fire (NO_FILE, BOOK_HOLE, BAD_INPUT, NO_ROSTER: D2's own reasons), or the coin is off the week's roster (OFF_ROSTER: D2 reads the roster coins only). Never read empty as BALANCED.
- The bid share is (1 + D2's S03) / 2; it is above 0.5 exactly when S03 is above 0. D2 writes S03 with 6 decimals, so BALANCED is an imbalance under 0.0000005 either way (S03 = 0.000000), and S02 moves in steps of 0.0000005.
- Thin: the engine never fires BTC; 5 engine coins of 17 Sep (ALGO, FET, OP, STX, TIA) are off the roster and have no book_ticker file: OFF_ROSTER.

**Who reads it today.** Nobody (census METRIC_CENSUS_V2 C:19 read_by "-"; no word family, no chain).

**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.**

| Setting | Scope | Read at | Input | Given | Metrics |
|---|---|---|---|---|---|
| S01 | fire | the fire second | D2 S03 at e | WITH, AGAINST or BALANCED, our side's way | BOOKLEAN_OUR_WAY |
| S02 | fire | the fire second | D2 S03 at e | the bid share (1 + S03) / 2, exact | none: the number S01 is read from (OPEN-2) |

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Days read |
|---|---|---|
| the engine's triggers | layer2_fires_<D> through prod_reader_fire_list_v1.py, by Y1 rule 1 (prod_Y1_v3.fires) | D |
| D2's S03 at each fire's moment e | prod_D2_v1: the row in force at e of the coin's book_ticker (its rules 1 to 9, 13, 15, 16), computed by D2's own functions coin_tops and coin_row at the fire moments of each roster coin; or handed in as inputs={'D2': {(coin, e_us): row}} | D, and D-1 when e - 30 s is before 00:00 (D2 rule 5) |
| roster | knowledge/roster/ROSTER_<monday>.csv, read by D2 (its rule 15) | the week of D |

**Outputs**: one row per engine fire of D, keyed E:<fid> as Y1, as_of its t; and at(e, coin, side) for a fire the caller names. A value is a word (S01) or an exact decimal, trailing zeros dropped (S02), or empty with its reason.

| Stamp | Content |
|---|---|
| producer | BOOKLEAN, D2, Y1 (for its rule 1), the fire list reader and the stamper, each with sha16 |
| source | the engine files, the book_ticker files read, the roster, each with sha16 |
| as_of | e, the fire's moment |
| known_at | D2's known_at: the arrival of the row in force; e when empty |
| age_at_entry | 0: a reading at the fire |
| max_staleness | 30 s (D2's) |
| stale | D2's: true exactly when the value is empty BOOK_HOLE |
| empty_reason | none, or the reason |

Empty reasons: NO_FILE, BOOK_HOLE, BAD_INPUT, NO_ROSTER, OFF_ROSTER.
Flags: none.
Variants beside: none (D2's quotes twin is not read).
A changed file: REFUSED, nothing written (D2 rule 16, the fire list reader).

- **The built day (FID, rule 9)**: l0b(out, coins) gives the rows the l0b driver writes: the who E:<fid> to the fire's coin (Y1's fire list, as P2A's driver reads it), the flags with fid=<the who less E:> after them. Every row of a fire carries 'fid=<fid>' after its flags; the fid is the row's key, not a code of its value, so the reasons and flags lines of this part are unchanged.

## 3. Where the information comes from, and how it is processed

**Source.** The engine's recorded triggers (SOURCE_SPEC_fire_list_V2.md: layer2_fires_<D>, mode, trigger_type, dir, t, fid; a fade trades against its trigger, Q-L1). D2's S03 (CARD_D2_V1.md rule 9): ob_imb = (P^b q^b - P^a q^a) / (P^b q^b + P^a q^a) of the row in force at e (stamped at or before e and received by e, its rule 2), dollars at each level's own price, exact, rounded once to 6 decimals, half up, never -0.000000; empty NO_FILE, BOOK_HOLE (no row stamped in [e - 30 s, e], stale) or BAD_INPUT in that order (its rules 3 to 6), NO_ROSTER without a roster file (rule 15); known_at the arrival of the row in force (rule 13).

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The fires: Y1 rule 1, by Y1's own function (prod_Y1_v3.fires): every engine row of D of trigger_type CUSUM, CUSUM_W30 or CUSUM_W40 and mode EXHAUSTION, neither bad nor repeated, keyed E:<fid>; an IGNITION row, a V2 row and every replay row are no fire. [the owner, 5 Oct 2026, 04:40 UTC; ruling 1 of 5 Oct]
2. Our side: the fade, against the trigger's dir: an up trigger gives SHORT, a down trigger LONG. [spec Q-L1; Y1 rule 2]
3. x = D2's S03 at the fire's moment e for its coin, as D2 writes it (6 decimals). When D2's value is empty, S01 and S02 are empty with D2's reason, its known_at (e) and its stale. [ruling 5, row 50: "D2's top-of-book bid share at the fire second"]
4. A fire whose coin D2 does not read (off the week's roster, D2 rule 15): S01 and S02 empty OFF_ROSTER, known at e, not stale. No roster file: D2's NO_ROSTER (rule 3).
5. S02, the bid share: (1 + x) / 2, exact (at most 7 decimals), trailing zeros dropped (0.5 and 0.625, not 0.5000000).
6. S01: BALANCED when x = 0; else WITH when x > 0 for a LONG or x < 0 for a SHORT; AGAINST when x < 0 for a LONG or x > 0 for a SHORT. [row 50: above 0.5 for a LONG, below 0.5 for a SHORT, the reverse, at 0.5]
7. as_of = e; known_at = D2's known_at (the arrival of the row in force; e when empty); stale = D2's; age_at_entry 0. at(e, coin, side): rules 3 to 7 at e for the coin and side named (side LONG or SHORT, our side). [A1 rule 12]
8. Every file read is checked against its expected sha16 (the fire list reader, D2's readers): a changed file stops the run, nothing is written. [A1 rule 15; D2 rule 16]

**Choices no record decides** (OPEN, the recommended option first; the JUDGE applies A until the owner rules):
- OPEN-1 BALANCED: A x = 0 as D2 writes it (an imbalance under 0.0000005 either way is BALANCED); B the exact share 0.5 only (D2 writes no exact value).
- OPEN-2 S02: A carried as the number S01 is read from (no metric of its own; the checker's self-test needs a number among the answers); B left out.
- OPEN-3 D2 at the fire: A D2's own functions at the fire moments of each coin (the same lines as D2's at(), which computes every roster coin and the market for each call); B D2's at() per fire.

9. **The fire id form** (FID): flags carries fid=<fid> of the row's fire: every row of the built day that belongs to a fire carries 'fid=<fid>' after any flag already there, comma joined (l0b_fire_form_v1.join), an empty row too (the row's key, not a word about its value), exactly one per row; the fid exactly as prod_reader_fire_list_v1.py writes it (the engine log's fid: <COIN>_<whole second>, with _w30 or _w40 for CUSUM_W30 and CUSUM_W40); a reader keys a fire row by (name, coin, as_of_us, fid). The fire is the row's who less E:. [the JUDGE's fire id form for every package, 5 Oct 2026, board item 1g; the owner's ruling 17 (both rows kept) now for every producer; DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md]

## 4. Edge cases

Each case is a small planted input and its exact answer, as data in registers/EDGES_BOOKLEAN_V1.tsv (the plant grammar of code/oracle_BOOKLEAN_v1.py: the fire list items of plant_Y_v4, and d2:<COIN>:<t>:<x>[:<known_at>] or d2:<COIN>:<t>:E:<REASON>, D2's S03 row at m + t handed in as the input; D = 2026-08-21, m = 12:00 unless m:HH:MM). The fire is the ETH engine fire at m unless said (down: our side LONG; up: SHORT).

**Shared input cases (BOOKLEAN is built on D2):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | the input empty: no file | D2 empty NO_FILE at e | S01 and S02 empty NO_FILE, not stale |
| N1b | the input empty: a book hole | D2 empty BOOK_HOLE | S01 and S02 empty BOOK_HOLE, stale, known at e |
| N1c | the input empty: a bad row in force | D2 empty BAD_INPUT | S01 and S02 empty BAD_INPUT |
| N1d | the input empty: no roster | D2 empty NO_ROSTER | S01 and S02 empty NO_ROSTER |
| N2 | the input 0, a LONG | x = 0.000000 | S01 BALANCED; S02 0.5 |
| N2a | the input 0, a SHORT | up; x = 0.000000 | S01 BALANCED; S02 0.5 |
| N3a | just under the middle, a LONG | x = -0.000001 | S01 AGAINST; S02 0.4999995 |
| N3b | just over the middle, a LONG | x = 0.000001 | S01 WITH; S02 0.5000005 |
| N3c | just over the middle, a SHORT | up; x = 0.000001 | S01 AGAINST |
| N4 | a fire 5 s after 00:00, D2 empty | m 00:00; the fire at +5; D2 NO_FILE (D-1 missing, D2 rule 5) | S01 empty NO_FILE |
| N4a | the same, D2 known | m 00:00; the fire at +5; x = 0.100000 | S01 WITH |
| N5 | the read at a fire | x = 0.250000, known at -2.5 (the arrival of the row in force) | S01 WITH; S02 0.625; known at -2.5, not stale |
| N8 | an input after e | x = -0.250000 at e and 0.250000 at e + 1 s | S01 AGAINST (D2 at e only) |

N6 (too little history) and N7 (a market input with coins unseen) do not apply: D2's S03 reads the row in force at e only, per coin; the coin D2 does not read is E8.

**BOOKLEAN's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed engine file | the engine file of D changed after its sha16 was taken | S01 and S02 REFUSED |
| E2 | every dollar on the bid, a LONG | x = 1.000000 | S01 WITH; S02 1 |
| E3 | every dollar on the ask, a SHORT | up; x = -1.000000 | S01 WITH; S02 0 |
| E4 | the bid leans, a LONG | x = 0.250000 | S01 WITH; S02 0.625 |
| E5 | the ask leans, a LONG | x = -0.250000 | S01 AGAINST; S02 0.375 |
| E6 | the ask leans, a SHORT | up; x = -0.250000 | S01 WITH; S02 0.375 |
| E7 | the bid leans, a SHORT | up; x = 0.250000 | S01 AGAINST; S02 0.625 |
| E8 | a coin D2 does not read | an ALGO fire, no D2 row | S01 and S02 empty OFF_ROSTER, known at e, not stale |
| E9 | at(): a fire the list does not hold | at(ETH, LONG) at +30; x = 0.250000 at +30 | S01 WITH; S02 0.625 |
| E10 | at(): a SHORT | at(ETH, SHORT) at +30; x = 0.250000 | S01 AGAINST |
| E11 | an IGNITION trigger | an engine IGNITION row | no row |
| E12 | a W30 and a W40 trigger at one second | two engine EXHAUSTION rows | two rows |
| E13 | the replay | a replay EXHAUSTION row | no row |
| E14 | a V2 row | an engine WHALE row | no row |

By hand: E4, x = 0.25: the bid share (1 + 0.25) / 2 = 0.625 is above 0.5, so a LONG has the book with it; E7 the same book for a SHORT: AGAINST. N3a: (1 - 0.000001) / 2 = 0.4999995, below 0.5 by the smallest step D2 writes.


The fire id form (FID):

| case | edge | planted | expected |
|---|---|---|---|
| E15 | two fires of one coin at one second and microsecond (CUSUM_W30 and CUSUM_W40) | fire:f1:ETH:0.94:down:EXH:w30:E; fire:f2:ETH:0.94:down:EXH:w40:E; d2:ETH:0.94:1.000000 | S01 rows=2 (WITH twice), S02 rows=2 (1 twice); fid=ETH_1787313600_w30 and fid=ETH_1787313600_w40 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted (code/prove_BOOKLEAN_v1.py: the fire list items as files by plant_Y_v4.py, the d2 items handed in as inputs={'D2': ...}) and run through prod_BOOKLEAN_v1.py: day() and the row of the case's fire, or at() | every setting the case is about gives its exact answer and stated stamps |
| T2 Two readings | each case through the independent reading code/oracle_BOOKLEAN_v1.py: edges_check_v14.py --card | it equals the hand answer |
| T3 Real day | 17 Sep (20260917) and 20 Jul (20260720): every engine CUSUM EXHAUSTION fire of the coins sampled (the 4 with the most fires, and every coin off the roster), against oracle_BOOKLEAN_v1.real(): the fires read from the raw layer2_fires, the roster from its file, D2's S03 recomputed apart from the raw book_ticker files at each fire's moment (the line in force, read with oracle_D1_v2's judge) | every value equal, every difference explained |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never a word; known_at never after as_of |
| T5 Same bytes | the day built twice | the same hash |
| T6 Levels | from T3 | the scale written (part 1) |

**Results of edition 1** (prod_BOOKLEAN_v1 6a93bf47336a2b71; P2A, the JUDGE lane, 5 Oct 2026; CARD_BOOKLEAN_V2 = CARD_BOOKLEAN_V1 c16dcdd098c7dfd1 with these lines, nothing else changed; logs in ${DATA_DRIVE}/judge_scratch/work_P2A):

| Test | Result |
|---|---|
| T2 | edges_check_v14.py --producer BOOKLEAN --tag BOOKLEAN --card ../registers/CARD_BOOKLEAN_V1.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES BOOKLEAN: 27 cases, 2 settings: PASS (0.0 s), against oracle_BOOKLEAN_v1.py 27110a2541a40792, EDGES_BOOKLEAN_V1.tsv 153f5496adfba021, SETTINGS_BOOKLEAN_V1.tsv a5645a2fcf545ce2 |
| T1 | prove_BOOKLEAN_v1.py (df39e720aed02c73) --root plants_BOOKLEAN_r1: 27 cases planted (3.6 s) and run through prod_BOOKLEAN_v1 (6a93bf47336a2b71) from EDGES_BOOKLEAN_V1.tsv: PASS (4.9 s) |
| Breaks | one process, the break compiled into the module that runs, over all 27 cases (plants_BOOKLEAN_r1_b_<name>): LEAN (rule 6, WITH and AGAINST swapped) 14 failures; ZERO (rule 6, no BALANCED) 2; OFF (rule 4, a coin D2 does not read taken as BALANCED) 2; SHARE (rule 5, (1 - x) / 2) 10; PASS (rule 3, D2's reason replaced) 6; LIST (rule 1, the positions read as the fires) 39; KNOWN (rule 7, known at e) 2: each CAUGHT |
| T3 | 20260917 (runner job 6135, rc 0; packs: links to work_FL/packs_Y2v2_5130): day() 2 names, 426 rows = 2 x 213 engine CUSUM EXHAUSTION fires, 54 sources, 84.0 s; the coins HYPE, FIL, ETH, UNI (the most fires on the roster) and ALGO, FET, OP, STX, TIA (every coin off the roster): 84 fires of the reading, 84 of the producer, 168 values against oracle_BOOKLEAN_v1.real() (the raw layer2_fires, the roster file, D2's S03 recomputed at each fire's moment from the raw book_ticker files with oracle_D1_v2's judge): ALL EQUAL, 0 differences. S01 over the 213 fires: WITH 101, AGAINST 82, empty OFF_ROSTER 30 (the fires of ALGO, FET, OP, STX, TIA); no BALANCED, no D2 reason. 20260720 (runner job 6136, rc 0): 230 rows = 2 x 115; LINK, DOGE, FIL, SUI: 37 fires, 74 values: ALL EQUAL; S01: WITH 57, AGAINST 58, none empty |
| T4 | 17 Sep 426 values stamped, 20 Jul 230, 0 stamps wrong; the stamper refused 2 of 2 planted faults on each day: PASS |
| T5 | day(20260917) twice: e720efcab4a216ae and e720efcab4a216ae: SAME (84.0 s and 13.7 s); day(20260720) twice: 8f69b82a9543b6aa and 8f69b82a9543b6aa: SAME (59.2 s and 10.1 s) |
| Memory | /usr/bin/time -l, maximum resident set size: job 6135 7,702,937,600 bytes, job 6136 7,590,019,072 bytes (6,000 MB declared: under-declared; the builds declare 9,000) |
| T6 | not run in this edition |

### FID, 5 Oct 2026: the tests of edition 3

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer BOOKLEAN --tag BOOKLEAN --card ../registers/CARD_BOOKLEAN_V3.md --selftest, job 6666 | in hb/FID.txt and the package return |
| T1 | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E15 through prod_BOOKLEAN_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the producer's flags, fid); P4 keys unique); the cases before E15: edition 1's T1 stands, day() and at() are its own function objects (identity printed True) | E15 PASS |
| breaks | job 6636: FB1 10 failures; FB2 8 failures; FB3 0 failures | FB1 CAUGHT, FB2 CAUGHT, FB3 NOT CAUGHT (FB3, the fid in place of the flags, is seen only where the case's rows carry a flag) |
| T3 20260917 | job 6615 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 426 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 1 pairs at one coin and microsecond | PASS |
| T3 20260720 | job 6616 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 230 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 3 pairs at one coin and microsecond | PASS |
| T4 20260917 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 426 rows stamped, 0 refused, 0 without a fid: PASS |
| T4 20260720 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 230 rows stamped, 0 refused, 0 without a fid: PASS |
| T5 20260917 | day() hash in job 6615, against the recorded T5 | e720efcab4a216ae EQUAL (recorded e720efcab4a216ae); the written text 405f9d272e9268aa (the rebuild must give the same text) |
| T5 20260720 | day() hash in job 6616, against the recorded T5 | 8f69b82a9543b6aa EQUAL (recorded 8f69b82a9543b6aa); the written text 8e732d91298b9886 (the rebuild must give the same text) |
| scale (T6) | unchanged: part 1 of edition 2 | the values are edition 1's |

### ARC, 6 Oct 2026: the tests of edition 4 (code/prod_BOOKLEAN_v4.py 5f23840e89e5cc2f: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs and results in ${DATA_DRIVE}/judge_scratch/work_ARC/imf/JOB8636.log and R8636.tsv)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases and reading as the edition in force (code/prod_BOOKLEAN_v2.py; only the import lines differ) | as the card above |
| day() byte-equal | job 8636 (exit 0, 89 s, 1 core, peak 7,498 MB): day() of 20 and 21 Jul on the 37 coins, the same links, the edition in force (prod_BOOKLEAN_v2) against this edition: 230 and 200 rows, 0 differ; l0b() rows 0 differ; Y1's fire list (prod_Y1_v3 against the loader's prod_Y1_v4) equal, 115 and 100 fires | SAME: PASS |
| T5 | job 8636: day() twice per day: 4e5335384a34a048 and 0576f887f4e9559e both times | PASS |

INSTALL PASS BOOKLEAN prod_BOOKLEAN_v4.py 5f23840e89e5cc2f IMPORT FAST PATH PASS jobs 8636
