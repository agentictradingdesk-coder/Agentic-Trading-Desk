# CARD_TRADES_FILL_V4: the fill of the missing trades (V3 with the add: coins added to a day already filled)

**V4 (TRF for the JUDGE, 6 Oct 2026, 17:5x UTC; board 2d; the JUDGE's work order of 17:13Z). Status: PROPOSED to the JUDGE. V4 = V3 (c56018197c2b3ce3) with ONE change: the add, a new P1 command that fills coins added to a day whose fill marker exists, into a SECOND marker; the first marker, its part and its packs are never touched; the fill rules 1 to 15 do not change. Why: APT and HBAR were off the real 17 Aug roster, so their trades packs of 17 to 23 Aug sit in K's later markers (K/DONE/trades_v1_<D>_v2, OK) and in no fill marker; P1 skips a day whose fill marker exists (v2 b52354cc083c2da8 and v3 263ab25e5b17a1e2, their docstrings), so KF holds links to their unfilled packs. The 37-coin phase 1 roster (BLD's root ${DATA_DRIVE}/judge_scratch/work_BLD/root_phase1, COIN_LIST_PHASE1_V1.tsv 9c69877aa057e21d) reads them: 14 coin-days, short on every one (BLD's census, section 7c: 97 coin-minutes, 4,017 trades). With it: P1's next edition code/build_trades_packs_v4.py (section 1), rule 16 (section 2), the cases E29 to E38 (section 4), the V4 tests (section 5), the 14 coin-days (section 7c), O-F (section 8), the register's next edition registers/TRADES_FILLED_MINUTES_V4.tsv (rule 14). Every other rule, case and number as V3.**

**V3 (TRF for the JUDGE, 6 Oct 2026, 10:4x UTC; board p3, unparked by the owner 10:1xZ). Status: PROPOSED to the JUDGE. V3 = V2 (23a9a2b9ff768af1) with ONE rule changed: rule 2's next-day stop (FILL_NEXT_DAY_MISSING) now holds only when minute 23:59 of D differs from Binance's candle; its cases E23 to E28 (section 4). With it: P1's next edition code/build_trades_packs_v3.py, which can refill the coin-days that stop left (section 1); the register's next edition registers/TRADES_FILLED_MINUTES_V2.tsv (rule 14); the 2C test plan (section 5); who reads the 9 coin-days, for the rebuild (section 6); the 9 coin-days measured (section 7b); O-E (section 8); the text fix of section 3 rule 2 (the JUDGE 5 Oct 22:46Z). Every other rule, case and number as V2.** It fills the 9 coin-days V2 left as recorded (5 Jul DASH, ETC, VIRTUAL, ALGO; 12 Jul UB, PYTH, JUP; 19 Jul BONK, XPL): 15 coin-minutes, 1,120 trades. Nothing to download: their Binance trade files and candles are already on the SSD (section 7b); the missing piece is a Tardis file of D+1, which is not a Binance file and which V3 no longer needs for them.

TRF for the JUDGE, 5 Oct 2026, 19:12 to 20:1x UTC. PAPER F258. Board item 1u (goal 1). **Status (V2, 20:4x UTC, board 1v): APPROVED by the JUDGE (20:1xZ) with the rulings' sections Amended, Timing and Correction: rules 1 to 11 and 13 to 15, rule 12 A, the cases of section 4, the test plan of section 5. V2 = V1 with those rulings written in; nothing else changed.** It unblocks 1v (the pack builder's fill edition, tested T1 to T5) and then 1w (20 and 21 Jul rebuilt on the filled packs; the short days of 6 to 19 Jul in their r3). Tonight's chain (the owner 19:4xZ).

