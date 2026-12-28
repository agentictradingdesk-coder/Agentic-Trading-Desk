# OUTCOME: the card (edition 1)

Edition 1 (5 Oct 2026, the JUDGE lane WI, PAPER F258): producer OUTCOME gives the hindsight columns that EXIT, SHAPE and SEQUENCE read with v() and q() and no producer gives (registers/WORD_INPUTS_MAP_V1.tsv): close240, giveback, n_swings, pay1, pay1_min, maxheat, maxheat_min, heat_b4. Sources: E1_LABELS_V2.tsv line 2 ("q('grading') the outcome fifth (hindsight)") and its EXIT, SHAPE, SEQUENCE rows; E1_LABELS_ARCHITECTURE_V1.md (giveback_pp "points given back from the best to the close"; close240_pp "points net at 240"; pay1_pp "points of the first pay"; heat_b4_pp "points of heat before the first pay"; swings_few, swings_many "swings"); ARCHITECTURE.md line 167 (FIRE_SWINGS: n_swings, pay1..3 (net, min), heat_before_pay1_net, max_pay, max_heat (net, min): "the excursions of the gross path (pm + fee) across the entry price; sizes net") and line 168 (q fifths); RECEIPT_E1_SWINGS_20260929.md (the hand cases S1 to S6: "exactly at entry has no side", "net -0.05 is gross +0.04, a pay swing"); CARD_TRUTH_PATH_V1.md (the fade path, S03, rules 8 to 11). Old values and old code are never a source: code/swings_all.py is not read.

## 1. Purpose and meaning

**What it is.** The shape of a fade after its fire, from its path: where it closed at 240 minutes, how much it gave back from its best, how many times it swung across the entry price, its first pay (size and minute), its deepest heat (size and minute) and the heat before its first pay. Hindsight: known only after e + 240 min, never at the fire.

**What it is used for.** Grading only: EXIT (a fast exit or holding would have won), SHAPE (one way or choppy), SEQUENCE (paid then run over, run over first, clean).

**How to read it.** Points of the fade, net of the fee 0.09 (TRUTH_PATH rule 8): above 0 a gain. A pay is a run of minutes with the gross (net + 0.09) above 0; a heat a run below 0; a minute exactly at the entry price (gross 0) belongs to neither. Sizes are net: a pay can have a net size below 0 (gross +0.04 is net -0.05).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)







**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five.

**The settings** (registers/SETTINGS_OUTCOME_V1.tsv): per fire, from TRUTH_PATH S03 (the fade, 240 minutes) at the whole minutes k = 1 to 240.

| Setting | value | Metrics |
|---|---|---|
| S01 | the value at k = 240 | close240 |
| S02 | the highest value of k = 1 to 240 (the best) | (max_pay; read by S03) |
| S03 | S02 less S01 | giveback |
| S04 | the number of pays and heats | n_swings |
| S05 | the highest value of the first pay | pay1 |
| S06 | its minute k (the first k at that value) | pay1_min |
| S07 | the lowest value of the heats | maxheat |
| S08 | its minute k (the first) | maxheat_min |
| S09 | the lowest value of the heats before the first pay | heat_b4 |

The q() fifths of these columns are LEVELS v2 fires-base rows on the OUTCOME settings (no new producer; OPEN-4). The scale and the limits: filled by the test run (T6).

## 2. Inputs and outputs

**Inputs.** TRUTH_PATH S03 of each fire (prod_TRUTH_PATH: the fade at the whole minutes k = 0 to 240 after e, exact; empty with its reason), handed in as an argument; the fires are TRUTH_PATH's (the engine's EXHAUSTION list, SIDE OPEN-2).

**Outputs.** One row per fire of D and setting, keyed by fid, as_of e + 240 min (hindsight): a number or empty with its reason.

The 8 stamps (A1's table): producer (OUTCOME, TRUTH_PATH, the stamper, each with sha16); source (TRUTH_PATH's manifest); as_of e + 240 min; known_at TRUTH_PATH S03's known_at (its last row read, at or before e + 240 min); age_at_entry none (never read at a fire); max_staleness TRUTH_PATH's 30 s; stale TRUTH_PATH's; empty_reason none or the reason.

- Beside, switched off: V-ZEROSPLIT ('<setting>.zerosplit_off': a minute at the entry price ends a run, OPEN-2 B).
- Empty reasons: TRUTH_PATH's passed on (FEED_HOLE, NO_FILE); NO_PAY (new: no pay in the path, for S05, S06); NO_HEAT (new: no heat, for S07, S08, and for S09 when no heat comes before the first pay).
- Flags: TRUTH_PATH's passed on (BAD_INPUT:<COIN>).

## 3. Where the information comes from, and how it is processed

