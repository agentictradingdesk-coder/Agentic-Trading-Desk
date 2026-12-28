# STREAM_HEALTH: the card (edition 1)

Producer STREAM_HEALTH: is each stream alive at each minute end and at any moment. 5 settings over 10 streams. Package SHL of the JUDGE lane, 5 Oct 2026, PAPER F258, on the owner's order of 5 Oct 2026 11:0xZ , the JUDGE's recommendation he agreed: (1) a market-level silence rule, the threshold measured on the days we have and put to the owner before it is used; (2) one place that shows whenever ANY stream is down, for the backtest and for live trading. Status: defined, built, tested (part 5: T1 58 of 58, 11 of 11 breaks caught, T2 PASS, T3 0 differences on 17 Sep, 20 Jul and the catch days 14 and 13 Jul, T4 0 faults, T5 equal), 17 Sep and 20 Jul built in layer 0B; every threshold PROPOSED until the owner's word (part 6). Files: code/prod_STREAM_HEALTH_v1.py 5cb06f2907a8bf59, code/oracle_STREAM_HEALTH_v1.py da016612850620d1, code/prove_STREAM_HEALTH_v1.py 7d249df0a04c0705, registers/SETTINGS_STREAM_HEALTH_V1.tsv d493f59653eea036, registers/EDGES_STREAM_HEALTH_V1.tsv f3d293fe72e96c7b, registers/STREAM_SILENCE_V1.tsv fc1fa355c75985c9.

## 1. Purpose and meaning

