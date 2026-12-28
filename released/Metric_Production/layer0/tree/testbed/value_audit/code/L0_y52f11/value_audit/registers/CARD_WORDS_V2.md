# WORDS: the card (edition 2)

Edition 2 (5 Oct 2026, the JUDGE lane, resumed after two machine restarts): edition 1 (087e3fda6dcc9a84) with the test results written in (part 1's scale and limits, part 5's results) and the inputs as built (part 2); no rule, case or answer changed.

Producer WORDS, the word machine: one producer that evaluates every word family of the owner's two rule tables, the families being settings rows, from its inputs' rows. First families: FUEL and PATH-FUEL, whose inputs exist tonight. Status: defined, built and tested by the JUDGE lane (4 Oct 2026, PAPER F258). Sources: registers/BRIEF_WORDS_V1.md; testbed/e1_market_weather/E1_LABELS_V2.tsv (header lines 1 and 2, the 7 rows of FUEL and PATH-FUEL), E1_WHY_LABELS_V1.tsv (header lines 1 to 3), E1_LABEL_DIALS_V2.json (liq_mild_usd), E1_WHY_DIALS_V1.json, E1_MEASURES_V2.tsv (row wave_min_15m: the rulings of its fifth); CARD_A1_V3.md, SETTINGS_A4_V2.tsv, CARD_LEVELS_V2.md. Old values and old code are never a source: code/labels_v4.py, which the table's header names, is not read.

## 1. Purpose and meaning

