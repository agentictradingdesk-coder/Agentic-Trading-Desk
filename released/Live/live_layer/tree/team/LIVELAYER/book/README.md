# live_book (BUILD1 for LIVE4, the owner; 23 Oct 2026; the owner's live order ; BUILD_PLAN_LIVE_METRICS_B2_V1 batch 2b, LAB1 PASS)

## Design note (research-tool-design V4, section 1)
1. QUESTION: what are the top 25 bid and ask levels of each coin's Binance futures book right now, and the book imbalances D3 / D4 on them?
2. UNIT: one book row = one depth event (depth@100ms) applied to the coin's live book: its top 25 a side; one D3 / D4 row per coin and
   minute as their producers define it.
3. KNOWN AT: the recv_wall_ns of the depth event (the book after it is known when that event is received). A coin's book is UNKNOWN until
   its first snapshot and after a broken chain until the next one: those events give no row and are counted, never guessed.
4. INPUTS: the recorder's live depth and depthSnapshot rows (feed_v2, read as it is written, the shadow's follower rule); THE BOOK RULE is
   LIVE4's feed_v2_book.Book (LAB1 PASS 08:36Z, 97e18232), IMPORTED by sha16, never re-coded. SETTINGS: levels 25.
5. NOT IN IT: no trade, no alarm, no order; the book view for the UI is a file written whole once a second.

## Proof before any value uses it (the owner: match Tardis over a full day)
- P1 (the rule): the live book fed the day's depth rows in the order they were received = read_book25 on the sealed day (LIVE4's reader),
  every row, every coin (equal by construction when the same Book is fed the same rows: proven, not assumed).
- P2 (the external check): the live book = Tardis book_snapshot_25 at every Tardis row with an equal exchange time E, all 50 levels, ALL
  84 coins, one FULL real day (LIVE4's 22 Oct proof was 8 coins); every difference named (a hole, a broken chain, a missing snapshot).
- P3 cost: 84 books at the live rate under 100 MB and under 10 percent of one core, on a real day replay; else its own process.

## Questions for LIVE4 (owner) before code
- Q1: in the shadow (one more follower stream: depth + depthSnapshot) or its OWN process with its own lock and health (com.volat.live_book)?
  BUILD1's advice: its own process: 840 depth events a second must never slow the trade path of the live layer.
- Q2: the proof day. BUILD1's reading (16:2xZ): 22 Oct cannot be a full day (books only from 16:47Z, 8 coins with snapshots); the first
  FULL day with scheduled snapshots for every coin is 23 Oct (LIVE4 23 Oct). Tardis book_snapshot_25 lives in the daily union
  ${HOME_DIR}/volat_store/tardis_union_y26/binance-futures/book_snapshot_25_<SYM>_<YYYY-MM-DD>.csv.gz (today up to 2026-10-22).
  So P2 runs on 23 Oct once its feed_v2 day is sealed and its union lands; until then P1 and P3 run on 22 Oct's 8 coins.

Then: D3 (16 settings) and D4 (12) from their producers, imported by sha16, tied to the built day the same way, then the book view file.

## Answers and the process (BUILD1 17:5xZ)
- Q1 (LIVE4 16:16:55Z): OWN PROCESS com.volat.live_book: live_book_proc_v1.py (own lock live_book.lock, health.json every 10 s,
  marks.tsv: SNAPSHOT_USED and CHAIN_BREAK lines, book_view.json whole each second), nice 5, depth + depthSnapshot through
  feed_v2_read.follow_declared only, Book imported (97e18232).
- Snapshots: one per coin per hour at minutes 25:57 to 30:54 (src rest_snapshot_sched; 23 Oct 15Z, 16Z, 17Z: 84 of 84 each; my 17:5xZ
  'first 5 min' reading was wrong, corrected 18:07Z). So a book starts only from them: a start in the first max_catchup_min (40) minutes
  reads that hour (streamed); a later start follows the next hour (a whole hour of depth is about 1 GB: never read at once). A coin with no
  book keeps only its last 300 depth rows (smoke 2 with 4000 held 230 k rows, 945 MB). A broken chain waits for the next snapshot.
- Order: rows are fed only below min(watermark of both streams), sorted by (receive time, snapshot first), as P1.
- Tests: test_live_book_proc_v1.py W1-W4 + mutant no_wm (caught); test_live_book_v1.py P1/P3 + mutant no_buffer.
- Owed: the smoke on the real feed (RSS, CPU, steps), D3/D4, P2 against Tardis on 23 Oct once its union lands.
