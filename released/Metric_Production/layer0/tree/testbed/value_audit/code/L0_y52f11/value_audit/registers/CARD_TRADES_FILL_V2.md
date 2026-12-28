# CARD_TRADES_FILL_V2: the fill of the missing trades (step 2B card: V1 with the rulings written in)

TRF for the JUDGE, 5 Oct 2026, 19:12 to 20:1x UTC. PAPER F258. Board item 1u (goal 1). **Status (V2, 20:4x UTC, board 1v): APPROVED by the JUDGE (20:1xZ) with the rulings' sections Amended, Timing and Correction: rules 1 to 11 and 13 to 15, rule 12 A, the cases of section 4, the test plan of section 5. V2 = V1 with those rulings written in; nothing else changed.** It unblocks 1v (the pack builder's fill edition, tested T1 to T5) and then 1w (20 and 21 Jul rebuilt on the filled packs; the short days of 6 to 19 Jul in their r3). Tonight's chain (the owner 19:4xZ).

- Rulings: judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_TRADES_V1.md (ec55109df5a3734e, with its sections Amended, Timing and Correction; 46d21eac62bc438c before the Correction): fill from Binance's daily trade files; **the fill lives in the trade packs only, each filled row marked in the pack; the producers' code does not change, they are rebuilt on the filled packs; ONE register of the filled coin-minutes (registers/TRADES_FILLED_MINUTES_V1.tsv); no FILLED flag on each value**; known_at = t + the day's 99th percentile delay (O2 A); O3 A the feed-alive rules read the recording only; O4 A candles first, a trade file only for a coin-day with a short minute; O5 A a STREAM_HEALTH alarm for partial outages. The JUDGE's line 'FOR TRF:' of 19:40:01Z: the proposals are the pack builders' and readers' next editions only, plus that register. The Correction (the JUDGE, 20:1xZ): the fill lives in the trades_v1 packs only; reader_v6 and reader_v7 keep the recording (rule 12 A); O-B YES (the look-back days 20 Jun to 5 Jul filled too, 4 and 5 Jul first); O-C YES (KF); O-D A (section 3, lane SHP). The owner may overrule (section 8).
- Measured: step 1, judge1_20260906/work/_judge_scratch/TRADES_FILL_STEP1_V2.md (5da89a3e7bff734c); the step 2A census, W/census_r1 (section 7).
- Paths: W = ${DATA_DRIVE}/judge_scratch/work_TRF; X = ${DATA_DRIVE}/judge_scratch/extcheck; K = ${DATA_DRIVE}/judge_scratch/packs_l0b (the recording's packs); KF = ${DATA_DRIVE}/judge_scratch/packs_l0b_fill (the filled packs, O-C YES); code/ and registers/ = .../testbed/value_audit/.

## 0. The proposal, short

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

## 2. (b) The rules of the fill (P1), each with its case

One requirement each; the ruling in brackets; the cases in section 4. A STOP writes no pack for that coin-day (its packs stay links to K), names the reason in the marker and goes to the JUDGE; the other coins go on.

1. **The census decides** [O4 A]. Each of the 1,440 minutes of D is compared with Binance's 1-minute candle, X/<D>/klines/<SYM>_<D>.json: trade count (field 8), volume (5), taker-buy volume (9), high (2) and low (3, both only when the minute has a recorded row), against the recorded rows stamped in the minute, bad and dup rows left out, the rows of D+1's Tardis file stamped in D counted (rule 2). This is lat_TRF_v3's and v4's rule (kcmp) plus the next day's rows (the census did not read them: its 3 split minutes, section 7). No minute differs: NONE_NEEDED (links, no trade file read). A minute differs: the fill, rules 2 to 9. No klines file: NOT_CHECKED (links). A klines file without the 1,440 candles of D: STOP FILL_KLINES_SHORT (the 16 days: 808 of 808 files hold 1,440). (E1, E2, E3, E21, E22)
2. **A filled trade** [O1 A]. A row of Binance's trade file of (coin, D) whose id no row of the coin's Tardis file of D holds (any row, bad and dup rows too) and no row of its Tardis file of D+1 stamped before D+1 00:00 holds. Tardis splits by arrival (measured: ZEC 7 Jul, TIA 12 Jul (2), ETH 14 Jul: stamped 2 to 3 ms before midnight, in the next day's file); such a trade is recorded, never filled. D+1's Tardis file missing when D needs the fill: STOP FILL_NEXT_DAY_MISSING (22 Jul's files exist for 21 Jul). A filled row keeps Binance's id, time (t = time in ms x 1,000), price, amount (qty) and taker side (is_buyer_maker true: the taker sold, side -1; false: bought, side +1). (E4, E5, E6a, E6b)
3. **Binance's own file** [O1 A]. X/<D>/trades/<SYM>-trades-<YYYY-MM-DD>.zip: its sha256 equals its .CHECKSUM file's; one csv inside with the header id,price,qty,quote_qty,time,is_buyer_maker; every row's time inside D. Otherwise STOP FILL_SOURCE_BAD; the file missing: STOP FILL_SOURCE_MISSING. (E7, E8, E9)
4. **Exact numbers** [dollars exact, rounded once, half up]. As v1: px = price x 10^pp, units = px x amount x 10^qp. A filled price or amount must be exact at the pack's pp and qp; when one needs more decimals, pp or qp grows to the smallest that holds every value of both files exactly and every row's px and units are written at the new scale (the producers read pp from the meta, as they do across days; no row's dollars change). (E10)
5. **known_at** [O2 A]. A filled row's arr = t + L_day. L_day = the 99th percentile (numpy, linear) of arr - t over every row of the day's v1 packs with bad false, t >= 0 and arr >= 0 (dup rows in), all OK coins of K/DONE/trades_v1_<D>, rounded half up to a whole microsecond: the census's measure (20 Jul 93,407 us; 21 Jul 48,137 us). The producers then count the row only when arr <= the value's moment, like any row. (E4, E11, E20)
6. **The variant beside, off** [O2 A]. An extra array arr_pre: an outage of a coin = its filled trades split where two follow more than 30 s apart (GAPS_V1's rule); L_pre = the 99th percentile of arr - t of the coin's recorded rows stamped in the 10 s before the outage's first filled trade, rounded half up; no such row: L_pre = L_day. A filled row's arr_pre = t + L_pre; a recorded row's arr_pre = arr. No producer reads it (their code does not change); it is there for the tests and for anyone who asks. (E12, E13)
7. **The after-check** [O1 A]. After the fill every minute of D equals Binance's candle, compared as rule 1. Otherwise STOP FILL_MISMATCH with the minutes. A recorded bad row keeps its id (rule 2), so its minute stays short and the coin-day stops; measured: 0 bad and 0 dup rows among the 459,571,382 rows of the 16 days. (E5, E14)
8. **The row order and line.** A filled row goes right after the last recorded row whose id is below its own (the running maximum of the recorded ids; fill_TRF_v1's rule); recorded rows keep their order. line = the row's place in the filled pack, 2 to N + 1 (v1's file-line order, extended): prod_C13_v2 orders trades of one stamp by line (M:r3_order_stamp_file_line) and prod_A6_v1 reads it too, so line must follow the id order. The row's own line goes to src_line. t stays non-decreasing (20 Jul: 50 of 50 filled packs); arr does not (29 of 50, FILL_PACKS_V1.tsv): step 1 ran the unchanged producers on such packs (every value as Binance's but the 36 named by our own window rules). (E15)
9. **The mark in the pack** [amended O1]. New arrays: filled (bool), src (0 the Tardis file, 1 Binance's file), src_line, arr_pre. The base pack's meta stays (module, module_sha16, manifest, has; rows, pp and qp updated), so prod_reader_trades_v1's pack_fresh takes the filled pack as fresh and no producer rebuilds it; the fill adds its own keys: fill_builder and its sha16, fill_source (zip name, bytes, sha16, the CHECKSUM's sha256), fill_klines (name, sha16), fill_next_day (D+1's Tardis file, bytes), L_day_us, filled_rows, the outages (first, last, trades, L_pre), the recorded pp and qp. No value carries a flag: a value's source stamp names the Tardis file only (the producers do not change); the register names Binance's file per coin-minute. (E16, E17)
10. **Clean rows.** A filled row is never bad and never dup; recorded rows keep v1's bad and dup. (E4)
11. **The recording alone** [O1 B beside, off; O3 A]. The rows with filled false are v1's rows (t, arr, side, px, units, bad, dup; src_line = v1's line). Anyone who wants the recording leaves out the register's minutes or the filled rows. (E18)
12. **The liquidation packs** [O-A A, the JUDGE 20:1xZ; O3 A]. A (ruled): reader_v6 and reader_v7 of a filled coin-day stay links to K. B (the amended text; not built, the owner may overrule): P1 writes them, the liquidation part copied and the trades part (tr_counts, tr_live_s, tr_live_e) recomputed from the filled rows by the readers' own rule, the rest of the pack and its meta unchanged. (E19)
13. **Where the packs go** [O-C YES, the JUDGE 20:1xZ]. KF = ${DATA_DRIVE}/judge_scratch/packs_l0b_fill: for trades_v1 a real folder per coin, each day a new file or a link to K; every other family (reader_v6 and reader_v7 included, rule 12 A) one link to K's folder; KF/DONE links K's markers and holds the fill markers. The days [O-B YES, the JUDGE 20:1xZ]: every day of K's trades_v1 from 20 Jun to 21 Jul, 4 and 5 Jul first (A6 reads 15 days back, COIN_C1B 16); K holds no trades_v1 marker or pack for 20 Jun, so 20 Jun has nothing to fill. 1w's producer runs set VOLAT_PACKS=KF; STREAM_HEALTH and every other run keep K (O3 A). Nothing in K changes, so the running r2 builds of 6 to 19 Jul (C14) are untouched.
14. **The register** [amended O1]. registers/TRADES_FILLED_MINUTES_V1.tsv, one row per (day, coin, minute) holding a filled trade: day (YYYYMMDD), coin (the marker's coin: BTC, PEPE), minute (HH:MM of Binance's trade time), filled_trades, source ('<zip name>@<its sha16>'); sorted by day, coin, minute; written once, from the day parts, when every day is built. filled_trades of a coin-minute equals the census's count_short there, except the next-day-file minutes (none filled). (E17)
15. **Same inputs, same pack.** The v1 pack, the Tardis files of D and D+1, the klines file, the trade file and L_day give the same arrays, meta and register rows (T5).

## 3. (c) The partial-outage alarm of STREAM_HEALTH (O5 A): P3 [lane SHP (board 1z), O-D A; not built by TRF]

**Why:** STREAM_HEALTH edition 1 (code/prod_STREAM_HEALTH_v1.py, registers/CARD_STREAM_HEALTH_V1.md) sees a stream only through silence (its alive rule starts at 60 s). These outages lose part of the trades for 1 to 15 s, or for 31 minutes with some trades still arriving (14 Jul): every minute end says ALIVE. **P3:** STREAM_HEALTH's next edition (prod_STREAM_HEALTH_v2.py, CARD_STREAM_HEALTH_V2.md; the JUDGE names its lane) adds 3 settings for the stream trades; S01 to S05 do not change (O3 A). It is not a fill edition: O5 A asks for a new alarm, the amended ruling's live gap check; it runs on K (the recording), never KF.

| Setting | Value at a minute end e | Scope |
|---|---|---|
| S06 | the number of roster coins whose recorded trades in the minute that closed at e - 60 s are fewer than Binance's candle count of that minute | the stream trades |
| S07 | their names, sorted, joined by ','; NONE when S06 is 0 | the same |
| S08 | the trades short in that minute: the sum over those coins of the candle's count less the recorded count | the same |

**Rules:**
1. The roster: S03's (the coins with a Tardis trades file of D).
2. The minute: the one that closed at e - 60 s, so its candle is final before e (Binance sends a closed candle at its close; the recording's slowest trade of the 16 days took 9.2 s). At the first minute end of D it is minute 23:59 of D-1 (the candle from X/<D>/klines/<SYM>_<D-1>.json, which the fetcher writes beside D's). [OPEN O-D, below]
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
| E6b | the next-day file missing | E6a without D+1's Tardis file | STOP FILL_NEXT_DAY_MISSING |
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

## 5. (d) The test plan of each proposal (1v), T1 to T5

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

## 8. The choices, closed (V2: the JUDGE's rulings of 20:1xZ, the rulings' Correction)

- **O-A (the owner): fill the liquidation packs reader_v6 and reader_v7 too? RULED A (the JUDGE 20:1xZ; the owner may overrule).** A, no, they keep the recording (O3 A); B, yes (the amended text names them). **I recommend A.** Their trades part decides whether a coin's feed was alive and thin. The liquidation stream has no Binance file to fill from. Filled, A1 reads a dead feed as alive and gives 0 liquidation dollars where its card says TRADES_HOLE (CARD_A1_V3 E4, E48): on 14 Jul up to 653 coin-minutes. On 20 Jul A and B give the same values (step 1: A1, A2, A4, A7 unchanged). A keeps visible, as the owner said; the trade values still get Binance's trades. The owner asked at the 20:15Z relaunch; TRF's answer (hb/TRF.txt 20:23Z): no. Binance publishes no liquidation file to fill from, and its stream sends at most one liquidation per coin per second, so the recording itself is a floor (registers/SOURCE_SPEC_liquidations_V3.md acbfba9e86aa45e6, F2); an outage minute stays unknown (A1: TRADES_HOLE), never 0.
- **O-B (the JUDGE): 4 and 5 Jul. RULED YES (20:1xZ): the look-back days 20 Jun to 5 Jul are filled too, 4 and 5 Jul first (K has no trades_v1 for 20 Jun: nothing to fill).** A6 (15 days back) and COIN_C1B (16) of 20 and 21 Jul read them; the census does not cover them. Recommend: check and fill them tonight (2 klines runs and 2 trade-file runs, about 10 minutes, estimate); 21 Jun to 3 Jul with 4f.
- **O-C (the JUDGE): where the filled packs live. RULED YES (20:1xZ): KF.** Recommend KF, a separate root with links: nothing in K changes, C14's running r2 builds stay untouched, STREAM_HEALTH keeps the recording with no code change. The other way: replace K's packs in place (originals to _superseded).
- **O-D (the JUDGE): STREAM_HEALTH's minute at e. RULED A (20:1xZ), lane SHP (board 1z).** Recommend A, the minute closed at e - 60 s (section 3).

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
