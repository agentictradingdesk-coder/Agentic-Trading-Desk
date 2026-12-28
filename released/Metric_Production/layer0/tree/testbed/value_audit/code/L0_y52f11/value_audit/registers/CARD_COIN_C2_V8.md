# COIN_C2 coin_wave: the card (edition 8)

**Edition 8 (ARC for the JUDGE, 7 Oct 2026, board spX; a driver edition, the producer unchanged)** = CARD_COIN_C2_V7.md (bf2cc750de34ca08) with ONE change: the driver edition 9 (work_ARC/speed/c2/drive_l0b_COIN_C2_v9_anyday.py adf5c39c14d377c9) also reads a part whose banner names an edition of a set that writes the same text as the edition in force (C13: prod_C13_v2 391178e37f7f9c76 and its speed edition prod_C13_v3 50cb8805e367d376, row 94); edition 8 read only the edition in force, so since C13 v3's install D-1's C13 part (built by v2) stopped it. An edition in force outside its set reads its own parts only.

| test | job | result |
|---|---|---|
| T5 whole text | job 9058 (exit 0 for COIN_C2; driver 9, 2 workers, the cache of job 8945, the pool's banner; C13 v3 in force): 19 Jul r6 56cbdabe6d934137 = built 56cbdabe6d934137 (D-1 18 Jul r6), 20 Jul r7 e11140e2aff60e0e = built, 21 Jul r7 ba27dcf18e6733b7 = built; the C13 parts read name prod_C13_v2 | PASS |
| cost | job 9058: 20 Jul cpu 12.0 s, max RSS 2,189 MB; 21 Jul 12.4 s, 1,928 MB; 19 Jul 50.0 s (the cache missing 4 Jul: computed once) | |

Edition 7 follows.

# COIN_C2 coin_wave: the card (edition 7)

**Edition 7 (ARC for the JUDGE, 7 Oct 2026, board spX; FOR ARC 11:41:44Z and 12:31:06Z (2) cpu at most 250 s: a driver edition, the producer unchanged)** = CARD_COIN_C2_V6.md (99085d10b85093fd) with TWO changes, where the inputs come from: the driver edition 8 (work_ARC/speed/c2/drive_l0b_COIN_C2_v8_anyday.py 66f118fa3fc8a85b, on editions 6 and 7: 2a61a6641d3cab60, b5bef8d0e0d37e31) (1) reads A1's S08 and S09, E2's S02 and C13's close (S01: D whole, D-1 at its 00:00) of D-1 and D from their BUILT PARTS (the build's l0b root {ROOT}, then the newest version of the day, then the sealed day; each part's banner must name the producer, its edition in force and the day, and its whole text's sha16 the manifest part's text_sha16), restored exactly and in the computed order (the coins in the order of the day's roster, each coin's rows by as_of: probe job 8954 on 20 and 21 Jul: A1 int, E2 and C13 Decimal, the rows equal to the computed ones), never A1, E2 and C13 computed again inside the job; (2) gives LEVELS v4's Source (the A1 values of the 15 days before D, through prod_A1_v1, the ruled pin) a WRITABLE cache, LEVELS v4's own A1Source cache (<name>_<input_key>.pkl.gz; key bc56f33ce65f8129 = A1 v1's files, the store, the forensics folder, the cache format; written once where missing, tmp then rename) in place of cache=None: the build runs with VOLAT_FOR = work_BLD/root_phase1, whose key the read-only cache levels_v2/cache (key 6e7850f0cab0586e) never matched, so every build recomputed those 15 days. The pickle for TRUTH_COPIES is no longer written (OUT '-'; TRUTH_COPIES edition 9 of its card reads the part). The producer code/prod_COIN_C2_v5.py 33504a5016fc758c, every rule, value and stamp, unchanged.

