# WORDS: the card (edition 5)

Edition 5 (5 Oct 2026, WD1 for the JUDGE lane, PAPER F258): edition 4 (CARD_WORDS_V4.md 038f54187b7a15f8) with the two names of the word rules that DEFINITIONS_OWED_20261005.md (bf5c67a0c8af4b52) gives and the owner ruled K (5 Oct 2026 08:50Z, OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100, ruling 5): codes() (its row 3; rule 29: built) and best_plan() (its row 2; rule 30: defined, UNDEFINED until a producer of the plans' nets per fire is carded, none is today), and the row CODES (codes() at each minute end and at a fire). No family is added: HYGIENE reads codes() and also s('filled'), which has no producer (WORD_FAMILIES_TO_RULE_V2.md row 15); BESTPLAN reads best_plan() (row 13); both are built after the owner's corrections of the word families. Every rule, case and answer of edition 4 stands. Built as prod_WORDS_v4.py, tested with oracle_WORDS_v4.py and prove_WORDS_v6.py on EDGES_WORDS_V5.tsv (169 cases: E1, E2 and E75 answer CODES too, REFUSED), settings SETTINGS_WORDS_V4.tsv. EDGES_WORDS_V4.tsv (b3aea2f7f011c451) is superseded: its T2 (job 6038) found 5 faults of the hand file (E1, E2, E75 without the CODES answer; E156, E157 one-letter words).

# WORDS: the card (edition 4, the text kept)

Edition 4 (5 Oct 2026, the JUDGE lane W2: WORDS edition 3, a draft on the SSD, not in the repo): edition 3 (CARD_WORDS_V3.md 5dd2db6fabe0377e) with rule 28 (OPEN K ruled A: a value its producer writes as a decimal string, as C4 and C7 do, is read as that decimal by raw(), v(), f(), fc(), g(), qc() and the scales, and as written by s()), and the families HOW-BIG (C7 S04 dial_15m) and CONTEXT-HOURS (C1 S19, S20; C4 S09 er_3h_signed), whose inputs passed at 03:00 (the JUDGE's review row of Q3: C4, C6, C7 PASS). Both families are also in E1_WHY_LABELS_V1 with the same rule texts (sha16 equal) and the same floors (E1_WHY_DIALS_V1.json: big_extreme 1.2, big_large 0.6, big_normal 0.3, context_hours_pct 1.0): OPEN E ruled one family each, read from E1_LABELS_V2. Every rule, case and answer of edition 3 stands; E1, E2 and E75 now answer every setting of SETTINGS_WORDS_V3 (REFUSED). Built as prod_WORDS_v3.py, tested with oracle_WORDS_v3.py and prove_WORDS_v4.py on EDGES_WORDS_V3.tsv (153 cases), all under ${DATA_DRIVE}/judge_scratch/words2_e3/va/ (code/ and registers/, beside links to the repo's files); the repo holds edition 2 only, so that its check (EDGES_WORDS_V2, CARD_WORDS_V3) still runs: edges_check_v14 takes the newest settings and reading, and publishing this edition makes it the current one.

Producer WORDS, the word machine: one producer that evaluates every word family of the owner's two rule tables, the families being settings rows, from its inputs' rows. Families of this edition: FUEL, PATH-FUEL (edition 1), BTC, EXTREME, PATH-BTCTURN (edition 2), HOW-BIG, CONTEXT-HOURS (edition 3). Status: defined, built and tested by the JUDGE lane W2 (5 Oct 2026, PAPER F258). Sources: registers/BRIEF_WORDS_V1.md; CARD_WORDS_V2.md; testbed/e1_market_weather/E1_LABELS_V2.tsv (header lines 1 and 2; the rows of FUEL, PATH-FUEL, BTC, EXTREME, PATH-BTCTURN), E1_WHY_LABELS_V1.tsv (header lines 1 to 3), E1_LABEL_DIALS_V2.json (liq_mild_usd, btc_all_day, trend_push_15m, context_hours_pct, extreme_6h, extreme_day), E1_MEASURES_V2.tsv (columns group, order, status, baseline, none_value, min_count, signed; 187b040cbbb3e0e9); SETTINGS_C1_V1.tsv (S16 to S21: old_names btc_15m to btc_day); SETTINGS_C4_V1.tsv (S09: er_3h_signed), SETTINGS_C7_V1.tsv (S04: dial_15m); E1_WHY_LABELS_V1.tsv and E1_WHY_DIALS_V1.json (HOW-BIG and CONTEXT-HOURS: the same rules and floors); SETTINGS_LEVELS_V2.tsv; registers/BASIC_NUMBERS_V1.tsv and each producer's SETTINGS old_names (the map of every input name); the JUDGE's NIGHT_LOG_20261004.md review rows (the producers passed). Old values and old code are never a source: code/labels_v4.py is not read.

## 1. Purpose and meaning

**What it is.** A word is the owner's name for the state of the market at a moment. A family is a list of rules (one row of the table each); its word is the label of the first rule that is true, read in the table's order; the last rule is 'else'. "A word = its fifth condition AND its floor; the fifth says 'high for now', the floor says 'a lot'" (E1_LABELS_V2 line 1). The machine reads the tables as data and gives each family's word at a moment from its inputs' values (their producers' rows) and their fifths (LEVELS). It adds nothing: every rule is the owner's text, every floor the owner's number.

**What it is used for.** The market's words at each minute and at a fire (FUEL: is forced flow running now; BTC: which way BTC is going over its six windows; EXTREME: is the move extreme), and apart from them the truth labels, for grading only, never at the fire (PATH-FUEL: when the fuel was gone; PATH-BTCTURN: when BTC turned).

**How to read it.**
- A word, or empty with its reason. Empty is never the else word: when an input the reading needs is empty, the word is empty with that input's reason.
- FUEL and PATH-FUEL: as edition 1 (CARD_WORDS_V2 part 1).
- BTC (the six windows btc_15m, btc_30m, btc_1h, btc_3h, btc_6h, btc_day, the group 'BTC direction'): BTC-UP-ALL = every window at fifth 4 or 5 (rising, in the top half of the 14 days' sizes) and BTC up 1.088475 percent or more since 00:00; BTC-DOWN-ALL = every window at fifth 2 or less (a fall is a negative fifth, so any fall counts, and so does a rise in the lowest quarter of the sizes: OPEN H) and BTC down 1.088475 percent or more since 00:00; BTC-BOUNCE = 15 min, 30 min and 1 h at 4 or more, 6 h and the day at 2 or less, up 0.3 percent or more in 15 min and down 1 percent or more over 6 h; BTC-PULLBACK the mirror; BTC-MIXED anything else. Read in this order.
- EXTREME: EXTREME-UP = every window at fifth 4 or 5, up 1.822085 percent or more over 6 h and 3.08223 percent or more since 00:00; EXTREME-DOWN the mirror at fifth 2 or less; NOT-EXTREME else.
- PATH-BTCTURN (a truth label): after BTC-UP-ALL at the fire, BTC-TURNED-DOWN-c = the first clock c (15, 30, ... 240 minutes after the fire's minute) at which the 15 min, 30 min and 1 h fifths are all 2 or less; after BTC-DOWN-ALL, BTC-TURNED-UP-c = the first clock at which all three are 4 or more; BTC-NO-TURN = no such word at the fire, or no turn within 240 minutes.
- HOW-BIG (the median roster coin's 15-minute high-low range, C7 S04, percent): EXTREME = 1.2 percent or more; LARGE = 0.6 or more; NORMAL = 0.3 or more; SMALL else. No fifth: the floors alone decide (raw() only).
- CONTEXT-HOURS: UPTREND-HOURS = BTC's 3 h and 6 h returns and the signed 3-hour efficiency ratio (C4 S09: how straight BTC's path was, signed by its net move) all at fifth 4 or 5, and BTC up 1 percent or more over 6 h; DOWNTREND-HOURS the mirror at fifth 2 or less and down 1 percent or more; RANGE-HOURS else. The ratio has no none value (E1_MEASURES_V2), so a 0 is classed by its size.
- Thin: a fifth needs a scale (2,016 values in the 14 days before, LEVELS). BTC's returns have no none value (E1_MEASURES_V2 none_value empty): a 0 is classed by its size like any value (fifth 2 when the cuts are above it), and with no scale every fifth of BTC is empty NOT_FILLED or FEW_VALUES.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)








**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings** (registers/SETTINGS_WORDS_V2.tsv): one row per family and one per rule, in the order the machine reads them (a family read by lab() above its reader). A family row gives the word; a rule row gives that rule's own value at the moment. Rows 1 to 9 and PLANTED are edition 1's (PLANTED now maps the six BTC names too).

| Setting | Kind | Rule (the owner's text, E1_LABELS_V2) | Metrics |
|---|---|---|---|
| FUEL, its 4 rules | family (word) | edition 1 | FUEL, nums_FUEL |
| PATH-FUEL, its 3 rules | family (truth label) | edition 1 | PATH-FUEL, nums_PATH-FUEL |
| BTC | family (word), 5 rules | the first true of the 5 below | BTC, nums_BTC |
| BTC/BTC-UP-ALL | rule 1 | min(g('BTC direction')) >= 4 and raw('btc_day') >= d('btc_all_day') | |
| BTC/BTC-DOWN-ALL | rule 2 | max(g('BTC direction')) <= 2 and raw('btc_day') <= -d('btc_all_day') | |
| BTC/BTC-BOUNCE | rule 3 | min([f('btc_15m'), f('btc_30m'), f('btc_1h')]) >= 4 and max([f('btc_6h'), f('btc_day')]) <= 2 and raw('btc_15m') >= d('trend_push_15m') and raw('btc_6h') <= -d('context_hours_pct') | |
| BTC/BTC-PULLBACK | rule 4 | max([f('btc_15m'), f('btc_30m'), f('btc_1h')]) <= 2 and min([f('btc_6h'), f('btc_day')]) >= 4 and raw('btc_15m') <= -d('trend_push_15m') and raw('btc_6h') >= d('context_hours_pct') | |
| BTC/BTC-MIXED | rule 5 | else | |
| EXTREME | family (word), 3 rules | the first true of the 3 below | EXTREME, nums_EXTREME |
| EXTREME/EXTREME-UP | rule 1 | min(g('BTC direction')) >= 4 and raw('btc_6h') >= d('extreme_6h') and raw('btc_day') >= d('extreme_day') | |
| EXTREME/EXTREME-DOWN | rule 2 | max(g('BTC direction')) <= 2 and raw('btc_6h') <= -d('extreme_6h') and raw('btc_day') <= -d('extreme_day') | |
| EXTREME/NOT-EXTREME | rule 3 | else | |
| PATH-BTCTURN | family (truth label), 3 rules | the first true of the 3 below | PATH-BTCTURN, nums_PATH-BTCTURN |
| PATH-BTCTURN/BTC-TURNED-DOWN-{c} | rule 1 | first_clock(lambda c: max([fc(c, 'btc_15m'), fc(c, 'btc_30m'), fc(c, 'btc_1h')]) <= 2) if lab('BTC') == 'BTC-UP-ALL' else None | |
| PATH-BTCTURN/BTC-TURNED-UP-{c} | rule 2 | first_clock(lambda c: min([fc(c, 'btc_15m'), fc(c, 'btc_30m'), fc(c, 'btc_1h')]) >= 4) if lab('BTC') == 'BTC-DOWN-ALL' else None | |
| PATH-BTCTURN/BTC-NO-TURN | rule 3 | else | |
| HOW-BIG | family (word), 4 rules | the first true of the 4 below | HOW-BIG, nums_HOW-BIG |
| HOW-BIG/EXTREME | rule 1 | raw('dial_15m') >= d('big_extreme') | |
| HOW-BIG/LARGE | rule 2 | raw('dial_15m') >= d('big_large') | |
| HOW-BIG/NORMAL | rule 3 | raw('dial_15m') >= d('big_normal') | |
| HOW-BIG/SMALL | rule 4 | else | |
| CONTEXT-HOURS | family (word), 3 rules | the first true of the 3 below | CONTEXT-HOURS, nums_CONTEXT-HOURS |
| CONTEXT-HOURS/UPTREND-HOURS | rule 1 | f('btc_3h') >= 4 and f('btc_6h') >= 4 and f('er_3h_signed') >= 4 and raw('btc_6h') >= d('context_hours_pct') | |
| CONTEXT-HOURS/DOWNTREND-HOURS | rule 2 | f('btc_3h') <= 2 and f('btc_6h') <= 2 and f('er_3h_signed') <= 2 and raw('btc_6h') <= -d('context_hours_pct') | |
| CONTEXT-HOURS/RANGE-HOURS | rule 3 | else | |
| CODES | value (edition 5, rule 29) | codes(): the fire's code strings (DEFINITIONS_OWED_20261005 row 3, ruled K) | CODES (nobody reads it yet: HYGIENE waits for filled) |
| PLANTED | the test family: its rules are planted by a case | (the case's rules) | none: no reader |

The floors (E1_LABEL_DIALS_V2.json, the owner's, never changed): btc_all_day 1.088475 percent, trend_push_15m 0.3, context_hours_pct 1.0, extreme_6h 1.822085, extreme_day 3.08223, big_extreme 1.2, big_large 0.6, big_normal 0.3 percent, liq_mild_usd 50,000 dollars.

**The families not added, and what each waits for** (the inputs mapped through BASIC_NUMBERS_V1.tsv and each producer's SETTINGS old_names; the producers passed are those of the JUDGE's review rows, 03:07 UTC):

| Family (table) | Waits for |
|---|---|
| ALTS | its 14-day minute scale: C2 S08 on 3 to 16 Sep needs every roster coin's book_ticker packs of 12 days (C2 reads C1's coin rows); not built tonight |
| POSITIONING (both), FLOW, STRETCH, REGIME, BOOKS | a fires-base fifth (LEVELS v2 rows E1.funding_z, E1.taker, E1.whale_net, E1.pos_6h, E1.disp_15m, E1.depth_thin_z have producer 'none yet': no source of the input at the fires of 14 days); REGIME also C5, BOOKS also D3; E1 S07 is ZERO_SPREAD all of 17 Sep |
| HEAT, PATH-HEAT | heat (C6 S07 is NO_INPUT: not wired to C7); dial_2h (C7 S07) is now readable (rule 28) |
| WHY-DRIVER (both), WHY-SCOPE (both) | dial_5m, dial_15m (C7, readable now: rule 28), depth (D3 and a fires base), liq_latch (no producer), disp_15m, part_up_1h, part_dn_1h (C5), side (no producer), the NEWS family (none) |
| HOW-FRESH (both) | side, up and own_newlow (no producer; OPEN F), ALARM-KIND |
| ALARM-KIND (both), REFIRE (both), TRIGGER, TREND | g_ret_60s, g_r60_sig, g_refire_n45, ff_same_coin_60m, g_band_official, g_trend: no producer names them |
| OURBOOK, CROWD, DAY, PACE | qc(): the as-of fifth over the same-side fires of the days before has no producer (DAY's v() input is Y2 S10); ff_open_n, crowd_30m_n, ff_fires_30m, ff_fires_60m have none |
| STREAK, SESSION, FUNDINGCLOCK, PERIOD, HYGIENE, MOVING, MKT-1D, MKT-7D, MKT-14D, MKTTURN, CONTEXT-DAYS (both), the six RESULT, two SIDEPAY, SIDETURN, LONGBOOK, SHORTBOOK | their inputs (ff_streak_failed_any, session, min_to_funding, period, filled (codes() is built: rule 29), move_range_1h_x7d, btc_chg_1d, 7d, 14d, res_*, gap_*, open_*) have no producer |
| EXIT, SHAPE, SEQUENCE, BESTPLAN, PATH-BTC | the outcome fifths q() and drift() (truth producers not passed), best_plan() (defined, rule 30: UNDEFINED until a producer of the plans' nets per fire is carded) |
| the 37 families of WORD_FAMILIES_TO_RULE_V2.md | the owner's corrections of their inputs' definitions (ruling 8), then their own launch |

**The scale and the limits** (T6, 17 Sep 2026, job 5053). The cuts of BTC's six returns from the 14 days before (20,160 values each, every minute present), percent: btc_15m 0.033013, 0.0744805, 0.149069; btc_30m 0.04715925, 0.106131, 0.21236525; btc_1h 0.06255875, 0.1482085, 0.296355; btc_3h 0.1053055, 0.2573115, 0.51602475; btc_6h 0.149868, 0.3595555, 0.71456325; btc_day 0.154163, 0.5125755, 1.21605875 (fifth 5 above the third). At the 1,440 minute ends BTC is BTC-MIXED 1,438 and BTC-UP-ALL 2; EXTREME is NOT-EXTREME 1,440; PATH-BTCTURN is BTC-NO-TURN 1,438 and BTC-TURNED-DOWN-c 2; FUEL and PATH-FUEL as edition 1 (FUEL-SOME 830, NO-FUEL 410, SHORT-SQUEEZE 141, LONG-FLUSH 59). At the 109 fires BTC-MIXED 108, BTC-UP-ALL 1, NOT-EXTREME 109, BTC-NO-TURN 108, BTC-TURNED-DOWN-c 1; at the 12 sample fires' windows ending at e BTC-MIXED 12, NOT-EXTREME 12. 17 Sep was a quiet BTC day: the rules' other branches are proven by the cases of part 4 only.

## 2. Inputs and outputs

**Inputs**, for a day D. A family row's inputs column (SETTINGS_WORDS_V2.tsv) maps each name it reads to a producer's setting ('btc_15m=C1.S16'); a name's value is that setting's row, its fifth LEVELS edition 2 on that setting's LEVELS row (rule 24).

| Name | Value, raw() | Fifth, f() and fc() | Days read |
|---|---|---|---|
| long_liq_60s, short_liq_60s | A1 S12, S13 (prod_A1_v1.py) | LEVELS v2 rows A1.S12, A1.S13 (SETTINGS_LEVELS_V2: minute end, 14 days, none 0, min_count 2,016) | as edition 1 |
| wave_min_15m | A4 S01 (prod_A4_v1.py) | the row made from E1_MEASURES_V2 wave_min_15m (minute end, 14 days, none 0, min_count 2,016, signed no) | as edition 1 |
| btc_15m, btc_30m, btc_1h, btc_3h, btc_6h, btc_day | C1 S16 to S21 (prod_C1_v1.py: BTC's mid return over 15 min, 30 min, 1 h, 3 h, 6 h and since 00:00 UTC, percent, a Decimal of 6 places; scope BTC, minute end) | the rows made from E1_MEASURES_V2 (minute end, 14 days, no none value, min_count 2,016, signed yes) | BTC, EXTREME: D; PATH-BTCTURN: D and D+1 (a clock after 24:00); the scales: D-14 to D (D+1's scale reads D-13 to D) |
| the groups | E1_MEASURES_V2.tsv column group: its ACTIVE rows in the order of the column order ('BTC direction' = btc_15m, btc_30m, btc_1h, btc_3h, btc_6h, btc_day) | | |
| dial_15m | C7 S04 (prod_C7_v1.py: the median roster coin's 15-minute high-low range, percent, written as a decimal string; market, minute end; flags BAD_ROW:<coin> for a counted coin's bad row) | none read (raw() only) | D |
| er_3h_signed | C4 S09 (prod_C4_v1.py: BTC's 3-hour efficiency ratio signed by its net move, a decimal string; scope BTC, minute end) | the row made from E1_MEASURES_V2 (minute end, 14 days, no none value, min_count 2,016, signed yes) | D; its scale D-14 to D-1 |
| a register column | the producer setting the family row maps it to (v(), s()) | qc(): the record 'qc:<P>.<S>' the caller hands in | the day of the moment |
| the floors and rules | E1_LABEL_DIALS_V2.json; E1_LABELS_V2.tsv, each rule checked against its sha16 in the settings; E1_MEASURES_V2.tsv against 187b040cbbb3e0e9 | | |
| at a fire e | each producer's at(e) rows of the windows ending at e ('<S>.fire_second_off', or the setting's own row for a fire-second setting) | with D's cuts | the day of e |

The inputs come as arguments (STEP2 skill 5): inputs = {'<P>': {d: (rows, manifest)} for each producer P a family maps, 'LEVELS': {d: ({'<P>.<S>': record, 'qc:<P>.<S>': record}, manifest)}, 'COLS': {column: {as_of_us: row}} (PLANTED's planted columns), 'at': {'<P>': (at() rows, manifest)}}; a record is LEVELS v2's lv_for(): (cuts or reason, few_off cuts, min_count_off cuts, counts, known_at). When inputs is None the machine calls A1, A4 and C1 (MODULES) and LEVELS v2's functions itself, only for the days and scales a reading asks. C1's history days may come from C1's own BTC job (prod_C1_v1._run with no roster, the job its day() runs for BTC whatever the roster, C1 rule 10): on 17 Sep its 20,160 BTC rows equal C1.day()'s (job 5040).

**Outputs**, per setting, for the market (MARKET):
- day(D): every family at the 1,440 minute ends m of D (00:00 to 23:59), every rule's value, the numbers ('<family>.nums') and the no-state word beside ('<family>.nostate_off'); a word family as of m; a truth label of a fire whose last full minute is m, evaluated at m + 240 min and as of it.
- at(e, coin): a word family at the last full minute of e, '<family>.fire_second_off' beside; a truth label empty HINDSIGHT; the market's words whatever coin is named.
- truth(e0, P): every truth label of the fire e0 at P (at or after e0; when not given m0 + 240 min).
- The row CODES (edition 5, rule 29): codes() at each of the 1,440 minute ends (day) and at the last full minute of a fire (at), with 'CODES.fire_second_off' beside (the windows ending at e, as of e); its value the list of the 14 code strings ('[222222 ---2--- --- -- -------- --------- --- ----- 11-------1 --- ----- ----- ------ ------]'); no reason but NOT_YET (rule 4).
- families= in each call: the families computed (default all); a family read by lab() is read when needed (rule 25).
- A row is (MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags). A word is a string: the owner's label, its clock filled in (BTC-TURNED-DOWN-15). A rule row's value is TRUE, FALSE or a clock. The numbers are a string (rule 11), a group's fifths as a list ('g:BTC direction=[4 4 4 4 4 5]').
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | WORDS (prod_WORDS_v2.py), A1, A4, C1, LEVELS v2, their readers and stamper, the settings files, each with sha16 |
| source | the two rule tables, the two dials files, E1_MEASURES_V2.tsv, and every file the inputs read for the days read, each with sha16 |
| as_of | m for a word at a minute end; e for the fire-second variant; for a truth label the moment P it is evaluated at |
| known_at | the latest known_at of the rows the reading read (a fifth's is LEVELS's: the later of its value's and its cuts'); when none is read, as_of |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s (A1's: a word is as fresh as its inputs) |
| stale | the stale of the empty input that stopped the reading; false when a word is given |
| empty_reason | none, or the reason |

- Beside, switched off: '<family>.nostate_off' (rule 5); '<family>.fire_second_off' (rule 18).
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, FEW_VALUES, NOT_FILLED, HINDSIGHT, NOT_YET, UNDEFINED, BOOK_HOLE, TOP_HOLE
- The first six are A1's, BOOK_HOLE C1's (a stale reason: no top of book standing within 30 s), TOP_HOLE C4's and C7's (a stale reason, C4 rule 4), BAD_INPUT also the machine's for a string that is no decimal (rule 28), FEW_VALUES and NOT_FILLED LEVELS's, passed on from the input that stopped the reading; HINDSIGHT, NOT_YET and UNDEFINED the machine's (edition 1).
- Flags: USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT, BAD_ROW
- These are A1's, passed on through A4 and LEVELS on the rows the reading read (C1's BTC rows carry none; C7's and C4's rows carry BAD_ROW:<coin> for a counted coin's bad row); an empty word carries none (A1 rule 10). WORDS adds no flag.

## 3. Where the information comes from, and how it is processed

**Source.** The owner's tables, read as data: E1_LABELS_V2.tsv (columns family, block, label, rule, definition, inputs, floors, minute) and E1_WHY_LABELS_V1.tsv (family, minute, label, rule, meaning); their floors E1_LABEL_DIALS_V2.json (key 'dials', each dial's 'value') and E1_WHY_DIALS_V1.json (each dial's 'value'). The inputs are their producers' rows: A1 (prod_A1_v1.py), A4 (prod_A4_v1.py), C1 (prod_C1_v1.py) and LEVELS edition 2 (prod_LEVELS_v2.py); the groups and each name's scale rulings from E1_MEASURES_V2.tsv. Never the old record, never the old labels code.

**Processing.** Each line is a requirement; its ruling is in brackets. The machine (1 to 12 and 1b), the clocks (13 to 16), the calls (17 to 22), edition 2's (23 to 27).

1. The families are settings rows. Each family row names its table and family and maps every name it reads (a measure or a register column) to a producer's setting ('btc_15m=C1.S16'); each rule row holds its order, its label and the sha16 of its text, and the floors it reads with their values. A rule missing from the table, a rule whose text differs from its sha16, a floor missing from the dials file or whose value differs from the settings stops the run: nothing is given (REFUSED) [brief section 2: the floors are the owner's numbers, never changed; A1 rule 15].
1b. The table of groups and LEVELS rows, E1_MEASURES_V2.tsv, is checked against its sha16 (187b040cbbb3e0e9) when the machine loads: a changed table stops the run, nothing is given (REFUSED) [as rule 1: a group's members and a name's scale rulings are the owner's rows; E75].
2. The dialect is the table's (E1_LABELS_V2 line 2, E1_WHY_LABELS_V1 line 2). A rule is an expression of Python's grammar limited to: and, or, not; the comparisons <, <=, ==, !=, >=, >, in, not in; + and -; numbers, strings, lists, tuples; 'x if c else y'; 'lambda c:' as the argument of first_clock; one generator inside sum, min or max; the functions of rule 3; str.count. The text 'else' is a rule that always holds. Anything else, a name the dialect does not define, a floor the dials file does not have, lab() of a family not above it, f() or fc() of a name the family row does not map or that has no LEVELS row (rule 24), raw() of a name not mapped, g() of a group not in E1_MEASURES_V2.tsv or with an ACTIVE member not mapped, v(), s() or qc() of a column neither mapped nor planted, q() or drift() of a column not planted, makes the family empty UNDEFINED at every moment, decided when the table is loaded, before any input is read.
3. The functions, each reading its row at the moment of the reading (rule 4):
   - f('m'): LEVELS edition 2's fifth of the setting m is mapped to (rule 24): 1 for the setting's none value (0 for A1 and A4; BTC's returns have none: OPEN I), else 2 to 5 for the quarters of the sizes, negative for a negative value [LEVELS rule 10; OPEN H].
   - raw('m'): the value of the setting m is mapped to (dollars, a count, a percent).
   - d('name'): the floor's value in the table's own dials file (E1_LABEL_DIALS_V2.json for E1_LABELS_V2, E1_WHY_DIALS_V1.json for E1_WHY_LABELS_V1).
   - lab('F'): the word given to family F at the same moment; in a truth label, F's word at the fire (rule 16).
   - g('group'): the list of the fifths of the group's members: the rows of E1_MEASURES_V2.tsv whose column group is the group and whose status is ACTIVE, in the order of the column order (OPEN G), each read through the setting the family row maps it to; a member whose fifth is empty dropped, its known_at, stale and flags with it [the dialect: NONE members dropped]; when every member is empty, empty with the first member's reason and stale. A planted group of PLANTED (group:) is read the same way.
   - v('col'), s('col'): the value of the row of the setting the family row maps the column to, at the moment, its known_at gated as every row (rule 4); at a fire, in the fire-second variant, that producer's row of the window ending at e (OPEN J). qc('col'): that row classed by LEVELS rule 10 with the as-of record 'qc:<P>.<S>' the caller hands in (the same-side fires of the days before: no producer gives it tonight, so no family reading qc() is added). A planted column of PLANTED ('*=COLS', not mapped) is read as edition 1 read it.
   - q('col'): the outcome fifth of the fire (hindsight): the column's row of the fire.
   - fc(c, 'm'): the fifth of measure m at clock c (hindsight, rule 14); drift(c, 'group'): the group's drift row at clock c (hindsight).
   - first_clock(cond): rule 15.
   - abs, min, max, sum: as Python; a list's members are read left to right.
   - codes(): rule 29 (edition 5). best_plan(): rule 30 (edition 5).
   - own_newlow(c, n), and the names side, up and c of E1_WHY_LABELS_V1: UNDEFINED until their producers are carded (OPEN F).
4. The moment of the reading: a word at a minute end m reads the rows of m; at a fire it reads the rows of the last full minute (A1 rule 12), and its variant the rows of the windows ending at e; a truth label reads the fire's rows and the clocks. A row whose known_at is after the moment P the family is evaluated at is never read: the reading stops, NOT_YET.
5. The order and the empty law: a rule is read left to right, the Python way: the part after 'and' only when the part before holds, after 'or' only when it does not, 'x if c else y' reads c first. When the reading meets an empty input (a value, a fifth, a word read by lab(), a row at a clock), it stops: the family's word is empty with that input's reason and stale [the JUDGE, PAPER F258: a word whose input is empty is empty with the input's reason; OPEN A]. Beside, switched off, '.nostate_off': the table header's no-state law ("a missing fifth fails every comparison"): an empty input is a missing value that fails every comparison (== and != too), a list holding one has a missing max, min, sum and abs, and the reading goes on to the else word; lab() reads the other family's '.nostate_off' word.
6. First true: the rules are read in the table's order; the word is the label of the first rule that holds; a rule holds when its value is neither False nor None (True, a clock); 'else' always holds [E1_LABELS_V2 line 1; OPEN B].
7. A label with '{c}' takes the rule's value: FUEL-GONE-{c} with the clock 15 is FUEL-GONE-15.
8. Comparisons are exact: the values and the floors as decimals (A1's dollars are whole; the floor 50000.0 of the dials file is 50,000; C1's returns are Decimals of 6 places and the floor 1.088475 is that decimal), a fifth an integer [A1 rule 2].
9. At a floor: '>=' holds at the floor exactly: 50,000 dollars is at least liq_mild_usd; 49,999 is not.
10. At a cut: the fifth is LEVELS's, and a value exactly at a cut falls in the lower fifth [LEVELS rule 10, OPEN E]: a value exactly at the middle cut is fifth 3, so not '>= 4'; a value exactly at cut 1 is fifth 2, so '<= 2'.
11. The numbers of a word ('<family>.nums'): every input the reading read, once each, in the order first read, written 'fn:args=value' and separated by one space (f:short_liq_60s=5 raw:short_liq_60s=60000 d:liq_mild_usd=50000); a list as [a b]; empty, with the word's reason, when the word is empty [REST_CLASSES_V1 W1; E1_WHY_LABELS_V1 line 3: every word is written with its numbers].
12. The rule rows ('<family>/<label>'): each rule read alone at the moment, not in the order: TRUE, FALSE, a clock, or empty with the reason where its own reading stops (rule 5).

The clocks:

13. Hindsight: a family is a truth label when one of its rules calls q(), fc() or drift(), or lab() of a truth label. A truth label is never a word at the fire: at(e) gives it, and each of its rule rows, empty HINDSIGHT without reading any input; only day() and truth() evaluate it, at a moment after the fire [brief section 1: a rule that reads hindsight is a truth label, never a word at the fire]. FUEL, BTC and EXTREME are words; PATH-FUEL and PATH-BTCTURN are truth labels (fc).
14. A clock: c is 15, 30, 45, ... 240 minutes, 16 clocks [E1_LABELS_V2 PATH-FUEL: "the first clock (15, 30, ... 240)"]. The fire's minute m0 is its last full minute end (A1 rule 12; m0 = e0 for a fire exactly at a minute end). Clock c is the minute end m0 + c min; fc(c, 'm') is LEVELS's fifth of m's minute-end row at m0 + c min, with the cuts of the UTC day of m0 + c min [LEVELS rule 11; OPEN D].
15. Never past the moment: a truth label evaluated at P reads clock c only when m0 + c min is at or before P, and a row only when its known_at is at or before P. first_clock(cond) reads the clocks in order, 15 first: at a clock not yet passed at P the reading stops, NOT_YET; where cond's reading stops on an empty input, the word is empty (rule 5); the first clock where cond holds is the value; when all 16 have passed and none holds, the value is None (the rule does not hold).
16. lab('FUEL') (and lab('BTC')) in a truth label is that family's word at the fire: FUEL at m0, the row day() gives at m0 and at() gives at the fire.

The calls:

17. day(D): every family at the 1,440 minute ends m of D: a word family evaluated at P = m; a truth label for a fire whose last full minute is m, evaluated at P = m + 240 min and as of P (OPEN C); the clocks after 24:00 read D+1's rows and D+1's cuts.
18. at(e, coin): a word family at the last full minute m_r of e: the same function on the same rows as day() at m_r, so the two cannot disagree; beside, switched off, '.fire_second_off': the family read on the windows ending at e (each mapped producer's row of the window ending at e: its '.fire_second_off' row, or its own row for a fire-second setting; their fifths with the cuts of D, LEVELS rule 11), as of e; a truth label empty HINDSIGHT (rule 13). The market's words whatever coin is named.
19. truth(e0, P): every truth label of the fire e0 at P; P before e0 is refused (an error); when P is not given, m0 + 240 min.
20. Stamps: known_at the latest known_at of the rows read, as_of as in rules 17 to 19; stale and flags as part 2 (an empty word carries no flag; a word carries the flags of every row it read) [A1 rule 10]; the 8 stamps through A1's stamper, which refuses a value beside a reason and a known_at after as_of.
21. A changed input file stops the run (A1 rule 15), and so does a changed rule or floor (rule 1): REFUSED, nothing given.
22. The same inputs give the same rows: no clock, no randomness, no file written.
23. PLANTED, the test family: its rules, floors, groups and extra names ('map:<name>:<P>.<S>') come from the case; its planted columns ('*=COLS') are read as edition 1 read them; 'cols:off' takes them away. It is loaded only when a case plants it; it has no reader.
24. The LEVELS row of a mapped name: SETTINGS_LEVELS_V2.tsv's row '<P>.<S>' when it has one (A1.S12, A1.S13); else one made from the name's E1_MEASURES_V2 row when that row is ACTIVE with baseline minutes or fires: base minute end (minutes) or fires (fires), 14 days, its none_value (empty: no none class), min_count and signed; else none (a register column: no fifth, so f() and fc() of it are UNDEFINED). A day's scale is LEVELS v2's levels_of() and lv_for() on the setting's rows of the 14 days before (rule 1 of LEVELS: D-14 to D-1), a fifth its class_row() [LEVELS v2 rules 1 to 13; edition 1's A4.S01 row is now made the same way, with the same fields]. A fires base needs the input's value at each fire of the 14 days (LEVELS rule 18); the machine has no such source, so a family reading a fires-base fifth is not added (part 1).
25. families= names the families a call computes; the default is every family of the settings; a family read by lab() is read when needed, named or not; a family's rows are the same whichever others are named.
26. With no inputs the machine calls an input producer itself, only that of a row or scale a reading asks for (A1, A4 and C1: their day() and at()), never the old record.
28. A value its producer writes as a decimal string (C4 and C7 write '0.995033', '1') is read as that decimal by raw(), v(), f(), fc(), g() and qc() and in the scales of LEVELS; a string that is no finite decimal is no number: empty BAD_INPUT, its stale kept; s() reads the row as written [OPEN K, A: C4 and C7 cards; LEVELS v2's functions and the comparisons take numbers].
27. The order of the families is the settings'; a truth label stands below every family its lab() reads (PATH-FUEL below FUEL, PATH-BTCTURN below BTC), so lab() of a family not above is UNDEFINED (rule 2).

Edition 5's rules:

29. codes() [DEFINITIONS_OWED_20261005 row 3, ruled K, ruling 5: "The fire's code strings, one per E1 group, one character per ACTIVE measure: its fifth 1 to 5 from LEVELS (passed), '-' when empty, so L:84 counts the absent fifths as written (its 10 is the owner's)"]:
   a. The groups: every group of E1_MEASURES_V2.tsv (column group), in the order of each group's first row in the table [OPEN N, A]; 14 today: BTC direction, BTC trend quality, BTC stretch, BTC volatility, Market volatility, Breadth, Alts vs BTC, Dispersion / regime, Liquidations, Whale flow, Taker flow, Funding / basis, Liquidity, Our alarms.
   b. The members of a group: its ACTIVE rows in the order of the column order (rule 3); 78 today.
   c. A member's character: when the row CODES maps it to a producer setting with a LEVELS row (rule 24), its fifth read as f() reads it (rule 3: LEVELS's class_row on the row of the moment and the cuts of the day of the minute; at a fire, in the fire-second variant, the window ending at e), written by its size, 1 to 5 (a fifth -3 is written 3) [OPEN O, A]; '-' when that fifth is empty (an empty value, FEW_VALUES, NOT_FILLED, any reason) or the row CODES does not map the member [OPEN L, A].
   d. An empty fifth never stops the reading: the dash is the value (the empty law of rule 5 does not apply to it, nor the no-state law); a row known after the moment stops it, NOT_YET (rule 4).
   e. The value: the list of the strings, written as rule 11 writes a list ('[222222 ---2--- ...]'); its numbers 'codes=[...]'; known_at the latest known_at of every member row read (a dash's row too); the flags those of the members with a fifth (rule 20).
   f. codes() takes no argument (with one it is UNDEFINED, rule 2) and reads the map of the row CODES, whoever calls it, never the calling family's.
   g. The row CODES: codes() at the 1,440 minute ends of D (day) and at the last full minute of a fire (at), with CODES.fire_second_off beside (rule 18); computed when families= is not given or names CODES (rule 25). Its map (SETTINGS_WORDS_V4): long_liq_60s A1 S12, short_liq_60s A1 S13, wave_min_15m A4 S01, btc_15m to btc_day C1 S16 to S21, er_3h_signed C4 S09: the names whose 14-day scales WORDS reads today. dial_15m is a dash (its scale is not among WORDS's inputs: HOW-BIG reads its raw value only); every other member waits for its producer and its scale.
30. best_plan() [DEFINITIONS_OWED_20261005 row 2, ruled K: "The name of the fixed plan with the highest net on this fire, empty when no plan nets above 0 (L:70's own words); built once a producer of the plans' nets per fire (FIRE_PLANS) is carded: none is today"]: defined so; a rule that calls it is UNDEFINED at every moment (rule 2) until a producer of the plans' nets per fire is carded and the family row maps it; when built it reads hindsight (rule 13).

**Open choices**, the recommended first, ruled by the JUDGE (4 Oct 2026, PAPER F258), each kept beside the others:
- OPEN A, the empty law: A. the reading stops at the first empty input it meets in its order (rule 5), so a word decided before an empty input is given (LONG-FLUSH when only the wave's fifth is empty); B. the word is empty when any input the family names is empty, whatever the order; C. the table header's no-state law: an empty input fails every comparison, so the else word is given. Ruled A. C is carried beside ('.nostate_off'); B is written here. A and B differ only where a later rule's input is empty and an earlier rule holds (on the standard days: a missing scale, FEW_VALUES or NOT_FILLED).
- OPEN B, a rule's truth: A. a rule holds when its value is neither False nor None; B. Python's truth (a value 0 would not hold). Ruled A. No rule of FUEL or PATH-FUEL gives 0: a clock is 15 to 240.
- OPEN C, PATH-FUEL in day(): A. at each minute end m, the label of a fire at m, evaluated at m + 240 min and as of it; B. at each minute end m, the label of the fire at m - 240 min, evaluated at m. Ruled A: a row stands for its fire minute and its stamp says when it is known.
- OPEN D, the cuts at a clock: A. the cuts of the UTC day of the clock (LEVELS rule 11); B. the cuts of the fire's day. Ruled A: one fifth per minute whoever reads it. Case N4 is where they differ.
- OPEN E, a family in both tables (WHY-DRIVER has 12 rows in E1_LABELS_V2 and 13 in E1_WHY_LABELS_V1): the family row names its table; ruled family by family when it is added; the machine never merges two tables. Not used by FUEL, PATH-FUEL, BTC, EXTREME or PATH-BTCTURN.
- OPEN F, the names without a definition the machine can follow (best_plan(), codes()) or without a producer of their inputs (own_newlow, side, up, the minute c of E1_WHY_LABELS_V1): UNDEFINED until the owner defines them. Not used by FUEL, PATH-FUEL, BTC, EXTREME or PATH-BTCTURN. Edition 5: the owner defined both names (ruling 5): codes() is rule 29, best_plan() rule 30; own_newlow, side and up are carded by the JUDGE lane WI (CARD_NEWLOW_V1, CARD_SIDE_V4) and join with their families.

Edition 2's open choices, the recommended first, ruled by the JUDGE lane W2 (5 Oct 2026, PAPER F258):
- OPEN G, a group's members: A. the group's ACTIVE rows of E1_MEASURES_V2.tsv, in the order of the column order; B. every row of the group, a row with no fifth (WORD, NO-READING, DROPPED-DUPLICATE-OF) empty and dropped by g(). Ruled A: the table's header says "ACTIVE has a fifth". They differ where a row that is not ACTIVE is not mapped: B makes the group UNDEFINED (E64; the break group_all).
- OPEN H, the owner's '<= 2' and '>= 4' on a signed measure: A. LEVELS's fifth, as edition 1 ruled (the sign kept: a fall of any size is -2 to -5, so it is at most 2; a rise in the lowest quarter of the sizes is 2, so it counts as at most 2 too); B. a 1 to 5 scale over the signed values (1 the deepest fall), which the owner's dialect line ("the fifth, 1..5") may mean but no record defines. Ruled A (no record defines B; the floors in real units carry the size: BTC-DOWN-ALL needs the day down 1.088475 percent). E82 is where they differ; B is not built.
- OPEN I, a 0 of a measure with no none value: A. classed by its size (LEVELS v2 rule 6), so 0 is fifth 2 under a scale and empty without one; B. fifth 1 as for the dollars. Ruled A (E1_MEASURES_V2: none_value empty for BTC's returns). E84, E90.
- OPEN J, a mapped register column at a fire: A. in the fire-second variant the producer's row of the window ending at e, as raw() reads it; B. the last full minute's row in both (edition 1's reading note G5). Ruled A for a mapped column (its producer has that row); B stays for a planted column. E73.
- OPEN K, a value its producer writes as a decimal string (C4 and C7 write '0.995033'): A. read as that decimal by raw(), v(), f(), fc(), g() and the scales, and as written by s(); B. as written, so a comparison with a floor cannot run. Ruled A (edition 3, rule 28): it is what HOW-BIG and CONTEXT-HOURS need; E110 to E113, the breaks decimal_raw and decimal_s.
- OPEN E for HOW-BIG and CONTEXT-HOURS: the rows of E1_WHY_LABELS_V1 have the same rule texts (sha16 fb2b3abd12bacee0, 513bdaef472a6e40, cfa899648069f420; 7d4b3362e032a58e, 7dfa7a3762a3a1c1) and E1_WHY_DIALS_V1.json the same floors: A. one family each, read from E1_LABELS_V2; B. two families of the same name (the machine keys a family by its name, so B needs a second name). Ruled A.

Edition 5's open choices, the recommended first (WD1 for the JUDGE lane, 5 Oct 2026, PAPER F258; built as A, for the JUDGE to rule):
- OPEN L, an ACTIVE member the row CODES does not map: A. a dash (absent), so L:84 counts it, as the ruled text says ("'-' when empty ... counts the absent fifths"); B. codes() UNDEFINED until every ACTIVE member is mapped. A: under B HYGIENE could never be read while 68 of the 78 members wait. E155 to E157 are where they differ.
- OPEN M, best_plan() when no plan nets above 0: A. the ruled text, empty (no name); B. 'SKIP' (E1_LABELS_V2 line 70: "SKIP when none is positive"), so the word is BEST-SKIP. Not built today: put to the owner when a plans producer is carded.
- OPEN N, the order of the groups: A. each group's first row in E1_MEASURES_V2.tsv; B. by name. They differ in CODES's value and the numbers only (E155, E163); the count of dashes is the same.
- OPEN O, a negative fifth's character: A. its size (-3 written 3: "its fifth 1 to 5"); B. a sign mark. A: a '-' for the sign would count a fall as an absent digit in L:84 (E158).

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

**Edition 2's rows plant** (the grammar in oracle_WORDS_v2.py's docstring): every minute end of D and D+1 also holds 0 for the six BTC returns btc_15m, btc_30m, btc_1h, btc_3h, btc_6h and btc_day (known at its minute end, no flag); any other mapped name has no row but the planted ones; the cuts of every name but edition 1's three are 0.1, 0.3, 0.6 unless planted, and the as-of cuts of qc() too, known at the day's 00:00; new items: map:<name>:<P>.<S> (an extra name of PLANTED), cols:off (PLANTED without its planted columns), qcuts:<name>:... (the as-of cuts), measures:changed (a copy of E1_MEASURES_V2.tsv with the orders of btc_15m and btc_30m swapped); BOOK_HOLE is a stale reason like TRADES_HOLE. Seconds are from m; a fifth is written as LEVELS gives it (-5 to 5).

**Edition 2, the machine: an input case of C1, the groups, the register columns, the clock check alone, the measures table (rows):**

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| N1h | input empty, NO_FILE (C1) | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day empty NO_FILE | BTC=EMPTY:NO_FILE; BTC:stale=false |
| E59 | g(): the members of a group from E1_MEASURES_V2, in its order column | LOW: min(g('BTC direction')) <= -5; NOT_LOW: else; btc_15m 0.1; btc_30m 0.2; btc_1h -0.4; btc_3h 0.7; btc_6h 0.05; btc_day -1.5 | PLANTED=LOW; PLANTED:known_at=0,nums=g:BTC direction=[2 3 -4 5 2 -5] |
| E60 | g(): an empty member dropped, its reason and stale with it | ALL_UP: min(g('BTC direction')) >= 4; NOT_ALL: else; btc_15m 0.4; btc_30m 0.4; btc_1h 0.4; btc_3h empty BOOK_HOLE; btc_6h 0.4; btc_day 0.4 | PLANTED=ALL_UP; PLANTED:stale=false,nums=g:BTC direction=[4 4 4 4 4] |
| E61 | g(): every member empty | ALL_UP: min(g('BTC direction')) >= 4; NOT_ALL: else; btc_15m empty BOOK_HOLE; btc_30m empty BOOK_HOLE; btc_1h empty BOOK_HOLE; btc_3h empty BOOK_HOLE; btc_6h empty BOOK_HOLE; btc_day empty BOOK_HOLE | PLANTED=EMPTY:BOOK_HOLE; PLANTED:stale=true; PLANTED:beside, no-state=NOT_ALL |
| E62 | g(): a group not in E1_MEASURES_V2 | X: max(g('No such group')) >= 4; NONE: else | PLANTED=EMPTY:UNDEFINED |
| E63 | g(): a group with a member not mapped | X: max(g('Alts vs BTC')) >= 4; NONE: else | PLANTED=EMPTY:UNDEFINED |
| E64 | g(): a row of the group that is not ACTIVE is no member | whale_net mapped to B1.S15; whale_net_1000t mapped to B1.S16; whale_flow mapped to B1.S17; FLOWING: max(g('Whale flow')) >= 4; STILL: else; whale_net 0.2; whale_net_1000t -0.1; whale_flow 0.5 | PLANTED=FLOWING; PLANTED:nums=g:Whale flow=[3 -2 4] |
| E65 | v(): a register column mapped to a producer setting | min_to_next mapped to Z1.S01; SOON: v('min_to_next') <= 30; LATER: else; min_to_next 30 | PLANTED=SOON; PLANTED:known_at=0,nums=v:min_to_next=30 |
| E66 | v(): the mapped row known after the moment | min_to_next mapped to Z1.S01; SOON: v('min_to_next') <= 30; LATER: else; min_to_next 30 known at +1 | PLANTED=EMPTY:NOT_YET |
| E67 | v(): the mapped row empty | min_to_next mapped to Z1.S01; SOON: v('min_to_next') <= 30; LATER: else; min_to_next empty NO_FILE | PLANTED=EMPTY:NO_FILE; PLANTED:stale=false; PLANTED:beside, no-state=LATER |
| E68 | s(): a string column mapped | next_kind mapped to Z1.S02; CPI_NEXT: s('next_kind') == 'CPI'; OTHER: else; next_kind CPI | PLANTED=CPI_NEXT; PLANTED:nums=s:next_kind=CPI |
| E69 | qc(): the as-of fifth of a mapped column | funding_persist_h mapped to E1.S08; LONG_RUN: qc('funding_persist_h') >= 4; SHORT_RUN: else; funding_persist_h 7; the as-of cuts of funding_persist_h 2, 4, 6 | PLANTED=LONG_RUN; PLANTED:nums=qc:funding_persist_h=5 |
| E70 | qc(): a value exactly at cut 2 | funding_persist_h mapped to E1.S08; LONG_RUN: qc('funding_persist_h') >= 4; SHORT_RUN: else; funding_persist_h 4; the as-of cuts of funding_persist_h 2, 4, 6 | PLANTED=SHORT_RUN; PLANTED:nums=qc:funding_persist_h=3 |
| E71 | qc(): its as-of scale empty | funding_persist_h mapped to E1.S08; LONG_RUN: qc('funding_persist_h') >= 4; SHORT_RUN: else; funding_persist_h 7; the as-of cuts of funding_persist_h FEW_VALUES | PLANTED=EMPTY:FEW_VALUES; PLANTED:stale=false; PLANTED:beside, no-state=SHORT_RUN |
| E72 | a column not mapped and no planted columns | no planted columns; SOON: v('min_to_next') <= 30; LATER: else | PLANTED=EMPTY:UNDEFINED |
| E73 | at a fire: a mapped column read on its window ending at e beside | min_to_next mapped to Z1.S01; SOON: v('min_to_next') <= 29; LATER: else; min_to_next 30; min_to_next 29 in the window ending at the fire; read at fire+30 | PLANTED=LATER; PLANTED:known_at=0; PLANTED:beside, the fire second=SOON |
| E74 | the clock check alone: clock rows known before their minute end | short_liq_60s 60000; short_liq_60s 0 known at +840 at minute 15; wave_min_15m 0 known at +840 at minute 15; read at truth+899 | PATH-FUEL=EMPTY:NOT_YET; PATH-FUEL:known_at=0 |
| E75 | a changed measures table | the measures table changed | every setting REFUSED |

**BTC's own cases (rows):** the six returns 0 at every minute end unless planted, their cuts 0.1, 0.3, 0.6 percent unless planted.

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E76 | BTC-UP-ALL: six windows at fifth 4 or 5, btc_day exactly at the floor | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.088475 | BTC=BTC_UP_ALL; BTC/BTC-UP-ALL=TRUE; BTC/BTC-DOWN-ALL=FALSE; BTC/BTC-BOUNCE=FALSE; BTC/BTC-PULLBACK=FALSE; BTC/BTC-MIXED=TRUE; BTC:known_at=0,stale=false,nums=g:BTC direction=[4 4 4 4 4 5] raw:btc_day=1.088475 d:btc_all_day=1.088475 |
| E77 | BTC-UP-ALL: btc_day just under the floor | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.088474 | BTC=BTC_MIXED; BTC/BTC-UP-ALL=FALSE; BTC:nums=g:BTC direction=[4 4 4 4 4 5] raw:btc_day=1.088474 d:btc_all_day=1.088475 f:btc_15m=4 f:btc_30m=4 f:btc_1h=4 f:btc_6h=4 f:btc_day=5 |
| E78 | BTC-UP-ALL: a window exactly at the middle cut | btc_15m 0.31; btc_30m 0.31; btc_1h 0.3; btc_3h 0.31; btc_6h 0.31; btc_day 1.2 | BTC=BTC_MIXED; BTC/BTC-UP-ALL=FALSE |
| E79 | BTC-UP-ALL: the window just above the middle cut | btc_15m 0.31; btc_30m 0.31; btc_1h 0.300001; btc_3h 0.31; btc_6h 0.31; btc_day 1.2 | BTC=BTC_UP_ALL; BTC/BTC-UP-ALL=TRUE |
| E80 | BTC-DOWN-ALL: six windows falling, btc_day exactly at minus the floor | btc_15m -0.31; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -0.31; btc_day -1.088475 | BTC=BTC_DOWN_ALL; BTC/BTC-UP-ALL=FALSE; BTC/BTC-DOWN-ALL=TRUE; BTC/BTC-BOUNCE=FALSE; BTC/BTC-PULLBACK=FALSE; BTC/BTC-MIXED=TRUE; BTC:nums=g:BTC direction=[-4 -4 -4 -4 -4 -5] raw:btc_day=-1.088475 d:btc_all_day=1.088475 |
| E81 | BTC-DOWN-ALL: btc_day just inside minus the floor | btc_15m -0.31; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -0.31; btc_day -1.088474 | BTC=BTC_MIXED; BTC/BTC-DOWN-ALL=FALSE |
| E82 | BTC-DOWN-ALL: a small rise is fifth 2, so at most 2 | btc_15m 0.05; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -0.31; btc_day -1.2 | BTC=BTC_DOWN_ALL; BTC/BTC-DOWN-ALL=TRUE; BTC:nums=g:BTC direction=[2 -4 -4 -4 -4 -5] raw:btc_day=-1.2 d:btc_all_day=1.088475 |
| E83 | BTC-DOWN-ALL: a window at fifth 3 | btc_15m 0.2; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -0.31; btc_day -1.2 | BTC=BTC_MIXED; BTC/BTC-DOWN-ALL=FALSE |
| E84 | BTC-BOUNCE at its two floors | the cuts of btc_15m 0.05, 0.1, 0.2; btc_15m 0.3; btc_30m 0.31; btc_1h 0.31; btc_3h 0; btc_6h -1.0; btc_day -0.5 | BTC=BTC_BOUNCE; BTC/BTC-UP-ALL=FALSE; BTC/BTC-DOWN-ALL=FALSE; BTC/BTC-BOUNCE=TRUE; BTC/BTC-PULLBACK=FALSE; BTC/BTC-MIXED=TRUE; BTC:nums=g:BTC direction=[5 4 4 2 -5 -4] f:btc_15m=5 f:btc_30m=4 f:btc_1h=4 f:btc_6h=-5 f:btc_day=-4 raw:btc_15m=0.3 d:trend_push_15m=0.3 raw:btc_6h=-1 d:context_hours_pct=1 |
| E85 | BTC-BOUNCE: btc_15m just under the push floor | the cuts of btc_15m 0.05, 0.1, 0.2; btc_15m 0.299999; btc_30m 0.31; btc_1h 0.31; btc_3h 0; btc_6h -1.0; btc_day -0.5 | BTC=BTC_MIXED; BTC/BTC-BOUNCE=FALSE |
| E86 | BTC-BOUNCE: btc_6h just inside minus the hours floor | the cuts of btc_15m 0.05, 0.1, 0.2; btc_15m 0.3; btc_30m 0.31; btc_1h 0.31; btc_3h 0; btc_6h -0.999999; btc_day -0.5 | BTC=BTC_MIXED; BTC/BTC-BOUNCE=FALSE |
| E87 | BTC-PULLBACK at its two floors | the cuts of btc_15m 0.05, 0.1, 0.2; btc_15m -0.3; btc_30m -0.31; btc_1h -0.31; btc_3h 0; btc_6h 1.0; btc_day 0.5 | BTC=BTC_PULLBACK; BTC/BTC-PULLBACK=TRUE |
| E88 | BTC-PULLBACK: btc_15m just inside minus the push floor | the cuts of btc_15m 0.05, 0.1, 0.2; btc_15m -0.299999; btc_30m -0.31; btc_1h -0.31; btc_3h 0; btc_6h 1.0; btc_day 0.5 | BTC=BTC_MIXED; BTC/BTC-PULLBACK=FALSE |
| E89 | an empty member: g() drops it, raw() of it stops the reading | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day empty BOOK_HOLE | BTC=EMPTY:BOOK_HOLE; BTC/BTC-UP-ALL=EMPTY:BOOK_HOLE; BTC/BTC-DOWN-ALL=FALSE; BTC/BTC-BOUNCE=EMPTY:BOOK_HOLE; BTC/BTC-PULLBACK=FALSE; BTC/BTC-MIXED=TRUE; BTC:known_at=0,stale=true; BTC:beside, no-state=BTC_MIXED |
| E90 | the scales not filled: every member's fifth empty | the cuts of btc_15m NOT_FILLED; the cuts of btc_30m NOT_FILLED; the cuts of btc_1h NOT_FILLED; the cuts of btc_3h NOT_FILLED; the cuts of btc_6h NOT_FILLED; the cuts of btc_day NOT_FILLED | BTC=EMPTY:NOT_FILLED; BTC:stale=false; BTC:beside, no-state=BTC_MIXED |
| E91 | at a fire: the last full minute, the windows ending at e beside | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; btc_15m 0.05 in the window ending at the fire; read at fire+30 | BTC=BTC_UP_ALL; BTC:known_at=0; BTC:beside, the fire second=BTC_MIXED |

**EXTREME's own cases (rows):**

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E92 | EXTREME-UP at both floors | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 1.822085; btc_day 3.08223 | EXTREME=EXTREME_UP; EXTREME/EXTREME-UP=TRUE; EXTREME/EXTREME-DOWN=FALSE; EXTREME/NOT-EXTREME=TRUE; EXTREME:known_at=0,stale=false,nums=g:BTC direction=[4 4 4 4 5 5] raw:btc_6h=1.822085 d:extreme_6h=1.822085 raw:btc_day=3.08223 d:extreme_day=3.08223 |
| E93 | EXTREME-UP: btc_6h just under its floor | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 1.822084; btc_day 3.08223 | EXTREME=NOT_EXTREME; EXTREME/EXTREME-UP=FALSE |
| E94 | EXTREME-UP: btc_day just under its floor | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 1.822085; btc_day 3.082229 | EXTREME=NOT_EXTREME; EXTREME/EXTREME-UP=FALSE |
| E95 | EXTREME-DOWN at both floors | btc_15m -0.31; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -1.822085; btc_day -3.08223 | EXTREME=EXTREME_DOWN; EXTREME/EXTREME-DOWN=TRUE |
| E96 | EXTREME-DOWN: btc_day just inside minus its floor | btc_15m -0.31; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -1.822085; btc_day -3.082229 | EXTREME=NOT_EXTREME; EXTREME/EXTREME-DOWN=FALSE |
| E97 | EXTREME-UP: a window at fifth 3 | btc_15m 0.3; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 1.9; btc_day 3.1 | EXTREME=NOT_EXTREME; EXTREME/EXTREME-UP=FALSE |

**PATH-BTCTURN's own cases (rows):** the fire at m unless said; a day() row at m is evaluated at m + 14,400 s; UP = btc_15m to btc_6h 0.31 (fifth 4) and btc_day 1.2 (fifth 5) at m: BTC-UP-ALL.

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E98 | BTC-TURNED-DOWN at the first clock | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2 | PATH-BTCTURN=BTC_TURNED_DOWN; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=15; PATH-BTCTURN/BTC-TURNED-UP-{c}=FALSE; PATH-BTCTURN/BTC-NO-TURN=TRUE; PATH-BTCTURN:known_at=900,stale=false,as_of=14400,nums=lab:BTC=BTC-UP-ALL fc:15:btc_15m=2 fc:15:btc_30m=2 fc:15:btc_1h=2 |
| E99 | the turn at a later clock | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; btc_15m 0.31 at minute 15 | PATH-BTCTURN=BTC_TURNED_DOWN; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=30; PATH-BTCTURN:known_at=1800,nums=lab:BTC=BTC-UP-ALL fc:15:btc_15m=4 fc:15:btc_30m=2 fc:15:btc_1h=2 fc:30:btc_15m=2 fc:30:btc_30m=2 fc:30:btc_1h=2 |
| E100 | BTC never turns within 240 minutes | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; btc_15m 0.31 at minutes 15 to 240 every 15 | PATH-BTCTURN=BTC_NO_TURN; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=FALSE; PATH-BTCTURN/BTC-NO-TURN=TRUE; PATH-BTCTURN:known_at=14400 |
| E101 | the last clock counts | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; btc_15m 0.31 at minutes 15 to 225 every 15 | PATH-BTCTURN=BTC_TURNED_DOWN; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=240; PATH-BTCTURN:known_at=14400 |
| E102 | after BTC-DOWN-ALL: BTC-TURNED-UP | btc_15m -0.31; btc_30m -0.31; btc_1h -0.31; btc_3h -0.31; btc_6h -0.31; btc_day -1.2; btc_15m 0.31 at minute 15; btc_30m 0.31 at minute 15; btc_1h 0.31 at minute 15 | PATH-BTCTURN=BTC_TURNED_UP; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=FALSE; PATH-BTCTURN/BTC-TURNED-UP-{c}=15; PATH-BTCTURN/BTC-NO-TURN=TRUE; PATH-BTCTURN:nums=lab:BTC=BTC-DOWN-ALL fc:15:btc_15m=4 fc:15:btc_30m=4 fc:15:btc_1h=4 |
| E103 | no BTC-UP-ALL or BTC-DOWN-ALL at the fire | m 12:00 | PATH-BTCTURN=BTC_NO_TURN; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=FALSE; PATH-BTCTURN/BTC-TURNED-UP-{c}=FALSE; PATH-BTCTURN:known_at=0,nums=lab:BTC=BTC-MIXED |
| E104 | a truth label at the fire | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; read at fire+30 | BTC=BTC_UP_ALL; PATH-BTCTURN=EMPTY:HINDSIGHT; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=EMPTY:HINDSIGHT; PATH-BTCTURN/BTC-TURNED-UP-{c}=EMPTY:HINDSIGHT; PATH-BTCTURN/BTC-NO-TURN=EMPTY:HINDSIGHT; PATH-BTCTURN:known_at=30,stale=false |
| E105 | before the first clock | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; read at truth+600 | PATH-BTCTURN=EMPTY:NOT_YET; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=EMPTY:NOT_YET; PATH-BTCTURN/BTC-TURNED-UP-{c}=FALSE; PATH-BTCTURN/BTC-NO-TURN=TRUE; PATH-BTCTURN:known_at=0,stale=false |
| E106 | a clock row empty | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; btc_15m empty BOOK_HOLE at minute 15 | PATH-BTCTURN=EMPTY:BOOK_HOLE; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=EMPTY:BOOK_HOLE; PATH-BTCTURN:stale=true; PATH-BTCTURN:beside, no-state=BTC_TURNED_DOWN |
| E107 | the clocks past midnight read D+1's rows and cuts | m 23:00; btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day 1.2; btc_15m 0.2 at minutes 15 to 60 every 15; D+1's cuts of btc_15m 0.25, 0.5, 0.75 | PATH-BTCTURN=BTC_TURNED_DOWN; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=60; PATH-BTCTURN:known_at=3600,as_of=14400 |
| E108 | lab('BTC') empty | btc_15m 0.31; btc_30m 0.31; btc_1h 0.31; btc_3h 0.31; btc_6h 0.31; btc_day empty BOOK_HOLE | PATH-BTCTURN=EMPTY:BOOK_HOLE; PATH-BTCTURN/BTC-TURNED-DOWN-{c}=EMPTY:BOOK_HOLE; PATH-BTCTURN/BTC-TURNED-UP-{c}=EMPTY:BOOK_HOLE; PATH-BTCTURN/BTC-NO-TURN=TRUE; PATH-BTCTURN:stale=true; PATH-BTCTURN:beside, no-state=BTC_NO_TURN |
| E109 | a full day | m 12:00 | BTC=rows=1440; EXTREME=rows=1440; PATH-BTCTURN=rows=1440 |

**Edition 3: rule 28, a value written as a decimal string (rows; dial_15m and er_3h_signed 0 at every minute end, written as their producers write them):**

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E110 | raw() of a decimal string (C7 writes 0.6 as a string) | BIG: raw('dial_15m') >= 0.6; NOT_BIG: else; dial_15m 0.6 | PLANTED=BIG; PLANTED:nums=raw:dial_15m=0.6 |
| E111 | s() reads the string as written | SAME: s('dial_15m') == '0.6'; OTHER: else; dial_15m 0.6 | PLANTED=SAME; PLANTED:nums=s:dial_15m=0.6 |
| E112 | a string that is no decimal | BIG: raw('dial_15m') >= 0.6; NOT_BIG: else; dial_15m x1 | PLANTED=EMPTY:BAD_INPUT; PLANTED:stale=false; PLANTED:beside, no-state=NOT_BIG |
| E113 | f() of a decimal string (C4) | HIGH: f('er_3h_signed') >= 4; LOW: else; er_3h_signed 0.31 | PLANTED=HIGH; PLANTED:nums=f:er_3h_signed=4 |

**HOW-BIG's own cases (rows):** the floors 1.2, 0.6 and 0.3 percent.

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E114 | HOW-BIG EXTREME at its floor | dial_15m 1.2 | HOW-BIG=EXTREME; HOW-BIG/EXTREME=TRUE; HOW-BIG/LARGE=TRUE; HOW-BIG/NORMAL=TRUE; HOW-BIG/SMALL=TRUE; HOW-BIG:known_at=0,stale=false,nums=raw:dial_15m=1.2 d:big_extreme=1.2 |
| E115 | HOW-BIG just under the extreme floor | dial_15m 1.199999 | HOW-BIG=LARGE; HOW-BIG/EXTREME=FALSE; HOW-BIG:nums=raw:dial_15m=1.199999 d:big_extreme=1.2 d:big_large=0.6 |
| E116 | HOW-BIG LARGE at its floor | dial_15m 0.6 | HOW-BIG=LARGE; HOW-BIG/LARGE=TRUE |
| E117 | HOW-BIG just under the large floor | dial_15m 0.599999 | HOW-BIG=NORMAL; HOW-BIG/LARGE=FALSE |
| E118 | HOW-BIG NORMAL at its floor | dial_15m 0.3 | HOW-BIG=NORMAL; HOW-BIG/NORMAL=TRUE |
| E119 | HOW-BIG just under the normal floor | dial_15m 0.299999 | HOW-BIG=SMALL; HOW-BIG/NORMAL=FALSE; HOW-BIG/SMALL=TRUE; HOW-BIG:nums=raw:dial_15m=0.299999 d:big_extreme=1.2 d:big_large=0.6 d:big_normal=0.3 |
| E120 | HOW-BIG: its input empty, TOP_HOLE | dial_15m empty TOP_HOLE | HOW-BIG=EMPTY:TOP_HOLE; HOW-BIG:stale=true; HOW-BIG:beside, no-state=SMALL |
| E121 | HOW-BIG: the flag of the row read | dial_15m 0.7:fl=BAD_ROW@ETH | HOW-BIG=LARGE; HOW-BIG=BAD_ROW:ETH |
| E122 | HOW-BIG at a fire: the window ending at e beside | dial_15m 0.7; dial_15m 1.3 in the window ending at the fire; read at fire+30 | HOW-BIG=LARGE; HOW-BIG:known_at=0; HOW-BIG:beside, the fire second=EXTREME |
| E123 | HOW-BIG: a full day | m 12:00 | HOW-BIG=rows=1440 |

**CONTEXT-HOURS's own cases (rows):** the cuts of btc_3h, btc_6h and er_3h_signed 0.1, 0.3, 0.6 unless planted; the floor 1 percent.

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E124 | UPTREND-HOURS at the hours floor | btc_3h 0.31; btc_6h 1.0; er_3h_signed 0.31 | CONTEXT-HOURS=UPTREND_HOURS; CONTEXT-HOURS/UPTREND-HOURS=TRUE; CONTEXT-HOURS/DOWNTREND-HOURS=FALSE; CONTEXT-HOURS/RANGE-HOURS=TRUE; CONTEXT-HOURS:known_at=0,stale=false,nums=f:btc_3h=4 f:btc_6h=5 f:er_3h_signed=4 raw:btc_6h=1 d:context_hours_pct=1 |
| E125 | UPTREND-HOURS: btc_6h just under the floor | btc_3h 0.31; btc_6h 0.999999; er_3h_signed 0.31 | CONTEXT-HOURS=RANGE_HOURS; CONTEXT-HOURS/UPTREND-HOURS=FALSE |
| E126 | UPTREND-HOURS: er_3h_signed at the middle cut | btc_3h 0.31; btc_6h 1.0; er_3h_signed 0.3 | CONTEXT-HOURS=RANGE_HOURS; CONTEXT-HOURS/UPTREND-HOURS=FALSE |
| E127 | DOWNTREND-HOURS at minus the floor | btc_3h -0.31; btc_6h -1.0; er_3h_signed -0.31 | CONTEXT-HOURS=DOWNTREND_HOURS; CONTEXT-HOURS/DOWNTREND-HOURS=TRUE; CONTEXT-HOURS:nums=f:btc_3h=-4 f:btc_6h=-5 f:er_3h_signed=-4 raw:btc_6h=-1 d:context_hours_pct=1 |
| E128 | DOWNTREND-HOURS: btc_6h just inside minus the floor | btc_3h -0.31; btc_6h -0.999999; er_3h_signed -0.31 | CONTEXT-HOURS=RANGE_HOURS; CONTEXT-HOURS/DOWNTREND-HOURS=FALSE |
| E129 | CONTEXT-HOURS: er_3h_signed empty, TOP_HOLE | er_3h_signed empty TOP_HOLE | CONTEXT-HOURS=EMPTY:TOP_HOLE; CONTEXT-HOURS/UPTREND-HOURS=FALSE; CONTEXT-HOURS:stale=true; CONTEXT-HOURS:beside, no-state=RANGE_HOURS |
| E130 | CONTEXT-HOURS: the ratio's scale too few | btc_3h 0.31; btc_6h 1.0; er_3h_signed 0; the cuts of er_3h_signed FEW_VALUES | CONTEXT-HOURS=EMPTY:FEW_VALUES; CONTEXT-HOURS:stale=false |
| E131 | CONTEXT-HOURS: a full day | m 12:00 | CONTEXT-HOURS=rows=1440 |

**Edition 5: codes() and best_plan()'s own cases (rows):** E1, E2 and E75 also answer CODES (REFUSED: nothing is given). The planted rows as above (every minute end holds 0 for the eleven names, the default cuts); PLANTED's planted rules read codes(); a word written for the checker ('-' as '_'); the numbers 'codes=[...]' are checked exactly.

| Case | Edge | Planted | Expected, as the checker spells it |
|---|---|---|---|
| E154 | the row CODES: a full day | m 12:00 | CODES=rows=1440 |
| E155 | codes() on the planted rows | rule HIT: '222222' in codes() | PLANTED=HIT; PLANTED:known_at=0,nums=codes=[222222 ---2--- --- -- -------- --------- --- ----- 11-------1 --- ----- ----- ------ ------] |
| E156 | the dashes: exactly 68, at 68 | rule HOLDS: the count of dashes >= 68 | PLANTED=HOLDS |
| E157 | the dashes: one over | rule HOLDS: the count of dashes >= 69 | PLANTED=FAILS |
| E158 | a negative fifth written by its size (OPEN O) | btc_15m -0.7 (fifth -5); rule HIT: '522222' in codes() and 68 dashes | PLANTED=HIT; nums codes=[522222 ...] |
| E159 | an empty fifth is a dash, no stop | btc_30m empty BOOK_HOLE; rule HIT: '2-2222' in codes() | PLANTED=HIT; PLANTED:stale=false |
| E160 | a member without a scale is a dash | the cuts of btc_1h FEW_VALUES; rule HIT: '22-222' in codes() | PLANTED=HIT |
| E161 | a member row known after the moment (rule 4) | btc_1h known 30 s after m | PLANTED=EMPTY:NOT_YET; CODES=EMPTY:NOT_YET |
| E162 | the members in the order column | btc_15m 0.05, btc_30m 0.2, btc_1h 0.5, btc_3h 0.7, btc_6h -0.05 | PLANTED=HIT ('234522'); nums codes=[234522 ...] |
| E163 | the groups in the order of their first rows (OPEN N) | long_liq_60s 2,500 (fifth 4), short_liq_60s 13,000 (fifth 5) | PLANTED=HIT ('45-------1' the ninth string) |
| E164 | the map of the row CODES, not the family's | PLANTED maps dial_15m (fifth 2); rule HIT: f('dial_15m') == 2 and '--------' in codes() | PLANTED=HIT |
| E165 | at a fire, the windows ending at e beside | btc_15m 0.7 in the window ending at e; read at fire+30 | PLANTED=MISS; PLANTED:known_at=0; PLANTED:beside, the fire second=HIT |
| E166 | best_plan() (rule 30) | rule B: best_plan() != '' | PLANTED=EMPTY:UNDEFINED |
| E167 | codes() with an argument | rule B: codes(1) == 1 | PLANTED=EMPTY:UNDEFINED |
| E168 | the owner's HYGIENE rule text (L:84) | rule WORDS-ABSENT-MANY: the count of dashes >= 10 | PLANTED=WORDS_ABSENT_MANY |
| E169 | a member's flag carried | long_liq_60s 2,500 with USDC_MISSING:BTC | PLANTED=HIT; flags PLANTED=USDC_MISSING:BTC |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case through the producer (prove_WORDS_v3.py): a rows case with its rows as the inputs' arguments (every mapped name in its producer's rows), a files case planted as real files and read through A1, A4 and LEVELS; day() at m, at() at a fire, truth() at a moment; each case computes its targets' families (rule 25) | every target gives its exact answer, flags, stated stamps and variants; a changed file, rule, floor or measures table is REFUSED |
| T2 Two readings | each case through the independent reading code/oracle_WORDS_v2.py (written from this card; Python's own evaluator in a closed namespace), checked by edges_check_v14.py --card | it equals the hand answer |
| Breaks | one rule changed in memory (prove_WORDS_v3.py --break) on the 123 rows cases: floor_gt, last_true, empty_missing, clock_early (edition 1's); clock_only (the clock check alone: edition 1's gap, now separated by E74); group_order (g() backwards), group_all (every row of a group a member), reg_gate (a mapped register column without the known_at gate) | every break fails |
| T3 The real day | 20260917: every family at the 1,440 minute ends, the truth labels at the 109 fires through truth(), BTC and EXTREME and their fire second at 12 sample fires through at(); FUEL and PATH-FUEL against edition 1's recompute (prove_WORDS_v2.py, class Hand), BTC, EXTREME and PATH-BTCTURN against a recompute written apart (prove_WORDS_v3.py, class HandB: the cuts from C1's BTC rows of the 14 days before, the fifths and the three families by the owner's text); the scales of 17 and 18 Sep against the recompute's cuts | every value equal; every difference explained to the row |
| T4 Stamps and empties | every row of T3 through stamp_rows | the 8 stamps filled; empty never a word; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() run twice | identical hash |
| T6 The scale | from T3 | the cuts and the counts of each word on 20260917, written into part 1 |

**Results** (5 Oct 2026, the JUDGE lane W2; the inputs by job 5040, the tests by job 5053 on the runner, 77 s):
- T2: edges_check_v14.py --producer WORDS --tag WORDS --edges ../registers/EDGES_WORDS_V2.tsv --card ../registers/CARD_WORDS_V3.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD (8 of 8 planted faults caught); EDGES WORDS: 131 cases, 24 settings: PASS, with oracle_WORDS_v2.py (a75d566e1c9b9719). The 52 new hand answers agreed with the reading at the first run.
- T1: T1 WORDS: 131 cases run through prod_WORDS_v2 (66e9236bb6f3df3b) from EDGES_WORDS_V2.tsv: PASS (28.9 s); 123 rows cases fed as arguments, 8 files cases planted as Tardis files in one process before the pool.
- Breaks, on the 123 rows cases, each FAIL: floor_gt 62, last_true 13, empty_missing 46, clock_early 17, clock_only 2 (E74: edition 1's untested clock check now caught alone), group_order 8, group_all 2 (E64), reg_gate 1 (E66).
- T3, 17 Sep 2026 (prove_WORDS_v3.py 672def110dc38536): 0 differences in value, reason, stale, known_at, flags and numbers for FUEL, PATH-FUEL, BTC, EXTREME and PATH-BTCTURN at the 1,440 minute ends; PATH-BTCTURN and PATH-FUEL at the 109 positions through truth(), each equal to day()'s row at m0; BTC and EXTREME at 12 sample fires through at(), equal to day()'s row at the last full minute, and their fire second equal to the recompute on C1's own rows of the windows ending at e; the 12 scales (six returns, 17 and 18 Sep) EQUAL to the recompute's cuts and known_at. Nothing to explain. C1's BTC rows of 3 to 18 Sep came from C1's own BTC job (job 5040, c1btc_days_v1.py 200f682944e1ab3b on the SSD), checked equal to C1.day() on 17 Sep (20,160 rows of 14 names: EQUAL); A1's rows from job 5016's keep.
- T4: 49,092 rows stamped; the stamper refused 2 of 2 planted faults; no word outside the owner's labels, no value beside a reason, known_at never after as_of: PASS.
- T5: day() twice: fe0ca9186fdd4f19 and fe0ca9186fdd4f19, the manifests equal: PASS.
- day(): 47,520 rows (33 names x 1,440) in 0.9 s with the inputs given.
- T6: part 1, the scale and the limits.
- Limits: 17 Sep was a quiet BTC day (BTC-UP-ALL at 2 minutes, never EXTREME), so T3 proves the reading on real rows mostly through BTC-MIXED and NOT-EXTREME; every other branch is proven by the cases of part 4 only. E1 S07 (funding_z) is ZERO_SPREAD all of 17 Sep (the T lane's finding), one more reason POSITIONING waits.

**Results of edition 3** (5 Oct 2026, the JUDGE lane W2; the inputs by job 5064, the tests by jobs 5066, 5069 and 5070 on the runner; the files under ${DATA_DRIVE}/judge_scratch/words2_e3/va/):
- T2: edges_check_v14.py --producer WORDS --tag WORDS --edges ../registers/EDGES_WORDS_V3.tsv --card ../registers/CARD_WORDS_V4.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD (8 of 8 planted faults caught); EDGES WORDS: 153 cases, 33 settings: PASS, with oracle_WORDS_v3.py; the 22 new hand answers agreed with the reading at the first run.
- T1: 153 cases through prod_WORDS_v3 from EDGES_WORDS_V3.tsv: PASS (30.0 s, job 5069, prove_WORDS_v5.py).
- Breaks, on the 145 rows cases, each FAIL: floor_gt 75, last_true 22, empty_missing 52, clock_early 17, clock_only 2, group_order 8, group_all 2, decimal_raw 20 (each a crash of the producer: a string compared with a floor; caught, not counted case by case), decimal_s 3 (E111 and the two edition 1 cases reading s()), reg_gate 1 (E66; job 5070). prove_WORDS_v4.py's reg_gate wrapper took no text argument and crashed on E13, E68 and E111 (job 5066): a fault of the prover, fixed in prove_WORDS_v5.py.
- T3, 17 Sep 2026: 0 differences for FUEL, PATH-FUEL, BTC, EXTREME, PATH-BTCTURN, HOW-BIG and CONTEXT-HOURS at the 1,440 minute ends, the truth labels at the 109 fires through truth(), the four words and their fire second at 12 sample fires through at() (C4's at() and C7's own rows of the windows ending at e); the scales of er_3h_signed on 17 and 18 Sep EQUAL to the recompute (cuts 0.026098, 0.054742, 0.09536525 on 17 Sep, 20,160 values). HOW-BIG at the minute ends: EXTREME 8, LARGE 370, NORMAL 1,044, SMALL 18; at the 109 fires EXTREME 4, LARGE 66, NORMAL 39. CONTEXT-HOURS: UPTREND-HOURS 35, RANGE-HOURS 1,405 (at the fires 5 and 104).
- T4: 67,992 rows stamped, 2 of 2 planted faults refused: PASS. T5: 63cd570d8763ea8e twice: PASS. day(): 66,240 rows (46 names x 1,440) in 1.0 s with the inputs given.
- Edition 2 on the other two standard days (job 5061, prod_WORDS_v2 and prove_WORDS_v3, the same recomputes): 28 Jul 0 differences (BTC-DOWN-ALL 16 minutes, BTC-MIXED 1,201, empty BOOK_HOLE 223 in the book outage; PATH-BTCTURN BTC-TURNED-UP-c 16; 64 fires), 19 Aug 0 differences (BTC-UP-ALL 197, BTC-PULLBACK 36, EXTREME-UP 147; PATH-BTCTURN BTC-TURNED-DOWN-c 197; 123 fires); T4 and T5 PASS on both. Only BTC-BOUNCE and EXTREME-DOWN never occur on the three days: the cases prove them.

**Results of edition 5** (5 Oct 2026, WD1 for the JUDGE lane; jobs 6038, 6039, 6040, 6075, 6079 and 6080 on the runner; code/prod_WORDS_v4.py ad759d8b1df353ec, oracle_WORDS_v4.py fd092cf7c7269694, prove_WORDS_v6.py a33f3c5ef9e51af8; registers/SETTINGS_WORDS_V4.tsv 911df6b1e9ff6906, EDGES_WORDS_V5.tsv 33d00747dfa90207):
- T2: edges_check_v14.py --producer WORDS --tag WORDS --edges ../registers/EDGES_WORDS_V5.tsv --card (this card) --selftest: SELFTEST: ALL EXPECTATIONS HOLD (8 of 8 planted faults caught); EDGES WORDS: 169 cases, 34 settings: PASS (job 6075). The first run, on EDGES_WORDS_V4 (job 6038), found 5 faults of the hand file, fixed in V5: E1, E2 and E75 (targets ALL) had no answer for the new setting CODES (now REFUSED); E156 and E157 used the one-letter words A and B (now HOLDS and FAILS). The 16 new hand answers agreed with the reading and the producer at the first run (checked in the workspace before the jobs).
- T1: 169 cases through prod_WORDS_v4 from EDGES_WORDS_V5.tsv: PASS (31.6 s, job 6075). On V4 (job 6039): 166 PASS; the 3 failures were the hand file's (E1, E2, E75: the producer REFUSED CODES, as rules 1 and 21 say).
- Breaks, on the 160 rows cases (job 6039), each FAIL: floor_gt 79, last_true 25, empty_missing 55, clock_early 22, clock_only 5, group_order 24, group_all 16, reg_gate 4, decimal_raw 37 (crashes: a string compared with a floor; caught, not counted case by case), decimal_s 6; and rule 29's six: codes_sign 7 (a negative fifth written with its sign), codes_stop 7 (an empty fifth stops the reading), codes_gate 5 (codes() without the known_at gate), codes_order 16 (the members backwards), codes_group_sorted 9 (the groups by name), codes_family_map 12 (codes() through the calling family's map). Every break is applied inside every worker (breaks() runs in one()).
- T3, 17 Sep 2026 (job 6040, prove_WORDS_v6.py): 0 differences for FUEL, PATH-FUEL, BTC, EXTREME, PATH-BTCTURN, HOW-BIG and CONTEXT-HOURS at the 1,440 minute ends, the truth labels at the 109 fires through truth(), the four words and their fire second at 12 sample fires; the row CODES at the 1,440 minute ends against a recompute written apart (codes_h: the 14 groups and 78 members read from E1_MEASURES_V2.tsv, each fifth by the hands of FUEL, BTC and CONTEXT-HOURS): 0 differences in value, known_at, stale, reason and flags; the 14 scales of 17 and 18 Sep EQUAL to the recompute.
- T4: 69,432 rows stamped; the stamper refused 2 of 2 planted faults; no word outside the owner's labels (CODES is a value, left out of the words); no value beside a reason; known_at never after as_of: PASS.
- T5: day() twice on 17 Sep: 87d7ac859429cdb2 and 87d7ac859429cdb2, the manifests equal: PASS. day(): 67,680 rows (47 names x 1,440) in 2.2 s with the inputs given.
- T6: CODES has 68 dashes at all 1,440 minute ends of 17 Sep and of 20 Jul: the 10 members the row maps always had a fifth; 10 of the 78 members are read today.
- Built: 20260917 rebuilt (job 6079): 67,680 rows, 47 names, file 362bd31364dd003e, T5 EQUAL 87d7ac859429cdb2; edition 3's file moved to _superseded (WORDS.tsv.gz.prod_WORDS_v3_4b13cc3f02f5e96c), and the new file's 66,240 lines of the 46 old names are byte-equal to it. 20260720 built (job 6080): 67,680 rows, 47 names, file e8454220313a510c, T5 day() twice 9e43f6b87f1e66b0 EQUAL; its inputs as the 17 Sep build had them: A1's market rows of 5 to 21 Jul (5 to 11 Jul by job 6076, 12 to 21 Jul from W2's keep), C1's BTC rows of 6 to 21 Jul (6 to 13 Jul by job 6077), C4's BTC rows of 6 to 20 Jul (job 6078), C7.day(20 Jul) in the job. 20 Jul at the 1,440 minute ends: BTC-MIXED 1,370, BTC-UP-ALL 31, BTC-DOWN-ALL 31, BTC-BOUNCE 4, BTC-PULLBACK 4 (the first BOUNCE and PULLBACK on a built day); NOT-EXTREME 1,440; FUEL-SOME 676, NO-FUEL 629, SHORT-SQUEEZE 75, LONG-FLUSH 60; HOW-BIG NORMAL 991, LARGE 294, SMALL 147, EXTREME 8; CONTEXT-HOURS RANGE-HOURS 1,071, UPTREND-HOURS 238, DOWNTREND-HOURS 131.
- Limits: T3 ran on 17 Sep only (the recompute's inputs are kept for that day); no family reads codes() yet (HYGIENE waits for filled), so CODES is rule 29's only real-day output; best_plan() is UNDEFINED by design (rule 30).
