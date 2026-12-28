# HEALTH part P5: set 5, depth and top (C4, C12, D1, D2, D3, D4, D5)

The JUDGE lane H2, 5 Oct 2026, PAPER F258. HEALTH edition 5 (CARD_HEALTH_V5.md) over the 58 settings of the seven producers of set 5, on the editions the l0b ledger names on both built days at 10:25 UTC (CARD_HEALTH_V3.md part 6). Files: registers/SETTINGS_HEALTH_P5.tsv (SETTINGS_HEALTH_V3.tsv whole and 58 rows), registers/EDGES_HEALTH_P5.tsv (EDGES_HEALTH_V5_BASE.tsv whole and the 21 cases below), this card. No new code: each input is its settings rows and its card.

## The settings (SETTINGS_HEALTH_P5.tsv)

| Producer (module, card) | Settings | Scope | Stale reasons (stale_rule) | Reasons (the card's Empty-reasons line) |
|---|---|---|---|---|
| C4 (prod_C4_v1, CARD_C4_V2) | 11: S01 to S05 every coin, S06 to S11 BTC | coin | TOP_HOLE | NO_ROSTER, NO_FILE, TOP_HOLE, NO_MOVE, NO_READER |
| C12 (prod_C12_v2, CARD_C12_V3) | 2, every coin (S01, S02; S03 to S13 left the producer by ruling 5, rebuilt 09:37 UTC) | coin | TOP_HOLE | NO_ROSTER, NO_FILE, TOP_HOLE |
| D1 (prod_D1_v1, CARD_D1_V1) | 10, every coin | coin | BOOK_HOLE | NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT |
| D2 (prod_D2_v1, CARD_D2_V1) | 5: S01 to S03 coin, S04 and S05 the market | coin, market | BOOK_HOLE | NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, ALL_COINS_EMPTY, THIN_HISTORY, FLAT_HISTORY |
| D3 (prod_D3_v3, CARD_D3_V4; the same rows as prod_D3_v2, rebuilt 10:07 and 10:12 UTC) | 17: S01 to S15 coin, S16 and S17 the market | coin, market | BOOK_HOLE | NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, ALL_COINS_EMPTY, NO_LEVELS, THIN_HISTORY, FLAT_HISTORY |
| D4 (prod_D4_v1, CARD_D4_V3) | 12: S01 to S11 coin, S12 the market | coin, market | BOOK_HOLE | NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, ALL_COINS_EMPTY, NO_FLOW |
| D5 (prod_D5_v1, CARD_D5_V1) | 1, the market (the latch) | market | BOOK_HOLE | NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, ALL_COINS_EMPTY, THIN_HISTORY, FLAT_HISTORY |

- Modules: the l0b ledger of both built days (the same edition on 17 Sep and 20 Jul, else refused); cards: the newest card of each producer in registers, checked to have the reasons of the card its edition names (mk_settings_h2_v4.py). Scope and stale reasons as in part P3 (the census of job 6084 on the rebuilt files, each card's stale stamp; job 5958 before the rebuilds the census of job 5958, each card's stale stamp; on the two built days no value and no empty of these producers is stamped stale). D3 names NO_LEVELS as an empty reason, HEALTH names it as a flag: counted as '.empty.NO_LEVELS', never passed on (case E541).
- Every pair of the seven producers has one row at each of the 1,440 minute ends on 17 Sep and 20 Jul (rule 1 reads them all).

## The levels (rule 10c; ruling B's level days 6 to 19 Jul are not built: the two built days stand in)

Measured as in part P3 (levels_he4_v1r.py b7f077e98b14e749, job 6084 on the rebuilt files, 17 Sep and 20 Jul, a pair with no value all day or a NO_FILE row left out). Every seen rule of set 5 is at 0 on both days: no pair of C4, C12, D1, D2, D3, D4 or D5 had a stale or empty minute end except the ones left out.

| Seen rule (settings) | Level | 17 Sep | 20 Jul | Pairs kept, left out |
|---|---|---|---|---|
| C4 top, TOP_HOLE (S01 to S10) | 0 | 0 | 0 | 492; 8 with NO_FILE (S03 and S05 on 20 Jul: AERO, CRV, DASH, ETC at 00:00) |
| C4 S11, implied vol, no reader (NO_READER) | 0 (OPEN V) | no value | no value | 0; 2 with no value all day |
| C12 top, TOP_HOLE (S01, S02) | 0 | 0 | 0 | 196 |
| D1 book (all 10) | 0 | 0 | 0 | 980 |
| D2 book (all 5) | 0 | 0 | 0 | 298 |
| D3 book (all 17) | 0 | 0 | 0 | 1,474 |
| D4 book (all 12) | 0 | 0 | 0 | 1,080 |
| D5 its input row (S01) | 0 | 0 | 0 | 2 |

- OPEN V and OPEN T as in part P3 (recommended A: level 0 where no pair is kept; the two built days now, re-measured on 6 to 19 Jul when built: about 7,100 s of runner time to compute them now by the 20 Jul build seconds (509.1 s a day for the seven)).
- The break level_of_producer cannot fail on a case of this part: every level of set 5 is 0, the level of each producer's first row (its 7 failures are V3's cases, as edition 3).



