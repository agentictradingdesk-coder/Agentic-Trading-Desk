# L1: the card (edition 2)

Edition 2 (6 Oct 2026, LYD for the JUDGE, board 6d, PAPER F258): edition 1 (registers/CARD_L1_V1.md bb220a9e8c1b44d9) with the test results in part 5 and the scale in part 1, and rule 11 saying its arithmetic is in doubles (the health check H04 of the scheduler found that an exact rational index differs in the 6th decimal at cuts near 1e9; the producer and the cases are unchanged: code/prod_L1_v1.py 756dce782a315f6b, registers/EDGES_L1_V1.tsv 8d0807f2965e4838). Edition 1 (6 Oct 2026, LYD for the JUDGE, board 6d, PAPER F258). Producer L1, layer 1, the vocabulary, built on the built days of layer 0B (volat_l0b/<D>, the final folder). The design: registers/ARCH_REDESIGN_L1_V2.md (its edition 1, 17c80fb8686455bd, is the text the owner read); the settings for the test bed: registers/SETTINGS_PLAN_L1_V2.tsv. Sources of every rule: the owner's ruling 1 A of 6 Oct 08:3xZ (L1 keeps its own bucket rule, fed from the built days); the L1 law, daybuilds/l1_vocabulary/ARCHITECTURE.md eaa0931c40ba720f section 1 items (2) to (4) (the window of K = 10 days, the 60 percent and 3 distinct floors, the 4 cuts at 20, 40, 60, 80 percent with linear interpolation stored to 6 decimals, a value at a cut in the lower fifth, 1 to 8 words, EDITION-ABSENT, the day's own fires never in its cut); the time rule of the JUDGE's laws (LAH: a value is used at T only when its as_of and its known_at are both at or before T); the fire id R8 (registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1 section 7.2); FOR LYD 14:05:13Z (O1 to O7 applied as A; the side reads empty NO_SOURCE until a layer 0 per-fire part is sealed). Old values and old code are never a source.

## 1. Purpose and meaning

**What it is.** For every fire of day D (every trigger the engine recorded: CUSUM, CUSUM_W30, CUSUM_W40, one fid each) L1 gives three things: (READ) the value of every reading in force at the fire's own microsecond, copied with its stamps from the built day; (EDGE) the cut serving D for every reading, made only from the fires of the K built days before D; (WORD) the fire's fifth (1 to 5) on every numeric reading, or its word on a word reading. Every one-setting change the test bed may ask is computed beside each day.

**What it is used for.** Layer 2 reads the words (cells of fires that read alike); the test bed reads any day D and any setting in milliseconds, by reading only.

**How to read it.** READ is the built day's own value, never recomputed: empty with the built day's reason, or with L1's reason (NO_FILE, OFF_ROSTER, NO_ROW, LATE). EDGE: n is the fires the cut is made from, n_value those with a value, served 1 when the law holds. WORD: 1 is the lowest fifth of the window, 5 the highest; under NZ5, 0 is a value of exactly 0 ('none') and a minus sign marks a negative value. An empty word always names its reason. Thin where the window holds few fires (the flag THIN when fewer days than K).

**Who reads it today.** Nobody yet (the redesign, board 6d). Layer 2 reads WORD (its cells); the bed reads all three parts through the twin.

**The five decisions.** Entry, side, fade or ride, exit, why: none directly; L1 gives the vocabulary the later layers decide with.

**The settings table** (the producer's outputs; the test bed's settings are the variants beside, section 2):

| setting | part | one row per | what | variants beside (switched off) |
|---|---|---|---|---|
| S01 | READ | fire x axis | the value in force at the fire's t (AT FIRE) | V-MINUTE |
| S02 | EDGE | axis x cut | n: the window's fires in the population | the 13 cuts below |
| S03 | EDGE | axis x cut | n_value: fires with a finite number (a word on a word axis) | the 13 cuts |
| S04 | EDGE | axis x cut | n_distinct: distinct values (words) | the 13 cuts |
| S05 | EDGE | axis x cut | served: 1 or 0 (the law) | the 13 cuts |
| S06 | EDGE | axis x cut | c20, the cut at 20 percent | the 13 cuts |
| S07 | EDGE | axis x cut | c40 | the 13 cuts |
| S08 | EDGE | axis x cut | c60 | the 13 cuts |
| S09 | EDGE | axis x cut | c80 | the 13 cuts |
| S10 | EDGE | word axis x cut x i | w<i>: the i-th word of the window, sorted (i = 1 to 8) | the 13 cuts |
| S11 | WORD | fire x axis | the fifth (1 to 5) or the word | V-K7, V-K14, V-K30, V-K60, V-K90, V-K200, V-KIND, V-OWN, V-MINUTE, V-NZ5 |

The 13 cuts beside the default (K10, all fires, both sides, at the fire, Q5): V-K7, V-K14, V-K30, V-K60, V-K90, V-K200 (the window); V-CUSUM, V-W30, V-W40 (the fires of one kind); V-LONG, V-SHORT (the fires of one side); V-MINUTE (the minute-end readings); V-NZ5 (0 apart, the non-zero magnitudes cut in fifths, the sign kept). The 10 word settings: each K; KIND (each fire against its own kind's cut); OWN (its own side's cut); MINUTE; NZ5. A cross of two or more changes is computed on demand by the same functions (cut_any, word_any), never stored.