| test | job | result |
|---|---|---|
| T5 whole text | job 8988 (exit 0, driver 8, 2 workers, the cache filled by job 8945, through run_banner_v2.py aef3e4c048b3a098, the pool's banner): 21 Jul r7 ba27dcf18e6733b7 = built ba27dcf18e6733b7, 20 Jul r7 e11140e2aff60e0e = built e11140e2aff60e0e (2,344,320 rows each); job 8945 (driver 7: the cache alone, the inputs computed): the same texts, cold and warm | PASS |
| cost | job 8988: 21 Jul wall 10.2 s, cpu 12.4 s, max RSS 1,934 MB (inputs 1.5 s, day() 2.9 s); 20 Jul wall 10.7 s, cpu 13.1 s, max RSS 2,227 MB; job 8945 (driver 7): cold cache cpu 484.6 s, warm 150.2 and 189.4 s; pool 8834 on 21 Jul: cpu 935.4 s, wall 249.2 s, peak 6,826 MB (LEVELS 205.6 s of 238.8 s of inputs) | cpu 935 -> 13 s |
| the cache | what: LEVELS v4's A1Source summaries and day rows of each day (A1sum2_<d>, A1day_<d>, about 5 MB a day); where: ${DATA_DRIVE}/judge_scratch/cache_l0b/levels_v4_inputs (the SSD; seeded at the install from job 8945's 32 files, the same key); key: input_key in the name; check: the key (A1 v1's sha16s, store, forensics, format); maker: the build itself (a missing day computed once, about 25 s at 8 workers) or the PREP DAY step | |
| T1 to T4 | carried: the producer and its rules unchanged (edition 6's job 8687) | as below |

Edition 6 follows.

# COIN_C2 coin_wave: the card (edition 4)

**Edition 6 (ARC for the JUDGE, 6 Oct 2026, board im; FOR ALL 21:41:50Z, FOR ARC 23:06:02Z (A): an import-only edition with ONE ruled pin)** = CARD_COIN_C2_V5.md (7c45dce55fd40196) with this one line: A1, E2 and C13 are loaded through the one loader, code/edition_loader_v1.py 175ef84d1e97c41a (EL.load(P): the newest row of P in registers/PRODUCER_EDITIONS.tsv), and LEVELS stays LEVELS edition 4 by name, code/prod_LEVELS_v4.py a0ffb5c1a6cfcc45, the RULED pin (registers/GUARD_PINS_RULED_V1.tsv da19d97825450f33: rule 3 reads LEVELS edition 4's cut 3, the quartiles; LEVELS edition 9 gives the fifths); producer code/prod_COIN_C2_v5.py 33504a5016fc758c; its day driver work_ARC/im_ed/drivers/drive_l0b_COIN_C2_v5_anyday.py (A1 and E2 of D-1 and D through the loader). Every rule, value, setting, case and name unchanged.

**Edition 5 (A1E for the JUDGE, 6 Oct 2026, board PLAN_v54 item 2f)** = CARD_COIN_C2_V4.md (ad2d4fb3c4bb0ce9) with this one line: A1 is computed through A1's edition in force, code/prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16: every A1 value at a moment when the whole market's liquidation stream has been silent over T = 960 s is stale), so the A1 rows COIN_C2 computes inside itself carry A1's own file's stale stamp (registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5); producer code/prod_COIN_C2_v3.py f9b571f802d1c08d (the build: work_A1E/drive_l0b_COIN_C2_v3_anyday.py, which runs A1 itself); every rule, setting, case and answer unchanged.

Edition 4 = edition 3 (CARD_COIN_C2_V3.md 65dabcb8fee2584a) with the results of its tests: part 1 the scale (T6 of 17 Sep and 20 Jul), part 5c every test line. No rule changed. EDITION 3: Edition 3 = edition 2 (CARD_COIN_C2_V2.md dd062f9ef5f0b71c) with one rule changed: rule 3, the coin's floor, is LEVELS EDITION 4's cut 3 at min_count 100 (CARD_LEVELS_V5.md 5a97fbadc79c62a3 rule 8; the owner's ruling 9 of 5 Oct 2026 08:50Z, OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100: "LEVELS min_count: 100 (a scale for 46 of 48 coins; 2,016 gave 3)"); edition 2 read LEVELS edition 1 at min_count 2,016. The producer is prod_COIN_C2_v2.py 8ddfb95274f4afee (edition 1's code, every line kept, with levels_day on prod_LEVELS_v4.py a0ffb5c1a6cfcc45), the prover prove_COIN_C2_v2.py 86ccd1ce830af37a, the floors' own T3 t3floor_C2_v1.py; the reading oracle_COIN_C2_v2.py (the cases plant their floors: no case changes). O4 is ruled. Every other rule, setting, case and name is edition 2's.

Producer COIN_C2 (class 'coin register', REST_CLASSES_V1.tsv e4721f099c15a968): 14 metrics in 14 settings, and the same 14 at the fire (the '_f' metrics, the same producer's at(e)). Built on A1 liq_dollars, E2 open_interest, C13 minute_price and LEVELS. Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 5 Oct 2026). Written from registers/BRIEF_COIN_V1.md, the keyed card C2 of coin1_20261002/COIN_METRICS_CARDS_V1.md (64de7cb05242a0be, lines 68 to 101, KEYED 5336: its one-sentence DEFINITION and its fixture) and A1's example (registers/CARD_A1_V3.md). The cards' code, stores and proofs are not a source. No measured number is written here: the scale and the limits come from the test run (T6).

## 1. Purpose and meaning

**What it is.** For one coin, at each minute end m: the coin's own liquidation wave clock. The definition (the keyed card): the market's wave clock (a wave minute = the roster's long-liquidation dollars of the minute at or over 100,000; the wave remembered 14 minutes) read on THIS coin's own liquidations with the floor scaled to this coin: a coin wave minute = the coin's long-liquidation dollars of the minute at or over its own floor; the wave runs while a wave minute lies in the last 14; it begins at a wave minute with none in the 14 before; and the coin's open interest change from the minute before its own wave began to this minute, as a share of that open interest and in dollars. The short side is mirrored on the short liquidations. The coin's floor comes from LEVELS (the brief): the coin's own scale from its own 14 days before (LEVELS edition 4: a scale needs 100 non-zero minutes, the owner's ruling 9).

**What it is used for.** Is this coin being flushed now on its own clock, whatever the market does. A coin can flush alone; a market wave (A4) can leave a coin untouched. The open interest change says how far the flush has gone: much of the coin's leverage has left, or positions are still piling in.

**How to read it.**
- wave_now 1: this minute's liquidations of the coin reached its floor; 0: the coin was seen and stayed under it. Empty: not known, the reason says why. Never read empty as 0.
- min_since_wave 0: the wave minute is now; 1 to 14: the last wave minute was that many minutes ago; empty NO_WAVE: no wave minute in the last 15 minutes: the coin is quiet on its own clock.
- wave_min_15m: how many of the last 15 minutes (m - 14 to m) were wave minutes, 0 to 15.
- wave_age: minutes since the wave's first minute (0 on it); empty NO_WAVE when no wave runs.
- oi_chg_share very negative: much of the coin's open interest has left since its wave began (the flush far along); near 0 or positive: positions are still there or piling in. oi_chg_usd: the same change in dollars at this minute's close.
- The floor is per coin, per side and per day, fixed for the whole day: LEVELS's cut 3 of the coin's own minute dollars of that side over the 14 days before (the top quarter of its non-zero minutes starts above it). A coin without enough history (fewer than 100 non-zero minutes of that side in the 14 days, ruling 9) has no floor: its wave settings are empty all day (FEW_VALUES or NOT_FILLED). The liquidation dollars themselves (S01, S08) need no floor.
- It is thin: a coin's liquidation minutes are a small share of its minutes; most minutes read wave_now 0 and NO_WAVE.
- At a fire, every setting shows the last full minute (up to 60 s old); the clock on the 60 s windows ending at the fire is beside.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)









**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every setting is a coin's, read at the minute end; the '_f' twin of each metric is the same setting read at a fire (at(e), rule 20). The input of the long side is A1's S08 with LEVELS's A1.S08 cut 3 as the floor; of the short side A1's S09 with A1.S09 cut 3.

| Setting | Side | Quantity | Window | Scope | Read at | Metrics |
|---|---|---|---|---|---|---|
| S01 | long | the coin's long liquidation dollars of the minute | 60 s | coin | minute end | c2_liq_long_usd, c2_liq_long_usd_f |
| S02 | long | wave now: 1 when the minute is a wave minute, else 0 | the minute m | coin | minute end | c2_long_wave_now, c2_long_wave_now_f |
| S03 | long | minutes since the last wave minute | 15 minutes, m - 14 to m | coin | minute end | c2_long_min_since_wave, c2_long_min_since_wave_f |
| S04 | long | wave minutes in the window | 15 minutes, m - 14 to m | coin | minute end | c2_long_wave_min_15m, c2_long_wave_min_15m_f |
| S05 | long | the wave's age, minutes since its first minute | the wave | coin | minute end | c2_long_wave_age, c2_long_wave_age_f |
| S06 | long | open interest change since the minute before the wave began, a share of that open interest | the wave | coin | minute end | c2_long_oi_chg_share, c2_long_oi_chg_share_f |
| S07 | long | the same change in dollars at the minute's close | the wave | coin | minute end | c2_long_oi_chg_usd, c2_long_oi_chg_usd_f |
| S08 | short | the coin's short liquidation dollars of the minute | 60 s | coin | minute end | c2_liq_short_usd, c2_liq_short_usd_f |
| S09 | short | wave now | the minute m | coin | minute end | c2_short_wave_now, c2_short_wave_now_f |
| S10 | short | minutes since the last wave minute | 15 minutes | coin | minute end | c2_short_min_since_wave, c2_short_min_since_wave_f |
| S11 | short | wave minutes in the window | 15 minutes | coin | minute end | c2_short_wave_min_15m, c2_short_wave_min_15m_f |
| S12 | short | the wave's age | the wave | coin | minute end | c2_short_wave_age, c2_short_wave_age_f |
| S13 | short | open interest change since the minute before the wave began, a share | the wave | coin | minute end | c2_short_oi_chg_share, c2_short_oi_chg_share_f |
| S14 | short | the same change in dollars | the wave | coin | minute end | c2_short_oi_chg_usd, c2_short_oi_chg_usd_f |

Notes: S01 and S08 are A1's S08 and S09 of the coin, passed through unchanged (the card's c2_liq_long_usd: the coin's long liquidation dollars of the minute; nothing is recomputed). The keyed card's "THE MARKET (derived)" (the share of roster coins in a wave, the count, the median age) is not a metric of the class: not built here.

**The scale and the limits** (T6 of edition 3's runs: job 6332 on 17 Sep 2026, job 6333 on 20 Jul 2026; the floors are LEVELS edition 4's cut 3 of the coin's own minute dollars of the 14 days before at min_count 100, in dollars of the minute; every coin's floor, its D-1 floor and its min_count 1 floor are the T6 lines of the two logs, part 5c):
- Coins with a floor. 17 Sep (48 roster coins): long 46 (AERO and VVV FEW_VALUES), short 45 (AERO, ATOM and HBAR FEW_VALUES); at min_count 1 all 48 on both sides. 20 Jul (50 roster coins): long 46, short 39; at min_count 1, 46 on each side (4 coins have no non-zero minute in their 14 days).
- The three coins that had a floor at 2,016 keep the same floor, as they must (a cut does not depend on min_count once the coin has the values): 17 Sep long BTC 30,503.5 dollars, ETH 25,099, ZEC 6,514; short BTC 28,163.5, ETH 23,011, ZEC 6,900.5; their wave minutes are edition 2's (long 34, 37, 62; short 50, 53, 118). 20 Jul long BTC 31,452, ETH 23,682.75, ZEC 3,594.25; short BTC 23,602.5, ETH 18,311.5, ZEC 4,198.
- Wave minutes (S02, S09 at 1) over all coins: 17 Sep long 322 over 40 coins, short 770 over 43 coins; 20 Jul long 406 over 45 coins, short 498 over 38 coins.
- A wave running (S03, S10 a value): 17 Sep long 3,693 coin-minutes, short 6,397; 20 Jul long 4,294, short 4,700. No NO_HISTORY and no ZERO_BASE on either day; shares of exactly 0 (S06, S13): 17 Sep 1 long and 1 short, 20 Jul 1 long and 2 short. 20 Jul: 16 coin-minutes THIN_FEED. FEW_VALUES all day for the coins without a floor: 17 Sep long 2,880 coin-minutes (2 coins), short 4,320 (3); 20 Jul long 5,760 (4), short 15,840 (11).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | What is read | Through | Days |
|---|---|---|---|
| A1 liq_dollars | S08 (long), S09 (short): the coin's dollars of the 60 s ending at each minute end, with reason, flags, known_at, stale | prod_A1_v1.day() (its rows as an argument) | D-1 and D |
| A1 at a fire | the coin's dollars of the 60 s ending at e, e - 60 s, ..., e - 840 s (A1's S05 long, S06 short) | A1's Coin.ev and coin_row, the function A1's day() and at() use | the day of e and D-1 |
| E2 open_interest | S02: the coin's Binance open interest at each minute end, in contracts, as the file gives it | prod_E2_v1.day() | D-1 and D |
| C13 minute_price | S01: the coin's close at each minute end (the last trade price of the 60 s ending there) | prod_C13_v1's trades rule (Coin.trades_at, trade_row: the function its day() and at() use; its book rows are not read) | D, and 00:00 of D-1 |
| LEVELS edition 4 | the cut 3 rows 'A1.S08.q3' and 'A1.S09.q3' of each coin at min_count 100 (ruling 9, CARD_LEVELS_V5 rule 8), and the cuts with min_count 1 beside (Source, levels_of, lv_for and cut_rows, the functions LEVELS v4's day() uses, window 14) | prod_LEVELS_v4.py a0ffb5c1a6cfcc45 (registers/SETTINGS_LEVELS_V4.tsv f77bcf36f3ada744), settings A1.S08 and A1.S09; A1's day summaries of the 14 days before read only from LEVELS v4's cache ${DATA_DRIVE}/judge_scratch/levels_v2/cache (the cache its l0b build read), key 6e7850f0cab0586e; LEVELS edition 1 (prod_LEVELS_v1) and its cache ${HOME_DIR}/judge_scratch/levels_cache are never read | D-1 and D |
| roster | A1's, E2's and C13's own (the week's roster file) | | the week of D-1 and of D |
| the moment e | given by the caller (a fire second) | | |

A producer built on others takes their rows as arguments (STEP2_BUILD_SKILL_V2): day(D, inputs=None) and at(e, coin, inputs=None), inputs = {"A1": {day: rows}, "E2": {day: rows}, "C13": {day: rows}, "LEVELS": {day: rows}}; an input not given is computed by calling its producer.

**Outputs**, per setting, for each coin of D's roster: a value at each of the 1,440 minute ends of D (00:00 to 23:59), and at any moment the caller names. S01 and S08: whole dollars (A1's). S02 and S09: 0 or 1. S03 and S10: minutes, 0 to 14. S04 and S11: a count, 0 to 15. S05 and S12: minutes, 0 or more. S06 and S13: a share, rounded to 6 decimals (rule 14). S07 and S14: whole dollars, signed. Or empty with its reason. With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | COIN_C2 and the producers it is built on (A1, E2, C13, LEVELS), their readers and the stamper, each with sha16 |
| source | the inputs' manifests of the days read (every file with its sha16), by name and sha16 |
| as_of | e: the minute end |
| known_at | the latest known_at of the input rows the value is made from (rule 16); e when empty |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s (A1's: the minute) |
| stale | true when the value is empty because an input it needs at m went quiet or thin (A1's or C13's TRADES_HOLE or THIN_FEED, E2's STALE_VALUE) |
| empty_reason | none, or the reason |

- Beside, switched off: '<setting>.few_off' (S02 to S07, S09 to S14: the floor from LEVELS's cuts with min_count 1, rule 23); '<setting>.oi_share_off' (S02 to S07, S09 to S14: the keyed card's floor OI-SHARE, rule 23); at a fire, '<setting>.fire_second_off' (S01 to S04, S08 to S11: the clock on the 60 s windows ending at e, e - 60 s, ..., rule 20); '<setting>.coverage' (S03 to S05, S10 to S12: the judged minutes of the span, rule 18).
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, NO_VALUE, STALE_VALUE, ZERO_BASE, FEW_VALUES, NOT_FILLED, NO_WAVE, NO_HISTORY
- Flags: USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE

NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED and BAD_INPUT are A1's (also E2's and C13's where their reads make the value). NO_VALUE, STALE_VALUE and ZERO_BASE are E2's (the open interest). FEW_VALUES and NOT_FILLED are LEVELS's (the floor). NO_WAVE and NO_HISTORY are A4's names for the same clock (no wave in the window; the wave's beginning not decidable from the minutes read). No new name is made. A1's ALL_COINS_EMPTY does not pass through: every setting is a coin's. The flags are the inputs' own (A1's USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE; E2's DUPLICATE_ROW; C13's DUPLICATE_ROW and NO_RATE_BASE), passed through with the coin's name.

## 3. Where the information comes from, and how it is processed

**Source.** The four producers, never the old record: A1's day() rows of S08 and S09 (the Tardis liquidation files of the coin's USDT and USDC contracts, the trades files for whether the coin is seen); E2's day() rows of S02 (the Binance derivative ticker's open_interest); C13's trades rule for S01 (the trades files); LEVELS's cut rows of A1.S08 and A1.S09 (A1's own values of the 14 days before). Each input reads its files only through its proven reader and checks them against their sha16.

**Processing.** Each line is a requirement; its ruling is in brackets. A minute is named by its end; "m - 3" is the minute ending 3 minutes before m.
1. The minutes read: the 2,880 minute ends of D-1 and D, 00:00 of D-1 to 23:59 of D (A4 rule 1).
2. A minute's dollars: A1's value of the coin for the side at the minute's end, S08 long and S09 short (the coin's USDT and USDC liquidation dollars of the 60 s ending there, received by then, whole dollars rounded once, half up), with A1's reason, flags, known_at and stale (A1 rules 1 to 15); each day is A1's day of that day, with its roster. S01 (S08) is that value at m, passed through unchanged [the keyed card: "the coin's long-liquidation USD of the minute"].
3. The floor of a coin for a side and a UTC day d: LEVELS's cut 3 of the coin for d, 'A1.S08.q3' (long) or 'A1.S09.q3' (short), exact: the third quartile of the coin's own non-zero minute values of that side over the 14 UTC days before d, min_count 100 (LEVELS edition 4, CARD_LEVELS_V5 rules 1 to 9, rule 8 at 100 for a coin); fixed for the whole of d [the brief: the floor per coin from LEVELS; OPEN O1: A; O4 RULED: the owner's ruling 9, min_count 100]. Empty with LEVELS's reason (FEW_VALUES, NOT_FILLED) when LEVELS has no cut for the coin. Each minute is judged with the floor of its own day: a minute of D-1 with D-1's floor [OPEN O2: A].
4. A wave minute: a minute whose dollars (rule 2) are at or over its floor (rule 3): dollars >= floor, exact. Just under is not one: with a floor of 1,000.5 the minute of 1,000 is not a wave minute and the minute of 1,001 is [the definition: "at or over its own floor"].
5. A judged minute: one whose dollars are a value and whose floor is a value. A minute not judged (its dollars empty, its floor empty, or no row of the coin that day: the coin not on that day's roster) counts as no wave minute; the coverage beside counts only judged minutes (rule 18) [A4 rule 3, the JUDGE's ruling of 4 Oct 2026 on the market's clock].
6. The minute m itself not judged: S02 to S07 (S09 to S14) are empty with the first reason that applies: A1's reason at m, then the floor's reason (LEVELS rule 10: the value's reason first); stale as A1's row at m [A4 rule 4, its O1: A].
7. The window: the 15 minutes m - 14 to m, the wave remembered 14 minutes [the definition; the keyed card's [m - 14, m] and its fixture: wave minutes at 10 and 12 keep the wave running to 26, lapsed at 27]. For the first 14 minutes of D it reaches into D-1.
8. S02 (S09) wave_now: 1 when m is a wave minute, else 0.
9. S03 (S10) min_since_wave: m less the last wave minute of the window, in minutes, 0 to 14; empty NO_WAVE when the window has none.
10. S04 (S11) wave_min_15m: the number of wave minutes in the window, 0 to 15.
11. The wave and its beginning: a wave runs at m when the window has a wave minute; a wave minute w begins a wave when none of w - 14 to w - 1 is a wave minute; w0 = the latest beginning at or before m. NO_HISTORY when the beginning cannot be decided from D-1 and D: the wave's minutes reach back, each within 14 minutes of the next, to a wave minute among the first 14 minutes of D-1 (00:00 to 00:13) with no wave minute before it [A4 rule 9, its O2: A].
12. S05 (S12) wave_age: m less w0, in minutes (0 on the wave's first minute); empty NO_WAVE when no wave runs; NO_HISTORY by rule 11.
13. The open interest: E2's S02 of the coin at a minute end (the Binance level, in contracts, exact as the file gives it), with E2's reason, flags and known_at (E2 rules 1 to 7): OI(m), and OI(w0 - 1) at the minute before the wave's first minute, from E2's day of D-1 when that minute is in D-1. No E2 row of the coin for that minute (the coin not on that day's roster): empty NO_ROSTER.
14. S06 (S13) oi_chg_share: (OI(m) - OI(w0 - 1)) / OI(w0 - 1), exact, then rounded once, half away from zero, to 6 decimals [OPEN O3: A]. Empty with the first reason that applies: rule 6's; NO_WAVE; NO_HISTORY; the reason of OI(m); the reason of OI(w0 - 1); ZERO_BASE when OI(w0 - 1) is 0 (E2's name).
15. S07 (S14) oi_chg_usd: (OI(m) - OI(w0 - 1)) x p(m), p(m) = C13's S01 of the coin at m (the price of the last trade of the 60 s ending at m, received by m; C13 rules 1 to 8); exact, then rounded once to the whole dollar, half up, a tie away from zero (A1 rule 2). Empty as S06 without ZERO_BASE (nothing is divided), then with the reason of p(m).
16. known_at: the latest known_at of the input rows read for the value: A1's rows of the judged minutes of the span and the floors' (LEVELS's cut rows); for S06 and S13 also E2's two reads; for S07 and S14 also C13's close. The span: S02 the minute m; S03 and S04 the window; S05 to S07 the minutes from w0 - 14 to m, or the window when no wave runs. An empty value has known_at = m. stale: true only for a value empty for an input's reason that is stale at m (A1's or C13's TRADES_HOLE or THIN_FEED, E2's STALE_VALUE) [A4 rule 11; E2 rule 5; C13's stamps]. S01 and S08 keep A1's own stamps.
17. Flags: the flags of the input rows read for the value, each once, sorted: A1's of the judged minutes of the span; for S06 and S13 also E2's of OI(m) and OI(w0 - 1); for S07 and S14 also C13's of p(m). An empty value carries none [A1 rule 10, A4 rule 12].
18. The coverage beside S03, S04, S05 (S10, S11, S12): the number of judged minutes of the span (rule 16), given also when the value at m is empty; for S05 empty NO_HISTORY when the age is [A4 rule 10].
19. The short side: S08 to S14 are S01 to S07 on A1's S09 and LEVELS's A1.S09 cut 3, by the same rules [the keyed card: the short side mirrored; OPEN O6: A].
20. At a fire e: every setting gives its value at the last full minute, the minute end at or before e [the keyed card's read at: a fire reads the close of the minute before it; A1 rule 12]. Beside, switched off, '.fire_second_off' for S01 to S04 and S08 to S11: S01 (S08) the coin's dollars of the 60 s ending at e (A1's S05, S06); S02 to S04 (S09 to S11) rules 4 to 10 on the 60 s windows ending at e, e - 60 s, ..., e - 840 s, each judged with the floor of the UTC day its end lies in; "minutes" then count these windows. S05 to S07 and S12 to S14 have none [OPEN O5: A, as A4's O6]. A fire exactly at a minute end gives each variant equal to its value.
21. The coins: those of D's roster, by their Binance symbols (A1 rule 14); a coin off D's roster has no row. Without a roster file every value is empty NO_ROSTER (A1 rule 8, passed through).
22. A changed file stops the run (REFUSED) and nothing is written (A1 rule 15; each input checks its own files).
23. The floors beside, switched off: '.few_off': rule 3 with LEVELS's cut 3 at min_count 1 (empty FEW_VALUES only when the coin has no non-zero minute; NOT_FILLED as LEVELS's); '.oi_share_off': the keyed card's OI-SHARE: floor(c, d) = 100,000 dollars x OIUSD(c, d) / the sum of OIUSD over d's roster coins counted, OIUSD(c, d) = E2's S02 x C13's S01 of c at 00:00 of d (the close of the day before), exact; a coin whose open interest or close is empty at 00:00 of d is left out of the sum and has no floor that day (empty with that read's reason, the open interest's first); with no coin counted every floor of d is empty with the common reason. Every other rule as for the value, the floor of each minute's own day.

**Open choices** (the recommended one first, applied; the JUDGE's seat rules, the owner may change):
- O1 the coin's floor (the per-coin scale the brief lists). A, APPLIED: LEVELS's cut 3 of the coin's own minute dollars of the side over the 14 days before: a wave minute is a minute at or over the start of the coin's own top quarter of non-zero minutes (the brief: the floor per coin from LEVELS; the owner, 4 Oct: the definition the same for every coin, only the scale per coin from its own 14 days before). B, beside ('.oi_share_off'): the keyed card's OI-SHARE, the owner's 100,000 dollars shared out by open interest at the close of the day before (the coins' floors add up to the market's). C, not built: the keyed card's OWN-P90 (the coin's 90th percentile): LEVELS gives quartiles only. The market's 100,000 dollars is the owner's number for the market clock (A4) and is not changed.
- O2 the floor of D-1's minutes. A, APPLIED: each minute with the floor of its own day, so the clock read from D-1 or from D is the same at 23:59. B, not built: D's floor for every minute read.
- O3 the share's rounding. A, APPLIED: 6 decimals, half away from zero (E2's precision of a change: 4 decimals of a percent). B: exact.
- O4 LEVELS's min_count for a coin. RULED by the owner (ruling 9, 5 Oct 2026 ), APPLIED in edition 3: rule 3 at min_count 100 on LEVELS edition 4. Edition 2 read 2,016 (LEVELS edition 1), which left 45 of 48 coins FEW_VALUES on 17 Sep. Beside, switched off, as before: '.few_off' (the cuts at min_count 1). No 2,016 floor is carried beside (the JUDGE's ruling of 5 Oct: the l0b LEVELS file keeps its '.min_count_off' rows at 2,016).
- O5 the fire-second clock for the age and the open interest. A, APPLIED: none (the keyed card reads the minute before the fire; A4's O6). B: the age on the 60 s windows ending at e, read back to the wave's beginning.
- O6 the short side's floor. A, APPLIED: its own cut 3 of A1.S09 (the short dollars have their own scale). B: the long floor for both sides (the keyed card's "same floor", made for OI-SHARE, which has no side; the '.oi_share_off' variant keeps it).

## 4. Edge cases

Each case is a small planted input and its exact answer (the plant grammar: code/plant_CO2_v1.py's docstring; the data: registers/EDGES_COIN_C2_V1.tsv). D = 21 Aug 2026, m = 12:00 unless said; roster BTC and ETH; a coin-scope answer is BTC's unless the case names the coin; times are seconds from m; "m - k" is the minute ending k minutes before m; "a wave row" is 1,200 dollars of the side (price 100, amount 12) stamped 30 s before the end of its minute. The background: A1's (trades one a second at price 100, received 50 ms late; liquidation files with no row), E2's (a Binance ticker row every second with open interest 1,000), so C13's close is 100 and OI is 1,000 everywhere unless planted; every coin's floor 1,000 dollars on both sides and both days, its min_count 1 floor the same (the LEVELS rows passed as the argument, plant item floor); the OI-SHARE floor of each coin 50,000 dollars. A quiet minute reads S01 0, S02 0, S03 NO_WAVE, S04 0, S05 to S07 NO_WAVE.

**Shared: the input cases of a producer built on others** (the skill's N1 to N8: N1 to N1l its N1, one per input and reason; N2; N3a to N3e its N3; N4a to N4e its N4; N5a to N5d its N5; N6; N7; N8a to N8c its N8).

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1 | A1 empty at m: NO_FILE | BTC's USDT liquidation file of D missing | S01 empty NO_FILE, S02 empty NO_FILE, S03 empty NO_FILE, S04 empty NO_FILE, S05 empty NO_FILE, S06 empty NO_FILE, S07 empty NO_FILE; S02 stale false; beside: S03 coverage 0 |
| N1a | A1 empty at m: TRADES_HOLE | trades stop 61 s before m; a wave row in m - 2 | S01 empty TRADES_HOLE, S02 empty TRADES_HOLE, S03 empty TRADES_HOLE, S04 empty TRADES_HOLE, S05 empty TRADES_HOLE, S06 empty TRADES_HOLE, S07 empty TRADES_HOLE; S01 stale true, S02 stale true; beside: S03 coverage 14, S05 coverage 16 |
| N1b | A1 empty at m: THIN_FEED | BTC thin; a wave row at m | S01 empty THIN_FEED, S02 empty THIN_FEED, S04 empty THIN_FEED; S02 stale true |
| N1c | A1 empty at m: BAD_INPUT | a liquidation row with no price at -4 s | S01 empty BAD_INPUT, S02 empty BAD_INPUT, S03 empty BAD_INPUT, S04 empty BAD_INPUT, S09 empty BAD_INPUT; S02 stale false |
| N1d | every coin out: the coin keeps its own reason | BTC's trades stop, ETH thin | S02 empty TRADES_HOLE, S03 empty TRADES_HOLE |
| N1e | no roster file | no roster; a wave row of BTC; read at a fire at m | S01 empty NO_ROSTER, S02 empty NO_ROSTER, S03 empty NO_ROSTER, S04 empty NO_ROSTER, S05 empty NO_ROSTER, S06 empty NO_ROSTER, S07 empty NO_ROSTER; read at fire+0 |
| N1f | E2 empty at m: NO_FILE | BTC's Binance ticker file of D missing; a wave row at m | S02 1, S05 0, S06 empty NO_FILE, S07 empty NO_FILE; S06 stale false |
| N1g | E2 empty at m: STALE_VALUE | no ticker row of BTC received after -70 s; a wave row at m | S05 0, S06 empty STALE_VALUE, S07 empty STALE_VALUE; S06 stale true, S07 stale true |
| N1h | E2 empty at the minute before the wave: NO_FILE of D-1 | m 00:05; BTC's ticker file of D-1 missing; a wave row at 23:55 of D-1 | S03 10, S05 10, S06 empty NO_FILE, S07 empty NO_FILE |
| N1i | C13 empty at m: BAD_INPUT | a trade of price 0 at -10 s; a wave row at m | S02 1, S06 0, S07 empty BAD_INPUT |
| N1j | LEVELS empty: FEW_VALUES | BTC's long floor of D FEW_VALUES (its min_count 1 cut 1,000); a wave row at m | S01 1200, S02 empty FEW_VALUES, S03 empty FEW_VALUES, S05 empty FEW_VALUES, S06 empty FEW_VALUES, S09 0; S02 stale false; beside: S02 min_count 1 floor 1, S03 min_count 1 floor 0 |
| N1k | LEVELS empty: NOT_FILLED | both floors of BTC NOT_FILLED on both days; a wave row at m | S01 1200, S02 empty NOT_FILLED, S09 empty NOT_FILLED; beside: S02 min_count 1 floor empty NOT_FILLED, S02 OI-SHARE floor 0 |
| N1l | E2 empty: NO_VALUE | BTC's ticker state restarted at 00:00 of D-1 without open interest; a wave row at m | S02 1, S06 empty NO_VALUE, S07 empty NO_VALUE; beside: S02 OI-SHARE floor empty NO_VALUE |
| N2 | the input 0 | no liquidation row | S01 0, S02 0, S03 empty NO_WAVE, S04 0, S05 empty NO_WAVE, S06 empty NO_WAVE, S07 empty NO_WAVE, S08 0, S09 0; S02 known_at 0, S04 known_at 0; beside: S03 coverage 15, S05 coverage 15 |
| N3a | just under the floor | 999 dollars at m (floor 1,000) | S01 999, S02 0, S03 empty NO_WAVE, S04 0 |
| N3b | exactly at the floor | 1,000 dollars at m | S01 1000, S02 1, S03 0, S04 1, S05 0, S06 0, S07 0; beside: S02 OI-SHARE floor 0 |
| N3c | a fractional floor | floor 1,000.5; 1,000 at m, 1,001 at m - 1 | S02 0, S03 1, S04 1, S05 1 |
| N3d | A1's rounding at the floor | raw 999.50 at m (A1 1,000), raw 999.49 at m - 1 (A1 999) | S01 1000, S02 1, S03 0, S04 1, S05 0 |
| N3e | the short floor | short 999 at m, short 1,000 at m - 1 | S02 0, S03 empty NO_WAVE, S08 999, S09 0, S10 1, S11 1, S12 1 |
| N4a | a window crossing 00:00 | m 00:05; a wave row at 23:55 of D-1 | S02 0, S03 10, S04 1, S05 10, S06 0, S07 0; beside: S03 coverage 15 |
| N4b | the midnight carry of the start | m 00:05; a wave row at 23:55 of D-1; open interest 900 from 00:04:30 | S05 10, S06 -0.1, S07 -10000 |
| N4c | D-1's floor empty | m 00:05; BTC's long floor of D-1 FEW_VALUES; a wave row at 23:55 of D-1 | S02 0, S03 empty NO_WAVE, S04 0, S05 empty NO_WAVE; beside: S03 coverage 6, S03 min_count 1 floor 10 |
| N4d | D-1's own floor | m 00:05; D-1's floor 2,000; 1,500 at 23:55 of D-1 and 1,500 at m | S02 1, S03 0, S04 1, S05 0, S06 0 |
| N4e | D-1's liquidation file missing | m 00:05; BTC's USDT liquidation file of D-1 missing; a wave row at 00:03 | S02 0, S03 2, S04 1, S05 2, S06 0; beside: S03 coverage 5 |
| N5a | the read at a fire | a wave row at -30 s, another at +20 s received at +21 s; a fire at m + 30 s | S01 1200, S02 1, S03 0, S04 1; beside: S01 fire-second 1200, S02 fire-second 1, S03 fire-second 0, S04 fire-second 2; read at fire+30 |
| N5b | a fire exactly at a minute end | a wave row at -30 s; a fire at m | S01 1200, S02 1, S03 0, S04 1; beside: S01 fire-second 1200, S02 fire-second 1, S03 fire-second 0, S04 fire-second 1; read at fire+0 |
| N5c | the fire clock reaches 840 s back | a wave row at -820 s; a fire at m + 30 s | S03 13, S04 1; beside: S03 fire-second 14, S04 fire-second 1; read at fire+30 |
| N5d | the fire clock judges a window by its own day's floor | m 00:00; D-1's floor 2,000; 1,500 at 23:59:10 of D-1; a fire at 00:00:30 | S02 1, S03 0, S04 1; beside: S02 fire-second 0, S03 fire-second empty NO_WAVE, S04 fire-second 0; read at fire+30 |
| N6 | too little history | m 00:00; a wave row every 14 minutes from 00:00:30 of D-1 to -690 s | S03 11, S04 1, S05 empty NO_HISTORY, S06 empty NO_HISTORY, S07 empty NO_HISTORY; beside: S05 coverage empty NO_HISTORY |
| N7 | a coin left out of the roster sum | ETH's ticker file of D missing; BTC 60,000 dollars at m | S01 60000, S02 1; beside: S02 OI-SHARE floor 0 |
| N8a | a row received after m | a wave row at -30 s received at +5 s | S01 0, S02 0, S03 empty NO_WAVE, S04 0 |
| N8b | an open interest received after m | a wave row at m; open interest 500 stamped at -10 s, received at +5 s | S05 0, S06 0, S07 0 |
| N8c | a row stamped after m | a wave row stamped at +1 s | S01 0, S02 0, S04 0 |

**COIN_C2's own cases** (every boundary of the rules of part 3; E10 to E18 are the keyed card's fixture, read minute by minute).

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's USDT liquidation file of D changed after its sha16 was taken | S01 REFUSED, S02 REFUSED, S03 REFUSED, S04 REFUSED, S05 REFUSED, S06 REFUSED, S07 REFUSED, S08 REFUSED, S09 REFUSED, S10 REFUSED, S11 REFUSED, S12 REFUSED, S13 REFUSED, S14 REFUSED |
| E2 | a wave minute 14 minutes before m | a wave row in m - 14 | S02 0, S03 14, S04 1, S05 14, S06 0 |
| E3 | a wave minute 15 minutes before m | a wave row in m - 15 | S03 empty NO_WAVE, S04 0, S05 empty NO_WAVE, S06 empty NO_WAVE |
| E4 | wave minutes 14 minutes apart: one wave | wave rows in m - 14 and m; open interest 900 from -90 s | S03 0, S04 2, S05 14, S06 -0.1, S07 -10000 |
| E5 | wave minutes 15 minutes apart: a new wave | wave rows in m - 15 and m; open interest 900 from -90 s | S03 0, S04 1, S05 0, S06 0, S07 0 |
| E6 | a long wave | wave rows in m - 56, m - 42, m - 28, m - 14 and m | S03 0, S04 2, S05 56; beside: S05 coverage 71 |
| E7 | an empty minute inside the window | a bad row and a wave row in m - 5; a wave row in m - 1 | S02 0, S03 1, S04 1, S05 1, S06 0; beside: S03 coverage 14 |
| E8 | known_at | a wave row at -30 s received at -10 s | S02 1, S04 1, S06 0, S07 0; S02 known_at -10, S04 known_at -10, S06 known_at -0.95, S07 known_at -0.95 |
| E9 | the last minute of the day | m 23:59; a wave row at m | S02 1, S04 1 |
| E10 | the fixture at 11:49 | the keyed card's fixture: floor 1,000; long wave minutes of 1,200 at 11:50 and 11:52, 999 at 12:10, 1,200 at 12:20; open interest 100 from 11:49, 95 from 11:52, 90 from 12:00; read at 11:49 | S02 0, S03 empty NO_WAVE, S04 0, S05 empty NO_WAVE |
| E11 | the fixture at 11:50 | the keyed card's fixture: floor 1,000; long wave minutes of 1,200 at 11:50 and 11:52, 999 at 12:10, 1,200 at 12:20; open interest 100 from 11:49, 95 from 11:52, 90 from 12:00; read at 11:50 | S02 1, S03 0, S04 1, S05 0, S06 0, S07 0 |
| E12 | the fixture at 11:51 | the keyed card's fixture: floor 1,000; long wave minutes of 1,200 at 11:50 and 11:52, 999 at 12:10, 1,200 at 12:20; open interest 100 from 11:49, 95 from 11:52, 90 from 12:00; read at 11:51 | S02 0, S03 1, S04 1, S05 1, S06 0 |
| E13 | the fixture at 11:52 | the keyed card's fixture: floor 1,000; long wave minutes of 1,200 at 11:50 and 11:52, 999 at 12:10, 1,200 at 12:20; open interest 100 from 11:49, 95 from 11:52, 90 from 12:00; read at 11:52 | S02 1, S03 0, S04 2, S05 2, S06 -0.05, S07 -500 |
| E14 | the fixture at 12:00 | the keyed card's fixture: floor 1,000; long wave minutes of 1,200 at 11:50 and 11:52, 999 at 12:10, 1,200 at 12:20; open interest 100 from 11:49, 95 from 11:52, 90 from 12:00; read at 12:00 | S03 8, S04 2, S05 10, S06 -0.1, S07 -1000 |
| E15 | the fixture at 12:06 | the keyed card's fixture: floor 1,000; long wave minutes of 1,200 at 11:50 and 11:52, 999 at 12:10, 1,200 at 12:20; open interest 100 from 11:49, 95 from 11:52, 90 from 12:00; read at 12:06 | S03 14, S04 1, S05 16, S06 -0.1 |
| E16 | the fixture at 12:07 | the keyed card's fixture: floor 1,000; long wave minutes of 1,200 at 11:50 and 11:52, 999 at 12:10, 1,200 at 12:20; open interest 100 from 11:49, 95 from 11:52, 90 from 12:00; read at 12:07 | S03 empty NO_WAVE, S04 0, S05 empty NO_WAVE, S06 empty NO_WAVE |
| E17 | the fixture at 12:10 | the keyed card's fixture: floor 1,000; long wave minutes of 1,200 at 11:50 and 11:52, 999 at 12:10, 1,200 at 12:20; open interest 100 from 11:49, 95 from 11:52, 90 from 12:00; read at 12:10 | S01 999, S02 0, S04 0 |
| E18 | the fixture at 12:20 | the keyed card's fixture: floor 1,000; long wave minutes of 1,200 at 11:50 and 11:52, 999 at 12:10, 1,200 at 12:20; open interest 100 from 11:49, 95 from 11:52, 90 from 12:00; read at 12:20 | S02 1, S05 0, S06 0, S07 0 |
| E19 | the share rounded at the 7th decimal | a wave row at m; open interest 2,000,000 at m - 1, 1,999,999 at m | S06 -0.000001, S07 -100 |
| E20 | a share of a third | a wave row at m; open interest 900 at m - 1, 600 at m | S06 -0.333333, S07 -30000 |
| E21 | the dollars at a tie, falling | a wave row at m; open interest 999.5 at m; a trade at 101 at -0.5 s | S06 -0.0005, S07 -51 |
| E22 | the dollars at a tie, rising | a wave row at m; open interest 1,000.5 at m; a trade at 101 at -0.5 s | S06 0.0005, S07 51 |
| E23 | no base: open interest 0 before the wave | a wave row at m; open interest 0 at m - 1, 500 at m | S06 empty ZERO_BASE, S07 50000 |
| E24 | the short side | short wave rows at m - 2 and m | S02 0, S03 empty NO_WAVE, S08 1200, S09 1, S10 0, S11 2, S12 2, S13 0, S14 0 |
| E25 | the short side's own floor | BTC's short floor 5,000 on both days; a short row of 1,200 at m | S08 1200, S09 0, S11 0 |
| E26 | the min_count 1 floor beside | BTC's long floor FEW_VALUES, its min_count 1 cut 1,500; 1,600 at m | S01 1600, S02 empty FEW_VALUES, S03 empty FEW_VALUES, S04 empty FEW_VALUES, S05 empty FEW_VALUES, S06 empty FEW_VALUES, S07 empty FEW_VALUES; beside: S02 min_count 1 floor 1, S03 min_count 1 floor 0, S04 min_count 1 floor 1, S05 min_count 1 floor 0, S06 min_count 1 floor 0, S07 min_count 1 floor 0 |
| E27 | the OI-SHARE floor by hand | BTC's open interest 3,000 all along (ETH 1,000); BTC 70,000 dollars at m | S02 1, S03 0, S04 1; beside: S02 OI-SHARE floor 0, S03 OI-SHARE floor empty NO_WAVE, S04 OI-SHARE floor 0 |
| E28 | the OI-SHARE floor of the smaller coin | BTC's open interest 3,000 all along; ETH 25,000 dollars at m | S02 1; beside: S02 OI-SHARE floor 1 |
| E29 | a coin off the roster | SOL liquidations; SOL not on the roster | S02 rows=0 |
| E30 | a full day | the whole day | S02 rows=1440, S06 rows=1440 |
| E31 | a repeated ticker row | a wave row at m; the ticker row read at m written twice | S02 1, S06 0, S07 0; flagged S06 DUPLICATE_ROW:BTC, S07 DUPLICATE_ROW:BTC |
| E32 | a repeated liquidation row | the same wave row twice | S01 2400, S02 1, S04 1; flagged S01 DUPLICATE_ROW:BTC, S02 DUPLICATE_ROW:BTC, S04 DUPLICATE_ROW:BTC |
| E33 | USDC expected and missing | BTC's USDC file expected and missing; a wave row at m | S01 1200, S02 1, S06 0; flagged S01 USDC_MISSING:BTC, S02 USDC_MISSING:BTC, S06 USDC_MISSING:BTC |
| E34 | no trades file the day before | BTC's trades file of D-1 missing; a wave row at m | S01 1200, S02 1, S07 0; flagged S01 NO_RATE_BASE:BTC, S02 NO_RATE_BASE:BTC, S07 NO_RATE_BASE:BTC |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_CO2_v1.py: A1's liquidation and trades files, E2's ticker files, C13's trade rows) and run through prod_COIN_C2_v2: day() at m, or at() at a fire; A1, E2 and C13 run underneath on the planted files; LEVELS's rows are the case's floor rows, passed as the argument (prove_COIN_C2_v2.py, plants_COIN_C2_r2) | every target setting gives its exact answer, flags, stamps and variants; a changed file is REFUSED |
| T2 Two readings | each case through the independent reading code/oracle_COIN_C2_v1.py (written from this card; A1's, E2's and C13's values from their own readings oracle_A1_v1, oracle_E2_v1 and oracle_C13_v2 of the same plant), checked by edges_check_v14.py --card --selftest | SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C2: PASS |
| Breaks | one rule changed in memory, the cases it touches run again: the floor strictly over (rule 4); the window 16 minutes (rule 7); an unjudged minute taken as a wave minute (rule 5); D's floor for D-1's minutes (rule 3, O2 B); the start read at w0 instead of w0 - 1 (rule 13); edition 3: the floors at LEVELS edition 1's min_count 2,016 (rule 3, ruling 9 undone: min_count_2016, caught by t3floor_C2_v1.py against the built l0b LEVELS file of the day) | each break fails |
| T3 Real day | 20260917 and 20260720 (on the runner): every setting and variant of every coin of the day's roster (--coins ALL) at every minute end against the independent reading run on the same day's input rows (A1's, E2's, C13's and LEVELS's rows, read by the reading's own code) | every value equal, or the difference explained to the row |
| T3 Floors (rule 3) | 20260917 and 20260720: t3floor_C2_v1.py: the producer's floors of D-1 and D (levels_day, LEVELS v4's own call) against a recompute apart (A1's own rows of the 14 days before, the third quartile by hand in exact fractions, FEW_VALUES under 100 non-zero minutes, min_count 1 beside) and D's against the built l0b LEVELS file of D | 0 differences |
| T4 Stamps and empties | every row of the day through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice | the same hash |
| T6 Levels | from T3 | the floors, the coins with a floor and the wave minutes per coin written into the results (part 5c) |

## 5b. Results of edition 2 (the old record: prod_COIN_C2_v1 on LEVELS edition 1, min_count 2,016; the JUDGE lane, agent CO2b, 5 Oct 2026)

| Test | Result |
|---|---|
| T2 | edges_check_v14.py --card --selftest (job 5055, oracle_COIN_C2_v2.py e5a5903940113310: edition 1 cead53a76a24ad7e with every plant's world kept across the nine checks, no rule changed): SELFTEST 8 of 8, ALL EXPECTATIONS HOLD; EDGES COIN_C2: 67 cases, 14 settings: PASS (28.6 s) |
| T1 | prove_COIN_C2_v1.py ae96e8a3289d05f5 on prod_COIN_C2_v1.py 7496f5933282f149 (job 5062, plants_COIN_C2_r1, 8 workers): 67 cases planted (16.5 s), A1, E2 and C13 run underneath on the planted files, LEVELS's rows the plant's: PASS (85.1 s) |
| Breaks | floor_strict (rule 4): 14 differences in 4 cases; window_16 (rule 7, MEM 15 in the window, the chain and the span): 19 in 8; unjudged_wave (rule 5): 8 in 3; d_floor_for_d1 (rule 3, O2 B, the one floor table read by the minute series and the fire windows): 8 in 3; start_at_w0 (rule 13): 10 in 5. Each FAIL, caught |
| T3 | 20260917, BTC, ETH and ZEC: every setting and variant (44 names) at the 1,440 minute ends against oracle_COIN_C2_v2.real_coin on the same input rows (A1 S08 and S09, E2 S02, C13 S01 and LEVELS's cut rows of 16 and 17 Sep): value, known_at and flags of the 14 settings, the value of each variant: 0 differences (190,080 values). The three coins are the three with a floor; the 45 FEW_VALUES coins are covered by the planted cases (N1j, N4c, E26), not by T3 |
| T4 | 3,041,280 rows stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS |
| T5 | day() twice on the input rows and once with no inputs (every input inside): 5fc1e50b1464065f, 5fc1e50b1464065f, 5fc1e50b1464065f: SAME |
| day() | 3,041,280 rows, 44 names, 48 coins: 1.6 s with 8 workers on the input rows; 15.3 s with every input inside. The inputs of 16 and 17 Sep: A1 7.6 s, E2 21.8 s, C13's close 2.9 s, LEVELS's cut rows 63.0 s |
| T6 | written into part 1 (above) |

Log: ${DATA_DRIVE}/judge_scratch/work_CO2/JOB5062.log 2fe58bae05a0cda8.

## 5c. Results of edition 3 (CC2 for the JUDGE, 5 Oct 2026 11:54 to 12:04Z; logs in ${DATA_DRIVE}/judge_scratch/work_CC2)

| Test | Result |
|---|---|
| T2 | edges_check_v14.py e19171305bb52189 --producer COIN_C2 --card CARD_COIN_C2_V3.md --selftest (job 6330, the reading oracle_COIN_C2_v2.py e5a5903940113310): SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C2: 67 cases, 14 settings: PASS (50.6 s) |
| T1 | prove_COIN_C2_v2.py 86ccd1ce830af37a on prod_COIN_C2_v2.py 8ddfb95274f4afee (job 6331, plants_COIN_C2_r2, 8 workers): 67 cases planted (37.0 s), A1, E2 and C13 run underneath on the planted files, LEVELS's rows the plant's: PASS (216.9 s) |
| Breaks | the five of edition 1 on prod_COIN_C2_v2 (job 6331): floor_strict (rule 4) 14 differences in 4 cases; window_16 (rule 7) 19 in 8; unjudged_wave (rule 5) 8 in 3; d_floor_for_d1 (rule 3, O2 B) 8 in 3; start_at_w0 (rule 13) 10 in 5: each FAIL, caught. New, min_count_2016 (rule 3, ruling 9 undone: min_count of A1.S08 and A1.S09 set to 2,016 in memory, the floors computed in the one process) through t3floor_C2_v1.py against the built l0b LEVELS file: 17 Sep 85 differences (job 6334), 20 Jul 81 (job 6335): FAIL, caught |
| T3 17 Sep | prove_COIN_C2_v2.py --t3 20260917 --coins ALL (job 6332): every setting and variant (44 names) of the 48 roster coins at the 1,440 minute ends against oracle_COIN_C2_v2.real_coin on the same input rows (A1 S08, S09; E2 S02; C13 S01; LEVELS v4's cut rows of 16 and 17 Sep): value, known_at and flags of the 14 settings, the value of each variant: 0 differences: PASS |
| T3 20 Jul | the same on 20260720 (job 6333), the 50 roster coins: 0 differences: PASS |
| T3 floors | t3floor_C2_v1.py 329def7cbf28268c (rule 3): 17 Sep (job 6334): the producer's floors of 16 and 17 Sep (A1.S08.q3, A1.S09.q3 and their min_count 1 cuts, 48 coins each) equal to the recompute apart (A1's own rows of 2 to 16 Sep, the third quartile in exact fractions, FEW_VALUES under 100 non-zero minutes), and 17 Sep's equal to the built l0b LEVELS file (48 of 48 on each side): 0 differences, PASS. 20 Jul (job 6335): 19 and 20 Jul, 50 coins, A1's rows of 5 to 19 Jul, the l0b LEVELS file 50 of 50 on each side: 0 differences, PASS |
| T4 | 17 Sep 3,041,280 rows stamped, 0 faults; 20 Jul 3,168,000 rows, 0 faults; the stamper refused 2 of 2 planted faults on each day: PASS |
| T5 | 17 Sep: day() twice on the input rows and once with every input inside: 771c23a7a6726619, 771c23a7a6726619, 771c23a7a6726619: SAME. 20 Jul: 5ddc2f46b86f1c40 three times: SAME |
| day() | 17 Sep: the inputs A1 19.2 s, E2 7.9 s, C13's close 8.8 s, LEVELS v4's cut rows 0.1 s (its cache read only); day() 5.2 s with 8 workers on the input rows, 52.7 s with every input inside. 20 Jul: A1 26.4 s, E2 14.9 s, C13 5.2 s, LEVELS 0.0 s; day() 5.3 s, 62.9 s |
| T6 | written into part 1 |

Logs (sha16): JOB6330.log f7b1d84649e4a4a3, JOB6331.log c649badcd7cacb26, JOB6332.log 6de2a9b204e7a0dd, JOB6333.log fb14d9b35552d1d3, JOB6334.log 445a3fd60d27c00c, JOB6335.log 28672156ad09ea8d.

## 5d. Results of edition 5 (A1E for the JUDGE, 6 Oct 2026, board 2f; code/prod_COIN_C2_v3.py f9b571f802d1c08d and its build driver ${DATA_DRIVE}/judge_scratch/work_A1E/drive_l0b_COIN_C2_v3_anyday.py 447b2bcba7a9d015, which runs A1 itself through prod_A1_v2; logs in work_A1E)

| test | how | result |
|---|---|---|
| T2 | edges_check_v14.py --producer COIN_C2 --tag COIN_C2 --card (this card) --selftest, job 8297 | SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C2: 67 cases, 14 settings: PASS (30.2 s) |
| T1 | code/prove_COIN_C2_v3.py bfccf23e4e38cfde (prove_COIN_C2_v2 with the producer name changed), job 8297, root work_A1E/plants_COIN_C2_8297, 2 workers | T1 COIN_C2: 67 cases planted (20.3 s) and run through prod_COIN_C2_v3 from EDGES_COIN_C2_V1.tsv: PASS (274.0 s) |
| Breaks | prove_COIN_C2_v3.py --reuse --break, job 8333, all 67 cases | floor_strict FAIL, 14 differences in 4 cases; window_16 FAIL, 19 in 8; unjudged_wave FAIL, 8 in 3; d_floor_for_d1 FAIL, 8 in 3; start_at_w0 FAIL, 10 in 5: all caught |
| T3 | the build driver into a test root (the writer's root forced to it), each day against its final volat_l0b/<D>/COIN_C2.tsv.gz (edition 4, driver in force with prod_A1_v1); 14 and 21 Jul on packs_l0b_fill, the root the finals read (job 8313), 20 Jul and 17 Sep on packs_l0b (job 8298) | 14 Jul: 3,167,952 of 3,168,000 rows equal; the 48 others are S01 (24) and S08 (24) at the 10 minute ends 12:47 to 12:56 (A1 rule 16 minutes): value equal, stale 0 to 1, because S01 and S08 keep A1's own stamps (rules 2 and 16) and A1 now stamps them stale; the other 3,288 values at those minutes stay stale 0 (rule 16: stale only for an empty value). 20 Jul (job 8298, run before 11:01Z): rows 8ee08f93ffb01835 and t5 5ddc2f46b86f1c40 EQUAL. 21 Jul: rows 79b092026128c04b EQUAL; t5 31802204792b0065 against the final's b29a6718713539a7 (the manifest only: the 18 Jul raw liquidation files added at 11:01Z today). 17 Sep: rows 15c6dcd4db5fc416 and t5 771c23a7a6726619 EQUAL. Control (job 8333): the driver in force on the same links as job 8313 gives the same rows and t5 as this edition on 20 Jul (d368ceaab20368e1, 2341f64fb0ee11fc) and 21 Jul (79b092026128c04b, 31802204792b0065): after 11:01Z the differences from the finals are the inputs, not the edition |
| T4 | awk over every row of the 8 test files (job 8356) | 25,217,280 rows: 0 faults (8 fields, as_of and known_at filled, known_at never after as_of, stale 0 or 1, never a value beside a reason, never an empty without one) |
| T5 | the build of 14 Jul in job 8313 and again in job 8333, the same links | 39af7586134843db both times: SAME |

### ARC, 6 Oct 2026: the tests of edition 6 (code/prod_COIN_C2_v5.py 33504a5016fc758c: an import-only edition with the ruled LEVELS pin, THE FAST PATH of FOR ALL 21:41:50Z; logs and results in ${DATA_DRIVE}/judge_scratch/work_ARC/imf/JOB8687.log and R8687.tsv)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases and reading as edition 3 (code/prod_COIN_C2_v3.py; only the import lines differ) | as the card above |
| day() byte-equal | job 8687 (exit 0, 1,570 s, 2 cores, peak 1,590 MB parent, 1,918 MB worker): on the 37 coins, the same links, each edition its own inputs (A1 S08 S09 and E2 S02 of D-1 and D, c13_day, levels_day), the edition in force (prod_COIN_C2_v3 with A1 v2, E2 v1, C13 v1, LEVELS v4) against this edition (A1 v3, E2, C13 v2 through the loader, LEVELS v4 pinned): 2,344,320 rows each day, 44 names, 0 differ, manifests equal | SAME: PASS |
| T5 | job 8687: day() twice per day: 7016dda9e2075a11 and b49a8cdb29b6f4a3 both times | PASS |

INSTALL PASS COIN_C2 prod_COIN_C2_v5.py 33504a5016fc758c IMPORT FAST PATH PASS jobs 8687

INSTALL PASS COIN_C2 prod_COIN_C2_v5.py 33504a5016fc758c IMPORT FAST PATH PASS jobs 8687,8945,8954,8988

INSTALL PASS COIN_C2 prod_COIN_C2_v5.py 33504a5016fc758c IMPORT FAST PATH PASS jobs 8687,8945,8954,8988,9058
