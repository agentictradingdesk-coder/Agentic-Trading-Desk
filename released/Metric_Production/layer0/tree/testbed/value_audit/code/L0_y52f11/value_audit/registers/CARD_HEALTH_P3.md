# HEALTH part P3: set 3, book and top (C1, C2, C3, C5, C6, C7)

The JUDGE lane H2, 5 Oct 2026, PAPER F258. HEALTH edition 5 (CARD_HEALTH_V5.md) over the 74 settings of the six producers of set 3 (CARD_HEALTH_V3.md part 6), on the editions the l0b ledger names on both built days at 10:35 UTC (rebuilt by the P1A lane for rulings 5 and 7 between 09:37 and 10:30 UTC). Files: registers/SETTINGS_HEALTH_P3.tsv (SETTINGS_HEALTH_V3.tsv whole and 74 rows), registers/EDGES_HEALTH_P3.tsv (EDGES_HEALTH_V5_BASE.tsv whole and the 26 cases below), this card. No new code: each input is its settings rows and its card.

## The settings (SETTINGS_HEALTH_P3.tsv)

| Producer (module, card) | Settings | Scope | Stale reasons (stale_rule) | Reasons (the card's Empty-reasons line) |
|---|---|---|---|---|
| C1 (prod_C1_v2, CARD_C1_V6; the same rows as prod_C1_v1: T5 65b02dd7687f8d70) | 24: S01 to S14 every coin, S15 to S21 BTC, S22 to S24 the market | coin, market | BOOK_HOLE | NO_ROSTER, NO_FILE, BOOK_HOLE, ALL_COINS_EMPTY |
| C2 (prod_C2_v3, CARD_C2_V5; the same rows as prod_C2_v2: T5 78c49eeb3ecbee1b) | 10: S01, S04 to S07 coin; S02, S03, S08 to S10 the market | coin, market | BOOK_HOLE | NO_ROSTER, NO_FILE, BOOK_HOLE, ALL_COINS_EMPTY, NO_DIRECTION |
| C3 (prod_C3_v2, CARD_C3_V5; the same rows as prod_C3_v1: T5 f71a9de2df2d7988) | 10, every coin | coin | BOOK_HOLE | NO_ROSTER, NO_FILE, BOOK_HOLE, NO_SPREAD |
| C5 (prod_C5_v2, CARD_C5_V6: S10 redefined, S11 to S13 dropped, ruling 5) | 10, the market | market | BOOK_HOLE | NO_ROSTER, NO_FILE, BOOK_HOLE, ALL_COINS_EMPTY, NO_SPREAD |
| C6 (prod_C6_v3, CARD_C6_V4: S09 to S12 new, ruling 7) | 12: S01 to S06 BTC, S07 to S12 the market | coin, market | TOP_HOLE | NO_ROSTER, NO_FILE, TOP_HOLE, NO_MOVE, FEW_COINS, NO_INPUT, ALL_COINS_EMPTY, NO_HISTORY, NO_VALUES |
| C7 (prod_C7_v1, CARD_C7_V2) | 8, the market | market | TOP_HOLE | NO_ROSTER, NO_FILE, TOP_HOLE, ALL_COINS_EMPTY, NO_HISTORY |

- Modules: the l0b ledger of both built days (parts/<P>.manifest.tsv, column edition; the same edition on 17 Sep and 20 Jul, else refused); cards: the newest card of each producer in registers, checked to have the reasons of the card its edition names (mk_settings_h2_v4.py). Scope: from the built rows (census_h2_v1.py on the rebuilt files: a setting with MARKET rows only is market, else coin). Each producer's stale reasons: the words of its card's stale stamp (the 'stale' row of its stamps table); on the two built days no value and no empty of these producers is stamped stale (job 5958), so the stamp is read from the card.
- Every pair of the six producers has one row at each of the 1,440 minute ends on 17 Sep and 20 Jul (levels_he4_v1r.py: one_row_each at every pair): rule 1 reads them all.

## The levels (rule 10c; ruling B's level days 6 to 19 Jul are not built: the two built days stand in)

Measured by levels_he4_v1r.py (HB0's step 1 measure, b7f077e98b14e749, on the rebuilt files) on the built days 17 Sep and 20 Jul: the most stale_or_empty of any pair of the seen rule, a pair with no value all day (rule 10a) or with a NO_FILE row (ruling B: a coin-day whose raw file is missing) left out; every level was set by 20 Jul, so measured without 17 Sep (held out for T3) the levels are the same.

| Seen rule (settings) | Level | Set by | 17 Sep | 20 Jul | Pairs kept, left out |
|---|---|---|---|---|---|
| C1 book, BOOK_HOLE (all 24) | 0 | every pair 0 | 0 | 0 | 1,388; 4 with NO_FILE (S14 on 20 Jul: AERO, CRV, DASH, ETC at 00:00) |
| C2 book, a C1 input BOOK_HOLE (S01 to S05, S08 to S10) | 0 | every pair 0 | 0 | 0 | 304 |
| C2 S06, the coin did not move over 15 min (NO_DIRECTION) | 286 | DOT, 20 Jul | 119 | 286 | 98 |
| C2 S07, the same over 60 min | 107 | DOT, 20 Jul | 67 | 107 | 98 |
| C3 book (S01 to S06, S09, S10) | 0 | every pair 0 | 0 | 0 | 784 |
| C3 the 300 s range 0, NO_SPREAD (S07, S08) | 119 | TRX, 20 Jul | 77 | 119 | 196 |
| C5 market (S01 to S10, edition 2) | 0 | every pair 0 | 0 | 0 | 20 |
| C6 top, TOP_HOLE (S01 to S10) | 0 | every pair 0 | 0 | 0 | 20 |
| C6 S11 and S12, the 62 built days before D (NO_HISTORY) | 0 (OPEN V) | no pair kept | no value | no value | 0; 4 with no value all day |
| C7 top, every coin TOP_HOLE (S01 to S07) | 0 | every pair 0 | 0 | 0 | 14 |
| C7 S08, 30 days of S07 (NO_HISTORY) | 0 (OPEN V) | no pair kept | no value | no value | 0; 2 with no value all day |

- OPEN V (put to the JUDGE), a seen rule with no pair kept on the level days (C7 S08, C6 S11 and S12: NO_HISTORY at 1,440 of 1,440 on both days): A. level 0: STOPPED every whole day by rule 10a, STALE from 00:00 on a part day (the number is not working); B. 1,440: a part day never STALE. Recommended A.
- OPEN T (put to the JUDGE), the level days: A. the two built days now, re-measured on 6 to 19 Jul when the July builds land (a 5 s job: levels_he4_v1r.py on the built files); B. compute the six producers' day() on 14 July days now (about 8,300 s of runner time by the 20 Jul build seconds: 591.9 s a day for the six). Recommended A.



## Part 5, the tests of part P3 on edition 5 (5 Oct 2026, 10:34 to 10:38 UTC)

| Test | What runs | Result |
|---|---|---|
| T2 | prove_HEALTH_v5.py --t2 --settings SETTINGS_HEALTH_P3.tsv (614bb6574337d413) --edges EDGES_HEALTH_P3.tsv (5dd0088d36b69ad0) --card CARD_HEALTH_V5.md,CARD_HEALTH_P3.md --selftest (from code/) | SELFTEST: ALL EXPECTATIONS HOLD; EDGES HEALTH: 118 cases, 103 settings: PASS (14.9 s, the draft of this card, the same case rows; on this card: the return gives the line) |
| T1 | job 6147 on the Mac, 6 workers, plants health5_plants_P3_r3 | PASS: 118 cases (6.0 s planted, 11.3 s run) |
| Breaks | job 6147, each applied once in each pool worker | level_of_producer FAIL (11: E310 S06 and S07, E320 S07 and S08, and V3's 7); stale_by_reason FAIL (22: E302, E303, E306, E312 twice, E321, E331 twice, E341, E342, E351 and V3's 11); no_dead_stream FAIL (9: E66, E70); coin_level_is_level FAIL (2: E64, E65); fire_rows_floored FAIL (3: E61, E63, E322); settings_v3 (rule 20), each of the 26 cases of the part run alone: 26 of 26 fail (the part's setting is not in V3, the run stops: KeyError) |
| T3 | job 6147 on the built days 17 Sep and 20 Jul (the l0b files, never day()): every output against the recompute written apart (oracle_HEALTH_v5's rules on the real rows), the step 1 measure (m2 of jobs 6084 and 6140) and edition 4 (prod_HEALTH_v4.day on the same rows) | EQUAL for every producer on both days: values (17 Sep, 20 Jul) C1 10,912 and 11,360 (682 and 710 pairs), C2 4,165 and 4,335 (245, 255), C3 7,680 and 8,000 (480, 500), C5 170 and 170 (10, 10), C6 252 and 252 (12, 12), C7 136 and 136 (8, 8); the step 1 measure EQUAL (C1 6,820 and 7,100 counts, C2 2,695 and 2,805, C3 4,800 and 5,000, C5 110 and 110, C6 180 and 180, C7 88 and 88); edition 4 EQUAL (every output but '.coin_level_off'; no DEAD_STREAM pair: set 3 has no witness) |
| States | the same jobs | 17 Sep: OK at every pair but C6.S11 and C6.S12 STOPPED (NO_HISTORY at 1,440 of 1,440: the 62 built days before D are not there) and C7.S08 STOPPED (NO_HISTORY at 1,440 of 1,440), and C2.S01 BTC OK flagged NO_LEVELS (BTC's return less its own: 0 all day). 20 Jul: the same, and C1.S14 STALE at AERO, CRV, DASH and ETC (one NO_FILE at the 00:00 minute end in C1's own rows, the 24 h window reaching the day before; the same 4 coins the July builders' check names for 18 Jul) |
| T4 | every row through stamp_rows | 0 faults, the stamper refused 2 of 2 on each day: C1 9,548 and 9,940 stamps, C2 3,675 and 3,825, C3 6,720 and 7,000, C5 150 and 150, C6 228 and 228, C7 120 and 120 |
| T5 | day() twice | SAME on each day (17 Sep, 20 Jul): C1 9f3d026a0e280e16, 2b843103f347fc51; C2 53cf2f64f8d89d30, cca591b6a3e7d69e; C3 34abae4feda39f3c, 5ca4b184c22c7bf9; C5 a8364d13377655f7, d1359fa63f171f41; C6 464a987f19074205, 7106ca26cce499d2; C7 e58a5e2f5c6ff9df, 6e6471202b3329e8 |

- Before the rebuilds (edition 4, job 5972 at 09:18 UTC; edition 5, jobs 6024, 6026, 6027 at 09:55 UTC, on SETTINGS_HEALTH_P3 r1 with C1 edition 1, C2 edition 2, C3 edition 1, C5 edition 1 and C6 edition 2, kept in registers/_superseded_H2): every test passed the same way (T1 117 cases; T3 EQUAL on both days; C5.S13 level 236). The P1A lane rebuilt C1, C2, C3 (the same rows: the same T5), C5 (S10 redefined, S11 to S13 dropped, NO_DIRECTION no longer a reason) and C6 (S09 to S12 new) between 10:07 and 10:30 UTC; the part was re-made on them.
- The tools (work_H2/tools on the SSD): census_h2_v1.py 2393a5aa0731b601, mk_settings_h2_v4.py 8b860ae9d3076e92, mk_edges_h2_v5r2.py d2824cc9eb331a10; the measure levels_he4_v1r.py b7f077e98b14e749 (HB0's).

## The cases (E301 to E352)

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E301 | C1: every setting a value at every minute end, at the book level 0 exactly | rows:BTC:C1.S01:0-1439:0.5; rows:BTC:C1.S02:0-1439:0.5; rows:BTC:C1.S03:0-1439:0.5; rows:BTC:C1.S04:0-1439:0.5; rows:BTC:C1.S05:0-1439:0.5; rows:BTC:C1.S06:0... | C1.S01=OK; C1.S02=OK; C1.S03=OK; C1.S04=OK; C1.S05=OK; C1.S06=OK; C1.S07=OK; C1.S08=OK; C1.S09=OK; C1.S10=OK; C1.S11=OK; C1.S12=OK; C1.S13=OK; C1.S14=OK; C1.S15=OK; C1.S16=OK; C1.S17=OK; C1.S18=OK; C1.S19=OK; C1.S20=OK; C1.S21=OK; C1.S22=OK; C1.S23=OK; C1.S... |
| E302 | C1: one BOOK_HOLE above the book level 0; NO_FILE at 00:00 of the 24 h window | rows:BTC:C1.S01:0-1439:0.5; rows:BTC:C1.S01:700-700:E:BOOK_HOLE; rows:BTC:C1.S08:0-1439:0.5; rows:BTC:C1.S14:0-1439:0.5; rows:BTC:C1.S14:0-0:E:NO_FILE | C1.S01=STALE; C1.S08=OK; C1.S14=STALE; outputs C1.S01:V-BOOK_HOLE=1; C1.S01:V-STALE=1; C1.S01:V-SOE=1; C1.S01:V-COV=1439; C1.S01:V-RUN=1; C1.S08:V-SOE=0; C1.S14:V-NO_FILE=1; C1.S14:V-STALE=0; C1.S14:V-SOE=1; C1.S14:V-LAST=1439 |
| E303 | C1 market: a stale and a fresh ALL_COINS_EMPTY above the level 0 | rows:MARKET:C1.S22:0-1439:0.1; rows:MARKET:C1.S22:700-700:E:ALL_COINS_EMPTY:stale; rows:MARKET:C1.S22:701-701:E:ALL_COINS_EMPTY:fresh; rows:MARKET:C1.S23:0-1... | C1.S22=STALE; C1.S23=OK; outputs C1.S22:V-ALL_COINS_EMPTY=2; C1.S22:V-STALE=1; C1.S22:V-SOE=2; C1.S22:V-COV=1438; C1.S22:V-RUN=2; C1.S23:V-SOE=0 |
| E304 | C1: no value all day, NEVER beside | rows:BTC:C1.S01:0-1439:E:NO_FILE; lv:BTC:C1.S01:0:0:20160 | C1.S01=STOPPED; outputs C1.S01:V-NEVER=NEVER; C1.S01:V-NO_FILE=1440; C1.S01:V-COV=0; C1.S01:V-ZSHARE=EMPTY:NO_VALUE; C1.S01:V-LAST=EMPTY:NO_VALUE; C1.S01:V-STALE=0 |
| E305 | C1: a reason its card does not name | rows:BTC:C1.S01:100-100:E:TRADES_HOLE | C1.S01=REFUSED |
| E306 | C1 live: the first BOOK_HOLE of a silence read at a fire | m:06:30; rows:BTC:C1.S10:0-1439:0.2; rows:BTC:C1.S10:390-529:E:BOOK_HOLE | C1.S10=STALE; outputs C1.S10:V-BOOK_HOLE=1; C1.S10:V-STALE=1; C1.S10:V-SOE=1; C1.S10:V-COV=390; C1.S10:V-LAST=389 |
| E307 | C1 live: one minute before the silence | m:06:29; rows:BTC:C1.S10:0-1439:0.2; rows:BTC:C1.S10:390-529:E:BOOK_HOLE | C1.S10=OK; outputs C1.S10:V-SOE=0; C1.S10:V-COV=390 |
| E308 | C1 market: no roster all day | rows:MARKET:C1.S24:0-1439:E:NO_ROSTER | C1.S24=STOPPED; outputs C1.S24:V-NO_ROSTER=1440; C1.S24:V-STALE=0; C1.S24:V-RUN=1440; C1.S24:V-NEVER=STOPPED |
| E309 | C1: 0 all day, the 14 days not known | rows:BTC:C1.S16:0-1439:0; lvday:none | C1.S16=OK; flags C1.S16=NO_LEVELS:BTC; outputs C1.S16:V-ZERO=1440; C1.S16:V-ZSHARE=1.0000; C1.S16:V-COV=1440 |
| E310 | C2: every setting at its level exactly (S06 286, S07 107, the others 0) | rows:BTC:C2.S01:0-1439:0.1; rows:BTC:C2.S04:0-1439:0.1; rows:BTC:C2.S05:0-1439:0.1; rows:BTC:C2.S06:0-1439:0.1; rows:BTC:C2.S07:0-1439:0.1; rows:MARKET:C2.S0... | C2.S01=OK; C2.S02=OK; C2.S03=OK; C2.S04=OK; C2.S05=OK; C2.S06=OK; C2.S07=OK; C2.S08=OK; C2.S09=OK; C2.S10=OK; outputs C2.S06:V-NO_DIRECTION=286; C2.S06:V-STALE=0; C2.S06:V-SOE=286; C2.S06:V-RUN=286; C2.S06:V-COV=1154; C2.S07:V-NO_DIRECTION=107; C2.S07:V-SOE... |
| E311 | C2: one above each NO_DIRECTION level | rows:BTC:C2.S06:0-1439:0.1; rows:BTC:C2.S06:100-386:E:NO_DIRECTION; rows:BTC:C2.S07:0-1439:0.1; rows:BTC:C2.S07:100-207:E:NO_DIRECTION | C2.S06=STALE; C2.S07=STALE; outputs C2.S06:V-NO_DIRECTION=287; C2.S06:V-SOE=287; C2.S07:V-NO_DIRECTION=108; C2.S07:V-SOE=108 |
| E312 | C2: a C1 input empty BOOK_HOLE, stale, above the book level 0 | rows:BTC:C2.S04:0-1439:0.1; rows:BTC:C2.S04:700-704:E:BOOK_HOLE; rows:MARKET:C2.S02:0-1439:0.2; rows:MARKET:C2.S02:700-700:E:ALL_COINS_EMPTY:stale | C2.S04=STALE; C2.S02=STALE; outputs C2.S04:V-BOOK_HOLE=5; C2.S04:V-STALE=5; C2.S04:V-SOE=5; C2.S04:V-RUN=5; C2.S02:V-ALL_COINS_EMPTY=1; C2.S02:V-STALE=1 |
| E313 | C2: a reason only C3 and C5 cards name | rows:BTC:C2.S06:100-100:E:NO_SPREAD | C2.S06=REFUSED |
| E320 | C3: every setting at its level exactly (S07 and S08 119, the others 0) | rows:BTC:C3.S01:0-1439:0.3; rows:BTC:C3.S02:0-1439:0.3; rows:BTC:C3.S03:0-1439:0.3; rows:BTC:C3.S04:0-1439:0.3; rows:BTC:C3.S05:0-1439:0.3; rows:BTC:C3.S06:0... | C3.S01=OK; C3.S02=OK; C3.S03=OK; C3.S04=OK; C3.S05=OK; C3.S06=OK; C3.S07=OK; C3.S08=OK; C3.S09=OK; C3.S10=OK; outputs C3.S07:V-NO_SPREAD=119; C3.S07:V-STALE=0; C3.S07:V-SOE=119; C3.S07:V-COV=1321; C3.S08:V-NO_SPREAD=119; C3.S08:V-RUN=119; C3.S01:V-SOE=0 |
| E321 | C3: one above the NO_SPREAD level; S10 NO_SPREAD and S01 BOOK_HOLE above 0 | rows:BTC:C3.S07:0-1439:0.3; rows:BTC:C3.S07:500-619:E:NO_SPREAD; rows:BTC:C3.S10:0-1439:0.3; rows:BTC:C3.S10:900-900:E:NO_SPREAD; rows:BTC:C3.S01:0-1439:0.3;... | C3.S07=STALE; C3.S10=STALE; C3.S01=STALE; outputs C3.S07:V-NO_SPREAD=120; C3.S07:V-SOE=120; C3.S10:V-NO_SPREAD=1; C3.S10:V-STALE=0; C3.S01:V-BOOK_HOLE=1; C3.S01:V-STALE=1 |
| E322 | C3: a row off its minute end (rows per fire) | rows:BTC:C3.S01:0-1439:0.3; rows:BTC:C3.S01:700-700:AT:17 | C3.S01=REFUSED |
| E330 | C5 (edition 2): every setting a value at every minute end, at the level 0 | rows:MARKET:C5.S01:0-1439:0.4; rows:MARKET:C5.S02:0-1439:0.4; rows:MARKET:C5.S03:0-1439:0.4; rows:MARKET:C5.S04:0-1439:0.4; rows:MARKET:C5.S05:0-1439:0.4; ro... | C5.S01=OK; C5.S02=OK; C5.S03=OK; C5.S04=OK; C5.S05=OK; C5.S06=OK; C5.S07=OK; C5.S08=OK; C5.S09=OK; C5.S10=OK; outputs C5.S01:V-SOE=0; C5.S10:V-SOE=0; C5.S10:V-COV=1440 |
| E331 | C5: NO_SPREAD, a stale ALL_COINS_EMPTY and a BOOK_HOLE above the level 0 | rows:MARKET:C5.S02:0-1439:0.4; rows:MARKET:C5.S02:10-10:E:NO_SPREAD; rows:MARKET:C5.S01:0-1439:0.4; rows:MARKET:C5.S01:12-12:E:ALL_COINS_EMPTY:stale; rows:MA... | C5.S02=STALE; C5.S01=STALE; C5.S03=STALE; outputs C5.S02:V-NO_SPREAD=1; C5.S02:V-STALE=0; C5.S01:V-ALL_COINS_EMPTY=1; C5.S01:V-STALE=1; C5.S03:V-BOOK_HOLE=1; C5.S03:V-STALE=1 |
| E332 | C5: NO_DIRECTION, a reason its edition 2 card no longer names | rows:MARKET:C5.S04:11-11:E:NO_DIRECTION | C5.S04=REFUSED |
| E340 | C6 (edition 3): every setting; S11 and S12 with no value all day (NO_HISTORY), NEVER beside | rows:BTC:C6.S01:0-1439:1.5; rows:BTC:C6.S02:0-1439:1.5; rows:BTC:C6.S03:0-1439:1.5; rows:BTC:C6.S04:0-1439:1.5; rows:BTC:C6.S05:0-1439:1.5; rows:BTC:C6.S06:0... | C6.S01=OK; C6.S02=OK; C6.S03=OK; C6.S04=OK; C6.S05=OK; C6.S06=OK; C6.S07=OK; C6.S08=OK; C6.S09=OK; C6.S10=OK; C6.S11=STOPPED; C6.S12=STOPPED; outputs C6.S01:V-SOE=0; C6.S01:V-COV=1440; C6.S07:V-SOE=0; C6.S11:V-NO_HISTORY=1440; C6.S11:V-NEVER=NEVER; C6.S12:V... |
| E341 | C6: each of its reasons once, above the top level 0 | rows:BTC:C6.S01:0-1439:1.5; rows:BTC:C6.S01:600-600:E:TOP_HOLE; rows:BTC:C6.S02:0-1439:1.5; rows:BTC:C6.S02:601-601:E:NO_MOVE; rows:MARKET:C6.S07:0-1439:0.9;... | C6.S01=STALE; C6.S02=STALE; C6.S07=STALE; C6.S08=STALE; C6.S12=STALE; outputs C6.S01:V-TOP_HOLE=1; C6.S01:V-STALE=1; C6.S02:V-NO_MOVE=1; C6.S02:V-STALE=0; C6.S07:V-NO_INPUT=1; C6.S08:V-FEW_COINS=1; C6.S08:V-SOE=1; C6.S12:V-NO_VALUES=1; C6.S12:V-STALE=0 |
| E342 | C6 live: the first TOP_HOLE of a silence read at a fire | m:06:30; rows:BTC:C6.S05:0-1439:0.5; rows:BTC:C6.S05:390-529:E:TOP_HOLE | C6.S05=STALE; outputs C6.S05:V-TOP_HOLE=1; C6.S05:V-STALE=1; C6.S05:V-COV=390 |
| E343 | C6: a reason only the book cards name | rows:BTC:C6.S01:100-100:E:BOOK_HOLE | C6.S01=REFUSED |
| E350 | C7: every setting; S08 with no value all day (NO_HISTORY), NEVER beside | rows:MARKET:C7.S01:0-1439:0.3; rows:MARKET:C7.S02:0-1439:0.3; rows:MARKET:C7.S03:0-1439:0.3; rows:MARKET:C7.S04:0-1439:0.3; rows:MARKET:C7.S05:0-1439:0.3; ro... | C7.S01=OK; C7.S02=OK; C7.S03=OK; C7.S04=OK; C7.S05=OK; C7.S06=OK; C7.S07=OK; C7.S08=STOPPED; outputs C7.S08:V-NO_HISTORY=1440; C7.S08:V-NEVER=NEVER; C7.S08:V-COV=0; C7.S08:V-STALE=0; C7.S01:V-SOE=0 |
| E351 | C7: every coin top silent (stale) and a fresh ALL_COINS_EMPTY above the level 0 | rows:MARKET:C7.S01:0-1439:0.3; rows:MARKET:C7.S01:800-800:E:TOP_HOLE; rows:MARKET:C7.S02:0-1439:0.3; rows:MARKET:C7.S02:801-801:E:ALL_COINS_EMPTY:fresh | C7.S01=STALE; C7.S02=STALE; outputs C7.S01:V-TOP_HOLE=1; C7.S01:V-STALE=1; C7.S02:V-ALL_COINS_EMPTY=1; C7.S02:V-STALE=0 |
| E352 | C7 S08 on a part day: no value so far, read at a fire | m:12:00; rows:MARKET:C7.S08:0-1439:E:NO_HISTORY | C7.S08=STALE; outputs C7.S08:V-NO_HISTORY=721; C7.S08:V-COV=0; C7.S08:V-ZSHARE=EMPTY:NO_VALUE |
