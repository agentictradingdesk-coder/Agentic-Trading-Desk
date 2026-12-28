# L5 LEDGER: the card (edition 2, on layer 2 edition 2 and layer 4)

Edition 2 (8 Oct 2026, LAYERS) = edition 1 (CARD_L5_V1.md 11221e7bf694354d, code/prod_L5_v1.py 5af46fd7adfb4723) + two changes:
1. THE SLICES (the owner's standing rule, 8 Oct 09:5x Berlin:; CHOICE L5-2 ruled A by the JUDGE, FOR LAYERS 08:16:28Z): the folder of D holds, in twin/L5_SLICE/<fire day>/ for the fire days D-1 (complete) and D (answers known by the end of D), for EVERY layer 2 setting (the default and the 14 beside) x side x set x axis holding a fire of that day, and every answer (5 questions x 2 entries x 3 horizons: 120 min and layer 4's 60 and 240 beside), the fires answered (n) and the yeses (yes); and per side the pool. Membership by layer 2's own definitions (imported). Any window of days = the sum of each day's complete slice (from the folder of the day after it, the last day's from its own folder); any floor or FOUND = a filter; nothing recomputed by the bed. Measured on 21 Jul: about 220,000 cells a day over every setting (layer 2's count). New check L5.H12 SLICES EQUAL RECORD: the record's n and yes of every owed cell = the sum of the slices.
2. THE ERROR IN ITS CENTERED FORM (LRUN's fault on 21 Jul, FOR LAYERS 08:15:31Z): edition 1 computed SE^2 from the expanded sums (sum x^2 - 2 m sum x n + m^2 sum n^2), which cancel when x_t is close to m n_t every day: the record said z -5835.200004 where the recompute apart differed (C.D4.S02|M1|ALL|FADE|moved_02, 2 days). Edition 2 keeps each day's x_t and n_t and sums (x_t - m n_t)^2 (the recompute's own form); the recompute compares numbers to one unit in the 6th significant place.
Settings: registers/SETTINGS_L5_V2.tsv (= V1 + J10, the horizons sliced). The record rows are edition 1's, unchanged; oracle_L5_v1.py stays the recompute apart.

Edition 1's card, carried forward:

Edition 1 (8 Oct 2026, lane LAYERS for the JUDGE, goal 2 of the owner's day; PAPER F258) is the card of code/prod_L5_v1.py. It carries forward the old unit (daybuilds/l5_ledger/ARCHITECTURE.md 7ae4456245bec9ea, LEDGER_V2's law: "as of day D, which cells have PROVEN, on days they had not seen, that they pay"; "Layer 5 writes ONE EDITION PER DAY and SELECTS NOTHING") onto the new layers, with its currency replaced: no net. The score of a cell is now each of the five questions of D5 (layer 4), against the pool of its side, with LEDGER_V2's day-clustered error. Architecture: registers/ARCH_REDESIGN_L5_V1.md.

## I. The input contract (registers/SETTINGS_L5_V1.tsv)
--settings, else L5_SETTINGS, else the newest registers/SETTINGS_L5_V<n>.tsv. J01: layer 2's code (prod_L2_v2.py, its sha16 checked): the era, the fires, the 25 sets, the sides and the main axes come from its own functions (load_day, SETS, side_mask, is_main), never retyped. J02: layer 2's settings (sha16 checked). J03 to J05: the owed cells (layer 2's L2_CELL status rows, the word SEARCHABLE). J06: layer 4's part. J07, J08: the trades. J09: the fewest days for a z (2). Q01 to Q05: the questions read from layer 4. M01 to M03: the recorded means (offer, heat, heat before +0.6). An input file named by a row is found beside the code, in registers/, or in a folder of L5_INPUT_DIRS.

## 1. Purpose and meaning
**What it is.** As of day D, for every cell layer 2 calls SEARCHABLE on D (a main axis x one of the 25 sets x a side), and each trade (FADE, RIDE) and question: how many of its fires were answered (n), how many said yes, the share, the excess over the pool of the same side on the same days, and how sure that excess is (z, day-clustered). Beside: the cell's mean offer, heat and heat before +0.6 (recorded). L5 selects nothing: no cell is FOUND or a WORD here (that law waits for the owner's choice L5-1).
**How to read it.** share 0.62 on reached_06 with pool 0.50 and z 2.1: the cell's fires touched +0.6 within 120 min 12 points more often than their side's fires on the same days, and the excess holds across days. A z needs 2 days with a fire in the cell (FEW_DAYS otherwise). Empty = no fire answered (NO_FIRE), too few days (FEW_DAYS), or no spread between days (NO_SPREAD).
**The time rule.** A fire's answer is used as of D only when layer 4 knew it by the end of D (known_at at or before D+1 00:00): a late fire of D enters the next day's ledger. Every L5 row is as of, and known at, D+1 00:00.
**Who reads it.** The bed and the strategies (goal 8).

## 2. Inputs and outputs
**Inputs** (read only, each through its SEAL): layer 1's finals of every era day (through layer 2's load_day), layer 2's final of D (L2_CELL: the status rows), layer 4's finals of the era days (the twin, equal to the record by L4.H10). An era day without a layer 4 final is a hole: its fires count in the era, not in the answers (named in L5.H08).
**Outputs**, three parts in layer 0B's row form (coin ALL; as_of_us = known_at_us = D+1 00:00; flags win=<D>:<D>:<era days>):
| part | name | one row per |
|---|---|---|
| L5_CELL | `<axis>`\|`<set>`\|`<side>`\|`<trade>`\|`<question>`\|`<field>` (n, yes, share, excess, z, days) | owed cell x trade x question x field |
| L5_CELL | `<axis>`\|`<set>`\|`<side>`\|`<trade>`\|`<mean>`_mean and _n | owed cell x trade x mean |
| L5_POOL | `<side>`\|`<trade>`\|`<question>`\|n, yes, share | side x trade x question |
| L5_ERA | days, l4_days, fires, fires_answered, answers_waiting, cells | field |
The day folder: the three records, twin/L5_CELL/{VQ,RQ,VM,RM}.npy and index.json (cells, questions, means, fields, reasons), parts/*.manifest.tsv and *.inputs.tsv, MANIFEST, HEALTH, SEAL, then the pointer.

## 3. The rules
1. The era: layer 2's era_days of the layer 1 home to D; D itself must be there; layer 2's final of D must be sealed.
2. The owed cells: the L2_CELL rows `<axis>|<set>|<side>|status` of D whose value is SEARCHABLE and whose axis is main (layer 2's is_main), sorted.
3. The fires of each era day and their membership: layer 2's load_day with the default word setting: a fire is in a cell when its code on the axis is in the set and in a cell (rule 5 of CARD_L2_V2), the axis counted that day, the fire of the side (side_mask).
4. An answer: layer 4's value of `<trade>|<question>` for the fid, used when not empty and known by D+1 00:00.
5. The pool of a side on day t (per trade, question): every fire of the side with an answer; p_t its share of yes.
6. The score of a cell (LEDGER_V2 s1 (3), a yes for the net): per day n_t, y_t, x_t = y_t - n_t p_t; n, yes, days = sums and the days with n_t > 0; share = yes / n; excess m = sum x_t / n; SE^2 = (sum x_t^2 - 2 m sum x_t n_t + m^2 sum n_t^2) / n^2 x days / (days - 1); z = m / SE.
7. The means: the mean of the answered values of the cell's fires, and their count.
8. The checks before the seal (section 6); a FAIL leaves the folder unsealed (rc 2).

## 4. Edge cases
registers/EDGES_L5_V1.tsv: one planted era (3 days, 7 fires, 2 axes, 4 owed cells and 1 not owed), 37 exact answers: an excess 0 on both days (z empty NO_SPREAD); the side ALL with a z worked by hand (-1.5); one day only (FEW_DAYS); an axis not numeric on a day and a reason code (in no cell); a question never answered (NO_FIRE); the means with an answer known after D left out; the pool per side; the era with a layer 4 hole and an answer waiting; a cell layer 2 does not call SEARCHABLE (no row).

## 6. The health checks (each day, before its seal)
| id | check | PASS when |
|---|---|---|
| L5.H01 | COMPLETE | every owed cell x trade x question x field and every mean has exactly one row |
| L5.H02 | NO LOOK-AHEAD | every row as of and known at D+1 00:00; the answers known after D are counted apart (answers_waiting), never used |
| L5.H03 | STAMPS | an empty value exactly when a reason; stale 0 |
| L5.H04 | THE UNIT'S LAW, RECOMPUTED | code/oracle_L5_v1.py (its own reader of layer 1's twin and layer 4's RECORD, the sets as written in CARD_L2_V2 rule 6, plain sums per day) equals every pool and era row and every row of a fixed sample of cells (every 50th owed cell, the first, the last) |
| L5.H05 | IDENTITIES | yes <= n; 0 <= share <= 1; the ALL pool holds LONG + SHORT |
| L5.H07 | COPIES | the owed cells are layer 2's status rows (count named) |
| L5.H08 | DAY TO DAY | NOTE: the era days, the layer 4 days, the holes |
| L5.H09 | INPUT SEALS | layer 2's final of D, every layer 1 and layer 4 day read through its SEAL |
| L5.H10 | TWIN EQUALS RECORD | every L5_CELL row equals its twin cell |
| L5.H11 | SEAL | every file listed with size and sha16, read only |

## 7. Open (the owner's)
- L5-1: what makes a cell FOUND (the old law: n >= 40, days >= 8, episodes >= 18, money z >= 1.5; the money is gone). A (recommended): edition 1 records and selects nothing until the bed has read 20 Jul to 24 Sep; then a FOUND law on the question he names. B: now: FOUND = layer 2 SEARCHABLE and z >= 1.5 on reached_06 for the cell's trade.
- The chance line (LEDGER_V2 (7): random cells under the same law): not in edition 1; the bed can draw it from the twins.

## 5. The tests of edition 1 (code/prod_L5_v1.py 5af46fd7adfb4723; settings SETTINGS_L5_V1.tsv b3226771c59fb508)
| test | what | result | where |
|---|---|---|---|
| T1/T2 | the planted era of EDGES_L5_V1.tsv (fa2fa0408c1fa8ba) through the producer and oracle_L5_v1.py 6c3ae003f87a3a84 | PASS: 37 of 37 answers exact; every oracle row equal | prove_L5_v1.py 025a5682ae1faf65 edges (work_LAYERS/l5/tests/t1c) |
| BREAKS | 6 planted defects (an answer known after D used, the pool of the whole day not the side, the side ignored in a cell, the mean over every fire, no day clustering, every status owed) | PASS: 6 of 6 caught | prove_L5_v1.py breaks (tests/brk3) |
| T3 | L5.H04 on the real days: the recompute apart of every pool and era row and a fixed sample of cells | PASS on 20 Jul and 21 Jul: 8,232 rows each, 0 differ (to the 6th decimal) | job 9713 |
| the first run | job 9705: H04 FAILED on 4 rows a day, each differing by one unit in the 6th decimal (a value half way, -1.1953125, rounds either way with the order of the sums) | fixed: the recompute compares numbers to 1.5e-6; the r1 folders stay unsealed (BUILDING) | job 9705 |
| T5 | 21 Jul written twice | PASS: 3 records and 4 twin files byte-equal | job 9713 |
| the days | 20 and 21 Jul in the test home (layer 1 and 2: LYD's test homes l12t/L1b, L2b; layer 4: work_LAYERS/l4/home) | PASS: 20260720_r2 SEAL 64b4c11f130b6729, 20260721_r2 SEAL 0615897437fe518c: 5,600 cells owed, 403,296 rows each | job 9713 |
| cost | one day | 3 s, 1 core, 376 MB | job 9713 |
Gaps: 6 to 19 Jul have no TRUTH parts in layer 0B (holes, named in L5.H08): until they are built, the ledger's answers start on 20 Jul. On 21 Jul the pool (ALL, 210 fires answered): FADE reached +0.6 0.59, RIDE 0.39; FADE touched -3.0 0.029.

## 5b. The tests of edition 2 (code/prod_L5_v2.py; SETTINGS_L5_V2.tsv)
| test | result | where |
|---|---|---|
| T1/T2 | PASS: edition 1's 37 answers exact, every oracle row equal | prove_L5_v2.py edges |
| BREAKS | PASS: edition 1's 6 of 6 | prove_L5_v2.py breaks |
| SLICES | PASS: a planted era of 3 days, 2 L5 days written, L5.H12 slices = record, the exact slice values of 6 cells, every setting with an answered fire | prove_L5_v2.py slices |
| SLICEBREAKS | PASS: 4 of 4 (a late answer in a slice, the side ignored, the population ignored, a cell holding its first grade only) | prove_L5_v2.py slicebreaks |
| T3 | PASS: 20 and 21 Jul on LRUN's sealed homes (volat_lyr L1 20260721_r5, L2 r1, L4 r1): L5.H04 8,304 rows 0 differ (LRUN's fault on 21 Jul fixed), L5.H12 112,040 rows equal | job 9783 |
| T5 | PASS: records, twin and slices byte-equal | job 9783 (the slices' .npz checked by hand there; the prover compares them from this edition) |
| size and cost | 14.5 MB (20 Jul), 23.5 MB (21 Jul) a folder; about 10 s a day, 1 core, 640 MB | job 9783 |
| the first form | int32, uncompressed, empty cells kept: 220 and 340 MB a folder (job 9778): replaced before any install | job 9778 |

INSTALL PASS L5 prod_L5_v2.py 7134494dbcf13c48 T1 PASS T2 PASS BREAKS PASS SLICES PASS T3 PASS T5 PASS jobs 9783,9786
