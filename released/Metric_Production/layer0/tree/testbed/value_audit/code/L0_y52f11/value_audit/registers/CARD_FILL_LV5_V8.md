# FILL_LV5: the card, edition 8 of the card (BED for the JUDGE, 8 Oct 2026, PAPER F258; draft r4, to be placed as registers/CARD_FILL_LV5_V8.md) = CARD_FILL_LV5_V7.md 0a7165e03db3ff04 with ONLY the part "PREP_LVF_E1 ON E1 EDITION 3 (BED)" added at the end; the text of V7 follows unchanged (its line L is this file's line L + 2). Draft 1 (work_BED/_quarantine/CARD_FILL_LV5_V8_draft1_820a0e4bd04c08fb.md, never placed) named the fill fill_LV5_v4.py, a name LYD's edition 4 holds; draft r2 (work_BED/_quarantine/CARD_FILL_LV5_V8_r2_draft_ed15b8943dd48cb1.md, never placed) gave the time with 1 check as 168 s, which is only the first days'; draft r3 (_quarantine/CARD_FILL_LV5_V8_r3_draft_ec05d665f0a0b411.md) named job 10132 for 23 Sep to 6 Oct, VOID since the switch (job 9976): all three VOID.

# FILL_LV5: the card, edition 7 of the card (LYD, 7 Oct 2026, PAPER F258) = CARD_FILL_LV5_V6.md 6efe49aa82eec250 with ONLY the part "THE FILL EDITIONS 14 AND 15 (LYD)" added at the end; the text of V6 follows unchanged.

# FILL_LV5: the card, edition 6 of the card (LYD, 7 Oct 2026, PAPER F258) = CARD_FILL_LV5_V5.md f2920d9f13b2aaca with ONLY the part "THE FILL EDITIONS 11 TO 13 (LYD)" added at the end; the text of V5 follows unchanged.

# FILL_LV5: the card, edition 5 of the card (LYD, 7 Oct 2026, PAPER F258) = CARD_FILL_LV5_V4.md 1b11af76751ade25 with ONLY the part "THE FILL EDITIONS 8 TO 10 (LYD)" added at the end; the text of V4 follows unchanged.

# FILL_LV5: the card, edition 4 of the card (LYD, 7 Oct 2026, PAPER F258) = CARD_FILL_LV5_V3.md 432354afd1543ddd with ONLY the part "PREP_LVF_E1: ITS WINDOW (LYD)" added at the end; the text of V3 follows unchanged.

# FILL_LV5: the card, edition 3 of the card (LYD, 7 Oct 2026, PAPER F258) = CARD_FILL_LV5_V2.md df62c2e0f4eb05dd with ONLY the part "THE FILL EDITIONS 4 TO 7 (LYD)" added at the end; the text of V2 follows unchanged.

# FILL_LV5 (the fill of LEVELS's fires-base families): the card of edition 2 (member PREP_LVF_E1)

**Edition 2 (DB2 for the JUDGE, 6 Oct 2026, OPT (a), the JUDGE work order 16:41Z: faster, the same bytes).** The fill is work_LV5/fill_LV5_v1.py
(a05ce4b1e6c3fd00, LV5, LEVELS edition 5; its docstring is its card: each input producer's value at every engine CUSUM EXHAUSTION fire second
and booked position second of a day, one pass per producer per day, its own point function; the check: the producer's own plain at(e) on 3 fire
seconds). LEVELS (prod_LEVELS_v8.py) reads its pickle <out>/<P>_<key>/<D>.pkl.gz, key = the sha16 of the producer's files (unchanged here).
Edition 2 is ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_opt/fill_LV5_v2.py (c29ceb3f23a21fec) with two changes and nothing else:
1. The check of E1: its plain E1.at(e) runs with the fill's inner workers (E1's own Pool over the coins, as the fill's _run already does).
2. The pickle is written by gzip with mtime 0 (edition 1 wrote the clock into the gzip header): the same content gives the same file.
Its driver is work_DB2/drivers_opt/prep_db2_lvfill_v2.py (aa329f93a5762cab) = drivers_v3/prep_db2_lvfill_v1.py (b307b1be9bb5fe9e) with
edition 2 of the fill and an 8th argument, the inner workers (edition 1 passed 1). The register row (work_DB2/opt2/ROWS_OPT_V1.tsv) also
links the packs of D-22 to D (edition 1: D-4 to D).

