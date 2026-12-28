# LEVELS: the card (edition 2)

Producer SHARED-LEVELS of registers/PRODUCER_REGISTRY_V4.tsv, P = LEVELS: "each number's scale per coin and for the market, from the 14 days before". One function over any producer's setting: its input is a setting. Tested on A1 (its 13 settings, SETTINGS_A1_V2.tsv). Status: defined, built and tested (the JUDGE, 4 Oct 2026, PAPER F258). Edition 2 = edition 1 (e16468e83503072d) with the scale measured (T6, part 1), one point put to the owner (min_count for the coins) and the test results (part 5); rules and cases unchanged. Sources: registers/BRIEF_LEVELS_V1.md; CARD_A1_V3.md lines 17 to 31; testbed/e1_market_weather/E1_MEASURES_V2.tsv (rows long_liq_60s, short_liq_60s); testbed/e1_market_weather/registers/FIFTH_TEST_V1.md (old tests F1 to F5, carried over as cases). Old cuts and old code are never a source.

## 1. Purpose and meaning

**What it is.** For one setting of a producer, for each coin and for the market: its scale on day D, measured from its own values at the base points of the 14 UTC days before D (D-14 to D-1): three cuts, the quartiles of the non-zero values, and the count of values used. And the fifth of a value at a moment of D: 1 when the value is 0, else 2 to 5 for the quarter of the non-zero values it falls in. Fifth 4 starts above the middle cut.

**What it is used for.** It gives every reader the same fifths: the strategies, the words and part 1 of every card (the scale, T6). It answers one question: is this value usual or heavy for this coin, against the coin's own 14 days.

**How to read it.**
- Fifth 1 = the value is 0 (for A1: the coin was seen and nobody of that side was forced out). Fifth 2 = up to cut 1; 3 = up to cut 2, the middle; 4 = up to cut 3; 5 = above cut 3, the top quarter of the non-zero values of the 14 days. A value exactly at a cut is in the lower fifth.
- Empty = no fifth: the value is empty (its reason, passed on from the input), or the coin has no scale (FEW_VALUES: fewer than 2,016 non-zero values in its 14 days; NOT_FILLED: the 14 days are not all in the record). A 0 is fifth 1 even without a scale. Never read empty as fifth 1.
- The scale is per coin: the same dollars can be fifth 5 for one coin and fifth 2 for another. The market has its own scale, from its own values.
- The scale is fixed for the whole of D (the 14 days end at D 00:00); D's own values enter only the scales of the days after it.
- A negative value (a producer whose values can be negative) is placed by its size; its fifth carries the sign (-2 to -5).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)











**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five.

**The settings** (registers/SETTINGS_LEVELS_V1.tsv). Every setting: days 14, none_value 0, signed no. min_count 2016 for S12 and S13 is E1's ruling; for the others it is this card's default (the same count, owner 4 Oct: the definition is the same for every coin).

| Setting | Input | Scope | Base | min_count | Ruling | Old names |
|---|---|---|---|---|---|---|
| A1.S01 | A1 S01 long 5 s, fire second | coin | every second | 2016 | card default, O11 | |
| A1.S02 | A1 S02 short 5 s, fire second | coin | every second | 2016 | card default, O11 | |
| A1.S03 | A1 S03 long 30 s, fire second | coin | every second | 2016 | card default, O11 | |
| A1.S04 | A1 S04 short 30 s, fire second | coin | every second | 2016 | card default, O11 | |
| A1.S05 | A1 S05 long 60 s, fire second | coin | minute end | 2016 | card default | |
| A1.S06 | A1 S06 short 60 s, fire second | coin | minute end | 2016 | card default | |
| A1.S07 | A1 S07 largest 30 s sum of 600 s | coin | every second | 2016 | card default, O11 (its window is 30 s) | |
| A1.S08 | A1 S08 long 60 s, minute end | coin | minute end | 2016 | card default | |
| A1.S09 | A1 S09 short 60 s, minute end | coin | minute end | 2016 | card default | |
| A1.S10 | A1 S10 long 60 s, USDC only | coin | minute end | 2016 | card default | |
| A1.S11 | A1 S11 short 60 s, USDC only | coin | minute end | 2016 | card default | |
| A1.S12 | A1 S12 market long 60 s | market | minute end | 2016 | E1_MEASURES long_liq_60s | fifth of long_liq_60s |
| A1.S13 | A1 S13 market short 60 s | market | minute end | 2016 | E1_MEASURES short_liq_60s | fifth of short_liq_60s |