**What it is.** A word is the owner's name for the state of the market at a moment. A family is a list of rules (one row of the table each); its word is the label of the first rule that is true, read in the table's order; the last rule is 'else'. "A word = its fifth condition AND its floor; the fifth says 'high for now', the floor says 'a lot'" (E1_LABELS_V2 line 1). The machine reads the tables as data and gives each family's word at a moment from its inputs' values (their producers' rows) and their fifths (LEVELS). It adds nothing: every rule is the owner's text, every floor the owner's number.

**What it is used for.** The market's words at each minute and at a fire (FUEL: is forced buying or forced selling running now, or nothing), and apart from them the truth labels: what happened after a fire (PATH-FUEL: when the fuel was gone), for grading only, never at the fire.

**How to read it.**
- A word, or empty with its reason. Empty is never the else word: when an input the reading needs is empty, the word is empty with that input's reason.
- FUEL: SHORT-SQUEEZE = shorts liquidated this minute at fifth 4 or 5 (the top half of the active minutes of the 14 days before) and 50,000 dollars or more: forced buying. LONG-FLUSH = the same for longs: forced selling. NO-FUEL = short, long and the wave count all at fifth 2 or less (none, or the lowest quarter of the active minutes). FUEL-SOME = anything else: some liquidations, under the floors. SHORT-SQUEEZE is read first: a minute with both is SHORT-SQUEEZE.
- PATH-FUEL (a truth label): after a SHORT-SQUEEZE at the fire, FUEL-GONE-c = the first clock c (15, 30, ... 240 minutes after the fire's minute) at which short liquidations and the wave count are both back at fifth 2 or less; after a LONG-FLUSH, FLUSH-GONE-c the same with long liquidations; FUEL-NA = no fuel word at the fire, or the fuel never left within 240 minutes.
- Thin: a non-zero value's fifth needs a scale (2,016 non-zero minutes in the 14 days before, LEVELS). Where the scale is missing a word that needs such a fifth is empty FEW_VALUES or NOT_FILLED; a 0 is fifth 1 without a scale.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)







**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings** (registers/SETTINGS_WORDS_V1.tsv): one row per family and one per rule, in the table's order. A family row gives the word; a rule row gives that rule's own value at the moment.

| Setting | Kind | Rule (the owner's text, E1_LABELS_V2) | Metrics |
|---|---|---|---|
| FUEL | family (word), 4 rules | the first true of the 4 below | FUEL, nums_FUEL |
| FUEL/SHORT-SQUEEZE | rule 1 | f('short_liq_60s') >= 4 and raw('short_liq_60s') >= d('liq_mild_usd') | |
| FUEL/LONG-FLUSH | rule 2 | f('long_liq_60s') >= 4 and raw('long_liq_60s') >= d('liq_mild_usd') | |
| FUEL/NO-FUEL | rule 3 | max([f('short_liq_60s'), f('long_liq_60s'), f('wave_min_15m')]) <= 2 | |
| FUEL/FUEL-SOME | rule 4 | else | |
| PATH-FUEL | family (truth label), 3 rules | the first true of the 3 below | PATH-FUEL, nums_PATH-FUEL |
| PATH-FUEL/FUEL-GONE-{c} | rule 1 | first_clock(lambda c: fc(c, 'short_liq_60s') <= 2 and fc(c, 'wave_min_15m') <= 2) if lab('FUEL') == 'SHORT-SQUEEZE' else None | |
| PATH-FUEL/FLUSH-GONE-{c} | rule 2 | first_clock(lambda c: fc(c, 'long_liq_60s') <= 2 and fc(c, 'wave_min_15m') <= 2) if lab('FUEL') == 'LONG-FLUSH' else None | |
| PATH-FUEL/FUEL-NA | rule 3 | else | |
| PLANTED | the test family: its rules are planted by a case | (the case's rules) | none: no reader; the machine's entry for the dialect cases |

nums_FUEL and nums_PATH-FUEL (REST_CLASSES_V1 W1, "the numbers of a word") are the output '<family>.nums' of the family's setting (rule 11).

The other 51 families of E1_LABELS_V2 and the 9 of E1_WHY_LABELS_V1 are not settings yet: each is added as a settings row with its rules when its inputs' producers pass (brief section 3: btc_15m and the dials wait for C1, C4, C7; funding_z for E1; depth for D3; the ff_ and res_ families for Y1, Y2, Y3). The machine does not change.

**The scale and the limits** (T6, 17 Sep 2026, job 5020). At the 1,440 minute ends FUEL is FUEL-SOME 830, NO-FUEL 410, SHORT-SQUEEZE 141, LONG-FLUSH 59, empty 0; PATH-FUEL (the fire at each minute, seen 240 min later) is FUEL-GONE-c 141, FLUSH-GONE-c 59, FUEL-NA 1,240: that day every fuel minute had its fuel gone within 240 minutes. At the 109 positions of the fire list reader, FUEL at the last full minute is FUEL-SOME 58, SHORT-SQUEEZE 36, NO-FUEL 10, LONG-FLUSH 5, and PATH-FUEL is FUEL-GONE-c 36, FLUSH-GONE-c 5, FUEL-NA 68. On the windows ending at the fire (12 sample fires): SHORT-SQUEEZE 5, FUEL-SOME 3, LONG-FLUSH 2, NO-FUEL 2. The wave count's scale was filled on 17 Sep, so no word was empty FEW_VALUES; on a day where it is not, the rule row NO-FUEL is empty FEW_VALUES at a minute with a wave minute in its 15 (E27, E58), and so is the word when rules 1 and 2 do not hold (OPEN A, A).

## 2. Inputs and outputs

**Inputs**, for a day D. The measure map is the family row's inputs column (SETTINGS_WORDS_V1.tsv): each measure's value comes from a producer's setting, its fifth from LEVELS on that setting.

| Measure | Value, raw() | Fifth, f() and fc() | Days read |
|---|---|---|---|
| long_liq_60s | A1 S12: market long liquidations, 60 s, minute end (prod_A1_v1.py) | LEVELS A1.S12 (prod_LEVELS_v1.py, SETTINGS_LEVELS_V1.tsv) | FUEL: D; PATH-FUEL: D and D+1 (a clock of a minute after 20:00 falls on D+1, to 03:59) |
| short_liq_60s | A1 S13: the same for shorts | LEVELS A1.S13 | the same |
| wave_min_15m | A4 S01: the wave minutes of the 15 ending at m (prod_A4_v1.py, SETTINGS_A4_V2.tsv) | LEVELS's own functions (levels_of, lv_for, class_row) on the row A4.S01 of this card: base minute end, 14 days, none_value 0, min_count 2,016, signed no (E1_MEASURES_V2.tsv row wave_min_15m) | the same; LEVELS reads A4 on the 14 days before each day |
| the floor | E1_LABEL_DIALS_V2.json: liq_mild_usd, RULED 50,000 dollars | | |
| the rules | E1_LABELS_V2.tsv: FUEL (4 rows), PATH-FUEL (3 rows), each checked against its sha16 in the settings | | |
| at a fire e | A1's at(e) (S12 and S13 '.fire_second_off'), A4's at(e) (S01 '.fire_second_off'), their fifths with D's cuts | | the day of e |

LEVELS's settings file has rows for A1's 13 settings only, so the fifth of A4 S01 is made here with LEVELS's functions and E1's rulings for wave_min_15m; no level rule is written here.

The inputs come as arguments (STEP2 skill 5): day(D, inputs={'A1': {d: (rows, manifest)}, 'A4': {d: ...}, 'LEVELS': {d: ...}}) with the days D and D+1; at(e, coin, inputs=...) adds inputs['at'] (A1's, A4's and their fifths' at(e) rows); truth(e0, P, inputs=...) the days from the fire to P. When inputs is None the machine calls A1, A4 and LEVELS itself (A1's days D-15 to D+1). As built (prod_WORDS_v1.py): inputs = {'A1': {d: (rows, manifest)}, 'A4': {d: (rows, manifest)}, 'LEVELS': {d: ({'A1.S12': x, 'A1.S13': x, 'A4.S01': x}, manifest)}, 'COLS': {column: {as_of_us: row}}, 'at': {'A1': (rows, manifest), 'A4': (rows, manifest)}}, x being a day's scale as LEVELS's lv_for gives it (cuts, few cuts, counts, known_at), each fifth LEVELS's class_row on the row and x; day() reads the days D and D+1 (D+1 only when a clock falls on it), at() the day of e and the fire rows.

**Outputs**, per setting, for the market (MARKET):
- day(D): every family at the 1,440 minute ends m of D (00:00 to 23:59), every rule's value, the numbers ('<family>.nums') and the no-state word beside ('<family>.nostate_off'). A word family at m is as of m. A truth label at m is the label of a fire whose last full minute is m, evaluated at m + 240 min, and is as of m + 240 min: the moment its last clock passes.
- at(e, coin): a word family at the last full minute of e (the same row as day() gives at that minute), with '<family>.fire_second_off' beside (the family read on the windows ending at e); a truth label empty HINDSIGHT. The market's words whatever coin is named.
- truth(e0, P): every truth label of the fire e0 evaluated at P (at or after e0; when P is not given, the fire's last clock m0 + 240 min), with its rule rows, numbers and no-state word.
- A row is (MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags), as A1's. A word is a string: the owner's label, its clock filled in (FUEL-GONE-15). A rule row's value is TRUE, FALSE or a clock (15 to 240). The numbers are a string (rule 11).
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | WORDS, A1, A4, LEVELS, their reader and stamper, the settings files, each with sha16 |
| source | the two rule tables and the two dials files, and every file A1 read for the days read, each with sha16 |
| as_of | m for a word at a minute end; e for the fire-second variant; for a truth label the moment P it is evaluated at |
| known_at | the latest known_at of the rows the reading read (a fifth's known_at is LEVELS's: the later of its value's and its cuts'); when no row is read, as_of |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s (A1's: a word is as fresh as its inputs) |
| stale | the stale of the empty input that stopped the reading; false when a word is given |
| empty_reason | none, or the reason |

- Beside, switched off: '<family>.nostate_off' (the table header's no-state law, rule 5); '<family>.fire_second_off' (at a fire, a word family read on the windows ending at e, rule 18).
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, FEW_VALUES, NOT_FILLED, HINDSIGHT, NOT_YET, UNDEFINED
- The first six are A1's and the next two LEVELS's, passed on from the input that stopped the reading. HINDSIGHT (a truth label asked at the fire), NOT_YET (a clock not passed, or a row known after the moment it is read at) and UNDEFINED (a rule the dialect cannot read: a name, a function or a floor it does not define) are new: no input has a name for them.
- Flags: USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT
- These are A1's, passed on through A4 and LEVELS on the rows the reading read; an empty word carries none (A1 rule 10). WORDS adds no flag.

## 3. Where the information comes from, and how it is processed

**Source.** The owner's tables, read as data: E1_LABELS_V2.tsv (columns family, block, label, rule, definition, inputs, floors, minute) and E1_WHY_LABELS_V1.tsv (family, minute, label, rule, meaning); their floors E1_LABEL_DIALS_V2.json (key 'dials', each dial's 'value') and E1_WHY_DIALS_V1.json (each dial's 'value'). The inputs are their producers' rows: A1 (prod_A1_v1.py), A4 (prod_A4_v1.py) and LEVELS (prod_LEVELS_v1.py). Never the old record, never the old labels code.

**Processing.** Each line is a requirement; its ruling is in brackets. The machine (1 to 12), the clocks (13 to 16), the calls (17 to 22).

1. The families are settings rows. Each family row names its table and family and maps its measures to producers; each rule row holds its order, its label and the sha16 of its text, and the floors it reads with their values. A rule missing from the table, a rule whose text differs from its sha16, a floor missing from the dials file or whose value differs from the settings stops the run: nothing is given (REFUSED) [brief section 2: the floors are the owner's numbers, never changed; A1 rule 15].
2. The dialect is the table's (E1_LABELS_V2 line 2, E1_WHY_LABELS_V1 line 2). A rule is an expression of Python's grammar limited to: and, or, not; the comparisons <, <=, ==, !=, >=, >, in, not in; + and -; numbers, strings, lists, tuples; 'x if c else y'; 'lambda c:' as the argument of first_clock; one generator inside sum, min or max; the functions of rule 3; str.count. The text 'else' is a rule that always holds. Anything else, a name the dialect does not define, a floor the dials file does not have, or lab() of a family not above it, makes the family empty UNDEFINED at every moment, decided when the table is loaded, before any input is read.
3. The functions, each reading its row at the moment of the reading (rule 4):
   - f('m'): LEVELS's fifth of measure m: 1 for a value of 0, 2 to 5 for the quarters of the non-zero values, negative for a negative value [LEVELS rule 10].
   - raw('m'): the value of m from its producer (dollars, a count).
   - d('name'): the floor's value in the table's own dials file (E1_LABEL_DIALS_V2.json for E1_LABELS_V2, E1_WHY_DIALS_V1.json for E1_WHY_LABELS_V1).
   - lab('F'): the word given to family F at the same moment; in a truth label, F's word at the fire (rule 16).
   - g('group'): the list of the fifths of the group's members (E1_MEASURES_V2.tsv column group, in its column order), a member whose fifth is empty dropped, its known_at and flags with it [the dialect: NONE members dropped]; when every member is empty, empty with the first member's reason.
   - v('col'), s('col'), qc('col'): the value, the string, the as-of fifth of a register column, from the producer the family row maps it to.
   - q('col'): the outcome fifth of the fire (hindsight): the column's row of the fire.
   - fc(c, 'm'): the fifth of measure m at clock c (hindsight, rule 14); drift(c, 'group'): the group's drift row at clock c (hindsight).
   - first_clock(cond): rule 15.
   - abs, min, max, sum: as Python; a list's members are read left to right.
   - best_plan(), codes(), own_newlow(c, n), and the names side, up and c of E1_WHY_LABELS_V1: UNDEFINED until the owner defines them (OPEN F).
4. The moment of the reading: a word at a minute end m reads the rows of m; at a fire it reads the rows of the last full minute (A1 rule 12), and its variant the rows of the windows ending at e; a truth label reads the fire's rows and the clocks. A row whose known_at is after the moment P the family is evaluated at is never read: the reading stops, NOT_YET.
5. The order and the empty law: a rule is read left to right, the Python way: the part after 'and' only when the part before holds, after 'or' only when it does not, 'x if c else y' reads c first. When the reading meets an empty input (a value, a fifth, a word read by lab(), a row at a clock), it stops: the family's word is empty with that input's reason and stale [the JUDGE, PAPER F258: a word whose input is empty is empty with the input's reason; OPEN A]. Beside, switched off, '.nostate_off': the table header's no-state law ("a missing fifth fails every comparison"): an empty input is a missing value that fails every comparison (== and != too), a list holding one has a missing max, min, sum and abs, and the reading goes on to the else word; lab() reads the other family's '.nostate_off' word.
6. First true: the rules are read in the table's order; the word is the label of the first rule that holds; a rule holds when its value is neither False nor None (True, a clock); 'else' always holds [E1_LABELS_V2 line 1; OPEN B].
7. A label with '{c}' takes the rule's value: FUEL-GONE-{c} with the clock 15 is FUEL-GONE-15.
8. Comparisons are exact: the values and the floors as decimals (A1's dollars are whole; the floor 50000.0 of the dials file is 50,000), a fifth an integer [A1 rule 2].
9. At a floor: '>=' holds at the floor exactly: 50,000 dollars is at least liq_mild_usd; 49,999 is not.
10. At a cut: the fifth is LEVELS's, and a value exactly at a cut falls in the lower fifth [LEVELS rule 10, OPEN E]: a value exactly at the middle cut is fifth 3, so not '>= 4'; a value exactly at cut 1 is fifth 2, so '<= 2'.
11. The numbers of a word ('<family>.nums'): every input the reading read, once each, in the order first read, written 'fn:args=value' and separated by one space (f:short_liq_60s=5 raw:short_liq_60s=60000 d:liq_mild_usd=50000); a list as [a b]; empty, with the word's reason, when the word is empty [REST_CLASSES_V1 W1; E1_WHY_LABELS_V1 line 3: every word is written with its numbers].
12. The rule rows ('<family>/<label>'): each rule read alone at the moment, not in the order: TRUE, FALSE, a clock, or empty with the reason where its own reading stops (rule 5).

The clocks:

13. Hindsight: a family is a truth label when one of its rules calls q(), fc() or drift(), or lab() of a truth label. A truth label is never a word at the fire: at(e) gives it, and each of its rule rows, empty HINDSIGHT without reading any input; only day() and truth() evaluate it, at a moment after the fire [brief section 1: a rule that reads hindsight is a truth label, never a word at the fire]. FUEL is a word; PATH-FUEL is a truth label (its three definitions say HINDSIGHT).
14. A clock: c is 15, 30, 45, ... 240 minutes, 16 clocks [E1_LABELS_V2 PATH-FUEL: "the first clock (15, 30, ... 240)"]. The fire's minute m0 is its last full minute end (A1 rule 12; m0 = e0 for a fire exactly at a minute end). Clock c is the minute end m0 + c min; fc(c, 'm') is LEVELS's fifth of m's minute-end row at m0 + c min, with the cuts of the UTC day of m0 + c min [LEVELS rule 11; OPEN D].
15. Never past the moment: a truth label evaluated at P reads clock c only when m0 + c min is at or before P, and a row only when its known_at is at or before P. first_clock(cond) reads the clocks in order, 15 first: at a clock not yet passed at P the reading stops, NOT_YET; where cond's reading stops on an empty input, the word is empty (rule 5); the first clock where cond holds is the value; when all 16 have passed and none holds, the value is None (the rule does not hold).
16. lab('FUEL') in a truth label is FUEL's word at the fire: FUEL at m0, the row day() gives at m0 and at() gives at the fire.

The calls:

17. day(D): every family at the 1,440 minute ends m of D: a word family evaluated at P = m; a truth label for a fire whose last full minute is m, evaluated at P = m + 240 min and as of P (OPEN C); the clocks after 24:00 read D+1's rows and D+1's cuts.
18. at(e, coin): a word family at the last full minute m_r of e: the same function on the same rows as day() at m_r, so the two cannot disagree; beside, switched off, '.fire_second_off': the family read on the windows ending at e (A1's and A4's '.fire_second_off' rows, their fifths with the cuts of D, LEVELS rule 11), as of e; a truth label empty HINDSIGHT (rule 13). The market's words whatever coin is named.
19. truth(e0, P): every truth label of the fire e0 at P; P before e0 is refused (an error); when P is not given, m0 + 240 min.
20. Stamps: known_at the latest known_at of the rows read, as_of as in rules 17 to 19; stale and flags as part 2 (an empty word carries no flag; a word carries the flags of every row it read) [A1 rule 10]; the 8 stamps through A1's stamper, which refuses a value beside a reason and a known_at after as_of.
21. A changed input file stops the run (A1 rule 15), and so does a changed rule or floor (rule 1): REFUSED, nothing given.
22. The same inputs give the same rows: no clock, no randomness, no file written.

**Open choices**, the recommended first, ruled by the JUDGE (4 Oct 2026, PAPER F258), each kept beside the others:
- OPEN A, the empty law: A. the reading stops at the first empty input it meets in its order (rule 5), so a word decided before an empty input is given (LONG-FLUSH when only the wave's fifth is empty); B. the word is empty when any input the family names is empty, whatever the order; C. the table header's no-state law: an empty input fails every comparison, so the else word is given. Ruled A. C is carried beside ('.nostate_off'); B is written here. A and B differ only where a later rule's input is empty and an earlier rule holds (on the standard days: a missing scale, FEW_VALUES or NOT_FILLED).
- OPEN B, a rule's truth: A. a rule holds when its value is neither False nor None; B. Python's truth (a value 0 would not hold). Ruled A. No rule of FUEL or PATH-FUEL gives 0: a clock is 15 to 240.
- OPEN C, PATH-FUEL in day(): A. at each minute end m, the label of a fire at m, evaluated at m + 240 min and as of it; B. at each minute end m, the label of the fire at m - 240 min, evaluated at m. Ruled A: a row stands for its fire minute and its stamp says when it is known.
- OPEN D, the cuts at a clock: A. the cuts of the UTC day of the clock (LEVELS rule 11); B. the cuts of the fire's day. Ruled A: one fifth per minute whoever reads it. Case N4 is where they differ.
- OPEN E, a family in both tables (WHY-DRIVER has 12 rows in E1_LABELS_V2 and 13 in E1_WHY_LABELS_V1): the family row names its table; ruled family by family when it is added; the machine never merges two tables. Not used by FUEL or PATH-FUEL.
- OPEN F, the names without a definition the machine can follow (best_plan(), codes()) or without a producer of their inputs (own_newlow, side, up, the minute c of E1_WHY_LABELS_V1): UNDEFINED until the owner defines them. Not used by FUEL or PATH-FUEL.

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

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case through the producer (prove_WORDS_v1.py): a rows case with its rows as the inputs' arguments, a files case planted as real files (plant_A1_v1.py with prove_LEVELS_v1.py's history) and read through A1, A4 and LEVELS; day() at m, at() at a fire, truth() at a moment | every setting the case is about gives its exact answer, flags and stated stamps and variants; a changed file or rule is REFUSED |
| T2 Two readings | each case through the independent reading code/oracle_WORDS_v1.py (written from this card; its dialect run by Python's own evaluator in a closed namespace, A1's, A4's and LEVELS's values from their readings), checked by edges_check_v14.py --card | it equals the hand answer |
| Breaks | one rule changed in memory (prove_WORDS_v1.py --break): the floor's '>=' read as '>', the last true rule wins, an empty input read as a missing value, a clock read before it passes | every break fails |
| T3 The real day | 20260917: FUEL and PATH-FUEL at every minute end and at the 109 fires, against a recompute written apart (the two families written out by hand, the wave count and the fifths recomputed from A1's rows); the fire-second variant at a sample of fires | every value equal; every difference explained to the row |
| T4 Stamps and empties | every row of T3 through stamp_rows | the 8 stamps filled; empty never a word; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() run twice | identical hash |
| T6 The scale | from T3 | the count of each word on 20260917, at the minute ends and at the fires, written into part 1 |

**Results** (5 Oct 2026, the JUDGE lane; job 5020 on the runner, 183 s):
- T2: edges_check_v14.py --producer WORDS --tag WORDS --card ../registers/CARD_WORDS_V1.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES WORDS: 79 cases, 10 settings: PASS (7.5 s), with oracle_WORDS_v1.py (Python's own evaluator in a closed namespace; the files cases through oracle_A1_v1, oracle_A4_v1 and oracle_LEVELS_v1).
- T1: prove_WORDS_v2.py: T1 WORDS: 79 cases run through prod_WORDS_v1 from EDGES_WORDS_V1.tsv: PASS (24.3 s); 71 rows cases fed as arguments, 8 files cases planted as Tardis files and read through A1, A4 and LEVELS. prove_WORDS_v1.py planted the files cases inside the pool's workers, which wrote the shared background cache together (job 5016: 7 failures, none the producer's); edition 2 plants them first.
- Breaks, on the 71 rows cases: floor_gt FAIL (11), last_true FAIL (8), empty_missing FAIL (29), clock_early FAIL (11). clock_early breaks the clock check and the known_at gate together: either alone stops a clock not yet passed, because every row of a clock is known at its minute end; no case separates the two (a row planted with a known_at before its minute end would).
- T3, 17 Sep 2026, against the recompute written apart (prove_WORDS_v2.py, class Hand: the wave count, the cuts, the fifths and both families by hand from A1's S12 and S13 rows and A1's own at()): 0 differences in value, reason, stale, known_at, flags and numbers. FUEL and PATH-FUEL at the 1,440 minute ends; PATH-FUEL at the 109 positions through truth(), each equal to day()'s row at m0; FUEL at 12 sample fires through at(), equal to day()'s row at the last full minute, and its fire second equal to the recompute. Nothing to explain.
- T4: 19,542 rows stamped (every row of day(), of truth() at the 109 fires and of at() at the 12 fires); the stamper refused 2 of 2 planted faults (a value beside a reason, known_at after as_of); no word outside the owner's labels, no value beside a reason, known_at never after as_of: PASS.
- T5: day() twice: e8c9c323da33f4ce and e8c9c323da33f4ce, the manifests equal: PASS.
- day(): 18,720 rows (13 names x 1,440) in 0.2 s with the inputs given; A1.day() of the 17 input days 3.1 to 8.6 s each with 12 workers (job 5016).
- T6: part 1, the scale and the limits.
- A slip in EDGES_WORDS_V1.tsv: the note of E27 says 'OPEN B' for OPEN A's option B; its answers are right and are not touched.
