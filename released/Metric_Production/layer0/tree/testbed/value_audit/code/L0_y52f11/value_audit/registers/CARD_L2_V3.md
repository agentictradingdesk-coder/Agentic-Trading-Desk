# L2: the card (edition 3, the episode lives beside)

Edition 3 (8 Oct 2026, LAYERS; CHOICE L2-1 A, the JUDGE 08:28:57Z under the owner's standing rule "each layer should give to the test bed everything available with all settings, all dials"): = edition 2 (code/prod_L2_v2.py b4fb2e344e8603ab, prod_L2_pool_v2.py 6d7a5f4f4dacb658) + THE EPISODE LIVES BESIDE: every LIFE input row of the settings (SETTINGS_L2_V3.tsv J18 L60 = 60 min, J19 L240 = 240 min) is a setting key beside the default, with the default word setting and every fire, its episodes chained with that life (rule 8 with that life); its n_day, e_day, pool and NA per cell x side in the twin (DAY.npz, TOT.npz) like the 14 beside; DAY.json keeps each life's episodes of the day (n_ep_life), TOT.json their era sums (E_life) and floors (epf_life), so the bed applies any life's episode floor as a filter. The record (the default, life 120) is unchanged, byte for byte below the banner.
Tests (job 9798, 6 to 21 Jul built from LRUN's layer 1 home): (a) the default records of 20 and 21 Jul equal LRUN's edition 2 days row for row (5 parts, 1,497,565 cell rows); (b) the identities over 16 days, 0 faults: n of a life = n of the default, e under 60 >= e under 120 >= e under 240 on every cell; (c) e_day of every cell of side ALL recomputed apart (test_L2_lives_v1.py, its own chaining and sets), 0 of 53,400 and 61,175 differ; (d) +5 to 6 MB a day on DAY.npz, +9 MB on TOT.npz; 2.5 to 6 s a day.
Not in edition 3 (CHOICE L2-1 B, measured on 21 Jul, measure_pairs_v1.py): the pairs under every setting key: about 15.5 million pairs a setting, 4,738 MB and 53 s a day: the owner's.

Edition 2, carried forward:

# L2: the card (edition 2, input-proof, on L1 edition 3)

Edition 2 (7 Oct 2026, LYD for the JUDGE, board l2v, PAPER F258) is the card of code/prod_L2_v2.py: edition 1 (CARD_L2_V1.md 67a54e9c4e7dfc19, the card of prod_L2_v1.py 941f7da8ab788f7f, tested T1 to T5 on 6 Oct in a test home, never installed) with THE INPUT CONTRACT (FOR LYD 08:38:44Z (2)) and built on L1 edition 3 (CARD_L1_V4.md: the FIF9 fifths, each sign its own fifths; the no list READ only). Rules changed: 3, 4, 5, 7, 15 (marked EDITION 2); part 4 adds E44a to E46; part 5 is edition 2's results. Everything else is edition 1's text, unchanged. The owner's choices O1 to O7 stay the JUDGE's provisional rulings of 6 Oct 17:13Z.

## I. The input contract (the input rows J01 to J17 of registers/SETTINGS_L2_V2.tsv; ARCH_REDESIGN_L2_V2 section 2b)

The code finds its settings by --settings, else L2_SETTINGS, else the newest L2 row of registers/LAYER_EDITIONS_V1.tsv (J16); every input specific is a row (columns input, producer, match, key, arg), never a word of the code:
- J01 WORD_DEFAULT (K10: the record's word setting), J02 WORD_SETTINGS (the 12 L1 word settings counted, checked against each L1 day's WORD.json), J17 NUMERIC_CUT (K10: the L1 cut whose kind says which axes are numeric).
- J03 to J05 POPULATION (CUSUM, W30, W40 by L1's kind codes 0, 1, 2), J06 to J08 KIND_WORD (the L2_FIRE kind words), J09 and J10 SIDE_CODE (LONG 0, SHORT 1, L1's side codes).
- J11 OUT_OF_POOL (the L1 reasons out of the pool: EDITION_ABSENT, NO_SOURCE, FEW_FIRES, NOT_SERVED), J12 NOT_COUNTED (L1's no-list mask, twin/EDGE/nol.npy).
- J13 MAIN_SCOPES (C, M), J14 VARIANT by the register of the names (L0B_METRIC_CATALOGUE_V3.tsv, column variant_of, its sha16 checked), J15 VARIANT by a suffix row for the producers outside it (_off).
- A new producer or a new name needs no row: it is counted when L1 calls it numeric.
- What still needs code: a new L1 twin form, a new cell grid, a new law (floors, life, contrast).
- The proof ('LYD L2 INPUT PROOF PASS'): work_LYD/l2v2/l2x_inputs_v1.py: with the same code sha16 before and after, a new L1 word setting, the default moved, L1's kind codes and side codes moved, a new edition of the names register, an L1 no-list name and a new producer each pass.

## Edition 1 of the card, carried forward (its rules amended where marked EDITION 2)

## 1. Purpose and meaning

**What it is.** For every fire of day D, which cells it is in (a numeric axis x one of 25 sets of grades x a side), and for every cell how many fires, days and episodes it holds from the era's first built day to D, how many fires its axis served (the pool), and its status: may it be searched. L2 counts; it reads no outcome and finds no edge.

**What it is used for.** Layer 3 reads each cell's siblings and NA remainder; layers 4 and 5 read a cell's fires (a pile) and their outcomes; the test bed reads any cell, any window of days, any setting, by reading only.

**How to read it.** n is the fires in the cell, n_days the days holding one, n_episodes the separate moments (a 120-minute life, within a day); pool_served the fires whose axis was served (a grade or NA), n_na those with no grade; share_of_pool = n / pool_served. The status, in the law's order: BELOW_FLOOR_N, BELOW_FLOOR_DAYS, BELOW_FLOOR_EPISODES, NO_CONTRAST, SEARCHABLE. The 25 cells of an axis: Q1 to Q5 the plus grades (1 to 5), the law's sums LE_Q2 to LE_Q4 and GE_Q2 to GE_Q4 on the plus side, Z the none grade 0, M1 to M5 and the minus sums by size, POS and NEG all of one sign: an asymmetry is read as a cell against a cell (Q4 against M4, GE_Q4 against M_GE_Q4, POS against NEG). A count 0 is a value (the cell exists, no fire is in it); an empty value always names its reason (NO_SOURCE: the side is unknown; NO_POOL: no fire was served, so no share). Thin where the era is short: the first days cannot reach the 3-day floor.

**Who reads it today.** Nobody yet (the redesign, board 6d). Layer 3, layers 4 and 5 and the bed will.

**The five decisions.** Entry, side, fade or ride, exit, why: none directly; L2 says which readings have enough fires to be asked.

**The settings table** (the producer's outputs; the bed's settings are the variants beside):

| setting | part | one row per | what | variants beside (switched off) |
|---|---|---|---|---|
| S01 | L2_FIRE | fire | ep: the fire's episode within D (1, 2, ...) | none |
| S02 | L2_FIRE | fire | kind: CUSUM, CUSUM_W30, CUSUM_W40 | none |
| S03 | L2_FIRE | fire | side: LONG or SHORT | none |
| S04 | L2_CELL | cell x side | n_day: D's fires in the cell | the 14 below |
| S05 | L2_CELL | cell x side | e_day: D's episodes the cell's fires touch | the 14 |
| S06 | L2_CELL | axis x side | pool_day: D's fires whose axis was served (a grade or NA) | the 14 |
| S07 | L2_CELL | axis x side | na_day: D's fires in the pool with no grade | the 14 |
| S08 | L2_CELL | cell x side | n: fires in the cell, the era's first day to D | the 14 |
| S09 | L2_CELL | cell x side | n_days: days with a fire in the cell | the 14 |
| S10 | L2_CELL | cell x side | n_episodes: episodes with a fire in the cell | the 14 |
| S11 | L2_CELL | axis x side | pool_served | the 14 |
| S12 | L2_CELL | axis x side | n_na | the 14 |
| S13 | L2_CELL | cell x side | share_of_pool | the 14 |
| S14 | L2_CELL | cell x side | status | the 14 |
| S15 | L2_CELL | cell x side | clears_day8: 1 when n_days is 8 or more | the 14 |
| S16 | L2_STATUS | status change on D | the new status; the old one in the flags | none (the twin holds each setting's) |
| S17 | L2_PAIR | side x field | the law's pairs of the default setting, counted: tested, below_n, below_days, below_episodes, written | none |
| S18 | L2_ERA | field | the era to D: days, fires, episodes, episode_floor | none |

The 14 beside the default (L1's default word setting K10, the ruled fifths, every fire): the 11 other L1 word settings V-K7, V-K14, V-K30, V-K60, V-K90, V-K200, V-KIND, V-OWN, V-MINUTE, V-Q5 (the law's fifths, 1 to 5), V-NZ5 (each fire's grade under that setting); the populations V-CUSUM, V-W30, V-W40 (the fires of one kind, default words). A cross of two or more (a word setting with a population, a window of days other than the era, another floor, another life) is computed on demand by the same functions (cells_any, pairs_any), never stored.

**The scale and the limits** (T6): in part 5.

## 2. Inputs and outputs

**Inputs** (read only; layer 1's final folders <home>/<d>, the realpath of each day's pointer, home volat_lyr/L1 or a test home; never another folder name; never layer 0B directly, never a grading):
- the era: every L1 day with a final folder, from the first one to D, in date order; D itself must have one (rules 1, 2);
- the fires of each day: twin/READ/READ.json (fids in L1's order: by t, then fid; t; coin; kind 0 CUSUM, 1 CUSUM_W30, 2 CUSUM_W40; side 0 LONG, 1 SHORT, -1 unknown; has_side) (rule 3);
- the axes and their kind: READ.json axes; twin/EDGE/K10_kind.npy (0 numeric, 1 word, 2 mixed) and K10_why.npy (5 EDITION_ABSENT: no cut) (rule 4);
- the grades: twin/WORD/<ws>.npy for L1 edition 2's 12 word settings K10, K7, K14, K30, K60, K90, K200, KIND, OWN, MINUTE, Q5, NZ5 (one int32 code per fire x axis: -5 to 5 a grade under the ruled fifths, 0 none; 1 to 5 under Q5; -5 to 5 under NZ5; 1000 + i a word; -1000 - i the reason i of twin/WORD/WORD.json wr) (rule 5);
- SEAL_<d>.tsv of every era day: each file above is read only when its sha16 is the SEAL's (rule 1).

**Outputs.** day(D) gives five parts, one row per key, in the l0b row form (name, coin, as_of_us, value, known_at_us, stale, empty_reason, flags), sorted by name, coin, as_of_us (L2_FIRE: then fid):

| part | name | coin | as_of_us | one row per |
|---|---|---|---|---|
| L2_FIRE | ep, kind, side | the fire's coin | the fire's t | fire x name |
| L2_CELL | `<axis>`\|`<set>`\|`<side>`\|`<field>` (n_day, e_day, n, n_days, n_episodes, share_of_pool, status, clears_day8); `<axis>`\|`<side>`\|`<field>` (pool_day, na_day, pool_served, n_na) | ALL | D+1 00:00 (the end of D) | cell x side x field |
| L2_STATUS | `<axis>`\|`<set>`\|`<side>` | ALL | D+1 00:00 | status change on D |
| L2_PAIR | `<side>`\|`<field>` (tested, below_n, below_days, below_episodes, written) | ALL | D+1 00:00 | side x field |
| L2_ERA | days, fires, episodes, episode_floor | ALL | D+1 00:00 | field |

- axis: L1's axis name `<scope>.<P>.<name>` (scope C, M or B; a variant name keeps its '_off'); set: one of the 25 cells of rule 6 (Q1 to Q5, LE_Q2, LE_Q3, LE_Q4, GE_Q2, GE_Q3, GE_Q4; Z; M1 to M5, M_LE_Q2, M_LE_Q3, M_LE_Q4, M_GE_Q2, M_GE_Q3, M_GE_Q4; POS, NEG); side: ALL, LONG, SHORT.
- day(D) gives the default (K10, every fire) and the 14 beside: `<name>`\|`<v>`_off on L2_CELL and L2_STATUS, with v one of K7, K14, K30, K60, K90, K200, KIND, OWN, MINUTE, Q5, NZ5, CUSUM, W30, W40. The day's folder (written by code/prod_L2_pool_v1.py) writes the record (.tsv.gz) of the five parts for the default and keeps the 14 beside in the twin (numpy columns).
- at(e_us, D, home): the L2_FIRE rows of D's fires with t at or before e (each episode number is known at its fire, rule 8); the L2_CELL, L2_STATUS, L2_PAIR and L2_ERA rows of D when e is at or after D's end, else those of the era's day before D.
- cells_any(D, home, ws, pop, side, first, n_floor, day_floor, life_min, contrast_max) and pairs_any(D, home, side, first): any cross, on demand, through the same functions.

**The 8 stamps** (A1's table, said for L2):

| stamp | L2_FIRE | L2_CELL, L2_STATUS, L2_PAIR, L2_ERA |
|---|---|---|
| as_of_us | the fire's t | D+1 00:00, the first microsecond after D |
| value | ep 1, 2, ...; kind; side | a count, a share (rule 12), a status word, 1 or 0 |
| known_at_us | the fire's t | D+1 00:00 |
| stale | 0 | 0 |
| empty_reason | NO_SOURCE (side unknown) | NO_SOURCE (LONG, SHORT with no side), NO_POOL (the share with pool 0) |
| flags | fid=`<fid>` | win=`<first day>`:`<D>`:`<days>` on L2_CELL and L2_ERA; FROM_`<old status>` on L2_STATUS |
| name, coin | as the table above | |

known_at here: when the value was known; a reader at T keeps a row only when as_of and known_at are both at or before T. An episode number is known at its fire (it depends only on the fires before it); a count over D is known at the end of D.

Empty reasons: NO_SOURCE, NO_POOL.

Flags: FROM_SEARCHABLE, FROM_BELOW_FLOOR_N, FROM_BELOW_FLOOR_DAYS, FROM_BELOW_FLOOR_EPISODES, FROM_NO_CONTRAST.

A refusal (D without a final L1 folder or its SEAL; an era day whose file does not match its SEAL) gives no row at all; a cell of an axis never counted has no row: the tests write it REFUSED.

## 3. Source and processing

Sources: layer 1's built days only (<home>/<d>, written by code/prod_L1_pool_v7.py 8471ec4774c2386d with code/prod_L1_v2.py e8a8099cd5e022b2; their stamps registers/ARCH_REDESIGN_L1_V2.md section 4). Times are microseconds since 1970 UTC; D+1 00:00 is the first microsecond after D.

1. **The day.** L2 reads an L1 day only from its final folder (the realpath of <home>/<d>) when SEAL_<d>.tsv is there, and each file it reads only when the file's sha16 is the SEAL's. D without a final folder, or an era day with a file that does not match its SEAL: refused (no row). [CARD_L1_V3 part 2; LAYERS_DESIGN_V1 section 2.2]
2. **The era.** The era's days to D: every L1 day with a final folder, from the first one to D, in date order; a later day is never read. A day between them without a final folder is a hole: not counted. [the law s1, the record-era rules]
3. **The fires.** The fires of D: READ.json's fids in its order (t, then fid); kind and side from READ.json (side -1: unknown). EDITION 2: a kind code and a side code are named by the input rows J03 to J10, never in the code. [CARD_L1_V3 rule 2; the owner's ruling 3 A]
4. **The axes counted.** EDITION 2: An axis of day d is counted when L1's cut named by J17 (K10) of d calls it numeric (EDGE twin: kind 0), d's L1 cut has a window (EDGE.json days; none: L1's first day, EDITION_ABSENT) and the axis is not on L1's no list (twin EDGE/nol.npy, J12: L1 rule 19, never graded): every scope (C, M, B) and every name, the variants included. A word axis (kind 1) and a MIXED axis (kind 2) are named in the manifest and never counted; on L1's first day no axis is counted, and its fires count only in the era's fields. [the law s1 (2): the categorical axes are named, not counted (F9116); CARD_L1_V3 rules 10, 11]
5. **The class of a code.** For fire f and a counted axis under setting ws, its code w: IN A CELL when -5 <= w <= 5 (a grade; 0 is none); OUT OF THE POOL when w is a reason of the input row J11 (EDITION 2: today EDITION_ABSENT, NO_SOURCE, FEW_FIRES or NOT_SERVED) (the axis not served for this fire); NA (in the pool, in no cell) for any other reason (the reading's own reason, NO_FILE, OFF_ROSTER, NO_ROW, LATE, NOT_IN_WINDOW, ALL_COINS_EMPTY ...) and for a word code (1000 + i). [the law s1 (1), (2): NA the value absent; REFUSED the axis not served; EDITION-ABSENT not in the pool]
6. **The 25 cells of an axis** (one grid for every word setting; O6 A2, the JUDGE's provisional ruling 17:13Z): Q1 {1}, Q2 {2}, Q3 {3}, Q4 {4}, Q5 {5}, LE_Q2 {1,2}, LE_Q3 {1,2,3}, LE_Q4 {1,2,3,4}, GE_Q2 {2,3,4,5}, GE_Q3 {3,4,5}, GE_Q4 {4,5} (the law's 11); Z {0} (none); M1 {-1}, M2 {-2}, M3 {-3}, M4 {-4}, M5 {-5}, M_LE_Q2 {-1,-2}, M_LE_Q3 {-1,-2,-3}, M_LE_Q4 {-1,-2,-3,-4}, M_GE_Q2 {-2,-3,-4,-5}, M_GE_Q3 {-3,-4,-5}, M_GE_Q4 {-4,-5} (the minus side, by size); POS {1,2,3,4,5}, NEG {-1,-2,-3,-4,-5}. Under Q5 (1 to 5) Z, the minus cells and NEG hold no fire and POS holds every grade. [the law s1 (2), the cumulative map; the owner's fifths ruling of 16:41Z: grade 0 none, true fifths of the sizes, the minus kept]
7. **Sides and populations.** ALL: every fire of the population; LONG, SHORT: its fires of that side. No era day to D with has_side true: every LONG and SHORT row EMPTY:NO_SOURCE. A fire with an unknown side on a day with a side: in ALL only. The population: every fire (the default); V-CUSUM, V-W30, V-W40: the fires of that kind. EDITION 2: LONG and SHORT are L1's side codes of J09 and J10, the populations L1's kind codes of J03 to J05. [the law s1 (2); FOR LYD 14:05:13Z; the owner's ruling 3 A]
8. **The episodes.** The fires of each day in their order: the first opens episode 1 with end = t + 7,200,000,000 (120 minutes); each next fire with t <= end joins it, and end = max(end, t + 7,200,000,000); a fire with t > end opens the next episode. Every fire of the day takes part (every kind and side); an episode never crosses midnight. [l2_cells.py: LIFE_MIN 120, 't > last_end' opens a new one]
9. **The day counts** (per setting, population and side, over D's fires of that population and side): n_day(cell) = fires whose code is IN A CELL and in the cell's set; e_day(cell) = distinct episodes of those fires; pool_day(axis) = fires IN A CELL or NA; na_day(axis) = fires NA. [the law s1 (2)]
10. **The totals at D** (per setting, population and side), over the era's days d <= D on which the axis is counted: n = sum of n_day; n_days = days with n_day > 0; n_episodes = sum of e_day (an episode never crosses a day, so they add); pool_served = sum of pool_day; n_na = sum of na_day. An axis counted on an era day keeps its rows on every later day (0 on the days it is absent). [the law s1 (2)]
11. **The era and the floor.** L2_ERA: days = the era's days to D; fires = their fires; episodes E = the sum of their days' episodes (every fire); episode_floor = max(6, round(0.15 x E)) with Python's round of the double (half to even: E = 70 gives 10, E = 50 gives 8). One floor for every setting, population and side. [tools/corner_cells.py episode_floor; l2_cells.py episode_floor(n_epi)]
12. **The share.** share_of_pool = n / pool_served in double precision, written round(x, 6) with trailing zeros dropped; pool_served 0: EMPTY:NO_POOL (the status is BELOW_FLOOR_N either way).
13. **The status**, in this order: n < 12: BELOW_FLOOR_N; n_days < 3: BELOW_FLOOR_DAYS; n_episodes < episode_floor: BELOW_FLOOR_EPISODES; share_of_pool > 0.85 (the double): NO_CONTRAST; else SEARCHABLE. A LONG or SHORT row with no side: EMPTY:NO_SOURCE. clears_day8 = 1 when n_days >= 8, else 0. [the law s1 (4); l2_cells.py status_of]
14. **The status changes.** A cell x side x setting whose status at D differs from its status at the era's day before D (that day's totals and floor) gives one L2_STATUS row: value the new status, flag FROM_<old status>. A cell whose axis is counted for the first time on D, a LONG or SHORT cell while either day has no side, and every cell on the era's first day: no row. [the law s1 (4), STATUS_HISTORY]
15. **The pairs, counted.** Over the SEARCHABLE cells (singles) of the default (K10, every fire) on the MAIN axes (EDITION 2: of the scopes of J13, C and M, and not a switched-off variant: for a producer in the register of the names, its row's variant_of (J14); else a dot part of the name after the first ending _off (J15)), side by side: every pair of two singles on different axes is tested; over the era's fires of that side, n = fires in both, n_days = days with one, n_episodes = (day, episode) moments with one; below_n when n < 12, else below_days when n_days < 3, else below_episodes when n_episodes < episode_floor, else written. L2_PAIR holds the five counts; the pairs themselves are not stored (O2 A): pairs_any gives them on demand. LONG, SHORT with no side: EMPTY:NO_SOURCE. [the law s1 (5)]
16. **Text of a value.** A count: a whole number. A share: rule 12. A status: its word.
17. **Stamps.** As part 2.
18. **No clock, no randomness, no file written:** the same days give the same rows (T5).

## 4. Edge cases (76, every one in registers/EDGES_L2_V1.tsv with its exact answers, flags, stamps and variants)

The plant (the grammar of code/oracle_L2_v1.py and code/prove_L2_v1.py): planted L1 day folders under a new root, each <D>_r1 with twin/READ/READ.json, twin/EDGE/K10_kind.npy and K10_why.npy, twin/WORD/WORD.json and the 12 word settings' codes, its SEAL and its final pointer <D>. D = d0 = 20260715, d<k> = D minus k days, dm1 = D plus one day; times in seconds after that day's 00:00 UTC (up to 6 decimals). Items, separated by ';':
- `day:<dk>`: a sealed L1 day (with no fire unless fires are given); `noseal:<dk>`: its folder has no SEAL and no pointer; `badseal:<dk>`: its SEAL lists a wrong sha16 for twin/WORD/K10.npy; `nocut:<dk>`: its K10 cut is EDITION_ABSENT on every axis (L1's first day).
- `axis:<axis>[:word]`: an axis of every planted day, numeric (K10 kind 0) unless ':word'; `absent:<dk>:<axis>`: not among that day's axes.
- `fires:<dk>:<prefix>:<COIN>[/w30|/w40]:<t1>,<t2>,...`: that day's fires <prefix>1, <prefix>2, ... (fid <COIN>_<epoch second>[_w30|_w40], side unknown).
- `words:<dk>:<prefix>:<axis>=<w1>,<w2>,...[:<ws>]`: the codes of those fires on that axis: -5 to 5, a reason word (NO_ROW, NOT_SERVED ...), or @<WORD> a word; without :<ws> under every word setting, with it under that one only (after the others).
- `side:<dk>:<label>:<LONG|SHORT>`: that fire's side (the day's has_side true).
A day named by fires, words or side is planted (sealed) too. A fire with no code on a counted axis reads NOT_SERVED. BASE = day:d3; axis:C.P.X; fires:d2:a:AAA:0,10800,21600,32400,43200,54000; fires:d1:b:AAA:(the same six); fires:d0:c:AAA:(the same six); words:d2:a:C.P.X=1,1,1,1,3,3; words:d1:b:C.P.X=1,1,1,1,3,3; words:d0:c:C.P.X=1,1,1,1,3,3 (written out in full in the cases file). BASE at D: 4 era days, 18 fires, 18 episodes (each fire its own: 3 hours apart), episode_floor 6; C.P.X|Q1|ALL n 12, 3 days, 12 episodes, pool 18, SEARCHABLE.
at: `c=<axis>|<set>|<side>` (S04 to S16: an axis setting reads the cell's axis and side), `f=<label>` (S01 to S03), `p=<side>|<field>` (S17), `e=<field>` (S18). Stamps in seconds after d0's 00:00 (D+1 00:00 is 86400); win as <first dk>:<last dk>:<days>. REFUSED: no row.

Shared input cases (a producer built on another): N1 an empty input (an unsealed day; each class of code of rule 5), N2 the input 0 (a day with no fire), N3 the floors just under and at (E1 to E8), N4 midnight, N5 the read at a fire, N6 too little history (L1's first day), N7 a market input empty for a fire, N8 an input after D. Its own: every rule of part 3 at its boundary (each floor N - 1 and N, the share at 0.85, the floor's rounding, the life's end exactly and one microsecond after, each class of code, the 25 cells, each side and population, each variant where it differs, the pairs' floors and axes).

| case | the edge | plant | at | expected |
|---|---|---|---|---|
| N1a | D's L1 day has no SEAL: refused (rule 1) | BASE; noseal:d0 | e=days | S18=REFUSED |
| N1b | a reading's own reason is NA: in the pool, in no cell (rule 5) | BASE; words:d0:c:C.P.X=1,1,1,NO_ROW,3,3 | c=C.P.X\|Q1\|ALL | S04=3; S06=6; S07=1; S08=11; S11=18; S12=1; S14=BELOW_FLOOR_N |
| N1c | NO_FILE is NA (rule 5) | BASE; words:d0:c:C.P.X=NO_FILE,1,1,1,3,3 | c=C.P.X\|Q1\|ALL | S04=3; S07=1; S08=11; S12=1 |
| N1d | OFF_ROSTER is NA (rule 5) | BASE; words:d0:c:C.P.X=OFF_ROSTER,1,1,1,3,3 | c=C.P.X\|Q1\|ALL | S04=3; S07=1; S08=11 |
| N1e | LATE is NA (rule 5) | BASE; words:d0:c:C.P.X=LATE,1,1,1,3,3 | c=C.P.X\|Q1\|ALL | S04=3; S07=1; S08=11 |
| N1f | NOT_IN_WINDOW is NA (rule 5) | BASE; words:d0:c:C.P.X=NOT_IN_WINDOW,1,1,1,3,3 | c=C.P.X\|Q1\|ALL | S04=3; S07=1; S08=11 |
| N1g | NOT_SERVED is out of the pool (rule 5) | BASE; words:d0:c:C.P.X=NOT_SERVED,NOT_SERVED,NOT_SERVED,NOT_SERVED,NOT_SERVED,NOT_SERVED | c=C.P.X\|Q1\|ALL | S04=0; S06=0; S07=0; S08=8; S09=2; S11=12; S14=BELOW_FLOOR_N |
| N1h | FEW_FIRES is out of the pool (rule 5) | BASE; words:d0:c:C.P.X=FEW_FIRES,1,1,1,3,3 | c=C.P.X\|Q1\|ALL | S04=3; S06=5; S07=0; S11=17 |
| N1i | NO_SOURCE is out of the pool, under OWN (rule 5) | BASE; words:d0:c:C.P.X=NO_SOURCE,NO_SOURCE,NO_SOURCE,NO_SOURCE,NO_SOURCE,NO_SOURCE:OWN | c=C.P.X\|Q1\|ALL | S04=4; S06=6; beside S04:V-OWN=0; S06:V-OWN=0 |
| N1j | EDITION_ABSENT is out of the pool (rule 5) | BASE; words:d0:c:C.P.X=EDITION_ABSENT,1,1,1,3,3 | c=C.P.X\|Q1\|ALL | S06=5; S07=0 |
| N1k | a word code on a numeric axis is NA (rule 5) | BASE; words:d0:c:C.P.X=@UP,1,1,1,3,3 | c=C.P.X\|Q1\|ALL | S04=3; S07=1 |
| N2 | a day with no fire: its counts 0, the totals stand (rules 9 and 10) | day:d3; day:d0; axis:C.P.X; fires:d2:a:AAA:0,10800,21600,32400,43200,54000; fires:d1:b:AAA:0,10800,21600,32400,43200,54000; words:d2:a:C.P.X=1,1,1,1,3,3; words:d1:b:C.P.X=1,1,1,1,3,3 | c=C.P.X\|Q1\|ALL | S04=0; S05=0; S06=0; S08=8; S09=2; S10=8; S14=BELOW_FLOOR_N |
| N4 | an episode never crosses midnight (rule 8) | day:d1; axis:C.P.X; fires:d1:a:AAA:84600; fires:d0:b:AAA:600; words:d1:a:C.P.X=1; words:d0:b:C.P.X=1 | e=episodes | S18=2 |
| N5 | the episode is known at its fire (part 2, rule 8) | BASE | f=c3 | S01=3; S02=CUSUM; S03=EMPTY:NO_SOURCE; stamps S01:known_at=21600 |
| N6a | the era's first L1 day (no cut): no axis is counted, no cell (rule 4) | day:d0; nocut:d0; axis:C.P.X; fires:d0:a:AAA:0,10800,21600; words:d0:a:C.P.X=EDITION_ABSENT,EDITION_ABSENT,EDITION_ABSENT | c=C.P.X\|Q1\|ALL | S04=REFUSED |
| N6b | the era's first L1 day: its fires count in the era (rule 11) | day:d0; nocut:d0; axis:C.P.X; fires:d0:a:AAA:0,10800,21600; words:d0:a:C.P.X=EDITION_ABSENT,EDITION_ABSENT,EDITION_ABSENT | e=fires | S18=3 |
| N7 | a market axis empty for a fire is NA (rule 5, scope M) | BASE; axis:M.P.Y; words:d2:a:M.P.Y=2,2,2,2,2,2; words:d1:b:M.P.Y=2,2,2,2,2,2; words:d0:c:M.P.Y=ALL_COINS_EMPTY,2,2,2,2,2 | c=M.P.Y\|Q2\|ALL | S04=5; S07=1; S08=17; S11=18; S12=1; S13=0.944444; S14=NO_CONTRAST |
| N8 | a day after D leaves D unchanged (rule 2) | BASE; fires:dm1:z:AAA:0; words:dm1:z:C.P.X=1 | c=C.P.X\|Q1\|ALL | S08=12; S09=3 |
| E1 | n exactly 12, 3 days, 12 episodes, share 0.666667: SEARCHABLE (rules 9 to 13) | BASE | c=C.P.X\|Q1\|ALL | S04=4; S05=4; S06=6; S07=0; S08=12; S09=3; S10=12; S11=18; S12=0; S13=0.666667; S14=SEARCHABLE; S15=0; stamps S08:known_at=86400,win=d3:d0:4 |
| E2 | n 11: BELOW_FLOOR_N (rule 13) | BASE; words:d0:c:C.P.X=1,1,1,3,3,3 | c=C.P.X\|Q1\|ALL | S08=11; S14=BELOW_FLOOR_N |
| E3 | n 12 on 2 days: BELOW_FLOOR_DAYS (rule 13) | BASE; words:d2:a:C.P.X=1,1,1,1,1,1; words:d1:b:C.P.X=1,1,1,1,1,1; words:d0:c:C.P.X=3,3,3,3,3,3 | c=C.P.X\|Q1\|ALL | S08=12; S09=2; S10=12; S14=BELOW_FLOOR_DAYS |
| E4 | episodes exactly at the floor 6: SEARCHABLE (rules 8, 11, 13) | day:d3; axis:C.P.X; fires:d2:a:AAA:0,600,10800,11400,21600,32400,43200,54000; words:d2:a:C.P.X=1,1,1,1,3,3,3,3; fires:d1:b:AAA:0,600,10800,11400,21600,32400,43200,54000; words:d1:b:C.P.X=1,1,1,1,3,3,3,3; fires:d0:c:AAA:0,600,10800,11400,21600,32400,43200,54000; words:d0:c:C.P.X=1,1,1,1,3,3,3,3 | c=C.P.X\|Q1\|ALL | S08=12; S09=3; S10=6; S11=24; S13=0.5; S14=SEARCHABLE |
| E5 | episodes one under the floor: BELOW_FLOOR_EPISODES (rules 8, 11, 13) | day:d3; axis:C.P.X; fires:d2:a:AAA:0,600,10800,11400,21600,32400,43200,54000; words:d2:a:C.P.X=1,1,1,1,3,3,3,3; fires:d1:b:AAA:0,600,10800,11400,21600,32400,43200,54000; words:d1:b:C.P.X=1,1,1,1,3,3,3,3; fires:d0:c:AAA:0,600,1200,1800,21600,32400,43200,54000; words:d0:c:C.P.X=1,1,1,1,3,3,3,3 | c=C.P.X\|Q1\|ALL | S08=12; S10=5; S14=BELOW_FLOOR_EPISODES |
| E6 | share exactly 0.85 is not above it: SEARCHABLE (rules 12, 13) | day:d3; axis:C.P.X; fires:d2:a:AAA:0,10800,21600,32400,43200,54000,64800; words:d2:a:C.P.X=1,1,1,1,1,1,1; fires:d1:b:AAA:0,10800,21600,32400,43200,54000,64800; words:d1:b:C.P.X=1,1,1,1,1,1,1; fires:d0:c:AAA:0,10800,21600,32400,43200,54000; words:d0:c:C.P.X=1,1,1,3,3,3 | c=C.P.X\|Q1\|ALL | S08=17; S11=20; S13=0.85; S14=SEARCHABLE |
| E7 | share just above 0.85: NO_CONTRAST (rule 13) | day:d3; axis:C.P.X; fires:d2:a:AAA:0,10800,21600,32400,43200,54000,64800; words:d2:a:C.P.X=1,1,1,1,1,1,1; fires:d1:b:AAA:0,10800,21600,32400,43200,54000,64800; words:d1:b:C.P.X=1,1,1,1,1,1,1; fires:d0:c:AAA:0,10800,21600,32400,43200,54000; words:d0:c:C.P.X=1,1,1,1,3,3 | c=C.P.X\|Q1\|ALL | S08=18; S13=0.9; S14=NO_CONTRAST |
| E8 | the floors come before the contrast (rule 13) | day:d3; axis:C.P.X; fires:d2:a:AAA:0,10800,21600,32400; words:d2:a:C.P.X=1,1,1,1; fires:d1:b:AAA:0,10800,21600,32400; words:d1:b:C.P.X=1,1,1,1; fires:d0:c:AAA:0,10800,21600,32400; words:d0:c:C.P.X=1,1,1,3 | c=C.P.X\|Q1\|ALL | S08=11; S13=0.916667; S14=BELOW_FLOOR_N |
| E9a | the floor's rounding: 70 episodes give 10, half to even (rule 11) | axis:C.P.X; fires:d6:a:AAA:0,600,9000,9600,18000,27000,36000,45000,54000,63000,72000,81000; words:d6:a:C.P.X=1,1,1,1,3,3,3,3,3,3,3,3; fires:d5:b:AAA:0,600,9000,9600,18000,27000,36000,45000,54000,63000,72000,81000; words:d5:b:C.P.X=1,1,1,1,3,3,3,3,3,3,3,3; fires:d4:c:AAA:0,600,9000,9600,18000,27000,36000,45000,54000,63000,72000,81000; words:d4:c:C.P.X=1,1,1,1,3,3,3,3,3,3,3,3; fires:d3:e:AAA:0,600,9000,9600,18000,27000,36000,45000,54000,63000,72000,81000; words:d3:e:C.P.X=1,1,1,1,3,3,3,3,3,3,3,3; fires:d2:g:AAA:0,600,9000,9600,18000,27000,36000,45000,54000,63000,72000,81000; words:d2:g:C.P.X=1,1,1,1,3,3,3,3,3,3,3,3; fires:d1:h:AAA:0,9000,18000,27000,36000,45000,54000,63000,72000,81000; words:d1:h:C.P.X=3,3,3,3,3,3,3,3,3,3; fires:d0:k:AAA:0,9000,18000,27000,36000,45000,54000,63000,72000,81000; words:d0:k:C.P.X=3,3,3,3,3,3,3,3,3,3 | e=episode_floor | S18=10 |
| E9b | a cell with exactly 10 episodes at that floor: SEARCHABLE (rules 11, 13) | axis:C.P.X; fires:d6:a:AAA:0,600,9000,9600,18000,27000,36000,45000,54000,63000,72000,81000; words:d6:a:C.P.X=1,1,1,1,3,3,3,3,3,3,3,3; fires:d5:b:AAA:0,600,9000,9600,18000,27000,36000,45000,54000,63000,72000,81000; words:d5:b:C.P.X=1,1,1,1,3,3,3,3,3,3,3,3; fires:d4:c:AAA:0,600,9000,9600,18000,27000,36000,45000,54000,63000,72000,81000; words:d4:c:C.P.X=1,1,1,1,3,3,3,3,3,3,3,3; fires:d3:e:AAA:0,600,9000,9600,18000,27000,36000,45000,54000,63000,72000,81000; words:d3:e:C.P.X=1,1,1,1,3,3,3,3,3,3,3,3; fires:d2:g:AAA:0,600,9000,9600,18000,27000,36000,45000,54000,63000,72000,81000; words:d2:g:C.P.X=1,1,1,1,3,3,3,3,3,3,3,3; fires:d1:h:AAA:0,9000,18000,27000,36000,45000,54000,63000,72000,81000; words:d1:h:C.P.X=3,3,3,3,3,3,3,3,3,3; fires:d0:k:AAA:0,9000,18000,27000,36000,45000,54000,63000,72000,81000; words:d0:k:C.P.X=3,3,3,3,3,3,3,3,3,3 | c=C.P.X\|Q1\|ALL | S08=20; S09=5; S10=10; S11=80; S13=0.25; S14=SEARCHABLE |
| E10 | two fires exactly 120 minutes apart: one episode (rule 8) | day:d0; axis:C.P.X; fires:d0:a:AAA:36000,43200; words:d0:a:C.P.X=1,1 | f=a2 | S01=1 |
| E11 | 120 minutes and one microsecond: two episodes (rule 8) | day:d0; axis:C.P.X; fires:d0:a:AAA:36000,43200.000001; words:d0:a:C.P.X=1,1 | f=a2 | S01=2 |
| E12 | a chain of lives is one episode (rule 8) | day:d0; axis:C.P.X; fires:d0:a:AAA:0,7140,14280; words:d0:a:C.P.X=1,1,1 | f=a3 | S01=1 |
| E13a | a Q2 fire is in GE_Q2 (rule 6) | day:d0; axis:C.P.X; fires:d0:a:AAA:0; words:d0:a:C.P.X=2 | c=C.P.X\|GE_Q2\|ALL | S04=1 |
| E13b | a Q2 fire is not in GE_Q3 (rule 6) | day:d0; axis:C.P.X; fires:d0:a:AAA:0; words:d0:a:C.P.X=2 | c=C.P.X\|GE_Q3\|ALL | S04=0 |
| E13c | a Q2 fire is in LE_Q2 (rule 6) | day:d0; axis:C.P.X; fires:d0:a:AAA:0; words:d0:a:C.P.X=2 | c=C.P.X\|LE_Q2\|ALL | S04=1 |
| E13d | a Q2 fire is in POS (rule 6) | day:d0; axis:C.P.X; fires:d0:a:AAA:0; words:d0:a:C.P.X=2 | c=C.P.X\|POS\|ALL | S04=1 |
| E13e | a Q2 fire is not in NEG (rule 6) | day:d0; axis:C.P.X; fires:d0:a:AAA:0; words:d0:a:C.P.X=2 | c=C.P.X\|NEG\|ALL | S04=0 |
| E14 | a word axis is never counted (rule 4) | BASE; axis:C.P.W:word; words:d2:a:C.P.W=@UP,@UP,@UP,@UP,@UP,@UP; words:d1:b:C.P.W=@UP,@UP,@UP,@UP,@UP,@UP; words:d0:c:C.P.W=@UP,@UP,@UP,@UP,@UP,@UP | c=C.P.W\|Q1\|ALL | S04=REFUSED |
| E15 | the kinds, beside (rule 7) | BASE; fires:d0:w:AAA/w30:3600; words:d0:w:C.P.X=1 | c=C.P.X\|Q1\|ALL | S04=5; beside S04:V-CUSUM=4; S04:V-W30=1; S04:V-W40=0 |
| E16 | no side on any era day: NO_SOURCE (rules 7, 13) | BASE | c=C.P.X\|Q1\|LONG | S04=EMPTY:NO_SOURCE; S08=EMPTY:NO_SOURCE; S14=EMPTY:NO_SOURCE |
| E17a | a side on one day: LONG counts its fires (rule 7) | BASE; side:d0:c1:LONG; side:d0:c2:SHORT; side:d0:c3:LONG; side:d0:c4:LONG; side:d0:c5:SHORT; side:d0:c6:SHORT | c=C.P.X\|Q1\|LONG | S04=3; S08=3; S09=1; S14=BELOW_FLOOR_N |
| E17b | the same day: SHORT (rule 7) | BASE; side:d0:c1:LONG; side:d0:c2:SHORT; side:d0:c3:LONG; side:d0:c4:LONG; side:d0:c5:SHORT; side:d0:c6:SHORT | c=C.P.X\|Q1\|SHORT | S04=1; S08=1 |
| E17c | a fire with no side on a day with sides is in ALL only (rule 7) | BASE; side:d0:c1:LONG; side:d0:c2:SHORT; side:d0:c3:LONG; side:d0:c5:SHORT; side:d0:c6:SHORT | c=C.P.X\|Q1\|LONG | S04=2 |
| E17d | its own side is empty (rule 7) | BASE; side:d0:c1:LONG; side:d0:c2:SHORT; side:d0:c3:LONG; side:d0:c5:SHORT; side:d0:c6:SHORT | f=c4 | S03=EMPTY:NO_SOURCE |
| E18 | an axis absent on D keeps its rows, 0 that day (rule 10) | BASE; axis:C.P.Z; absent:d0:C.P.Z; words:d2:a:C.P.Z=1,1,1,1,1,1; words:d1:b:C.P.Z=1,1,1,1,1,1 | c=C.P.Z\|Q1\|ALL | S04=0; S06=0; S08=12; S09=2; S14=BELOW_FLOOR_DAYS |
| E19 | n_days counts days with a fire in the cell, not days of the pool (rule 10) | BASE; words:d0:c:C.P.X=3,3,3,3,3,3 | c=C.P.X\|Q1\|ALL | S08=8; S09=2; S11=18 |
| E20 | the status change of the base: one L2_STATUS row with the old status (rule 14) | BASE | c=C.P.X\|Q1\|ALL | S16=SEARCHABLE; flags S16=FROM_BELOW_FLOOR_N |
| E21 | a change from BELOW_FLOOR_DAYS to NO_CONTRAST (rule 14) | BASE | c=C.P.X\|LE_Q3\|ALL | S16=NO_CONTRAST; flags S16=FROM_BELOW_FLOOR_DAYS |
| E22 | the relative floor moves a cell down as the era grows: 42 episodes (floor 6) to 44 (floor 7) (rules 11, 14) | day:d6; axis:C.P.X; fires:d5:a:AAA:0,600,10800,11400,21600,32400,43200,54000; words:d5:a:C.P.X=1,1,1,1,3,3,3,3; fires:d4:b:AAA:0,600,10800,11400,21600,32400,43200,54000; words:d4:b:C.P.X=1,1,1,1,3,3,3,3; fires:d3:c:AAA:0,600,10800,11400,21600,32400,43200,54000; words:d3:c:C.P.X=1,1,1,1,3,3,3,3; fires:d2:e:AAA:0,7800,15600,23400,31200,39000,46800,54600,62400,70200,78000,85800; words:d2:e:C.P.X=3,3,3,3,3,3,3,3,3,3,3,3; fires:d1:g:AAA:0,7800,15600,23400,31200,39000,46800,54600,62400,70200,78000,85800; words:d1:g:C.P.X=3,3,3,3,3,3,3,3,3,3,3,3; fires:d0:h:AAA:0,43200; words:d0:h:C.P.X=3,3 | c=C.P.X\|Q1\|ALL | S10=6; S14=BELOW_FLOOR_EPISODES; S16=BELOW_FLOOR_EPISODES; flags S16=FROM_SEARCHABLE |
| E23 | the era's first day writes no L2_STATUS row (rule 14) | day:d0; axis:C.P.X; fires:d0:a:AAA:0,10800,21600; words:d0:a:C.P.X=1,1,1 | c=C.P.X\|Q1\|ALL | S16=REFUSED |
| E24a | clears_day8 at exactly 8 days (rule 13) | axis:C.P.X; fires:d7:a:AAA:0; words:d7:a:C.P.X=1; fires:d6:b:AAA:0; words:d6:b:C.P.X=1; fires:d5:c:AAA:0; words:d5:c:C.P.X=1; fires:d4:e:AAA:0; words:d4:e:C.P.X=1; fires:d3:g:AAA:0; words:d3:g:C.P.X=1; fires:d2:h:AAA:0; words:d2:h:C.P.X=1; fires:d1:k:AAA:0; words:d1:k:C.P.X=1; fires:d0:m:AAA:0; words:d0:m:C.P.X=1 | c=C.P.X\|Q1\|ALL | S09=8; S15=1 |
| E24b | 7 days: 0 (rule 13) | axis:C.P.X; fires:d6:b:AAA:0; words:d6:b:C.P.X=1; fires:d5:c:AAA:0; words:d5:c:C.P.X=1; fires:d4:e:AAA:0; words:d4:e:C.P.X=1; fires:d3:g:AAA:0; words:d3:g:C.P.X=1; fires:d2:h:AAA:0; words:d2:h:C.P.X=1; fires:d1:k:AAA:0; words:d1:k:C.P.X=1; fires:d0:m:AAA:0; words:d0:m:C.P.X=1 | c=C.P.X\|Q1\|ALL | S09=7; S15=0 |
| E25a | the minus side: -2 is in M2 (the ruled fifths, the default) (rule 6 (O6 A2)) | day:d0; axis:C.P.X; fires:d0:a:AAA:0,10800; words:d0:a:C.P.X=-2,0; words:d0:a:C.P.X=2,1:Q5 | c=C.P.X\|M2\|ALL | S04=1; beside S04:V-Q5=0 |
| E25b | 0 (none) is its own cell Z (rule 6 (O6 A2)) | day:d0; axis:C.P.X; fires:d0:a:AAA:0,10800; words:d0:a:C.P.X=-2,0; words:d0:a:C.P.X=2,1:Q5 | c=C.P.X\|Z\|ALL | S04=1; beside S04:V-Q5=0 |
| E25c | POS holds every positive grade, none here; under Q5 both (rule 6 (O6 A2)) | day:d0; axis:C.P.X; fires:d0:a:AAA:0,10800; words:d0:a:C.P.X=-2,0; words:d0:a:C.P.X=2,1:Q5 | c=C.P.X\|POS\|ALL | S04=0; beside S04:V-Q5=2 |
| E25d | NEG holds every minus grade (rule 6 (O6 A2)) | day:d0; axis:C.P.X; fires:d0:a:AAA:0,10800; words:d0:a:C.P.X=-2,0; words:d0:a:C.P.X=2,1:Q5 | c=C.P.X\|NEG\|ALL | S04=1; beside S04:V-Q5=0 |
| E25e | Q2 holds +2 only, never -2 (rule 6 (O6 A2)) | day:d0; axis:C.P.X; fires:d0:a:AAA:0,10800; words:d0:a:C.P.X=-2,0; words:d0:a:C.P.X=2,1:Q5 | c=C.P.X\|Q2\|ALL | S04=0; beside S04:V-Q5=1 |
| E25f | M_GE_Q2 holds -2 to -5 by size (rule 6 (O6 A2)) | day:d0; axis:C.P.X; fires:d0:a:AAA:0,10800; words:d0:a:C.P.X=-2,0 | c=C.P.X\|M_GE_Q2\|ALL | S04=1 |
| E26 | two fires at one microsecond: both counted, one episode (rules 8, 9) | day:d0; axis:C.P.X; fires:d0:a:AAA:3600; fires:d0:b:BBB:3600; words:d0:a:C.P.X=1; words:d0:b:C.P.X=1 | c=C.P.X\|Q1\|ALL | S04=2; S05=1 |
| E27a | pairs: two axes alike, four pairs tested (rule 15) | BASE; axis:C.P.Y; words:d2:a:C.P.Y=1,1,1,1,3,3; words:d1:b:C.P.Y=1,1,1,1,3,3; words:d0:c:C.P.Y=1,1,1,1,3,3 | p=ALL\|tested | S17=4 |
| E27b | and all four written (rule 15) | BASE; axis:C.P.Y; words:d2:a:C.P.Y=1,1,1,1,3,3; words:d1:b:C.P.Y=1,1,1,1,3,3; words:d0:c:C.P.Y=1,1,1,1,3,3 | p=ALL\|written | S17=4 |
| E28 | a pair one fire short: below_n (rule 15) | BASE; axis:C.P.Y; words:d2:a:C.P.Y=1,1,1,1,3,3; words:d1:b:C.P.Y=1,1,1,1,3,3; words:d0:c:C.P.Y=1,1,1,3,1,3 | p=ALL\|below_n | S17=4 |
| E29 | a pair of 12 fires on 2 days: below_days (rule 15) | day:d3; axis:C.P.X; axis:C.P.Y; fires:d2:a:AAA:0,10800,21600,32400,43200,54000,64800,75600; fires:d1:b:AAA:0,10800,21600,32400,43200,54000,64800,75600; fires:d0:c:AAA:0,10800,21600,32400,43200,54000,64800,75600; words:d2:a:C.P.X=1,1,1,1,1,1,3,3; words:d1:b:C.P.X=1,1,1,1,1,1,3,3; words:d0:c:C.P.X=1,1,1,1,1,1,3,3; words:d2:a:C.P.Y=1,1,1,1,1,1,3,3; words:d1:b:C.P.Y=1,1,1,1,1,1,3,3; words:d0:c:C.P.Y=3,3,3,3,3,3,1,3 | p=ALL\|below_days | S17=4 |
| E30 | pairs never on one axis (rule 15) | BASE | p=ALL\|tested | S17=0 |
| E31 | no side: the pairs of LONG are empty (rule 15) | BASE | p=LONG\|tested | S17=EMPTY:NO_SOURCE |
| E32 | a hole in the era is not counted (rule 2) | day:d3; axis:C.P.X; fires:d1:b:AAA:0,10800,21600,32400,43200,54000; fires:d0:c:AAA:0,10800,21600,32400,43200,54000; words:d1:b:C.P.X=1,1,1,1,3,3; words:d0:c:C.P.X=1,1,1,1,3,3 | e=days | S18=3; stamps S18:win=d3:d0:3 |
| E33 | a SEAL that does not match its file: refused (rule 1) | BASE; badseal:d0 | e=days | S18=REFUSED |
| E34 | the era's episodes of the base (rule 11) | BASE | e=episodes | S18=18 |
| E35 | the era's fires of the base (rule 11) | BASE | e=fires | S18=18 |
| E36 | a change from BELOW_FLOOR_EPISODES to SEARCHABLE (rule 14) | day:d4; axis:C.P.X; fires:d3:a:AAA:0,600,10800,11400,21600,32400,43200,54000; words:d3:a:C.P.X=1,1,1,1,3,3,3,3; fires:d2:b:AAA:0,600,10800,11400,21600,32400,43200,54000; words:d2:b:C.P.X=1,1,1,1,3,3,3,3; fires:d1:c:AAA:0,600,1200,1800,21600,32400,43200,54000; words:d1:c:C.P.X=1,1,1,1,3,3,3,3; fires:d0:e:AAA:0; words:d0:e:C.P.X=1 | c=C.P.X\|Q1\|ALL | S10=6; S14=SEARCHABLE; S16=SEARCHABLE; flags S16=FROM_BELOW_FLOOR_EPISODES |
| E37 | a change from NO_CONTRAST to SEARCHABLE as the pool grows (rule 14) | day:d4; axis:C.P.X; fires:d3:a:AAA:0,10800,21600,32400,43200,54000,64800; words:d3:a:C.P.X=1,1,1,1,1,1,1; fires:d2:b:AAA:0,10800,21600,32400,43200,54000,64800; words:d2:b:C.P.X=1,1,1,1,1,1,1; fires:d1:c:AAA:0,10800,21600,32400,43200,54000; words:d1:c:C.P.X=1,1,1,1,3,3; fires:d0:e:AAA:0,10800; words:d0:e:C.P.X=3,3 | c=C.P.X\|Q1\|ALL | S13=0.818182; S14=SEARCHABLE; S16=SEARCHABLE; flags S16=FROM_NO_CONTRAST |
| E38 | each word setting beside gives its own cells (rules 5, 9) | BASE; words:d0:c:C.P.X=3,3,3,3,3,3:K7; words:d0:c:C.P.X=1,3,3,3,3,3:K14; words:d0:c:C.P.X=1,1,3,3,3,3:K30; words:d0:c:C.P.X=1,1,1,3,3,3:K60; words:d0:c:C.P.X=1,1,1,1,1,3:K90; words:d0:c:C.P.X=1,1,1,1,1,1:K200; words:d0:c:C.P.X=2,2,2,2,2,2:KIND; words:d0:c:C.P.X=5,5,5,5,5,5:MINUTE; words:d0:c:C.P.X=-1,-1,-1,-1,-1,-1:NZ5; words:d0:c:C.P.X=1,1,1,1,1,1:Q5 | c=C.P.X\|Q1\|ALL | S04=4; beside S04:V-K7=0; S04:V-K14=1; S04:V-K30=2; S04:V-K60=3; S04:V-K90=5; S04:V-K200=6; S04:V-KIND=0; S04:V-MINUTE=0; S04:V-NZ5=0; S04:V-Q5=6 |
| E39 | pairs only on the MAIN axes: a BTC axis is never paired (rule 15) | BASE; axis:B.P.Y; words:d2:a:B.P.Y=1,1,1,1,3,3; words:d1:b:B.P.Y=1,1,1,1,3,3; words:d0:c:B.P.Y=1,1,1,1,3,3 | p=ALL\|tested | S17=0 |
| E40 | a variant axis (_off) is never paired (rule 15) | BASE; axis:C.P.Y.v_off; words:d2:a:C.P.Y.v_off=1,1,1,1,3,3; words:d1:b:C.P.Y.v_off=1,1,1,1,3,3; words:d0:c:C.P.Y.v_off=1,1,1,1,3,3 | p=ALL\|tested | S17=0 |
| E41 | a MARKET axis pairs with a coin axis (rule 15) | BASE; axis:M.P.Y; words:d2:a:M.P.Y=1,1,1,1,3,3; words:d1:b:M.P.Y=1,1,1,1,3,3; words:d0:c:M.P.Y=1,1,1,1,3,3 | p=ALL\|written | S17=4 |
| E42 | a cell with no pool: the share is empty NO_POOL (rule 12) | BASE; axis:C.P.Z | c=C.P.Z\|Q1\|ALL | S08=0; S11=0; S13=EMPTY:NO_POOL; S14=BELOW_FLOOR_N |
| E43 | an axis counted for the first time on D writes no L2_STATUS row (rule 14) | BASE; axis:C.P.N; absent:d3:C.P.N; absent:d2:C.P.N; absent:d1:C.P.N; words:d0:c:C.P.N=1,1,1,1,1,1 | c=C.P.N\|Q1\|ALL | S08=6; S14=BELOW_FLOOR_N; S16=REFUSED |


EDITION 2 adds 5 cases with hand answers (registers/EDGES_L2_V2.tsv; T2 by code/oracle_L2_v2.py, plant items nolist: and variant:):
- E44a a register variant (A1 S12.coverage, variant_of S12) is never paired (rule 15: the register column, input row J14)
- E44b a register main name (A1 S12) pairs with a coin axis (rule 15: the register column, input row J14)
- E45a an axis of L1's no list is never counted: no pair (rule 4: L1 rule 19, input row J12)
- E45b an axis of L1's no list has no cell (rule 4: L1 rule 19, input row J12)
- E46 a W30 fire's kind word (input rows J06 to J08 by L1's kind code) (part 2, L2_FIRE kind)

## 5. Test cases (edition 2; the test bed work_LYD/l2v2/tb, whose files are the ones installed, same sha16)

- **T2**: code/oracle_L2_v2.py (= oracle_L2_v1 b0d3c24a3a145c8e with rules 4 and 15 of edition 2 in its own words; never importing the producer): every answer of the 81 cases of EDGES_L2_V2 equals it.
- **T1**: code/prove_L2_v2.py plants each case as L1 edition 3 day folders (READ.json, EDGE.json, nol.npy, K10_kind.npy, WORD.json and the 12 word settings' codes, SEAL, pointer) and runs prod_L2_v2.day(d0, settings): T1 L2: 81 cases, 183 targets: PASS (13.5 s, root plants_L2v2_r3).
- **Breaks**: 25 (edition 1's 17 that keep their lines, rewritten where a line moved; 8 on the input rows: the no list counted, the side codes, the populations, the kind words, the main scopes, the register column, the suffix row, the default word setting): job 8798 caught 24 of 25 (the kind word: case E46 added); job 8801 on the files installed.
- **The input proof (l2x)**: see part I.
- **T4, the pool** (code/prod_L2_pool_v2.py): 11 planted L1 edition 3 days, every check PASS or NOTE, the inputs stamped in every part.
- **T3, T5, T6 on real days**: 20 and 21 Jul in the test home on L1 edition 3's test days (FOR LYD 08:38:44Z (3)), after the r7 install; into the review page.

INSTALL PASS L2 prod_L2_v3.py f82586f0667ed76b DEFAULT UNCHANGED PASS IDENTITIES PASS RECOMPUTE APART PASS jobs 9798,9801
