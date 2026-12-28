# team/FEED: the feed (the recorder) as a tool (ARCH_FEED_V3 79bfb3be, signed by the owner 22 Oct 12:32 Berlin), PAPER F258

Owner LIVE4. Reviewer LAB1 (every landing). Tester TEST1 (T1..T27 from V3 section 7, written without reading this code).
Build plan: BUILD_PLAN_FEED_V1.md. Names for testers: INTERFACE_FEED_V2.md. Status 22 Oct: B1-B7 built and unit-tested (LAB1 PASS B1-B6b;
B7 in review). Nothing here runs live yet: the OLD recorder (engine2_20260911, launcher e5b) records until the P2 switch. Next: B6 live smoke
(10 min, 3 coins, beside the old recorder), then TEST1's T1-T27 as a black box, then P1a shadow (the owner installs the plist).

## Design note (V3 section 1)
1. QUESTION: what did each chosen stream send, complete, proved, and when did we get it?
2. UNIT: one exchange message, or one event inside a batched message, is one row. One REST answer is one row.
3. KNOWN AT: known_at = our receive time (recv_wall_ns and recv_mono_ns). as_of = the exchange's event time. A REST-filled row is
   src=rest_fill: it was never seen live.
4. INPUTS: the streams of V3 section 3, each a registered block in code/feed_v2_blocks.py (a new stream = one block + its catalog rows);
   the settings as one canonical JSON in every manifest (roster file sha16, connection groups, poll rates, batch and fsync times, grace).
5. NOT IN IT: no derived value (no bar, no minute, no book beyond the exchange's messages), no alarm, no outcome. Those belong to the daily
   build (lab_days) and the live layer (team/LIVELAYER).

## Files
| file | what |
|---|---|
| code/feed_v2_blocks.py | one block per stream; exact decimals dec()/undec(); parse(stream, raw) -> rows |
| code/feed_v2_catalog.py | CATALOG_V1.tsv from the blocks; --check proves file = code (T23) |
| CATALOG_V1.tsv | every column of every stream: type, exchange field, meaning, unit, exact rule, dedupe key, known-at rule |
| code/feed_v2_segment.py | the live segment writer (Arrow IPC, batch 100 ms / 1 MB, fsync 1 s, never appends) |
| code/feed_v2_read.py | THE ONE READER (see call signatures below) |
| code/feed_v2_seal.py | the hourly sealer (exchange-time hour, cutoff H end + 60 s, late files, MANIFEST) |
| code/feed_v2_dedupe.py | the A/B merge (first arrival kept; twins, jitter, per-connection loss) |
| code/feed_v2_rest.py | the REST lane (one weight budget, priorities, 429/418), AggFill (48 h wall), DepthResync, gap_mark |
| code/feed_v2_recv.py | Connection (rotation, silent replace), Router (id proof, depth chain, overlap dedupe, lag samples), Writers (shed order + spool) |
| code/feed_v2_marks.py | the marks file (GAP FILLED PARTIAL UNFILLABLE RESYNC SHED SPOOL ROSTER DISK RAM RECONNECT) |
| code/feed_v2_wsreader.py | the old recorder's stdlib websocket client, byte-identical copy |
| code/feed_v2_main.py | THE ENTRY POINT: record and seal (lock, settings, health, alarms, guards, roster, sealer child, clock hook) |
| launchd/com.volat.feed_v2.plist, launchd/settings_prod.json | the LaunchAgent and its settings (the owner installs; not installed) |
| stops/BACKFILL_GATE.txt | RUN or PAUSE for SCOUT's HL backfill (INTERFACE_FEED_V2 row 16) |
| tests/test_feed_v2_*.py | LIVE4's units (planted, seconds). TEST1's tests live beside them as tests/test_T<n>_*.py: LIVE4 never edits a test_T*, TEST1 never reads code/ (LAB1 10:53:32Z) |

## The reader's call signatures (for LAB4, TEST1, the live layer)
- feed_v2_read.read_segment(path) -> (pyarrow.Table or None, {'batches': n, 'torn': bool}): every complete batch of one live file.
- feed_v2_read.live_parts(root, hour 'YYYYMMDDHH', stream) -> [paths in run order r1, r2, ...].
- feed_v2_read.read_live_hour(root, hour, stream) -> (Table or None, [(file, info)]): all parts of a stream and RECEIVE hour.
- feed_v2_read.read_sealed(root, day 'YYYYMMDD', stream, coins=None, columns=None, with_late=True) -> Table or None.
- root (production draft) = TP/forensics/_feed_ssd/feed_v2; streams = the block names in CATALOG_V1.tsv (aggTrade, trade, forceOrder, bookTicker, depth, markPrice,
  kline1m, openInterest, topLongShort, dvol, depthSnapshot).

## Process model
Receivers use THREADS (the old recorder's stdlib wsreader: socket + ssl), not asyncio (LAB1 10:53:32Z SHOULD).
DEVIATION FOR LAB1 (B7 v1): `record` runs every connection group in ONE process (threads) plus a sealer child at nice 10; V3 s5.2 says one
receiver process per connection group. Reason: one REST lane holds the one weight budget and serves fills and snapshots for every group;
splitting needs a pipe to the lane. Plan: T16 at 3x decides; if the queues grow, B7b splits the groups into child processes (each = Router +
Writers) and keeps the lane in the parent. The 1 GB RAM ceiling applies to the whole process meanwhile.

## Run
PY=/Library/Frameworks/Python.framework/Versions/3.11/bin/python3
- unit tests (seconds each): for t in blocks segment seal dedupe rest recv b6b b6c main; do $PY -B tests/test_feed_v2_$t.py; done
- catalog: $PY -B code/feed_v2_catalog.py --check CATALOG_V1.tsv
- record: $PY -B code/feed_v2_main.py record --settings <settings.json>   (stop: SIGTERM; prints 'down: <reason>', rc 0)
- seal one hour: $PY -B code/feed_v2_main.py seal --settings <settings.json> --hour YYYYMMDDHH [--streams aggTrade,trade]
- install (THE OWNER, at P1a, after LAB1's yes and lab_coins filled from LAYERS' list): mkdir -p <root>/logs; cp launchd/com.volat.feed_v2.plist
  ~/Library/LaunchAgents/; launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.volat.feed_v2.plist

## Venue limits the design keeps inside (V3 s5.4)
Binance: a connection lives 24 h; ping every 3 min, pong within 10 min; 10 incoming messages a second; 1,024 streams per connection; REST
2,400 weight a minute per IP (aggTrades weight 20, 1,000 a call, last 48 h only). Hyperliquid: 10 websocket connections, 1,000 subscriptions,
2,000 messages a minute per IP; REST 1,200 weight a minute. Bybit allLiquidation: one topic per symbol, 500 ms, p = bankruptcy price.

## Checklist (research-tool-design)
- [x] design note  - [x] own folder  - [x] catalog from code (B1)  - [x] one writer (flock) / one reader (B2, B3, B7)  - [x] same sha16 per seal (B3)
- [x] unit tests B1-B7 with mutants  - [ ] memory and load (B8: T16, T17, T27)  - [ ] honest MEM_MB per job  - [ ] LAB1 review per landing  - [ ] TEST1 PASS