## Where the time went (measured, 20260720, test roots work_DB2/opt2/e1_<job>)

| Run | Wall | Memory | What |
|---|---|---|---|
| job 8447: edition 1 as in force (links D-4 to D, 1 worker), cProfile | 562.4 s | 833 MB (the process) | E1's _run 4 times (the fill 353.6 s, 3 checks 208.7 s); 1,079 Hyperliquid packs of D-22 to D-5 parsed again (264.5 s) though packs_l0b holds them byte for byte (BTC 20260627 0b3bea294440955d both); raw reads 195.3 s |
| job 8448: edition 1, links D-22 to D, 1 worker, cProfile | 120.6 s | 944 MB | 198 packs parsed (those not in packs_l0b), the fill 76.1 s, checks 44.3 s |
| job 8449: edition 1, links D-22 to D, 4 workers | 74.5 s | 805 MB (the process) | the checks still 1 worker |
| job 8537 run c: EDITION 2, links D-22 to D, 4 workers | 19.6 s (run a 49.7 s cold) | 2,084 MB the process group | 3.5 cores |
| job 8471: edition 1 as in force, 20260721 | 340.7 s | 802 MB (the process) | |
| job 8484: EDITION 2, 20260721, twice | 25.5 s and 24.3 s | 687 MB the largest process | 3.2 cores |

The day builds at edition 1: 492.6 s median, 609.6 s max, 1,027 MB median (work_DB2/v33/PRODUCER_TABLE_V1.tsv 704ab62e6885bdd8).

## The same bytes

| Day | Edition 1 | Edition 2 | Verdict |
|---|---|---|---|
| 20260720 (job 8537: edition 2, edition 1, edition 2 back to back, links D-22 to D) | decompressed 2b440130f38f1b07 (93,350 bytes) | 2b440130f38f1b07 both runs; the file effeac56ab7a09bb both runs | SAME |
| 20260721 (jobs 8471 and 8484) | f2f27e0da0865268 (91,858 bytes) | f2f27e0da0865268 both runs; the file ae5668ca726039dd both runs | SAME |
| edition 1 in force against edition 1 with links D-22 to D and 4 workers (jobs 8447, 8448, 8449, run together) | 9be6eaffc1ab10c4 | 9be6eaffc1ab10c4 | SAME: the links and the workers do not change the bytes |

The pickle's manifest names every raw file the reader read: a Hyperliquid file that reaches the store between two runs adds its line (job 8483
against 8447: +26 lines, LDO and OP 27 and 28 Jun, RENDER 29 Jun to 2 Jul, written by the download job 8467; rows, seconds, fires, positions
and the check equal); so two runs are compared only back to back (job 8537). The finals' fills (job 7028 for 20 Jul, job 7030 for 21 Jul) were
made before those files arrived: they differ from today's in the manifest only (7028 against 8448: 150 lines, rows equal).

## T1 to T5
E1's code (prod_E1_v1.py b9d01d805c0a25f0) and the fill's rules are unchanged: E1's T1 to T4 stand. The fill's own check: 3 of 3 seconds EQUAL in
every run above. T5: edition 2 twice gives the same file (effeac56ab7a09bb, ae5668ca726039dd).

## THE FILL EDITIONS 4 TO 7 (LYD, 7 Oct 2026, board spL and FOR LYD 12:09:17Z (2))

The code in force before: code/fill_LV5_v3.py eafc582b4eef93a4 (driver work_E1R/drivers/prep_db2_lvfill_v4.py f75512f0dd7ae0d1). Each edition below is the one before with ONLY its change:
- fill_LV5_v4.py 689b8e93d95ac96b: A4's A1 days D-1 and D read once per fill, given to A4's day() and to the check's at(e) by at()'s own a1 argument (A4's fill read A1's day 8 times, job 8869).
- fill_LV5_v5.py e9a2a56f4912a926: the KEY also names the packs root of a producer's trades packs when it is not packs_l0b (only B1 reads trades); A1E's finding 11:50:05Z: B1's window fill of 6 to 19 Jul was made by INV2's job 8619 on work_LV5/farm, whose trades packs have no outage fill, and its key did not say so.
- fill_LV5_v6.py 6e48e89cd71ef90d: A1's day() kept by its arguments in the process when A2's checks ask (the JUDGE 12:32:37Z (1) YES).
- fill_LV5_v7.py 6790b8252bc7fe8b: the root of the KEY line is the folder the farm's link names (one link followed): packs_l0b_fill/trades_v1 links to packs_l0b on days without an outage, so v5's real paths gave a key that moved with the window (job 8932: 38ab005b46b7ecd9); v7 gives packs:trades_v1@packs_l0b_fill on the day build's 5-day farm and on a 19-day one, key B1_689bcd8551b8db6a.
Driver work_LYD/speed/v7/prep_db2_lvfill_v7.py 253d4a88c6f505c3 = prep_db2_lvfill_v4 with ONLY: the fill program code/fill_LV5_v7.py and the window folder's key from the member's farm (key_of(P, farm)).

