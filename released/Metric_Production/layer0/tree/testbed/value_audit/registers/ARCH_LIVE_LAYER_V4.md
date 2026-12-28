# THE LIVE LAYER: the architecture document (edition 4)

Edition 4 = edition 3 (registers/ARCH_LIVE_LAYER_V3.md 6e1181aeeaf89e00, kept) with ONE new section, 15. THE FEED (ARCH, 9 Oct 2026, the owner's order): what must change in the recorder for it to be flawless, and the daily proof against Tardis that lets us drop it. Edition 3's text follows unchanged, then section 15. The design of the live engine itself: work_ARCH/ARCH_LIVE_V4.md and LIVE_SIZING_V1.md (ARCH).

## Edition 3's title
# THE LIVE LAYER: the architecture document (edition 3)

LIVE4 for the owner and the JUDGE, 8 Oct 2026, 07:5xZ. PAPER F258. Edition 3 = edition 2 (registers/ARCH_LIVE_LAYER_V2.md 339d91b4e65fed62) with TWO sections added at the end: 13, HEALTH live (goal 4, step 2: the design before code) and 14, paper trading in the live layer (goal 8, step 3: the design before code). Sections 0 to 12 and appendix A are edition 2's word for word; their numbers are of 8 Oct to 05:05Z. Today's compute table: work_LIVE4/compute/COMPUTE_20261008_*Z.tsv (step 1).

EDITION 2 FOLLOWS.

LIVE4 for the owner. PAPER F258. Edition 2 = edition 1 (registers/ARCH_LIVE_LAYER_V1.md, written 10 minutes before, never used) with its wording fixed: the variants' meaning, each producer's newest card and architecture document (REGISTER.tsv editions.inforce), one quote's source. No number changed. The owner's ask):

What this file is: what runs live today, how it is built, how fast it is, how it is proven equal to the backtest, and how to make it faster. Every number names its source (section 12). Each producer's own definition stays in its card and its architecture document (registers/CARD_<P>_V<n>.md, registers/ARCH_<P>_V<n>.md); this file points to them and never defines a metric again. Times are UTC. Paths: code/ and registers/ are testbed/value_audit/ of the repo (${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/); work_LIVE4/ is ${DATA_DRIVE}/judge_scratch/work_LIVE4/; the live home is ${DATA_DRIVE}/volat_live_l0b/.