**The scale and the limits** (T6, measured 4 Oct 2026 from A1's rows; D = 17 Sep 2026, the scale from 3 to 16 Sep).

| Setting | Who | Cut 1 | Cut 2 (fifth 4 starts above) | Cut 3 | n | n_zero | n_empty |
|---|---|---|---|---|---|---|---|
| A1.S12 | market | 304.5 | 2,044 | 12,753 | 11,079 | 9,081 | 0 |
| A1.S08 | BTC | 554.75 | 3,963.5 | 30,503.5 | 2,448 | 17,712 | 0 |
| A1.S08 | ETH | 459 | 3,685 | 25,099 | 2,535 | 17,625 | 0 |
| A1.S08 | ZEC | 186 | 1,205 | 6,514 | 2,949 | 17,211 | 0 |
| A1.S08 | the 45 other coins | FEW_VALUES | | | 38 (AERO) to 1,717 (XRP) | | 0 to 63 |

- The market's fifth 4 starts above 2,044 dollars for 17 Sep: the middle of 11,079 non-zero minutes of 3 to 16 Sep. 17 Sep's own middle (CARD_A1 line 31: 1,618) is 1,618.5 in A1's rows: 740 non-zero minutes, the two middle ones 1,618 and 1,619. 17 Sep was quieter than the fortnight before it.
- Only 3 of 48 coins reach 2,016 non-zero minutes of S08 in 14 days. Coins that joined the roster late have fewer points: AERO and ATOM 3 days, VVV 7, CAKE 10.
- At every second the count is reached far more easily: on 16 Sep BTC's S01 had 2,110 non-zero seconds, ATOM's 202. The every-second settings (S01 to S04, S07) were not measured on real days: 1.1 s per coin-day for a 5 s or 30 s sum, 3.5 s for S07 (BTC), so about 28 minutes with 3 workers for the first 14 days, then about 2 minutes a day.

**Put to the owner** (the JUDGE, 4 Oct 2026). min_count 2,016 is E1's ruling for the market's minute measures (S12, S13). As this card's default for the coins (the same count, owner 4 Oct: the definition is the same for every coin), it leaves 45 of 48 coins without a scale on S08 for 17 Sep. The ruling stays as it is. Beside it, switched off: '.few_off', the cuts from whatever non-zero values a coin has. Changing the count is the owner's call.

## 2. Inputs and outputs

**Inputs**, for a day D and one setting:

| Input | From | Days read |
|---|---|---|
| the setting's values at the minute ends | the input producer's day(): A1 prod_A1_v1.day(d) | D-14 to D-1 (the scale), D (the fifths of D's minute ends) |
| the setting's values at every second (a window under 60 s, O11) | the function the input's day() and at() use: A1's Coin.ev at each second, through A1's own row maker | D-14 to D-1 |
| the value at a moment e | the input's at(e): prod_A1_v1.at(e, coin) | the day of e |
| the record's first day | 29 Sep 2025: the raw files start on it (brief) | |
| the rulings | SETTINGS_LEVELS_V1.tsv (E1_MEASURES_V2 for S12 and S13) | |

A1's own inputs (the Tardis files, the roster) are read only by A1, through its reader. Each input day is read once and kept under $HOME/judge_scratch/levels_cache (a real day); a planted case keeps nothing.

**Outputs**, per setting, for each coin of D's roster (coin scope) or the market (market scope):
- the cuts of D: '<setting>.q1', '.q2', '.q3', exact, or empty with the reason; the counts '.n' (the non-zero values used), '.n_zero', '.n_empty'; one row each, as_of D 00:00;
- the fifth '<setting>' at each of the 1,440 minute ends of D (00:00 to 23:59), and at a moment the caller names (at(e, coin)), or empty with its reason;
- beside, switched off: '<setting>.few_off' (the fifth with the cuts of whatever non-zero values there are, min_count 1: OPEN C), and at a fire '<setting>.fire_second_off' (a minute-end setting: the fifth of the window ending at the fire, from A1's own variant).
- A row is (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags), as A1.

| Stamp | Content |
|---|---|
| producer | LEVELS, A1, its reader and stamper, both settings files, each with sha16 |
| source | every file A1 read for D-14 to D, each with sha16 |
| as_of | e for a fifth; D 00:00 for the cuts and counts |
| known_at | a fifth: the later of its value's known_at and the cuts' known_at; the cuts: the latest known_at of the values present, else D 00:00 |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s (A1's: a fifth is as fresh as its value) |
| stale | a fifth: its value's stale; the cuts and counts: false |
| empty_reason | none, or the reason |

- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, FEW_VALUES, NOT_FILLED
- The first six are A1's, passed on from the value; FEW_VALUES (fewer than min_count non-zero values) and NOT_FILLED (the 14 days not all in the record) are new: A1 has no name for them.
- Flags: USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT
- These are A1's, passed on from the value to its fifth; an empty fifth carries none (A1 rule 10). LEVELS adds no flag.

## 3. Where the information comes from, and how it is processed

**Source.** The input producer, never the old record: A1's day(), at() and the function both use (Coin.ev with its row maker coin_row), with A1's store, roster and checksums. The rulings of SETTINGS_LEVELS_V1.tsv: for A1.S12 and A1.S13 the columns of E1_MEASURES_V2.tsv (baseline minutes, none_value 0, min_count 2016, signed no; nan_means missing); for the other settings this card's defaults (rule 3 and the table of part 1).

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The days: the scale of D comes from the 14 UTC days before D, D-14 to D-1; the values of D are never in D's own scale (brief: "from the 14 days before").
2. Filled: when any of the 14 days is before the record's first day (29 Sep 2025), the cuts and counts of D are empty NOT_FILLED and nothing is read (old test F5: "a window not yet filled").
3. The base points: a setting whose window is 60 s or more is read at the minute ends of each day (1,440 points, 00:00 to 23:59, as the input's day() gives them); a setting whose window is under 60 s is read at every second (86,400 points, 00:00:00 to 23:59:59, the window ending at each second) (owner, O11). S07's window is 30 s: every second.
4. The values: at each base point, the input's row for the coin (coin scope) or its MARKET row (market scope): one market value per point, whatever the coin (old test F4). A point where the input gives no row for the coin (not on that day's roster) is no value.
5. Empty: an empty value, whatever its reason, is left out of the cuts and counted in n_empty, never taken as 0 (OPEN D: A; E1 nan_means missing).
6. Zero: a value equal to none_value (0) is counted in n_zero and is not in the cuts (CARD_A1 line 17: "0 is its own class").
7. The non-zero values are taken by their size |v| (OPEN B: A); n is their count, the count of values used.
8. Too few: when n is under min_count (2016), the cuts are empty FEW_VALUES (OPEN C: A; E1 min_count). Beside, switched off: the cuts with min_count 1 ('.few_off'), empty FEW_VALUES only when n is 0.
9. The cuts: with the n sizes sorted, x(0) to x(n-1), cut k (k = 1, 2, 3) is x(j) + f x (x(j+1) - x(j)), where h = (n - 1) x k / 4, j the whole part of h, f = h - j; exact, never rounded (OPEN F: A; old test F2, every digit). Cut 2 is the middle: fifth 4 starts above it (CARD_A1 line 17).
10. The fifth of a value v at a moment e of D, with D's cuts: empty with v's reason when v is empty; 1 when v is 0, with or without cuts (OPEN G: A); else, with s = |v|: 2 when s is at most cut 1, 3 when at most cut 2, 4 when at most cut 3, 5 above cut 3 (a value exactly at a cut falls in the lower fifth: old test F3, OPEN E: A); negative when v is negative (OPEN B: A); empty with the cuts' reason when the cuts are empty and v is not 0 (OPEN A: A for the numbers 1 to 5).
11. The value at a moment is the input's: at a minute end of D its day() row; at a fire its at(e): a minute-end setting gives the last full minute, with the window ending at e beside ('.fire_second_off'); a fire-second setting gives the window ending at e (A1 rule 12). The cuts are those of the UTC day of e.
12. Flags: a fifth carries its value's flags; an empty fifth carries none (A1 rule 10).
13. Stamps: as_of, known_at and stale as the table of part 2; the 8 stamps through A1's stamper, which refuses a value beside a reason and a known_at after as_of.
14. A changed input file stops the run and nothing is written (A1 rule 15). D's own day is read first.
15. The cuts of (setting, who, D) are made once; every fifth of D, by day() or at(), uses the same cuts and the same function.

**Open choices**, the recommended first, ruled by the JUDGE (4 Oct 2026, the owner's delegation of the JUDGE seat):
- OPEN A, the numbers of the classes: A. 0 is fifth 1, the quarters 2 to 5 (the readers' words: "fifth 4 or 5", "fifth 2 or less"); B. 0 is class 0, the quarters 1 to 4. Ruled A.
- OPEN B, signed numbers: A. the cuts from the sizes |v|, the fifth carries the sign (-5 to -2, 1, 2 to 5), one set of three cuts as the brief's output; B. each sign its own quarters (six cuts). Ruled A. A1's values are never negative; tested on planted values (E21).
- OPEN C, fewer than min_count non-zero values: A. empty FEW_VALUES, the cuts from what there is beside ('.few_off'); B. the cuts from what there is, flagged. Ruled A. min_count counts the non-zero values used (the brief: "the count of values used").
- OPEN D, empty points in the 14 days: A. left out, counted in n_empty; B. counted as 0. Ruled A. B changes n_zero only, never a cut, since the cuts are made from the non-zero values.
- OPEN E, a value exactly at a cut: A. the lower fifth (old test F3); B. the upper. Ruled A.
- OPEN F, the quartile: A. linear between the two nearest order values (rule 9); B. the lower order value x(j). Ruled A: one exact formula, the common one.
- OPEN G, a 0 when the cuts are empty: A. fifth 1 (the zero class needs no cut); B. empty with the cuts' reason. Ruled A.

## 4. Edge cases

Each case is a planted input and its exact answer: the fifth of the setting's value at the moment, with the cuts and counts beside where they are the point. Day D = 21 Aug 2026, m = 12:00 unless said; roster BTC unless said; times in seconds before or after m. The history H(n) is n long rows of BTC, one a minute from D-3 00:00:30, received at their stamps, of 100, 200, 300, 400 dollars in turn: its cuts are 175, 250 and 325 when n = 2,016 (h = 503.75, 1,007.5, 1,511.25). Every other point of the 14 days is a seen 0. The plant grammar is in code/oracle_LEVELS_v1.py.

**Shared by every producer built on another producer (the input cases N1 to N8 of the skill):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1 | input empty, NO_FILE (N1) | H(2016); BTC's USDT file of D missing | S08 and S12 empty NO_FILE, not stale; the cuts still 250 in the middle, n 2,016 |
| N2 | input empty, TRADES_HOLE (N1) | H(2016); BTC's trades stop 61 s before m | empty TRADES_HOLE, stale |
| N3 | input empty, THIN_FEED (N1) | H(2016); BTC thin | empty THIN_FEED, stale |
| N4 | input empty, BAD_INPUT (N1) | H(2016); a row with no price | empty BAD_INPUT, not stale |
| N5 | input empty, ALL_COINS_EMPTY (N1) | BTC and ETH; BTC's trades stop, ETH thin | S12 and S13 empty ALL_COINS_EMPTY, stale |
| N6 | input empty, NO_ROSTER (N1) | no roster file | every setting empty NO_ROSTER |
| N7 | the input 0 (N2) | H(2016); no row at m | fifth 1; cuts 175, 250, 325; n 2,016, n_zero 18,144, n_empty 0; known_at m |
| N8 | just under min_count (N3) | H(2015); 251 dollars at m | empty FEW_VALUES; n 2,015; beside (few_off, cuts 150, 200, 300): 4 |
| N9 | exactly at min_count (N3) | H(2016); 251 at m | 4; n 2,016; known_at -30 |
| N10 | the 14 days at 00:00 (N4) | m 00:00; H(2015); 1,000 at D-15 23:59:30 and 1,000 at D-1 23:59:30 | 5: n 2,016 (the first row is in D-14 00:00, the second in D 00:00, outside D's scale); known_at -30 |
| N11 | the read at a fire (N5) | H(2016); 251 at -30, 76 at +20 received +21; a fire at +30 | S08 and S12: 4 (the last full minute), beside the window ending at the fire: 2; S05 at the fire: 2 |
| N12 | too little history (N6) | the record starts at D-13; H(2016); 251 at m | empty NOT_FILLED; n empty NOT_FILLED |
| N13 | just enough history (N6) | the record starts at D-14; H(2016); 251 at m | 4 |
| N14 | a market input with a coin unseen (N7) | BTC and ETH; H(2016); ETH's trades stop; 251 BTC at m | S12: 4 from BTC alone, n 2,016; S08 for ETH empty TRADES_HOLE, stale |
| N15 | an input that arrives after e (N8) | H(2016); a 700-dollar row at D-1 00:00:30 received 61 s late; 251 at -20; 500 at -10 received +30 | 4: n stays 2,016 and the value stays 251 |

**LEVELS's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | H(2016); BTC's USDT file of D-1 changed after the list | every setting REFUSED, nothing written |
| E2 | at cut 1, just above | H(2016) long and short; long 175, short 176 at m | long 2, short 3 (S05, S06, S08, S09, S12, S13) |
| E3 | at the middle, just above | the same; long 250, short 251 | long 3, short 4: fifth 4 starts above the middle |
| E4 | at cut 3, just above | the same; long 325, short 326 | long 4, short 5 |
| E5 | cuts on order values | H(2017); 200 at m | 3; cuts 100, 200, 300 (h = 504, 1,008, 1,512) |
| E6 | a cut between two values, every digit | 2,016 rows of 10 and 11 dollars in turn; 11 at m | 4; cuts 10, 10.5, 11 |
| E7 | no non-zero value | no history row; 100 at m | empty FEW_VALUES; n 0, n_zero 20,160; beside: empty FEW_VALUES |
| E8 | empty points left out | H(2016); BTC's USDT file of D-10 missing; 251 at m | 4; n_empty 1,441 (D-10 and D-9 00:00), n_zero 16,703, cuts unchanged |
| E9 | D outside its own scale | H(2015); 720 rows of 100 on D before m | empty FEW_VALUES; n 2,015 |
| E10 | each coin its own scale | BTC and ETH; H(2016) and ETH's 2,016 rows of 1,000 to 4,000; 300 on each at m; the coin ETH | ETH S08: 2 (middle 2,500); S12: 2 (cuts 1,925, 2,750, 3,575 from 1,100 to 4,400) |
| E11 | every second, 5 s | 404 long and 404 short rows as H; long 251, short 175 at -2 | S01 4, S02 2; n 2,020 seconds, cuts 175, 250, 325, n_zero 1,207,580 |
| E12 | every second, 30 s | 68 long and 68 short rows as H; long 326, short 250 at -10 | S03 5, S04 3; n 2,040 |
| E13 | every second, S07 | 15 rows of 1,000 from D-5, 15 of 3,000 from D-4; 3,000 at -100 | 4; n 2,940, cuts 1,000, 2,000, 3,000 |
| E14 | a flag passes on | H(2016); the same 150-dollar row twice | 4, flagged DUPLICATE_ROW:BTC |
| E15 | flags on a 0; USDC only | USDC expected, its file of D missing; no trades file on D-1 | S08 and S12: 1, flagged NO_RATE_BASE:BTC and USDC_MISSING:BTC; S10 and S11 empty NO_FILE |
| E16 | a bad row's flag on the market | BTC and ETH; BTC a row of unknown side | S12: 1 (ETH), flagged BAD_INPUT:BTC; S08 empty BAD_INPUT |
| E17 | a fire exactly at a minute end | H(2016); 251 at -30; a fire at m | S08 and S05: 4; beside: 4 |
| E18 | one market fifth whatever the coin | BTC and ETH; H(2016); 251 BTC at -30; a fire at +30, asked for ETH | S12: 4, beside the window ending at the fire: 1; the same for BTC |
| E19 | a full day | a whole day | 1,440 fifths per coin and the market |
| E20 | a signed input (planted values) | values -100, 200, -300, 400 in turn, 2,016 of them; -251 at m | -4; cuts 175, 250, 325 from the sizes |
| E21 | signed, at a cut | the same; -175 at m | -2 |
| E22 | decimal values (planted values) | 0.25, 0.5, 0.75, 1 in turn, 2,016 of them; 0.625 at m | 3; cuts 0.4375, 0.625, 0.8125 |

## 5. Test cases (run 4 Oct 2026)

| Test | What runs | Passes when | Result |
|---|---|---|---|
| T1 Edge cases | each case planted as real Tardis files for D-17 to D (code/prove_LEVELS_v1.py with plant_A1_v1.py's writers), read through A1 and LEVELS: day() at m, at() at a fire; E20 to E22 through a planted input producer (A1 has no negative or decimal value) | every setting the case is about gives its exact fifth, flags, stamps and the cuts and counts it states; a changed file is REFUSED | PASS: 37 cases in 92.9 s (3 workers); the market rows at a fire the same for every coin (F4) |
| Breaks | one rule changed in memory (prove_LEVELS_v1.py --break) | every break fails | at_cut_upper: 11 failures; min_count_off: 13; days_13: 11; empty_as_zero: 3 |
| T2 Two readings | each case through the independent reading code/oracle_LEVELS_v1.py (written from this card; A1's values from oracle_A1_v1.py), checked by edges_check_v10.py --card | it equals the hand answer | SELFTEST: ALL EXPECTATIONS HOLD; EDGES LEVELS: 37 cases, 13 settings: PASS |
| T3 Real days | A1's S12 and S08 on 20260917, the scale from 3 to 16 Sep: every cut, count and fifth against a recompute written apart (code/prove_LEVELS_t3_v1.py: the cache files read directly, numpy percentile and searchsorted); fifth 4's start of S12 beside the 1,618 dollars of CARD_A1 line 31 | every value equal; every difference explained with its computation | EQUAL: 49 cut rows and 70,560 fifths; A1's day() of 16 Sep afresh equal to its cache file; fifth 4 starts above 2,044 (part 1) |
| T4 Stamps and empties | every row of the timed day() through stamp_rows | the 8 stamps filled; empty never fifth 1; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of | PASS: 836,940 stamps |
| T5 Same bytes | day() run twice | identical hash | e899c5cac2937604 twice |
| T6 Levels | from T3 | the scale of S12 and of each coin's S08 written into part 1 | written |

Timing: day(20260917) for the 8 minute-end settings, from the cache: 0.38 s, 836,940 rows. Filling the cache with A1's 15 days (A1's own day()): 9 to 38 s a day.

The card's 1,618 against A1's rows (prove_LEVELS_t3_v1.py --part card): A1's S12 of 17 Sep has 700 minutes at 0 (the card: 699) and 740 non-zero, the middle two 1,618 and 1,619. Six minutes of 17 Sep are 0 in A1 because their one long row came in 0.10 to 0.52 s after the minute's end (A1 rule 11): NEAR 07:44 (5 dollars), ZEC 14:36 (11,962), PENGU 16:13 (519), SHIB 17:14 (5,059), ZEC 21:03 (48), NEAR 23:40 (1,247). Counted by their stamps they give 694 minutes at 0, not 699. So the card's measure follows neither A1's rule nor the stamps alone; with one more non-zero minute under 1,618 dollars its middle would be 1,618. The one-minute gap is in A1's card, not in LEVELS: A1's S12 is proven equal to prod_liq_minute_v7 at every minute (STEP2 skill).