What T1 to T5 mean for a fill: T1 the fill imports through the loader and runs the member's call (rc 0, no pack built in the farm); T2 the day's fill file is made with every second filled (missing 0); T3 the values against a recompute apart (B1: A1E's tools/b1_fill_vs_day_a1e_v2.py 61c58065760cdc48 against the built day files; A4: the fill's own 3 checks, the producer's at(e)); T4 the check bites (A4: one planted fault in A4's at(e) fails 3 of 3 checks, job 8936; B1: the same tool finds the old fill's S13 570 and S14 563 DIFF, job 8932); T5 the fill file's pickle bytes equal to the fill of the built day on 20 Jul (r7) and the window fill on 19 Jul (r6), or the new key's own 19-day refill run twice (B1: jobs 8932 and 8983, 15 of 15 SAME).

B1 (PREP_LVF_B1), 6 to 20 Jul made on packs_l0b_fill (the trades WITH the outage fill, as the day builds read them), key B1_689bcd8551b8db6a: S13 EQUAL 2,215 DIFF 0, S14 EQUAL 2,215 DIFF 0 (job 8983, B1_FILL_VS_DAY.txt); 20 Jul = the r7 build's fill by pickle bytes; job 8983 against job 8932: 15 of 15 SAME; 3 workers 450 s for 15 days, max RSS 4,415 MB.
A4 (PREP_LVF_A4), key A4_161e57beda4dc869 unchanged: 20 Jul (check 3) 122.6 s wall, 113.8 s cpu, 987 MB, = work_LV5/fill r7 by pickle bytes; 19 Jul (check 1) 101.6 s, = work_LV5/fill (job 8892, edition 4: A4's code in editions 5 to 7 is edition 4's); the planted fault caught by 3 of 3 checks (job 8936, edition 5).

INSTALL PASS PREP_LVF_B1 fill_LV5_v7.py 6790b8252bc7fe8b T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8932,8983

## PREP_LVF_E1: ITS WINDOW (LYD, 7 Oct 2026, board spL; FOR LYD 11:41:05Z (1), 13:13:14Z)
The code is unchanged (code/fill_LV5_v3.py eafc582b4eef93a4, prod_E1_v2 c308421889b31bb7, driver work_E1R/drivers/prep_db2_lvfill_v4.py f75512f0dd7ae0d1). Only the member's links window: mklinks:-23:0 (was -4:0). E1 reads Hyperliquid derivative_ticker for D-23 to D (prod_E1_v1 HIST_DAYS 22 and the day before); with D-4 to D it rebuilt 703 to 740 packs from the raw files every day (jobs 8852, 8834: 527 s wall, 193 s cpu); packs_l0b holds them all under the same names (the raw file's sha16 and the reader's sha16).
T1 the fill runs through the loader on the window (0 packs built); T2 every second filled (missing 0); T3 the fill's 3 checks EQUAL (E1's plain at(e)); T4 E1's own T1 to T4 stand (code unchanged); T5: 20 Jul pickle dd27ebb4ce731fa9 = work_LV5/fill r7's (job 8867: 44.4 s, cpu 42.2 s, 916 MB; job 8868 from a folder of only E1's inputs: 31.8 s, 30.7 s cpu, 764 MB), 19 Jul d171f4777c29f82b = work_LV5/fill's (job 8870, check 1 as that fill was made).

INSTALL PASS PREP_LVF_E1 fill_LV5_v3.py eafc582b4eef93a4 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8867,8870

## THE FILL EDITIONS 8 TO 10 (LYD, 7 Oct 2026, board spL; FOR LYD 12:31:06Z, 12:32:37Z, 13:13:14Z)
Each edition below is the one before with ONLY its change (from fill_LV5_v7.py 6790b8252bc7fe8b, part "THE FILL EDITIONS 4 TO 7"):
- fill_LV5_v8.py da125a27792348a1: C6: C4.top read ONCE per stream over every whole second the fires' 24 h windows hold, each fire's grid its slice, one fire at a time (edition 7: 24 fires' grids concatenated per read, 7.6 GB); the check's plain at(e) runs the one job of edition 1's at() that S01 to S06 come from (V1._job 'btc' with at()'s own day, seconds and roots), not the coins' S08 jobs the check never compares (job 8956: 172 of 249 s profiled).
- fill_LV5_v9.py 959f6ac1a8db7aa4: D2 and D3: the fill keeps its own _run result (each roster coin's state at each moment it read) and the check's plain at(e) gets the states from it when every moment at(e) asks is among them (a coin's state at a moment depends only on its files and that moment), else the producer's own _run; at(), _assemble and the rules are the producer's own.
- fill_LV5_v10.py 6e55a7d0d75b9ea3: C5's check gives at(e) the fill's C1 rows through C5.at()'s own c1 argument; D4's check reads the fill's own _run states (mode 'at'); the kept states follow the fill's current day.
Driver work_LYD/speed/v10/prep_db2_lvfill_v10.py 020b30fe4fc92a7e = prep_db2_lvfill_v7 253d4a88c6f505c3 (through v9 2fec958de84360f6) with ONLY the fill program code/fill_LV5_v10.py.
T1 to T5 as in the part of editions 4 to 7; the checks still bite: A4's planted fault 3 of 3 FAIL (job 8936, the check rule unchanged since). T5, job 9027 (and 9030 for C4): every family below, 20 Jul with check 3 against the r7 build's fill and 19 Jul with its window fill's check count against work_LV5/fill, by pickle bytes: all SAME.

| Member | 20 Jul wall (was) | cpu | peak MB (both days) | 19 Jul wall |
|---|---|---|---|---|
| PREP_LVF_A4 | 102.9 s (356 s 8828, 526 s 8834) | 95.1 s | 980 | 90.6 s |
| PREP_LVF_A2 | 113.6 s (292 s 8834) | 104.7 s | 1,251 | 92.7 s |
| PREP_LVF_C4C6 | C4 31.0 s + C6 15.3 s (308 s 8834, 7.6 GB) | 26.0 + 12.5 s | 4,430 | 22.7 s + 4.5 s |
| PREP_LVF_D3 | 60.6 s (237 s 8834) | 50.6 s | 1,792 | 50.1 s |
| PREP_LVF_D4 | 43.5 s (194 s 8834) | 37.7 s | 2,371 | 31.2 s |
| PREP_LVF_D2 | 74.6 s (172 s 8834, 9.9 GB) | 27.6 s | 6,088 | 74.8 s |
| PREP_LVF_C5 | 73.6 s (158 s 8834, 8.2 GB) | 31.3 s | 5,789 | 75.7 s |

INSTALL PASS PREP_LVF_A4 fill_LV5_v10.py 6e55a7d0d75b9ea3 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8936,9027
INSTALL PASS PREP_LVF_A2 fill_LV5_v10.py 6e55a7d0d75b9ea3 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8953,9027
INSTALL PASS PREP_LVF_C4C6 fill_LV5_v10.py 6e55a7d0d75b9ea3 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9027,9030
INSTALL PASS PREP_LVF_D3 fill_LV5_v10.py 6e55a7d0d75b9ea3 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8993,9027
INSTALL PASS PREP_LVF_D4 fill_LV5_v10.py 6e55a7d0d75b9ea3 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9027
INSTALL PASS PREP_LVF_D2 fill_LV5_v10.py 6e55a7d0d75b9ea3 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8993,9027
INSTALL PASS PREP_LVF_C5 fill_LV5_v10.py 6e55a7d0d75b9ea3 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9027

## THE FILL EDITIONS 11 TO 13 (LYD, 7 Oct 2026, board spL; FOR LYD 12:31:06Z (1): each fill at most 60 s; FOR ALL 11:18:54Z: caching)
Each edition below is the one before with ONLY its change (from fill_LV5_v10.py 6e55a7d0d75b9ea3):
- fill_LV5_v11.py bc8214c0eb3e4674: for A2 and A4: (a) A1's day() kept on disk once per day; (b) A2's check reads A1's per-coin states from the fill's own A1._run (A1.at ran A1._run for every roster coin for each coin asked: 37 times per check).
- fill_LV5_v12.py 3fffc7ed593962fb: the packs root in the cache id is the folder the liquidations packs really live in (edition 11 took the farm link's folder: two ids for the same packs, job 9072).
- fill_LV5_v13.py 804028019215511f: the kept _run takes the producer's further positional arguments (A1.day passes d0: edition 11 raised TypeError when A1's day was not cached, job 9072) and runs the producer's own _run when they are given.
Driver work_LYD/speed/v13/prep_db2_lvfill_v13.py 3c46b49c9a47169b = prep_db2_lvfill_v10 020b30fe4fc92a7e with ONLY the fill program code/fill_LV5_v13.py.

THE CACHE (for BUILD_FOLDER_V1): what: A1's day() result of a day (every A1 row of the day and its manifest), as A1.day returns it; where: ${DATA_DRIVE}/judge_scratch/work_LV5/a1day/<id>/<D>.pkl.gz (the environment LV5_A1DAY names another folder, tests only); key: id = the sha16 of A1's files (name@sha16), the day, the roster file and its sha16, the folder its liquidations packs really live in, the store and expected (KEY.txt beside lists them); check: a file is read only under its id (a changed A1 file, roster or packs root gives another id, so a new day is computed); written once (a part file renamed into place, never over); who makes it: PREP_LVF_A4 and PREP_LVF_A2 of each day (the day D, and D-1 when the cache lacks it). A day built with an empty cache computes D-1 too (about 100 s for A4 on 20 Jul instead of 54 s).

T5, job 9087 (a new test cache): A4 19 Jul (check 1) 87.5 s SAME (computing A1's 18 and 19 Jul into the cache); A2 19 Jul 3.2 s SAME; then side by side as in a day build, each computing A1's 20 Jul and reading 19 Jul from the cache: A2 20 Jul (check 3) 51.7 s, cpu 51.3 s, 989 MB, SAME; A4 20 Jul (check 3) 53.9 s, cpu 53.4 s, 1,378 MB, SAME. All against work_LV5/fill by pickle bytes. The checks still bite (A4's planted fault, job 8936; the check rule is unchanged).

INSTALL PASS PREP_LVF_A4 fill_LV5_v13.py 804028019215511f T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8936,9087
INSTALL PASS PREP_LVF_A2 fill_LV5_v13.py 804028019215511f T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9087


## THE FILL EDITIONS 14 AND 15 (LYD)

Each edition below is the one before with ONLY its change (from fill_LV5_v13.py 804028019215511f):
- fill_LV5_v14.py 525bfe76d8a3d852: Y3's check. Y3's day() row carries rule 24's flag 'fid=<fid>' (prod_Y3_v4 fid_row, lines 238-241) and at()'s row does not, so edition 13 and every earlier one compared g[1:] == r[1:] and read False on every fire (20 Jul r8 to r13, the window fills); at()'s row now passes through the producer's own fid_row before the compare. No value, key or row changes; only the pickles' check field.
- fill_LV5_v15.py 6614f8a6198e5f0d: plain_at restores every producer _run that keep_run replaced, once the check's at(e) returns. Found by CLK (job 9262): edition 10's replacement stayed in the module and had no 'mode' parameter, so in a several-day call the next day's at_many_D4 ran _run in 'day' mode (IndexError in D4's _assemble; LYD's refill 9176 lost 12 of 15 D4 days). A day build fills one day per process and never met it; refills do.
Driver work_LYD/speed/v15/prep_db2_lvfill_v15.py 459141bdd62e6023 = prep_db2_lvfill_v13 3c46b49c9a47169b with ONLY the fill program code/fill_LV5_v15.py.

INSTALLED FOR PREP_LVF_Y3 ONLY: the check fix is Y3's; the other ten PREP_LVF rows stay on their editions (the restored _run matters only in a several-day call: refills, which run fill_LV5_v15 directly). Keys unchanged (the key names the producer files, not the fill).

T5:
- job 9336 (fill_LV5_v15, TWO days in ONE process, 9 and 10 Jul, check 1): D4, D2, D3, A2, Y3: 10 of 10 EQUAL work_LV5/fill in every field but edition and check, checks all True (D4 was edition 10's failing case).
- job 9294 (v14) and job 9394 (v15): Y3 of 19 and 20 Jul, check 3: every field but check EQUAL work_LV5/fill/Y3_ebb6967c76b6fbaa, key unchanged, checks 3 of 3 True each day (before: False).

INSTALL PASS PREP_LVF_Y3 fill_LV5_v15.py 6614f8a6198e5f0d T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9336,9394

## PREP_LVF_E1 ON E1 EDITION 3 (BED, 8 Oct 2026; the JUDGE 17:12:16Z (2) item 1)
The code: code/fill_LV5_v16.py 7136fe6ecf5938f7 = code/fill_LV5_v3.py eafc582b4eef93a4 (PREP_LVF_E1's edition in force; editions 4 to 15 are LYD's, for other families, and are not in it) with ONLY at_many_E1: an E1 edition with market_rows_b (prod_E1_v3.py 853f31ca8f4257ef, CARD_E1_V9 rules 23 to 27: S07 on Binance) gets its own _run (six values: the Binance reads and their clock hours beside) and market_rows_b at the fire seconds, the call its at(e) makes at e; an E1 edition without it (prod_E1_v2) is called exactly as in v3. The driver: work_BED/prep_db2_lvfill_v16.py 4bfb89b8fc45dcd8 (= work_E1R/drivers/prep_db2_lvfill_v4.py f75512f0dd7ae0d1 with only FILL and the import). The key: E1_546f0639d0bcc39b (edition 2's E1_3ea5b0fa5bbc2620); the window 6 Jul to 6 Oct made new by edition 3 in work_BED/e1v3_fill (job 10126: 6 Jul to 22 Sep; job 10150: 23 Sep to 6 Oct on the switch's root work_REPLAY/root_phase1r, whose engine fires of 25 Sep on are the replayed ones) and placed in work_LV5/fill by the JUDGE at the install. The links window mklinks:-23:0 unchanged (edition 3 reads Binance's ticker of D-22 to D).
The name: BED first wrote the two files as fill_LV5_v4.py 16c535f2aa49d8dc and prep_db2_lvfill_v5.py 477f65b436f6ebc6, names LYD's editions hold (work_LYD/speed/a4v4); 16 is the next free number of both. The tests below ran on fill_LV5_v4.py 16c535f2aa49d8dc. work_BED/bed_rename_check_v1.py f7fcc41ae43fc3cc (work_BED/rename_v1/RENAME_CHECK_V1.tsv 80d5ba9b48572c52): each renamed file is the same program as the first (ast without the module docstring identical, after the swap of the fill's module name in the driver; every line that differs is a comment or a docstring line; the fill reads no __doc__). The fill's pickles hold no name of the fill's own file: their key and manifest name the E1 producer's files only (4 Aug of job 10124 and 16 Jul of job 10126 searched: no "fill_LV5").
T1 the fill through the loader (before the install, through edition_loader_v1's test switches DB2_PE and DB2_CODE_DIR), rc 0: job 10118. T2 every second filled: missing 0 on 20 Jul (85 seconds), 4 Aug (165) and 19 Sep (271): job 10118. T3 the fill's own 3 checks (E1 edition 3's plain at(e)) EQUAL on the 3 days, and every second on a whole minute (2, 2 and 7) equal to job 10108's day rows of edition 3: job 10118 (E1V3_FILL_CHECK.tsv 0b87f25c6e7bd056). T4 the check bites: at_many_E1 broken on purpose (edition 3's _run with Hyperliquid's market rows, edition 2's S07) on 4 Aug: 165 of 165 seconds differ from the true fill, and the fill's own check is False at 3 of its 3 seconds: job 10124. T5 4 Aug filled twice through the fill's one(): the pickles' bytes 96d81afc90c8339b twice (the two .gz files differ only in gzip's header time, bytes 4 to 8): job 10124 (E1V3_FILL_T4T5.tsv 37f9c1525df24847). Memory: at most 1,155 MB in one process (job 10124: three fills of 4 Aug one after the other, 3 checks each, the pool's 37 coins); 1,140 MB (job 10118, the default root's 50 coins). Time a day: 470 and 493 s with 3 checks on the pool's 37 coins (job 10124), 971 to 1,081 s with 3 checks on the default root's 50 coins (job 10118), with 1 check 144 to 777 s, median 222 s, on the pool's 37 coins, 3 days at a time beside other jobs (job 10126, its first 36 days, 6 Jul to 10 Aug).

INSTALL PASS PREP_LVF_E1 fill_LV5_v16.py 7136fe6ecf5938f7 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 10118,10124