**What it is.** For each stream the programme reads, at a moment e: is it alive (a row arrived within the last minute), quiet (no row, but not longer than the stream's normal longest silence) or down (silent longer than that); how many seconds since its last row anywhere; for a continuous coin stream, how many roster coins are silent beyond their own normal gap and which; and, for the market, how many streams are down. A row counts at e when it arrived (local_timestamp, the arrival at Tardis) at or before e: what a live system would know at e.

**What it is used for.** Two uses, the same rule. (1) Backtest: every producer that reads a stream marks a value stale at a minute when STREAM_HEALTH says its stream is DOWN there (the agreed rule 1; the producers' own editions apply it, read from this producer's rows), so a dead feed never reads as a calm market. It closes the two holes of the event streams: the liquidations (a dead feed with live trades gives A1 a 0 with stale 0) and the engine's fire list (no fire looks like an engine down: 16 Sep, ruling 11). (2) Live trading: the same rule at every second through at(e), the strip on the chart (the UI rider), and the decision to trade made without a DOWN stream (STREAM_HEALTH_LIVE_SPEC_V1.md).

**How to read it.**
- ALIVE: a row arrived in the last alive_s seconds (60 s; GDELT 900 s, one batch).
- QUIET: no row in that span, and the silence is not longer than the stream's DOWN threshold. Normal for the event streams (liquidations, fires): minutes with no liquidation and no fire happen every day.
- DOWN: silent longer than the threshold: longer than any normal silence of the measured days. A value read from that stream at that minute is not to be trusted as "nothing happened".
- Empty: the recording holds no file of the stream for D (NO_FILE), or no roster (NO_ROSTER); not the same as DOWN. Never read empty as ALIVE.
- S02 rises second by second while the stream is silent and drops to near 0 when a row arrives. For GDELT it rises to about 900 s between batches by design.
- A coin's own silence (S03, S04) is the per-coin stale rule the stream's readers already use (trades 60 s, book top 30 s, book depth 15 s, Binance derivative ticker 61 s, Hyperliquid 261.3 s); S03 counts the coins the producers would mark stale.
- Thin: a stream is decided from all roster coins together; a stream with few rows (the liquidations of a calm day) is QUIET for long stretches and can only be called DOWN after its normal longest silence, which is minutes long.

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

Beside, switched off: S01.own_silence_off for the fires stream (rule 8): the fire list decided by its own silence alone.

The scale and the limits: the measured silences are part 6 (STREAM_SILENCE_V1.tsv); the counts of DOWN minutes on the built days are filled by the test run (T6).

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

- Beside, switched off: S01.own_silence_off (fires only).
- Empty reasons: NO_ROSTER, NO_FILE, NO_ROW.
- Flags: NO_FILE, NO_ROSTER, NO_HEARTBEAT.
- NO_FILE as a flag names a coin with no file of D (on S03 and S04: left out of the count) or a stream with no file of D (on S05: left out of the count); NO_ROSTER on S05 names a coin stream left out because the week has no roster; NO_HEARTBEAT on the fires S01 says the engine's heartbeat log has no file of D, so the fire list was decided by its own silence (rule 8c).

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

**Open choices** (the recommended one first):
- OPEN-1 What is a row: A every row that arrived (recommended: liveness is the stream sending; a bad row still proves the connection); B only good rows.
- OPEN-2 The coin level of S03: A the stream's one level, the producers' own stale rule (recommended: S03 then counts exactly the coins the producers mark stale); B each coin's own longest normal gap, measured per coin (STREAM_SILENCE_V1.tsv kind COIN holds every coin's longest gap per day).
- OPEN-3 The heartbeat log: A read here until a step-0 reader of feed_health is built (recommended for this edition, so that an engine down is caught now); B wait for the reader.
- OPEN-4 The fire list's DOWN: A by the engine's heartbeat (recommended: on 16 Sep the heartbeat and the fire list were both silent from 15 Sep 14:44 to 10:50, while on a normal day the fire list is silent up to minutes with the engine alive); B by the fire list's own silence (beside, switched off).
- OPEN-5 GDELT's arrival: A the stamp + 15 min (Z2's rule, recommended); B the stamp + 30 min (Z2's V-LAG30 beside).

## 4. Edge cases

Each case is a small planted input and its exact answer (the plant grammar: code/oracle_STREAM_HEALTH_v1.py, its docstring). D = 17 Sep 2026; m = 12:00:00 unless the plant says m:; times are seconds from m (a row's arrival); the roster BTC and ETH unless said. A stream or coin with planted rows has its files of D-1 and D; any other has none. The coin column of the data file holds the stream id. Thresholds as in SETTINGS (part 6): trades, book_ticker, derivative_ticker 16 s; quotes, book_snapshot_25 57 s; liquidations 924 s; hl_derivative_ticker 6 s; gdelt 900 s; engine 64 s; fires 1,085 s; alive_s 60 s (gdelt 900 s); coin gaps trades 60, book top 30, book depth 15, derivative 61.0, Hyperliquid 261.3 s.

The input cases every producer writes (N1 to N8 of the skill) are here by their content: N1 the input empty (E16 NO_FILE, E17 NO_ROSTER, E14 and E15 NO_ROW); N2 the input 0 (E42: a quiet stream is QUIET, not DOWN); N3 each threshold just under, at and beyond (E4, E5, E6 to E9, E18, E19, E27, E28, E35, E36, E45, E46, E53, E48); N4 across 00:00 (E13, E14, E15, E29, E54); N5 the read at a moment (E23 to E25); N6 too little history (E14, E15, E22); N7 a market input with coins unseen (E21, E22, E49); N8 a row arriving after e (E2).

| Case | Edge | Planted | Stream | Expected |
|---|---|---|---|---|
| E1 | a changed file: every setting refused, nothing written | rows:trades:BTC:-5; file:trades:BTC:D:changed | trades | S01 REFUSED, S02 REFUSED, S03 REFUSED, S04 REFUSED, S05 REFUSED |
| E2 | a row arriving after m never counts at m | rows:trades:BTC:-20,5 | trades | S01 DOWN, S02 20 |
| E3 | a row arriving exactly at m | rows:trades:BTC:0 | trades | S01 ALIVE, S02 0 |
| E4 | silent exactly the threshold: not beyond | rows:trades:BTC:-16 | trades | S01 ALIVE, S02 16 |
| E5 | silent just beyond the threshold | rows:trades:BTC:-16.000001 | trades | S01 DOWN, S02 16.000001 |
| E6 | the alive span closed at e - 60 s | rows:liquidations:BTC:-60 | liquidations | S01 ALIVE, S02 60 |
| E7 | just outside the alive span: quiet | rows:liquidations:BTC:-60.5 | liquidations | S01 QUIET, S02 60.5 |
| E8 | the event stream exactly at its threshold: quiet | rows:liquidations:BTC:-924 | liquidations | S01 QUIET, S02 924 |
| E9 | the event stream beyond its threshold: down | rows:liquidations:BTC:-924.5 | liquidations | S01 DOWN, S02 924.5 |
| E10 | one coin silent, another recent: the market-wide last row decides | rows:liquidations:BTC:-3000; rows:liquidations:ETH:-30 | liquidations | S01 ALIVE, S02 30 |
| E11 | every coin silent beyond the threshold | rows:liquidations:BTC:-2000; rows:liquidations:ETH:-1000 | liquidations | S01 DOWN, S02 1000 |
| E12 | a coin off the roster is never read | rows:liquidations:SOL:-10; rows:liquidations:BTC:-1000 | liquidations | S01 DOWN, S02 1000 |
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
| E28 | GDELT: two batches missing | rows:gdelt:-2700 | gdelt | S01 DOWN, S02 1800 |
| E29 | GDELT across 00:00: the 23:45 batch of D-1 | m:00:00; rows:gdelt:-900 | gdelt | S01 ALIVE, S02 0 |
| E30 | fires: a fire within 60 s proves the engine alive | rows:fires:-30; rows:engine:-1 | fires | S01 ALIVE, S02 30; beside S01.own_silence_off ALIVE |
| E31 | fires: no fire for 2,000 s, the heartbeat alive: quiet | rows:fires:-2000; rows:engine:-1 | fires | S01 QUIET, S02 2000; beside S01.own_silence_off DOWN |
| E32 | fires: the heartbeat down | rows:fires:-100; rows:engine:-100 | fires | S01 DOWN; beside S01.own_silence_off QUIET |
| E33 | fires: no heartbeat file, its own silence beyond its threshold | rows:fires:-2000 | fires | S01 DOWN; flags S01 NO_HEARTBEAT; beside S01.own_silence_off DOWN |
| E34 | fires: no heartbeat file, its own silence within | rows:fires:-500 | fires | S01 QUIET; flags S01 NO_HEARTBEAT; beside S01.own_silence_off QUIET |
| E35 | the heartbeat exactly at its threshold | rows:engine:-64 | engine | S01 QUIET, S02 64 |
| E36 | the heartbeat beyond its threshold | rows:engine:-64.1 | engine | S01 DOWN, S02 64.1 |
| E37 | S05: two streams down | rows:trades:BTC:-100; rows:liquidations:BTC:-1000; rows:engine:-1 | MARKET | S05 2; flags S05 NO_FILE:book_ticker, NO_FILE:quotes, NO_FILE:book_snapshot_25, NO_FILE:derivative_ticker, NO_FILE:hl_derivative_ticker, NO_FILE:gdelt, NO_FILE:fires |
| E38 | S05: none down | rows:engine:-1 | MARKET | S05 0; flags S05 NO_FILE:trades, NO_FILE:book_ticker, NO_FILE:quotes, NO_FILE:book_snapshot_25, NO_FILE:derivative_ticker, NO_FILE:liquidations, NO_FILE:hl_derivative_ticker, NO_FILE:gdelt, NO_FILE:fires |
| E39 | a part day: the rows stop 2 hours before m | every:trades:BTC:-43200:-7200:10 | trades | S01 DOWN, S02 7200, S03 1, S04 BTC; flags S03 NO_FILE:ETH; S04 NO_FILE:ETH |
| E40 | a stream dead 3 hours, read inside the outage | m:10:00; every:trades:BTC:-36000:-7200:10; every:trades:BTC:3600:7200:10 | trades | S01 DOWN, S02 7200 |
| E41 | one coin dead, the stream alive | every:trades:BTC:-3600:0:1; rows:trades:ETH:-3000 | trades | S01 ALIVE, S02 0, S03 1, S04 ETH |
| E42 | a live quiet stream | rows:liquidations:BTC:-500 | liquidations | S01 QUIET, S02 500 |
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
| E56 | the start of the read: a D-1 file with no row, an event stream at 00:00:30 | m:00:00; rows:liquidations:BTC:40; file:liquidations:BTC:D-1:empty (read at m + 30 s) | liquidations | S01 DOWN, S02 empty NO_ROW |
| E57 | the start of the read: no D-1 file, an event stream at 00:00:30 | m:00:00; rows:liquidations:BTC:40; file:liquidations:BTC:D-1:missing (read at m + 30 s) | liquidations | S01 QUIET, S02 empty NO_ROW |
| E58 | S05 counts DOWN only, never QUIET | rows:liquidations:BTC:-500; rows:engine:-1 | MARKET | S05 0; flags S05 NO_FILE:trades, NO_FILE:book_ticker, NO_FILE:quotes, NO_FILE:book_snapshot_25, NO_FILE:derivative_ticker, NO_FILE:hl_derivative_ticker, NO_FILE:gdelt, NO_FILE:fires |

## 5. Test cases and their results (5 Oct 2026, runner jobs; every log in ${DATA_DRIVE}/judge_scratch/work_SHL/JOB<n>.log)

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
