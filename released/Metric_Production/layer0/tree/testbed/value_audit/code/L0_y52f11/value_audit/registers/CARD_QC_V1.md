# QC: the card (edition 1)

Edition 1 (5 Oct 2026, the JUDGE lane WI, PAPER F258): producer QC gives qc('column') of E1_LABELS_V2's dialect, which no producer gives (CARD_WORDS_V4 rule 3: "no producer gives it tonight, so no family reading qc() is added"; registers/WORD_INPUTS_MAP_V1.tsv: OURBOOK, CROWD, DAY, PACE). Sources: E1_LABELS_V2.tsv line 2 ("qc('column') the as-of fifth of a register column on the same-side fires of the days before"); its OURBOOK, CROWD, DAY and PACE rows ("top fifths of the same-side fires of the days before"); CARD_LEVELS_V3.md rules 1, 2, 5 to 10 (the days, the filled law, the cuts and the classing); SETTINGS_LEVELS_V2.tsv (a fires base: min_count 100); CARD_SIDE_V1.md (the side). Old values and old code are never a source.

## 1. Purpose and meaning

**What it is.** The fifth of a fire's value of a register column against the same column at the fires of the same side on the 14 days before the fire's day: is this fire's value high for now, among our own fires of its side.

**What it is used for.** The fifth half of four word families (a word = its fifth AND its floor): OURBOOK (BOOK-GREEN at 4 or more, BOOK-BLEEDING at 2 or less, ff_open_in_profit_share), CROWD (CROWDED at 4 or more, crowd_30m_n), DAY (DAY-BLEEDING at 4 or more, DAY-PAYING at 2 or less, ff_done_stopped15_share), PACE (MANY-FIRES-NOW at 4 or more, ff_fires_30m).

**How to read it.** 1 the none value (OPEN-2: no none class today), 2 to 5 the quarters of the sizes of the same-side values of the 14 days before (LEVELS rule 10: a value exactly at a cut falls in the lower fifth). Empty with its reason: too few same-side values (FEW_VALUES, under 100), a window before the record (NOT_FILLED), the fire's value or side empty.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)








**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five.

**The settings** (registers/SETTINGS_QC_V1.tsv): one per column; every column's own producer is missing today (WORD_INPUTS_MAP_V1), so each setting waits for its column.