- Rulings: judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_TRADES_V1.md (ec55109df5a3734e, with its sections Amended, Timing and Correction; 46d21eac62bc438c before the Correction): fill from Binance's daily trade files; **the fill lives in the trade packs only, each filled row marked in the pack; the producers' code does not change, they are rebuilt on the filled packs; ONE register of the filled coin-minutes (registers/TRADES_FILLED_MINUTES_V1.tsv); no FILLED flag on each value**; known_at = t + the day's 99th percentile delay (O2 A); O3 A the feed-alive rules read the recording only; O4 A candles first, a trade file only for a coin-day with a short minute; O5 A a STREAM_HEALTH alarm for partial outages. The JUDGE's line 'FOR TRF:' of 19:40:01Z: the proposals are the pack builders' and readers' next editions only, plus that register. The Correction (the JUDGE, 20:1xZ): the fill lives in the trades_v1 packs only; reader_v6 and reader_v7 keep the recording (rule 12 A); O-B YES (the look-back days 20 Jun to 5 Jul filled too, 4 and 5 Jul first); O-C YES (KF); O-D A (section 3, lane SHP). The owner may overrule (section 8).
- Measured: step 1, judge1_20260906/work/_judge_scratch/TRADES_FILL_STEP1_V2.md (5da89a3e7bff734c); the step 2A census, W/census_r1 (section 7).
- Paths: W = ${DATA_DRIVE}/judge_scratch/work_TRF; X = ${DATA_DRIVE}/judge_scratch/extcheck; K = ${DATA_DRIVE}/judge_scratch/packs_l0b (the recording's packs); KF = ${DATA_DRIVE}/judge_scratch/packs_l0b_fill (the filled packs, O-C YES); code/ and registers/ = .../testbed/value_audit/.

## 0. The proposal, short

- **V4, the change:** a new command, add. For a day whose fill marker exists, the coins of that day's roster (the forensics root VOLAT_FOR, as the day builds read it) that K holds OK (any of K's trades_v1 markers of D) and that no marker of D in KF names (fill, refill, add) are filled by rules 1 to 11 at the fill marker's L_day, into a second marker KF/DONE/trades_v1_<D>_fill_add<n> and its part KF/DONE/FILLED_MINUTES_<D>_add<n>.tsv. The fill marker, its part and its packs are never touched. The register's next edition V4 reads the add parts too. For the 14 coin-days: APT and HBAR, 17 to 23 Aug.
- **V3, the change:** V2 stopped every short coin-day whose next-day Tardis file is missing. That file only matters for a trade stamped in D and received after midnight, so only for minute 23:59. V3 stops only when 23:59 differs; the other coin-days fill as usual. The 9 coin-days V2 stopped are short at 22:20 (5 Jul), 00:31 (12 Jul) and 17:01 to 19:08 (19 Jul), never at 23:59.
- **V3, the tools:** code/build_trades_packs_v3.py = v2 with rule 2 V3 and a refill command for the coin-days that rule left; registers/TRADES_FILLED_MINUTES_V2.tsv = V1's 8,515 rows plus those 15 (expected 8,530 coin-minutes, 4,108,086 trades). V1, v2 and every pack v2 wrote stay.
- **One new tool: code/build_trades_packs_v2.py (P1), the next edition of the trades pack builder.** For each short coin-day it writes the filled trades_v1 pack (Binance's missing trades merged in, each marked), in KF; every other pack is a link to K.
- **No reader edition.** The producers keep their readers (trades v1, liquidations v6 and v7). A filled pack keeps its base meta, so each reader takes it as fresh by its own rule and never rebuilds it (step 1, check 4: 150 filled packs, none rebuilt).
- **One register (P2), registers/TRADES_FILLED_MINUTES_V1.tsv**: day, coin, minute, filled trades, source. Expected from the census: 4,562 coin-minutes, 3,014,758 trades.
- **The liquidation packs (reader_v6, reader_v7): O-A A, ruled by the JUDGE 20:1xZ: they are not filled; they stay links to K.** Their trades part is the feed-alive guard of the liquidation stream (alive, thin), and liquidations have no Binance file to fill from. Filled, A1 would read a dead feed as alive and give 0 liquidation dollars where it should say TRADES_HOLE (14 Jul: 653 coin-minutes with no recorded trade). O3 A says the same. The amended text named them; the Correction (20:1xZ) rules A; the owner may overrule (section 8).
- **The census found outages on all 16 days**, not only 19 to 21 Jul: 806 of 808 coin-days have a short minute; 3,014,762 trades missing; 14 Jul 12:30 to 13:00 is a 31-minute outage (2,403,708 trades; 653 coin-minutes with no recorded trade).
- **New fact:** Tardis splits its daily files by arrival. A trade stamped just before midnight and received after it sits in the next day's file (ZEC 7 Jul, TIA 12 Jul, ETH 14 Jul). It is recorded, so it is never filled (rule 2).
- **STREAM_HEALTH (O5, P3, not a fill edition):** 3 settings, coins and trades short of Binance's candle in a closed minute; it keeps reading the recording (K), never KF.

## 1. (a) Where the fill lives: the 3 pack families

Builders named from the pack markers in K/DONE (each names the module that built its packs). No MAP lookup was run (the JUDGE's resume note of 19:12Z: no MAP checks).

| Family | Its reader (sha16), unchanged | Built today by | Next edition (proposal) | Why no existing tool does it |
|---|---|---|---|---|
| trades_v1 | code/prod_reader_trades_v1.py (926b7ff5dfa16411) | its own build_pack, called by work_PK/pk_build_v1.py (PK markers, 13 Jun to 20 Jul), code/day_build_v1.py via pk_build_v1.one (DAYB marker, 21 Jul), code/build_trades_packs_v1.py (fefcba92ad6e38bb) | **P1 code/build_trades_packs_v2.py** | every builder reads only the Tardis file; none reads Binance's file, marks a row filled, stamps its arrival or writes the register |
| reader_v6 | code/prod_reader_liquidations_v6.py (8566228f82a32839) | its own build_pack via pk_build_v1.py; day_build_v1.py (21 Jul) | none (O-A A, ruled 20:1xZ); if the owner overrules: P1 writes them too, the trades part by the reader's own rule (step 1's tr_parts, check 1: equal to the shared arrays on the recorded trades, 50 coins) | O3 A: the trades part is the feed-alive rule (tr_counts only in thin(); tr_live only in alive(), alive_all() and STREAM_HEALTH) |
| reader_v7 | code/prod_reader_liquidations_v7.py (7b8d28b2543fe3cf) | the same | the same | the same |

**P1, code/build_trades_packs_v2.py:** python3 build_trades_packs_v2.py --days D1,D2 [--coins C1,C2] [--workers n] [--l-us N, tests only]; then python3 build_trades_packs_v2.py register --days ... (the register, once). Per day: L_day first (rule 5), then each OK coin of K/DONE/trades_v1_<D>: the census (rule 1); NONE_NEEDED or NOT_CHECKED: links in KF; a short minute: the fill (rules 2 to 9), a new pack in KF; a STOP: links, the reason in the marker. Writes only new files ('x') and links: KF/<family>/<BASE>/<D>.npz, the marker KF/DONE/trades_v1_<D>_fill (per coin: state, filled rows, the new pack's sha16), the day's register part KF/DONE/FILLED_MINUTES_<D>.tsv. Every multiprocessing call under the __main__ guard.

**P1 V3, code/build_trades_packs_v3.py (step 2C):** v2's commands (build, register) with rule 2 V3, and one more: python3 build_trades_packs_v3.py refill --days D1,D2 [--coins C1,C2] [--workers n] [--k K] [--kf KF] [--store S] [--ext X]. Per day: its fill marker KF/DONE/trades_v1_<D>_fill must exist (else the day is refused); each coin-day it names STOP FILL_NEXT_DAY_MISSING runs again under rules 1 to 11 with rule 2 V3, at the day's L_day recomputed by rule 5, which must equal the marker's L_day_us (else ERROR); KF/trades_v1/<BASE>/<D>.npz must be a link to K's pack (else ERROR). A coin-day that fills: that link moves (mv -n, never removed) to KF/_superseded/trades_v1/<BASE>/<D>.npz and the new pack is written in its place ('x'); one that stops again keeps its link. New files per day: the refill marker KF/DONE/trades_v1_<D>_fill_v3 (the fill marker's form) and the refill part KF/DONE/FILLED_MINUTES_<D>_v3.tsv; a day whose refill marker exists is skipped. register --out registers/TRADES_FILLED_MINUTES_V2.tsv reads each day's part and its refill part (a coin-minute in both: refused) and names NOT FILLED the coin-days whose last state (the refill marker's, else the fill marker's) is STOP or ERROR. Everything else as v2.

**P1 V4, code/build_trades_packs_v4.py (board 2d):** v3's commands (build, refill, register) with their rules unchanged, and one more: python3 build_trades_packs_v4.py add --days D1,D2 [--coins C1,C2] [--workers n] [--k K] [--kf KF] [--store S] [--ext X] [--for F] (F = the forensics root of the roster; default VOLAT_FOR through code/paths_v1.py, as the day builds). Per day: rule 16. register --out registers/TRADES_FILLED_MINUTES_V4.tsv reads each day's fill part, refill part and add parts (a coin-minute in two: refused) and names NOT FILLED the coin-days whose last state (the last of fill, refill, add 1, add 2 ... that names the coin) is STOP or ERROR. Exit code 3 when a day is refused or a coin-day ends ERROR.

## 2. (b) The rules of the fill (P1), each with its case

One requirement each; the ruling in brackets; the cases in section 4. A STOP writes no pack for that coin-day (its packs stay links to K), names the reason in the marker and goes to the JUDGE; the other coins go on.

1. **The census decides** [O4 A]. Each of the 1,440 minutes of D is compared with Binance's 1-minute candle, X/<D>/klines/<SYM>_<D>.json: trade count (field 8), volume (5), taker-buy volume (9), high (2) and low (3, both only when the minute has a recorded row), against the recorded rows stamped in the minute, bad and dup rows left out, the rows of D+1's Tardis file stamped in D counted (rule 2). This is lat_TRF_v3's and v4's rule (kcmp) plus the next day's rows (the census did not read them: its 3 split minutes, section 7). No minute differs: NONE_NEEDED (links, no trade file read). A minute differs: the fill, rules 2 to 9. No klines file: NOT_CHECKED (links). A klines file without the 1,440 candles of D: STOP FILL_KLINES_SHORT (the 16 days: 808 of 808 files hold 1,440). (E1, E2, E3, E21, E22)
2. **A filled trade** [O1 A]. A row of Binance's trade file of (coin, D) whose id no row of the coin's Tardis file of D holds (any row, bad and dup rows too) and no row of its Tardis file of D+1 stamped before D+1 00:00 holds. Tardis splits by arrival (measured: ZEC 7 Jul, TIA 12 Jul (2), ETH 14 Jul: stamped 2 to 3 ms before midnight, in the next day's file); such a trade is recorded, never filled. D+1's Tardis file missing when D needs the fill: **V3: STOP FILL_NEXT_DAY_MISSING only when minute 23:59 of D differs from its candle (rule 1's compare, with no D+1 rows to count); otherwise the fill goes on with no D+1 rows** (V2 stopped every such coin-day). Why: a trade of D sits in D+1's file only when it was received after midnight. When 23:59 equals its candle, every trade of 23:59 is in D's file, so it was received before midnight; a trade stamped at 23:58:59.999 or before would need over 60 s to cross midnight, and the slowest recorded trade took 1.405 s on 5 Jul, 3.143 s on 12 Jul and 1.336 s on 19 Jul (max_ms of W/census_r2/LAT_DAY_V2.tsv 8dfaea1fedd0964f and W/census_r1/LAT_DAY_V2.tsv 23187bdea76c9e8f; over_5s 0 on each). The file is missing when the coin left the roster that Monday: the store holds no Tardis file of D+1 for it (section 7b). 22 Jul's files exist for 21 Jul. A filled row keeps Binance's id, time (t = time in ms x 1,000), price, amount (qty) and taker side (is_buyer_maker true: the taker sold, side -1; false: bought, side +1). (E4, E5, E6a, E6b, E23 to E28)
3. **Binance's own file** [O1 A]. X/<D>/trades/<SYM>-trades-<YYYY-MM-DD>.zip: its sha256 equals its .CHECKSUM file's; one csv inside with the header id,price,qty,quote_qty,time,is_buyer_maker; every row's time inside D. Otherwise STOP FILL_SOURCE_BAD; the file missing: STOP FILL_SOURCE_MISSING. (E7, E8, E9)
4. **Exact numbers** [dollars exact, rounded once, half up]. As v1: px = price x 10^pp, units = px x amount x 10^qp. A filled price or amount must be exact at the pack's pp and qp; when one needs more decimals, pp or qp grows to the smallest that holds every value of both files exactly and every row's px and units are written at the new scale (the producers read pp from the meta, as they do across days; no row's dollars change). (E10)
5. **known_at** [O2 A]. A filled row's arr = t + L_day. L_day = the 99th percentile (numpy, linear) of arr - t over every row of the day's v1 packs with bad false, t >= 0 and arr >= 0 (dup rows in), all OK coins of K/DONE/trades_v1_<D>, rounded half up to a whole microsecond: the census's measure (20 Jul 93,407 us; 21 Jul 48,137 us). The producers then count the row only when arr <= the value's moment, like any row. (E4, E11, E20)
6. **The variant beside, off** [O2 A]. An extra array arr_pre: an outage of a coin = its filled trades split where two follow more than 30 s apart (GAPS_V1's rule); L_pre = the 99th percentile of arr - t of the coin's recorded rows stamped in the 10 s before the outage's first filled trade, rounded half up; no such row: L_pre = L_day. A filled row's arr_pre = t + L_pre; a recorded row's arr_pre = arr. No producer reads it (their code does not change); it is there for the tests and for anyone who asks. (E12, E13)
7. **The after-check** [O1 A]. After the fill every minute of D equals Binance's candle, compared as rule 1. Otherwise STOP FILL_MISMATCH with the minutes. A recorded bad row keeps its id (rule 2), so its minute stays short and the coin-day stops; measured: 0 bad and 0 dup rows among the 459,571,382 rows of the 16 days. (E5, E14)
8. **The row order and line.** A filled row goes right after the last recorded row whose id is below its own (the running maximum of the recorded ids; fill_TRF_v1's rule); recorded rows keep their order. line = the row's place in the filled pack, 2 to N + 1 (v1's file-line order, extended): prod_C13_v2 orders trades of one stamp by line (M:r3_order_stamp_file_line) and prod_A6_v1 reads it too, so line must follow the id order. The row's own line goes to src_line. t stays non-decreasing (20 Jul: 50 of 50 filled packs); arr does not (29 of 50, FILL_PACKS_V1.tsv): step 1 ran the unchanged producers on such packs (every value as Binance's but the 36 named by our own window rules). (E15)
9. **The mark in the pack** [amended O1]. New arrays: filled (bool), src (0 the Tardis file, 1 Binance's file), src_line, arr_pre. The base pack's meta stays (module, module_sha16, manifest, has; rows, pp and qp updated), so prod_reader_trades_v1's pack_fresh takes the filled pack as fresh and no producer rebuilds it; the fill adds its own keys: fill_builder and its sha16, fill_source (zip name, bytes, sha16, the CHECKSUM's sha256), fill_klines (name, sha16), fill_next_day (D+1's Tardis file, bytes; V3: [its name, null] when it is missing, rule 2), L_day_us, filled_rows, the outages (first, last, trades, L_pre), the recorded pp and qp. No value carries a flag: a value's source stamp names the Tardis file only (the producers do not change); the register names Binance's file per coin-minute. (E16, E17)
10. **Clean rows.** A filled row is never bad and never dup; recorded rows keep v1's bad and dup. (E4)
11. **The recording alone** [O1 B beside, off; O3 A]. The rows with filled false are v1's rows (t, arr, side, px, units, bad, dup; src_line = v1's line). Anyone who wants the recording leaves out the register's minutes or the filled rows. (E18)
12. **The liquidation packs** [O-A A, the JUDGE 20:1xZ; O3 A]. A (ruled): reader_v6 and reader_v7 of a filled coin-day stay links to K. B (the amended text; not built, the owner may overrule): P1 writes them, the liquidation part copied and the trades part (tr_counts, tr_live_s, tr_live_e) recomputed from the filled rows by the readers' own rule, the rest of the pack and its meta unchanged. (E19)
13. **Where the packs go** [O-C YES, the JUDGE 20:1xZ]. KF = ${DATA_DRIVE}/judge_scratch/packs_l0b_fill: for trades_v1 a real folder per coin, each day a new file or a link to K; every other family (reader_v6 and reader_v7 included, rule 12 A) one link to K's folder; KF/DONE links K's markers and holds the fill markers. The days [O-B YES, the JUDGE 20:1xZ]: every day of K's trades_v1 from 20 Jun to 21 Jul, 4 and 5 Jul first (A6 reads 15 days back, COIN_C1B 16); K holds no trades_v1 marker or pack for 20 Jun, so 20 Jun has nothing to fill. 1w's producer runs set VOLAT_PACKS=KF; STREAM_HEALTH and every other run keep K (O3 A). Nothing in K changes, so the running r2 builds of 6 to 19 Jul (C14) are untouched.
14. **The register** [amended O1]. registers/TRADES_FILLED_MINUTES_V1.tsv, one row per (day, coin, minute) holding a filled trade: day (YYYYMMDD), coin (the marker's coin: BTC, PEPE), minute (HH:MM of Binance's trade time), filled_trades, source ('<zip name>@<its sha16>'); sorted by day, coin, minute; written once, from the day parts, when every day is built. filled_trades of a coin-minute equals the census's count_short there, except the next-day-file minutes (none filled). (E17) V3: its next edition registers/TRADES_FILLED_MINUTES_V2.tsv, the same columns and rules, written once from the day parts and the refill parts (section 1) after the refill; V1 stays. V4: registers/TRADES_FILLED_MINUTES_V4.tsv, the same columns and rules, from the day parts, the refill parts and the add parts (rule 16); a coin-day's last state is that of the last marker naming it (fill, refill, add 1, add 2 ...); V1 to V3 stay.
15. **Same inputs, same pack.** The v1 pack, the Tardis files of D and D+1, the klines file, the trade file and L_day give the same arrays, meta and register rows (T5).
16. **The add (V4)** [the JUDGE's work order 17:13Z: a second marker, the first marker and its packs untouched, the fill rule of V3]. For a day D whose fill marker KF/DONE/trades_v1_<D>_fill exists:
   (a) **The coins to add:** the coins of the roster of D's week, <F>/knowledge/roster/ROSTER_<Monday of D>.csv (its coin column; the lines that start with # left out; read as day_complete_v17's read_roster), that an OK row of one of K's trades_v1 markers of D names (K/DONE/trades_v1_<D> or K/DONE/trades_v1_<D>_v<n>; the symbol of the first such row), and that no marker of D in KF names (the fill marker, the refill marker trades_v1_<D>_fill_v3, an earlier add marker); --coins narrows them. A roster coin with no OK row in K, and a K coin off the roster, are not added (the log names them). No coin to add: nothing is written.
   (b) **L_day:** the fill marker's L_day_us, recomputed by rule 5 over the OK coins of K/DONE/trades_v1_<D> (the coins the fill marker measured); not equal: the day is refused. The added coins never enter L_day: one L_day per day, the same for every filled row of D (O-F).
   (c) **The fill:** each coin to add runs rules 1 to 11 (rule 2 V3) at that L_day. Its path KF/trades_v1/<BASE>/<D>.npz must be the link to K's pack or absent; anything else: ERROR, nothing changed. FILLED: the new pack takes the path (a link moves first, never removed, to KF/_superseded/trades_v1/<BASE>/<D>.npz). Not filled (NONE_NEEDED, NOT_CHECKED, STOP): a link stays; an absent path becomes the link to K's pack (rule 13).
   (d) **New files only:** the add marker KF/DONE/trades_v1_<D>_fill_add<n> (the refill marker's form; its first line names the fill marker and the roster file, each with its sha16) and its part KF/DONE/FILLED_MINUTES_<D>_add<n>.tsv; n = 1 for the first add of D, then 2, 3 ... The fill marker, the refill marker, earlier add markers, their parts and their packs are never touched.
   (e) **Refused, nothing written:** a day without a fill marker, without its roster file, with an add marker and part that do not pair, or whose L_day differs (b). The run's exit code is 3 when a day is refused or a coin-day ends ERROR. (E29 to E38)

## 3. (c) The partial-outage alarm of STREAM_HEALTH (O5 A): P3 [lane SHP (board 1z), O-D A; not built by TRF]

**Why:** STREAM_HEALTH edition 1 (code/prod_STREAM_HEALTH_v1.py, registers/CARD_STREAM_HEALTH_V1.md) sees a stream only through silence (its alive rule starts at 60 s). These outages lose part of the trades for 1 to 15 s, or for 31 minutes with some trades still arriving (14 Jul): every minute end says ALIVE. **P3:** STREAM_HEALTH's next edition (prod_STREAM_HEALTH_v2.py, CARD_STREAM_HEALTH_V2.md; the JUDGE names its lane) adds 3 settings for the stream trades; S01 to S05 do not change (O3 A). It is not a fill edition: O5 A asks for a new alarm, the amended ruling's live gap check; it runs on K (the recording), never KF.

| Setting | Value at a minute end e | Scope |
|---|---|---|
| S06 | the number of roster coins whose recorded trades in the minute that closed at e - 60 s are fewer than Binance's candle count of that minute | the stream trades |
| S07 | their names, sorted, joined by ','; NONE when S06 is 0 | the same |
| S08 | the trades short in that minute: the sum over those coins of the candle's count less the recorded count | the same |

**Rules:**
1. The roster: S03's (the coins with a Tardis trades file of D).
2. The minute: the one that closed at e - 60 s, so its candle is final before e (Binance sends a closed candle at its close; the recording's slowest trade of the 16 days took 9.2 s). At the first minute end of D (00:00) it is minute 23:58 of D-1, and at 00:01 minute 23:59 of D-1 (both candles from X/<D>/klines/<SYM>_<D-1>.json, which the fetcher writes beside D's; V3 text fix, the JUDGE 5 Oct 22:46Z: V2 said 23:59 at the first minute end). [OPEN O-D, below]
3. The recorded count: the rows stamped in the minute, bad and dup left out, received by e, from the recording only (O3 A: K's packs, or KF's rows with filled false); the rows of the next day's Tardis file stamped in the minute counted (the file split, fill rule 2).
4. A coin without its klines file is left out and named in the flag NO_KLINES (NO_KLINES:<coin>); no coin with one: empty, reason NO_KLINES (new: no reason of edition 1 says this).
5. known_at = e; stale false; the 8 stamps as edition 1; the source stamp names each klines file read.
6. Live (not the backtest): the engine compares its own count with Binance's kline stream at each candle close; this card defines the backtest value only.

**Its cases (exact, from the census; to be the E cases of CARD_STREAM_HEALTH_V2):**

| Case | Day, e | S06 | S08 | Why |
|---|---|---|---|---|
| SH1 | 20 Jul 06:34:00 | 0 (S07 NONE) | 0 | minute 06:32, before the outage |
| SH2 | 20 Jul 06:35:00 | 48 | 9,024 | minute 06:33, the outage of 06:33:22.748 to :24.291 |
| SH3 | 20 Jul 09:02:00 | 20 | 37 | minute 09:00 |
| SH4 | 20 Jul 15:56:00 and 15:57:00 | 50, then 27 | 10,165, then 399 | minutes 15:54 and 15:55 |
| SH5 | 14 Jul 12:32:00 | 50 | 197,314 | minute 12:30, the 31-minute outage |
| SH6 | 8 Jul 00:01:00 | 0 | 0 | minute 23:59 of 7 Jul: ZEC's trade stamped 23:59:59.997 sits in 8 Jul's file and counts (rule 3) |
| SH7 | a planted roster coin without a klines file | the others' value | the others' value | flag NO_KLINES:<coin> |
| SH8 | every minute end of 20 Jul | S01 to S05 equal edition 1's built rows at every row | | O3 A |

**O-D A (ruled by the JUDGE 20:1xZ; lane SHP), the minute read at e:** A (ruled) the minute that closed at e - 60 s (its candle known before e; recommended: a value never claims what was not yet known); B the minute that closed at e, beside, off (the same minute as the l0b row; the candle arrives just after e, so known_at would be after as_of, which the stamper refuses).

## 4. The cases of P1 (exact answers)

**Base plant P0:** coin TST (TSTUSDT), D = 20260720; minute 06:33 starts at 1,784,529,180 s. The Tardis file of D, lines 2 to 5: ids 1, 2, 3, 6, stamped 06:33:01, :02, :03, :06 exactly, received 2 ms later, sides buy, sell, buy, sell, prices 1.0, 1.01, 0.99, 1.0, amounts 10, 5, 1, 4; its v1 pack built by v1's own build_pack (pp 2, qp 0). The Tardis file of D+1: id 100 stamped 21 Jul 00:00:00.500. Binance's file of D (zip and CHECKSUM), lines 2 to 7: ids 1 to 6 at 06:33:01 to :06, prices 1.00, 1.01, 0.99, 1.02, 1.03, 1.00, qty 10, 5, 1, 2, 3, 4, is_buyer_maker false, true, false, true, false, true. The klines made from Binance's file (minute 06:33: count 6, volume 25, taker-buy 14, high 1.03, low 0.99; other minutes 0). L_day 93,407 us through --l-us (E11 computes it).

| Case | Edge | Planted | Exact answer |
|---|---|---|---|
| E1 | nothing missing | P0, but the Tardis file holds ids 1 to 6 (4: sell 1.02 x 2 at :04; 5: buy 1.03 x 3 at :05); no trade file | NONE_NEEDED; KF/trades_v1/TST/20260720.npz a link to K's; no register row; no trade file opened |
| E2 | the fill | P0 | FILLED, filled_rows 2, a new pack of 6 rows; short minutes before 06:33, after none |
| E3 | no candles | P0 without the klines file | NOT_CHECKED; links; the trade file not opened; no register row |
| E4 | the filled rows | P0 | order ids 1, 2, 3, 4, 5, 6. id 4: t 1,784,529,184,000,000; arr 1,784,529,184,093,407; side -1; px 102; units 204; bad false; dup false; filled true; src 1; src_line 5; line 5. id 5: t 1,784,529,185,000,000; arr 1,784,529,185,093,407; side 1; px 103; units 309; filled true; src 1; src_line 6; line 6 |
| E5 | a bad recorded row | P0 plus a Tardis row id 4 at :04 with side unknown | id 4 not filled; minute 06:33 still short by 1: STOP FILL_MISMATCH 06:33; links |
| E6a | the next-day file | P0 plus Binance's id 7 at 23:59:59.997 (buy 1.00 x 1), its candle at 23:59, and D+1's Tardis file holding id 7 stamped 1,784,591,999,997,000, received 1,784,592,000,005,092 | id 7 not filled; ids 4 and 5 filled; after the fill 0 minutes differ; register: 06:33 only |
| E6b | the next-day file missing, 23:59 short | E6a without D+1's Tardis file | STOP FILL_NEXT_DAY_MISSING (V3 the same: minute 23:59 differs, id 7 in no file of the store) |
| E7 | a bad checksum | P0, one character of the CHECKSUM changed | STOP FILL_SOURCE_BAD |
| E8 | no trade file | P0 without the zip | STOP FILL_SOURCE_MISSING |
| E9 | a row outside D | P0 plus Binance's id 8 at time 1,784,592,000,001 ms | STOP FILL_SOURCE_BAD |
| E10 | more decimals | P0 with id 5's price 1.035 | pp 3; px of ids 1 to 6: 1000, 1010, 990, 1020, 1035, 1000; units of id 5: 3105 (3.105 dollars), of id 1: 10000 (10 dollars) |
| E11 | L_day computed | one coin: 100 recorded rows (ids 1 to 100, one a second from 07:00:01, row k received k ms late) and Binance's id 101 at 08:00:00.000, not recorded; no --l-us | L_day 99,010 us; id 101's arr = t + 99,010 |
| E12 | the variant | P0 | L_pre 2,000 us (ids 1 to 3 in the 10 s before 06:33:04); arr_pre of ids 4 and 5: t + 2,000; of ids 1, 2, 3, 6: their arr |
| E13 | the variant, no row before | P0 with ids 1, 2, 3 at 06:32:41, :42, :43 in both files | L_pre = L_day; arr_pre of ids 4 and 5 = arr = t + 93,407 |
| E14 | the after-check | P0 with the candle's count of 06:33 = 7 | STOP FILL_MISMATCH 06:33 |
| E15 | order and arrival | P0 with id 3 received at 06:33:04.500000 | order ids 1 to 6; t non-decreasing; arr falls at id 4 (06:33:04.093407 after 06:33:04.500000); line 2 to 7 |
| E16 | the meta, the unchanged reader | P0 | module prod_reader_trades_v1.py, module_sha16 926b7ff5dfa16411, manifest [the Tardis file of D] as v1; rows 6; fill keys present (fill_source with the CHECKSUM equal, fill_klines, fill_next_day, L_day_us 93407, filled_rows 2, one outage 06:33:04 to :05, 2 trades, L_pre 2000); prod_reader_trades_v1.TradesReader('TST', packs=KF/trades_v1).pack('20260720') loads it without a rebuild (its sha16 unchanged after the call); d['filled'] = F, F, F, T, T, F |
| E17 | the register | P0 | one row: 20260720, TST, 06:33, 2, TSTUSDT-trades-2026-07-20.zip@<its sha16> |
| E18 | the recording alone | P0 | the rows with filled false (ids 1, 2, 3, 6) equal v1's pack in t, arr, side, px, units, bad, dup; their src_line 2, 3, 4, 5 = v1's line |
| E19 | the liquidation packs | P0 with an empty liquidations file of D | A (ruled): KF/reader_v6 and reader_v7 are links to K's folders, so TST 20260720 of each is K's file. B (not built): new packs, tr_counts at 06:33 = 6 (was 4), one live span [06:33:01.002, 06:34:06.000] as before, the liquidation arrays and the meta equal; v6 and v7 pack_fresh true |
| E20 | a filled trade at midnight | P0 plus Binance's id 7 at 23:59:59.950 (buy 1.00 x 1), recorded nowhere, its candle at 23:59 | filled; t 1,784,591,999,950,000; arr 1,784,592,000,043,407 (after D's last minute end); in D's pack; register row 23:59, 1 |
| E21 | short candles | P0 with 1,439 candles | STOP FILL_KLINES_SHORT |
| E22 | only the next-day file differs | E1 plus E6a's id 7 (in D+1's Tardis file) | NONE_NEEDED (rule 1 counts D+1's row) |
| E23 | V3: next-day file missing, 23:59 equal | P0 without D+1's Tardis file (minute 23:59 holds no trade in either file) | FILLED as E2, the arrays of E4; fill_next_day [trades_TSTUSDT_2026-07-21.csv.gz, null]; register as E17 |
| E24 | V3: next-day file missing, 23:59 short | E20 without D+1's Tardis file | STOP FILL_NEXT_DAY_MISSING; links; no register row |
| E25 | V3: the last moment before 23:59 | P0 without D+1's Tardis file, plus Binance's id 7 at 23:58:59.999 (buy 1.00 x 1), recorded nowhere, its candle at 23:58 | FILLED, filled_rows 3: ids 4 and 5 as E4; id 7: t 1,784,591,939,999,000; arr 1,784,591,940,092,407; arr_pre = arr (no recorded row in the 10 s before it); side 1; px 100; units 100; filled true; src 1; src_line 8; line 8; register rows 06:33 2 and 23:58 1 |
| E26 | V3: the first moment of 23:59 | E25 with id 7 at 23:59:00.000 (its candle at 23:59) | STOP FILL_NEXT_DAY_MISSING; links |
| E27 | V3: 23:59 recorded in full | P0 without D+1's Tardis file, plus id 7 at 23:59:30.000 (buy 1.00 x 1) in D's Tardis file (line 6, received 2 ms later) and in Binance's file (line 8), its candle at 23:59 | FILLED, filled_rows 2: ids 4 and 5 as E4; id 7 recorded (filled false, src 0, src_line 6, line 8); register as E17 |
| E28 | V3: nothing to fill, no next-day file | E1 without D+1's Tardis file | NONE_NEEDED; links; no trade file opened |

**Base plant PA (V4, the add, rule 16):** D = 20260720. TST = P0 (its Tardis files of D and D+1, Binance's zip, CHECKSUM and candles; its v1 pack in K's first marker K/DONE/trades_v1_<D>). TS2 (TS2USDT) = P0 with every price doubled and every recorded row received 5 ms after its stamp: its Tardis file of D, lines 2 to 5: ids 1, 2, 3, 6 at 06:33:01, :02, :03, :06, received 5 ms later, sides buy, sell, buy, sell, prices 2.0, 2.02, 1.98, 2.0, amounts 10, 5, 1, 4; its Tardis file of D+1: id 100 at 21 Jul 00:00:00.500; Binance's file, lines 2 to 7: ids 1 to 6 at 06:33:01 to :06, prices 2.00, 2.02, 1.98, 2.04, 2.06, 2.00, qty and is_buyer_maker as P0; its candles made from it; its v1 pack in K's later marker K/DONE/trades_v1_<D>_v2 (OK). The roster <F>/knowledge/roster/ROSTER_20260720.csv: TST, TS2. First P1 v4's build of D, no --l-us: the fill marker holds TST only (FILLED), L_day_us 2,000 (rule 5 over TST's 4 rows, each 2 ms), and KF/trades_v1/TS2/20260720.npz is the link to K's pack (rule 13). Then the add of D with --for <the plant's root>.

| Case | Edge | Planted | Exact answer |
|---|---|---|---|
| E29 | the add | PA | add marker trades_v1_20260720_fill_add1: one row, TS2 FILLED, minutes_short 1, filled_rows 2; its pack, ids 1 to 6 in order; id 4: t 1,784,529,184,000,000; arr 1,784,529,184,002,000 (the fill marker's L_day 2,000, not TS2's 5 ms); arr_pre 1,784,529,184,005,000 (L_pre 5,000); side -1; px 204; units 408; bad false; dup false; filled true; src 1; src_line 5; line 5. id 5: t 1,784,529,185,000,000; arr 1,784,529,185,002,000; arr_pre 1,784,529,185,005,000; side 1; px 206; units 618; filled true; src 1; src_line 6; line 6. Meta: L_day_us 2000, filled_rows 2, outages [[1784529184000000, 1784529185000000, 2, 5000]]. The old link at KF/_superseded/trades_v1/TS2/20260720.npz (to K's pack). Add part: one row 20260720, TS2, 06:33, 2, TS2USDT-trades-2026-07-20.zip@<its sha16>. The fill marker, its part and TST's pack: the same sha16 as before the add; exit code 0 |
| E30 | the path absent | PA, but TS2's K pack and K's marker _v2 appear after the build (KF holds no TS2 path) | TS2 FILLED as E29; the new pack at KF/trades_v1/TS2/20260720.npz; superseded -; KF/_superseded holds nothing |
| E31 | nothing to fill | PA, but TS2's Tardis file of D holds ids 1 to 6 (4: sell 2.04 x 2 at :04; 5: buy 2.06 x 3 at :05; received 5 ms later) | TS2 NONE_NEEDED, minutes_short 0; its link kept; the add part has no row |
| E32 | the roster decides | PA plus TS3 (TS3USDT: a Tardis file of D, ids 1 and 2 at 06:33:01 and :02, buy 3.0 x 1 and sell 3.0 x 1, received 5 ms later; its K pack in K's marker _v2, OK; no candles, no Binance file), not on the roster | the add marker names TS2 only (FILLED as E29); KF/trades_v1/TS3/20260720.npz stays the link to K's pack |
| E33 | no fill marker | PA without the build | the day refused: no add marker, no part; exit code 3 |
| E34 | L_day not rule 5's | PA built with --l-us 93407 (the fill marker says 93407, given) | the day refused (2,000 recomputed, 93,407 in the fill marker): no add marker, no part; TS2's link kept; exit code 3 |
| E35 | the add twice | E29, then the add again | the second add: nothing to add; no add2 marker or part; every KF path as after the first (links to the same targets, files with the same sha16); exit code 0 |
| E36 | not the link | PA, but after the build KF/trades_v1/TS2/20260720.npz is a real file (a byte copy of K's pack; the link moved aside) | TS2 ERROR (reason starts 'RuntimeError: add:'); that file unchanged; the add marker row ERROR; the add part has no row; KF/_superseded holds nothing; exit code 3 |
| E37 | a second add | E29, then TS4 (TS4USDT, on the roster; its Tardis file of D as E31's TS2 file, complete; its candles; no Binance file), its K pack and K's marker _v3 made after the first add (no KF path), and the add again | add marker trades_v1_20260720_fill_add2: one row, TS4 NONE_NEEDED; KF/trades_v1/TS4/20260720.npz the link to K's pack (made); the add1 marker and part unchanged (the same sha16) |
| E38 | the register | E29, then register --days 20260720 | 2 rows, sorted by day, coin, minute: 20260720 TS2 06:33 2 TS2USDT-trades-2026-07-20.zip@<its sha16> (the add part); 20260720 TST 06:33 2 TSTUSDT-trades-2026-07-20.zip@<its sha16> (the fill part) |

## 5. (d) The test plan of each proposal (1v), T1 to T5

**P1 V4, code/build_trades_packs_v4.py (board 2d). Test roots under W only; never KF, K or volat_l0b until the tests pass.**
- **T1:** 39 cases: V3's 29 (section 4, through v4's build: no rule of the fill changed) and E29 to E38, planted under W/plants_TRADESFILL_r3 and run by v4's commands (build, add, register); every answer exact (arrays, meta, links, marker states, register rows, exit codes, files untouched by sha16).
- **T2:** W/oracle_TRADESFILL_v3.py (v2 with rule 16 and the cases E29 to E38, written from this card only) gives every answer of section 4.
- **Breaks:** V3's 9 on v4, and (10) the roster not read (every K coin in no marker added): E32 must fail; (11) the added coin's L_day by rule 5 over its own rows, not the fill marker's: E29 must fail; (12) the markers of D not read (a coin a marker names added again): E35 must fail; (13) the register without the add parts: E38 must fail.
- **T3, the real coin-days:** a test KF, W/t2d_r1/KFA (KF's fill markers and parts of 17 to 23 Aug copied, every trades_v1 path of those days linked as KF holds it), VOLAT_FOR = BLD's root. (i) The add of the 7 days: the coins added = APT and HBAR on each day, each FILLED, at the fill marker's L_day (recomputed equal); filled trades per coin-minute = BLD's census count_short at its 97 coin-minutes, 4,017 trades (section 7c; no 23:59 minute, so no next-day-file minute). (ii) The filled ids = Binance's ids that no row of D's Tardis file holds and no row of D+1's file stamped in D holds, recomputed apart from the raw files, id by id; each filled row's t and side as its Binance line. (iii) After the add, every minute of the 14 coin-days equals Binance's candle, counted apart from P1 (the pack's rows plus D+1's raw rows stamped in D). (iv) Only the 14 paths changed; the fill markers, their parts and every other trades_v1 path of the 7 days as before.
- **T4:** the 14 new packs: K's base meta kept, the fill keys complete (fill_next_day [its name, its bytes]), filled rows src 1 with unique Binance lines, rows as the meta says, sha16 as the add marker says, fresh by prod_reader_trades_v1's own pack_fresh; each old link in _superseded, to K's pack.
- **T5:** the add twice, into W/t2d_r1/KFA and W/t2d_r1/KFA2: the same add marker rows (but pack paths and seconds), the same parts, array hashes and meta.
- **The build (the work order: after the tests and BLD's download):** the add of 17 to 23 Aug into KF with VOLAT_FOR = BLD's root; the 14 packs equal to the tested ones (T5's check, KF against KFA); only the 14 KF paths changed; then registers/TRADES_FILLED_MINUTES_V4.tsv over the 91 days 21 Jun to 19 Sep: V4 minus V3 (df25d9478a371563) = exactly the 7 add parts' rows (97 coin-minutes, 4,017 trades), nothing else.
**P1 V3, code/build_trades_packs_v3.py (step 2C, board p3). Test roots under W only; never KF, K or volat_l0b.**
- **T1:** the 29 cases of section 4 (V2's 23 and E23 to E28) planted under W/plants_TRADESFILL_r2 and built by P1 v3; every answer exact (arrays, meta, links, marker states, register rows, STOP reasons).
- **T2:** W/oracle_TRADESFILL_v2.py (v1 with rule 2 V3 and the new cases, written from this card only) gives every answer of section 4.
- **Breaks:** V2's 6, and (7) the stop on every missing next-day file (V2's rule 2): E23, E25, E27 must fail; (8) no stop on a missing next-day file: E6b, E24, E26 must fail; (9) 23:58 checked too (one minute early): E25 must fail.
- **T3, the real coin-days:** (i) the refill of the 9 coin-days in a test KF (W/t2c_r1/KFR: the 3 days' fill markers copied, every pack of the 3 days a link to KF's): 9 FILLED; filled trades per coin-minute = the census's count_short at the 15 minutes (section 7b), 1,120 in all; L_day = the fill markers' (51,196, 36,241 and 68,212 us). (ii) The filled ids = Binance's ids that no row of D's Tardis file holds, recomputed apart from the raw files, id by id. (iii) W/lat_TRF_v5.py on KFR: on 5, 12 and 19 Jul only 12 Jul TIA 23:59 (the next-day-file minute), nothing on the 9 coin-days. (iv) P1 v3's build of 5, 12 and 19 Jul in full into W/t2c_r1/KFB: every coin-day v2 filled gives v2's pack in KF at every array and row (meta equal but fill_builder and its sha16) and v2's register rows; the 9 coin-days are the only change (STOP to FILLED).
- **T4:** the 9 new packs: v1's meta kept, fill keys complete (fill_next_day [name, null]), src 1 rows with their Binance lines, prod_reader_trades_v1 pack_fresh true; the refill moved only the 9 links and wrote only its own new files.
- **T5:** the refill twice, into two test roots: the same arrays, meta, states and register parts.
- **The register V2:** written after the refill into KF (the JUDGE's go): 8,530 coin-minutes, 4,108,086 trades expected; T3 (iii) of V2 again on the 31 days: equal to the census less the 12 next-day-file minutes, nothing left over.

**P1, code/build_trades_packs_v2.py**
- **T1:** the 23 cases of section 4 planted as real files under ${DATA_DRIVE}/judge_scratch/plants_TRADESFILL_r1 (a Tardis store folder, an extcheck folder with zip, CHECKSUM and klines, K-style v1 packs built by v1's own build_pack), built by P1 with the plant's roots; every answer exact: arrays, meta, links, marker states, register rows, STOP reasons.
- **T2:** an independent reading, W/oracle_TRADESFILL_v1.py, written from this card only, gives every answer of section 4 (the JUDGE 20:1xZ: the T2 of a builder card is its oracle on every case of section 4; edges_check_v14 is not used for this card).
- **Breaks** (each must fail its cases): L_day at the 50th percentile (E4, E11); D+1's file not read (E6a, E22); line left as the source line (E15, E16); the taker side flipped (E4); the after-check skipped (E5, E14); the scale not grown (E10).
- **T3, the real days:** (i) 20 Jul: P1's 50 trades_v1 packs equal step 1's filled packs (W/fill_r1/links_fill/trades_v1; FILL_PACKS_V1.tsv af55c54389eb3faf) at every row in t, arr, side, px, units, bad, dup and line, 19,625 filled (L_day 93,407 = step 1's L); under O-A B, reader_v6 and v7 equal step 1's too. (ii) The filled ids of 20 and 21 Jul equal EXT's lists id by id (MISSING_TRADES 1ac59ed295d0d70a: 19,625; e338172f2b964e3f: 19,063). (iii) The 16 days (and the look-back days 21 Jun to 5 Jul against their census, W/census_r2, O-B YES): the register equals the census, W/census_r1/KLINE_CMP_V2.tsv (85de0606978c2f31) count_short per coin-minute less the 3 next-day-file minutes: 4,562 rows, 3,014,758 trades; each day's L_day equals W/census_r1/LAT_DAY_V2.tsv (23187bdea76c9e8f) p99 to the microsecond; a recompute apart (W/lat_TRF_v5.py = lat_TRF_v4.py with the pack root as an argument, nothing else changed; named by the JUDGE for 1v) finds on the filled packs only the 3 split minutes (it does not read the next day's file), nothing else. (iv) The unchanged producers on KF, 20 Jul: step 1's 14 producers give step 1's filled rows (W/fill_r1/out_fill; DIFF_<P>_fill_vs_ctl_V1.tsv).
- **T4:** every new pack: base meta unchanged, fill keys complete, every filled row with src 1 and its Binance line; v1's pack_fresh (and v6's, v7's under O-A B) true on each; after the producer runs each new pack keeps its sha16 (no reader rebuilt one: step 1's fill_check); every link points into K; each STOP only in its case.
- **T5:** P1 on one day twice, into two roots: the same array hashes, the same marker states and the same register part.
- **Cost (from step 1 and the census):** step 1's 50 filled packs of 20 Jul took 21 s with 6 workers (job 6752); the census read 16 days of packs in 42 s (job 6838). So P1 over the 16 days: about 5 to 10 minutes on the runner and 3 GB of memory (an estimate, not measured).

**P2, the register:** T3 (iii); every row's source file exists with that sha16; one row per coin-minute; sorted.

**P3, STREAM_HEALTH edition 2:** T1 SH1 to SH8 as the E cases of its card; T2 its oracle edition; T3 the 16 days: S06 and S08 at every minute end equal the census's coins and trades short of the minute closed at e - 60 s (the next-day rows counted, so the 3 split minutes are not short); S01 to S05 equal edition 1's built rows (both on K); T4 stamps; T5 the same hash twice.

## 6. (e) Who reads which family, so who receives the fill

From registers/L0B_READER_MAP_V2.tsv (772838d595f234d1), days read in brackets (0 = D).

| Family | Producers that read it | What they get |
|---|---|---|
| trades_v1 (filled) | A5 (-1, 0), A6 (-15 to 0), B1, B2, B3 (-1, 0), C8, C9, C10, C11 (-2 to 0), C13 (-1, 0), COIN_C1, COIN_C2, COIN_C3 (-2 to 0), COIN_C1B (-16 to 0), COIN_C10 (-2 to 0, PENDING FID) | Binance's trades of the short minutes (step 1 on 20 Jul: 9 of 14 change, B3 7,106, B1 4,613, B2 2,329, C11 1,937 values) |
| trades_v1 (the recording) | STREAM_HEALTH (-1, 0): it reads each row's arrival for its silence rules | nothing: it runs on K (O3 A) |
| reader_v6 | A1, A5, B1, B2, B3 (-2 to 0), A2, A4, A7, COIN_C2 (-3 to 0); SHAPE_BURST, PCTL24H, SLOPE, TENURE, TURN (PENDING FID) | O-A A: nothing; B: alive and thin with the filled trades |
| reader_v7 | A6 (-15 to 0), C8 to C11 (-3 to 0), C13 (-2, 0), COIN_C1, C2, C3, C10 (-3 to 0), COIN_C1B (-16 to 0), STREAM_HEALTH (-1, 0) | the same as reader_v6 |
| through their inputs | HEALTH (each basic producer at D), FIFTHS (the 33 basic, -14 to -1, PENDING FIF), COIN_C1, C1B, C2, C3, C10 (C13 inside; C1B also A6), TRUTH_COPIES (the COIN_C pickles, PENDING FID) | the change of their inputs |

**What tonight's 20 and 21 Jul need filled:** their D-1 and D-2 reads (18 to 21 Jul), A6's 15 days back and COIN_C1B's 16 (4 Jul to 21 Jul). The census covers 6 to 21 Jul; 4 and 5 Jul and the days back to 20 Jun: O-B YES (the JUDGE 20:1xZ), their census in W/census_r2 (step 2B). The days that matter most: 19 to 21 Jul (D-1 reads), 18 Jul (D-2), 14 Jul (A6's chain: 653 coin-minutes with no recorded trade).

**Who reads the 9 coin-days (V3, the list for the rebuild).** A producer of a built day D' reads the trades_v1 packs of D' and its days back (registers/L0B_READER_MAP_V2.tsv 772838d595f234d1: A5, B1, B2, B3, C13 1 back; C8 to C11, COIN_C1, C2, C3 2; A6 15; COIN_C1B 16) for the OK coins of D' (K/DONE/trades_v1_<D'>). The 9 coins' OK days, 6 to 21 Jul: DASH, ETC 19 to 21 Jul; VIRTUAL 12 to 21 Jul; UB, PYTH, JUP 6 to 12 Jul; BONK, XPL 6 to 19 Jul; ALGO none. 5 Jul is not a built day. The producers each built day holds: volat_l0b/<D> (12 to 19 Jul 38, 20 and 21 Jul 58).

| Built day | Rebuild | Why |
|---|---|---|
| 12 Jul | A5, A6, B1, B2, B3, C8, C9, C10, C11, C13, COIN_C1, COIN_C1B, COIN_C2, COIN_C3 (14) | UB, PYTH, JUP of 12 Jul (D); A6 and COIN_C1B also VIRTUAL of 5 Jul |
| 13 to 18 Jul | A6, COIN_C1B (2 a day, 12) | VIRTUAL of 5 Jul |
| 19 Jul | the same 14 as 12 Jul | BONK, XPL of 19 Jul (D); A6 and COIN_C1B also DASH, ETC, VIRTUAL of 5 Jul |
| 20 Jul | A6, COIN_C1B; then HEALTH (A6 at D), FIFTHS (the basic producers of 6 to 19 Jul), TRUTH_COPIES (COIN_C1B, PENDING FID in the map) | DASH, ETC, VIRTUAL of 5 Jul; FIFTHS also 12 and 19 Jul |
| 21 Jul | COIN_C1B; then FIFTHS (7 to 20 Jul), TRUTH_COPIES | DASH, ETC, VIRTUAL of 5 Jul (A6 of 21 Jul starts at 6 Jul); FIFTHS also 12 and 19 Jul |
| none | | ALGO (on no roster after 5 Jul); UB, PYTH, JUP after 12 Jul and BONK, XPL after 19 Jul (off the roster) |

48 producer-days in all; STREAM_HEALTH keeps K (O3 A); HEALTH and FIFTHS are not built on 12 to 19 Jul.

## 7. The census of the 16 days (step 2A, measured)

**How:** W/lat_TRF_v4.py (88f8b2efa377d7c4) = lat_TRF_v3.py (def32d5c33de9dbf) with the days and the klines paths as arguments, nothing else (its T5, job 6837: run on 20 Jul, all 6 tables' 20 Jul rows equal step 1's; KLINE_CMP 145 rows). Job 6838 (42 s): every coin-minute of every OK coin of 6 to 21 Jul against Binance's 1-minute candle (count, volume, taker-buy volume, high, low). The candles: job 6836, extcheck_fetch_v1.py (933e321976e63a25), 1,316 new files, 0 failed (19 Jul's 4 coins EXT lacked: BONK, ICP, OP, XPL); every file of the 16 days holds 1,440 candles.

| Day | Outage minutes | Coin-days short / OK | Short coin-minutes | Trades short | Coin-minutes with no recorded trade | L_day (p99) ms | Median ms |
|---|---|---|---|---|---|---|---|
| 6 Jul | 1 | 50 / 50 | 50 | 35,802 | 0 | 83.837 | 3.146 |
| 7 Jul | 6 (one is the split) | 50 / 50 | 220 | 54,108 | 0 | 62.965 | 3.025 |
| 8 Jul | 4 | 50 / 50 | 122 | 2,058 | 0 | 103.802 | 3.056 |
| 9 Jul | 12 | 50 / 50 | 402 | 37,785 | 0 | 73.925 | 3.112 |
| 10 Jul | 9 | 50 / 50 | 264 | 50,009 | 0 | 100.129 | 3.263 |
| 11 Jul | 2 | 50 / 50 | 98 | 25,023 | 0 | 97.099 | 3.161 |
| 12 Jul | 2 (one is the split) | 52 / 54 | 53 | 5,885 | 0 | 36.241 | 3.055 |
| 13 Jul | 6 | 50 / 50 | 270 | 92,999 | 0 | 96.638 | 3.195 |
| 14 Jul | 39 (one is the split) | 50 / 50 | 1,894 | 2,502,341 | 653 | 133.171 | 3.081 |
| 15 Jul | 4 | 50 / 50 | 110 | 27,213 | 0 | 75.652 | 2.994 |
| 16 Jul | 6 | 50 / 50 | 192 | 28,168 | 0 | 90.366 | 3.127 |
| 17 Jul | 7 | 50 / 50 | 261 | 49,838 | 0 | 63.758 | 3.168 |
| 18 Jul | 1 | 50 / 50 | 50 | 24,877 | 0 | 26.927 | 2.876 |
| 19 Jul | 4 | 54 / 54 | 212 | 39,968 | 0 | 68.212 | 2.845 |
| 20 Jul | 4 | 50 / 50 | 145 | 19,625 | 0 | 93.407 | 3.170 |
| 21 Jul | 7 | 50 / 50 | 222 | 19,063 | 0 | 48.137 | 2.849 |
| **All** | **114** | **806 / 808** | **4,565** | **3,014,762** | **653** | | |

- **Every differing coin-minute is short** (Binance's count above the recording's); none differs another way; 0 bad and 0 dup rows in the 459,571,382 recorded trades.
- **The split, not a loss:** the 23:59 minutes of 7 Jul (ZEC, 1 trade), 12 Jul (TIA, 2) and 14 Jul (ETH, 1): each trade is in the next day's Tardis file, stamped 2 to 3 ms before midnight, received 0.5 to 6.5 ms after it (checked in the packs). Without them: 4,562 coin-minutes, 3,014,758 trades: the register's expected size.
- **14 Jul 12:30 to 13:00:** 31 minutes, every coin, 1,545 coin-minutes, 2,403,708 trades short; 653 coin-minutes with no recorded trade at all (a dead feed for that coin and minute), the rest partial.
- **20 and 21 Jul equal EXT's finding** (145 and 222 coin-minutes, 19,625 and 19,063 trades; KLINE_SUM_V2.tsv). 19 Jul with its 54 coins: 212 coin-minutes, 39,968 trades (step 1 saw 50 coins, 38,871).
- **The trade files** of the 706 short coin-days of 6 to 19 Jul: jobs 6839 and 6840 (section 9); 20 and 21 Jul: EXT's 100 files.

### 7b. The 9 coin-days V2 left (V3, measured 6 Oct 10:3xZ)

Short minutes: W/census_r2/KLINE_CMP_V2.tsv 9de8fa744df546a4 (5 Jul) and W/census_r1/KLINE_CMP_V2.tsv 85de0606978c2f31 (12, 19 Jul); none at 23:59. Slowest recorded trade of the coin-day: max_ms of W/census_r2/LAT_COIN_V2.tsv e1319055f179b4de and W/census_r1/LAT_COIN_V2.tsv 844773cd9c777661. Binance's zip: X/<D>/trades/, sha256 equal to its CHECKSUM (9 of 9); its candles X/<D>/klines/ (9 of 9). D's Tardis file in the store (/Volumes/Expansion/volat_archive/pulled_20260910_eramap/tardis/binance-futures): 9 of 9; D+1's: 0 of 9.

| Day | Coin | Minute: Binance, recorded, short | Trades short | Slowest, ms | Zip sha16 |
|---|---|---|---|---|---|
| 5 Jul | DASH | 22:20: 289, 222, 67 | 67 | 1,405.138 | a72a69237645803d |
| 5 Jul | ETC | 22:20: 490, 373, 117 | 117 | 388.665 | b3afd9a68e8c0aa3 |
| 5 Jul | VIRTUAL | 22:20: 564, 403, 161 | 161 | 278.880 | 8b646b8e93ba5b5c |
| 5 Jul | ALGO | 22:20: 170, 161, 9 | 9 | 276.954 | 1ae95ebd4a717713 |
| 12 Jul | UB | 00:31: 920, 854, 66 | 66 | 561.735 | 3be590346234ea81 |
| 12 Jul | PYTH | 00:31: 357, 351, 6 | 6 | 333.156 | 2c42559c7e05606e |
| 12 Jul | JUP | 00:31: 418, 413, 5 | 5 | 133.876 | 23f8136dfab0ba55 |
| 19 Jul | BONK | 17:01: 1,371, 1,307, 64; 17:02: 779, 774, 5; 18:08: 1,375, 1,317, 58; 19:08: 71, 67, 4 | 131 | 341.104 | cb54c08569989498 |
| 19 Jul | XPL | 17:01: 4,791, 4,768, 23; 17:02: 2,730, 2,267, 463; 18:08: 1,287, 1,224, 63; 19:08: 175, 166, 9 | 558 | 328.437 | 61987dc6a3786c8f |
| **All** | **9** | **15 coin-minutes** | **1,120** | | |

### 7c. The 14 coin-days of the add (V4; BLD's census, 6 Oct 17:2xZ)

BLD's census with W/lat_TRF_v4.py (88f8b2efa377d7c4), job 8474: ${DATA_DRIVE}/judge_scratch/work_BLD/census_p1/<D>/KLINE_CMP_V2.tsv (sha16 below). The inputs: BLD's job 8466 (56 Binance files: klines of D-1 and D, the trade zip and its CHECKSUM; X/<D>/FETCH_<D>_klines-trades_checksum-trades_20261006T171506Z.tsv); the Tardis trades files of D and D+1 of both coins on the store (16 of 16). K: APT and HBAR in K/DONE/trades_v1_<D>_v2 (OK), in no fill marker; KF/trades_v1/APT and HBAR/<D>.npz: links to K's packs (14 of 14). No short minute at 23:59.

| Day | APT: minutes, trades short | HBAR: minutes, trades short | The fill marker's L_day_us (44 coins, P1 v2) | Census sha16 |
|---|---|---|---|---|
| 17 Aug | 4, 50 | 4, 118 | 82,092 | ff6e362e51eb300b |
| 18 Aug | 3, 20 | 3, 6 | 36,551 | 0a48a7801bb456be |
| 19 Aug | 6, 218 | 6, 183 | 154,010 | af5db3f9ab5ddbb9 |
| 20 Aug | 9, 273 | 9, 66 | 71,530 | 5062a3c55200bea5 |
| 21 Aug | 10, 171 | 9, 172 | 61,098 | d760c8a648673cf6 |
| 22 Aug | 6, 664 | 6, 660 | 1,162,067 | e8c8b7318fe5bea0 |
| 23 Aug | 11, 692 | 11, 724 | 183,297 | f5d4de2584837427 |
| **All** | **49, 2,088** | **48, 1,929** | | |

## 8. The choices (V2's closed by the JUDGE's rulings of 20:1xZ, the rulings' Correction; V3 adds O-E)

- **O-A (the owner): fill the liquidation packs reader_v6 and reader_v7 too? RULED A (the JUDGE 20:1xZ; the owner may overrule).** A, no, they keep the recording (O3 A); B, yes (the amended text names them). **I recommend A.** Their trades part decides whether a coin's feed was alive and thin. The liquidation stream has no Binance file to fill from. Filled, A1 reads a dead feed as alive and gives 0 liquidation dollars where its card says TRADES_HOLE (CARD_A1_V3 E4, E48): on 14 Jul up to 653 coin-minutes. On 20 Jul A and B give the same values (step 1: A1, A2, A4, A7 unchanged). A keeps visible, as the owner said; the trade values still get Binance's trades. The owner asked at the 20:15Z relaunch; TRF's answer (hb/TRF.txt 20:23Z): no. Binance publishes no liquidation file to fill from, and its stream sends at most one liquidation per coin per second, so the recording itself is a floor (registers/SOURCE_SPEC_liquidations_V3.md acbfba9e86aa45e6, F2); an outage minute stays unknown (A1: TRADES_HOLE), never 0.
- **O-B (the JUDGE): 4 and 5 Jul. RULED YES (20:1xZ): the look-back days 20 Jun to 5 Jul are filled too, 4 and 5 Jul first (K has no trades_v1 for 20 Jun: nothing to fill).** A6 (15 days back) and COIN_C1B (16) of 20 and 21 Jul read them; the census does not cover them. Recommend: check and fill them tonight (2 klines runs and 2 trade-file runs, about 10 minutes, estimate); 21 Jun to 3 Jul with 4f.
- **O-C (the JUDGE): where the filled packs live. RULED YES (20:1xZ): KF.** Recommend KF, a separate root with links: nothing in K changes, C14's running r2 builds stay untouched, STREAM_HEALTH keeps the recording with no code change. The other way: replace K's packs in place (originals to _superseded).
- **O-D (the JUDGE): STREAM_HEALTH's minute at e. RULED A (20:1xZ), lane SHP (board 1z).** Recommend A, the minute closed at e - 60 s (section 3).
- **O-E (V3, the JUDGE now; no owner's number changes): the 9 coin-days whose next-day Tardis file is missing.** A, rule 2 V3: fill them, stop only when 23:59 differs. B, keep V2's rule and get the 9 next-day Tardis files (6 Jul DASH, ETC, VIRTUAL, ALGO; 13 Jul UB, PYTH, JUP; 20 Jul BONK, XPL) into the store first: a Tardis pull, not a Binance file, and no tool of TRF's. **I recommend A.** It gives the fill B would give unless a trade took over 60 s to arrive (the slowest of those 3 days took 3.143 s), needs no download, and keeps the stop where the next-day file could matter (23:59). Only DASH, ETC and VIRTUAL of 5 Jul, UB, PYTH, JUP of 12 Jul and BONK, XPL of 19 Jul are read by built days (section 6).

- **O-F (V4, the JUDGE; no owner's number changes): the L_day of an added coin.** A, the fill marker's L_day (rule 5 over the coins the fill measured, K/DONE/trades_v1_<D>): one L_day per day; the 44 packs already filled keep theirs; nothing else is rebuilt. B, rule 5 again over every coin of the day with the added ones (17 Aug: 81,452 us over 46 coins in BLD's census, work_BLD/census_p1/20260817/LAT_DAY_V2.tsv, against 82,092 us over the 44): every filled pack of the day refilled and every day that reads them rebuilt, for a shift under 1 ms. **I recommend A:** one clock rule per day, the same for every filled row of the day, and the first marker and its packs untouched, as the work order says.

## 9. Files (sha16)

Written by step 2A (new files only; nothing in K, the l0b, the shared code or the other registers changed):

| File | sha16 |
|---|---|
| W/lat_TRF_v4.py (the census tool: v3 with the days and the klines paths as arguments) | 88f8b2efa377d7c4 |
| W/census_r1/KLINE_CMP_V2.tsv (each short coin-minute of 6 to 21 Jul, 4,565 rows) | 85de0606978c2f31 |
| W/census_r1/KLINE_SUM_V2.tsv (per coin-day, 808 rows) | 1415615feb8c012e |
| W/census_r1/LAT_DAY_V2.tsv (per day: the receive delay, L_day = its p99) | 23187bdea76c9e8f |
| W/census_r1/LAT_COIN_V2.tsv (per coin-day) | 844773cd9c777661 |
| W/census_r1/GAPS_V2.tsv, FILL_KNOWN_V2.tsv (equal to step 1's V1: they read EXT's lists of 20 and 21 Jul only) | 4bf46c147ecde1dc, 54cdcc2a359f586c |
| W/census_r1/T5_20260720/ (lat_TRF_v4's T5 run; its KLINE_CMP_V2.tsv) | 6be66da28cf685f2 |
| the jobs W/6836_judge_TRF_klines, 6837_judge_TRF_v4t5, 6838_judge_TRF_census, 6839_judge_TRF_tradesA, 6840_judge_TRF_tradesB (.job.sh.tmp; their logs W/JOB<id>.log) | 91c2d159c673f9ee, 10aa44955fdeccc6, ffc00c9e9edae3a4, 01c6a8f943a1ead1, 8776291a3b3ab510 |
| X/<D>/klines/: 1,316 files of 6 to 19 Jul (job 6836); 14 records X/<D>/FETCH_<D>_klines_<utc>.tsv | per file in the records |
| X/<D>/trades/: 706 zips and 706 CHECKSUMs of 6 to 19 Jul, 3,474 MB (jobs 6839, 6840); 14 records X/<D>/FETCH_<D>_trades_<utc>.tsv; each zip's fetched sha256 equals Binance's CHECKSUM (706 of 706) | per file in the records |
| this card, registers/CARD_TRADES_FILL_V1.md | in the FOR JUDGE line of hb/TRF.txt |
| W/REPORT_TRF_STEP2A_V1.md (the short report) | in hb/TRF.txt |

Read (inputs): the rulings 46d21eac62bc438c (amended at 19:4xZ; b2e17027bbb2c548 before); TRADES_FILL_STEP1_V2.md 5da89a3e7bff734c; W/lat_TRF_v3.py def32d5c33de9dbf; W/fill_TRF_v1.py 86946f185be6b7b4; W/fill_r1/FILL_PACKS_V1.tsv af55c54389eb3faf; W/lat_r1/KLINE_CMP_V1.tsv baf62c3667332636; registers/L0B_READER_MAP_V2.tsv 772838d595f234d1; code/prod_reader_trades_v1.py 926b7ff5dfa16411; code/prod_reader_liquidations_v6.py 8566228f82a32839; code/prod_reader_liquidations_v7.py 7b8d28b2543fe3cf; code/build_trades_packs_v1.py fefcba92ad6e38bb; registers/SOURCE_SPEC_trades_V1.md ea51a6a3d7bc697a (Q-N2: the buyer as maker = a sell); code/extcheck_fetch_v1.py 933e321976e63a25; EXT's MISSING_TRADES 1ac59ed295d0d70a (20 Jul), e338172f2b964e3f (21 Jul); registers/CARD_A1_V3.md b7fa6f76d14b9e11; registers/CARD_STREAM_HEALTH_V1.md ea72183a495018d4; code/prod_C13_v2.py 391178e37f7f9c76; code/prod_A6_v1.py 16bd067192e6707a; code/prod_STREAM_HEALTH_v1.py 5cb06f2907a8bf59; the pack markers K/DONE/trades_v1_<D>, liquidations_v6_<D>, liquidations_v7_<D>.

Written by step 2C (V3): this card, code/build_trades_packs_v3.py, W/oracle_TRADESFILL_v2.py, the test roots W/plants_TRADESFILL_r2 and W/t2c_r1, and after the JUDGE's go the refill in KF and registers/TRADES_FILLED_MINUTES_V2.tsv: each with its sha16 in the FOR JUDGE lines of hb/TRF.txt (a card cannot hold its own sha16).

Written by V4: this card, code/build_trades_packs_v4.py, W/oracle_TRADESFILL_v3.py, the test roots W/plants_TRADESFILL_r3 and W/t2d_r1, then the add into KF and registers/TRADES_FILLED_MINUTES_V4.tsv: each with its sha16 in the FOR JUDGE lines of hb/TRF.txt.