## Part 5, the tests of part P5 on edition 5 (5 Oct 2026, 10:25 to 10:31 UTC)

| Test | What runs | Result |
|---|---|---|
| T2 | prove_HEALTH_v5.py --t2 --settings SETTINGS_HEALTH_P5.tsv (945105d8d2298707) --edges EDGES_HEALTH_P5.tsv (f7c9353c096ece71) --card CARD_HEALTH_V5.md,CARD_HEALTH_P5.md --selftest (from code/) | SELFTEST: ALL EXPECTATIONS HOLD; EDGES HEALTH: 113 cases, 87 settings: PASS (25.9 s, the draft of this card, the same case rows; on this card: the return gives the line) |
| T1 | job 6134 on the Mac, 6 workers, plants health5_plants_P5_r2 | PASS: 113 cases (5.8 s planted, 11.1 s run) |
| Breaks | job 6134, each applied once in each pool worker | level_of_producer FAIL (7: V3's N3a, N3b, E30, E31, E41, E45, E54; no case of this part can catch it: every level of set 5 is 0, the level of each producer's first row); stale_by_reason FAIL (20); no_dead_stream FAIL (9: E66, E70); coin_level_is_level FAIL (2: E64, E65); fire_rows_floored FAIL (3: E61, E63, E532); settings_v3 (rule 20), each of the 21 cases of the part run alone: 21 of 21 fail (the part's setting is not in V3, the run stops: KeyError) |
| T3 | job 6134 on the built days 17 Sep and 20 Jul (the l0b files, never day()): every output against the recompute written apart (oracle_HEALTH_v5's rules on the real rows), the step 1 measure (m2 of job 6084) and edition 4 (prod_HEALTH_v4.day on the same rows) | EQUAL for every producer on both days: values (17 Sep, 20 Jul) C4 4,182 and 4,352 (246 and 256 pairs), C12 1,440 and 1,500 (96, 100), D1 7,680 and 8,000 (480, 500), D2 2,774 and 2,888 (146, 152), D3 14,440 and 15,040 (722, 752), D4 9,522 and 9,918 (529, 551), D5 19 and 19 (1, 1); the step 1 measure EQUAL (C4 2,706 and 2,816 counts, C12 864 and 900, D1 4,800 and 5,000, D2 1,898 and 1,976, D3 10,108 and 10,528, D4 6,348 and 6,612, D5 13 and 13); edition 4 EQUAL (every output but '.coin_level_off'; no DEAD_STREAM pair: set 5 has no witness) |
| States | the same jobs | 17 Sep: OK at every pair but C4.S11 BTC STOPPED (NO_READER at 1,440 of 1,440: no reader of the implied vol, its own rows) and D5.S01 OK flagged NO_LEVELS (the latch 0 at 1,440 of 1,440, its 14 days not known: OPEN K). 20 Jul: C4.S11 STOPPED; C4.S03 and C4.S05 STALE at AERO, CRV, DASH and ETC (one NO_FILE at the 00:00 minute end in C4's own rows, the 24 h window reaching the day before; the same 4 coins the July builders' check names for 18 Jul); every other pair OK |
| T4 | every row through stamp_rows | 0 faults, the stamper refused 2 of 2 on each day: C4 3,690 and 3,840 stamps, C12 1,248 and 1,300, D1 6,720 and 7,000, D2 2,482 and 2,584, D3 12,996 and 13,536, D4 8,464 and 8,816, D5 17 and 17 |
| T5 | day() twice | SAME on each day (17 Sep, 20 Jul): C4 71c7953322d1102c, c62a11fe86715f05; C12 dff15401e30032d0, d155f08135a636bc; D1 96ad061e5c9dcbe5, b6d5c402635ba549; D2 ddeeed8f0529fd25, 43ccad709fcb1bf0; D3 861930238bc4e384, 3250e5836a874bd1; D4 b8c313a3f6a0b587, df4bc88422d605b6; D5 62d1105b258d3e86, d6ad30f967d2d8c2 |

- Before the rebuilds (edition 4, jobs 5972 and 5973 at 09:18 UTC; edition 5, jobs 6025 to 6027 at 09:55 UTC, on SETTINGS_HEALTH_P5 r1 with C12 edition 1 and D3 edition 2, kept in registers/_superseded_H2): every test passed the same way (T1 114 cases; T3 EQUAL; C12.S03 to S13 STOPPED at every coin, NO_DEFINITION at 1,440 of 1,440). C12 edition 2 (09:37 UTC) took S03 to S13 out (ruling 5): the part was re-made on it, and on D3 edition 3 (the same rows, its card V4).
- The tools (work_H2/tools on the SSD): census_h2_v1.py 2393a5aa0731b601, mk_settings_h2_v4.py 8b860ae9d3076e92, mk_edges_h2_v5r2.py d2824cc9eb331a10; the measure levels_he4_v1r.py b7f077e98b14e749 (HB0's).

## The cases (E501 to E562)

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E501 | C4: every setting; S11 with no value all day (NO_READER), NEVER beside | rows:BTC:C4.S01:0-1439:0.7; rows:BTC:C4.S02:0-1439:0.7; rows:BTC:C4.S03:0-1439:0.7; rows:BTC:C4.S04:0-1439:0.7; rows:BTC:C4.S05:0-1439:0.7; rows:BTC:C4.S06:0... | C4.S01=OK; C4.S02=OK; C4.S03=OK; C4.S04=OK; C4.S05=OK; C4.S06=OK; C4.S07=OK; C4.S08=OK; C4.S09=OK; C4.S10=OK; C4.S11=STOPPED; outputs C4.S11:V-NO_READER=1440; C4.S11:V-NEVER=NEVER; C4.S11:V-COV=0; C4.S11:V-STALE=0; C4.S01:V-SOE=0; C4.S06:V-SOE=0 |
| E502 | C4: TOP_HOLE, NO_MOVE and NO_FILE at 00:00 above the top level 0 | rows:BTC:C4.S01:0-1439:0.7; rows:BTC:C4.S01:300-300:E:TOP_HOLE; rows:BTC:C4.S02:0-1439:0.7; rows:BTC:C4.S02:301-301:E:NO_MOVE; rows:BTC:C4.S03:0-1439:0.7; ro... | C4.S01=STALE; C4.S02=STALE; C4.S03=STALE; outputs C4.S01:V-TOP_HOLE=1; C4.S01:V-STALE=1; C4.S02:V-NO_MOVE=1; C4.S02:V-STALE=0; C4.S03:V-NO_FILE=1; C4.S03:V-STALE=0; C4.S03:V-LAST=1439 |
| E503 | C4 S11 on a part day: no reader, read at a fire | m:12:00; rows:BTC:C4.S11:0-1439:E:NO_READER | C4.S11=STALE; outputs C4.S11:V-NO_READER=721; C4.S11:V-COV=0 |
| E504 | C4: a reason only the book cards name | rows:BTC:C4.S01:100-100:E:BOOK_HOLE | C4.S01=REFUSED |
| E511 | C12: one TOP_HOLE above the top level 0; S02 at 0 all day, the 14 days not known | rows:BTC:C12.S01:0-1439:3; rows:BTC:C12.S01:1000-1000:E:TOP_HOLE; rows:BTC:C12.S02:0-1439:0; lvday:none | C12.S01=STALE; C12.S02=OK; flags C12.S02=NO_LEVELS:BTC; outputs C12.S01:V-TOP_HOLE=1; C12.S01:V-STALE=1; C12.S02:V-ZERO=1440; C12.S02:V-ZSHARE=1.0000 |
| E520 | D1: every setting a value at every minute end, at the book level 0 | rows:BTC:D1.S01:0-1439:0.05; rows:BTC:D1.S02:0-1439:0.05; rows:BTC:D1.S03:0-1439:0.05; rows:BTC:D1.S04:0-1439:0.05; rows:BTC:D1.S05:0-1439:0.05; rows:BTC:D1.... | D1.S01=OK; D1.S02=OK; D1.S03=OK; D1.S04=OK; D1.S05=OK; D1.S06=OK; D1.S07=OK; D1.S08=OK; D1.S09=OK; D1.S10=OK; outputs D1.S01:V-SOE=0; D1.S01:V-COV=1440; D1.S06:V-ZERO=0 |
| E521 | D1: BOOK_HOLE and BAD_INPUT above the book level 0 | rows:BTC:D1.S01:0-1439:0.05; rows:BTC:D1.S01:200-202:E:BOOK_HOLE; rows:BTC:D1.S06:0-1439:0.05; rows:BTC:D1.S06:203-203:E:BAD_INPUT; rows:BTC:D1.S02:0-1439:0.05 | D1.S01=STALE; D1.S06=STALE; D1.S02=OK; outputs D1.S01:V-BOOK_HOLE=3; D1.S01:V-STALE=3; D1.S01:V-RUN=3; D1.S06:V-BAD_INPUT=1; D1.S06:V-STALE=0; D1.S02:V-SOE=0 |
| E522 | D1 live: the first BOOK_HOLE of a silence read at a fire | m:06:30; rows:BTC:D1.S03:0-1439:0.05; rows:BTC:D1.S03:390-529:E:BOOK_HOLE | D1.S03=STALE; outputs D1.S03:V-BOOK_HOLE=1; D1.S03:V-STALE=1; D1.S03:V-COV=390 |
| E523 | D1 live: one minute before the silence | m:06:29; rows:BTC:D1.S03:0-1439:0.05; rows:BTC:D1.S03:390-529:E:BOOK_HOLE | D1.S03=OK; outputs D1.S03:V-SOE=0; D1.S03:V-COV=390 |
| E524 | D1: a reason only the top cards name | rows:BTC:D1.S01:100-100:E:TOP_HOLE | D1.S01=REFUSED |
| E530 | D2: every setting a value at every minute end | rows:BTC:D2.S01:0-1439:0.2; rows:BTC:D2.S02:0-1439:0.2; rows:BTC:D2.S03:0-1439:0.2; rows:MARKET:D2.S04:0-1439:1.5; rows:MARKET:D2.S05:0-1439:1.5 | D2.S01=OK; D2.S02=OK; D2.S03=OK; D2.S04=OK; D2.S05=OK; outputs D2.S01:V-SOE=0; D2.S04:V-SOE=0 |
| E531 | D2: THIN_HISTORY and FLAT_HISTORY of the 24 h z, a stale ALL_COINS_EMPTY | rows:MARKET:D2.S05:0-1439:1.5; rows:MARKET:D2.S05:0-4:E:THIN_HISTORY; rows:MARKET:D2.S05:600-601:E:FLAT_HISTORY; rows:MARKET:D2.S04:0-1439:1.5; rows:MARKET:D... | D2.S05=STALE; D2.S04=STALE; outputs D2.S05:V-THIN_HISTORY=5; D2.S05:V-FLAT_HISTORY=2; D2.S05:V-STALE=0; D2.S05:V-SOE=7; D2.S05:V-RUN=5; D2.S04:V-ALL_COINS_EMPTY=1; D2.S04:V-STALE=1 |
| E532 | D2: a row off its minute end (rows per fire) | rows:BTC:D2.S01:0-1439:0.2; rows:BTC:D2.S01:719-719:AT:30 | D2.S01=REFUSED |
| E540 | D3: every setting a value at every minute end | rows:BTC:D3.S01:0-1439:250000; rows:BTC:D3.S02:0-1439:250000; rows:BTC:D3.S03:0-1439:250000; rows:BTC:D3.S04:0-1439:250000; rows:BTC:D3.S05:0-1439:250000; ro... | D3.S01=OK; D3.S02=OK; D3.S03=OK; D3.S04=OK; D3.S05=OK; D3.S06=OK; D3.S07=OK; D3.S08=OK; D3.S09=OK; D3.S10=OK; D3.S11=OK; D3.S12=OK; D3.S13=OK; D3.S14=OK; D3.S15=OK; D3.S16=OK; D3.S17=OK; outputs D3.S01:V-SOE=0; D3.S16:V-SOE=0; D3.S16:V-COV=1440 |
| E541 | D3: its NO_LEVELS reason counted, never HEALTH flag; THIN_HISTORY and FLAT_HISTORY of S17 | rows:BTC:D3.S09:0-1439:12.5; rows:BTC:D3.S09:50-51:E:NO_LEVELS; rows:MARKET:D3.S17:0-1439:0.8; rows:MARKET:D3.S17:0-0:E:THIN_HISTORY; rows:MARKET:D3.S17:1-1:... | D3.S09=STALE; D3.S17=STALE; outputs D3.S09:V-NO_LEVELS=2; D3.S09:V-STALE=0; D3.S09:V-SOE=2; D3.S17:V-THIN_HISTORY=1; D3.S17:V-FLAT_HISTORY=1; D3.S17:V-RUN=2 |
| E542 | D3: a BOOK_HOLE stale above the book level 0 | rows:BTC:D3.S01:0-1439:250000; rows:BTC:D3.S01:1439-1439:E:BOOK_HOLE | D3.S01=STALE; outputs D3.S01:V-BOOK_HOLE=1; D3.S01:V-STALE=1; D3.S01:V-LAST=1438; D3.S01:V-RUN=1 |
| E550 | D4: every setting a value at every minute end | rows:BTC:D4.S01:0-1439:0.15; rows:BTC:D4.S02:0-1439:0.15; rows:BTC:D4.S03:0-1439:0.15; rows:BTC:D4.S04:0-1439:0.15; rows:BTC:D4.S05:0-1439:0.15; rows:BTC:D4.... | D4.S01=OK; D4.S02=OK; D4.S03=OK; D4.S04=OK; D4.S05=OK; D4.S06=OK; D4.S07=OK; D4.S08=OK; D4.S09=OK; D4.S10=OK; D4.S11=OK; D4.S12=OK; outputs D4.S01:V-SOE=0; D4.S12:V-SOE=0 |
| E551 | D4: NO_FLOW, BOOK_HOLE and a stale ALL_COINS_EMPTY above the level 0 | rows:BTC:D4.S11:0-1439:1.2; rows:BTC:D4.S11:30-30:E:NO_FLOW; rows:BTC:D4.S01:0-1439:0.15; rows:BTC:D4.S01:31-31:E:BOOK_HOLE; rows:MARKET:D4.S12:0-1439:0.05; ... | D4.S11=STALE; D4.S01=STALE; D4.S12=STALE; outputs D4.S11:V-NO_FLOW=1; D4.S11:V-STALE=0; D4.S01:V-BOOK_HOLE=1; D4.S01:V-STALE=1; D4.S12:V-ALL_COINS_EMPTY=2; D4.S12:V-STALE=2 |
| E560 | D5: the latch at 0 all day, the 14 days not known | rows:MARKET:D5.S01:0-1439:0; lvday:none | D5.S01=OK; flags D5.S01=NO_LEVELS:MARKET; outputs D5.S01:V-ZERO=1440; D5.S01:V-ZSHARE=1.0000; D5.S01:V-SOE=0 |
| E561 | D5: an input row stale BOOK_HOLE above the level 0 | rows:MARKET:D5.S01:0-1439:1; rows:MARKET:D5.S01:800-800:E:BOOK_HOLE | D5.S01=STALE; outputs D5.S01:V-BOOK_HOLE=1; D5.S01:V-STALE=1; D5.S01:V-ZERO=0; D5.S01:V-COV=1439 |
| E562 | D5: 0 all day, the 14 days mostly non-zero | rows:MARKET:D5.S01:0-1439:0; lv:MARKET:D5.S01:20000:160:0 | D5.S01=STOPPED; outputs D5.S01:V-ZERO=1440; D5.S01:V-NEVER=STOPPED; D5.S01:V-COV=1440 |