| Setting | column (the table's name) | its producer | Metrics |
|---|---|---|---|
| S01 | ff_open_in_profit_share | missing (a question for the owner) | qc('ff_open_in_profit_share') |
| S02 | crowd_30m_n | missing (a new Y3 count) | qc('crowd_30m_n') |
| S03 | ff_done_stopped15_share | Y2 S10, always NOT_DEFINED (a question for the owner) | qc('ff_done_stopped15_share') |
| S04 | ff_fires_30m | missing (a new Y3 count) | qc('ff_fires_30m') |

The scale and the limits: filled by the test run (T6).

## 2. Inputs and outputs

**Inputs.** The column's producer: its value at each fire (its at(e) for the fire; a per-fire row) on D and on the 14 days before; SIDE S01 of each fire (prod_SIDE_v1.py), the engine's EXHAUSTION fires (OPEN-2 of SIDE).

**Outputs.** One row per fire of D and setting, keyed by fid, as_of the fire's t: the fifth (1 to 5, or minus for a negative value) or empty with its reason. The cuts of D per side are fixed for the whole day (known at 00:00 of D, from D-14 to D-1).

The 8 stamps (A1's table): producer (QC, SIDE, the column's producer, the stamper, each with sha16); source (the column's and SIDE's manifests); as_of the fire's t; known_at the later of the fire value's known_at and the cuts' (00:00 of D); age_at_entry 0 at the fire; max_staleness the column's; stale the column value's; empty_reason none or the reason.

- Beside, switched off: V-ANYSIDE ('<setting>.anyside_off': every fire of the 14 days, both sides) and V-FEW ('<setting>.few_off': min_count 1, empty FEW_VALUES only when n is 0).
- Empty reasons: FEW_VALUES and NOT_FILLED (LEVELS's), the column's reason passed on, SIDE's reasons passed on.
- Flags: the column value's flags (LEVELS rule 12).

## 3. Where the information comes from, and how it is processed

**Source.** The column's producer's rows at the fires (its at(e) per fire) and SIDE's rows, through their day() and at() handed in as arguments (STEP2 skill 5); never the old register.

**The rules.**
1. The population of a fire f of D: the fires of the 14 UTC days before D (D-14 to D-1) whose SIDE S01 equals f's [E1_LABELS_V2 line 2: "the same-side fires of the days before"; LEVELS rule 1: 14 days, the owner's]. The fires of D itself are never in D's cuts [LEVELS rule 1].
2. Filled: when D-14 is before 29 Sep 2025, empty NOT_FILLED [LEVELS rule 2].
3. The values: each population fire's column value at that fire (its at(e)); an empty value is left out and counted in n_empty, never taken as 0 [LEVELS rule 5]; a fire whose side is empty is in no population.
4. The none value: none (OPEN-2 A): a 0 is classed by its size like any value [LEVELS rule 6 for a setting whose none_value is empty].
5. The sizes |v| make the cuts; n their count [LEVELS rule 7].
6. Too few: n under 100 (the fires-base min_count of SETTINGS_LEVELS_V2's E1 rows) gives empty FEW_VALUES [LEVELS rule 8].
7. The cuts: the n sizes sorted x(0) to x(n-1); cut k (k = 1, 2, 3) = x(j) + f (x(j+1) - x(j)), h = (n - 1) k / 4, j its whole part, f = h - j; exact [LEVELS rule 9].
8. The fifth of f's value v: empty with v's reason when v is empty; with s = |v|: 2 when s is at most cut 1, 3 at most cut 2, 4 at most cut 3, 5 above; minus the fifth for a negative v [LEVELS rule 10].
9. The fire's side empty: empty with SIDE's reason.
10. known_at: the later of v's known_at and 00:00 of D (the cuts are known when D begins) [WORDS rule 4].

**OPEN.**
- OPEN-1 how many days before: A (recommended) 14, LEVELS's (the owner's rule for every scale); B every day before D in the record.
- OPEN-2 a none class for a register column: A (recommended) none (no E1_MEASURES_V2 row names one); B 0 as the none value (class 1) for the counts crowd_30m_n and ff_fires_30m.

## 4. Edge cases

The plant: 'vals:<LONG|SHORT>:<k>:<a>:<b>' = fires of that side on day D-k with the column values a, a + 1, ..., b (one fire each, integers); 'fire:<LONG|SHORT>:<v>' = the fire read on D (its value v; 'none' = empty NO_INPUT); 'badside' = the fire's side empty BAD_INPUT; D = 2026-08-21 unless 'day:<YYYY-MM-DD>'. With the values 1 to 100 the cuts are 25.75, 50.5 and 75.25 (rule 7: h = 24.75, 49.5, 74.25). Read S01 (the four settings share the rules). Every case is a row of registers/EDGES_QC_V1.tsv.

| Case | Edge | Planted | Answer |
|---|---|---|---|
| E1 | exactly at cut 2, n exactly 100 | LONG 1 to 100 on D-1; fire LONG 50.5 | 3 |
| E2 | just above cut 2 | the same; fire 50.51 | 4 |
| E3 | exactly at cut 3 | fire 75.25 | 4 |
| E3b | just above cut 3 | fire 75.26 | 5 |
| E4 | exactly at cut 1 | fire 25.75 | 2 |
| E5 | n = 99 of the side, the other side full | LONG 1 to 99, SHORT 1 to 100 on D-1; fire LONG 50 | EMPTY FEW_VALUES; V-ANYSIDE 3 (cuts 25.5, 50, 75 of 199); V-FEW 3 (cuts 25.5, 50, 74.5 of 99) |
| E6 | the fires of D are not in D's cuts | LONG 1 to 100 on D (k = 0); fire LONG 50 | EMPTY FEW_VALUES |
| E7 | the first day of the window | LONG 1 to 100 on D-14; fire 50.5 | 3 |
| E7b | the day before the window | LONG 1 to 100 on D-15; fire 50.5 | EMPTY FEW_VALUES |
| E8 | the fire's value empty | LONG 1 to 100 on D-1; fire LONG none | EMPTY NO_INPUT |
| E9 | the fire's side empty | LONG 1 to 100 on D-1; badside | EMPTY BAD_INPUT |
| E10 | a window before the record | day 2025-10-05; LONG 1 to 100 on D-1 | EMPTY NOT_FILLED |
| E11 | a 0 with no none class (OPEN-2 A) | LONG 1 to 100 on D-1; fire 0 | 2 |

## 5. Test cases

| Test | For QC |
|---|---|
| T1 Edge cases | the 13 cases of EDGES_QC_V1.tsv through prod_QC_v1.py, the columns planted |
| T2 The independent reading | code/oracle_QC_v1.py from this card only; edges_check_v14.py --producer QC --tag QC |
| T3 The real days | waits for a column producer (all four are missing); then 17 Sep 2026 against a recompute apart |
| T4 Stamps and empties | the 8 stamps; empty never 0; known_at never after as_of |
| T5 Same bytes | day(D) twice |
| T6 Scale and limits | n per side and setting on the real days, written into part 1 |

