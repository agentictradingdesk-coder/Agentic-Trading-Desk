# STREAM_HEALTH: the card (edition 3, DRAFT)

**Edition 3 (DRAFT; A1E for the JUDGE, 7 Oct 2026, PAPER F258; FOR A1E 06:09:26Z and 06:41:09Z; nothing installed, nothing rebuilt).** Edition 3 = edition 2 (registers/CARD_STREAM_HEALTH_V2.md ee67062422a365e0: its rules 1 to 27, its 8 settings, its thresholds, S02 to S08 and the variant of the fires unchanged) with ONE rule change, rule 28: an event stream (liquidations, fires, gdelt) is never DOWN by its own silence; it is DOWN only when its source is DOWN. The evidence: 20 Jul 23:02, edition 2 called the liquidations DOWN (927.4 s without a liquidation on the 37 coins of the phase 1 roster, beyond down_s 924 s) while the feed was alive (rows 23:00:03 AERO and 23:02:32 PUMP with the normal 1.01 s lag; BTC 1,038 trades in that minute); it gave 150 STREAMS E2 and 115 HEALTH faults in registers/DAY_COMPLETE_20260720_V1_r14.tsv. Code: prod_STREAM_HEALTH_v4.py (draft); cases: registers/EDGES_STREAM_HEALTH_V4.tsv (draft); results: part 5. Edition 2's text follows word for word; the edition 3 parts are marked "Edition 3". Where edition 2's words make an event stream DOWN by its own silence (rule 6c for the liquidations and gdelt, rule 8c's last clause for the fires, the DOWN bullet of part 1, the edition 2 answers of E9, E11, E12, E28, E33 and E56), rule 28 replaces them.

**Edition 3, r2 (A1E, 7 Oct 2026 08:3xZ; FOR A1E 08:18:22Z (1)).** Rule 29 (the draft that A1 read STREAM_HEALTH for its rule 16) is dropped: not needed (HCK2 SH3 COUNT 07:21Z: with SH3, STREAMS PASS and no A1 fault row; A1's rule 16 stamps at 23:02 do not fail); A1 keeps its rule 16. The install set of this edition (nothing installed): work_A1E/sh3/final/install (code/: prod, oracle and prove v4; registers/: this card, EDGES V4, SETTINGS V3 unchanged, ARCH_STREAM_HEALTH_V2.md; drivers/drive_STREAM_HEALTH_day_v5.py; ROW_STREAM_HEALTH_V4.tsv). Every other line of r1 (registers copy 308d7b5bc69351f0) is kept word for word.

Producer STREAM_HEALTH: is each stream alive at each minute end and at any moment, (edition 2) did the recording miss part of the trades in the last closed minute. Edition 2 = edition 1 (registers/CARD_STREAM_HEALTH_V1.md ea72183a495018d4: its 5 settings over 10 streams, its rules 1 to 16, its 58 cases and its part 6 do not change, O3 A) plus S06, S07 and S08, the partial-outage alarm the owner ruled: O5 A "a STREAM_HEALTH setting for partial outages (the recorded trades short of the candle's count in a minute)" (judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_TRADES_V1.md ec55109df5a3734e), read at the minute that closed at e - 60 s (O-D A, the JUDGE's section Correction, 20:1xZ; B, the minute closing at e, rejected and not written: the JUDGE's FOR SHP 21:53:32Z, rule 25), defined by TRF's spec registers/CARD_TRADES_FILL_V1.md 7c01b74564d22482 section 3 (called TF3 below: its rules 1 to 6 and its cases SH1 to SH8). Package SHP of the JUDGE lane, 5 Oct 2026, PAPER F258, board 1z. : S06 to S08 are how the backtest and the engine know. Status and files with their sha16: part 5. Edition 1's text is kept word for word; the edition 2 parts are marked "Edition 2".

## 1. Purpose and meaning

**What it is.** For each stream the programme reads, at a moment e: is it alive (a row arrived within the last minute), quiet (no row, but not longer than the stream's normal longest silence) or down (silent longer than that); how many seconds since its last row anywhere; for a continuous coin stream, how many roster coins are silent beyond their own normal gap and which; and, for the market, how many streams are down. A row counts at e when it arrived (local_timestamp, the arrival at Tardis) at or before e: what a live system would know at e.

**Edition 2: the partial-outage alarm.** Edition 1 sees a stream only through silence (its alive rule starts at 60 s). The recording also loses part of the trades without falling silent: for 1 to 15 s inside a minute (20 Jul 06:33:22.748 to :24.291: 48 coins, 9,024 trades), or for 31 minutes with some trades still arriving (14 Jul 12:30 to 13:00); every minute end then says ALIVE. TRF's census of 6 to 21 Jul (work_TRF/census_r1/KLINE_CMP_V2.tsv 85de0606978c2f31) found such minutes on 806 of 808 coin-days (4,565 coin-minutes short, 3,014,762 trades). S06 to S08 compare, at each moment e, each roster coin's recorded trades in the minute that closed at e - 60 s with Binance's own 1-minute candle of that minute: S06 how many coins are short, S07 which, S08 by how many trades. They read the recording only (O3 A): the filled packs (packs_l0b_fill) are never read here.

**What it is used for.** Two uses, the same rule. (1) Backtest: every producer that reads a stream marks a value stale at a minute when STREAM_HEALTH says its stream is DOWN there (the agreed rule 1; the producers' own editions apply it, read from this producer's rows), so a dead feed never reads as a calm market. It closes the two holes of the event streams: the liquidations (a dead feed with live trades gives A1 a 0 with stale 0) and the engine's fire list (no fire looks like an engine down: 16 Sep, ruling 11). (2) Live trading: the same rule at every second through at(e), the strip on the chart (the UI rider), and the decision to trade made without a DOWN stream (STREAM_HEALTH_LIVE_SPEC_V1.md).

**How to read it.**
- ALIVE: a row arrived in the last alive_s seconds (60 s; GDELT 900 s, one batch).
- QUIET: no row in that span, and the silence is not longer than the stream's DOWN threshold. Normal for the event streams (liquidations, fires): minutes with no liquidation and no fire happen every day.
- DOWN: silent longer than the threshold: longer than any normal silence of the measured days. A value read from that stream at that minute is not to be trusted as "nothing happened".
- Empty: the recording holds no file of the stream for D (NO_FILE), or no roster (NO_ROSTER); not the same as DOWN. Never read empty as ALIVE.
- S02 rises second by second while the stream is silent and drops to near 0 when a row arrives. For GDELT it rises to about 900 s between batches by design.
- A coin's own silence (S03, S04) is the per-coin stale rule the stream's readers already use (trades 60 s, book top 30 s, book depth 15 s, Binance derivative ticker 61 s, Hyperliquid 261.3 s); S03 counts the coins the producers would mark stale.
- Thin: a stream is decided from all roster coins together; a stream with few rows (the liquidations of a calm day) is QUIET for long stretches and can only be called DOWN after its normal longest silence, which is minutes long.
- Edition 2. S06 0 (S07 NONE, S08 0): every roster coin with a candle had at least Binance's count of trades recorded in the minute closed at e - 60 s. S06 above 0: the recording missed S08 trades of S07's coins in that minute, and a value counted from those trades (volume, counts, flows of that minute) is low by them. Every coin short with a large S08 is a feed outage (14 Jul 12:30: 50 coins, 197,314 trades); a few coins short by 1 or 2 trades are the small losses of a normal day (20 Jul 09:00: 20 coins, 37 trades).
- Edition 2. S06 to S08 describe the minute closed at e - 60 s, never the minute ending at e: Binance's candle is final at its close and the slowest recorded trade of the 16 days took 9.2 s, so both sides are complete before e (O-D A). Empty NO_KLINES: no roster coin has Binance's candle of that minute; never read as 0.
- Edition 3. An event stream (liquidations, fires, gdelt) is never DOWN by its own silence: a long silence of the liquidations, of the fire list or of the GDELT batches is QUIET while its source is alive. It is DOWN only when its source is DOWN at that moment: for the liquidations, any of the same recording's Binance continuous streams trades, book_ticker and derivative_ticker (OPEN-8 B); for the fires, the engine's heartbeat (as edition 2's rule 8 already did); GDELT has no source in the recording and is never DOWN (OPEN-9 A). A row of its own within alive_s makes it ALIVE first. QUIET flagged NO_SOURCE (the fires: NO_HEARTBEAT) says no source stream had a file of D, so DOWN could not be decided.
- Edition 3. The continuous streams (trades, book_ticker, quotes, book_snapshot_25, derivative_ticker, hl_derivative_ticker, engine) keep rules 6c to 6e and their thresholds. The event streams' down_s stay in the settings file (no value changed) as the stamp max_staleness (rule 12) and as part 6's measured silences, no longer as a DOWN rule.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)









**The five decisions.** None: STREAM_HEALTH answers no trading decision; it gates them all (a decision is made without a DOWN stream).

**The settings.**

| Setting | Output | Scope | Streams | Read at |
|---|---|---|---|---|
| S01 | state: ALIVE, QUIET or DOWN | each stream (the row's coin field is the stream id) | all 10 | the moment (minute ends in day(), any moment in at()) |
| S02 | seconds since the stream's last row anywhere (exact to the microsecond) | each stream | all 10 | the moment |
| S03 | the number of roster coins with a file of D whose own silence is beyond the stream's coin gap | each continuous coin stream | trades, book_ticker, quotes, book_snapshot_25, derivative_ticker, hl_derivative_ticker | the moment |
| S04 | their names, sorted, joined by ','; NONE when S03 is 0 | the same | the same | the moment |
| S05 | the number of streams whose S01 is DOWN | MARKET | all 10 | the moment |
| S06 | the number of roster coins whose recorded trades in the minute closed at e - 60 s are fewer than Binance's candle count of that minute (edition 2) | the stream trades (the row's coin field: trades) | trades | the moment (the minute closed at e - 60 s) |
| S07 | their names, sorted, joined by ','; NONE when S06 is 0 (edition 2) | the same | trades | the same |
| S08 | the trades short: the sum over those coins of the candle's count less the recorded count (edition 2) | the same | trades | the same |

Beside, switched off: S01.own_silence_off for the fires stream (rule 8): the fire list decided by its own silence alone.

Rejected (edition 2): the same three settings for the minute that closed at e (O-D B) are not written: that candle is known only after e, so no honest stamp exists at as_of = e (the JUDGE, FOR SHP 21:53:32Z; rule 25).

The scale and the limits: the measured silences are part 6 (STREAM_SILENCE_V1.tsv); the counts of DOWN minutes on the built days are filled by the test run (T6). Edition 2: S06 to S08 on the built days: part 5 (T6).

## 2. Inputs and outputs

**Inputs**, for a day D: the files of D-1 and D of every stream, each through its reader (the reader's pack, its freshness check and its sha16 manifest); the arrival of each row is all that is read.

| Stream id | Stream | Reader (code/) | A row | Its arrival | Scope |
|---|---|---|---|---|---|
| trades | Binance USDT perpetual trades | prod_reader_trades_v1.py | every line of trades_<SYM>_<day>.csv.gz | local_timestamp (arr) | roster coins |
| book_ticker | Binance bookTicker | prod_reader_book_ticker_v2.py | every line of book_ticker_<SYM>_<day> | arr | roster coins |
| quotes | the top of the book Tardis rebuilds from depth | prod_reader_quotes_v2.py | every line of quotes_<SYM>_<day> | arr | roster coins |
| book_snapshot_25 | the top 25 levels | prod_reader_book_snapshot_25_v1.py | every line of book_snapshot_25_<SYM>_<day> | arr | roster coins |
| derivative_ticker | Binance mark, index, funding, open interest | prod_reader_derivative_ticker_v2.py | every line of derivative_ticker_<SYM>_<day> | arr | roster coins |
| liquidations | Binance forced orders, USDT and USDC contracts | prod_reader_liquidations_v7.py | every line of liquidations_<BASE>USDT_ and <BASE>USDC_<day> | arr | roster coins |
| hl_derivative_ticker | Hyperliquid activeAssetCtx | prod_reader_hl_derivative_ticker_v1.py | every line of hyperliquid derivative_ticker_<HL name>_<day> | arr (= its timestamp, F2) | roster coins (1000PEPE is kPEPE) |
| gdelt | GDELT GKG lines with the pull's keywords | prod_reader_news_v1.py | one of the 96 batch stamps of D whose file holds rows | the stamp + 15 min (Z2 rule 3: the file holds no arrival) | market |
| fires | the engine's fire list | prod_reader_fire_list_v1.py, list 'engine' | every trigger of layer2_fires_<D>.jsonl | t (the reader's arr = t) | market |
| engine | the engine's heartbeat | none yet (OPEN-3): read here, VA/db/data_storage/feed_health_<D>.jsonl (.gz when only that) | every line (one each 3.4 s on 17 Sep: 24,977 lines) | its t | market |

Store: the Expansion disk, volat_archive/pulled_20260910_eramap/tardis (binance-futures, hyperliquid); the engine's logs VA/db/data_storage (links to volat_archive/db_data_storage_mirror); GDELT VA/volat_archive/pulled_20260807/gdelt_raw; the roster knowledge/roster/ROSTER_<monday>.csv. The engine's own status file layer2_status_<D>.json (since 29 Aug) is one JSON written over through the day (only its last state remains): not a log, not read.

**Edition 2 inputs (S06 to S08).** (1) The stream trades of each roster coin through prod_reader_trades_v1.py from the recording's packs (packs_l0b; never packs_l0b_fill, O3 A): per row its stamp t (Binance's trade time, microseconds), its arrival arr and the reader's marks bad and dup; the files of D-1 and D (a trade stamped before midnight and received after it sits in the next day's file: Tardis files a row by its arrival day, CARD_TRADES_FILL_V1 rule 2). (2) Binance's 1-minute candles: X/<D>/klines/<SYM>_<D>.json and <SYM>_<D-1>.json, X = ${DATA_DRIVE}/judge_scratch/extcheck, written by code/extcheck_fetch_v1.py from fapi.binance.com/fapi/v1/klines (a JSON list of 1,440 candles; a candle's field 0 is its open time in ms, field 8 its number of trades); X is the producer's klines argument (default: VOLAT_KLINES, else that folder, else $HOME/mnt/WDBLACK/judge_scratch/extcheck). The days built: 20 Jul (klines of 19 and 20 Jul in X/20260720), 21 Jul (X/20260721), 17 Sep (X/20260917, fetched by job 6951: 96 files of 16 and 17 Sep, 1,440 candles each).