1. The values v(k), k = 1 to 240: TRUTH_PATH S03 at e + k min, exact (TRUTH_PATH rule 11: compared on the exact values, never the written ones); S03 empty gives every setting empty with its reason [TRUTH_PATH rules 9, 10].
2. The gross g(k) = v(k) + 0.09 (the fee of E1_DIALS_V1.json fee_pp, read, never written) [ARCHITECTURE.md line 167: "the gross path (pm + fee)"].
3. A minute is pay when g(k) > 0, heat when g(k) < 0, neither when g(k) = 0 [RECEIPT_E1_SWINGS S4, S6].
4. A run: consecutive minutes of one kind; a minute of neither kind is skipped and does not end a run (OPEN-2 A) [RECEIPT S5: a skipped minute].
5. S04: the number of runs (pays and heats).
6. S05: the highest v(k) of the first pay run; S06 the first k at that value; no pay run: both empty NO_PAY.
7. S07: the lowest v(k) of all heat runs; S08 the first k at it; no heat run: empty NO_HEAT.
8. S09: the lowest v(k) of the heat runs before the first pay run; no pay run: of all heat runs (OPEN-3); no heat before the first pay: empty NO_HEAT (OPEN-3).
9. S01 = v(240); S02 = the highest v(k), k = 1 to 240; S03 = S02 - S01, exact [E1_LABELS_ARCHITECTURE_V1: "given back from the best to the close"].
10. Values written as TRUTH_PATH's (6 decimals, a half away from zero), computed on the exact values.

**OPEN.**
- OPEN-1 the best of S02: A (recommended) the whole-minute values (as the record's minute closes); B TRUTH_PATH's highest at any moment of (e, e + 240 min].
- OPEN-2 a minute at the entry price: A (recommended) skipped, the run goes on; B it ends the run (V-ZEROSPLIT).
- OPEN-3 heat_b4 with no pay at all: A (recommended) the lowest heat of the path (every heat came before a pay that never came); B empty NO_PAY.
- OPEN-4 the q() fifths: A (recommended) LEVELS v2 fires-base rows on S01, S03 to S09 (the same columns at the EXHAUSTION fires of the 14 days before D); B the record's learning fires (FIRE_READ: "edges cut on learning fires only"): the learn period is undefined (a question for the owner).

## 4. Edge cases

The plant: 'path:<v1>,<v2>,...' = TRUTH_PATH S03's values at k = 1, 2, ... (net points, exact), every later k holding the last value; 'k240:<v>' = the value at k = 240; 'path:empty:<REASON>' = S03 empty with that reason. A fire of ETH, D = 2026-08-21. Every case is a row of registers/EDGES_OUTCOME_V1.tsv with every setting's answer.

| Case | Edge | Planted | Answer |
|---|---|---|---|
| E1 | pay first, a heat, a pay | path 0.5, 1.0, -0.3, -0.8, 0.2 | S04 3; S05 1.0, S06 2; S07 -0.8, S08 4; S09 EMPTY NO_HEAT; S01 0.2, S02 1.0, S03 0.8 |
| E2 | heat first | path -0.5, -0.9, 0.6 | S04 2; S05 0.6, S06 3; S07 -0.9, S08 2; S09 -0.9; S01 0.6, S02 0.6, S03 0 |
| E3 | net -0.05 is gross +0.04: a pay | path -0.05 | S04 1; S05 -0.05, S06 1; S07, S08, S09 EMPTY NO_HEAT; S03 0 |
| E4 | a minute exactly at the entry price | path 0.5, -0.09, 0.5 | S04 1 (V-ZEROSPLIT 2); S05 0.5, S06 1 |
| E5 | never paid | path -0.5 | S04 1; S05, S06 EMPTY NO_PAY; S07 -0.5, S08 1; S09 -0.5 (OPEN-3 A) |
| E6 | the path empty | path empty FEED_HOLE | every setting EMPTY FEED_HOLE |
| E7 | a tie at the best | path 1.0, 0.5, 1.0, 0.2 | S04 1; S05 1.0, S06 1 (the first k); S02 1.0, S03 0.8 |
| E8 | the last minute | path 0.1; k240 0.3 | S01 0.3, S02 0.3, S03 0; S05 0.3, S06 240 |
| E9 | the deepest heat after the first pay | path 0.4, -2.1, 0.1 | S04 3; S05 0.4, S06 1; S07 -2.1, S08 2; S09 EMPTY NO_HEAT; S03 0.3 |
| E10 | just below the entry price | path 0.5, -0.090001, 0.5 | S04 3; S07 -0.090001, S08 2 |

N1 the input empty: E6 (FEED_HOLE; NO_FILE the same way); N2 the input 0: a net 0 is gross 0.09, a pay (E3's rule); N3 the floors are WORDS's, not OUTCOME's; N4 a path crossing 00:00 is TRUTH_PATH's (its rule 4); N5 never read at a fire (hindsight); N6 and N7 do not apply (one fire's own path); N8 TRUTH_PATH's rows after e + 240 min are not read (rule 1).

## 5. Test cases

| Test | For OUTCOME |
|---|---|
| T1 Edge cases | the 10 cases of EDGES_OUTCOME_V1.tsv through prod_OUTCOME_v1.py, the paths planted as TRUTH_PATH rows |
| T2 The independent reading | code/oracle_OUTCOME_v1.py from this card only; edges_check_v14.py --producer OUTCOME --tag OUTCOME |
| T3 The real days | 17 Sep 2026: every EXHAUSTION fire's TRUTH_PATH S03, the runs recomputed apart (a second script): 0 differ |
| T4 Stamps and empties | the 8 stamps; empty never 0; as_of e + 240 min |
| T5 Same bytes | day(D) twice |
| T6 Scale and limits | the spread of each setting over the fires of the real days, written into part 1 |