**Words used here**
- Producer: one piece of code that computes one family of metrics (for example C6, BTC's motion). 62 are in the register; 48 run live.
- Setting: one metric of a producer (S01, S02, ...). A variant (a name with a dot, for example S01.quotes_off or S01.all_modes_off) is the same metric under another choice (another source, another list), switched off, kept beside for checks.
- Row: one value of one setting, for one coin or the market, at one moment, with its stamps: as_of (the moment it describes) and known_at (the moment it was known).
- The journal: the recorder's files on the Mac's internal disk.
- The backtest code: each producer's own day() function, the one the day builds run. The live layer calls the same functions.
- Tie: the live rows compared cell by cell (value, known_at, stale, empty reason, flags) with the rows the backtest code makes from the same data. 0 differences = exact.
- Replay: a recorded day fed minute by minute as if it were live (the driver's livesim mode).
- Kept state: the driver keeps a producer's running data from one minute to the next instead of rebuilding the day each minute; the values still come from the producer's own functions, and the rows are tied again.
- The register: registers/PRODUCER_EDITIONS.tsv, the edition in force of each producer.
- A fire: one exhaustion trigger of the engine's CUSUM, on one coin, at one moment, in one window (20 s base, 30 s or 40 s).

## 0. The answer

- **Recorder:** running on edition e2 since 7 Oct 18:38:06Z, 80 roster coins, the journal written to disk every 1 s.
- **Live layer:** 48 of 62 producers computed every minute of 8 Oct. Real time since 03:21:49Z (the day was restarted at 01:47:20Z on driver v70 and computed 00:00 to 03:21 first). 0 minutes missed, 0 producers failed, 2,268 of 2,268 hourly reader checks equal (to 04:59Z).
- **Exact:** each of the 48 gave 0 differences against its own backtest code on the replay of 4 Oct. The live day 8 Oct itself is compared in the night (after 9 Oct 00:30Z).
- **Speed, quiet Mac (03:22 to 03:59Z):** all rows of a minute ready 8.7 s after the minute ends (p50), 9.7 s (p99). Of that: 1.8 s waiting for the recorder's last rows, 0.3 s for its flush, 1.7 s reading, 5.8 s computing the 48 (medians; they do not add up exactly).
- **Speed while days are built (from 04:00Z; the owner, 06:36 Berlin: building days comes first):** 13.7 s p50, 31.2 s p99.
- **The plan's bar** (LIVE_PLAN_V1 section 5: every row within 5 s of the minute end, p99): not met yet.
- **Fires:** the engine fires its exhaustion CUSUM triggers (20 s, 30 s and 40 s windows) in real time. All 113 fires of 8 Oct to 04:31Z are in the live layer (SIDE), 0 missing. But each fire's rows wait for the minute to end: 15.9 s to 99.5 s, median 53.7 s (63 fires since 03:22Z). The fix is in section 10.1.
- **Not live (14):** TRUTH (7 producers), LEVELS, FIFTHS, HEALTH, WORDS, COIN_C2, Z2, D5. Why: section 11.

## 1. The goal and the clocks

The owner): And:

Three steps:

| Step | When | What runs live | Today |
|---|---|---|---|
| 1 | now | every producer on the backtest's own clock (most 1 minute; A1, B1, C1, C12, D1, D4 on 5 s steps; A2, C3 on 30 s marks; 12 producers at each fire), computed right after each minute, equal to the backtest | running: 48 of 62 |
| 2 | after the data analysis | everything every N seconds, N = the time to compute everything plus a margin (the owner's example: 9 s + 10 s) | the minute takes 8.7 s p50 quiet, so N of about 20 s is in reach; section 10.8 |
| 3 | when the strategies are known | the metrics the strategies use, in ms, with top priority, always available; the rest switched off | section 10.9 |

The rule of time (the work order's law): a value is used at time T only when its as_of and its known_at are both at or before T. So at a fire the live layer must hold, the moment the fire comes:
- for each clock metric, its newest row at or before the fire (the backtest copies the row of the minute end: registers/CARD_TRUTH_COPIES_V9.md lines 60 to 63);
- for each fire metric, its row for that fire (SIDE, Y3, Y2, COIN_C5, COIN_C10, BOOKLEAN, the 5 SHAPE producers; Y1's rows come later by definition: they grade what happened after the fire).

Note: many cards also define a read at the fire's own second (each producer's at(e), "the same function as day()"). The built days hold the minute rows, and the truth tables copy the minute rows. Step 2 (every N seconds) would use at(e) at each N-second mark: the same definition read at more moments, so the backtest can be rebuilt at the same moments and compared.

## 2. The pieces, end to end

```
Binance futures, Hyperliquid, Deribit (websockets and REST)
   |
THE RECORDER (one process: feed_live3_e1 + raw_journal_live4_e2 + book_door_live3_e1) ---- THE ENGINE (burst_shadow.py, same process)
   |  journal files written every 1 s, internal disk                                         |  CUSUM triggers (layer2_trigger.py)
   v                                                                                          v
forensics/_feed_ssd/journal_feed/<venue>/<stream>_<COIN>_<YYYY-MM-DD>.csv.gz          db/data_storage/layer2_fires_<D>.jsonl
   |                                                                                          |
THE LIVE READERS: only the new rows, through each producer's own reader, cut by arrival      |
   |                                                                                          |
THE LIVE DRIVER (live_driver_v70 for 8 Oct, v72 from 9 Oct): one loop a minute <--------------+
   |  wait for the proof, read, then each producer's own function in stage order
   v
volat_live_l0b/<D>/<P>_0_1440.tsv (rows)   TIMING_<D>_0_1440.tsv (ms)   CHECK_<D>.tsv (reader checks)   sealed at 00:00Z
   |                                  \
the UI's Live tab (u2_read)            each night: the same day built by the backtest code from the same journal, compared cell by cell
```

## 3. The recorder (the feed)

- **Edition e2:** engine2_20260911/code/feed/: feed_live3_e1 6578f4403595ecbe, raw_journal_live4_e2 17d2a70320428bce (the journal child; one change from e1: it writes to disk every 1 s, Child.FLUSH_S = 1.0), book_door_live3_e1 9752648d7c61bb9e. Started by start_feed_live4_e2.sh 909faf68ff67996f with FEED_BOOK25_MAX=5.
- **Restarted** 7 Oct 18:38:06Z (job 9409, the owner's YES 18:30Z): stop then start, 5 s seam, 37 connections (14 book ticker, 16 depth diff of 5 coins each, the rest). The edition before held 2,372 MB; e2's journal child: 1,322 MB at its peak so far (health file, 8 Oct).
- **The journal:** forensics/_feed_ssd/journal_feed (the internal disk). 8 Oct holds, Binance futures: trades, aggregated trades, book_diff (the depth diffs that rebuild the 25-level book), quotes (Binance's book ticker: best bid and ask), derivative_ticker (mark, index, funding), open_interest, klines_1m, top_long_short (80 files each) and liquidations (623 files: every contract); Hyperliquid derivative_ticker (71 coins); Deribit DVOL (BTC, ETH).
- **The engine** (burst_shadow.py 4665355a16d86daf) runs inside the recorder process (the launcher starts it from the engine folder). It feeds the CUSUM triggers and writes every fire to db/data_storage/layer2_fires_<D>.jsonl the moment it fires (section 6).
- **The roster:** 80 coins (knowledge/roster). From Monday 12 Oct a new list each week: section 5.6.
- **Checks:** the recorder's fast-loop runs on 7 Oct were checked by checker_live3_v3 53aa303921718321 (book gaps, books out of sync, crossed books, top 25 levels, trade and aggregate id gaps): run 5 (the 1 s flush edition, 15 minutes) CLEAN, every count 0. The daily check of a whole day (the work order's A4: the checker on the whole day plus the compare with Tardis) has not run yet: 8 Oct is the first whole day on e2, and the Tardis files from 7 Oct on are not pulled yet (FOR JUDGE, open).

## 4. Reading the journal live

- **The same readers as the backtest.** Each producer reads its data only through its own reader (code/prod_reader_*.py), the same code the day builds use. Live, the driver hands each reader's own build function only the new rows (a chunk) and joins the chunk to the day so far by rules written per reader (live_driver_v72.py, section EDITION 3: trades, liquidations, derivative ticker, Hyperliquid, book ticker, quotes). Proven before use: job 8811, the 4 Oct journal read minute by minute, 2,205 EQUAL, 0 DIFFER (7 readers at 7 points, 45 coins).
- **The cut by arrival.** At the minute end T a producer sees only the rows received at or before T (our arrival stamp), never a later row, the same rule as the backtest.
- **The proof wait (edition 57) and the flush pass (edition 70).** The minute T is read at T + 0.3 s. First the proof: BTC's and ETH's trades, book ticker and quotes files each hold a row received after T, so every row received by T has reached the recorder. Then the recorder's next write to disk is detected (BTCUSDT's and ETHUSDT's derivative ticker files both grow), plus 0.1 s. Then every coin is read again. Rows received by T but read after the cut are counted (MISSED): 0 every minute since edition 70 (edition 68 left 0 to 148 rows a minute to the next minute: job 9525).
- **The read ahead (edition 58).** At T + 45 s every stream is read on to the rows on disk, so the read at the next minute end holds only the last seconds (job 9498: reading took 1,400 ms of a 5,614 ms minute before it).
- **The book window (edition 28).** The live book ticker and quotes keep the last 1,800 s in memory (LIVE4_KEEP_BOOK_S), the 25-level book its own window; the days before come from the store.
- **The days before: the store by arrival.** Each night at 00:02Z the closed day D-1 is cut by arrival time, as Tardis cuts its day files (code/live_store_arrival_v1.py 827878e75f57f7e9: a row received after 00:00 goes to the next day's file through a spill folder). Producers that read D-1 (24 hours back, 15 days for A6) read that store (work_LIVE4/store_a) and packs built once from it (work_LIVE4/b1/m2/packs).
- **The hourly reader check.** Every hour the driver compares each live pack with the reader's own build of the whole file so far: CHECK_<D>.tsv. 8 Oct: 2,268 of 2,268 EQUAL (trades, liquidations v6 and v7, book ticker, quotes, derivative ticker, Hyperliquid).

## 5. The live driver and the day

### 5.1 The files
- code/live_driver_v70.py c6fa48968d5b4f08 runs 8 Oct. code/live_driver_v72.py bc0f1c93960fb83d runs from 9 Oct (v70 + groups (v71) + STREAM_HEALTH's kept state). The editions and what each added: appendix A.
- The 48 producers of a day: work_LIVE4/live/NAMES_<D>_v<n>.txt (the highest n at the day's start): NAMES_20261008_v7.txt and NAMES_20261009_v2.txt, both 0a04e6eca8211894.

### 5.2 The start of a day (work_LIVE4/live/day_waiter_v13.sh d19422b04415fbb0)
Started by a runner job the evening before; it waits for 00:02Z of D, then:
1. STEP 1: the store of D-1 from the closed journal, three lanes side by side (trades, liquidations, book ticker; quotes and the 25-level rows for half the roster plus the derivative ticker; the other half plus Hyperliquid).
2. STEP 1b: the store by arrival of D-1 (section 4).
3. STEP 2a: the memory guard: it starts only when the Mac has 30,000 MB free (board.json), else it waits, up to 03:00Z.
4. STEP 2: the live day D, detached from the runner (setsid), with its stop file work_LIVE4/live/STOP_LIVE_<D>. It checks the sha16 of 32 files before it starts ("pins 32 of 32").
- 9 Oct: job 9541 waits on day_waiter_v13 (driver v72).

### 5.3 Inside the driver
- **At the start:** it reads the register once (8 Oct: PRODUCER_EDITIONS.tsv 0c2b995f46234c50), loads each producer's edition in force and refuses any file whose sha16 moved, and checks that every producer's inputs are in the list. A day started late computes every minute from 00:00 first, then runs in real time (8 Oct: caught up at minute 202, 03:21:49Z, after 5,668 s).
- **Each minute T:** wait for the proof (section 4), read the new rows, then each producer in stage order (an input before its readers): its own function for that one minute, or its kept state (section 5.4). The rows are written at once and flushed, with one TIMING row per producer (ms, rows, coins, lag ms) and per stage (PROOF, FLUSH, INGEST, LATE, PREREAD, MISSED).
- **A failing producer never stops the others:** its error goes to FAILED_<D>.tsv, its readers are left out with the reason. 8 Oct: no FAILED file.
- **At the day's end:** the day is sealed (SEALED file); the next day reads D-1 from it (Y1 finishes the fires of the day's last minutes in the next day's CARRY_Y1_<D-1>.tsv).
- **One process, 2 workers.** Peak memory 28,347 MB on 8 Oct (driver v70).

### 5.4 Kept state
Some producers' day() rebuild the whole day so far at each call (a minute at 23:00 would re-read 23 hours). The driver keeps their running data between minutes; the values still come from the producer's own functions (each helper imports the edition in force and checks its sha16), and each was tied again.

| Producer | Helper | What is kept |
|---|---|---|
| C1 | live_keep_C1_v1.py 2162c3c8238769d1 | each coin's tops (best bid and ask at each moment) |
| C3 | live_keep_C3_v1.py dd9ab1521cff8648 | each coin's price line, thinned |
| C4 | live_keep_C4_v1.py 43d1da032f75e0bf | each coin's per-second samples |
| C7 | live_keep_C7_v1.py 5f690f78020397c9 | C4's per-second samples, shared |
| C6 | live_keep_C6_v2.py 06b9a4890a98c991 | BTC's state built before the loop |
| B1 | live_keep_B1_v2.py 8c4c312dcbc18cd0 | each coin's trade tape (7 Oct test: 332 ms at 00:00 grew to 1,349 ms by 15:00 without it) |
| B2 | live_keep_B2_v1.py 208368adfb165372 | each coin's trade tape (152 ms grew to 598 ms) |
| B3 | live_keep_B3_v1.py 542ad239b35b9056 | each coin's trade tape (164 ms grew to 800 ms) |
| C13 | live_keep_C13_v1.py bd077987351c9ce5 | each coin's trades of D-1 and D |
| NAUTILUS | live_keep_NAUTILUS_v1.py 2c87f8dad5bfde11 | each coin's candles and indicator chain |
| STREAM_HEALTH | live_keep_STREAM_HEALTH_v1.py 6d665854004dca2d | D-1's part (from 9 Oct; job 9540: 1,163 ms to 239 ms a minute, the rows byte for byte the same) |

Other producers carry their own chains minute to minute through their own step functions (A6, C10, C11, E1, D2, D3, C9).

### 5.5 Groups: several processes (built, not used yet)
Driver v71 (41398253f4854ae9) lets several processes share one live day, each with its own producers; a group must hold every input its producers need, else it is refused. Tested: three groups gave the same rows as one process for all 48 (job 9534; 43 byte for byte, the other 5 tied to their day: job 9535). Waiting for the owner's choice: 1, 2 or 3 live processes (work_LIVE4/live/day_waiter_v14_draft.sh ad19c440b8601bef).

### 5.6 The weekly coin list (the recorder and the live layer)
The rule (LIVE_PLAN_V1 section 3.2): record this week's top 80 by market cap plus last week's list, never dropping a coin unless it is delisted. work_LIVE4/roster/list_waiter_v2.sh dcc135052a1a4afb (job 9538) runs every Sunday from 18:00Z: code roster_rule_v1.py fd3fdf659257bd0c (--top 80 --vol-top 100000 --pool 250), then list_union_v1.py da498093d23e7689 (adds the kept coins, names the delisted ones, checks), then knowledge/roster/ROSTER_<Monday>.csv and a receipt; 3 tries. First landing: Sunday 11 Oct, for Monday 12 Oct.

### 5.7 Where the rows go and who reads them
- volat_live_l0b/<D>/<P>_0_1440.tsv: one file per producer and day, the built-day format (name, coin, as_of_us, value, known_at_us, stale, empty_reason, flags).
- volat_live_l0b/TIMING_<D>_0_1440.tsv, CHECK_<D>.tsv; later SEALED_<D>.txt.
- The UI's Live tab (landed 7 Oct 14:27Z, job 9147) reads them through u2_read, the UI's one reader; its check: 538,956 of 538,956 chart values equal to their file rows.

## 6. The fires (the CUSUM exhaustion triggers, windows 20 s, 30 s and 40 s)

- **The code:** volat-agent/layer2_trigger.py 19f66092169ea12c (CusumTrigger and Layer2: returns normalized by an EWMA volatility, a symmetric CUSUM, mode IGNITION at the half bar, EXHAUSTION at the full bar, reset on a fire). It runs inside the engine (burst_shadow.py 4665355a16d86daf), in the recorder process: one Layer2 per window, base (CUSUM, the 20 s feed), CUSUM_W30 and CUSUM_W40. Every fire is appended at once to db/data_storage/layer2_fires_<D>.jsonl (coin, t, dir, mode, trigger_type, fid, px, the CUSUM state).
- **The same code replays any past day:** forensics/daybuilds/replay/code/replay_fires_v3.py 184e95c8e9a0211d runs a byte-identical copy (layer2_trigger_FROZEN.py, the same sha16 19f66092169ea12c) on Tardis data; a replay reproduced 1,099 of 1,099 engine fires of 10 Aug (BOARD 4867).
- **What the producers read:** the engine's fire file, through code/prod_reader_fire_list_v1.py bd163d9fe632c1b3 (its 'engine' list), the same file on a built day and live. Live, the driver parses the growing file with the reader's own parse, complete lines only, rows received by T.
- **Which fires:** the exhaustion fires of the three windows (the owner's ruling of 5 Oct 04:40 UTC, as the cards write it: an IGNITION row is no fire). 8 Oct to 04:31Z: 113 (59 on 20 s, 35 on 30 s, 19 on 40 s); 7 Oct whole day: 154, 105 and 98.
- **The fire producers:** SIDE (side, window, twins), Y3 (other fires), Y1 (outcome), Y2 (track record), COIN_C5 (coin history), COIN_C10 (leader grade), BOOKLEAN (book lean), SHAPE_SLOPE, SHAPE_TURN, SHAPE_BURST, SHAPE_TENURE, SHAPE_PCTL24H (shapes of A1 at the fire).
- **Today's wait:** a fire's rows are computed at the next minute end, then wait for the whole minute's compute: 15.9 s to 99.5 s after the fire, median 53.7 s (63 fires, 03:22 to 04:31Z, from SIDE_0_1440.tsv and TIMING). The owner (06:45 Berlin): The fix: section 10.1.

## 7. Every live producer: input, implementation, output, results

How to read a block: **What** in plain words; **Reads** the streams or producers it takes; **Clock** how often it gives a value; **Live** how the live layer computes it (always the producer's own functions, the code unchanged); **Output** its settings and rows; **Time** ms a minute, quiet Mac (8 Oct 03:22 to 03:59Z, 38 minutes) and while days build (04:00 to 05:05Z, 66 minutes), p50 / p99; **Exact** its tie against the backtest code; **Definition** the card and the architecture document that define it (registers/), the code in force (code/); **Faster** what would make it faster, when there is something specific.

Every one of the 48 tied with 0 differences against its own day() on replays of the recorded 4 Oct (section 8); the live day 8 Oct is tied in the night after it closes.

| Producer | Name | Clock | ms p50 quiet | ms p99 quiet | ms p50 busy | ms p99 busy | Live form |
|---|---|---|---|---|---|---|---|
| STREAM_HEALTH | Stream health | 1 minute | 1,838 | 2,213 | 2,514 | 4,750 | own function; kept state from 9 Oct |
| D2 | Top of book | 1 minute | 564 | 885 | 761 | 1,457 | own function each minute |
| A2 | Liquidation breadth | 30 s marks | 499 | 572 | 736 | 1,494 | own function each minute |
| C6 | Market motion (BTC) | 1 minute | 482 | 945 | 631 | 1,205 | kept state |
| D4 | Order flow, 10 levels | 5 s steps | 198 | 252 | 383 | 1,569 | own function each minute |
| B1 | Taker flow | 5 s steps | 167 | 483 | 379 | 1,096 | kept state |
| D1 | Top of book order flow | 5 s steps | 166 | 202 | 365 | 666 | own function each minute |
| NAUTILUS | Chart indicators | 1 minute | 148 | 247 | 345 | 1,351 | kept state |
| C13 | Minute price | 1 minute | 147 | 251 | 379 | 1,158 | kept state |
| E1 | Funding | 1 minute | 131 | 158 | 172 | 436 | own function each minute |
| A1 | Liquidation dollars | 5 s steps (and 30 s, 1 minute settings) | 128 | 614 | 205 | 1,471 | own function each minute |
| C12 | Quote updates per second | 5 s steps | 118 | 150 | 240 | 461 | own function each minute |
| A6 | Liquidation ladder | 1 minute | 106 | 136 | 171 | 492 | own function each minute |
| B3 | Trade count | 1 minute | 97 | 390 | 231 | 717 | kept state |
| C3 | Price range | 30 s marks | 88 | 105 | 188 | 555 | kept state |
| B2 | VPIN (one-sided flow) | 1 minute | 80 | 380 | 181 | 886 | kept state |
| C2 | Relative return | 1 minute | 70 | 75 | 90 | 177 | own function each minute |
| A5 | Liquidations against taker flow | 1 minute | 58 | 65 | 110 | 291 | own function each minute |
| C4 | Volatility | 1 minute | 49 | 58 | 92 | 240 | kept state |
| D3 | Book depth | 1 minute | 49 | 58 | 70 | 158 | own function each minute |
| C1 | Price return | 5 s steps | 47 | 342 | 99 | 1,950 | kept state |
| C10 | Price legs | 1 minute | 46 | 338 | 66 | 119 | own function each minute |
| E2 | Open interest | 1 minute | 30 | 45 | 50 | 116 | own function each minute |
| C9 | Range register | 1 minute | 30 | 43 | 47 | 110 | own function each minute |
| COIN_C1 | Coin dial | 1 minute | 28 | 31 | 38 | 73 | own function each minute |
| A7 | Open interest since the wave | 1 minute | 23 | 27 | 37 | 116 | own function each minute |
| SIDE | Side of the fire | at each fire | 19 | 23 | 38 | 65 | own function, the fires of the last minute |
| COIN_C3 | Coin strength | 1 minute | 15 | 506 | 21 | 741 | own function each minute |
| C5 | Market breadth | 1 minute | 12 | 15 | 16 | 50 | own function each minute |
| E3 | Basis | 1 minute | 10 | 12 | 15 | 36 | own function each minute |
| A4 | Liquidation wave | 1 minute | 10 | 11 | 14 | 45 | own function each minute |
| COIN_C1B | Ladder in coin dials | 1 minute | 10 | 11 | 13 | 23 | own function each minute |
| C7 | Market dial | 1 minute | 5 | 8 | 9 | 25 | kept state |
| C11 | Level distance | 1 minute | 2 | 2 | 2 | 3 | own function each minute |
| Y3 | Other fires | at each fire | 2 | 2 | 3 | 7 | own function, the fires of the last minute |
| COIN_C10 | Leader grade | at each fire | 2 | 5 | 4 | 766 | own function, the fires of the last minute |
| Z3 | Funding clock | 1 minute | 1 | 1 | 2 | 3 | own function each minute |
| C8 | Candle anatomy | 1 minute | 1 | 1 | 1 | 3 | own function each minute |
| Y1 | Fire outcome | per fire, rows as the minutes after it pass (every 10 minutes) | 1 | 29 | 6 | 129 | own function, the fires of the last minute |
| Y2 | Track record | at each fire | 0 | 41 | 0 | 125 | own function, the fires of the last minute |
| COIN_C5 | Coin history | at each fire | 0 | 4 | 0 | 10 | own function, the fires of the last minute |
| BOOKLEAN | Book lean at the fire | at each fire | 0 | 49 | 0 | 121 | own function, the fires of the last minute |
| SHAPE_SLOPE | Shape: slope | at each fire | 0 | 101 | 0 | 360 | own function, the fires of the last minute |
| SHAPE_TURN | Shape: turn | at each fire | 0 | 96 | 0 | 327 | own function, the fires of the last minute |
| SHAPE_BURST | Shape: burst | at each fire | 0 | 226 | 0 | 5,056 | own function, the fires of the last minute |
| SHAPE_TENURE | Shape: tenure | at each fire | 0 | 95 | 0 | 275 | own function, the fires of the last minute |
| SHAPE_PCTL24H | Shape: percentile in the day | at each fire | 0 | 93 | 0 | 253 | own function, the fires of the last minute |
| Z1 | Macro calendar | 1 minute | 0 | 0 | 0 | 0 | own function each minute |

A fire producer's p50 is 0 because most minutes hold no fire; its p99 is a minute with fires. Quiet and busy: section 9.

Sum of the 48 producers' ms in a minute: p50 5,832, p95 6,359, max 6,629 (quiet); p50 9,317, p95 17,351, max 26,263 (while days build).

### 7.1 Funding, open interest, basis

**E1 Funding**
- What: The funding rate of each coin on Binance (put on an 8 hour basis), which side pays, the next settle; on Hyperliquid the market funding median and how unusual it is.
- Reads: Binance derivative ticker; Hyperliquid derivative ticker.
- Clock: 1 minute (the minute end).
- Live: Its own function at each minute end; the funding hours that already ended are made once and kept.
- Output: 10 settings (6 variants beside, switched off); 727 rows a minute; file volat_live_l0b/<D>/E1_0_1440.tsv.
- Time: 131 / 158 ms quiet; 172 / 436 ms while days build.
- Definition: registers/CARD_E1_V5.md, registers/ARCH_E1_V2.md; code/prod_E1_v2.py c308421889b31bb7; settings registers/SETTINGS_E1_V2.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**E2 Open interest**
- What: How many contracts are open per coin on Binance and Hyperliquid, and the change over windows; for the market, the mean 1 minute change.
- Reads: Binance derivative ticker; Hyperliquid derivative ticker.
- Clock: 1 minute (the minute end).
- Live: Its own day() body for the one minute end T.
- Output: 7 settings (6 variants beside, switched off); 882 rows a minute; file volat_live_l0b/<D>/E2_0_1440.tsv.
- Time: 30 / 45 ms quiet; 50 / 116 ms while days build.
- Definition: registers/CARD_E2_V1.md, registers/ARCH_E2_V2.md; code/prod_E2_v1.py b4a4448d6add1351; settings registers/SETTINGS_E2_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**E3 Basis**
- What: How far each coin's mark price stands above or below its index price, in basis points; for the market, how fast the basis moves over 60 s and 300 s.
- Reads: Binance derivative ticker (mark and index price).
- Clock: 1 minute (the minute end).
- Live: Its own day() body for the one minute end T.
- Output: 3 settings (3 variants beside, switched off); 164 rows a minute; file volat_live_l0b/<D>/E3_0_1440.tsv.
- Time: 10 / 12 ms quiet; 15 / 36 ms while days build.
- Definition: registers/CARD_E3_V1.md, registers/ARCH_E3_V2.md; code/prod_E3_v1.py b6a42e765b33b18f; settings registers/SETTINGS_E3_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**Z3 Funding clock**
- What: Minutes left before the next funding settle (Binance per coin, Hyperliquid every hour).
- Reads: E1's next settle time (E1 S03).
- Clock: 1 minute (the minute end).
- Live: Its own rows at T on E1's live rows of the same minute.
- Output: 2 settings (1 variant beside, switched off); 161 rows a minute; file volat_live_l0b/<D>/Z3_0_1440.tsv.
- Time: 1 / 1 ms quiet; 2 / 3 ms while days build.
- Definition: registers/CARD_Z3_V3.md, registers/ARCH_Z3_V3.md; code/prod_Z3_v2.py 545c9a2eb58b98ee; settings registers/SETTINGS_Z3_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

### 7.2 Liquidations

**A1 Liquidation dollars**
- What: Dollars of positions closed by force, per side (longs or shorts), per coin and for the whole market, over windows.
- Reads: Liquidations stream.
- Clock: 5 s steps (and 30 s, 1 minute settings).
- Live: Its own day() body on the twelve 5 s steps of the minute that just ended, each setting at its own clock (5 s, 30 s or 1 minute); the market rows at T.
- Output: 13 settings (8 variants beside, switched off); 3,208 rows a minute; file volat_live_l0b/<D>/A1_0_1440.tsv.
- Time: 128 / 614 ms quiet; 205 / 1,471 ms while days build.
- Definition: registers/CARD_A1_V5.md, registers/ARCH_A1_V3.md; code/prod_A1_v3.py 98349a4fa1c99f12; settings registers/SETTINGS_A1_V4.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Its 5 s settings wait for the minute end today: run each 5 s step when it ends (same function, same step).

**A2 Liquidation breadth**
- What: How many roster coins are being liquidated on one side, and how unusual that count is against the last 6 hours.
- Reads: A1's rows (no file of its own).
- Clock: 30 s marks.
- Live: Its own day() body at the two 30 s marks of the minute (T - 30 s and T), reusing A1's rows made this minute.
- Output: 6 settings (20 variants beside, switched off); 46 rows a minute; file volat_live_l0b/<D>/A2_0_1440.tsv.
- Time: 499 / 572 ms quiet; 736 / 1,494 ms while days build.
- Definition: registers/CARD_A2_V6.md, registers/ARCH_A2_V3.md; code/prod_A2_v5.py 754a40ba11fd6248; settings registers/SETTINGS_A2_V3.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: One of the slowest (about 0.5 s a minute): a kept-state form or a faster edition with the same values; run the 30 s mark when it ends.

**A4 Liquidation wave**
- What: Minutes in the last 15 with 100,000 USD or more of one side's liquidations: how many, the fuel state (NO_FUEL, FLUSH, CASCADE), minutes since the last one, the age of the running wave.
- Reads: A1's market minutes (D-1 and D up to T).
- Clock: 1 minute (the minute end).
- Live: Its own Series over A1's market minutes, read at T.
- Output: 6 settings (6 variants beside, switched off); 12 rows a minute; file volat_live_l0b/<D>/A4_0_1440.tsv.
- Time: 10 / 11 ms quiet; 14 / 45 ms while days build.
- Definition: registers/CARD_A4_V6.md, registers/ARCH_A4_V4.md; code/prod_A4_v3.py 27ec6ef261b3724b; settings registers/SETTINGS_A4_V2.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**A5 Liquidations against taker flow**
- What: In the 60 s before the moment, A1's liquidation dollars set against the taker buying and selling.
- Reads: A1's rows; trades stream.
- Clock: 1 minute (the minute end).
- Live: Its own values() at T on A1's rows of T and the taker reads at T.
- Output: 10 settings (2 variants beside, switched off); 328 rows a minute; file volat_live_l0b/<D>/A5_0_1440.tsv.
- Time: 58 / 65 ms quiet; 110 / 291 ms while days build.
- Definition: registers/CARD_A5_V5.md, registers/ARCH_A5_V4.md; code/prod_A5_v3.py 703f6b4de58e3994; settings registers/SETTINGS_A5_V2.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**A6 Liquidation ladder**
- What: An estimate of the leverage still open around the price: per coin and side, the open interest that would be force-closed if the price moved 1, 2, 3 or 5 percent.
- Reads: E2's open interest; trades; liquidations (15 days of history).
- Clock: 1 minute (the minute end).
- Live: Its chain carried from minute to minute: one minute stepped at each minute end (the chain of the last 15 days is built once at the start).
- Output: 49 settings (25 variants beside, switched off); 1,970 rows a minute; file volat_live_l0b/<D>/A6_0_1440.tsv.
- Time: 106 / 136 ms quiet; 171 / 492 ms while days build.
- Definition: registers/CARD_A6_V4.md, registers/ARCH_A6_V3.md; code/prod_A6_v3.py 5163a44563bc5f15; settings registers/SETTINGS_A6_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**A7 Open interest since the wave**
- What: How much open interest left or came in since the market's liquidation wave began, per coin and for the market.
- Reads: E2 (open interest), A4 (wave age), mark price from the derivative ticker.
- Clock: 1 minute (the minute end).
- Live: Its own rows_at(T) on A4's rows of T and E2's open interest of D-1 and D up to T.
- Output: 10 settings (6 variants beside, switched off); 332 rows a minute; file volat_live_l0b/<D>/A7_0_1440.tsv.
- Time: 23 / 27 ms quiet; 37 / 116 ms while days build.
- Definition: registers/CARD_A7_V6.md, registers/ARCH_A7_V4.md; code/prod_A7_v3.py 2aab402dd1a90d58; settings registers/SETTINGS_A7_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

### 7.3 Taker trade flow

**B1 Taker flow**
- What: Dollars bought and sold by takers (who crossed the spread), split into whale trades (25,000 USD or more) and retail, per coin and for the market.
- Reads: Trades stream.
- Clock: 5 s steps.
- Live: Kept state (live_keep_B1_v2): each coin's trade tape is kept and grown, not rebuilt from 00:00 each minute; the 5 s settings at their steps of the minute, the minute settings and the market at T. Helper: code/live_keep_B1_v2.py 8c4c312dcbc18cd0.
- Output: 19 settings (16 variants beside, switched off); 2,100 rows a minute; file volat_live_l0b/<D>/B1_0_1440.tsv.
- Time: 167 / 483 ms quiet; 379 / 1,096 ms while days build.
- Definition: registers/CARD_B1_V7.md, registers/ARCH_B1_V3.md; code/prod_B1_v3.py efc2bc5223eb88e8; settings registers/SETTINGS_B1_V2.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct (the kept-state form tied again, or gave the same rows byte for byte).
- Faster: Run its 5 s steps when each one ends.

**B2 VPIN (one-sided flow)**
- What: How one-sided the last 1,000 trades of a coin are (0 balanced, 1 all one side); the share of coins at 0.60 or more.
- Reads: Trades stream.
- Clock: 1 minute (the minute end).
- Live: Kept state (live_keep_B2_v1): the trade tape kept and grown; values at T. Helper: code/live_keep_B2_v1.py 208368adfb165372.
- Output: 3 settings (5 variants beside, switched off); 482 rows a minute; file volat_live_l0b/<D>/B2_0_1440.tsv.
- Time: 80 / 380 ms quiet; 181 / 886 ms while days build.
- Definition: registers/CARD_B2_V5.md, registers/ARCH_B2_V2.md; code/prod_B2_v1.py 4db4f27894c16938; settings registers/SETTINGS_B2_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct (the kept-state form tied again, or gave the same rows byte for byte).

**B3 Trade count**
- What: Trades in the last 60 s, aggregated trades, and dollars traded per minute over 30 minutes.
- Reads: Trades stream.
- Clock: 1 minute (the minute end).
- Live: Kept state (live_keep_B3_v1): the trade tape kept and grown; values at T. Helper: code/live_keep_B3_v1.py 542ad239b35b9056.
- Output: 4 settings (2 variants beside, switched off); 480 rows a minute; file volat_live_l0b/<D>/B3_0_1440.tsv.
- Time: 97 / 390 ms quiet; 231 / 717 ms while days build.
- Definition: registers/CARD_B3_V4.md, registers/ARCH_B3_V2.md; code/prod_B3_v2.py 20653ca19629f7b0; settings registers/SETTINGS_B3_V2.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct (the kept-state form tied again, or gave the same rows byte for byte).

### 7.4 Price

**C13 Minute price**
- What: The last, highest and lowest trade price of the minute, a no-trade flag, and the mid of the best bid and ask at the minute end.
- Reads: Trades; book ticker (best bid and ask).
- Clock: 1 minute (the minute end).
- Live: Kept state (live_keep_C13_v1): each coin's trades kept and grown instead of sorted again from D-1 each minute. Helper: code/live_keep_C13_v1.py bd077987351c9ce5.
- Output: 5 settings (1 variant beside, switched off); 480 rows a minute; file volat_live_l0b/<D>/C13_0_1440.tsv.
- Time: 147 / 251 ms quiet; 379 / 1,158 ms while days build.
- Definition: registers/CARD_C13_V4.md, registers/ARCH_C13_V3.md; code/prod_C13_v3.py 50cb8805e367d376; settings registers/SETTINGS_C13_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct (the kept-state form tied again, or gave the same rows byte for byte).

**C1 Price return**
- What: How far the mid price moved over windows, for each coin, for BTC and for the market (median coin).
- Reads: Book ticker (best bid and ask).
- Clock: 5 s steps.
- Live: C1's live edition (the same values; each coin's tops kept): its own rows on the twelve 5 s steps of the minute, each setting at its own step. Helper: code/live_keep_C1_v1.py 2162c3c8238769d1.
- Output: 25 settings (31 variants beside, switched off); 6,266 rows a minute; file volat_live_l0b/<D>/C1_0_1440.tsv.
- Time: 47 / 342 ms quiet; 99 / 1,950 ms while days build.
- Definition: registers/CARD_C1_V11.md, registers/ARCH_C1_V4.md; code/prod_C1_v5.py 0164fa25868ba78e; settings registers/SETTINGS_C1_V3.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct (the kept-state form tied again, or gave the same rows byte for byte).
- Faster: Run its 5 s steps when each one ends.

**C2 Relative return**
- What: A coin's move against BTC and against the basket of roster coins.
- Reads: C1's rows (no file of its own).
- Clock: 1 minute (the minute end).
- Live: Its own rows_at on C1's live rows of T.
- Output: 10 settings (20 variants beside, switched off); 820 rows a minute; file volat_live_l0b/<D>/C2_0_1440.tsv.
- Time: 70 / 75 ms quiet; 90 / 177 ms while days build.
- Definition: registers/CARD_C2_V9.md, registers/ARCH_C2_V5.md; code/prod_C2_v7.py 416a7ceb83d2d1fd; settings registers/SETTINGS_C2_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**C3 Price range**
- What: High minus low over windows, ratios of short to long ranges, and where the price sits in its 8 hour range.
- Reads: Book ticker.
- Clock: 30 s marks.
- Live: C3's live edition (each line's moments added up to T): its own value() at the 30 s steps of the minute. Helper: code/live_keep_C3_v1.py dd9ab1521cff8648.
- Output: 10 settings (10 variants beside, switched off); 1,920 rows a minute; file volat_live_l0b/<D>/C3_0_1440.tsv.
- Time: 88 / 105 ms quiet; 188 / 555 ms while days build.
- Definition: registers/CARD_C3_V7.md, registers/ARCH_C3_V4.md; code/prod_C3_v5.py a0f73ce8efa78969; settings registers/SETTINGS_C3_V2.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct (the kept-state form tied again, or gave the same rows byte for byte).
- Faster: Run its 30 s step when it ends.

**C4 Volatility**
- What: Realized volatility over 5 minutes, 1 hour and 24 hours per coin; BTC's efficiency ratio; BTC's 30 minute against 6 hour volatility.
- Reads: Book ticker (one sample a second).
- Clock: 1 minute (the minute end).
- Live: C4's live edition: each coin's per-second samples kept and grown, its own evaluations at T. Helper: code/live_keep_C4_v1.py 43d1da032f75e0bf.
- Output: 11 settings (23 variants beside, switched off); 1,377 rows a minute; file volat_live_l0b/<D>/C4_0_1440.tsv.
- Time: 49 / 58 ms quiet; 92 / 240 ms while days build.
- Definition: registers/CARD_C4_V3.md, registers/ARCH_C4_V2.md; code/prod_C4_v1.py 9540eb256ac9d200; settings registers/SETTINGS_C4_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct (the kept-state form tied again, or gave the same rows byte for byte).

**C5 Market breadth**
- What: The share of coins moving one way, the tide, how scattered the coins' moves are, and whether the same coins keep leading.
- Reads: C1's rows at T and T - 30 minutes.
- Clock: 1 minute (the minute end).
- Live: Its own loop for the one end T on C1's live rows (kept 31 minutes).
- Output: 10 settings (30 variants beside, switched off); 40 rows a minute; file volat_live_l0b/<D>/C5_0_1440.tsv.
- Time: 12 / 15 ms quiet; 16 / 50 ms while days build.
- Definition: registers/CARD_C5_V8.md, registers/ARCH_C5_V3.md; code/prod_C5_v3.py c497998be4c2218d; settings registers/SETTINGS_C5_V3.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**C6 Market motion (BTC)**
- What: BTC's 30 minute move in units of its own volatility, its acceleration, how stretched it is, where it sits in its 6 hour range, minutes since its 6 hour low; the market heat and persistence.
- Reads: Book ticker (BTC); C7's rows.
- Clock: 1 minute (the minute end).
- Live: Kept state (live_keep_C6_v2): its own minute() at T on the state built before the loop, with C7's rows of the minute. Helper: code/live_keep_C6_v2.py 06b9a4890a98c991.
- Output: 12 settings (14 variants beside, switched off); 26 rows a minute; file volat_live_l0b/<D>/C6_0_1440.tsv.
- Time: 482 / 945 ms quiet; 631 / 1,205 ms while days build.
- Definition: registers/CARD_C6_V5.md, registers/ARCH_C6_V3.md; code/prod_C6_v5.py c4ba277f91dd6372; settings registers/SETTINGS_C6_V2.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct (the kept-state form tied again, or gave the same rows byte for byte).
- Faster: One of the slowest (about 0.5 s a minute): a faster kept form with the same values.

**C7 Market dial**
- What: How wide the market is moving: the median high-low range across the roster over 1 minute to 2 hours.
- Reads: Book ticker (C4's per-second samples).
- Clock: 1 minute (the minute end).
- Live: C7's live edition: its rows at T from the per-second samples kept for C4. Helper: code/live_keep_C7_v1.py 5f690f78020397c9.
- Output: 8 settings (7 variants beside, switched off); 15 rows a minute; file volat_live_l0b/<D>/C7_0_1440.tsv.
- Time: 5 / 8 ms quiet; 9 / 25 ms while days build.
- Definition: registers/CARD_C7_V3.md, registers/ARCH_C7_V2.md; code/prod_C7_v1.py f30d00345f21806a; settings registers/SETTINGS_C7_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct (the kept-state form tied again, or gave the same rows byte for byte).

**C8 Candle anatomy**
- What: Where the close sits in the minute's range (wick), the body share and the range in percent; market medians.
- Reads: C13's rows.
- Clock: 1 minute (the minute end).
- Live: Its own day() loop for the one point T on C13's rows of T and T - 1 minute.
- Output: 6 settings (3 variants beside, switched off); 246 rows a minute; file volat_live_l0b/<D>/C8_0_1440.tsv.
- Time: 1 / 1 ms quiet; 1 / 3 ms while days build.
- Definition: registers/CARD_C8_V4.md, registers/ARCH_C8_V4.md; code/prod_C8_v5.py 5980ca1bc6cfc6a3; settings registers/SETTINGS_C8_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**C9 Range register**
- What: High and low over the last 60, 120 and 240 minutes, the width in dials, where the price sits, touches of the edges.
- Reads: C13's rows (D-1 and D).
- Clock: 1 minute (the minute end).
- Live: Its own windows at T over C13's last 240 minute ends; its index kept and grown each minute.
- Output: 30 settings (9 variants beside, switched off); 1,698 rows a minute; file volat_live_l0b/<D>/C9_0_1440.tsv.
- Time: 30 / 43 ms quiet; 47 / 110 ms while days build.
- Definition: registers/CARD_C9_V4.md, registers/ARCH_C9_V4.md; code/prod_C9_v5.py d8a46ee26caf5f20; settings registers/SETTINGS_C9_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**C10 Price legs**
- What: Each coin's price cut into legs by swings of 0.25, 0.5 and 1 dial: the running leg's direction, age, size and pullback, swing shape.
- Reads: C13's rows (D-1 and D).
- Clock: 1 minute (the minute end).
- Live: Its chains carried, one step a minute.
- Output: 57 settings (15 variants beside, switched off); 3,390 rows a minute; file volat_live_l0b/<D>/C10_0_1440.tsv.
- Time: 46 / 338 ms quiet; 66 / 119 ms while days build.
- Definition: registers/CARD_C10_V4.md, registers/ARCH_C10_V4.md; code/prod_C10_v5.py fbf38a2bed1ee9c1; settings registers/SETTINGS_C10_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**C11 Level distance**
- What: Distance from the day's high and low and the prior day's high and low, in percent and in average true range.
- Reads: C13's rows (D-1 and D).
- Clock: 1 minute (the minute end).
- Live: Each coin's day carried; its own loop body for the one point T.
- Output: 8 settings (0 variants beside, switched off); 640 rows a minute; file volat_live_l0b/<D>/C11_0_1440.tsv.
- Time: 2 / 2 ms quiet; 2 / 3 ms while days build.
- Definition: registers/CARD_C11_V4.md, registers/ARCH_C11_V4.md; code/prod_C11_v5.py 9a3a013dd3f910bd; settings registers/SETTINGS_C11_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**C12 Quote updates per second**
- What: How often the best bid or ask changed per second over the last 5 s and 30 s.
- Reads: Book ticker.
- Clock: 5 s steps.
- Live: Its own coin_rows on the samples ending at T, each setting at its own 5 s steps of the minute.
- Output: 2 settings (2 variants beside, switched off); 2,240 rows a minute; file volat_live_l0b/<D>/C12_0_1440.tsv.
- Time: 118 / 150 ms quiet; 240 / 461 ms while days build.
- Definition: registers/CARD_C12_V5.md, registers/ARCH_C12_V4.md; code/prod_C12_v4.py 2955da51976c9ea4; settings registers/SETTINGS_C12_V3.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Run its 5 s steps when each one ends.

### 7.5 Order book

**D1 Top of book order flow**
- What: The dollars that came to or left the best bid and ask, signed by the side they help: net over gross (-1 to +1) and gross.
- Reads: Book ticker.
- Clock: 5 s steps.
- Live: Its own _run on the twelve 5 s steps of the minute that just ended.
- Output: 10 settings (20 variants beside, switched off); 13,440 rows a minute; file volat_live_l0b/<D>/D1_0_1440.tsv.
- Time: 166 / 202 ms quiet; 365 / 666 ms while days build.
- Definition: registers/CARD_D1_V3.md, registers/ARCH_D1_V4.md; code/prod_D1_v4.py e872b4bf0ad5d0d0; settings registers/SETTINGS_D1_V2.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Run its 5 s steps when each one ends.

**D2 Top of book**
- What: Microprice and its distance from the mid, the bid/ask dollar imbalance; the market spread and how unusual it is against 24 hours.
- Reads: Book ticker; 25-level book.
- Clock: 1 minute (the minute end).
- Live: Each moment's read made once and kept (24 hours of moments); its own assemble for the one target T.
- Output: 5 settings (7 variants beside, switched off); 486 rows a minute; file volat_live_l0b/<D>/D2_0_1440.tsv.
- Time: 564 / 885 ms quiet; 761 / 1,457 ms while days build.
- Definition: registers/CARD_D2_V3.md, registers/ARCH_D2_V4.md; code/prod_D2_v2.py c497655d54510ff0; settings registers/SETTINGS_D2_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: The slowest after STREAM_HEALTH (about 0.56 s a minute): a kept form of its 24 hour series.

**D3 Book depth**
- What: Dollars at the top, how bids and asks balance over 25 levels, 5 levels and bands around the mid, the biggest walls; market depth against 24 hours.
- Reads: 25-level book.
- Clock: 1 minute (the minute end).
- Live: Its own assemble at T: each coin's state at T and T - 60 s; the market series carried.
- Output: 17 settings (6 variants beside, switched off); 1,366 rows a minute; file volat_live_l0b/<D>/D3_0_1440.tsv.
- Time: 49 / 58 ms quiet; 70 / 158 ms while days build.
- Definition: registers/CARD_D3_V4.md, registers/ARCH_D3_V2.md; code/prod_D3_v3.py adfde679019d2cf7; settings registers/SETTINGS_D3_V2.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**D4 Order flow, 10 levels**
- What: The order flow at the first 10 levels of each side: net over gross, gross, and its acceleration.
- Reads: 25-level book.
- Clock: 5 s steps.
- Live: Its own _run on the 5 s steps of the minute and its assemble; the market at its steps.
- Output: 12 settings (12 variants beside, switched off); 10,884 rows a minute; file volat_live_l0b/<D>/D4_0_1440.tsv.
- Time: 198 / 252 ms quiet; 383 / 1,569 ms while days build.
- Definition: registers/CARD_D4_V6.md, registers/ARCH_D4_V6.md; code/prod_D4_v3.py ff9defe40f81420c; settings registers/SETTINGS_D4_V2.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Run its 5 s steps when each one ends.

### 7.6 Chart indicators

**NAUTILUS Chart indicators**
- What: 84 classic chart indicators on 1 minute candles (NautilusTrader 1.231.0 formulas, computed by our code on our candles).
- Reads: C13's candles (trades).
- Clock: 1 minute (the minute end).
- Live: Kept state (live_keep_NAUTILUS_v1): each coin's indicator chain carried, one candle stepped a minute. Helper: code/live_keep_NAUTILUS_v1.py 2c87f8dad5bfde11.
- Output: 84 settings (0 variants beside, switched off); 6,720 rows a minute; file volat_live_l0b/<D>/NAUTILUS_0_1440.tsv.
- Time: 148 / 247 ms quiet; 345 / 1,351 ms while days build.
- Definition: registers/CARD_NAUTILUS_V4.md, registers/ARCH_NAUTILUS_V3.md; code/prod_NAUTILUS_v4.py 2ad9df92f9f4f82f; settings registers/SETTINGS_NAUTILUS_V2.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct (the kept-state form tied again, or gave the same rows byte for byte).

### 7.7 Per coin (coin layer)

**COIN_C1 Coin dial**
- What: The coin's own 2 hour and 15 minute range (its dial) and its heat.
- Reads: C13's rows.
- Clock: 1 minute (the minute end).
- Live: Its tables grown minute by minute; its own coin_job for the one point T.
- Output: 3 settings (6 variants beside, switched off); 720 rows a minute; file volat_live_l0b/<D>/COIN_C1_0_1440.tsv.
- Time: 28 / 31 ms quiet; 38 / 73 ms while days build.
- Definition: registers/CARD_COIN_C1_V6.md, registers/ARCH_COIN_C1_V4.md; code/prod_COIN_C1_v5.py 4d5813bbdd5a735e.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**COIN_C3 Coin strength**
- What: The coin's return over 5, 15, 60 and 240 minutes against BTC and the roster, also in its own dials, and its rank.
- Reads: C13's rows; COIN_C1.
- Clock: 1 minute (the minute end).
- Live: Its C13 tables grown minute by minute; COIN_C1's rows of T; its own chunk_job for T.
- Output: 22 settings (32 variants beside, switched off); 4,320 rows a minute; file volat_live_l0b/<D>/COIN_C3_0_1440.tsv.
- Time: 15 / 506 ms quiet; 21 / 741 ms while days build.
- Definition: registers/CARD_COIN_C3_V6.md, registers/ARCH_COIN_C3_V4.md; code/prod_COIN_C3_v5.py 82285b19dda34151.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**COIN_C1B Ladder in coin dials**
- What: A6's liquidation ladder read within 0.5, 1, 2 and 3 of the coin's own dials, in dollars and as a share of open interest.
- Reads: A6's chain; COIN_C1's dial.
- Clock: 1 minute (the minute end).
- Live: A6's carried chain at T and the dial windows of COIN_C1's S01 of T, by its own value_row.
- Output: 16 settings (0 variants beside, switched off); 1,280 rows a minute; file volat_live_l0b/<D>/COIN_C1B_0_1440.tsv.
- Time: 10 / 11 ms quiet; 13 / 23 ms while days build.
- Definition: registers/CARD_COIN_C1B_V7.md, registers/ARCH_COIN_C1B_V5.md; code/prod_COIN_C1B_v6.py b769096464f2b6e4.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

### 7.8 At each fire (fire producers)

**SIDE Side of the fire**
- What: For every exhaustion fire: the side our fade takes (LONG or SHORT), the alarm's way, the window that fired (20 s base CUSUM, 30 s or 40 s), and its twins.
- Reads: Fire list (the engine's CUSUM fires).
- Clock: at each fire (rows keyed by the fire id).
- Live: Its own Fires() on the live fire list; the rows of the fires stamped in the minute that just ended.
- Output: 4 settings (4 variants beside, switched off); 4,324 rows on 8 Oct to 05:05Z; file volat_live_l0b/<D>/SIDE_0_1440.tsv.
- Time: 19 / 23 ms quiet; 38 / 65 ms while days build.
- Definition: registers/CARD_SIDE_V5.md, registers/ARCH_SIDE_V2.md; code/prod_SIDE_v2.py dcd25efb722cab55; settings registers/SETTINGS_SIDE_V2.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Compute at the fire, the moment the engine writes it (section 10).

**Y3 Other fires**
- What: The fires around one fire: how many came before it (any coin, its side, other side, its coin), its place in the minute.
- Reads: Fire list.
- Clock: at each fire (rows keyed by the fire id).
- Live: Its own FireList() on the live fire list: fire rows of the last minute, minute rows at T.
- Output: 26 settings (5 variants beside, switched off); 5,771 rows on 8 Oct to 05:05Z; file volat_live_l0b/<D>/Y3_0_1440.tsv.
- Time: 2 / 2 ms quiet; 3 / 7 ms while days build.
- Definition: registers/CARD_Y3_V9.md, registers/ARCH_Y3_V2.md; code/prod_Y3_v4.py 452c4814f13533da.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Compute at the fire.

**Y1 Fire outcome**
- What: What the price did after each fire, minute by minute up to 240 minutes, graded (in profit at 30, 60, 120, 240 minutes, peak, worst move). Hindsight: a row is known only when its horizon has passed.
- Reads: Fire list; book ticker after the fire.
- Clock: per fire, rows as the minutes after it pass (every 10 minutes).
- Live: Every 10 minutes: the fires received, each fire's tops at the fire and k minutes after (k = 1 to 240) taken from the live book, each row written once it is 60 s behind the cut; the rows past midnight finished by the next day (CARRY_Y1 file).
- Output: 28 settings (28 variants beside, switched off); 3,634 rows on 8 Oct to 05:05Z; file volat_live_l0b/<D>/Y1_0_1440.tsv.
- Time: 1 / 29 ms quiet; 6 / 129 ms while days build.
- Definition: registers/CARD_Y1_V9.md, registers/ARCH_Y1_V3.md; code/prod_Y1_v5.py 064a00f34a9677cb; settings registers/SETTINGS_Y1_V2.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**Y2 Track record**
- What: At a fire, how today's earlier fades and the coin's own earlier fades turned out, counting only what was known at the fire.
- Reads: Y1's rows.
- Clock: at each fire (rows keyed by the fire id).
- Live: Every minute, its own day(D) on Y1's rows of D-1 and D as the live run holds them; the rows not written yet are written.
- Output: 15 settings (0 variants beside, switched off); 1,965 rows on 8 Oct to 05:05Z; file volat_live_l0b/<D>/Y2_0_1440.tsv.
- Time: 0 / 41 ms quiet; 0 / 125 ms while days build.
- Definition: registers/CARD_Y2_V9.md, registers/ARCH_Y2_V3.md; code/prod_Y2_v5.py 0a0e474dead7785f.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Compute at the fire.

**COIN_C5 Coin history**
- What: At a fire, the coin's own past fires and what was known of them at that moment.
- Reads: Y1's rows; fire list.
- Clock: at each fire (rows keyed by the fire id).
- Live: Every minute, its own day(D) on Y1's rows and the fires of D-1 and D; the rows not written yet are written.
- Output: 18 settings (2 variants beside, switched off); 2,620 rows on 8 Oct to 05:05Z; file volat_live_l0b/<D>/COIN_C5_0_1440.tsv.
- Time: 0 / 4 ms quiet; 0 / 10 ms while days build.
- Definition: registers/CARD_COIN_C5_V5.md, registers/ARCH_COIN_C5_V3.md; code/prod_COIN_C5_v4.py 2f0362c4fa52023c.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Compute at the fire.

**COIN_C10 Leader grade**
- What: Inside a minute with several fires: what the minute's first fire (the leader) did by the time a later fire comes.
- Reads: Fire list; Y3's leader; book ticker; COIN_C1.
- Clock: at each fire (rows keyed by the fire id).
- Live: The followers stamped in the last minute; their rows by its own pieces (leader, run) on the live book.
- Output: 12 settings (6 variants beside, switched off); 2,358 rows on 8 Oct to 05:05Z; file volat_live_l0b/<D>/COIN_C10_0_1440.tsv.
- Time: 2 / 5 ms quiet; 4 / 766 ms while days build.
- Definition: registers/CARD_COIN_C10_V10.md, registers/ARCH_COIN_C10_V4.md; code/prod_COIN_C10_v7.py ba23ebfa92de3168.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Compute at the fire.

**BOOKLEAN Book lean at the fire**
- What: At a fire, whether the dollars resting at the top of the book lean our trade's way (WITH, AGAINST, BALANCED).
- Reads: Fire list; D2's imbalance at the fire's second.
- Clock: at each fire (rows keyed by the fire id).
- Live: The new fires received; D2's S03 at each fire's moment by its own code; its own day() with those reads.
- Output: 2 settings (0 variants beside, switched off); 262 rows on 8 Oct to 05:05Z; file volat_live_l0b/<D>/BOOKLEAN_0_1440.tsv.
- Time: 0 / 49 ms quiet; 0 / 121 ms while days build.
- Definition: registers/CARD_BOOKLEAN_V4.md, registers/ARCH_BOOKLEAN_V3.md; code/prod_BOOKLEAN_v4.py 5f23840e89e5cc2f.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Compute at the fire.

**SHAPE_SLOPE Shape: slope**
- What: At a fire, how fast an A1 input was moving over the last 2, 5, 15 or 60 minutes (least-squares slope).
- Reads: A1's minute rows; fire list.
- Clock: at each fire (rows keyed by the fire id).
- Live: The shapes' common driver at the fires stamped in the last minute, on A1's live rows.
- Output: one row per fire and A1 input; 8,192 rows on 8 Oct to 05:05Z; file volat_live_l0b/<D>/SHAPE_SLOPE_0_1440.tsv.
- Time: 0 / 101 ms quiet; 0 / 360 ms while days build.
- Definition: registers/CARD_SHAPE_SLOPE_V7.md, registers/ARCH_SHAPE_SLOPE_V3.md; code/prod_SHAPE_SLOPE_v4.py fcccd41926fbbd7a.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Compute at the fire.

**SHAPE_TURN Shape: turn**
- What: At a fire, whether the input's slope flipped sign inside the window (the late half's slope, else 0).
- Reads: A1's minute rows; fire list.
- Clock: at each fire (rows keyed by the fire id).
- Live: As SHAPE_SLOPE.
- Output: one row per fire and A1 input; 4,096 rows on 8 Oct to 05:05Z; file volat_live_l0b/<D>/SHAPE_TURN_0_1440.tsv.
- Time: 0 / 96 ms quiet; 0 / 327 ms while days build.
- Definition: registers/CARD_SHAPE_TURN_V6.md, registers/ARCH_SHAPE_TURN_V3.md; code/prod_SHAPE_TURN_v4.py 5822909d6765268d.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Compute at the fire.

**SHAPE_BURST Shape: burst**
- What: At a fire, how far the input's value stands from its own recent past, in standard deviations.
- Reads: A1's rows and A1 at the fire's second; fire list.
- Clock: at each fire (rows keyed by the fire id).
- Live: As SHAPE_SLOPE, plus A1 computed at the fire's own second.
- Output: one row per fire and A1 input; 15,360 rows on 8 Oct to 05:05Z; file volat_live_l0b/<D>/SHAPE_BURST_0_1440.tsv.
- Time: 0 / 226 ms quiet; 0 / 5,056 ms while days build.
- Definition: registers/CARD_SHAPE_BURST_V6.md, registers/ARCH_SHAPE_BURST_V3.md; code/prod_SHAPE_BURST_v4.py 7f455b35ef28304a.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Compute at the fire.

**SHAPE_TENURE Shape: tenure**
- What: At a fire, how many minutes the input has stayed in its current third (low, middle, high).
- Reads: A1's rows and A1 at the fire's second; fire list.
- Clock: at each fire (rows keyed by the fire id).
- Live: As SHAPE_BURST.
- Output: one row per fire and A1 input; 6,144 rows on 8 Oct to 05:05Z; file volat_live_l0b/<D>/SHAPE_TENURE_0_1440.tsv.
- Time: 0 / 95 ms quiet; 0 / 275 ms while days build.
- Definition: registers/CARD_SHAPE_TENURE_V6.md, registers/ARCH_SHAPE_TENURE_V3.md; code/prod_SHAPE_TENURE_v4.py a681de736526120d.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Compute at the fire.

**SHAPE_PCTL24H Shape: percentile in the day**
- What: At a fire, where the input's value stands among its values at the earlier minute ends of the day (0 to 100).
- Reads: A1's rows and A1 at the fire's second; fire list.
- Clock: at each fire (rows keyed by the fire id).
- Live: As SHAPE_BURST.
- Output: one row per fire and A1 input; 3,072 rows on 8 Oct to 05:05Z; file volat_live_l0b/<D>/SHAPE_PCTL24H_0_1440.tsv.
- Time: 0 / 93 ms quiet; 0 / 253 ms while days build.
- Definition: registers/CARD_SHAPE_PCTL24H_V6.md, registers/ARCH_SHAPE_PCTL24H_V3.md; code/prod_SHAPE_PCTL24H_v4.py f607aaafd4cdc289.
- Exact: 0 differences against its own day() on the replay of 4 Oct.
- Faster: Compute at the fire.

### 7.9 Calendar and health

**Z1 Macro calendar**
- What: Minutes to the next and since the last scheduled macro print (CPI, NFP, FOMC, expiries), the window flags.
- Reads: Macro calendar file (knowledge/MACROCAL_V2.csv).
- Clock: 1 minute (the minute end).
- Live: Its own day() body at T; the calendar read once through its reader.
- Output: 13 settings (26 variants beside, switched off); 39 rows a minute; file volat_live_l0b/<D>/Z1_0_1440.tsv.
- Time: 0 / 0 ms quiet; 0 / 0 ms while days build.
- Definition: registers/CARD_Z1_V2.md, registers/ARCH_Z1_V2.md; code/prod_Z1_v1.py 834a46727580e8b7; settings registers/SETTINGS_Z1_V1.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct.

**STREAM_HEALTH Stream health**
- What: Is each recorded stream alive, quiet or down; seconds since its last row; how many coins are silent; a partial-outage alarm on trades.
- Reads: Every stream's arrival times; fire list.
- Clock: 1 minute (the minute end).
- Live: Its own at(T), equal to day() at a minute end. From 9 Oct: a kept state (live_keep_STREAM_HEALTH_v1) that keeps yesterday's part (job 9540, on the replay of 4 Oct: 1,163 ms to 239 ms a minute, the rows byte for byte the same).
- Output: 8 settings (1 variant beside, switched off); 37 rows a minute; file volat_live_l0b/<D>/STREAM_HEALTH_0_1440.tsv.
- Time: 1,838 / 2,213 ms quiet; 2,514 / 4,750 ms while days build.
- Definition: registers/CARD_STREAM_HEALTH_V4.md, registers/ARCH_STREAM_HEALTH_V4.md; code/prod_STREAM_HEALTH_v5.py c8c42187315ea9a7; settings registers/SETTINGS_STREAM_HEALTH_V3.tsv.
- Exact: 0 differences against its own day() on the replay of 4 Oct (the kept-state form tied again, or gave the same rows byte for byte).
- Faster: The slowest today (about 1.8 s a minute): the kept state from 9 Oct.

## 8. How it is proven equal to the backtest

1. **The readers.** Job 8811: the 4 Oct journal read minute by minute through the live packs, against each reader's own build of the same bytes: 2,205 EQUAL, 0 DIFFER (7 readers at 7 points, 45 coins). Live, every hour: CHECK_<D>.tsv (8 Oct: 2,268 of 2,268 EQUAL).
2. **Each producer, on a replay.** The recorded 4 Oct fed minute by minute as if live (the driver's livesim), then each producer's own day(4 Oct) on the same data with every row received after its day's end left out; every cell compared. Result (7 Oct 23:33Z): all 48 with 0 differences. Jobs named in the heartbeats (hb/LIVE4.txt), among them: 9494 (STREAM_HEALTH, E1, E2, E3), 9499 (C3 on its kept state), 9504 and 9505 (Y1 and its carry over midnight), 9507 (Y1, Y2, COIN_C5), 9513 (B1, B2 kept state), 9535 (A6, COIN_C1B, E1, E2, Z3 in groups), 9540 (STREAM_HEALTH kept state: the same rows byte for byte).
3. **The live day itself, each night.** After the next day's store step (about 00:30Z), a runner job builds the same day with each live producer's own day() from the same journal (the store by arrival) and compares every cell with the live files (work_LIVE4/jobs/nighttie_20261008_v70_ready.tmpl: 20,200 MB, 4 cores). Its line: 'LIVE4 LIVE DAY <D> TIE PASS|FAIL'. The first one is 8 Oct, tonight. When it passes: 'LIVE4 F17 DONE'.
4. **Nothing read late.** MISSED: 0 rows in every minute of 8 Oct since edition 70.
5. **The recorder.** checker_live3_v3 on the fast-loop runs (section 3). The daily check against Tardis is open (section 11).

## 9. Results on 8 Oct

| Stage of a minute | Quiet: p50 ms | Quiet: p99 ms | Days building: p50 ms | Days building: p99 ms |
|---|---|---|---|---|
| PROOF: the wait for the recorder's rows after the minute end (starts at T + 0.3 s) | 1,778 | 2,453 | 2,897 | 10,880 |
| FLUSH: the recorder's next write to disk | 324 | 602 | 334 | 1,259 |
| INGEST: reading the new rows into the live packs | 1,697 | 2,387 | 2,901 | 7,560 |
| The 48 producers (sum) | 5,832 | 6,629 (max) | 9,317 | 26,263 (max) |
| LATE: all rows of the minute written, after the minute end | 8,700 | 9,685 | 13,680 | 31,238 |
| PREREAD: the read ahead at T + 45 s (outside the wait) | 2,954 | 4,179 | 6,001 | 16,684 |
| MISSED rows | 0 | 0 | 0 | 0 |

Quiet: minutes 202 to 239 (03:22 to 03:59Z), nothing else heavy on the Mac. Days building: minutes 240 to 305 (04:00 to 05:05Z), the JUDGE's chain pools at up to 48,000 MB and 13 cores (POOL_CAP_V2; the owner, 06:36 Berlin: building days comes first, the live layer may be slower meanwhile). Source: volat_live_l0b/TIMING_20261008_0_1440.tsv.

- Memory: peak 28,347 MB (the live process, 8 Oct). Cores: the driver runs 2 workers.
- Fires: 113 exhaustion fires to 04:31Z, all in SIDE; rows 15.9 s to 99.5 s after the fire, median 53.7 s.
- Rows a minute: about 69,000 (the 48 together, medians; D1 13,440, D4 10,884, NAUTILUS 6,720, C1 6,266 the largest).

## 10. How to make it faster (the biggest gain first)

1. **Fire producers at the fire, not at the minute end.** A watcher reads the engine's fire file every 0.1 s and, when an exhaustion fire lands, runs the fire producers' own functions for it at once (SIDE 19 ms, Y3 2 ms, BOOKLEAN, SHAPE, COIN_C10, Y2 and COIN_C5 tens of ms). Expected: a fire's rows in under 1 s plus their compute, instead of 15.9 to 99.5 s (median 53.7 s). The same rows (tied each night). The work had started when the owner asked for this document; it waits for the owner's word.
2. **Sub-minute steps when they end.** A1, B1, C1, C12, D1, D4 compute their twelve 5 s steps, and A2, C3 their two 30 s marks, only at the minute end, so a 5 s value is up to 60 s + 9 s old when it lands. Run each step when it ends, with the same function on the same step: a 5 s value ready about 1 to 2 s after its step.
3. **Parallel processes.** Split the 48 into 2 or 3 processes (driver v71/v72, tested exact 48 of 48): the minute's compute becomes the slowest group's, not the sum of all (5.8 s quiet today). Waits for the owner's choice: 1, 2 or 3.
4. **Kept state for the slowest.** STREAM_HEALTH 1,838 ms becomes about 240 ms from 9 Oct (done, v72). Next: D2 (564 ms), A2 (499 ms), C6 (482 ms), each by a kept form with the same values, tied before use.
5. **Less waiting for the recorder.** Today 1.8 s (proof) + 0.3 s (flush) after each minute. The recorder could write a small marker when every row received by T is on disk, so the live layer starts at once instead of polling the files; or write to disk every 0.25 s instead of 1 s. A recorder change: only with the owner's GO.
6. **Read in small pieces.** The read ahead runs once, at T + 45 s; running it every 5 s would leave about 1 s of rows for the read at the minute end (INGEST 1.7 s today).
7. **Keep the live layer's own cores.** While days are built the live layer is 1.5 to 3 times slower (LATE p99 9.7 s to 31.2 s). The owner ruled builds first (06:36 Berlin); once the days are built, the builders' cap (work_JUDGE/chain/POOL_CAP_V<n>.txt) can leave the live process 3 cores and 32 GB, as the JUDGE ruled at 04:26Z.
8. **Step 2: everything every N seconds.** Each producer's at(e) gives its value at any moment (the same function as day()). With 1 to 7 done, N of about 10 to 20 s is in reach; the backtest is rebuilt at the same moments to compare.
9. **Step 3: the strategies' metrics in ms.** Once the analysis names the metrics the strategies use: switch off the rest (each producer's ms is in section 7), put the used ones in their own top-priority process, and give each a faster edition that updates on every new row with the same values (LIVE_PLAN_V1 section 5: "a producer over budget gets a faster edition: the same rules, the same day hash. Never a rule change").

## 11. Not done yet, and open

**Producers not live (14):**
| Producer | Why not live | What it needs |
|---|---|---|
| TRUTH_PATH, TRUTH_GRADE, TRUTH_NET, TRUTH_TRAIL, TRUTH_TRAIL_T3, TRUTH_MINUTE, TRUTH_COPIES | grading in hindsight (a fire's path over 60 and 240 minutes): never a live decision; they read the ruled fire list (registers/RULED_FIRES_V3, days 22 Jul to 19 Sep) | the JUDGE's rule for the fire counts of a live day (asked, open); then they run 4 hours behind |
| LEVELS, FIFTHS, HEALTH, WORDS, COIN_C2 | each reads the 14 days before D (fifths, health, words) | the built days 24 Sep to 7 Oct (the chain builds the older range first), or 14 sealed live days |
| Z2 (news) | no live news reader | the GDELT poller (board f6) |
| D5 (liquidity alarm) | written (driver edition 55), not tested live | its tie on a replay |

**Board items open:** f5 'LIVE4 FEED THREE DAYS PASS' (the A4 daily check needs the Tardis files from 7 Oct on); f6 'LIVE4 FEED V2 READY' (open interest every 6 s, DVOL at H + 1 minute and its live index, the GDELT poller, the next-day refill of lost trades); f7 fourteen days; f8 'LIVE4 LIST JOB DONE' (after the first Sunday landing, 11 Oct); f12 'LIVE4 S4 TIE PASS' and f16 'LIVE4 LIVE S4 RUNNING' (the S4 producers above); f17 'LIVE4 F17 DONE' (after tonight's tie of 8 Oct).

**Waiting for the owner:** 1, 2 or 3 live processes (section 10.3); the fire watcher (10.1); any recorder change (10.5).

**Asked of the JUDGE (FOR JUDGE, open):** the fire counts for TRUTH on live days; the Tardis pull from 7 Oct on; memory of the groups beside the pools.

## 12. Files and sources (sha16 = the first 16 hex of sha256)

| What | File | sha16 |
|---|---|---|
| The live driver, 8 Oct | code/live_driver_v70.py | c6fa48968d5b4f08 |
| The live driver with groups | code/live_driver_v71.py | 41398253f4854ae9 |
| The live driver from 9 Oct | code/live_driver_v72.py | bc0f1c93960fb83d |
| The day waiter (9 Oct, job 9541) | work_LIVE4/live/day_waiter_v13.sh | d19422b04415fbb0 |
| The day waiter with groups (draft) | work_LIVE4/live/day_waiter_v14_draft.sh | ad19c440b8601bef |
| The producers of a day | work_LIVE4/live/NAMES_20261008_v7.txt, NAMES_20261009_v2.txt | 0a04e6eca8211894 |
| The register in force at the 8 Oct start | registers/PRODUCER_EDITIONS.tsv | 0c2b995f46234c50 |
| The store by arrival | code/live_store_arrival_v1.py | 827878e75f57f7e9 |
| The fire list reader | code/prod_reader_fire_list_v1.py | bd163d9fe632c1b3 |
| The CUSUM trigger | volat-agent/layer2_trigger.py | 19f66092169ea12c |
| The engine | volat-agent/burst_shadow.py | 4665355a16d86daf |
| The fire replay (any past day) | forensics/daybuilds/replay/code/replay_fires_v3.py | 184e95c8e9a0211d |
| The recorder | engine2_20260911/code/feed/ feed_live3_e1, raw_journal_live4_e2, book_door_live3_e1 | 6578f4403595ecbe, 17d2a70320428bce, 9752648d7c61bb9e |
| The recorder's launcher | engine2_20260911/code/feed/start_feed_live4_e2.sh | 909faf68ff67996f |
| The recorder's checker | work_LIVE3/checker_live3_v3.py | 53aa303921718321 |
| The weekly list job | work_LIVE4/roster/list_waiter_v2.sh, list_union_v1.py | dcc135052a1a4afb, da498093d23e7689 |
| The night tie (8 Oct) | work_LIVE4/jobs/nighttie_20261008_v70_ready.tmpl | (filled at filing) |
| The kept-state helpers | code/live_keep_*.py | section 5.4 |
| Each producer's edition, card, architecture document | registers/PRODUCER_EDITIONS.tsv; registers/CARD_<P>_V<n>.md; registers/ARCH_<P>_V<n>.md | section 7 |
| The plan | registers/LIVE_PLAN_V1.md | - |
| Today's numbers | volat_live_l0b/TIMING_20261008_0_1440.tsv, CHECK_20261008.tsv, 20261008/SIDE_0_1440.tsv; db/data_storage/layer2_fires_20261008.jsonl | read 05:05Z |
| The history of the work | hb/LIVE4.txt (every step, with its job and numbers) | - |

## Appendix A. What was built, in order (the live driver's editions)

Each edition is a new file (the one before is never written over); its docstring holds the full text. The producers were never changed: every edition changes only how the live layer feeds and calls them.

| Edition | What it added |
|---|---|
| 2 | speed in the replay and batch modes, no rule changed |
| 3 | the live day: live packs from the journal, minute by minute (proven by job 8811) |
| 4 | A6 carries its chain (no 15-day rebuild each minute) |
| 5, 7 to 10 | stage S2's minute calls (C1 to C5, C7 to C9, C12, D1, D2, D4, Z3) on the register in force; fixes for C2's and Z3's roster |
| 6 | memory: a reader's day pack not asked for in 10 minutes is let go |
| 11 | one failing producer never stops the others (FAILED file) |
| 12, 24 | the journal read through the tail readers v2 and v3 |
| 13 to 15, 17 | C10, NAUTILUS, COIN_C1, COIN_C3, COIN_C1B minute calls with their chains carried |
| 16 | a fix in the tie (the live file names) |
| 18 | the stop file |
| 19 | the fire list live: SIDE and Y3 |
| 20, 27 | A6's and C10's staged chain editions |
| 21, 22 | the 5 SHAPE producers at the fires |
| 23 | COIN_C10 at the fires |
| 25, 31 | memory: the peak in the console; the start's memory bounded |
| 28, 29, 33, 42, 47 to 49 | the book window (30 minutes of book in memory) and which producers may read under it (D1, C5, C12, D2, COIN_C10) |
| 30 | COIN_C1B reads its rules from the edition in force |
| 34, 35 | a failure says where; each reader gets its own copy of the cut |
| 36 | Z1 |
| 37 to 40 | the 25-level book live for D3 and D4, with guards |
| 41, 43 to 46 | the live forms of C4, C7, C1, C3 (the same values, their per-second data kept) |
| 50 | the kept state in the driver: C1, C3, C4, C7 |
| 51 | C6 through its kept state |
| 53 | BOOKLEAN |
| 54, 56 | STREAM_HEALTH live (its own at(T)); a stream is there from its file's first line |
| 55 | D5 (not live yet) |
| 57 | the proof wait, the missed count, each producer's rows written at once |
| 58 | the read ahead at T + 45 s |
| 60 to 62 | Y1 live with its carry over midnight; Y2 and COIN_C5 |
| 63 | the day by arrival (the store cut like Tardis's days, the spill) |
| 65 to 68 | kept state for B1, B2, B3, C13, NAUTILUS |
| 69, 70 | the read after the recorder's flush: 0 rows missed |
| 71 | groups: several processes for one live day |
| 72 | STREAM_HEALTH's kept state (1,163 ms to 239 ms a minute) |

## 13. HEALTH live (goal 4, step 2; edition 3 of this document, the design before code)

The owner): HEALTH edition 9 is in force (row 181 of registers/PRODUCER_EDITIONS.tsv; code/prod_HEALTH_v9.py 94af2d34d5f98a86; registers/CARD_HEALTH_V9.md).

### 13.1 Can HEALTH run on the live day alone? Yes, inside the day; three rules wait for 23:59
- Read from the code (prod_HEALTH_v9.py, functions count, state_of, outputs): inside the day (at(T), T before 23:59) the state OK or STALE and the warning MISSING_<n>:<who> use only the day's own minute ends 00:00 to T of the input producer's rows and the setting's level (registers/SETTINGS_HEALTH_V6.tsv, column level, fixed in the file).
- The 14 days before (LEVELS) are read only on the whole day (23:59): rule 10b (zero all day, mostly not zero before: STOPPED), rule 11 (NO_LEVELS flag), rule 12 (NEVER, beside). Live, LEVELS of D is given as not known ('LEVELS' without D: the code's own rule 15) until the night, when the night tie builds the whole day with LEVELS.
- So live HEALTH at T gives the same rows as HEALTH.at(T) of the backtest on the same input rows, for every T before 23:59.

### 13.2 What it reads
- 390 of HEALTH's 396 settings have their input producer live (31 producers). 6 settings wait: D5 (1) and Z2 (5) are not live (section 11). Their state reads 'not live' in the UI, never OK.
- Pairs: 243 coin settings x 81 coins + 147 market settings = 19,830 (setting, who) pairs; each gets one new input row at each minute end.
- Only the minute-end rows (rule 1b): the 5 s and 30 s rows of A1, A2, B1, C1, C3, C12, D1, D4 are not read.

### 13.3 Why not HEALTH.at(T) every minute as it is
- at(T) counts every minute end from 00:00 again: at 23:59 that is 19,830 x 1,440 = 28.6 million input rows, every minute, and it needs every input producer's rows of the whole day kept in memory.
- So the live form must be kept state: each pair's counts carried from minute to minute, one new row per pair per minute (19,830 rows a minute).

### 13.4 The kept state: two ways (FOR JUDGE: the choice)
- **(a) Recommended: HEALTH edition 10 = edition 9 with ONE change:** count() written as a fold, count_step(c, row) applied row by row in time order, count() = the fold from 00:00 (the same rules 1 to 8, the same lines, the same rows: the day build's rows byte for byte the same, proven by the guard's tie). The live helper code/live_keep_HEALTH_v1.py then imports the edition in force, keeps c per pair and calls the same count_step and the same outputs() each minute: one definition, one computation.
- **(b) Not recommended:** a helper with its own copy of the counting: a second computation of the same quantity (against the law).
- A producer edition is the JUDGE's (out of this lane's scope): LIVE4 writes nothing in HEALTH's code.

### 13.5 What is written
- Each minute: the state row of each pair ('<setting>', its flags with MISSING_<n>) only when the state or n changed since the minute before, plus the whole state every 60 minutes and at 23:59, in volat_live_l0b/<D>/HEALTH_0_1440.tsv (the built-day format). Every row of every name each minute would be about 30 names x 19,830 = 0.6 million rows a minute: not written.
- The reader (u2_read) takes the last whole state at or before T plus the changes up to T: the state at T, equal to at(T).

### 13.6 The warnings in the UI (with the UI lane)
- A state OK or STALE with MISSING_<n>:<who>: a warning beside the state, as the card writes it: "D3 S01, book depth: 3 minutes missing" (plain words from the settings' names). STALE only above the level plus 15 minute ends (rule 10c). STOPPED: no warning.
- FOR JUDGE: route the warning's display to the UI lane (u2_read, the Live tab).

### 13.7 Tests, smallest first
1. Planted: one setting, one coin, 60 minute ends: 0 missing; n = level; n = level + 15 (OK, warning); n = level + 16 (STALE, warning); quiet reasons only (OK, no warning); the input stamps stale. Expected rows written by hand, then equal to HEALTH.at(T) at every T.
2. One coin, one hour: livesim of 4 Oct minutes 0 to 59 (the 31 inputs live), HEALTH's kept rows against HEALTH.at(T) at T = 15, 30, 59.
3. Then the whole roster for the hour; then the ms a minute measured (no number before it is measured).
4. Then driver v73 = v72 with ONE change (HEALTH in KEPT), NAMES_<D>_v<n>.txt with HEALTH added (a new NAMES file).

### 13.8 Done when
'LIVE4 GOAL4 STEP 2 DONE' when the live HEALTH runs on a live day, its rows tie to at(T), and the UI shows the warnings.

## 14. Paper trading in the live layer (goal 8, step 3; the design before code)

The owner (8 Oct 07:38 Berlin, goal 8): the live layer will trade the strategies on paper, with every metric computed in milliseconds. PAPER F258: nothing trades with money, ever.

### 14.1 The law of the paper path
- An order is a row in a paper ledger file. Never an exchange call: the paper code imports no exchange client, opens no order endpoint, reads no key. A check refuses to start when any paper module's text names an order call or a key (the job's own pinned grep; the list in the code).
- Every number of a decision carries its stamps: a value is used at the fire's time t only when its as_of and its known_at are both at or before t.
- One definition per quantity: the cells, the gates, the size, the stop and the exit are the strategy's own functions (the walk's code, the recipe's numbers), the same code the backtest walk ran; the live path only calls them at the fire.

### 14.2 The path, step by step

| # | Step | Reads | Gives | Target ms | Measured today |
|---|---|---|---|---|---|
| 1 | See the fire | db/data_storage/layer2_fires_<D>.jsonl (the engine writes each fire at once), read every 0.1 s, complete lines only, the reader's own parse (prod_reader_fire_list_v1.py) | the fire: coin, t, window, side, fid, px | 100 (the poll) | not built |
| 2 | The fire metrics | the fire producers at the fire (step 4 of the plan: SIDE, Y3, Y2, COIN_C5, COIN_C10, BOOKLEAN, the 5 SHAPE) | their rows for this fire | under 1,000 (the plan's bar) | 15.9 s to 99.5 s today (they wait for the minute end; section 6) |
| 3 | The clock metrics | each metric's newest minute row at or before t (in memory, the live day) | the values at t, stamped | under 1 | not built |
| 4 | The words | each value's fifth or word as of D-1 (the fifths' cut points are fixed before the day: a lookup) | the fire's words | under 1 | not live (FIFTHS and L1 are not live: section 11) |
| 5 | The cells | each strategy's CELLS.csv: which cells hold the fire | the cells held, the agreement share | under 1 per strategy | not built |
| 6 | The gates | the recipe: agreement level (0.66), max open 5, one trade per 3 minutes, the event stop (30 minutes, market), the daily loss stop (2 stopped trades) on the ledger's state | take or skip, with the reason | under 1 | not built |
| 7 | The paper order | the recipe's size (margin 2,000 USD x 5) and stop (1.5 percent) | one ledger row: ENTRY | under 5 (written and flushed) | not built |
| 8 | The exit | each new trade price of the coin (the live trades stream) against the stop and the recipe's exit rule | one ledger row: EXIT, with the net | under 1 per price | not built |
| 9 | The account | the ledger | open count, day net, the gates' state | under 1 | not built |

The ms are targets, to be measured; no number is written as measured before it is.

### 14.3 The ledger
- Where: volat_live_l0b/<D>/_paper/PAPER_LEDGER_<D>.tsv, one per day, rows only added, each flushed at once.
- Columns: kind (SIGNAL, SKIP, ENTRY, EXIT), strategy, recipe sha16, fire fid, coin, side, t_fire_us, t_seen_us, t_decided_us, t_written_us, cells held, agreement share, the gate and its reason (SKIP), price and its source and stamp, size usd, stop price, exit reason, net pp, net usd, and the ms of each step (14.2).
- Two prices on each ENTRY: the backtest's rule (the price the walk used for that trade, so the night tie can compare) and the price at t_seen (what a real order would have met: the honest view). Which one counts for the account is the owner's choice (14.6).

### 14.4 How it is proven equal to the backtest
- Each night, after the day is built: the walk run on the built day with the same recipes gives TRADES_TAKEN; the ledger's ENTRY and EXIT rows must give the same trades (pid, coin, minute, cells, net). Any difference: a FAIL line with the trade and the cell, never a fix to a strategy.

### 14.5 Tests, smallest first
1. Planted fires: a small fire file with 5 fires whose cells, gates and exits are written by hand (one taken, one skipped by the gap, one by max open, one by the event stop, one exit at the stop); the ledger rows against the hand rows.
2. One coin, one hour: the replay of 4 Oct (the recorded day), one strategy, its ledger against the walk on the same hour.
3. Then every strategy for the whole replay day; then live beside the live day; the ms of each step measured and reported.

### 14.6 What waits on the owner
- Which strategies trade on paper (the 24 frozen as of 6 Sep: bed/STRATEGIES_ASOF_20260906_V4.md; or the ones the new layers give).
- Which entry price counts: the backtest's rule or the price at the moment seen.
- The words at the fire need FIFTHS and L1 live (not live today): steps 4 and 5 need them first.

### 14.7 Done when
'LIVE4 GOAL4 STEP 3 DONE' when this design is written (the code follows the owner's choices in 14.6 and the tests in 14.5).

## 15. THE FEED: what must change for it to be flawless, and the proof that lets us drop Tardis (V4, ARCH, 9 Oct 2026 07:3xZ)
and "okay, then please update that in the architecture document of the feed and then
give it to live4". The audit: work_ARCH/audit/AUDIT_FEED_V1.md 5e6a48d7288e9d82 (the code in force read line by line; the journal and its
health files measured). Owner of every change: LIVE4. Every change to the running recorder: its plan, ARCH's YES, a test recorder beside
it first, the exact change shown to the owner, then a planned restart (a restart leaves a hole in every stream).

### 15.1 What works (measured 8 and 9 Oct)
- Every stream for the 80 coins (trades, aggTrades, bookTicker as 'quotes', book_diff, derivative ticker, open interest, klines,
  top long-short, the all-market liquidations), 69 Hyperliquid coins, Deribit DVOL; parse errors 0, writer drops 0; about 20 percent
  of one core, 1.3 to 1.5 GB.
- The order book: each update checked against the one before (pu = last u), a break written ('g') and healed from a snapshot, the book
  checked against the exchange every 5 minutes ('r').

### 15.2 What must change (in order)
| # | change | why (measured) | how | restart |
|---|---|---|---|---|
| C1 | the journal leaves the internal disk every day | 23.3 GB a day since 7 Oct; internal disk 446 of 927 GB, the owner's alert at 480; the mover that linked old days to the Expansion stopped after 4 Oct | each closed day moved (WDBLACK now, the new SSD later), sha16 read back, a link left as before (DSK with LIVE4) | no |
| C2 | drop the price-0 rows | BTC 9 Oct: derivative_ticker 913 of 25,363 rows last_price 0; trades 3,023 of 640,299 price 0; Tardis has none | FEED_TRADE_ZERO_DROP=1 (exists, off) | yes |
| C3 | open interest every 6 s a coin | today about every 39 s (one serial REST loop) | FEED_OI_FIXED=1 (exists, off) | yes |
| C4 | DVOL's hourly value final, not provisional | the first value seen in the hour is kept | FEED_DVOL_FINAL=1 (exists, off) | yes |
| C5 | smaller trade sockets | trade and aggTrade sockets carry 40 coins each; 8 Oct aggTrades lost 698,987 ids (2.0 percent) in 1,349 gaps | FEED_TRADE_MAX=5, and the same split for the aggTrade/kline/markPrice sockets | yes |
| C6 | every gap marked in the journal | no row marks a socket's disconnect or reconnect or a writer drop; raw trade ids are not checked (43 missing in a BTC sample of 640,299) | a marker row per connect, disconnect and drop; trade id gaps counted per coin | yes |
| C7 | the 25-level book rebuilt from book_diff | no 25-level snapshot rows since 7 Oct (FEED_BOOK25_ROWS=0); the rebuilding reader was not found | one reader (snapshot + every diff, the 'r' replace rule), its output equal to Tardis' book_snapshot_25 | no (a reader) |
| C8 | the writer in its own process, a spool on disk | one process for parser, writer, REST, health; a writer 256 MB behind drops the oldest lines (counted, not marked), or all 36 sockets pause | a writer process with a spool; each message parsed once | yes |
| C9 | no torn files | the outage of 25 Sep left trades_BTCUSDT_2026-09-25.csv.gz torn (gzip: unexpected end of file; rows to 05:52:45) | each gzip member closed and synced at its flush; a crash loses at most the last second | yes |
| C10 | the recorder restarts itself | the computer stopped on 25 Sep: nothing recorded from 25 Sep 05:52:45 to 28 Sep 19:24:31 (BTC trades), about 3.6 days | a watchdog restarts the recorder within 10 s; an alert to the owner when a stream is silent 60 s | yes |
| C11 | a SECOND RECORDER on the M1 Mac (8 GB; the recorder needs 1.3 to 1.5 GB) | one machine is one point of failure (the 3.6 days) | the same streams recorded on the M1 over its own network link; the two journals merged by exchange id, each gap filled from the other | no (a new process on the M1; the owner's yes) |
| C12 | refill what can be refilled | 25 Sep 05:52 to 28 Sep 19:24 and 8 Oct's lost aggTrades | trades and aggTrades from Binance's public archive, marked as refilled; the book cannot be refilled | no |
| C13 | a watermark file at each flush | the live layer waits 1.8 s for proof and 0.3 s for the flush | the newest arrival time on disk written at each flush | yes |
- A NAME TRAP for every reader: the journal's 'quotes' is Binance's bookTicker = Tardis' book_ticker; Tardis' 'quotes' is the top of the
  0 ms book, rebuilt from book_diff (C7).
- bookTicker's 'u_gaps' counter (306.9M of 315.6M messages on 8 Oct) is not a fault: bookTicker skips book update ids by design; it
  cannot detect a loss.

### 15.3 THE PROOF: when the feed may replace Tardis
- EVERY DAY, a check of the closed day against Tardis (board f5 and f7): per coin and stream, trades and aggTrades by id (100 percent, or
  each missing id inside a marked gap), bookTicker by update id, the 25-level book rebuilt (C7) equal to Tardis' snapshots at every Tardis
  timestamp, derivative ticker, open interest and liquidations row for row within the time law; the arrival stamps monotonic; the clock
  offset under 20 ms (checked hourly).
- PASS = no unmarked difference. 14 days in a row PASS (board f7), with C1 to C11 in force, then the owner decides whether Tardis is dropped
  for the days after; until then Tardis stays the backtest's source.
- The live layer reads only rows the check would pass: price-0 rows skipped until C2 is in force.

### 15.4 The order of work (LIVE4; the owner's 'okay' of 07:3xZ is the go for the plan; each restart's exact change goes to the owner first)
1. C1 now (no restart). 2. C2, C3, C4, C5 at the next planned restart, 00:00Z, after a test recorder beside the running one shows them
   right. 3. C7 and the daily check (15.3), on a day both have. 4. C6, C9, C10, C13 in one recorder edition, tested beside. 5. C8.
6. C11 on the M1 (the owner's yes). 7. C12.
