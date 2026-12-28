# feed_hl_v1: the Hyperliquid recorder (LIVE4, 23 Oct 2026; P1b). Built to TOOL_DESIGN_V2 ("research-tool-design"), the owner 06:11Z.
Owner seat: LIVE4. Reviewer: LAB1 (feed code reviewer); TEST1 (black-box tests).

## 1. Design note
1. QUESTION: what did Hyperliquid publish, second by second, for the coins we follow (fills, funding/OI/mark, top 20 book levels)?
2. UNIT: one row = one published message item: one fill (hl_trade), one asset-context push (hl_ctx), one book snapshot (hl_book).
3. KNOWN AT: recv_wall_ns, our receive time of the frame (every row). A row is visible to readers only once an fsync line declares its
   batch (feed_v2_read.follow_declared), and the 4th fsync column caps the watermark below anything still held (F4). hl_ctx has no
   exchange time: its T is our receive ms (named in the catalog).
4. INPUTS: wss://api.hyperliquid.xyz/ws (trades, activeAssetCtx, l2Book per coin); the coin list = feed roster (settings_prod symbols)
   mapped to Hyperliquid names via its meta (POST /info {"type":"meta"}), else the last saved list state/hl_coins.json.
   SETTINGS: settings_prod.json (root, batch_s, batch_bytes, fsync_s); PING_S 30, SILENT_S 60, HEALTH_S 60 in the code.
5. NOT IN IT: no derived value (no bar, minute, imbalance, liquidation flag), no alarm, no outcome; no Binance stream; no write outside
   the record root; no live liquidation flag (Hyperliquid publishes none: both fill addresses are kept for a later, carded rule).

## 2. Folder and format (where this differs from TOOL_DESIGN_V2, and why)
- Lives in team/FEED/code beside the Binance recorder, not in team/RESEARCH/tools/: it is part of the recorder (same blocks registry,
  writer, reader, sealer, catalog). Its values are RAW exchange data, written by the recorder's one writer (live Arrow segments + fsync log,
  sealed hourly to Parquet), read by the recorder's one reader (feed_v2_read). lab3's one format is for the lab's derived values; a build
  that turns these raw rows into lab values (the reader for the daily build) is a tool in its own folder with lab3 output.
- CATALOG: team/FEED/CATALOG_V1.tsv, generated from feed_v2_blocks (+81 rows: hl_trade, hl_ctx, hl_book); a test keeps code = catalog.
- Exact numbers: every price and size as a decimal mantissa + power of ten; Hyperliquid's 24 h volumes (20+ digits) as the exact text.
- Generated once: the record is append-only (open 'x'); a sealed hour is never rewritten (T22 determinism of the seal).

## 3. Tests (team/FEED/tests/test_feed_hl_v1.py, seconds, no network) and proofs
mapping and meta fallback; the three channels parsed exactly; hl_ctx stamped with receive ms; bad items and other channels counted,
never fatal; the int64 guard; its own id-state file (never the Binance feed's last_ids.json); each stream sealed and read back.
Mutants KILLED: ctx stamp, id-state file, int64 guard. Live smoke 70 s (test root): 72 coins, 0 parse errors, 0 drops, RSS 159 MB.
Owed before production: a 24 h shadow (RSS flat, reconnect marks), the external check of each raw value (section 4).

## 4. Metric cards (the owner 05:30Z, point 6): before any value is USED
Each raw value gets a card by METRIC_REVIEW_METHOD_V1 (layer raw): definition, computation (our row = the frame text, exact), meaning
and an external check (Tardis hyperliquid files of the same day, and Hyperliquid REST: fundingHistory, candleSnapshot, recentTrades).

## Checklist
- [x] design note (question, unit, known-at, inputs and settings, NOT in it)
- [x] catalog rows for every value (generated, tested equal)
- [x] tests: parse, stamps, guards, own state file, seal read-back; mutants
- [ ] memory: 24 h shadow with RSS flat (owed)
- [ ] external check per value (cards, owed before use)
- [ ] reviewed by LAB1; board line; journal