**The scale and the limits** (T6, measured on the 16 built days, job 8401): 89 to 583 fires a day; 1,356 axes a day on 6 to 19 Jul (38 producers), 2,825 on 20 and 21 Jul (59 producers); READ 241,368 to 1,581,096 rows a day, EDGE 151,872 to 323,138, the default WORD 120,684 to 790,548; 15.6 s a day on one core (11.6 to 23.3), most of it reading layer 0B's by_coin files; 20 to 128 MB a day folder. Thin where the window is short (6 Jul has none: EDITION_ABSENT; 7 to 15 Jul have 1 to 9 days: THIN) and where a producer is new (the 20 producers of 20 Jul are refused under 60 percent of the window's fires). Cuts near 1e9 carry a 6th decimal a double does not hold (rule 11).

## 2. Inputs and outputs

**Inputs** (read only; the final folder volat_l0b/<D>, the realpath of the day's pointer; never another folder name):
- the fires: Y3.tsv.gz, its rows with a fid= flag (rule 2);
- the readings: by_coin/<COIN>.tsv.gz of every fired coin (scope C), by_coin/MARKET.tsv.gz (scope M), by_coin/BTC.tsv.gz (scope B), every producer's rows of that coin in the l0b row form (producer, name, as_of_us, value, known_at_us, stale, empty_reason, flags), sorted by producer, name, as_of_us [UI_DATA_INTERFACE_V2 section 2];
- the side: the producer SIDE's setting S01 (LONG or SHORT, one row per fire with its fid=) when the day has a SIDE part; no day built so far has one (FOR LYD 14:05:13Z), so the side is unknown and the side settings read empty NO_SOURCE;
- SEAL_<D>.tsv (the day is read only when it exists) and MANIFEST_<D>.tsv (the producers of the day);
- the window days: the same files of the K built days before D (rule 8), through their READ part.

**Outputs.** day(D) gives three parts, one row per key, in the l0b row form (name, coin, as_of_us, value, known_at_us, stale, empty_reason, flags), sorted by name, coin, as_of_us, fid:

| part | name | coin | as_of_us | one row per |
|---|---|---|---|---|
| L1_READ | `<axis>`; beside `<axis>`\|MINUTE_off | the fire's coin | the fire's t | fire x axis of D |
| L1_EDGE | `<axis>`\|`<field>`; beside `<axis>`\|`<field>`\|`<cut>`_off | ALL | D 00:00 | axis x field x cut |
| L1_WORD | `<axis>`; beside `<axis>`\|`<ws>`_off | the fire's coin | the fire's t | fire x axis x word setting |

- axis = `<scope>.<P>.<name>`: scope C (the fire's own coin), M (MARKET), B (BTC); P the producer; name the producer's name (a variant name keeps its '_off').
- field: n, n_value, n_distinct, served, c20, c40, c60, c80, and w1 to w8 on a word axis. cut: K7, K14, K30, K60, K90, K200, CUSUM, W30, W40, LONG, SHORT, MINUTE, NZ5. ws: K7, K14, K30, K60, K90, K200, KIND, OWN, MINUTE, NZ5.
- at(e_us, coin): the rows of READ and WORD of the coin's fires with t at or before e, through the same functions (a per-fire producer: the view at e is the fires so far); EDGE is the day's (as_of D 00:00).
- cut_any(D, R, window, K, pop, side, at, buckets) and word_any(D, R, window, K, pop, side, at, buckets): any cross of settings, on demand, through the same functions (word_any with pop KIND and side OWN gives each fire its own kind's and side's cut).
- The day's folder (written by code/prod_L1_pool_v1.py) keeps every row in the twin (numpy columns) and writes the record (the .tsv.gz files) for L1_READ, L1_EDGE and the default L1_WORD; the 10 other word settings are in the twin only (open choice O3 A).

**The 8 stamps** (A1's table, said for L1):

| stamp | L1_READ | L1_EDGE | L1_WORD |
|---|---|---|---|
| as_of_us | the fire's t | D 00:00 (the first microsecond of D) | the fire's t |
| value | the built day's value text, unchanged | a count, 1 or 0, a cut (rule 16), or a word | 1 to 5, -5 to 5 under NZ5, or the word |
| known_at_us | the source row's known_at; t when L1 names the reason | D 00:00 | the later of its reading's known_at and D 00:00 |
| stale | the source row's; 0 when L1 names the reason | 0 | its reading's |
| empty_reason | the source row's, or NO_FILE, OFF_ROSTER, NO_ROW, LATE | EDITION_ABSENT, FEW_FIRES, NO_VALUE, WORD_AXIS, MIXED, NO_SOURCE | EDITION_ABSENT, NO_SOURCE, the reading's, FEW_FIRES, NOT_SERVED, NOT_IN_WINDOW |
| flags | src=`<P>`:`<name>`:`<file coin>`:`<as_of_us>` first, then the source row's flags without its fid=, then fid=`<fid>` | win=`<first day>`:`<last day>`:`<days>`, then THIN when fewer days than K | fid=`<fid>` |
| name, coin | as the table above | | |

known_at here: when the value was known; a reader at T keeps a row only when as_of and known_at are both at or before T. stale: the source row's own stale (an old value drawn hollow).

Empty reasons: NO_FILE, OFF_ROSTER, NO_ROW, LATE, EDITION_ABSENT, FEW_FIRES, NO_VALUE, WORD_AXIS, MIXED, NOT_SERVED, NOT_IN_WINDOW.

Beside, in the side settings only (V-LONG, V-SHORT, V-OWN), the reason NO_SOURCE: the side is unknown (no SIDE part), never on a default row; cases E13 and E23 state it.

Flags: THIN.

A source row's own empty reason and its own flags pass through unchanged (they are layer 0B's codes, defined on its cards). A refusal (a day with no SEAL; an axis left out by rule 3) gives no row at all: the tests write it REFUSED.

## 3. Source and processing

Sources: the built days only (volat_l0b/<D>, written by code/day_build_v32.py f531637918e240c6 through code/l0b_write_v2.py 42623d6e674bd988; their stamps registers/UI_DATA_INTERFACE_V2.md sections 2 and 4). Times are microseconds since 1970 UTC; D 00:00 is D's first microsecond.

1. **The day.** L1 reads the day D from its final folder only when SEAL_<D>.tsv is there; else the day is refused (no row). [CARD_DAY_BUILD_V32.md 8244d9662df8ecd9 rules 1 to 3]
2. **The fires.** The fires of D are the distinct fid= values on the rows of Y3.tsv.gz (any name): the coin is the row's coin, t the row's as_of_us; a fid on rows of two as_of keeps the earliest; rows repeated are one fire. The kind: a fid ending _w30 is CUSUM_W30, _w40 CUSUM_W40, else CUSUM. No Y3 file: no fire. [R8; the owner's ruling 3 A: every recorded trigger is a fire]
3. **The axes.** A series is (P, name) of a by_coin file. The axes of D: scope C, every series of the by_coin files of D's fired coins; M, of MARKET.tsv.gz; B, of BTC.tsv.gz. Never an axis: the producers FIFTHS, HEALTH, STREAM_HEALTH, SIDE, Y1 and every producer whose name starts TRUTH_ (outcomes, scales, health and the side source); every name holding .positions_off (booked positions, not fires); the LEVELS names whose last dotted part is q1, q2, q3, n, n_zero or n_empty (its scale). [ARCH_REDESIGN_L1_V1 17c80fb8686455bd section 2; L1 ARCHITECTURE s1 (1): the labels are never read]
4. **The reading at the fire (AT FIRE, S01).** For fire f (fid, coin, t) and axis (scope, P, name): from the scope's file, the rows of the series that qualify: as_of_us at or before t, known_at_us at or before t, and either no fid= flag or fid= equal to f's fid. The reading is the qualifying row with the latest as_of_us; when a plain row and f's own row share that as_of, f's own row. A row with another fire's fid= is never read. [LAH's rule; R8: a fire row belongs to its fire]
5. **The minute-end reading (V-MINUTE).** m = t minus (t modulo 60,000,000), the last minute end at or before t. The rows that qualify: no fid= flag, as_of_us at or before m, known_at_us at or before t. The latest as_of_us. [ARCH_REDESIGN_L1_V1 section 5, L1.S04: the fire-second fill left aside]
6. **An empty reading.** NO_FILE: the scope's file is absent that day. OFF_ROSTER: the file has no row of producer P at all. LATE: no row qualifies and the fire has an own row of the series whose as_of or known_at is after t. NO_ROW: no row qualifies, otherwise. A qualifying row with an empty value passes its own reason and stale. [ARCH_REDESIGN_L1_V1 section 3]
7. **The stamps of a reading.** As part 2: as_of t; known_at, stale, value and reason the source row's; L1's own reasons with known_at t and stale 0; flags src= first, the row's flags without fid=, fid= last. [UI_DATA_INTERFACE_V2 section 4]
8. **The window.** The built days are the days read by rule 1 (a day with its SEAL). The window of K serving D: the K latest built days before D. None: EDITION_ABSENT on every EDGE and WORD row. Fewer than K: THIN. D's own fires are never in its cut. K is 10; beside 7, 14, 30, 60, 90, 200. [L1 ARCHITECTURE s1 (2), (4); the FIFTHS window dial 7, 14, 30, 60, 90, 200 (UI_DATA_INTERFACE_V2 section 5, R9)]
9. **The population.** ALL: every fire of the window. CUSUM, W30, W40: the window's fires of that kind. LONG, SHORT: the window's fires whose side (SIDE S01 at the fire, its day's SIDE part, by fid) is that side; no window day with a SIDE part: every field EMPTY:NO_SOURCE. Every fire of the population counts in n, with or without a reading on the axis (a day where the axis is absent counts empty). [the owner's ruling 3 A; FOR LYD 14:05:13Z]
10. **Counts and served.** A value is a number when its text matches -?digits[.digits][e[+-]digits]; any other non-empty text is a word. Over the population's readings (AT FIRE; AT MINUTE under V-MINUTE): n_value = the readings with a value; n_distinct = the distinct values. All numbers: served = 1 when 10 x n_value is at least 6 x n and n_distinct is at least 3, else 0. All words (a word axis): served = 1 when n_distinct is 1 to 8. Both: MIXED, served 0 (n_value the readings with a value, n_distinct the distinct numbers plus the distinct words). n = 0: n_value 0, n_distinct 0, served 0, every cut EMPTY:FEW_FIRES. [L1 ARCHITECTURE s1 (2); dial law 60 percent, 3 distinct, 1 to 8 words]
11. **The cuts.** On a numeric axis with n_value at least 1, served or not: x the population's numbers sorted ascending (each fire once, ties kept); for p = 20, 40, 60, 80: h = p x (n_value - 1) / 100, i = the whole part of h, f = h - i; c_p = x[i] + (x[i+1] - x[i]) x f when f > 0, else x[i]; stored rounded to 6 decimals (rule 16), every step in double precision (IEEE 754 binary64) in exactly this order and Python's round; a double holds about 16 significant digits, so a cut above about 1e9 carries a 6th decimal that is not exact (1673954981.799999 where exact arithmetic gives 1673954981.8); the fifths never change by it. n_value 0: EMPTY:NO_VALUE. A word axis: EMPTY:WORD_AXIS; MIXED: EMPTY:MIXED. [L1 ARCHITECTURE s1 (2): linear interpolation, 6 decimals]
12. **The words of a word axis.** Served: w1 to w<n_distinct> = its words in ascending text order. Not served: no word row. [L1 ARCHITECTURE s1 (2)]
13. **NZ5 (beside).** The values equal to 0 are set apart. n_value: the readings with a number, zeros counted; n_distinct: the distinct magnitudes of the non-zero numbers; the cuts: rule 11 on the sorted magnitudes of the non-zero numbers (their count in place of n_value; none: EMPTY:NO_VALUE); served = 1 when 10 x n_value is at least 6 x n and n_distinct is at least 3. A word axis: as the default. [FOR FIF 13:07:39Z: true fifths of the non-zero magnitudes, 0 as 'none' apart, the minus kept]
14. **The word (S11).** In this order: no window day: EDITION_ABSENT; under OWN with the fire's side unknown (no SIDE row of its fid on D) or no window day with a SIDE part: NO_SOURCE; an empty reading: its reason; the cut's n = 0: FEW_FIRES; not served: NOT_SERVED. A numeric axis: k = 1 + the number of stored cuts strictly below the value (a value at a cut is in the lower fifth); a word reading on it: NOT_IN_WINDOW. A word axis: the reading's word when it is one of the window's words, else NOT_IN_WINDOW. NZ5: a value 0 is 0; else k of its magnitude against the NZ5 cuts, with the value's sign. [L1 ARCHITECTURE s1 (3)]
15. **The word settings.** Default: the K10 cut of all fires. K<k>: the K<k> cut. KIND: the cut of the fire's own kind. OWN: the cut of the fire's own side (its day's SIDE part). MINUTE: the minute-end reading against the MINUTE cut. NZ5: the NZ5 cut.
16. **Text of a value.** READ copies the source value text. A count: a whole number. A cut: round(c, 6), written with at most 6 decimals, trailing zeros and a trailing point dropped, -0 written 0.
17. **Stamps of EDGE and WORD.** As part 2.
18. **No clock, no randomness, no file written:** the same days give the same rows (T5).

## 4. Edge cases

The plant (the grammar of code/oracle_L1_v1.py and code/prove_L1_v1.py): planted built days under a new root; D = d0 = 20260715, d<k> = D minus k days; times in seconds after that day's 00:00 UTC (up to 6 decimals). Items, separated by ';':
- `fire:<dk>:<label>:<COIN>[/w30|/w40]:<t>`: a fire: a Y3 row (S01, value 1, as_of and known_at t, fid=<COIN>_<whole epoch second>[_w30|_w40]).
- `row:<dk>:<FILE>:<P>.<name>:<as_of>:<value>[:<known>[:<stale>[:<reason>[:<label>]]]]`: a row of by_coin/<FILE>.tsv.gz; known defaults to as_of, stale to 0; an empty value has a reason; <label>: the row carries that fire's fid=.
- `fires:<dk1>-<dk2>:<prefix>:<COIN>[/w30|/w40]:<t>`: one fire a day from dk1 down to dk2, labelled <prefix><k>.
- `vals:<dk1>-<dk2>:<prefix>:<P>.<name>=<v1>,<v2>,...[:<FILE>][:own]`: for those fires in the same order, a row of value v_i at the fire's minute start (t minus t modulo 60), known at its as_of, in the fire's coin file (or <FILE>); with own: at the fire's t, with its fid=; '-' plants no row.
- `series:<dk1>-<dk2>:<prefix>:<COIN>[/w30|/w40]:<t>:<P>.<name>=<values>[:<FILE>][:own]`: fires and vals together.
- `side:<dk>:<label>:<LONG|SHORT>`: a SIDE S01 row for that fire (its coin file, as_of and known_at t, fid=).
- `noseal:<dk>`: the day's SEAL file is not written.
Every planted day gets its MANIFEST (its producers) and, unless noseal, its SEAL. at: f=<fire label>,a=<axis>[,w=<i>] (EDGE settings read only a and w). Stamps in the tests: known_at in seconds after d0's 00:00, src as <P>:<name>:<file>:<as_of seconds>, win as <first dk>:<last dk>:<days>. The answers of the variants: the setting's value under that change.

Shared input cases (a producer built on others): N1 an empty input (no file; a source row's own reason; a market row's reason), N2 the input 0, N3 the floors under NZ5 (the numeric and word floors are E14 to E17, E29, E30), N4 the day's first second, N5 the read at a fire, N6 too little history, N7 a market input with the fire's coin unseen, N8 an input known after the fire. Its own: every rule of part 3 at its boundary (the boundary checklist: each window edge, each floor N - 1 and N, each cut exactly at and just above, the fire second, the day's first second, each empty reason, each variant where it differs).

| case | the edge | plant | at | expected |
|---|---|---|---|---|
| N1a | the fired coin has no by_coin file: NO_FILE (rule 6) | fire:d0:f:BBB:1000; fire:d0:g:AAA:2000; row:d0:AAA:P.X:1980:1 | f=f,a=C.P.X | S01=EMPTY:NO_FILE; stamps S01:known_at=1000,stale=0 |
| N1b | a source row empty with its own reason and stale passes them (rules 6 and 7) | fire:d0:f:AAA:1000; row:d0:AAA:P.X:960::960:1:THIN_FEED | f=f,a=C.P.X | S01=EMPTY:THIN_FEED; stamps S01:known_at=960,stale=1,src=P:X:AAA:960 |
| N1c | a MARKET row empty with ALL_COINS_EMPTY passes it (rule 6, scope M) | fire:d0:f:AAA:1000; row:d0:MARKET:P.M:960::960:0:ALL_COINS_EMPTY | f=f,a=M.P.M | S01=EMPTY:ALL_COINS_EMPTY; stamps S01:src=P:M:MARKET:960 |
| N2 | the input 0 is a value, never empty (rule 4) | fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:0 | f=f,a=C.P.X | S01=0 |
| N3a | NZ5: exactly 3 distinct non-zero magnitudes: served (rule 13; default cuts 0, 0, 0, 1.2; NZ5 cuts 1.4, 1.8, 2.2, 2.6) | series:d10-d1:w:AAA:43200:P.X=0,0,1,2,3,0,0,0,0,0; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:2 | f=f,a=C.P.X | S05=1; S11=5; beside S05:V-NZ5=1; S11:V-NZ5=3 |
| N3b | NZ5: 2 distinct non-zero magnitudes: refused (rule 13) | series:d10-d1:w:AAA:43200:P.X=0,0,1,2,2,0,0,0,0,0; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:2 | f=f,a=C.P.X | S05=1; S11=5; beside S05:V-NZ5=0; S11:V-NZ5=EMPTY:NOT_SERVED |
| N4 | a fire at 00:00:00.5 reads D's 00:00 row, never D-1's last row; a window day with no fire: FEW_FIRES (rules 4, 8, 10) | fire:d0:f:AAA:0.5; row:d0:AAA:P.X:0:3; row:d1:AAA:P.X:86340:9 | f=f,a=C.P.X | S01=3; S06=EMPTY:FEW_FIRES; S11=EMPTY:FEW_FIRES; flags S06=THIN; stamps S01:src=P:X:AAA:0; beside S01:V-MINUTE=3 |
| N5 | the read at the fire's microsecond, not its minute end: a plain row at 3723 inside the fire's minute (rules 4 and 5) | fire:d0:f:AAA:3725.5; row:d0:AAA:P.X:3660:10; row:d0:AAA:P.X:3723:11 | f=f,a=C.P.X | S01=11; stamps S01:src=P:X:AAA:3723; beside S01:V-MINUTE=10 |
| N6a | the era's first day: no window day (rule 8) | fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:5 | f=f,a=C.P.X | S02=EMPTY:EDITION_ABSENT; S11=EMPTY:EDITION_ABSENT |
| N6b | one built day before: THIN, 1 distinct, refused (rules 8, 10, 11) | series:d1-d1:w:AAA:43200:P.X=5; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:5 | f=f,a=C.P.X | S02=1; S03=1; S04=1; S05=0; S06=5; S11=EMPTY:NOT_SERVED; flags S02=THIN; S03=THIN; S04=THIN; S05=THIN; S06=THIN; stamps S02:win=d1:d1:1 |
| N7 | a MARKET reading at a fire whose coin has no file (rule 3, scope M) | fire:d0:f:BBB:1000; row:d0:MARKET:P.M:960:7 | f=f,a=M.P.M | S01=7; stamps S01:known_at=960 |
| N8 | a row known 1 microsecond after the fire leaves the reading on the row before (rule 4) | fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:1; row:d0:AAA:P.X:990:2:1000.000001 | f=f,a=C.P.X | S01=1; stamps S01:known_at=960,src=P:X:AAA:960 |
| E1 | a fire exactly at a minute end reads that minute's row (rules 4 and 5) | fire:d0:f:AAA:600; row:d0:AAA:P.X:540:1; row:d0:AAA:P.X:600:2 | f=f,a=C.P.X | S01=2; stamps S01:known_at=600,src=P:X:AAA:600,stale=0; beside S01:V-MINUTE=2 |
| E2 | a row known exactly at the fire's t is read (rule 4) | fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:1; row:d0:AAA:P.X:990:2:1000 | f=f,a=C.P.X | S01=2; stamps S01:known_at=1000,src=P:X:AAA:990 |
| E3 | two fires of one coin at one microsecond (CUSUM_W30 and CUSUM_W40) read their own rows (rules 2 and 4; ruling 17) | fire:d0:f:AAA/w30:3000.25; fire:d0:g:AAA/w40:3000.25; row:d0:AAA:P.Z:3000.25:7:3000.25:0::f; row:d0:AAA:P.Z:3000.25:8:3000.25:0::g | f=g,a=C.P.Z | S01=8 |
| E4 | a minute row and the fire's own fire-second row: at the fire its own row, at the minute end the minute row (rules 4 and 5) | fire:d0:f:AAA:3725.5; row:d0:AAA:P.S:3660:10; row:d0:AAA:P.S:3725.5:12:3725.5:0::f | f=f,a=C.P.S | S01=12; stamps S01:known_at=3725.5,src=P:S:AAA:3725.5; beside S01:V-MINUTE=10 |
| E5 | another fire's row is never read (rule 4) | fire:d0:f:AAA:4000; fire:d0:g:AAA:5000; row:d0:AAA:P.Z:4000:3:4000:0::f | f=g,a=C.P.Z | S01=EMPTY:NO_ROW |
| E6 | the fire's own row known after t and no other row: LATE (rule 6) | fire:d0:f:AAA:6000; row:d0:AAA:P.Z:6000:4:6000.5:0::f | f=f,a=C.P.Z | S01=EMPTY:LATE; stamps S01:known_at=6000,stale=0 |
| E7 | the fire's own row known after t and a plain row before it: the plain row (rule 4) | fire:d0:f:AAA:6000; row:d0:AAA:P.Y:5940:2; row:d0:AAA:P.Y:6000:9:6001:0::f | f=f,a=C.P.Y | S01=2; stamps S01:src=P:Y:AAA:5940 |
| E8 | the coin's file has no row of the producer: OFF_ROSTER (rule 6) | fire:d0:f:BBB:1000; row:d0:BBB:Q.Y:960:1; fire:d0:g:AAA:2000; row:d0:AAA:P.X:1980:1 | f=f,a=C.P.X | S01=EMPTY:OFF_ROSTER |
| E9 | the producer is in the coin's file but not the name: NO_ROW (rule 6) | fire:d0:f:BBB:1000; row:d0:BBB:P.W:960:1; fire:d0:g:AAA:2000; row:d0:AAA:P.X:1980:1 | f=f,a=C.P.X | S01=EMPTY:NO_ROW |
| E10 | every row of the series after t: NO_ROW (rules 4 and 6) | fire:d0:f:AAA:1000; row:d0:AAA:P.X:1020:5 | f=f,a=C.P.X | S01=EMPTY:NO_ROW |
| E11 | scope B reads BTC's own row (rule 3) | fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:1; row:d0:BTC:P.X:960:42 | f=f,a=B.P.X | S01=42; stamps S01:src=P:X:BTC:960 |
| E12 | two fires of D on one coin: the later reads up to its own t (rule 4) | fire:d0:f:AAA:1000; fire:d0:g:AAA:2000; row:d0:AAA:P.X:960:1; row:d0:AAA:P.X:1980:2 | f=g,a=C.P.X | S01=2 |
| E13 | the default cut (K10) and the word; every window K beside; the side unknown (rules 8, 10, 11, 14, 15; D's own fire is not in its cut (n 10)) | series:d14-d1:w:AAA:43200:P.X=1,2,3,4,5,6,7,8,9,10,11,12,13,14; fire:d0:f:AAA:50000.5; row:d0:AAA:P.X:49980:9 | f=f,a=C.P.X | S02=10; S03=10; S04=10; S05=1; S06=6.8; S07=8.6; S08=10.4; S09=12.2; S11=3; stamps S02:win=d10:d1:10; S11:known_at=49980; beside S02:V-K7=7; S02:V-K14=14; S02:V-K30=14; S02:V-K60=14; S02:V-K90=14; S02:V-K200=14; S02:V-LONG=EMPTY:NO_SOURCE; S02:V-SHORT=EMPTY:NO_SOURCE; S06:V-K7=9.2; S06:V-K14=3.6; S06:V-K200=3.6; S07:V-K7=10.4; S07:V-K14=6.2; S08:V-K7=11.6; S08:V-K14=8.8; S09:V-K7=12.8; S09:V-K14=11.4; S11:V-K7=1; S11:V-K14=4; S11:V-K30=4; S11:V-K60=4; S11:V-K90=4; S11:V-K200=4; S11:V-OWN=EMPTY:NO_SOURCE |
| E14 | exactly 60 percent of the window's fires with a value: served (rule 10, the 60 percent floor) | series:d10-d1:w:AAA:43200:P.X=1,2,3,1,2,3,-,-,-,-; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:2 | f=f,a=C.P.X | S02=10; S03=6; S05=1; S06=1; S07=2; S08=2; S09=3; S11=2 |
| E15 | one fire fewer with a value: refused (rule 10) | series:d10-d1:w:AAA:43200:P.X=1,2,3,1,2,-,-,-,-,-; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:2 | f=f,a=C.P.X | S03=5; S05=0; S11=EMPTY:NOT_SERVED |
| E16 | exactly 3 distinct values: served (rule 10, the 3 distinct floor; cuts 1, 1.6, 2, 2.2) | series:d10-d1:w:AAA:43200:P.X=1,1,1,1,2,2,2,2,3,3; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:3 | f=f,a=C.P.X | S04=3; S05=1; S11=5 |
| E17 | 2 distinct values: refused (rule 10) | series:d10-d1:w:AAA:43200:P.X=1,1,1,1,1,2,2,2,2,2; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:2 | f=f,a=C.P.X | S04=2; S05=0; S11=EMPTY:NOT_SERVED |
| E18 | a value exactly at a cut is in the lower fifth (rule 14) | series:d10-d1:w:AAA:43200:P.X=1,1,1,1,2,2,2,2,3,3; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:1.6 | f=f,a=C.P.X | S07=1.6; S11=2 |
| E19 | a value just above a cut is in the fifth above (rule 14) | series:d10-d1:w:AAA:43200:P.X=1,1,1,1,2,2,2,2,3,3; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:1.600001 | f=f,a=C.P.X | S11=3 |
| E20 | the cut stored rounded to 6 decimals decides the fifth (rules 11 and 16: c20 = 1.0000004 stored 1) | series:d10-d1:w:AAA:43200:P.X=0.5,1,1.0000005,2,3,4,5,6,7,8; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:1.0000002 | f=f,a=C.P.X | S06=1; S11=2 |
| E21 | KIND: the cut of each kind; the fire against its own kind's cut (rules 9 and 15) | series:d10-d1:c:AAA:43200:P.X=1,2,3,4,5,6,7,8,9,10; series:d10-d1:u:BBB/w30:43200:P.X=21,22,23,24,25,26,27,28,29,30; series:d10-d1:v:CCC/w40:43200:P.X=11,12,13,14,15,16,17,18,19,20; fire:d0:f:BBB/w30:1000; row:d0:BBB:P.X:960:23.5 | f=f,a=C.P.X | S02=30; S06=6.8; S11=4; beside S02:V-CUSUM=10; S02:V-W30=10; S02:V-W40=10; S06:V-CUSUM=2.8; S06:V-W30=22.8; S06:V-W40=12.8; S11:V-KIND=2 |
| E22 | KIND with no fire of the kind in the window: FEW_FIRES (rules 9, 10, 14) | series:d10-d1:w:AAA:43200:P.X=1,2,3,4,5,6,7,8,9,10; fire:d0:f:AAA/w40:1000; row:d0:AAA:P.X:960:5 | f=f,a=C.P.X | S02=10; S06=2.8; S11=3; beside S02:V-W40=0; S06:V-W40=EMPTY:FEW_FIRES; S11:V-KIND=EMPTY:FEW_FIRES |
| E23 | the side cuts (LONG, SHORT) and OWN, from each day's SIDE part (rules 9 and 15) | series:d10-d1:w:AAA:43200:P.X=1,2,3,4,5,6,7,8,9,10; side:d10:w10:LONG; side:d9:w9:SHORT; side:d8:w8:LONG; side:d7:w7:SHORT; side:d6:w6:LONG; side:d5:w5:SHORT; side:d4:w4:LONG; side:d3:w3:SHORT; side:d2:w2:LONG; side:d1:w1:SHORT; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:5; side:d0:f:SHORT | f=f,a=C.P.X | S02=10; S06=2.8; S11=3; beside S02:V-LONG=5; S02:V-SHORT=5; S06:V-LONG=2.6; S06:V-SHORT=3.6; S11:V-OWN=2 |
| E24 | AT MINUTE: the window's fire-second rows left aside move the fifth (rules 5 and 15) | fires:d10-d1:w:AAA:43230.5; vals:d10-d1:w:P.X=1,2,3,4,5,6,7,8,9,10; vals:d10-d1:w:P.X=101,102,103,104,105,106,107,108,109,110:own; fire:d0:f:AAA:1030.5; row:d0:AAA:P.X:1020:6; row:d0:AAA:P.X:1030.5:104.5:1030.5:0::f | f=f,a=C.P.X | S01=104.5; S06=102.8; S11=2; beside S01:V-MINUTE=6; S06:V-MINUTE=2.8; S11:V-MINUTE=3 |
| E25 | NZ5: 0 apart, the non-zero magnitudes in fifths, the minus kept: a negative value (rule 13) | series:d10-d1:w:AAA:43200:P.X=0,0,0,-1,-2,3,4,-5,6,0; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:-3 | f=f,a=C.P.X | S03=10; S04=7; S06=-1.2; S07=0; S11=1; beside S03:V-NZ5=10; S04:V-NZ5=6; S06:V-NZ5=2; S07:V-NZ5=3; S11:V-NZ5=-2 |
| E26 | NZ5: a value of 0 is 0 (none) (rule 13) | series:d10-d1:w:AAA:43200:P.X=0,0,0,-1,-2,3,4,-5,6,0; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:0 | f=f,a=C.P.X | S11=2; beside S11:V-NZ5=0 |
| E27 | a word axis: served with 3 words, its second word, the fire's word (rules 10, 12, 14) | series:d10-d1:w:AAA:43200:P.K=HOT,COLD,HOT,WARM,COLD,HOT,HOT,COLD,WARM,HOT; fire:d0:f:AAA:1000; row:d0:AAA:P.K:960:WARM | f=f,a=C.P.K,w=2 | S03=10; S04=3; S05=1; S06=EMPTY:WORD_AXIS; S10=HOT; S11=WARM |
| E28 | a word the window never showed (rule 14) | series:d10-d1:w:AAA:43200:P.K=HOT,COLD,HOT,WARM,COLD,HOT,HOT,COLD,WARM,HOT; fire:d0:f:AAA:1000; row:d0:AAA:P.K:960:MILD | f=f,a=C.P.K | S11=EMPTY:NOT_IN_WINDOW |
| E29 | a word axis with exactly 8 words: served (rule 10, the 8 words floor) | series:d10-d1:w:AAA:43200:P.K=ALPHA,BRAVO,CHARLIE,DELTA,ECHO,FOXTROT,GOLF,HOTEL,ALPHA,BRAVO; fire:d0:f:AAA:1000; row:d0:AAA:P.K:960:ECHO | f=f,a=C.P.K | S04=8; S05=1; S11=ECHO |
| E30 | a word axis with 9 words: refused (rule 10) | series:d10-d1:w:AAA:43200:P.K=ALPHA,BRAVO,CHARLIE,DELTA,ECHO,FOXTROT,GOLF,HOTEL,INDIA,ALPHA; fire:d0:f:AAA:1000; row:d0:AAA:P.K:960:ECHO | f=f,a=C.P.K | S04=9; S05=0; S11=EMPTY:NOT_SERVED |
| E31 | a word axis served from one fire in ten: the word law has no share floor (O7 A) (rule 10) | series:d10-d1:w:AAA:43200:P.K=HOT,-,-,-,-,-,-,-,-,-; fire:d0:f:AAA:1000; row:d0:AAA:P.K:960:HOT | f=f,a=C.P.K | S03=1; S05=1; S11=HOT |
| E32 | numbers and words in one window: MIXED, refused (rules 10 and 11) | series:d10-d1:w:AAA:43200:P.X=1,2,HOT,3,4,5,6,7,8,9; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:5 | f=f,a=C.P.X | S05=0; S06=EMPTY:MIXED; S11=EMPTY:NOT_SERVED |
| E33 | a reading absent on every window day (a producer new on D): the fires count, no value (rules 9 to 11) | series:d10-d1:w:AAA:43200:Q.Y=1,2,3,4,5,6,7,8,9,10; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:5 | f=f,a=C.P.X | S02=10; S03=0; S05=0; S06=EMPTY:NO_VALUE; S11=EMPTY:NOT_SERVED |
| E34 | FIFTHS is never an axis (rule 3) | fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:5; row:d0:AAA:FIFTHS.S01:960:2 | f=f,a=C.FIFTHS.S01 | S01=REFUSED |
| E35 | a TRUTH_ producer is never an axis (rule 3) | fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:5; row:d0:AAA:TRUTH_PATH.S01:960:2 | f=f,a=C.TRUTH_PATH.S01 | S01=REFUSED |
| E36 | a .positions_off name is never an axis (rule 3) | fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:5; row:d0:AAA:P.X.positions_off:960:2 | f=f,a=C.P.X.positions_off | S01=REFUSED |
| E37 | a LEVELS scale name (q1) is never an axis (rule 3) | fire:d0:f:AAA:1000; row:d0:AAA:LEVELS.A1.S01:960:-4; row:d0:AAA:LEVELS.A1.S01.q1:960:2 | f=f,a=C.LEVELS.A1.S01.q1 | S01=REFUSED |
| E38 | a LEVELS grade is an axis, read by name (rule 3) | fire:d0:f:AAA:1000; row:d0:AAA:LEVELS.A1.S01:960:-4; row:d0:AAA:LEVELS.A1.S01.q1:960:2 | f=f,a=C.LEVELS.A1.S01 | S01=-4; stamps S01:src=LEVELS:A1.S01:AAA:960 |
| E39 | the SIDE source is never an axis (rules 3 and 9) | fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:5; side:d0:f:LONG | f=f,a=C.SIDE.S01 | S01=REFUSED |
| E40 | a day without its SEAL is refused (rule 1) | noseal:d0; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:5 | f=f,a=C.P.X | S01=REFUSED |
| E41 | a window day without its SEAL is not a built day (rules 1 and 8) | series:d5-d1:w:AAA:43200:P.X=1,2,3,4,5; noseal:d3; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:3 | f=f,a=C.P.X | S02=4; flags S02=THIN; stamps S02:win=d5:d1:4 |
| E42 | repeated Y3 rows of one fire are one fire (rule 2) | fire:d1:w:AAA:43200; fire:d1:w:AAA:43200; row:d1:AAA:P.X:43200:5; fire:d0:f:AAA:1000; row:d0:AAA:P.X:960:5 | f=f,a=C.P.X | S02=1; flags S02=THIN; stamps S02:win=d1:d1:1 |

## 5. Test cases

- **T1, every case through the producer**: code/prove_L1_v1.py plants each case of registers/EDGES_L1_V1.tsv as built-day folders under a new root ($HOME/mnt/WDBLACK/judge_scratch/plants_L1_r<n>), runs prod_L1_v1.day(d0) and reads each target from its rows (READ, EDGE, WORD by name), every answer, flag, stamp and stated variant; an existing root is refused. Result: T1 L1: 54 cases, 116 targets: PASS (1.6 s; root plants_L1_r1; prove_L1_v1.py a4a731df38920b96, prod_L1_v1.py 756dce782a315f6b).
- **T2, the independent reading**: code/oracle_L1_v1.py b7a1d06cde0101ee, written from this card only (parse(plant), answer(P, setting row, at, coin)). Result: edges_check_v14.py --producer L1 --tag L1 --card ../registers/CARD_L1_V1.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES L1: 54 cases, 11 settings: PASS (0.2 s); the same on this edition.
- **Breaks**: 14 rules changed one at a time in the producer's source, recompiled in the prover's process (both lines where a rule lives in two): the time gate known_at (2 lines), the own-fire precedence, the minute end, the 60 percent floor, the 3 distinct floor, the interpolation, the 6-decimal rounding, the lower fifth at a cut (2 lines), the window before D (2 lines), the kind of a W30 fid, the NZ5 zero rule (2 lines), the 8 words law, OFF_ROSTER, the left-out producers. Result: BREAKS L1: 14 breaks: ALL CAUGHT (1 to 19 cases fail each).
- **T3, the real days**: every reading, cut and word of the 16 built days 6 to 21 Jul (job 8401, versions r4) against a recompute written apart: work_LYD/t3_L1_v2.py e286b89da40aa516 (6 to 13 Jul, job 8392) and t3_L1_v3.py b71801a95afa198e (14 to 21 Jul, job 8409): the fire list from Y3, every reading by a dense rule (all rows against all fires at once), every cut by this card's formula, every word by np.searchsorted, against the twin and the record. Result: 3,088 fires, 9,006,326 readings, 279,336 cut fields, 49,534,793 word cells: 0 differences. Beside: np.percentile differs from this card's formula on 17 cuts (its float index).
- **T4, stamps**: the health checks H01 (complete), H02 (no look-ahead), H03 (stamps, order, fid) and H10 (twin equals record) on every built day: PASS on the 16 days (HEALTH_<D>.tsv of each r4 version).
- **T5, same bytes**: the 48 parts of the 16 days (READ, EDGE, WORD) built in 3 to 5 separate runs (jobs 8380, 8381, 8391, 8399, 8401) have one text sha16 each; for example 12 Jul READ ae77de343ffe433f, EDGE 8e33b683d9df59a7, WORD 428708ad449331b9; 20 Jul READ d1ff152a38f43cc5, EDGE 63d018349fefd9d4, WORD a2ef2155166d6f87.
- **T6, the scale and the limits**: in part 1.