**Edition 2 outputs.** S06, S07, S08: one row each at every minute end of D and at the moment of at(), the coin field 'trades' (the stream); no variant (rule 25). Stamps: as_of e; known_at e; stale false; max_staleness the trades stream's down_s (as the stream's other rows); source: the day's manifest names each klines file read with its sha16 (rule 24).

**Outputs**, per setting and stream: a value at each of the 1,440 minute ends of D (00:00 to 23:59: as_of D 00:00 + k minutes) and at any moment e the caller names, or empty with its reason. One row per stream (the row's coin field holds the stream id) and S05 for MARKET.

| Stamp | Content |
|---|---|
| producer | STREAM_HEALTH, its readers and the stamper, each with sha16 |
| source | every file read, each with sha16 (the day's manifest) |
| as_of | e |
| known_at | the stream's last row's arrival at or before e; e when no row is known (S05: the latest of the streams' known_at, else e) |
| age_at_entry | at an entry: the entry moment less as_of |
| max_staleness | the stream's DOWN threshold, seconds (S05: none) |
| stale | true when the stream is DOWN at e (S05: true when S05 is 1 or more) |
| empty_reason | none, or the reason |

- Beside, switched off: S01.own_silence_off (fires only); edition 2 writes no variant (rule 25).
- Empty reasons: NO_ROSTER, NO_FILE, NO_ROW, NO_KLINES.
- Flags: NO_FILE, NO_ROSTER, NO_HEARTBEAT, NO_KLINES, NO_SOURCE (edition 3).
- NO_FILE as a flag names a coin with no file of D (on S03 and S04: left out of the count) or a stream with no file of D (on S05: left out of the count); NO_ROSTER on S05 names a coin stream left out because the week has no roster; NO_HEARTBEAT on the fires S01 says the engine's heartbeat log has no file of D, so the fire list was decided by its own silence (rule 8c). Edition 2: on S06 to S08, NO_FILE:<coin> names a roster coin with no trades file of D (left out, as on S03) and NO_KLINES:<coin> a roster coin without Binance's candle of the minute read (left out, rule 20); the empty reason NO_KLINES says no roster coin had one.
- Edition 3: NO_SOURCE on the S01 of the liquidations says none of its source streams (trades, book_ticker, derivative_ticker) has a file of D, so rule 28 cannot call it DOWN (QUIET); on the fires the same case keeps its name NO_HEARTBEAT (rule 28c). GDELT has no source and carries no such flag.

## 3. Where the information comes from, and how it is processed

**Source.** Each stream's own reader (part 2), whose step 0 defines a row and its two stamps: timestamp (the exchange time) and local_timestamp (the arrival at Tardis); STREAM_HEALTH reads only the arrival. GDELT has no arrival (the pull fetched the files after the fact): a batch is readable 15 minutes after its stamp, the rule of the GDELT producer Z2 (its rule 3). The engine's fire list carries the engine's own time t (the reader's arr = t). The heartbeat log feed_health_<D>.jsonl has no reader yet: STREAM_HEALTH reads its t fields itself (OPEN-3).

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The rows of a stream at e: every row of its files of D-1 and D whose arrival is at or before e (received by e: A1 rule 1). Every row that arrived counts, a bad or repeated row too: a row is the stream sending [OPEN-1]. A row arriving after e never changes a value at e.
2. The stream's last row L(e): the latest arrival of rule 1's rows; for a coin stream over every roster coin (the market-wide silence: the owner's agreed rule 1).
3. The start of the read B: D-1 00:00 when the stream has a file of D-1 (any roster coin's, for a coin stream), else D 00:00.
4. The silence s(e) = e - L(e); when no row is known, s(e) = e - B (nothing arrived since the start of the read: a floor of the silence).
5. S02 = s(e) in seconds, exact to the microsecond, written without trailing zeros (125.5, 60, 0.000001), when L(e) exists; else empty NO_ROW.
6. S01, in this order:
   a. a coin stream and no roster file for the week: S01 to S04 empty NO_ROSTER (A1 rule 8);
   b. no file of D for the stream (no roster coin has one; the market stream's file missing): S01 to S04 empty NO_FILE (a recording without the stream on D is not a dead stream: the producers' values are already empty NO_FILE, never stale; A1 case E26);
   c. DOWN when s(e) > down_s, the stream's threshold (SETTINGS, PROPOSED until the owner's word) [the agreed rule 1];
   d. ALIVE when s(e) <= alive_s (a row in [e - alive_s, e], the closed span of A1 rule 5);
   e. QUIET otherwise.
   A file of D with rows that stop (a part day) is not rule b: the silence grows from the last row and the state goes DOWN once beyond down_s.
7. A coin's own silence s_c(e): rules 1 to 4 for the coin's rows alone (B_c = D-1 00:00 when the coin has a file of D-1, else D 00:00).
8. The fires stream (the engine's fire list), S01 in this order: a. no file of D: empty NO_FILE; b. ALIVE when a fire arrived in [e - alive_s, e] (a fire proves the engine alive); c. when the engine stream has a file of D: DOWN when the engine's S01 is DOWN at e, else QUIET (no fire is not an engine down: ruling 11's 16 Sep and the heartbeat, part 6); when it has none: rule 6c to 6e on the fire list's own silence, flagged NO_HEARTBEAT. Beside, switched off: S01.own_silence_off, rules 8a, 8b and 6c to 6e on the fire list's own silence alone, never flagged [OPEN-4]. S02 of fires is rule 5 on the fire list.
9. S03 (the continuous coin streams: trades, book_ticker, quotes, book_snapshot_25, derivative_ticker, hl_derivative_ticker): the number of roster coins with a file of D whose s_c(e) > coin_gap_s, the stream's per-coin level (its readers' and producers' stale level: trades 60 s, A1 rule 5; book_ticker and quotes 30 s, their NORMAL_GAP_S; book_snapshot_25 15 s, its NORMAL_GAP_S; derivative_ticker 61.0 s and hl_derivative_ticker 261.3 s, their SILENCE_S and the E1, E2 cards) [OPEN-2]. A coin with no file of D is left out, flagged NO_FILE:<coin> on S03 and S04. S03 is 0 when no coin is beyond.
10. S04: the names of rule 9's coins (the roster's coin names), sorted, joined by ','; NONE when S03 is 0. Its stamps, reason and flags are S03's.
11. S05 (MARKET): the number of streams whose S01 is DOWN at e. A stream whose S01 is empty is not counted and is flagged NO_FILE:<stream> or NO_ROSTER:<stream>. known_at: the latest known_at of the 10 streams' S01 with a value, else e; stale when S05 >= 1.
12. Stamps: as_of = e; known_at = L(e), else e; max_staleness = down_s; stale = (S01 is DOWN), the same on S01 to S04 of the stream. An empty value of rules 6a and 6b is never stale and carries no flag (A1 rule 10, case E26); an empty S02 (NO_ROW) is stale when the stream is DOWN (empty because the feed went quiet: A1 case E48).
13. day(D): every setting at the 1,440 minute ends of D, one row per stream (the coin field is the stream id) and per setting it applies to, S05 for MARKET, S01.own_silence_off for fires. at(e): every setting at the moment e itself (a live system's call; the same function as day(): the two cannot disagree; at a minute end at(e) equals day()).
14. The coins: the week's roster (ROSTER_<monday>.csv) by their Binance symbols; the Hyperliquid file by the reader's hl_name (1000PEPE is kPEPE). A coin off the roster is never read.
15. Every file is checked against its expected sha16 (each reader's ChecksumError): a changed file stops the run and nothing is written (A1 rule 15).
16. The thresholds alive_s, down_s and coin_gap_s are the SETTINGS file's (registers/SETTINGS_STREAM_HEALTH_V1.tsv, the columns of S01 and S03); down_s is PROPOSED (part 6) until the owner's word; an owner's number is never changed by this producer.

**Edition 2: S06 to S08, the partial-outage alarm** (TF3 = CARD_TRADES_FILL_V1.md section 3):
17. S06 to S08 read the stream trades only: each roster coin's trades files through prod_reader_trades_v1.py, from the recording's packs (packs_l0b), never the filled packs (packs_l0b_fill); rules 1 to 16 and S01 to S05 do not change [O3 A; O5 A].
18. The minute read at e, M(e): the latest whole minute [a, a + 60 s) that closed at or before e - 60 s, so a = floor((e - 60 s) / 60 s) x 60 s - 60 s. At a minute end it is the minute that closed at e - 60 s, [e - 120 s, e - 60 s): its candle is final before e (Binance sends a closed candle at its close; the recording's slowest trade of the 16 days took 9.2 s). At the minute ends 00:00 and 00:01 of D it is minute 23:58 and 23:59 of D-1 [O-D A; TF3 rule 2, whose words "at the first minute end of D it is minute 23:59 of D-1" hold at 00:01 (its own case SH6): at 00:00 the minute closed at e - 60 s is 23:58; the JUDGE, FOR SHP 21:53:32Z: YES].
19. The coins: S03's roster of the stream trades, the week's roster coins (rule 14) with a trades file of D. A roster coin with no trades file of D is left out and flagged NO_FILE:<coin> (rule 9); no roster: S06 to S08 empty NO_ROSTER (rule 6a); no roster coin with a trades file of D: empty NO_FILE (rule 6b) [TF3 rule 1; the JUDGE, FOR SHP 21:53:32Z: as written].
20. A coin's candle count k: field 8 (the number of trades) of the candle whose open time (field 0, ms) is a, in X/<D>/klines/<SYM>_<day of a>.json, D the day of e (the file of D-1 for the minutes of D-1, written beside D's) [TF3 rule 2]. A coin whose klines file of that day is missing, is not a JSON list of candles, or holds no candle opening at a, is left out and flagged NO_KLINES:<coin> [TF3 rule 4; the last two: OPEN-6, ruled A by the JUDGE, FOR SHP 21:53:32Z]. A klines file is checked against its expected sha16 as every file (rule 15): a changed file stops the run.
21. A coin's recorded count r: its rows stamped in the minute (a <= t < a + 60 s, t = Binance's trade time), with bad false and dup false (the reader's marks; dup: an id seen before in the same file), received by e (arr <= e), from its trades files of D-1 and D: a trade stamped before midnight and received after it sits in the next day's file and counts [TF3 rule 3; CARD_TRADES_FILL_V1 rule 2]. A missing file gives no row. D+1's file is not read: Tardis files a row by its arrival day, so it holds no row received by an e of D.
22. Short: a coin with a candle (rule 20) whose r < k; it is short by k - r. A coin with r >= k is not short [O5 A].
23. S06 = the number of short coins; S07 = their names (the roster's coin names), sorted, joined by ','; NONE when S06 is 0; S08 = the sum of their k - r; 0 when S06 is 0. When rule 19 leaves coins but none of them has a candle: S06 to S08 empty NO_KLINES [TF3 rule 4; TF3's table].
24. Stamps: as_of = e; known_at = e; stale false; max_staleness the trades stream's down_s; flags: the NO_FILE:<coin> and NO_KLINES:<coin> of the coins left out, sorted, comma joined; an empty value carries no flag (rule 12). The day's manifest (the source stamp) names each klines file read with its sha16 [TF3 rule 5].
25. Rejected, not written (O-D B): the minute that closed at e. Its candle is sent at its close and arrives after e, and the trades stamped in its last moments are still in flight at e (case E92; measured on 20 Jul with the withdrawn edition prod_STREAM_HEALTH_v2.py, job 6988: it called 157 minute ends short, 344 coin-minutes and 20,479 trades, where S06 calls 4, 145 and 19,625, the census's own). No honest stamp exists at as_of = e: known_at = e would claim what was not yet known, and stale true would still claim the value [the JUDGE, FOR SHP 21:53:32Z].
26. Live (not the backtest): the engine compares its own count with Binance's kline stream at each candle close; this card defines the backtest value only [TF3 rule 6].
27. day(D) gives S06 to S08 at the 1,440 minute ends of D; at(e) at the moment e, through the same function (rule 13).

**Edition 3: rule 28, an event stream is never DOWN by its own silence** (the owner, 7 Oct 2026 08:08 Berlin; FOR A1E 06:09:26Z):
28. The event streams are the liquidations, the fires and gdelt (the news). Their S01 after rules 6a and 6b (empty NO_ROSTER, NO_FILE: unchanged), in this order:
   a. ALIVE when a row of its own arrived in [e - alive_s, e] (rule 6d; the fires: rule 8b);
   b. DOWN when its source is DOWN at e: any one of its source streams whose S01 at e has a value is DOWN (OPEN-8 B). The source of the liquidations: the same recording's Binance continuous streams trades, book_ticker and derivative_ticker (the same recorder, the same exchange); of the fires: the engine's heartbeat (the stream engine), as rule 8c already did. A source stream whose S01 is empty (NO_FILE, NO_ROSTER) is left out;
   c. QUIET, flagged NO_SOURCE (the fires: NO_HEARTBEAT, rule 8c's flag), when none of its source streams has a value at e;
   d. else QUIET. GDELT has no source in the recording (its file is a pull made after the fact): ALIVE or QUIET, never DOWN, never flagged (OPEN-9 A).
   Rule 6c (DOWN beyond down_s) applies to the continuous streams only; rule 8c's last clause (rules 6c to 6e on the fire list's own silence when there is no heartbeat file) is replaced by 28c. S02 (rule 5), the stamps (rule 12: stale = S01 is DOWN; max_staleness the stream's down_s), S05 (rule 11, counting the S01 of rule 28), S03, S04, S06 to S08 and the variant S01.own_silence_off of the fires (rule 8: its own silence, switched off) do not change. Each source stream is decided before its event stream (the order of the streams: the coin streams, gdelt, the engine, the fires).

**Open choices** (the recommended one first):
- OPEN-1 What is a row: A every row that arrived (recommended: liveness is the stream sending; a bad row still proves the connection); B only good rows.
- OPEN-2 The coin level of S03: A the stream's one level, the producers' own stale rule (recommended: S03 then counts exactly the coins the producers mark stale); B each coin's own longest normal gap, measured per coin (STREAM_SILENCE_V1.tsv kind COIN holds every coin's longest gap per day).
- OPEN-3 The heartbeat log: A read here until a step-0 reader of feed_health is built (recommended for this edition, so that an engine down is caught now); B wait for the reader.
- OPEN-4 The fire list's DOWN: A by the engine's heartbeat (recommended: on 16 Sep the heartbeat and the fire list were both silent from 15 Sep 14:44 to 10:50, while on a normal day the fire list is silent up to minutes with the engine alive); B by the fire list's own silence (beside, switched off).
- OPEN-5 GDELT's arrival: A the stamp + 15 min (Z2's rule, recommended); B the stamp + 30 min (Z2's V-LAG30 beside).
- OPEN-6 (edition 2), RULED A (the JUDGE, FOR SHP 21:53:32Z): a klines file that holds no candle opening at a, or is not a JSON list of candles: the coin left out, flagged NO_KLINES:<coin> (it has not happened: the 808 files of 6 to 21 Jul, CARD_TRADES_FILL_V1 rule 1, and the 96 of 16 and 17 Sep hold 1,440 candles each); B, its count taken as 0, not taken.
- OPEN-7 (edition 2), RULED (the JUDGE, FOR SHP 21:53:32Z): the variant of the minute closed at e (O-D B) is not written at all (rule 25); neither known_at = e nor stale true is an honest stamp for it.
- OPEN-8 (edition 3) "its source is DOWN" for the liquidations: B any one of trades, book_ticker, derivative_ticker with a value DOWN (recommended, the draft's rule): on 14 Jul the recorded liquidations outage (last row 12:30:17, silent 1,572 s) came with the derivative ticker DOWN from 12:32 while the trades and book_ticker kept arriving in bursts under their 16 s; B calls the liquidations DOWN 12:32 to 12:56 and at 12:58, 12:59 (27 minute ends), edition 2 only 12:46 to 12:56 (11); on 20 Jul it changes nothing but the false 23:02. A every one of them DOWN (the recording itself silent): on 14 Jul it calls the liquidations DOWN at no minute (QUIET at the 11 minutes edition 2 called DOWN): it misses the one recorded liquidations outage. Measured: part 5, jobs 8736, 8737 and 8739.
- OPEN-9 (edition 3) GDELT: A never DOWN (recommended: the JUDGE's list names it an event stream, and the recording holds no source for it); B keep rule 6c for it (a batch every 900 s is a clock: two missing batches are a dead pull, not a quiet world).

## 4. Edge cases

Each case is a small planted input and its exact answer (the plant grammar: code/oracle_STREAM_HEALTH_v1.py, its docstring). D = 17 Sep 2026; m = 12:00:00 unless the plant says m:; times are seconds from m (a row's arrival); the roster BTC and ETH unless said. A stream or coin with planted rows has its files of D-1 and D; any other has none. The coin column of the data file holds the stream id. Thresholds as in SETTINGS (part 6): trades, book_ticker, derivative_ticker 16 s; quotes, book_snapshot_25 57 s; liquidations 924 s; hl_derivative_ticker 6 s; gdelt 900 s; engine 64 s; fires 1,085 s; alive_s 60 s (gdelt 900 s); coin gaps trades 60, book top 30, book depth 15, derivative 61.0, Hyperliquid 261.3 s.

The input cases every producer writes (N1 to N8 of the skill) are here by their content: N1 the input empty (E16 NO_FILE, E17 NO_ROSTER, E14 and E15 NO_ROW); N2 the input 0 (E42: a quiet stream is QUIET, not DOWN); N3 each threshold just under, at and beyond (E4, E5, E6 to E9, E18, E19, E27, E28, E35, E36, E45, E46, E53, E48); N4 across 00:00 (E13, E14, E15, E29, E54); N5 the read at a moment (E23 to E25); N6 too little history (E14, E15, E22); N7 a market input with coins unseen (E21, E22, E49); N8 a row arriving after e (E2).

**Edition 2 cases, E59 to E92 (S06 to S08).** E59 to E65 and E67 are TF3's cases SH1 to SH6 and SH8, read on the recording's own days (real:<D>: the trades packs of packs_l0b, the week's roster, the klines of extcheck/<D>); their answers are TRF's census (KLINE_CMP_V2.tsv 85de0606978c2f31) and, for E67, edition 1's built 20 Jul row (STREAM_HEALTH.tsv.gz 89924925c896f3fb); every minute end of those days is T3. E66 is SH7, planted; E68 to E92 are the boundaries of rules 18 to 25 (the boundary checklist: each window edge, the count just under and at the candle's, received by e at e and just after, D-1 at 00:00 and 00:01, D-1 files missing, every empty and flag, a fire second, every variant where it differs). The plant grammar adds (code/oracle_STREAM_HEALTH_v2.py): trade:<COIN>:<t>[@<arr>] a trade stamped t and received at arr (default t + 0.05), in the file of its arrival's day; dup:<COIN>:<t>[@<arr>] such a trade repeating the id of the row before it in its file; kl:<COIN>:<a>=<n> the candle opening at a holds n trades (every other candle of D-1 and D: 0; the coin then has both klines files); klfile:<COIN>:<D|D-1>:<missing|changed|notlist>; klgap:<COIN>:<a> the candle opening at a absent. Times are seconds from m: the minute read at m (rule 18) opens at -120; the minute closing at m opens at -60 and is never read (E68, E92). S07's names are written with commas here (EDGES: _AND_).

| Case | Edge | Planted | Stream | Expected |
|---|---|---|---|---|
| E1 | a changed file: every setting refused, nothing written | rows:trades:BTC:-5; file:trades:BTC:D:changed | trades | S01 REFUSED, S02 REFUSED, S03 REFUSED, S04 REFUSED, S05 REFUSED |
| E2 | a row arriving after m never counts at m | rows:trades:BTC:-20,5 | trades | S01 DOWN, S02 20 |
| E3 | a row arriving exactly at m | rows:trades:BTC:0 | trades | S01 ALIVE, S02 0 |
| E4 | silent exactly the threshold: not beyond | rows:trades:BTC:-16 | trades | S01 ALIVE, S02 16 |
| E5 | silent just beyond the threshold | rows:trades:BTC:-16.000001 | trades | S01 DOWN, S02 16.000001 |
| E6 | the alive span closed at e - 60 s | rows:liquidations:BTC:-60 | liquidations | S01 ALIVE, S02 60 |
| E7 | just outside the alive span: quiet | rows:liquidations:BTC:-60.5 | liquidations | S01 QUIET, S02 60.5; edition 3: flags S01 NO_SOURCE |
| E8 | the event stream exactly at its threshold: quiet | rows:liquidations:BTC:-924 | liquidations | S01 QUIET, S02 924; edition 3: flags S01 NO_SOURCE |
| E9 | the event stream beyond its threshold: down (edition 3: quiet, no source) | rows:liquidations:BTC:-924.5 | liquidations | edition 2: S01 DOWN, S02 924.5; edition 3: S01 QUIET, S02 924.5, flags S01 NO_SOURCE, stale false |
| E10 | one coin silent, another recent: the market-wide last row decides | rows:liquidations:BTC:-3000; rows:liquidations:ETH:-30 | liquidations | S01 ALIVE, S02 30 |
| E11 | every coin silent beyond the threshold | rows:liquidations:BTC:-2000; rows:liquidations:ETH:-1000 | liquidations | edition 2: S01 DOWN, S02 1000; edition 3: S01 QUIET, S02 1000, flags S01 NO_SOURCE |
| E12 | a coin off the roster is never read | rows:liquidations:SOL:-10; rows:liquidations:BTC:-1000 | liquidations | edition 2: S01 DOWN, S02 1000; edition 3: S01 QUIET, S02 1000, flags S01 NO_SOURCE |
| E13 | across 00:00: the last row of D-1 | m:00:00; rows:trades:BTC:-10 | trades | S01 ALIVE, S02 10 |
| E14 | across 00:00 with the D-1 file missing: nothing known, the silence from D 00:00 | m:00:00; rows:trades:BTC:-10; file:trades:BTC:D-1:missing (read at m + 30 s) | trades | S01 DOWN, S02 empty NO_ROW |
| E15 | a D-1 file with no row and nothing yet on D | m:00:00; rows:trades:BTC:40; file:trades:BTC:D-1:empty (read at m + 30 s) | trades | S01 DOWN, S02 empty NO_ROW |
| E16 | no file of D for the stream | rows:engine:-5 | trades | S01 empty NO_FILE, S02 empty NO_FILE, S03 empty NO_FILE, S04 empty NO_FILE |
| E17 | no roster: the coin streams empty, the market streams read | roster:none; rows:trades:BTC:-5; rows:engine:-5 | trades | S01 empty NO_ROSTER, S03 empty NO_ROSTER, S05 0; flags S05 NO_ROSTER:trades, NO_ROSTER:book_ticker, NO_ROSTER:quotes, NO_ROSTER:book_snapshot_25, NO_ROSTER:derivative_ticker, NO_ROSTER:liquidations, NO_ROSTER:hl_derivative_ticker, NO_FILE:gdelt, NO_FILE:fires |
| E18 | a coin silent exactly its coin gap: not beyond | rows:trades:BTC:-60; rows:trades:ETH:-1 | trades | S01 ALIVE, S03 0, S04 NONE |
| E19 | a coin silent just beyond its coin gap | rows:trades:BTC:-60.000001; rows:trades:ETH:-1 | trades | S01 ALIVE, S03 1, S04 BTC |
| E20 | both coins beyond the book depth gap, the stream alive | rows:book_snapshot_25:BTC:-20; rows:book_snapshot_25:ETH:-16 | book_snapshot_25 | S01 ALIVE, S03 2, S04 BTC_AND_ETH |
| E21 | a roster coin with no file of D: left out, flagged | rows:book_ticker:BTC:-1 | book_ticker | S01 ALIVE, S03 0, S04 NONE; flags S03 NO_FILE:ETH; S04 NO_FILE:ETH |
| E22 | a roster coin whose file of D has no row: beyond, from D 00:00 | rows:book_ticker:BTC:-1; file:book_ticker:ETH:D:empty | book_ticker | S03 1, S04 ETH |
| E23 | at a moment between minute ends | rows:trades:BTC:-5,20 (read at m + 30 s) | trades | S01 ALIVE, S02 10 |
| E24 | at a non-whole second | rows:trades:BTC:-5 (read at m + 11.5 s) | trades | S01 DOWN, S02 16.5 |
| E25 | at() at a minute end equals day() | rows:trades:BTC:-5 (read at m + 0 s) | trades | S01 ALIVE, S02 5 |
| E26 | GDELT: a batch is readable 900 s after its stamp | rows:gdelt:-900 | gdelt | S01 ALIVE, S02 0 |
| E27 | GDELT: one batch missing, silent exactly 900 s | rows:gdelt:-1800 | gdelt | S01 ALIVE, S02 900 |
| E28 | GDELT: two batches missing | rows:gdelt:-2700 | gdelt | edition 2: S01 DOWN, S02 1800; edition 3: S01 QUIET, S02 1800 (no source) |
| E29 | GDELT across 00:00: the 23:45 batch of D-1 | m:00:00; rows:gdelt:-900 | gdelt | S01 ALIVE, S02 0 |
| E30 | fires: a fire within 60 s proves the engine alive | rows:fires:-30; rows:engine:-1 | fires | S01 ALIVE, S02 30; beside S01.own_silence_off ALIVE |
| E31 | fires: no fire for 2,000 s, the heartbeat alive: quiet | rows:fires:-2000; rows:engine:-1 | fires | S01 QUIET, S02 2000; beside S01.own_silence_off DOWN |
| E32 | fires: the heartbeat down | rows:fires:-100; rows:engine:-100 | fires | S01 DOWN; beside S01.own_silence_off QUIET |
| E33 | fires: no heartbeat file, its own silence beyond its threshold | rows:fires:-2000 | fires | edition 2: S01 DOWN; edition 3: S01 QUIET (28c); flags S01 NO_HEARTBEAT; beside S01.own_silence_off DOWN |
| E34 | fires: no heartbeat file, its own silence within | rows:fires:-500 | fires | S01 QUIET; flags S01 NO_HEARTBEAT; beside S01.own_silence_off QUIET |
| E35 | the heartbeat exactly at its threshold | rows:engine:-64 | engine | S01 QUIET, S02 64 |
| E36 | the heartbeat beyond its threshold | rows:engine:-64.1 | engine | S01 DOWN, S02 64.1 |
| E37 | S05: two streams down | rows:trades:BTC:-100; rows:liquidations:BTC:-1000; rows:engine:-1 | MARKET | S05 2; flags S05 NO_FILE:book_ticker, NO_FILE:quotes, NO_FILE:book_snapshot_25, NO_FILE:derivative_ticker, NO_FILE:hl_derivative_ticker, NO_FILE:gdelt, NO_FILE:fires |
| E38 | S05: none down | rows:engine:-1 | MARKET | S05 0; flags S05 NO_FILE:trades, NO_FILE:book_ticker, NO_FILE:quotes, NO_FILE:book_snapshot_25, NO_FILE:derivative_ticker, NO_FILE:liquidations, NO_FILE:hl_derivative_ticker, NO_FILE:gdelt, NO_FILE:fires |
| E39 | a part day: the rows stop 2 hours before m | every:trades:BTC:-43200:-7200:10 | trades | S01 DOWN, S02 7200, S03 1, S04 BTC; flags S03 NO_FILE:ETH; S04 NO_FILE:ETH |
| E40 | a stream dead 3 hours, read inside the outage | m:10:00; every:trades:BTC:-36000:-7200:10; every:trades:BTC:3600:7200:10 | trades | S01 DOWN, S02 7200 |
| E41 | one coin dead, the stream alive | every:trades:BTC:-3600:0:1; rows:trades:ETH:-3000 | trades | S01 ALIVE, S02 0, S03 1, S04 ETH |
| E42 | a live quiet stream | rows:liquidations:BTC:-500 | liquidations | S01 QUIET, S02 500; edition 3: flags S01 NO_SOURCE |
| E43 | a full day: 1,440 rows per stream and setting | rows:trades:BTC:-5 | trades | S01 rows 1440 |
| E44 | a bad row is a row | bad:trades:BTC:-5 | trades | S01 ALIVE, S02 5 |
| E45 | Hyperliquid exactly at its threshold | rows:hl_derivative_ticker:BTC:-6 | hl_derivative_ticker | S01 ALIVE, S03 0; flags S03 NO_FILE:ETH |
| E46 | Hyperliquid beyond its threshold | rows:hl_derivative_ticker:BTC:-6.5 | hl_derivative_ticker | S01 DOWN, S02 6.5 |
| E47 | derivative ticker: one coin beyond 61 s | rows:derivative_ticker:BTC:-16; rows:derivative_ticker:ETH:-62 | derivative_ticker | S01 ALIVE, S03 1, S04 ETH |
| E48 | quotes beyond 57 s | rows:quotes:BTC:-57.5; rows:quotes:ETH:-58 | quotes | S01 DOWN, S03 2, S04 BTC_AND_ETH |
| E49 | a 1000x symbol on Hyperliquid (kPEPE) | roster:BTC,1000PEPE; rows:hl_derivative_ticker:1000PEPE:-2 | hl_derivative_ticker | S01 ALIVE, S02 2, S03 0; flags S03 NO_FILE:BTC |
| E50 | exact to the microsecond | rows:book_ticker:BTC:-0.000001 | book_ticker | S01 ALIVE, S02 0.000001 |
| E51 | a repeated row | rows:trades:BTC:-5,-5 | trades | S01 ALIVE, S02 5 |
| E52 | a USDC liquidation row is a row of the stream | usdc:BTC:-10 | liquidations | S01 ALIVE, S02 10 |
| E53 | quotes exactly at 57 s | rows:quotes:BTC:-57 | quotes | S01 ALIVE |
| E54 | GDELT with the file of D missing: empty, though D-1 has rows | m:00:00; rows:gdelt:-900; file:gdelt:D:missing | gdelt | S01 empty NO_FILE, S02 empty NO_FILE |
| E55 | fires with no file of D | rows:engine:-1 | fires | S01 empty NO_FILE; beside S01.own_silence_off empty NO_FILE |
| E56 | the start of the read: a D-1 file with no row, an event stream at 00:00:30 | m:00:00; rows:liquidations:BTC:40; file:liquidations:BTC:D-1:empty (read at m + 30 s) | liquidations | edition 2: S01 DOWN, S02 empty NO_ROW; edition 3: S01 QUIET, flags S01 NO_SOURCE, stale false (rule 3 now held by E106) |
| E57 | the start of the read: no D-1 file, an event stream at 00:00:30 | m:00:00; rows:liquidations:BTC:40; file:liquidations:BTC:D-1:missing (read at m + 30 s) | liquidations | S01 QUIET, S02 empty NO_ROW; edition 3: flags S01 NO_SOURCE |
| E58 | S05 counts DOWN only, never QUIET | rows:liquidations:BTC:-500; rows:engine:-1 | MARKET | S05 0; flags S05 NO_FILE:trades, NO_FILE:book_ticker, NO_FILE:quotes, NO_FILE:book_snapshot_25, NO_FILE:derivative_ticker, NO_FILE:hl_derivative_ticker, NO_FILE:gdelt, NO_FILE:fires |
| E59 | SH1: 20 Jul 06:34, minute 06:32, before the outage | real:20260720; m:06:34 | trades | S06 0, S07 NONE, S08 0; stamps S06 known_at 0, stale false |
| E60 | SH2: 20 Jul 06:35, minute 06:33: the outage of 06:33:22.748 to :24.291 | real:20260720; m:06:35 | trades | S06 48, S07 AAVE,ADA,AERO,APT,ARB,ASTER,AVAX,BCH,BNB,BTC,CRV,DASH,DOGE,DOT,ENA,ETC,ETH,ETHFI,FIL,GRAM,HBAR,HYPE,INJ,JTO,LDO,LINK,LIT,LTC,NEAR,ONDO,PENGU,PEPE,PUMP,SHIB,SOL,SUI,TAO,TIA,TRUMP,UNI,VIRTUAL,VVV,WLD,WLFI,XLM,XMR,XRP,ZEC, S08 9024 |
| E61 | SH3: 20 Jul 09:02, minute 09:00 | real:20260720; m:09:02 | trades | S06 20, S07 AAVE,ADA,ASTER,CRV,DASH,DOT,ETC,ETH,ETHFI,FIL,GRAM,HBAR,LIT,SHIB,SOL,TRUMP,TRX,UNI,WLFI,XLM, S08 37 |
| E62 | SH4: 20 Jul 15:56, minute 15:54 | real:20260720; m:15:56 | trades | S06 50, S07 AAVE,ADA,AERO,APT,ARB,ASTER,AVAX,BCH,BNB,BTC,CRV,DASH,DOGE,DOT,ENA,ETC,ETH,ETHFI,FET,FIL,GRAM,HBAR,HYPE,INJ,JTO,LDO,LINK,LIT,LTC,NEAR,ONDO,PENGU,PEPE,PUMP,SHIB,SOL,SUI,TAO,TIA,TRUMP,TRX,UNI,VIRTUAL,VVV,WLD,WLFI,XLM,XMR,XRP,ZEC, S08 10165 |
| E63 | SH4: 20 Jul 15:57, minute 15:55 | real:20260720; m:15:57 | trades | S06 27, S07 AAVE,ASTER,BNB,BTC,CRV,DOT,ENA,ETC,ETH,FET,HYPE,INJ,LDO,LIT,LTC,NEAR,PEPE,PUMP,SHIB,SOL,SUI,TAO,TRX,WLD,XMR,XRP,ZEC, S08 399 |
| E64 | SH5: 14 Jul 12:32, minute 12:30, the 31-minute outage | real:20260714; m:12:32 | trades | S06 50, S07 AAVE,ADA,APT,ARB,ASTER,AVAX,BCH,BNB,BONK,BTC,DOGE,DOT,ENA,ETH,ETHFI,FET,FIL,GRAM,HBAR,HYPE,ICP,INJ,JTO,LDO,LINK,LIT,LTC,NEAR,ONDO,OP,PENGU,PEPE,PUMP,SHIB,SOL,SUI,TAO,TIA,TRUMP,TRX,UNI,VIRTUAL,VVV,WLD,WLFI,XLM,XMR,XPL,XRP,ZEC, S08 197314 |
| E65 | SH6: 8 Jul 00:01, minute 23:59 of 7 Jul: ZEC's trade stamped 23:59:59.997 sits in 8 Jul's file and counts | real:20260708; m:00:01 | trades | S06 0, S07 NONE, S08 0 |
| E66 | SH7: a roster coin without a klines file is left out and named; the others' value | roster:BTC,ETH; kl:ETH:-120=4; trade:ETH:-100; trade:BTC:-100 | trades | S06 1, S07 ETH, S08 3; flags S06 NO_KLINES:BTC; S07 NO_KLINES:BTC; S08 NO_KLINES:BTC |
| E67 | SH8: S01 to S04 of the stream trades read the recording, as edition 1 built them (20 Jul 06:35; every row of 20 Jul and 17 Sep: T3) | real:20260720; m:06:35 | trades | S01 ALIVE, S02 0.005438, S03 0, S04 NONE; stamps S01 known_at -0.005438, stale false |
| E68 | the minute closing at e is not read (O-D A): a short minute closing at e changes nothing | roster:BTC; kl:BTC:-60=5; trade:BTC:-200 | trades | S06 0, S07 NONE, S08 0 |
| E69 | the minute closed at e - 60 s, short; known_at e and not stale while the stream is DOWN | roster:BTC; kl:BTC:-120=3; trade:BTC:-119.5 | trades | S01 DOWN, S06 1, S07 BTC, S08 2; stamps S01 known_at -119.45, stale true; S06 known_at 0, stale false; S08 known_at 0, stale false |
| E70 | a trade stamped at the minute's first microsecond counts | roster:BTC; kl:BTC:-120=1; trade:BTC:-120@-119.9 | trades | S06 0, S07 NONE, S08 0 |
| E71 | a trade stamped at the next minute's first microsecond is not in the minute | roster:BTC; kl:BTC:-120=2; trade:BTC:-119@-118.9; trade:BTC:-60@-59.9 | trades | S06 1, S07 BTC, S08 1 |
| E72 | a trade stamped at the minute's last microsecond counts | roster:BTC; kl:BTC:-120=1; trade:BTC:-60.000001@-59 | trades | S06 0, S07 NONE, S08 0 |
| E73 | received by e: a row arriving exactly at e counts, one arriving 1 microsecond later does not | roster:BTC; kl:BTC:-120=2; trade:BTC:-61@0; trade:BTC:-61@0.000001 | trades | S06 1, S07 BTC, S08 1 |
| E74 | a bad row stamped in the minute is not counted | roster:BTC; kl:BTC:-120=2; trade:BTC:-100; bad:trades:BTC:-90 | trades | S06 1, S07 BTC, S08 1 |
| E75 | a repeated row (an id seen before in its file) is not counted | roster:BTC; kl:BTC:-120=2; trade:BTC:-100; dup:BTC:-95 | trades | S06 1, S07 BTC, S08 1 |
| E76 | the next day's file: a trade stamped 23:59:59.997 of D-1 and received after midnight counts (SH6 planted) | m:00:01; roster:BTC; kl:BTC:-120=2; trade:BTC:-100; trade:BTC:-60.003@-59.96 | trades | S06 0, S07 NONE, S08 0 |
| E77 | the first minute end of D reads minute 23:58 of D-1 from D-1's klines file | m:00:00; roster:BTC; kl:BTC:-120=3; trade:BTC:-110 | trades | S06 1, S07 BTC, S08 2 |
| E78 | the D-1 klines file missing at the first minute end: the coin left out and named | m:00:00; roster:BTC,ETH; kl:BTC:-120=3; trade:BTC:-110; klfile:BTC:D-1:missing; kl:ETH:-120=1; trade:ETH:-100 | trades | S06 0, S07 NONE, S08 0; flags S06 NO_KLINES:BTC; S07 NO_KLINES:BTC; S08 NO_KLINES:BTC |
| E79 | no roster coin has a candle: empty NO_KLINES, no flag | roster:BTC,ETH; trade:BTC:-100; trade:ETH:-100 | trades | S06 empty NO_KLINES, S07 empty NO_KLINES, S08 empty NO_KLINES |
| E80 | a roster coin with no trades file of D: left out, flagged NO_FILE | roster:BTC,ETH; kl:BTC:-120=2; kl:ETH:-120=1; trade:BTC:-100 | trades | S06 1, S07 BTC, S08 1; flags S06 NO_FILE:ETH; S07 NO_FILE:ETH; S08 NO_FILE:ETH |
| E81 | no roster: empty NO_ROSTER | roster:none; trade:BTC:-100; kl:BTC:-120=1 | trades | S06 empty NO_ROSTER, S07 empty NO_ROSTER, S08 empty NO_ROSTER |
| E82 | no roster coin with a trades file of D: empty NO_FILE | roster:BTC; kl:BTC:-120=1 | trades | S06 empty NO_FILE, S07 empty NO_FILE, S08 empty NO_FILE |
| E83 | more recorded rows than the candle: not short | roster:BTC; kl:BTC:-120=1; trade:BTC:-110; trade:BTC:-100 | trades | S06 0, S07 NONE, S08 0 |
| E84 | two coins short: names sorted, trades summed | roster:ETH,BTC; kl:BTC:-120=5; kl:ETH:-120=4; trade:BTC:-100; trade:ETH:-100 | trades | S06 2, S07 BTC,ETH, S08 7 |
| E85 | a changed klines file: every setting refused | roster:BTC; kl:BTC:-120=1; trade:BTC:-100; klfile:BTC:D:changed | trades | S06 REFUSED, S07 REFUSED, S08 REFUSED |
| E86 | a klines file without the candle of the minute: the coin left out and named (OPEN-6 A) | roster:BTC,ETH; kl:BTC:-120=2; trade:BTC:-100; klgap:BTC:-120; kl:ETH:-120=2; trade:ETH:-100 | trades | S06 1, S07 ETH, S08 1; flags S06 NO_KLINES:BTC; S07 NO_KLINES:BTC; S08 NO_KLINES:BTC |
| E87 | at a moment between minute ends: the minute closed by e - 60 s, its rows received by e | roster:BTC; kl:BTC:-120=2; kl:BTC:-60=3; trade:BTC:-100; trade:BTC:-61@30; trade:BTC:-30 (read at m + 30.5 s) | trades | S06 0, S07 NONE, S08 0; stamps S06 known_at 30.5, stale false |
| E88 | 1 microsecond before the next minute end: still the minute closed at m - 60 s | roster:BTC; kl:BTC:-120=1; trade:BTC:-200 (read at m + 59.999999 s) | trades | S06 1, S07 BTC, S08 1 |
| E89 | the D-1 trades file missing: D's rows of D-1's minute still count | m:00:01; roster:BTC; kl:BTC:-120=2; trade:BTC:-60.003@-59.96; file:trades:BTC:D-1:missing | trades | S06 1, S07 BTC, S08 1 |
| E90 | a full day: 1,440 rows of S06 to S08 | roster:BTC; kl:BTC:-120=1; trade:BTC:-100 | trades | S06 rows 1440, S07 rows 1440, S08 rows 1440 |
| E91 | a klines file that is not a list of candles: the coin left out and named (OPEN-6 A) | roster:BTC,ETH; kl:BTC:-120=2; trade:BTC:-100; klfile:BTC:D:notlist; kl:ETH:-120=3; trade:ETH:-100 | trades | S06 1, S07 ETH, S08 2; flags S06 NO_KLINES:BTC; S07 NO_KLINES:BTC; S08 NO_KLINES:BTC |
| E92 | trades still in flight at e in the minute closing at e: that minute is not read (rule 25, the rejected variant) | roster:BTC; kl:BTC:-60=2; trade:BTC:-30; trade:BTC:-1@0.5 | trades | S06 0, S07 NONE, S08 0 |

**Edition 3 cases, E93 to E106 (rule 28),** in registers/EDGES_STREAM_HEALTH_V4.tsv (draft), the grammar of edition 2; LIVE = rows:trades:BTC:-1; rows:book_ticker:BTC:-1; rows:derivative_ticker:BTC:-1 (the recording alive), DEAD = the same at -100 (each beyond its 16 s). The edition 2 cases rule 28 changes are marked in the table above (E7, E8, E9, E11, E12, E28, E33, E42, E56, E57). E104 to E106 hold rules 3 and 6d on the continuous streams, which E6 and E56 held through the liquidations in edition 2.

| Case | Edge | Planted | Stream | Expected |
|---|---|---|---|---|
| E93 | the liquidations silent 930 s with the recording alive: quiet (20 Jul 23:02, 927.4 s) | rows:liquidations:BTC:-930; LIVE | liquidations | S01 QUIET, S02 930; stamps S01 known_at -930, stale false; S02 stale false |
| E94 | the liquidations silent with the recording down: down | rows:liquidations:BTC:-1000; DEAD | liquidations | S01 DOWN, S02 1000; stamps S01 known_at -1000, stale true; S02 stale true |
| E95 | silent only 500 s, the recording down: down (the source decides, not the own silence) | rows:liquidations:BTC:-500; DEAD | liquidations | S01 DOWN; stamps S01 stale true |
| E96 | only the trades down, book_ticker and derivative_ticker alive: down (OPEN-8 B) | rows:liquidations:BTC:-1000; rows:trades:BTC:-100; rows:book_ticker:BTC:-1; rows:derivative_ticker:BTC:-1 | liquidations | S01 DOWN; stamps S01 stale true (OPEN-8 A: QUIET) |
| E97 | the liquidations with no file of D, the recording alive: empty | LIVE | liquidations | S01 empty NO_FILE, S02 empty NO_FILE (rule 6b before rule 28) |
| E98 | a liquidation 30 s ago, the recording down: alive | rows:liquidations:BTC:-30; DEAD | liquidations | S01 ALIVE (28a first) |
| E99 | a source stream with no file of D is left out: the others decide | rows:liquidations:BTC:-1000; rows:trades:BTC:-100; rows:book_ticker:BTC:-100 | liquidations | S01 DOWN (derivative_ticker NO_FILE, not counted) |
| E100 | S05: a long liquidation silence with the recording alive is not counted | rows:liquidations:BTC:-2000; LIVE; rows:engine:-1 | MARKET | S05 0; flags S05 NO_FILE:quotes, NO_FILE:book_snapshot_25, NO_FILE:hl_derivative_ticker, NO_FILE:gdelt, NO_FILE:fires; stamps S05 known_at -1, stale false |
| E101 | GDELT: ten hours without a batch: quiet (no source) | rows:gdelt:-36000 | gdelt | S01 QUIET, S02 35100 |
| E102 | at() at a fire: the liquidations silent 930 s, the recording alive at the fire: quiet | rows:liquidations:BTC:-900; rows:trades:BTC:29; rows:book_ticker:BTC:29; rows:derivative_ticker:BTC:29 (read at m + 30 s) | liquidations | S01 QUIET, S02 930 |
| E103 | fires: the heartbeat down, a fire 30 s ago: alive | rows:fires:-30; rows:engine:-100 | fires | S01 ALIVE; beside S01.own_silence_off ALIVE |
| E104 | the engine exactly 60 s after its last row: alive (the closed span on a continuous stream) | rows:engine:-60 | engine | S01 ALIVE, S02 60 |
| E105 | the engine 60.5 s after its last row: quiet, within its threshold 64 s | rows:engine:-60.5 | engine | S01 QUIET, S02 60.5 |
| E106 | the start of the read on a continuous stream: a D-1 heartbeat file with no row, read at 00:00:30 | m:00:00; rows:engine:40; file:engine:D-1:empty (read at m + 30 s) | engine | S01 DOWN, S02 empty NO_ROW; stamps S01 stale true (B = D-1 00:00: 86,430 s > 64; with B = D 00:00 it would be 30 s, QUIET) |

## 5. Test cases and their results (edition 3, DRAFT, 7 Oct 2026, runner jobs; every log in ${DATA_DRIVE}/judge_scratch/work_A1E/JOB<n>.log)

Edition 3 (draft, in ${DATA_DRIVE}/judge_scratch/work_A1E/sh3/r4) is prod_STREAM_HEALTH_v4.py 9bb4365dc5201e5d with the settings of edition 2 (registers/SETTINGS_STREAM_HEALTH_V3.tsv ec8ed70d24fba861, no value changed), registers/EDGES_STREAM_HEALTH_V4.tsv 26749bfc3e5876d8 (106 cases: edition 2's 92, 10 of them with rule 28's answers, and E93 to E106), oracle_STREAM_HEALTH_v4.py df2d8e9611d450e4 (rule 28 read from this card) and prove_STREAM_HEALTH_v4.py 616ceb5c1b16c849. The day tests ran with the forensics root the r6 build runs STREAM_HEALTH with (VOLAT_FOR = ${DATA_DRIVE}/judge_scratch/work_BLD/root_phase1/volat-agent/forensics: the phase 1 roster, 37 coins; registers/PRODUCER_EDITIONS.tsv row 34) and the packs of packs_l0b (read only), through the in-force driver's pack choice (work_SHP/drive_STREAM_HEALTH_day_v4.py c62a19be86c0f623); tools: work_A1E/sh3/r2/tools/cmp_sh3_day_v5.py 11181e4233796298 (T3, T4, T5, the diff), replay_sh3_v1.py (the built file). Drafts before r4, kept as they are: r1 to r3 (rule 28b with OPEN-8 A, every source stream DOWN: prod 0e061c0a159ecba2; jobs 8730, 8732), the r4 rule is OPEN-8 B.

| Test | What runs | Result |
|---|---|---|
| T1 Edge cases | the 98 planted cases of EDGES V4 through prove_STREAM_HEALTH_v4.py, read through day() at m or at() at m + s (job 8739); the 8 real cases of edition 2 (S01 to S04 of the trades, S06 to S08) are not run: rule 28 does not reach them (T3 holds every row of the real days) | T1 STREAM_HEALTH: 98 cases, PASS (6.3 s); E1 and E85 REFUSED by the changed file |
| Breaks | one rule's line replaced, recompiled in every pool worker by the initializer, on the 98 planted cases (job 8739) | all 30 caught: edition 2's 24 (fires_own_silence now on rule 28's source map: E32, E33, E34; alive_open: E104; start_of_read: E106) and 6 of rule 28: event_own_silence (14 cases: E9, E11, E12, E28, E31, E32, E33, E56, E93, E95, E96, E100, E101, E102), event_alive_open (E6, E27), source_all (OPEN-8 A instead of B: E96), source_not_alive_first (9 cases), liq_source_engine (21 cases: the producer stops, the engine is decided after the coin streams), gdelt_source_trades (E28, E101) |
| T2 Two readings | oracle_STREAM_HEALTH_v4.py (rule 28 written from this card's text, not from the producer) against every planted case of EDGES V4: the value, the flags, the stated known_at and stale, V-OWN (work_A1E/sh3/tools/oracle_vs_edges.py); code/edges_check_v14.py --selftest in card mode on this file | 98 of 98 AGREE; edition 2's oracle (v3) against the same cases: 30 differences, exactly the rule 28 answers. code/edges_check_v14.py e19171305bb52189 --selftest in card mode on this card (its r4 text 5a5b140e59a8f987, which differs only by this sentence): SELFTEST: ALL EXPECTATIONS HOLD; EDGES STREAM_HEALTH: 106 cases, 8 settings: PASS |
| T3 Real days | every row of the draft's day() against EXPECTED: edition 2's day() on the same packs (code/prod_STREAM_HEALTH_v3.py, whose own T3 against the independent recompute is 0 differences, part 5 below) with rule 28 applied by a second reading written in the test from this card, never through the draft (job 8743) | 20 Jul: 53,280 rows, 0 differences. 14 Jul: 53,280, 0. 21 Jul: 53,280, 0 |
| T4 Stamps and empties | every row of the draft's day() through its stamp_rows and its kind (the driver's t4) (job 8743) | 53,280 rows stamped each day, 0 faults (20, 14, 21 Jul) |
| T5 Same bytes | the draft's day() in two processes (job 8743) | 20 Jul cb13abcb886e125e both runs (EQUAL; and job 8739); 14 Jul 674854c42dd573b6 (EQUAL; job 8739, and job 8737's OPEN-8 B); 21 Jul 8481a2a8e66ab0b4 (EQUAL; edition 2's own hash: rule 28 changes nothing that day) |
| T5 The day driver | install/drivers/drive_STREAM_HEALTH_day_v5.py (= work_SHP/drive_STREAM_HEALTH_day_v4.py c62a19be86c0f623 with the edition prod_STREAM_HEALTH_v4 and rule 28 in its second reading of T3) on 20 Jul, twice in two processes, each writing the l0b file into the job's own root after its T3 and T4, the in-force row's argv, packs_l0b read only, the forensics root of row 34 (job 8766) | runs a and b: rc 0, 53,280 rows, T5 cb13abcb886e125e both; the l0b file STREAM_HEALTH sha16 3c74eac5fd95a027, text b97089673cdc2b30 both: equal to the SH3 20 Jul file (work_A1E/sh3/final/STREAM_HEALTH_20260720_SH3.tsv.gz) |
| T6 Levels (the count) | the rows the draft changes against edition 2 on the same packs (job 8743); the built 20 Jul r6 file replayed (replay_sh3_v1.py on volat_l0b/20260720_r6/STREAM_HEALTH.tsv.gz 5b4a841993d6528f) | 20 Jul: 1 minute end changes state, 23:02: the liquidations S01 DOWN to QUIET (stale true to false), its S02 927.393611 stale true to false, S05 1 to 0 (stale true to false): 3 rows; every other row of the day as edition 2. The replay of the built r6 file finds the same 3 rows at 23:02 and nothing else. 14 Jul (the recorded liquidations outage): the liquidations DOWN at 16 more minute ends, 12:32 to 12:45, 12:58, 12:59 (the derivative ticker DOWN, OPEN-8 B), their S02 stale, S05 one more at those 16: 48 rows; with edition 2's 12:46 to 12:56: DOWN at 27 minute ends. 21 Jul: 0 rows. With the dev roster of 50 coins (job 8736): 20 Jul 0 rows (the liquidations are never 924 s silent on 50 coins), 14 Jul the same 16 minutes. OPEN-8 A (jobs 8736, 8737): 20 Jul the same 3 rows; 14 Jul the 11 DOWN minutes of edition 2 become QUIET: no DOWN minute in the outage |

INSTALL PASS STREAM_HEALTH prod_STREAM_HEALTH_v4.py 9bb4365dc5201e5d T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8739,8743,8766

### Edition 2's results (5 Oct 2026, runner jobs; every log in ${DATA_DRIVE}/judge_scratch/work_SHP/JOB<n>.log)

Edition 2 is code/prod_STREAM_HEALTH_v3.py 6a726e4aa225de79 with registers/SETTINGS_STREAM_HEALTH_V3.tsv ec8ed70d24fba861, registers/EDGES_STREAM_HEALTH_V3.tsv 15062ef997ff3a91 (92 cases), code/oracle_STREAM_HEALTH_v3.py 4dc3a9aab8e4ad2c, code/prove_STREAM_HEALTH_v3.py 5b03c1c31d309016 and the day driver ${DATA_DRIVE}/judge_scratch/work_SHP/drive_STREAM_HEALTH_day_v4.py c62a19be86c0f623. Withdrawn before any build, kept as they are: prod_STREAM_HEALTH_v2.py 7ba23dd2f6bb1592, oracle_STREAM_HEALTH_v2.py be16a2cf646d0094, prove_STREAM_HEALTH_v2.py dec164ebaff31eec, SETTINGS_STREAM_HEALTH_V2.tsv 9f78c35343b471ac, EDGES_STREAM_HEALTH_V2.tsv e137181e9d8a4139 and drive_STREAM_HEALTH_day_v3.py 9670c48e118f647f: they wrote the rejected variant (rule 25); they passed the same tests (jobs 6987 to 6990: T1 92 of 92, 24 of 24 breaks, T3 0 differences on 20 Jul, 21 Jul and 17 Sep, census 0, edition 1's rows 0, T5 EQUAL), and v3 is v2 less the variant's lines.

| Test | What runs | Result |
|---|---|---|
| T1 Edge cases | the 92 cases through code/prove_STREAM_HEALTH_v3.py (job 7004): the 84 planted as real files in the readers' forms and klines files (edition 1's 58, E66, E68 to E92), read through day() at m or at() at m + s; the 8 real cases through day() on the recording itself (8 Jul E65; 14 Jul E64; 20 Jul E59 to E63 and E67) | T1 STREAM_HEALTH: 92 cases, PASS (planted 84 of 84 in 7.4 s; real 8 of 8, each day 53,280 rows); E85 REFUSED by the changed klines file |
| Breaks | one rule's line replaced, recompiled in every pool worker by the initializer, on the 84 planted cases (job 7004) | all 24 caught: edition 1's 11 (received_by_e 4, down_at_threshold 7, alive_open 2, no_d1 6, fires_own_silence 2, coin_gap_ge 1, gdelt_lag0 4, start_of_read 1, no_file_rule 10, s05_counts_quiet 1, heartbeat_whole_seconds 1) and 13 for rules 18 to 24: minute_at_e (the minute closing at e read: 16 cases fail), next_day_not_counted (E76, E89), bad_counted (E74), dup_counted (E75), received_any (E73), stamp_start_open (E70), stamp_end_closed (E71), short_differs (E83), no_candle_as_zero (5), names_unsorted (E84), s06_stale_true (E69, E87), klines_unchecked (E85), no_klines_empty_rule (E79) |
| T2 Two readings | code/edges_check_v14.py --selftest with code/oracle_STREAM_HEALTH_v3.py on this card (the real cases read packs_l0b and extcheck with numpy, never through the producer) | SELFTEST: ALL EXPECTATIONS HOLD; EDGES STREAM_HEALTH: 92 cases, 8 settings: PASS |
| T3 Real days | every row against the recompute of drive_STREAM_HEALTH_day_v4.py (rules 1 to 24 written again: numpy on the pack files the producer used, the raw logs and GDELT lines, and the klines JSON); --census: S06, S07 and S08 at every minute end against TRF's census KLINE_CMP_V2.tsv 85de0606978c2f31; --ed1: every row of S01 to S05 and S01.own_silence_off against edition 1's built file | 20 Jul (job 7005): 53,280 rows, 0 differences; census 1,440 minute ends, 0 differences; edition 1 (89924925c896f3fb) 48,960 rows, 0 differences. 21 Jul (job 7006): 53,280 rows, 0; census 1,440, 0; edition 1 (DB2's 20260721_r2, 88fcf67750fe89c5) 48,960 rows, 0. 17 Sep (job 7007, packs of work_AB1/packs_COIN_C2_5155 as edition 1's build): 53,280 rows, 0; edition 1 (fb57a76d9e55d8dd) 48,960 rows, 0 |
| T4 Stamps and empties | every row of T3 through stamp_rows; every value of its kind | 53,280 rows stamped each day, 0 faults (20 Jul, 21 Jul, 17 Sep) |
| T5 Same bytes | day() twice in two processes | 20 Jul e4ba6f5704b8d286 both runs (EQUAL); 21 Jul 4934c1c718af6c04 (EQUAL); 17 Sep f73568cac1edd847 (EQUAL) |
| T6 Levels | from T3 | S06 above 0 at 4 minute ends of 20 Jul (06:35 48 coins, 9,024 trades; 09:02 20, 37; 15:56 50, 10,165; 15:57 27, 399: 145 coin-minutes, 19,625 trades, the census's own), 7 of 21 Jul (00:15 43, 1,602; 02:57 41, 10,704; 07:35 48, 6,271; 09:02 26, 162; 09:07 26, 111; 09:12 17, 99; 09:17 21, 114: 222 and 19,063) and 3 of 17 Sep (07:47 20, 382; 12:32 25, 3,035; 14:12 48, 14,589: 93 and 18,006); 0 at every other minute end; no flag and no empty value of S06 to S08 in the built files of 20 Jul and 17 Sep (every roster coin has its trades file and its 1,440 candles); day() 64 s on 20 and 21 Jul with 4 workers (edition 1: 60 s); peak memory of a test job 6,285 to 15,167 MB (board PEAKS_20261005.tsv) |

**Built (layer 0B), edition 2.** 20 Jul: ${DATA_DRIVE}/volat_l0b/20260720/STREAM_HEALTH.tsv.gz d35cf3a7f6caefd0 (text 7a68408e54f7a85b; 53,280 rows, 9 names, 11 coins: the 10 streams and MARKET; T5 verdict EQUAL; job 6998; edition 1's file moved before the job to 20260720/_superseded/STREAM_HEALTH.tsv.gz.prod_STREAM_HEALTH_v1_89924925c896f3fb, its manifest beside). 17 Sep: ${DATA_DRIVE}/volat_l0b/20260917/STREAM_HEALTH.tsv.gz 12fcb844b6fa741d (text 824b7597838f199a; 53,280 rows; EQUAL; job 6999; edition 1's file in 20260917/_superseded/STREAM_HEALTH.tsv.gz.prod_STREAM_HEALTH_v1_fb57a76d9e55d8dd). 21 Jul: in DB2's command (FOR DB2 in hb/SHP.txt, 22:4xZ). Each build ran day() twice and T3, the census (20 Jul), edition 1's rows and T4 again before it wrote: 0 differences, 0 faults. In both files S06 to S08 carry no flag and no empty value at any of the 1,440 minute ends (l0b_write_v1.py check: rows 53,280, names 9, coins 11).

### Edition 1's results (5 Oct 2026, runner jobs; every log in ${DATA_DRIVE}/judge_scratch/work_SHL/JOB<n>.log)

| Test | What runs | Result |
|---|---|---|
| T1 Edge cases | the 58 cases planted as real files in the readers' forms, read through day() at m or at() at m + s (code/prove_STREAM_HEALTH_v1.py 7d249df0a04c0705, job 6425) | T1 STREAM_HEALTH: 58 cases, 0 failing: PASS (2.0 s); E1 REFUSED by the changed file |
| Breaks | one rule's line replaced, recompiled in every pool worker by the initializer (job 6425) | all 11 caught: received_by_e (4 cases fail: E3, E26, E29, E41), down_at_threshold (7), alive_open (2), no_d1 (3), fires_own_silence (2: E31, E32), coin_gap_ge (1: E18), gdelt_lag0 (4), start_of_read (1: E56), no_file_rule (9), s05_counts_quiet (1: E58), heartbeat_whole_seconds (1: E36) |
| T2 Two readings | code/edges_check_v14.py --selftest with code/oracle_STREAM_HEALTH_v1.py da016612850620d1 (job 6425 on this card's draft 73d2b93d09ccf1b9; again in the workspace on this file) | SELFTEST: ALL EXPECTATIONS HOLD; EDGES STREAM_HEALTH: 58 cases, 5 settings: PASS |
| T3 Real days | 17 Sep and 20 Jul, every row of every setting, stream and minute against the independent recompute (work_SHL/drive_STREAM_HEALTH_day_v2.py 19ff052fbc9b9226, recompute(): the rules of part 3 written again, the arrivals read with numpy from the pack files and from the raw logs and GDELT lines, never through the readers or the producer) | 20 Jul (job 6426): 48,960 rows, 0 differences; 17 Sep (job 6427): 48,960 rows, 0 differences. The packs equal the raw files: BTC and the roster's last coin (JTO on 20 Jul, PENGU on 17 Sep), every coin stream, the pack's arrivals equal the raw local_timestamp column: 14 of 14 EQUAL each day |
| T3 catch test | two days with recorded outages, every row (job 6442) | 14 Jul: 48,960 rows, 0 differences; DOWN minutes: quotes 22, book_snapshot_25 22, derivative_ticker 28, liquidations 11 (12:46 to 12:56: past 924 s from 12:30:17), trades, book_ticker, hl, engine 0; S05 reached 4 at 7 minutes (3 at 15, 2 at 4, 1 at 2). 13 Jul: 48,960 rows, 0 differences; the engine DOWN 434 minutes (its heartbeat silent 06:29:22 for 6,540.6 s, 08:22:07 for 19,153.5 s, 13:52:32 for 534.3 s: 108 + 318 + 8 minute ends) and the fires DOWN at the same 434 by rule 8c, QUIET 263; every Tardis stream ALIVE all day; S05 2 at 434 minutes |
| T4 Stamps and empties | every row of T3 through stamp_rows | 48,960 rows stamped each day, 0 faults (17 Sep, 20 Jul, 14 Jul) |
| T5 Same bytes | day() twice in two processes | 20 Jul 79b4af87ea414d5a both runs (EQUAL); 17 Sep f2e1828875252c68 both runs (EQUAL) |
| T6 Levels | from T3 | DOWN minutes on the built days: 0 on 17 Sep and on 20 Jul (no stream down); QUIET minutes: liquidations 226 (17 Sep) and 478 (20 Jul), fires 263 and 553; gdelt empty NO_FILE all of 17 Sep (no GDELT file 8 to 17 Sep) |

**Built (layer 0B).** 20 Jul: ${DATA_DRIVE}/volat_l0b/20260720/STREAM_HEALTH.tsv.gz 89924925c896f3fb (text 4aad63c4eae99e63; 48,960 rows, 6 names, 11 coins: the 10 streams and MARKET; T5 verdict EQUAL; job 6426). 17 Sep: ${DATA_DRIVE}/volat_l0b/20260917/STREAM_HEALTH.tsv.gz fb57a76d9e55d8dd (text de401066b4945d8b; 48,960 rows; EQUAL; job 6427). The day() call: 51 to 60 s with 4 workers (every pack of D-1 and D read once). at(e) reads the same packs (a backtest call costs about a day() call); the live system keeps the arrivals in memory instead (STREAM_HEALTH_LIVE_SPEC_V1.md).

## 6. The measured silences and the PROPOSED thresholds (step 1 MEASURE, 5 Oct 2026 11:32 to 12:12 UTC)

Measured on every day the recording holds of 22 Jun to 20 Jul and 3 to 17 Sep (44 days): every row's arrival of every roster coin, from the readers' packs where they hold the day (packs_l0b: trades, liquidations and the Binance derivative ticker from 21 Jun, the book streams from 3 Jul, Hyperliquid from 13 Jun) and from the raw Tardis files otherwise; the engine's logs through VA/db/data_storage; GDELT through its reader. Tools (work_SHL): measure_silence_v1.py c4c16e961d114746, measure_silence_v2.py 4cdb79d1b088db60 (the engine's logs), combine_silence_v2.py e0363a7cb936c21d, analyze_silence_v3.py 437fdbac295e4dba; runner jobs 6310 to 6320, 6323, 6337. The register: registers/STREAM_SILENCE_V1.tsv fc1fa355c75985c9 (484 stream-days, 17,416 coin-days: per day the market-wide silences, the 10 longest with their times, the counts beyond each level; per coin its longest gap, where, and its 3 longest).

**How each threshold was chosen** (the rule, for the owner): per stream, each day's longest market-wide silence (every roster coin silent at once; across 00:00 the tail of D-1 plus the head of D); sorted; from the middle day of those above 0 s, walk up while each is at most twice the one before: the last is the longest normal silence, every longer one a candidate outage; then a day's longest silence at the same moments as a candidate outage of another stream of the same recorder (the Tardis streams together, the engine's two logs together) is a candidate outage too. PROPOSED down_s = the longest normal silence, whole seconds up.

| Stream | Days with rows | Longest normal silence | PROPOSED down_s | Candidate outages (start UTC, seconds) |
|---|---|---|---|---|
| trades | 44 | 15.361 s, 14 Jul 12:52:10 | 16 | 22 Jun 04:24:55, 78.3 |
| book_ticker | 44 | 15.357 s, 14 Jul 12:54:35 | 16 | 22 Jun 04:24:55, 78.0 |
| quotes | 44 | 56.066 s, 16 Sep 18:00:04 | 57 | 22 Jun 04:24:55, 345.2; 14 Jul 12:30:18, 1,075.0 |
| book_snapshot_25 | 44 | 56.066 s, 16 Sep 18:00:04 | 57 | the same two (Tardis builds both from the depth feed) |
| derivative_ticker | 44 | 15.390 s, 7 Jul 16:52:05 | 16 | 22 Jun 04:24:54, 79.1; 14 Jul 12:31:09, 678.8 |
| liquidations (USDT and USDC) | 44 | 923.9 s, 9 Jul 20:35:27 | 924 | 14 Jul 12:30:17, 1,572.1 (at the moments of the quotes, book and derivative outage) |
| hl_derivative_ticker | 44 | 5.1 s, 8 Jul 13:40:48 | 6 | 8 days, 11.6 to 154.8 s, 7 of them between 07:07 and 09:28 (the longest 13 Sep 08:36:27, 154.8) |
| gdelt | 24 | 900 s (one batch every 900 s; every batch held rows) | 900 | none; no file 22 Jun to 1 Jul and 8 to 17 Sep |
| engine (heartbeat) | 31 | 63.4 s, 10 Sep 20:08:45 | 64 | 3 Sep 17:14:38, 448.9; 8 Jul 17:02:14, 6,148.3; 13 Jul 08:22:07, 19,153.5; 15 Sep 14:44:37 to 16 Sep 10:50:24, 72,347.2 |
| fires (own silence) | 31 | 1,084.7 s, 6 Jul 17:08:43 (no heartbeat that day) | 1085 | 8 Jul 17:02:07, 6,157.9; 13 Jul 08:22:07, 19,156.7; 15 Sep 14:44 to 16 Sep 10:50, 72,381.4; 3 Sep 17:09:30, 760.2 (at the heartbeat's outage) |

- The USDC files change no threshold: USDT alone gives the same longest normal silence (923.9 s) and the same candidate outage.
- The 14 to 15 s silences of 7 Jul 16:52:05, 9 Jul 14:39:06 and 9 Sep 06:11:47 hit trades, book_ticker and the derivative ticker at the same moments (short Tardis gaps); those of 14 Jul 12:52:10 (trades) and 12:54:35 (book_ticker) fall inside the 14 Jul disturbance. All are inside the normal set by the rule; a threshold under 14 s would call them DOWN (for the owner).
- The engine's heartbeat log is feed_health_<D>.jsonl (one line each 3.4 s; 24,977 lines on 17 Sep): it shows the 16 Sep outage of ruling 11 from 15 Sep 14:44:37 to 16 Sep 10:50:24, three seconds before the first fire (10:50:27).
- No heartbeat file: 22 Jun to 2 Jul, 6 and 7 Jul; no fire list: 22 Jun to 3 Jul, 5 Jul.
- The coin gaps of S03 are the readers' levels; every coin's own longest gap per day is in the register (kind COIN) for OPEN-2 B.
- Status: PROPOSED. The JUDGE puts them to the owner; until his word they are the SETTINGS values, and an owner's number replaces them by a new SETTINGS edition.
