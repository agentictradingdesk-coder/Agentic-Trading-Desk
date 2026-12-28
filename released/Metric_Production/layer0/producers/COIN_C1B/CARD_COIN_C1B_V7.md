# COIN_C1B m1_dial: the card (edition 7)

**Edition 7 (E1R for the JUDGE, 7 Oct 2026, PAPER F258; FOR E1R 14:05:59Z (1): COIN_C1 v5 installed, row 145, its parts refused by edition 5's list, so r8 would stop)** = CARD_COIN_C1B_V6.md (c1efdae707be81f7) with ONE change, the producer: code/prod_COIN_C1B_v6.py (b769096464f2b6e4) = code/prod_COIN_C1B_v5.py (2666441c6c483e68) with rule 15a's editions (the producer and edition a part's banner may name) read as CLK's class _Editions (prod_COIN_C3_v5.py 82285b19dda34151 lines 33 to 49, its text): the editions named (E2 prod_E2_v1; COIN_C1 v1, v2, v4; A6 the loader's and v1) and every edition of that producer with a row in registers/PRODUCER_EDITIONS.tsv (an installed edition passed its T5: its parts are the same rows). No rule, case, answer, setting or OPEN changed; the row's argv is unchanged.

| test | job | result |
|---|---|---|
| rule 15a's editions | t1/t0_eds_v1.py (work_E1R/spC1B6), 13 checks: COIN_C1 v5, v4, v1 and A6 v3, v1 and E2 v1 taken; COIN_C1 v3, v6, A6 v2, E2 v2 and a C13 edition refused; CLK's COIN_C1 v5 part of 20 Jul read, the same part refused as another day's | PASS |
| T5 body (every line after the banner) | job 9135 (exit 0, 4 workers; the steps of job 9089; E2.day ran only for 19 Jul's D-14, 5 Jul, which has no final folder): 20260720 with the finals' parts (COIN_C1 v4, A6 v1): de0bd966f95b7af2 = built de0bd966f95b7af2 (volat_l0b/20260720_r7/COIN_C1B.tsv.gz, 852,481 lines); 20260720 with COIN_C1 v5's part (work_CLK/speed/t5_9102, CLK's T5 of row 145) and A6 v3's part (work_E1R/spA6/t3), as the r8 build reads them: de0bd966f95b7af2 = built de0bd966f95b7af2 (volat_l0b/20260720_r7/COIN_C1B.tsv.gz, 852,481 lines); 20260719 with A6 v3's part: 9003ff63d5186e8e = built 9003ff63d5186e8e (volat_l0b/20260719_r6/COIN_C1B.tsv.gz, 852,481 lines); 20260719 with the finals' parts (COIN_C1 v4, A6 v1): 9003ff63d5186e8e = built 9003ff63d5186e8e (volat_l0b/20260719_r6/COIN_C1B.tsv.gz, 852,481 lines) | PASS |
| cost | job 9135 (4 workers): 20260720 final wall 75.9 s, cpu 234.1 s, peak 8,965 MB; 20260720 v5parts wall 69.0 s, cpu 233.4 s, peak 9,725 MB; 20260719 A6v3 wall 68.3 s, cpu 225.2 s, peak 11,109 MB; 20260719 final wall 66.3 s, cpu 223.0 s, peak 10,362 MB | measured |
| T1 to T4 | carried: the rule lines run unchanged (edition 5's, jobs 8682 and 9089) | as below |

Edition 6 follows.

# COIN_C1B m1_dial: the card (edition 6)

**Edition 6 (E1R for the JUDGE, 7 Oct 2026, PAPER F258; board spR SPEED; FOR E1R 13:22:27Z (AG): YES to prod_COIN_C1B_v5, installed the moment its T5 is SAME on both days)** = CARD_COIN_C1B_V5.md (32bcb01691a4a994) with ONE change, the producer: code/prod_COIN_C1B_v5.py (2666441c6c483e68) = code/prod_COIN_C1B_v3.py (dfb8b9d9514749c3, every line) with (a) A6's rule 19 (CARD_A6_V4.md part 5b) in coin_job: after each day dd of a coin's chain, its readers' cached packs of the days before dd are dropped (dd reads dd-1 and dd only); (b) code/prod_COIN_C1B_v4.py (8abba6c5c6b2de0c)'s rule 15 appended, its text unchanged but for its imports of edition 3, its REFUSED (edition 3's plus PartError) and the A6 editions a part's banner may name: prod_A6_v3.py (the loader's A6 since row 96) and prod_A6_v1.py, whose rows are the same rows (A6's T5, job 9005). Edition 4 names prod_A6_v1.py only, so it refuses a part written by prod_A6_v3.py and the build stops (FOR JUDGE (AG)). No rule, case, answer, setting or OPEN changed; the row's argv is unchanged.

| test | job | result |
|---|---|---|
| T5 body (every line after the banner) | job 9089 (exit 0, 4 workers; member_parts' steps: links of packs_l0b_fill D-15 to D, the parts, digest_COIN_C1B_v1, l0b_write_v1 into a test root; A6.day, E2.day, COIN_C1.day and C13.day replaced by a stop, so no part was refused; E2.day ran only for 19 Jul's D-14, 5 Jul, which has no final folder, so no part: rule 15c computes it, as the 19 Jul build did): 20260720 with the finals' parts (A6 of prod_A6_v1.py) (volat_l0b/20260720_r7/COIN_C1B.tsv.gz) de0bd966f95b7af2 = built de0bd966f95b7af2 (852,481 lines); 20260720 with A6 v3's part (work_E1R/spA6/t3/root_9005_20260720_w8) (volat_l0b/20260720_r7/COIN_C1B.tsv.gz) de0bd966f95b7af2 = built de0bd966f95b7af2 (852,481 lines); 20260719 with A6 v3's part (work_E1R/spA6/t3/root_9005_20260719_w8) (volat_l0b/20260719_r6/COIN_C1B.tsv.gz) 9003ff63d5186e8e = built 9003ff63d5186e8e (852,481 lines); 20260719 with the finals' parts (A6 of prod_A6_v1.py) (volat_l0b/20260719_r6/COIN_C1B.tsv.gz) 9003ff63d5186e8e = built 9003ff63d5186e8e (852,481 lines) | PASS |
| cost | job 9089, the process group sampled each 0.5 s (4 workers): 20260720 final wall 77.1 s, cpu 233.5 s, peak 9,006 MB; 20260720 A6v3 wall 66.9 s, cpu 220.7 s, peak 10,216 MB; 20260719 A6v3 wall 70.6 s, cpu 227.1 s, peak 10,379 MB; 20260719 final wall 67.8 s, cpu 226.2 s, peak 9,119 MB; edition 4 (job 8943, 2 workers): 20 Jul cpu 251.9 s, max RSS 7,117 MB | measured |
| T1 to T4 | carried: the rule lines run unchanged (edition 3's text; rule 19 drops only cached packs no later day of the chain reads; edition 4's job 8682) | as below |

Edition 5 follows.

# COIN_C1B m1_dial: the card (edition 5)

**Edition 5 (ARC for the JUDGE, 7 Oct 2026, board spX; FOR ARC 11:41:44Z: a ROW edition, the producer and its driver unchanged)** = CARD_COIN_C1B_V4.md (fef075f3c6c4ef41) with ONE change, in the row's argv: e2_1=@E2:-1 to e2_14=@E2:-14 beside e2_0=@E2:0, so rule 15c of prod_COIN_C1B_v4.py (8abba6c5c6b2de0c, unchanged) reads E2's S02 of each of the 14 days before D from that day's BUILT PART (the day builder's part_path: the build's root, then the newest version folder of the day, then the sealed day; rule 15a checks its banner and its whole text's sha16), where the in-force argv gave e2_0 only and every build computed E2 of D-14 to D-1 again (21 Jul, pool 8834: 'computed': E2 20260707 to 20260720, read 19.7 s, peak 22,584 MB). A day with no part is still computed as rule 15c says.

| test | job | result |
|---|---|---|
| T5 whole text | job 8943 (exit 0, 2 workers; day_build_v45.member_parts' steps through run_parts_v1.py 6955ba232ccd4cb5, the pool's banner): 20 Jul r7 f3ba510401eba4bc = built f3ba510401eba4bc ('computed': none, 17 parts read: E2 of 6 to 20 Jul, COIN_C1, A6), 21 Jul r7 ac4492d1135970ad = built ac4492d1135970ad (E2 of 7 to 21 Jul) | PASS |
| cost | job 8943 at 2 workers: 20 Jul cpu 251.9 s, max RSS 7,117 MB, read 3.5 s; 21 Jul cpu 243.3 s, max RSS 6,920 MB, read 3.5 s (pool 8834 on 21 Jul at 8 workers: cpu 321.7 s, peak 22,584 MB, read 19.7 s); the CPU left is A6's chain stepped from D-14 (rule 1) | E2 no longer computed |
| T1 to T4 | carried: the producer and its rules unchanged (edition 4's job 8682) | as below |

Edition 4 follows.

# COIN_C1B m1_dial: the card (edition 4)

**Edition 4 of this card (E1R for the JUDGE, 6 Oct 2026; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z and 21:52:59Z; PAPER F258).** The producer code/prod_COIN_C1B_v4.py (8abba6c5c6b2de0c) is IMPORT-ONLY: edition 2 (code/prod_COIN_C1B_v2.py 562a4cc1fcca1a7e) on the core code/prod_COIN_C1B_v3.py (dfb8b9d9514749c3) = edition 1 (code/prod_COIN_C1B_v1.py 401928b97b5b5688) with A6 and COIN_C1 through code/edition_loader_v1.py 175ef84d1e97c41a instead of import prod_A6_v1 and prod_COIN_C1_v1; rule 15a also takes a COIN_C1 part written by prod_COIN_C1_v4.py (COIN_C1's import-only edition, the same rows). No rule, case, answer, setting or OPEN changed; every value is the same (the fast path below). Its prover code/prove_COIN_C1B_v2.py (a0a3380d25c29f74; the core of edition 3, other producers through the loader; digest() and canon() unchanged) and the T5 digest of the row: code/digest_COIN_C1B_v1.py 53ee74a031e29eaf (prove_COIN_C1B_v1's canon() and digest(), no producer import). The row's argv no longer names e2_1 to e2_14 (FOR E1R 21:42:06Z (2)): rule 15c computes E2 of D-1 to D-14 on the root. Editions 1 to 3 of this card follow unchanged.

**Edition 3 of this card (DB2 for the JUDGE, 5 Oct 2026, board 4g, the owner's optimisation).** The producer code/prod_COIN_C1B_v2.py (562a4cc1fcca1a7e) is edition 1 (code/prod_COIN_C1B_v1.py 401928b97b5b5688) IMPORTED UNCHANGED (day(), at(), stamp_rows() and every rule line) with ONE change, where its inputs come from: rule 15 (part 3). Edition 1's driver (work_B20/drive_l0b_COIN_C1B_day.py) computed E2 of D-14 to D, C13 of D-1 and D, COIN_C1 and A6 inside the job (22 to 31 GB, about 261 s); edition 2 reads their built parts. Every other rule, case, answer and OPEN of edition 2 of this card is unchanged. Results at the end (job 6976).

Edition 2 = edition 1 (3b68e3645c4ee9ad) with the test results written into part 5 (the step 3 skill); no rule, case, answer or OPEN changed.

Producer COIN_C1B: 16 metrics in 16 settings (and the 16 at the fire, the same producer's at(e)): C1b of the keyed card C1 (COIN_METRICS_CARDS_V1.md 64de7cb05242a0be, lines 28 to 67, KEYED by the JUDGE, BOARD 5313), the ladder in dial units. Its own producer (the brief's COIN_C1 S04 to S19, written there as part 1 only, are these S01 to S16 in the same order). Built on two passed producers: A6 liq_ladder (M1 of the keyed card: code/prod_A6_v1.py, card registers/CARD_A6_V3.md, T3 to T5 passed in job 5039) and COIN_C1 (the dial c1_dial_2h, its S01: code/prod_COIN_C1_v1.py, card registers/CARD_COIN_C1_V1.md, passed in job 5047). Written from registers/BRIEF_COIN_V1.md, the keyed card's one-sentence DEFINITION, CARD_A6_V3 (what its bins hold) and the example of A1 (registers/CARD_A1_V3.md). The keyed card's code, stores and proofs are old and never a source. No measured number is written here: the scale is T6's (LEVELS, per coin, from the coin's own 14 days before).

## 1. Purpose and meaning

**What it is.** A6's ladder (per coin, the open interest placed at the liquidation level of four leverage bands when it is opened, taken off when liquidated, crossed or closed) read in windows of the coin's own dial instead of fixed percents: the units of the LONG bins within x dials below the minute's price and of the SHORT bins within x dials above it, x = 0.5, 1, 2 and 3, where one dial is the coin's own 2-hour range in percent (COIN_C1's S01). In dollars (units x the minute's price) and as a share of the open interest. DEFINITION (keyed): "M1's ladder (the open interest placed at the liquidation level of its leverage band when opened, taken off when liquidated or closed ...) read in windows of the coin's OWN dial instead of fixed percents: the units of LONG bins within x dials below the minute's price and of SHORT bins within x dials above, x in 0.5, 1, 2, 3."

**What it is used for.** Is there leverage within reach of an ordinary move of THIS coin: a wall of longs within one dial below (a fall of one dial meets forced sellers: the flush continues) or of shorts within one dial above (the squeeze runs), or little. Why dials (the keyed card): A6's fixed windows of 1 to 5 percent read thin on a wild coin, where 1 percent is a tick, and heavy on a quiet one, where 1 percent is a day; the dial reads each coin in its own unit. Hypotheses for the test bed.

**How to read it.**
- 0 = no placed unit in the window. Empty = not known; the reason says why. Never read empty as 0.
- It is A6's estimate (bands, shares, grid and match distance are A6's open choices O1 to O5): a floor of the leverage, with A6's placed share beside (A6's S17).
- A dial of 0 (the closes did not move for 2 hours) gives windows that hold no bin: every value 0 (OPEN-6).
- The ladder steps once a minute: at a fire every setting shows the last full minute end (up to 60 s old), the dial of the same minute end.
- The window is read by bin index on A6's 5 bp grid: a level counts when its bin is inside the window's edge bin, so a level up to one bin (5 bp) beyond the exact edge price can count (CARD_A6_V3 rule 10).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)








**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Blanks: the side, the dial window x, the unit. Every metric of the brief (registers/REST_CLASSES_V1.tsv, class 'coin register', COIN C1's 16 C1b metrics) is in exactly one setting; each 'at the fire' twin is the same setting read through at(e).

| Setting | Side | Dial window | Unit | Scope | Read at | Metrics |
|---|---|---|---|---|---|---|
| S01 | long | 0.5 dial | dollars | coin | minute end | c1_long_05dial_usd |
| S02 | long | 1 dial | dollars | coin | minute end | c1_long_1dial_usd |
| S03 | long | 2 dials | dollars | coin | minute end | c1_long_2dial_usd |
| S04 | long | 3 dials | dollars | coin | minute end | c1_long_3dial_usd |
| S05 | long | 0.5 dial | share of OI | coin | minute end | c1_long_05dial_share |
| S06 | long | 1 dial | share of OI | coin | minute end | c1_long_1dial_share |
| S07 | long | 2 dials | share of OI | coin | minute end | c1_long_2dial_share |
| S08 | long | 3 dials | share of OI | coin | minute end | c1_long_3dial_share |
| S09 | short | 0.5 dial | dollars | coin | minute end | c1_short_05dial_usd |
| S10 | short | 1 dial | dollars | coin | minute end | c1_short_1dial_usd |
| S11 | short | 2 dials | dollars | coin | minute end | c1_short_2dial_usd |
| S12 | short | 3 dials | dollars | coin | minute end | c1_short_3dial_usd |
| S13 | short | 0.5 dial | share of OI | coin | minute end | c1_short_05dial_share |
| S14 | short | 1 dial | share of OI | coin | minute end | c1_short_1dial_share |
| S15 | short | 2 dials | share of OI | coin | minute end | c1_short_2dial_share |
| S16 | short | 3 dials | share of OI | coin | minute end | c1_short_3dial_share |

The keyed card's market (the roster's median and sum per dial window) is not a metric of the brief: OPEN-3. A6's fixed 1, 2, 3 and 5 percent columns are A6's settings S01 to S16 (the same chain: rule 11 checks them equal).

**The scale and the limits:** filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Days |
|---|---|---|
| A6's chain: per coin the ladder's LONG and SHORT bins, the minute's price p, the open interest OI, the minute's reason, known_at and flags | A6's own rule functions in code/prod_A6_v1.py, imported unchanged (trade_minutes, print_minutes, Side, step_read: CARD_A6_V3 rules 1 to 11), stepped from 00:00 of D - 14 on E2's S02 rows (passed as inputs['E2'] = {day: {'S02': rows}}, else prod_E2_v1.day()) and the trades and liquidations through A6's readers (prod_reader_trades_v1, prod_reader_liquidations_v7) | D - 14 to D (trades from D - 15) |
| A6's rows of D (S01 to S24 per coin) | prod_A6_v1.day(), passed as inputs['A6'] = {D: {name: rows}} (optional: the check of rule 11) | D |
| the dial | COIN_C1's S01 rows of D (prod_COIN_C1_v1.day()), passed as inputs['COIN_C1'] = {D: {name: rows}}, else called (with C13's rows of D - 1 and D) | D |
| the roster | A6's: the week's roster file knowledge/roster/ROSTER_<monday>.csv (A6 rule 16) | the week of D |

Why A6's chain and not only A6's rows: A6's rows hold the window sums at 1, 2, 3 and 5 percent, not the bins, and a window of x dials needs the bins at every minute end (the keyed card: "WHY A RERUN AND NOT A RE-BIN OF THE STORE ... the chain is stepped again from its warm-up with the read extended"). A6's rows passed in are the proof that the re-stepped chain is A6's (rule 11).

**Outputs**, per setting and per roster coin: a value at each of the 1,440 minute ends of D (00:00 to 23:59), and at any moment the caller names (the last full minute end, rule 10). Dollars whole, rounded once, half up; a share rounded once to 4 decimals, half up (A6's units). Or empty with its reason. With every value the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | COIN_C1B, A6, E2, COIN_C1, C13, their readers and the stamper, each with sha16 |
| source | every file read (through A6's readers, E2 and C13), each with sha16 |
| as_of | the minute end P |
| known_at | the later of A6's known_at of the minute (the latest arrival among the minute's inputs: the open interest's row, the trades and prints of the minute, the carried price's trade) and the dial's known_at (the latest arrival among its window's closes); an empty value: P |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 61.0 s (E2's, as A6) |
| stale | true when the value is empty because the open interest is STALE_VALUE (A6), or because the dial is empty and the dial's row is stale (COIN_C1's BOOK_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off: none (OPEN-7: the dial's own variants are COIN_C1's; no fire-second variant: the ladder has a state only at minute ends, A6's O8).
- Empty reasons: NO_ROSTER, NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE, NO_PRICE, ZERO_BASE, NO_DIAL.
- Flags: DUPLICATE_ROW, SKIPPED_BAD_ROW.

NO_ROSTER, NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE, NO_PRICE, ZERO_BASE and DUPLICATE_ROW pass through from A6 with A6's meaning; SKIPPED_BAD_ROW passes through from COIN_C1's S01 (a bad book row inside the dial's window). New: NO_DIAL (the keyed card's NO-DIAL: the dial of the minute is empty, whatever its reason).

## 3. Where the information comes from, and how it is processed

**Source.** A6's chain (CARD_A6_V3 part 3): the open interest is E2's S02 (the Binance open interest at the minute end), the trades and the USDT liquidations of the Binance perpetual through Tardis (store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures). The dial is COIN_C1's S01: 100 x (the largest - the smallest minute close) / the close at P over the 120 closes P - 119 min to P, a close being the mid of the book_ticker top in force at the minute end (C13's S05; quotes beside, switched off, the JUDGE's ruling), rounded once to 6 decimals.

**Processing.** Each line is a requirement; its ruling is in brackets. P is a minute end.
1. The ladder: each roster coin's chain is stepped minute by minute from its cold start at 00:00 of D - 14 by A6's rules 1 to 9 and 14 (the minute's trades, prints, the open interest, the grid, the cold start, prints, crossing, reconcile, prune), through A6's own functions, unchanged [the keyed card: "steps 1 (prints), 2 (crossing), 3 (reconcile to OI_m) and 5 (prune) ... byte for byte the same rule"; CARD_A6_V3 rules 1 to 9, 14].
2. At P, after the step: p = the minute's price (A6 rule 1), OI = E2's S02 at P (A6 rule 3), the LONG and SHORT bins (bin -> units) of the coin's ladder; a bin's price is its lower edge 1.0005^b and bin(x) = floor(ln x / ln 1.0005) in IEEE double precision (A6 rule 4).
3. The dial d at P: COIN_C1's S01 value of the coin at P, as written (a percent, 6 decimals) [the keyed card: "the coin's dial of the minute from C1a's store (c1_dial_2h at m)"; OPEN-4].
4. For x = 0.5, 1, 2, 3: q = x x d / 100, exact in decimals, then one IEEE double. LONG window: the units of the LONG bins b with bin(p x (1 - q)) <= b < bin(p); SHORT window: the units of the SHORT bins b with bin(p) < b <= bin(p x (1 + q)); the products in double precision, the units summed in increasing bin order (A6's own window function) [the keyed card: step 4 READ "BY BIN INDEX as M1 reads its percents ... with pct = x x c1_dial_2h_m / 100"; A6 rule 10: the edge's own bin counts, the price's own bin never does].
5. The cap: when 1 - q <= 0 (x x d >= 100 percent) the LONG window holds every LONG bin below the price's own bin (the price cannot fall below 0) [OPEN-1 A].
6. S01 to S04 and S09 to S12: units x p, rounded once to whole dollars, half up; S05 to S08 and S13 to S16: units / OI, rounded once to 4 decimals, half up [the keyed card's UNIT: USD = units x p_m, SHARE = units / OI_m; A6 rule 10].
7. Empty, in this order: (a) A6's reason of the coin's minute (NO_ROSTER, NO_FILE, NO_VALUE, STALE_VALUE stale, NO_PRICE, BAD_INPUT: the minute did not step, or a bad print) [A6 rules 1 to 3, 16]; (b) the dial empty (no row of the coin at P, or its value empty): NO_DIAL, stale when the dial's row is stale [the keyed card: "NaN dial = the dial windows read NaN, named NO-DIAL"; OPEN-2]; (c) a share when OI = 0: ZERO_BASE [A6 rule 10].
8. known_at: the later of A6's known_at of the minute and the dial row's known_at; an empty value: P [A6 part 2; A1 S4].
9. Flags: DUPLICATE_ROW:<coin> when A6's minute carries it (E2's S02 at P flagged, or a repeated print, A6 rule 13), and the dial row's flags (SKIPPED_BAD_ROW:<coin>); the union, sorted; an empty value carries none [A1 rule 10].
10. At a fire e: every setting gives the last full minute end at or before e (the ladder steps once a minute), with the dial of that minute end [A6 rule 15; the keyed card: "a fire at m0 reads the row of m0 - 1"].
11. When A6's rows of D are passed, A6's coin settings (S01 to S24) of the re-stepped chain at every minute end (value, reason, known_at, stale, flags) must equal them; any difference stops the run (REFUSED) and nothing is returned [the keyed card: "the ladder's state must equal M1's at every minute: the test"; "every M1 column of the new store equals the M1 store cell by cell"; OPEN-5].
12. Every file is checked against its expected sha16; a changed file stops the run (REFUSED), nothing is returned [A1 rule 15; A6 rule 17; C13].
13. The coins are those of the roster (A6 rule 16), by their Binance symbols; without a roster file every value is empty NO_ROSTER [A1 rules 8 and 14].
14. The day call: every setting at the 1,440 minute ends of D for every roster coin (or the coins named, coins=, for a test) [STEP2_BUILD_SKILL_V3].
15. The inputs from their built parts (edition 3 of this card, producer edition 2, board 4g): (a) a part is used only when its banner names its producer (E2, COIN_C1, A6) and an edition named in the producer (E2: prod_E2_v1.py; COIN_C1: prod_COIN_C1_v1.py or prod_COIN_C1_v2.py; A6: prod_A6_v1.py) and the day, and the sha256 of its whole text equals the text_sha16 of the manifest part beside it; else the run is REFUSED [the JUDGE 19:59:58Z: a cut names the parts it read]; (b) the rows are restored exactly as written: E2's S02 and COIN_C1's S01 values as Decimal, A6's S01 to S24 values an int when written as a whole number, else Decimal (A6 gives whole dollars as int and shares as Decimal), as_of and known_at int, stale True for '1', the empty reason or None, the flags string; (c) E2 of each day of D-14 to D from that day's part (the day's newest folder holding it), a day without one computed as edition 1's driver did (E2's day on the packs); (d) COIN_C1 of D from its part, without one computed as edition 1's driver did (C13 of D-1 and D, then COIN_C1); A6 of D (rule 11's gate) from its part, without one A6's day on the packs and the E2 rows of (c); A6's chain from D-14 is still stepped here on the trades of the packs (rule 1: A6's rows hold sums, not its bins); (e) the inputs are passed to day() as edition 1's driver passed them, so the manifest is edition 1's (the chain's trades files and the roster). The same inputs give the same rows as edition 1.

**Open choices (OPEN: rule A applied, listed for the owner; B beside).**
- OPEN-1 The long window when x dials reach 100 percent or more (1 - q <= 0, a dial of 33.34 percent at 3 dials, 50 at 2). A (applied): every LONG bin below the price's own bin (the price cannot fall below 0; the keyed card's production ran into a 58.8 percent dial and "the cap ruled right", BOARD 5343, whose exact form this card does not have). B: the value empty (no window).
- OPEN-2 The dial empty. A (applied): one reason, NO_DIAL (the keyed card's name), stale when the dial's row is stale. B: the dial's own reason passed through (SHORT_WINDOW, BOOK_HOLE, NO_FILE).
- OPEN-3 The market. A (applied): not produced (none of the brief's 19 COIN C1 metrics is a market one). B: the roster's sum and median of the dollars and median of the shares per dial window (24 settings, as A6's S25 to S48), built from the coins' rows.
- OPEN-4 The dial's precision. A (applied): COIN_C1's S01 as written (6 decimals), the value a reader of the store sees. B: the unrounded range over the close (the same window to within one bin only when a window edge falls inside 10^-6 percent of a bin edge).
- OPEN-5 How the bins reach this producer. A (applied): A6's chain stepped here through A6's own functions, unchanged, with A6's rows passed as the check of rule 11 (A6's rows hold the window sums, not the bins). B: a new edition of A6 that gives the bins as rows (a change to A6, the T agent's), read here as arguments.
- OPEN-6 A dial of 0 (a flat price for 2 hours). A (applied): the windows hold no bin, every value 0 (the definition read literally; COIN_C1's OPEN-5 A gives the dial 0 as a value). B: empty, a dead feed (the keyed card's baseline note on the dial).
- OPEN-7 Variants. A (applied): none. B: '<S>.quotes_off' (the windows on COIN_C1's S01.quotes_off, the quotes' dial) and '<S>.whole_window_off' (on S01.whole_window_off).
- OPEN-8 The windows' x. A (applied): 0.5, 1, 2 and 3 (WINDOWS_DIAL, the JUDGE's proposal in the keyed card; the owner rules). B: the owner's other numbers.

## 4. Edge cases

Each case is a small planted input and its exact answer (the plant grammar: code/plant_CO3_v1.py's docstring; the data: registers/EDGES_COIN_C1B_V1.tsv). Day D = 2026-08-21, m = 12:00, roster BTC and ETH, the answer for BTC, read at m, unless said; t in seconds from m, k in minutes from m. THE BACKGROUND is A6's and COIN_C1's together: E2's Binance open interest 1,000 at every minute end of D-1 (from 00:01) and D, nothing before; a trade at 100 every second of D-2, D-1 and D (received 0.05 s later); no liquidation; a book_ticker row every whole second of D-1 and D, bid 99.95, ask 100.05 (mid 100), received 2 ms late. So the chain starts cold at 00:01 of D-1 with 1,000 units unplaced on each side, nothing is placed, every close is 100, the dial is 0 and every value is 0. "+100" is bn:BTC:-30:oi=1100: the open interest 1,100 from -30 s, so 25 units are placed at m at each level of p = 100: LONG 99 (bin 9192, price 98.973), 98 (9172, 97.989), 95 (9110, 94.999), 90 (9001); SHORT 101 (9232, 100.972), 102 (9252, 101.987), 105 (9310, 104.987), 110 (9403); the price's own bin 9212. "dial 2" is close:BTC:-10:102: the close at k = -10 is 102, so COIN_C1's S01 at m is 100 x (102 - 100) / 100 = 2. With +100 and dial 2 the windows are: 0.5 dial = 1 percent, LONG edge bin 9192 (the 99 level, 25 units), SHORT edge 9232 (101, 25); 1 dial = 2 percent, 9172 and 9252 (50 each); 2 dials = 4 percent, 9130 and 9291 (50 each); 3 dials = 6 percent, 9088 and 9329 (75 each). known_at at m: the ladder's -0.95 (the open interest row and the last trade stamped -1 s), the dial's -0.998 (the book row of -1 s), so -0.95.

**Shared: the input cases of a producer built on others (A6's chain and COIN_C1's S01), with this producer's answers.** N3 (a floor) does not apply: this producer uses no floor (the dial's coverage floor is COIN_C1's; the cap of rule 5 is E7). N7 is read on a coin, as there is no market setting.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | the ladder's input empty, STALE_VALUE | no BTC ticker row after -62 s; dial 2 | S01, S16 empty STALE_VALUE, stale |
| N1b | NO_FILE | m 00:00; BTC's ticker file of D-1 missing; dial 2 | S01 empty NO_FILE, not stale |
| N1c | NO_VALUE | m 00:00; BTC's ticker file of D-1 holds only its header | S01 empty NO_VALUE |
| N1d | BAD_INPUT | a print of unknown side at -30 s; dial 2 | S01 empty BAD_INPUT, no flag |
| N1e | NO_ROSTER | no roster file; dial 2 | S01, S16 empty NO_ROSTER |
| N1f | the dial empty: its book file missing (COIN_C1's NO_FILE) | +100; BTC's book_ticker file of D missing | S01, S09 empty NO_DIAL, not stale |
| N1g | the dial empty: the book quiet at m (BOOK_HOLE, stale) | +100; no book row stamped between -40 s and +1 s | S01 empty NO_DIAL, stale |
| N1h | the dial empty: a short window (59 of 120) | +100; no book row stamped between -7,200 s and -3,481 s; dial 2 | S01 empty NO_DIAL, not stale |
| N2a | the open interest 0 | BTC's open interest 0 from the start of D-1; dial 2 | S01 0, S05 empty ZERO_BASE, S09 0, S13 empty ZERO_BASE |
| N2b | the dial 0 | +100 (every close 100) | S01, S04, S05, S09, S12, S16 0 |
| N4 | midnight: the chain and the dial from D-1 | m 00:00; +100 (23:59:30 of D-1); dial 2 (the close of 23:50 of D-1) | S01 2,500, S04 7,500, S12 7,500 |
| N5 | the read at a fire | +100; dial 2; the open interest 1,200 from +20 s; a book row at +20 s, mid 150; a fire at +29.5 s | S01 2,500, S04 7,500, S09 2,500 (the minute end m) |
| N6a | too little history: the dial's 60th close not reached | m 00:59; BTC's book_ticker file of D-1 missing; a close of 101 at k = -5; +100 | S01 empty NO_DIAL |
| N6b | too little history: no trade | BTC no trade from 00:00 of D-2; dial 2 | S01 empty NO_PRICE, not stale |
| N7 | another coin empty | ETH's ticker file of D missing; +100; dial 2 | BTC S01 2,500 |
| N8 | inputs received after e | +100; dial 2; the open interest 1,200 stamped -1 s received at +5 s; a book row at -0.5 s, mid 150, received at +0.5 s | S01 2,500, S04 7,500; known_at -0.95 |

**COIN_C1B's own cases.**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed ticker file | BTC's Binance ticker file of D changed after the expected list | S01, S16 REFUSED, nothing returned |
| E1b | a changed book file | BTC's book_ticker file of D changed after the expected list | S01, S16 REFUSED |
| E2 | the dial windows, A6's rows passed and equal | +100; dial 2; A6's rows of D passed unchanged | S01 2,500, S02 5,000, S03 5,000, S04 7,500, S05 0.0227, S06 0.0455, S07 0.0455, S08 0.0682; S09 to S16 the same on the short side; S01 known_at -0.95, not stale |
| E3 | the 0.5-dial LONG edge, in | +100; a close of 101.955 at k = -10 (dial 1.955: the edge price 99.0225, bin 9192) | S01 2,500, S02 2,500 (the 1-dial edge 9173: the 98 level out), S05 0.0227, S09 2,500 |
| E4 | the 0.5-dial LONG edge, out | +100; a close of 101.954 at k = -10 (dial 1.954: the edge price 99.023, bin 9193) | S01 0, S02 2,500, S05 0, S09 2,500 |
| E5 | the 1-dial SHORT edge, in | +100; a close of 101.987 at k = -10 (dial 1.987: the edge price 101.987, bin 9252) | S10 5,000, S14 0.0455, S02 5,000 |
| E6 | the 1-dial SHORT edge, out | +100; a close of 101.986 at k = -10 (dial 1.986: the edge price 101.986, bin 9251) | S10 2,500, S14 0.0227, S02 5,000 |
| E7 | the cap (x dials at 100 percent and over) | +100; a close of 150 at k = -10 (dial 50: 2 dials = 100 percent, 3 dials = 150 percent) | S01, S02, S03, S04, S12 10,000; S07, S08, S16 0.0909 |
| E8 | the windows start at the minute's trade price | the open interest 1,100 from -90 s (placed at m - 60 s at 100); every trade from -60 s at 99; dial 2 | S01 2,475 (the 98 level in [9172, 9192): the 99 level is the price's own bin), S02 2,475, S03 4,950 (the 95 level in from the edge 9110), S09 0, S10 2,475 |
| E9 | the dial's known_at later than the ladder's | +100; the close at m 101, received at -0.25 s (dial 0.990099) | S01 0, S02 2,500, S10 2,500, S11 2,500 (the 2-dial SHORT edge 9251); S02 known_at -0.25 |
| E10 | the ladder's reason before the dial's | BTC no trade from 00:00 of D-2; no book row stamped between -40 s and +1 s | S01 empty NO_PRICE, not stale |
| E11 | a repeated ticker row | +100; dial 2; BTC's last ticker row by m written twice | S01 2,500 and S05 0.0227, flagged DUPLICATE_ROW:BTC |
| E12 | a bad book row in the dial's window | +100; a crossed book row at -1,200.5 s (bid 101, ask 100); a close of 101 at k = -5 (dial 1) | S01 0 and S02 2,500, flagged SKIPPED_BAD_ROW:BTC |
| E13 | a flag beside an empty value | BTC's last ticker row by m written twice; no book row stamped between -7,200 s and -3,481 s; dial 2 | S01 empty NO_DIAL, no flag |
| E14 | A6's rows passed, one value changed | +100; dial 2; A6's rows of D passed with BTC's S01 at m one dollar more | S01 REFUSED |
| E15 | a full day | a whole day | 1,440 rows of S01 and S16 per coin |
| E16 | both flags | +100; BTC's last ticker row by m written twice; the crossed book row of E12; a close of 101 at k = -5 | S02 2,500, flagged DUPLICATE_ROW:BTC and SKIPPED_BAD_ROW:BTC |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_CO3_v1.py, a new folder per run on the SSD: $HOME/mnt/WDBLACK/judge_scratch/plants_COIN_C1B_r<n>), run through code/prod_COIN_C1B_v1.py: day() at m, at() at a fire (code/prove_COIN_C1B_v1.py); A6's rows of the plant passed for E2 and E14 | every setting the case is about gives its exact answer, flags and stated stamps; a changed file stops the run (REFUSED) |
| T2 Two readings | each case through the independent reading code/oracle_COIN_C1B_v1.py (its own window sums by plain loops over the bins of A6's independent ladder, oracle_A6_v1, and the dial of COIN_C1's independent reading, oracle_COIN_C1_v1), before building: edges_check_v14.py --producer COIN_C1B --tag COIN_C1B --card ../registers/CARD_COIN_C1B_V1.md --selftest | ALL EXPECTATIONS HOLD and EDGES COIN_C1B: ... PASS |
| Breaks | one rule changed in memory in every worker: the price's own bin counted, the edge bin left out, the dial read as a fraction (x x d, not x x d / 100), the dial's reason before the ladder's, the known_at the ladder's only | every break fails |
| T3 Real day | 20260917, BTC, ETH and the roster's last coin, every setting at every minute end, on the runner: day() on A6's chain from 3 Sep with A6's rows passed (rule 11: A6's rows equal cell by cell), against the independent reading (oracle_COIN_C1B_v1.real_day: the ladder of oracle_A6_v2 on E2's rows and the raw trades and liquidations read with pandas apart from the readers, the windows by plain loops, the dial from COIN_C1's rows) | every value equal; every difference explained to the row |
| T4 Stamps and empties | every value of the day | the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of |
| T5 Same bytes | day() of 20260917 run twice | the same hash |
| T6 Levels | from T3 | the per-coin scale written into part 1 (a later edition, through LEVELS) |

**Results** (the JUDGE lane, 5 Oct 2026; runner job 5079, 05:03:20Z to 05:22:01Z, 1,121 s, rc 0; log ${DATA_DRIVE}/judge_scratch/work_CO3/JOB5079.log; the sha16 of its 25 tools and registers checked at its start and found the same on disk at 05:35Z; declared MEM_MB 24,000, used about 34 GB with 8 workers):

| Test | Result |
|---|---|
| T2 | edges_check_v14.py --producer COIN_C1B --tag COIN_C1B --card ../registers/CARD_COIN_C1B_V1.md --selftest: its 8 planted faults each caught, SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C1B: 33 cases, 16 settings: PASS (9.6 s). The checker loads the newest reading, oracle_COIN_C1B_v2.py (f2461f0599305db9): edition 1 (93540c4472cbb039) imported whole and unchanged, with real_day added for T3; the cases ran through edition 1's parse() and answer() |
| T1 | T1 COIN_C1B: 33 cases planted (23.5 s) and run through prod_COIN_C1B_v1 from EDGES_COIN_C1B_V1.tsv: PASS (55.2 s; 8 workers; root ${DATA_DRIVE}/judge_scratch/plants_COIN_C1B_r1) |
| Breaks | 6, each applied in the parent and in every worker (the Pool initializer), each replacing the one function that holds its rule (dial_windows, value_row or gate, which day() and at() both call): own_bin_in (rule 4, the price's own bin read in the LONG window): FAIL, caught (3 differences in 1 case: E8 S01 to S03); edge_out (rule 4, the edge bin out of both windows): caught (30 in 14 cases); dial_fraction (rule 4, q = x times the dial, not over 100): caught (53 in 14); dial_first (rule 7, the dial's reason before the ladder's): caught (2 in 1: E10 S01 EMPTY:NO_DIAL and stale true, for EMPTY:NO_PRICE and stale false); ka_ladder (rule 8, known_at the ladder's only): caught (1 in 1: E9 S02 known_at -0.95 s, for -0.25 s); gate_off (rule 11, A6's rows passed and not checked): caught (1 in 1: E14 S01 2,500, for REFUSED) |
| T3 | 20260917, BTC, PEPE and HYPE (the run's coins: the plan above named BTC, ETH and the roster's last coin, PENGU; ETH and PENGU were not run), S01 to S16 at the 1,440 minute ends: 69,120 values against oracle_COIN_C1B_v2.real_day (oracle_A6_v2's ladder on E2's S02 rows and the raw trades and liquidations read with pandas, the windows by plain loops, COIN_C1's S01 rows as the dial): 0 differ in value, reason, known_at or flags: EQUAL (33.2 s); no value empty. The middle of S02 and S10 (LONG and SHORT within 1 dial, dollars) and of S06 and S14 (their shares): BTC 1,462,637 and 30,717,812 dollars, 0.0002 and 0.0037; HYPE 1,130,723 and 11,771,995 dollars, 0.0035 and 0.0351; PEPE 488,205 and 3,262,114 dollars, 0.0076 and 0.0524. S01 (LONG within 0.5 dial) is 0 at 1,252 (BTC), 556 (HYPE) and 328 (PEPE) of the 1,440 minute ends |
| T4 | 1,105,920 rows stamped through stamp_rows, 0 faults (the 8 stamps filled, empty never 0, known_at never after as_of): PASS; the stamper, through stamp_rows, refused 3 of 3 planted faults (a value beside a reason, a known_at after as_of, an empty value without a reason; the workspace, 05:40Z, 3 rows) |
| T5 | day() of 20260917 twice on the same inputs: 8fd85ac039b0061a and 8fd85ac039b0061a: SAME, PASS (45.5 s) |
| day() timed | 1,105,920 rows, 16 names, 48 coins: 45.3 s with 8 workers on the inputs passed, rule 11 HELD (A6's S01 to S24 equal the re-stepped chain at every minute end of every coin); the inputs: E2's S02 of 3 to 17 Sep 121.3 s, COIN_C1 of 17 Sep with C13 of 16 and 17 Sep 80.3 s, A6 of 17 Sep 1,730,880 rows in 407.3 s |
| T6 | not run: the per-coin scale is LEVELS' (a later edition) |

**Producer edition 2 results (5 Oct 2026, runner job 6976, test root work_DB2/opt/c1bv2_6976; log work_DB2/opt/JOB6976.log).**

| Test | Result |
|---|---|
| T3 rows text (every line after the banner) against the built part | 20 Jul: 22012862d41a4972 SAME; 17 Sep: f7829fd07eeeca78 SAME (17 Sep: no E2 part of 3 to 16 Sep, 14 E2 days computed by rule 15c) |
| T4 stamps | 20 Jul 1,152,000 rows, 17 Sep 1,105,920 rows stamped, 0 faults: PASS |
| T5 same bytes | digest(out, man) EQUAL to the built part's t5_hash: 20 Jul d497a20858ee6e67, 17 Sep 8fd85ac039b0061a (the manifest is edition 1's, rule 15e); day() twice the same digest: SAME on both days; rows digests 31ec0b420d6c4c02 (20 Jul) and aac6cebf1b1f2438 (17 Sep) |
| Breaks of rule 15 (20 Jul) | A6 values read as float: REFUSED by rule 11, CAUGHT; E2 part of D-1 given as D: REFUSED by rule 15a, CAUGHT; E2 values read as float: NOT CAUGHT (the rows digest stays 31ec0b420d6c4c02: COIN_C1B's values do not depend on the type E2 is read as on 20 Jul; rule 15b keeps Decimal) |
| Measure | 20 Jul: 44.7 s (read 4.4 s, day() 40.3 s; 17 parts read), peak 2,231 MB, largest worker 5,726 MB. 17 Sep: 674.3 s (read 166.2 s, day() 508.0 s; 3 parts read, 14 E2 days computed), largest worker 9,017 MB. Edition 1: 22 to 31 GB, about 261 s |
| T1 and T2 | edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt |

**Producer edition 4 results (import-only, 6 Oct 2026, runner job 8682 exit 0, 572 s, peak 16,217 MB; log ${DATA_DRIVE}/judge_scratch/work_E1R/im/JOB8682.log 6abc74fb766b7e2e; script work_E1R/im/proof_imports_v4.py 6a645e0b43bbe93f; the loader on the TEST list work_E1R/im/PE_TEST_V1.tsv 58c87d055d265239; the finals' parts (COIN_C1, A6, E2 of D to D-14) and the finals' own links folders, 4 workers).**

| Test | Result |
|---|---|
| 20 Jul | old (prod_COIN_C1B_v2.py) = new (prod_COIN_C1B_v4.py) = new again: rows digest a0a98bde3c9c2fca, 1,152,000 rows; = the final's recorded t5_hash a0a98bde3c9c2fca |
| 21 Jul | old = new = new again: rows digest 671a91523ab028f7; = the final's recorded t5_hash 671a91523ab028f7 |
| The digest of the row | the prover's digest() = digest_COIN_C1B_v1's on every run (6 of 6 EQUAL) |
| The loaded modules | the wrapper, its core, prod_A6_v1, prod_E2_v1, the COIN_C1 wrapper and core, prod_C13_v2: no prod_COIN_C1_v1, no prod_C13_v1 (workspace check, E1R 21:45Z) |
| T1, T2, T3, T4 | edition 1's rule lines run unchanged (the core differs only by the import lines): edition 3's results above stand |

INSTALL PASS COIN_C1B prod_COIN_C1B_v4.py 8abba6c5c6b2de0c IMPORT FAST PATH PASS jobs 8682

INSTALL PASS COIN_C1B prod_COIN_C1B_v4.py 8abba6c5c6b2de0c IMPORT FAST PATH PASS jobs 8682,8943

INSTALL PASS COIN_C1B prod_COIN_C1B_v5.py 2666441c6c483e68 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8682,9089

INSTALL PASS COIN_C1B prod_COIN_C1B_v6.py b769096464f2b6e4 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8682,9089,9135
