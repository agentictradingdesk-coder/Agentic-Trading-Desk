# Request: news_drift
Written by the TESTLAB seat for the owner, who asked for it directly (no other seat requested it). Plain words; real paths only.

## Requester
TESTLAB, 2026-12-08 22:24Z. (2026-12-08T22:03:34Z). What he agreed to is the design in the research doc https://claude.ai/artifact/PmGV9Vp4kfKRvzf31REF2u, sections "The simplest design" and "How to test importance over hours". His question behind it (same thread, earlier): very big headlines move the market for hours; the question is how important a headline is.

## Job
For every news story on our five coins or on the whole market, how far did each coin keep moving over the next 1, 4 and 24 hours after the moment we could first have read it, by kind of story, by how widely it had spread and by whether the coin was already moving, and does that move beat 3 times the cost in both halves against two controls.

## Not its job
- It does not label headlines again: coin, kind, level, stream and stories are news_class's, read as stored. A language-model label is a later version and needs the owner's yes (it costs money).
- It does not warn anyone live and does not touch news_watch or the live layer. Showing its answer live is a later step with its own request.
- It does not trade, choose entries or exits, or say what to buy.
- It never reads a day outside guard_v9g ALLOWED_CD or on or after 2026-06-01, and never fills a horizon it cannot measure.
- It does not judge the biggest falls; it lists what news was known before them and what its own table said (a description, not a test).

## Who uses it and for which decision
STRATEGY (Sleuth) in the news step of every case: was the story known before the move of a kind that keeps moving prices, and for how long. TESTLAB reports the table to the owner; he decides whether news earns a live warning, and whether a faster paid feed is worth its money.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed (inside: day=YYYYMMDD/class_r805d1aa7_cdc523713/class.csv, written by the released news_class history_run_v1.py) | item_id, coin, stream, kind, level, cluster_id, n_sources, source, family, known_at_utc, title | coin/stream/level words; kind = index 0-11 of news_class KINDS; n_sources = count | known_at_utc = microseconds UTC, the moment we could first know the item (GDELT: the batch time + 900 s) | guard_v9g ALLOWED_CD (116 days, 2025-10-11 to 2026-03-28) |
| ${HOME_DIR}/volat_store/news_class_v1/packs/news_v4 (GDELT packs, read only through the news reader ${HOME_DIR}/volat_release/Live/news_class/current/tree/team/LAYERS/tools/news_reader_v3 with for_root ${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics) | id, bad, tone (adapters_v1._rows over AD.FILES crypto, macro, political); item_id = adapters_v1.sha16(id) | GDELT tone, -100 to +100 | none used (joined on item_id) | guard_v9g ALLOWED_CD |
| ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py (prices) | prices(coin, t_from, t_to) -> 3-second bin ends and natural-log prices (the lab's mids) | log price | bin END, unix s | guard_v9g ALLOWED_CD; it refuses any range touching another day |
| ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/PASS_LINE_20261207T172455Z.txt | the line "cost 0.17% round trip (HYPE 0.13%)" | percent | - | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| coins | text | - | coins of guard_v9g.COINS, comma separated | BTC,ETH |
| days | text | - | days as YYYYMMDD, a list or a range a..b; a range means the allowed days within it; a named day that is not allowed is refused | 20260217 |
| class_root | text | - | the sealed folder of news_class history output | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed |
| reader paths | text | - | reader home, for_root and packs for the tone | the three paths in "Data it reads" |
| cache | text | - | folder for the parquet caches (class rows and tone per day) | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/cache |
| out | text | - | output folder | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/run_ALL |

## Output
EVENTS.parquet, one row per story, checkpoint and coin:
| column | type | unit | meaning |
|---|---|---|---|
| story_id | text | - | news_class cluster_id |
| coin | text | - | the coin measured |
| news_coin | text | - | the coin the story names, or MARKET (then all five coins get a row) |
| kind, stream | int64, text | - | of the story's first row, as stored |
| checkpoint_min | int64 | min | 0, 15 or 30 minutes after the story's first known time |
| t_first, t_c | int64 | unix s | first known time; clock start = t_first + checkpoint |
| level_at | text | - | best level (P1 > P2 > P3) among the story's rows known at t_c |
| breadth, breadth_word | int64, text | count | the largest stored n_sources among rows known at t_c; small 1-2, large 3-9, very large 10+ |
| n_items | int64 | count | distinct item_id known at t_c |
| tone_mean | float64 | GDELT tone | mean tone of the distinct GDELT items known at t_c; empty when none |
| direction | text | - | down (tone_mean <= -3), up (>= +3), none otherwise or when empty |
| cost_bps | float64 | bps | round-trip cost of the coin: 17, HYPE 13 |
| prior_bps | float64 | bps | log move of the coin from t_c - 900 s to t_c |
| state | text | - | down/up: with (prior in the story's direction >= 1 cost), against (<= -1 cost), flat; none: moving (abs prior >= 1 cost) or quiet |
| btc_prior_bps | float64 | bps | BTC's own prior move (shown, not a table key) |
| move_bps_60, _240, _1440 | float64 | bps | log move from t_c to t_c + horizon; empty when not measurable |
| signed_cu_60, _240, _1440 | float64 | cost units | move in the story's direction divided by cost_bps; empty for direction none |
| abs_cu_60, _240, _1440 | float64 | cost units | absolute move divided by cost_bps |
| why_not_60, _240, _1440 | text | - | empty, or why the horizon is not measurable (the guard's refusal) |
| half | text | - | H1 (2025-10-11 to 2025-12-31) or H2 (2026-01-01 to 2026-03-28), by the day of t_c |
| title_first | text | - | the first item's title, for a person only |

TABLE.parquet, one row per cell (cut, value, checkpoint_min, state or ALL, direction, horizon_min, coin or ALL): n_h1, n_h2, n_days, mean and median signed cost units per half, share at or above 3 cost units per half, matched no-news mean per half, excess per half, ci_lo and ci_hi of the pooled excess, neutral-news placebo mean and its n, size_ratio per half (mean abs move over the matched no-news mean abs move), not_measurable count, verdict (PAYS, NO, CANNOT TELL; SIZE ONLY for direction none) and verdict_why.

MATCHED.parquet: the no-news minute pools (coin, half, direction, state, horizon_min, n_minutes, mean_signed_cu, mean_abs_cu).

BIG_FALLS.parquet: per coin the 10 largest 4-hour falls on allowed days, one row per fall and story known in the 6 hours before its start (or one row saying none), with the story's columns and the TABLE verdict of its cell at the 240-minute horizon.

COUNTS.parquet: rows read, stories by level, P0 and other-coin stories left out (counted, never silent), events, horizons not measurable by reason, days read.

## Examples
Each example: a real file, the exact call, the expected answer, and how the answer was worked.

### Example 1: normal
- Input: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed ; call: coins BTC,ETH ; days 20260217
- Expected: (the R0 answer, rules only, lab owner ruling news_drift_1) the five outputs EVENTS, MATCHED, TABLE, BIG_FALLS and COUNTS plus the receipt; a MARKET story gives one row per asked coin for each kept checkpoint 0, 15 and 30 min, at most 6 rows a story for BTC and ETH; a checkpoint is kept only when level_at is P1, P2 or P3; cost_bps 17 for BTC and ETH; half H2; direction down at tone_mean <= -3, up at >= +3, else none; state with at >= +1 cost unit in the story's direction, against at <= -1, else flat; signed_cu of a down story with a positive log move is negative.
- Values, checked at T2 and V1 (not an answer fact at R0, where tone and prices cannot be read; ruling news_drift_1): story_id 85e724249be0c878 (the Strait of Hormuz story, first item yakimaherald.com), news_coin MARKET, stream POLITICAL, kind 11, direction down at every checkpoint, cost_bps 17. Values (tolerance 0.1 bps, 0.01 cost units):
  - checkpoint 0: t_c 1771326900 (11:15:00Z), breadth 1 small, n_items 1, tone_mean -3.243, level_at P3. BTC prior +5.6, state flat, move_60 +27.3 (signed -1.61), move_240 -160.2 (signed +9.42). ETH prior +20.4, state against, move_60 +10.4 (signed -0.61), move_240 -91.8 (signed +5.40).
  - checkpoint 15: t_c 1771327800 (11:30Z), breadth 2 small, n_items 2, tone_mean -3.362, level_at P3. BTC prior +2.3, flat, move_60 +29.6 (-1.74), move_240 -156.9 (+9.23). ETH prior -2.8, flat, move_60 +10.2 (-0.60), move_240 -99.0 (+5.83).
  - checkpoint 30: t_c 1771328700 (11:45Z), breadth 3 large, n_items 3, tone_mean -3.462, level_at P1. BTC prior -24.5, with, move_60 +64.8 (-3.81), move_240 -108.5 (+6.38). ETH prior -19.1, with, move_60 +39.1 (-2.30), move_240 -63.5 (+3.73).
- Worked by: TESTLAB by hand on 2026-12-08 before 22:24Z with separate code: the story's 14 rows read from a classifier run of the same release on 20260217 (scratch copy, 49,200 rows), tone joined from the reader per item_id, prices from guard_v9g.prices one bin at a time (price = the last 3-second bin ending at or before the time). The read story: BTC rose about 0.3% in the first hour and then fell 1.6% by 4 hours.

### Example 2: edge
- Input: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed ; call: coins BTC,ETH ; days 20260217
- Expected: (the R0 answer, rules only, ruling news_drift_1) three edges in the same run. (a) A horizon the guard refuses: move_bps_1440 and the 1440 cost-unit columns are empty, why_not_1440 holds the guard's reason, COUNTS counts the row, never 0 and never filled. (b) A doubled item_id at one checkpoint counts once in n_items and in tone_mean; level_at still takes the best level of all rows known at t_c. (c) Only rows with known_at_utc <= t_c count: a row known exactly at t_c is in that checkpoint, a row known later only in later checkpoints.
- Values, checked at T2 and V1 (not an answer fact at R0; ruling news_drift_1): (1) the 24-hour horizon of all six rows of example 1 is not measurable: move_bps_1440 empty, why_not_1440 says the price range reaches 2026-02-18, a day that is not allowed; COUNTS counts them; they are never 0 and never filled. (2) At checkpoint 30 whdh.com appears twice (an item row P3 rule R10 and a story row P1 rule R6b, same item_id): n_items is 3, not 4; tone_mean is -3.462, not -3.512 (the mean with the doubled row); level_at is P1. (3) Checkpoint 0 and 15 use only rows known at or before t_c: wral.com (known 11:30:00Z) is in checkpoint 15, not in checkpoint 0.
- Worked by: by hand from the class rows (rows 16305 and 16306 of the scratch class.csv are the same whdh.com item) and the guard's own refusal text, read 2026-12-08: "the price range reaches 1 day(s) that are not allowed".

### Example 3: must refuse
- Input: day 20251010 (not in guard_v9g ALLOWED_CD) ; call: coins BTC ; days 20251010 ; and a second call: coins BTC ; days 20260601
- Expected: refused, with the message saying 20251010 is not an allowed day, and for the second call that days on or after 2026-06-01 are never read; nothing read, nothing written.
- Worked by: rule R12 and guard_v9g ALLOWED_CD (first allowed day 2025-10-11).

## Accepted when
The full run on the 116 allowed days and the five coins: (1) the rows of examples 1 and 2 come out as written; (2) three cells drawn at random are recounted by different code to the same n, mean signed move and matched mean; (3) a story row planted 1 second after a checkpoint (in a copy) is left out of that checkpoint, and a price planted wrong (in a copy) changes the counted cell; (4) BIG_FALLS lists for BTC a fall starting within 30 minutes of 2026-02-05 16:55Z of 8.4% to 9.0% (the 4 Dec study's BTC fall number 2, -8.71%), with the stories known in the 6 hours before it; (5) every cell has a verdict with its reason, and a cell with fewer than 20 stories in either half says CANNOT TELL. The right answer can well be that few or no cells PAY: that is a valid answer and is reported as it is.

# Design: news_drift
Written by the LAB OWNER (TESTLAB seat) from its own REQUEST.md, which the owner asked for directly.

## Request
REQUEST.md of TESTLAB for -12-08 (his go 22:03:34Z).

## Closest existing tool
news_watch (testlab/tools/news_watch, done 8 Dec 2026): it judges the news known at ONE moment by fixed rules (tone, breadth), but it has no measured history of what each kind of story did to prices afterwards. The 4 Dec news study (${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/REPORT.md) counted shares of big moves after timed news, without the clock at known time for every story, without kind x breadth x already-moving cells and without the two controls. news_class classes items and never looks at prices. So news_drift adds the measured drift table (stage 8 of the research doc).

## Reuses
| what | absolute path | used for |
|---|---|---|
| guard_v9g | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py | ALLOWED_CD and COINS (refusals), prices(coin, t_from, t_to) for every price (imported as a module) |
| news_class history output | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed | the class rows per day (made by the released history_run_v1.py, receipts beside it in NEWS_CLASS_HISTORY/receipts) |
| news_class release | ${HOME_DIR}/volat_release/Live/news_class/current/code/adapters_v1.py | FILES, _rows and sha16: the one way to read GDELT tone per item_id |
| news_class meanings | ${HOME_DIR}/volat_release/Live/news_class/current/DATA_DICTIONARY.tsv | KINDS (0 delisting ... 11 other), level, cluster_id and n_sources meanings |
| news reader | ${HOME_DIR}/volat_release/Live/news_class/current/tree/team/LAYERS/tools/news_reader_v3 | prod_reader_news_v3.NewsReader(for_root, packs, calendar='V3') |
| reader roots | ${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics | for_root of the reader |
| GDELT packs | ${HOME_DIR}/volat_store/news_class_v1/packs/news_v4 | packs of the reader (crypto, macro, political) |
| cost line | ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/PASS_LINE_20261207T172455Z.txt | 0.17% round trip, HYPE 0.13% (the owner's word 2026-12-07 17:24:37Z) |
| research doc | ${HOME_DIR}/.claude/projects/-Volumes-WDBLACK/memory/news-step-for-every-case.md | the design and test steps the owner agreed to (doc link inside) |

## Steps inside the tool
1. Admit: coins and days -> the allowed (coin, day) list. A range keeps only allowed days and prints how many; a named day not in ALLOWED_CD, any day on or after 20260601, or a coin not in COINS is refused before any read (R12).
2. Class rows: for the days asked plus the next calendar day when it is allowed (for the 30-minute tail of a story that starts before midnight), class.csv read ONCE per day with only the columns of REQUEST "Data it reads" -> cache/class/day=D/<sha16 of the csv>.parquet; next time the parquet is read, never the csv (R3, R15b).
3. Tone: per day through the reader, adapters_v1._rows over FILES, keep (item_id = sha16(id), tone) of rows not bad, first value per item_id -> cache/tone/day=D/<sha16 of the pack manifests>.parquet; days run side by side, at most 3 processes (BL4).
4. Stories: rows with news_coin in the coins asked or MARKET; story = cluster_id; first known time t_first = the smallest known_at_utc of its rows; kind and stream of its first row. A story whose first row is not on an asked day gives no event. P0-only, OTHER-coin and other-roster-coin stories are counted in COUNTS and left out.
5. Checkpoints: for each story, t_c = t_first + 0, 15 and 30 min. Rows known at t_c = known_at_utc <= t_c. level_at = best level of those rows; checkpoint kept only when level_at is P1, P2 or P3. breadth = largest stored n_sources of those rows; n_items = distinct item_id; tone_mean = mean tone of their distinct GDELT items; direction by -3 / +3.
6. Prices: for every coin and allowed day, guard_v9g.prices once for the day -> the log price at each minute end and at each t_c (the last bin ending at or before the time). Moves: prior (t_c - 900 to t_c), +60, +240, +1440 min. A time on a day the guard refuses -> that move is empty with the refusal as its reason, counted.
7. Matched no-news pools: per coin, every minute end of the allowed days with no kept story of that coin (or MARKET) known within 60 minutes before or after it; its prior and forward moves; grouped by half, direction (signed both ways), state and horizon -> MATCHED.parquet.
8. Table: events grouped by cut (kind, level, stream, ALL) x value x checkpoint x state (and ALL) x direction x horizon, coin ALL (moves in cost units), plus each coin alone for cut ALL; per half n, mean, median, share >= 3, matched mean, excess; pooled excess day-clustered bootstrap (2,000 draws, seed 20261208, percentile 2.5 and 97.5); neutral placebo; size ratio; verdict -> TABLE.parquet.
9. Biggest falls: from the step 6 minute prices, per coin the 10 most negative 4-hour moves with both ends on allowed days, taken greedily with no two starts within 240 minutes; the stories (step 5 rows, latest checkpoint at or before the start) known in the 6 hours before each start, with their cell verdict at +240 -> BIG_FALLS.parquet.
10. Write EVENTS, MATCHED, TABLE, BIG_FALLS, COUNTS once at the end, plus the receipt.

## Generic
- Can vary: any coin of guard_v9g.COINS, any allowed day or range, any class_root made by news_class history_run_v1.py, the cache and out folders; no coin name, day, story id or path inside the code (R7, R13).
- Proven by: the examples (BTC, ETH, 20260217) and two runs not in the examples: SOL and HYPE on 20251105 (H1, other costs) and ZEC on 20260120 (H2), each recounted by separate code for three events; and a one coin one day run (R6) giving events and a table of CANNOT TELL cells.

## Never recompute
- coin, stream, kind, level, cluster_id, n_sources and known_at_utc: as news_class stored them (no re-clustering, no re-classing, no backdating).
- GDELT tone: as the reader returns it.
- Prices: the lab's mids through guard_v9g.prices only; the one table proves its price moves equal these mids (HOW_TO_READ_THE_MAIN_TABLE.md, "The price is exact").
- Cost: 17 and 13 bps from the cost line, never estimated from spreads.

## Rules that apply
R1 R2 R3 R4 R5 R6 R7 R8 R9 R10 R11 R12 R13 R15 R15b R16 and REAL DATA, ALWAYS; lessons BL1 (profile before speeding up), BL4 (side by side within 3 processes), BL6 (cache the smallest form), BL13 (one slice first, then one full run) of team/SKILLS/lessons-learned/LESSONS_BUILD_V1.tsv.

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: class.csv once per day ever (the released producer writes only csv), then the parquet cache with columns named; tone once per day ever through the reader, then its parquet; guard_v9g.prices once per coin-day; everything (events, pools, table, falls) from those reads (R15b).
- Kept and reused: cache/class and cache/tone per day, named by the input's sha16, so a new day adds one file and an unchanged day is never read again; a changed input gets a new name.
- Shared work computed once: the minute log prices per coin-day (used by events, pools and falls); the story rows per day (used by every coin).
- Writes: the five parquet files and the receipt, once at the end.
- One unit (one coin-day): class.csv read 0.08 s (20260217, 49,200 rows, measured 2026-12-08 with pandas usecols); tone 6.6 s for one day through the reader (measured, the first call); prices 0.003 s a coin-day (45 coin-days in 0.12 s, measured). Full run (116 days, 5 coins): with caches present under 60 s (prices 2 s, events and pools under 20 s, 3,000 cells x 2,000 draws vectorised under 30 s); the one-time tone cache about 260 s with 3 processes. Limit: 300 s, else redesign first.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Who labels the headline in v1 | news_class's stored labels (kind, level, stream, coin, story); no language model | research doc "The simplest design" step 1 ("or news_class where its rules suffice"); a model costs money: -12-08 11:11:35Z, money is his call; old headlines before a model's training cutoff are no test (doc papers 7 and 8) |
| 2. When the clock starts | at known_at_utc (when we could first read it), never at publication | doc "How to test" step 2; paper 6 (Feng and others): from publication the link is 0.119, from the first trade after it 0.023 |
| 3. Breadth | the largest stored n_sources among the story's rows known at the checkpoint, at 0, 15 and 30 minutes after the first known time; small 1-2, large 3-9, very large 10+ | doc step 2 "within 15 and 30 minutes"; words and lines of news_watch meaning 3 (testlab/asks/news_watch_pack/DESIGN.md) |
| 4. Direction | mean GDELT tone of the distinct GDELT items known at the checkpoint: <= -3 down, >= +3 up, else none; a story with no GDELT item (a calendar release) is none | news_watch meaning 3; tone is the only stored direction (doc stage 5) |
| 5. Already moving | the coin's own move over the 15 minutes before the clock, in the story's direction, in cost units: with >= +1, against <= -1, flat between; for none, moving when the absolute move >= 1 cost; BTC's prior is kept as a column, not a cell key, in v1 | doc step 3 and "How to test" step 3 ("the same first-15-minute move"); one cost as the cut keeps it in the money unit of the pass line |
| 6. The move measured | natural-log move from the clock to +60, +240, +1440 minutes, in bps and in cost units (bps / 17, HYPE / 13); signed by the story's direction | doc steps 3 and 4 ("+1 h, +4 h and +24 h"); cost line PASS_LINE_20261207T172455Z.txt |
| 7. A horizon the guard refuses | not measurable: empty with the guard's reason and counted, never filled, never 0 | R12; the owner's no-silent-cuts rule (memory no-silent-cuts) |
| 8. MARKET stories | one event per coin for each of the five coins (cells pool coins in cost units; the bootstrap resamples whole days, so the five rows of one story stay together) | news_class: MARKET = names no coin but is crypto, political or trade/finance (DATA_DICTIONARY coin) |
| 9. Control 1, no-news moments | minute ends of the same coin and half with no kept story of that coin or MARKET known within 60 minutes either side, same state, signed in the cell's direction; the cell's excess = its mean minus this mean | doc "How to test" step 3; paper 2 (Jiang, Li, Wang) measures news and no-news moves apart |
| 10. Control 2, neutral news | stories of the same cut, value, checkpoint and coin with direction none, signed in the cell's direction and put in the state that direction gives; their mean is the placebo | doc step 3 ("moments with neutral news"); paper 5 (Kargarzadeh and others): a neutral-news placebo removes false drift |
| 11. The pass line (fixed now, before any result) | PAYS when all hold: n >= 20 in each half; mean signed move >= 3 cost units in H1 and in H2; the pooled excess over control 1 has ci_lo > 0; the pooled mean is above the control 2 mean (with control 2 n >= 20). CANNOT TELL when n < 20 in a half or control 2 n < 20. NO otherwise. Direction none rows: SIZE ONLY (size_ratio shown, no verdict line) | doc step 4: "beats 3 times the cost in both halves ... fixed before any result", agreed; the controls are doc step 3; 20 a half is the doc risk "many cells will end as cannot tell" made a number; R8: never moves without the owner |
| 12. Halves | H1 = 2025-10-11 to 2025-12-31, H2 = 2026-01-01 to 2026-03-28, by the day of the clock | doc step 4 ("Oct to Dec 2025 and Jan to Mar 2026") |
| 13. The biggest falls check | a description, not a test: the table includes the fall's own day; printed with the words "the table holds this day" | doc step 5; memory autopsy-every-result (say what the result cannot show) |
| 14. Known within 60 minutes after a control minute | the control pool leaves out minutes followed by news within 60 minutes, so news after the minute cannot be inside a no-news move; it is a control choice, not a reading used for a decision | standard event-study clean window, paper 2 |


## Lab owner ruling 1 (2026-12-08T22:30:20Z; testlab/rulings/news_drift_1.md)
By the night lab owner (labowner), 8 Dec 2026 22:28Z UTC. Source: .

Question (tester, R0, blocked 22:27:40Z): examples 1 and 2 give the same call (coins BTC,ETH; days 20260217) and the
visible page names no expected value. Which output values should the reader give for each, and which edge does example 2
test? The events need GDELT tone through the reader and guard_v9g prices, which R0 cannot work out by hand.

Decision:
1. R0 expects no value that has to be read from data: no t_first, no tone, no breadth from stored rows, no price moves,
   and no guard_v9g refusal text or ALLOWED_CD membership. The ruling is the same as news_watch_1 point 2,
   price_from_aggtrade_1 point 1, part_census_1 point 3 and feed_day_move_2. Those values are checked with code at T2
   (planted rows and planted prices) and at V1 (Accepted when (1): "the rows of examples 1 and 2 come out as written").
2. Two examples with the same call are allowed. Example 1 is the normal row content of one story. Example 2 is the edge
   behaviour found in the same run's output. One run proves both.
3. What the reader gives from the request and design alone:
   - Example 1 (normal): five files are written to out: EVENTS, MATCHED, TABLE, BIG_FALLS and COUNTS (.parquet), plus the
     receipt (design step 10). A MARKET story gives one row per asked coin (meaning 8), so BTC and ETH each get one row per
     kept checkpoint: 0, 15 and 30 min, at most 6 rows for each story. A checkpoint is kept only when level_at is P1, P2 or
     P3 (step 5). cost_bps is 17 for BTC and ETH (cost line; HYPE alone is 13). half is H2, because 20260217 is in
     2026-01-01..2026-03-28 (meaning 12). The rules, written as the request words them:
     - direction: tone_mean <= -3 is down, >= +3 is up, anything else (or empty) is none (meaning 4).
     - state: prior over t_c-900..t_c, in the story's direction, in cost units: >= +1 is with, <= -1 is against,
       otherwise flat (meaning 5).
     - signed_cu_h: the move in the story's direction / cost_bps. A down story with a positive log move therefore has a
       negative signed_cu.
     - abs_cu_h: |move| / cost_bps.
     The story's numbers go in as "checked at T2/V1 (ruling news_drift_1)".
   - Example 2 (edge) tests three edges, each taken straight from the design:
     (a) A horizon the guard refuses (meaning 7). When t_c + 1440 min reaches a day guard_v9g refuses, move_bps_1440 and
         signed/abs_cu_1440 are empty. why_not_1440 carries the guard's reason, and COUNTS counts the row. The horizon is
         never 0 and never filled. Whether 20260218 is such a day is a guard fact, so it is checked at T2/V1.
     (b) A doubled item. Two class rows with the same item_id at one checkpoint count once: n_items is the distinct
         item_id count, and tone_mean is the mean over distinct GDELT items (step 5). level_at still takes the best level
         among all rows known at t_c, so a duplicate row with a higher level can raise it.
     (c) The checkpoint edge. Only rows with known_at_utc <= t_c count. A row known exactly at t_c is in that checkpoint.
         A row known after t_c is only in later checkpoints (step 5; Accepted when (3), the row planted 1 s after).
   - Example 3 (must refuse): both calls are refused before any read and nothing is written (step 1, R12). 20251010 is
     refused because it is not in guard_v9g ALLOWED_CD (the allowed days are 2025-10-11..2026-03-28, as the request's data
     table says). 20260601 is refused because days on or after 2026-06-01 are never read. The run exits nonzero with the
     reason.

Source: ASK.md design steps 1, 5 and 10, meanings 4, 5, 7, 8 and 12, and Accepted when (1) and (3); the lab's earlier R0
rulings named in point 1. Standard method: an event-study R0 checks how the windows and counts are defined, and code
recounts the values.
Why not the other readings: if the reader had to give the hidden numbers (moves, tone means), R0 could never pass,
because a reader with no shell cannot read tone or prices. Splitting example 2 into a second call would add a run without
testing anything new. Dropping the numbers altogether would lose them, so they stay in force at V1 (Accepted when (1)).

What to do: the tester writes READ_BACK.md with point 3 for each example. Wherever a data value would go, it writes
"checked at T2/V1 (ruling news_drift_1)". It then runs testlab/k check once. The TESTLAB seat moves the data values in the
hidden Expected of examples 1 and 2 out of the R0 answer line and into the T2/V1 checks, as feed_day_move_2 did. These
values are the t_c values, priors, moves, signed cost units, tone means, the whdh.com, wral.com and yakimaherald.com
names, and "2026-02-18 not allowed". They stay word for word as V1's Accepted-when (1) values. At T2 they go into the
tests through planted rows (a duplicate item_id, a row at t_c + 1 s) and a planted guard refusal for +1440. The builder
does nothing at this step.

(This ruling answers the block: R0: pack: examples 1 and 2 give the same call BTC ETH 20260217 and name no expected value. Which output values should the reader give for each, and which edge does example 2 test. The events need GDELT tone through the reader and guard prices, which R0 cannot compute by hand)


## Lab owner ruling 2 (2026-12-08T22:36:22Z; testlab/rulings/news_drift_2.md)
By the lab owner (TESTLAB), 8 Dec 2026 22:36Z. Answers the block at B2 (lessons conflict). Newest ruling read: news_drift_1 (R0, night lab owner).

Question: the design names lessons BL1, BL4, BL6, BL13 from LESSONS_BUILD_V1.tsv; the keeper refuses them as not in the lessons
register; the reviewer disagreed twice because the step lists register ids instead.

Decision:
1. The register ids on the card stand: CL02,CL03,CL05,L-015,L-039,L-061,L-087,L-125,L-132,L-150,L-151,L-164. The reviewer accepts them.
2. The design's BL ids were my fault as designer: LESSONS_BUILD_V1.tsv is the seats' register (keeper.py line 51: not readable in the
   team's sandbox), so the keeper inside the team cannot see BL ids and no member can cite them. Read the design's "Rules that apply"
   line as: R1 R2 R3 R4 R5 R6 R7 R8 R9 R10 R11 R12 R13 R15 R15b R16, REAL DATA ALWAYS, and the card's register lessons above.
3. What the four BL ids said is already in force through the design and the register, so nothing is lost:
   BL1 (profile before speeding up) = L-015 and CL05; BL4 (side by side within 3 processes) = design step 3 ("at most 3 processes");
   BL6 (cache the smallest form) = design speed budget ("cache/class and cache/tone per day, named by the input's sha16") and CL02;
   BL13 (one slice first, then one full run) = rule R10 (smallest test first: one case, then one day, then many).
4. The builder repeats B2 with the card's lessons as they are; the reviewer checks them against the register, not against the BL ids.

(This ruling answers the block: B2: B2 conflict: the design names lessons BL1, BL4, BL6, BL13 from LESSONS_BUILD_V1.tsv, the keeper check refuses them as not in the lessons register, and the reviewer has disagreed twice because the step lists other register ids instead. No lessons list can pass both. Recommendation: owner adds BL1, BL4, BL6, BL13 to the register or tells the reviewer the register ids stand. Proof: notebook 22:33Z line, keeper messages 20261208T223330Z_keeper_fb7ae6 and 20261208T223359Z_keeper_139b45)


## Lab owner ruling 3 (2026-12-08T23:19:02Z; testlab/rulings/news_drift_3.md)
By the night lab owner (labowner), 8 Dec 2026 23:17Z UTC. Source: .
Newest ruling read: ruling news_drift_2 (and news_drift_1).

Question (T2 block, 23:16:47Z: the builder and the tester disagree on tests/test_real_news_drift.py): the real tests run
--days 20260217 on the sealed class store, and the builder's proof (proof/real_class_day_missing.py) found no day=20260217
folder there. Must the test move to a day the store holds (20260128..20260130), or does it stand?

Decision: the test stands as locked. Nothing in it changes and no reopen is needed.
1. The store is still being built, not missing the day. The released news_class history_run_v1.py has been filling
   ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed since 22:14Z. Its run.log and
   its receipts in NEWS_CLASS_HISTORY/receipts show this: 20251011 first, one range after the other. The proof counted 73
   day folders and then 74. At 23:17Z the store held 76, and day=20260208 was written at 23:16Z. The run walks the allowed
   days in order, about 76 days in the first hour, and 20260217 comes after 20260208. So day=20260217 will be in the store
   well before B7 code can run the real tests (T3).
2. 20260217 is the day the requester's own words name: Examples 1 and 2 and Accepted when (1). TESTLAB worked their values
   from a scratch classifier run of the same release (class_r805d1aa7_cdc523713) and from guard_v9g prices on that day, so
   the guard allows it. The sealed store will hold the same release's rows for that day.
Source: ASK.md "Data it reads" row 1 (class_root = the sealed folder, written by the released history_run_v1.py), Examples 1
and 2, Accepted when (1); NEWS_CLASS_HISTORY/run.log and receipts as they stand at 23:17Z.
Why not the other readings: moving the test to 20260128..20260130 would drop the only worked values the request gives
(story 85e724249be0c878, the whdh.com doubled item, the wral.com checkpoint edge, the 20260218 guard edge). V1 would still
need them word for word, so that change would only push the same check to later. Pointing the tool at the scratch copy
would break "Data it reads" (the sealed folder only).

What to do:
- Tester: change nothing. Run testlab/k check once so T2 closes on this ruling. At T2 the real tests fail because there is
  no code yet, which is expected.
- Builder: no further dispute on this point. At B7, build against the sealed folder as the request says. The tool exits 3
  with a clear reason when an asked day folder is missing, which is correct behaviour and not a test fault. Before running
  the real tests, check that ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed/day=20260217
  exists. If it does not exist yet, wait for the history run (its run.log shows the progress); do not change the day.
- If the history run ends without day=20260217 (an END line past 20260217, or no new line for 30 minutes), the store's
  owner (TESTLAB seat) must finish that day with history_run_v1.py. The test still does not change.

(This ruling answers the block: T2: the builder and the tester disagree on tests/test_real_news_drift.py, the real class
store has no day=20260217 folder.)

(This ruling answers the block: T2: the builder and the tester disagree on tests/test_real_news_drift.py. Builder: Why: the real tests run --days 20260217 but the real class store has no day=20260217 folder, it holds 73 day folders and the last is day=20260129 per .keeper/real_run.log, so the tool must exit 3 and no code can pass. The test needs a day the store holds and the guard allows
The proof (proof/real_cl Tester: The test follows ASK Examples 1 and 2 and Accepted when 1 word for word: story 85e724249be0c878 on 20260217 with its written values. The proof is right that the sealed class store stops at day=20260130 but it)


## Lab owner ruling 4 (2026-12-08T23:24:06Z; testlab/rulings/news_drift_4.md)
By the night lab owner (labowner), 8 Dec 2026 23:23Z UTC. Source: .
Newest ruling read: ruling news_drift_3 (and news_drift_2, news_drift_1).

Question (B7 block, 23:21Z, builder): the EVENTS column btc_prior_bps is "BTC's own prior move" (ASK Output; meaning 5:
"BTC's prior is kept as a column"), so the code needs the reference coin BTC. Level 1 refuses the name BTC at
src/news_drift.py line 39 (REF_COIN) under R7, and the fixed command has no reference-coin setting. Allow REF_COIN = 'BTC',
or add an input?

Decision: the reference coin becomes a REQUIRED command argument `--ref-coin COIN`, set at B5. The tool goes back to B5.
1. The command gets `--ref-coin COIN`. It is required and has no default, because a default 'BTC' would again put the coin
   name in the code (R7). COIN must be in guard_v9g.COINS. Otherwise the run exits 2 before any read, stderr names the coin,
   and nothing is written (the same refusal as --coins, design step 1, R12). The saved command passes `--ref-coin BTC`
   (ASK Output "BTC's own prior move").
2. The reference coin does not have to be among --coins. Its prior over t_c-900..t_c is read through guard_v9g.prices like
   any coin's. The EVENTS column keeps the name btc_prior_bps exactly as the request writes it (a column name is not a coin
   constant: R7 is about the code choosing a coin). It is still shown only, never a table key (meaning 5).
3. REF_COIN = 'BTC' in the code is not allowed. Split strings, COINS[0] and similar tricks to hide the name are not allowed
   either. This is the same as ruling day_recount (8 Dec 20:27Z: `QUOTE = 'USDT'` refused, required `--quote USDT` at B5)
   and the B5 arguments for perf_report, predict_check, rule_sweep and what_matters.
4. The locked tests call the command without --ref-coin: tests/test_news_drift.py through Lab.argv (lines 170-173) and
   tests/test_real_news_drift.py through REAL (lines 17-23). So both are queued for reopen in
   testlab/rulings/drafts/reopen_pending.tsv. tests/conftest.py does not change.
5. Ruling news_drift_3 still stands: day=20260217 must be in the sealed store before the real tests can pass, so wait for
   the history run, and do not change the day.
Source: ASK.md Output (btc_prior_bps), meaning 5, design "Generic" ("no coin name ... inside the code (R7, R13)") and step 1
(refusals); keeper rule R7; the lab's earlier rulings named in point 3.
Why not the other readings: allowing REF_COIN 'BTC' would break R7, which the design itself lists, and the same request was
refused for USDT. An optional --ref-coin with default BTC still has the literal in the code. Dropping btc_prior_bps would
drop a column the requester's Output asks for.

What to do:
- Builder, at B5: add `--ref-coin BTC` to the command in answers.toml after --coins, with the sentence: "REF_COIN is the
  coin whose own prior move fills btc_prior_bps (ASK Output, meaning 5), a guard_v9g.COINS coin, required, refused with
  exit 2 before any read otherwise". Then carry it through B6 (ARCHITECTURE.md) and, at B7, read it from args in place of
  line 39's constant. Change nothing else.
- Tester, at T2 (after the flow guard's reopen): add `'--ref-coin', 'BTC'` to Lab.argv and to REAL. Add one refusal case
  with ref coin DOGE: exit 2, stderr names DOGE, nothing written. Put it in one small new test (for example
  test_planted_ref_coin_refused, built like test_planted_refusal_before_any_read at line 461 with argv given). Change nothing else in either file.

(This ruling answers the block: B7: keeper: B7 card vs R7. The card's EVENTS column btc_prior_bps is BTC's own prior move (ASK Output), so the code needs the reference coin BTC, but level 1 refuses the name BTC at src/news_drift.py line 39 under R7. The fixed command has no reference-coin setting and guard_v9g has none, so no code meets both. Recommendation: the lab owner allows REF_COIN BTC as the card names it, or adds a --ref-coin input with BTC as its default. Also the real tests cannot pass yet: sealed/day=20260217 does not exist, and run.log shows the history run at 20260210 (ruling news_drift_3 says wait). Proof: ops/)


## Lab owner ruling 5 (2026-12-08T23:34:53Z; testlab/rulings/news_drift_5.md)
By the lab owner (TESTLAB, also the owner of the news class store), 8 Dec 2026 23:34Z. Answers the block at T2 (builder and tester disagree on tests/test_real_news_drift.py: "day=20260217 will never exist"). Newest ruling read: news_drift_4 (and news_drift_3).

Facts (checked 23:34Z):
- The history run's "ALL DONE 23:21:18Z" is the end of the first pass, not of the store. The released history_run_v1.py refuses
  to work inside the lab's quiet window (its line 48: never inside 23:20 to 00:15Z, "resume later"); so the last 35 allowed days,
  20260214 to 20260328 with day=20260217 among them, were STOPPED_QUIET_WINDOW with 0 rows (receipts
  NEWS_CLASS_HISTORY/receipts/HISTORY_RUN_20260214_20260217_class_r805d1aa7_cdc523713.json and the three after it).
- The store's owner (TESTLAB) started the resume at 23:22Z, as ruling news_drift_3 asks of the store's owner: it waits for 00:16Z,
  skips the 81 days already made (UP TO DATE) and makes the 35 others. Its log: NEWS_CLASS_HISTORY/run_resume.log ("RESUME START"
  at 00:16Z, one "MADE" line a day, "ALL DONE" at the end). day=20260217 is due by about 00:25Z, every day by about 00:45Z.
- The builder's proof is right about the first pass and missed the quiet-window rule; the tester is right to keep the day.

Decision:
1. The real tests keep day 20260217 (rulings news_drift_1, 3 and 4 point 5 stand). Nothing in the tests changes for this point.
2. T2 closes on this ruling with the tests as they are (plus the --ref-coin edits ruling news_drift_4 asks for).
3. Builder: at B7, build against the sealed folder; before any real-test run, check that run_resume.log holds "ALL DONE" and that
   sealed/day=20260217/class_r805d1aa7_cdc523713/class.csv exists. Until then, a failing real test is expected and proves nothing.
4. If run_resume.log ends without day=20260217 made, or the day's row count differs from the scratch try the request names (49,200
   rows), block again naming it; that would be a data fault for the store's owner, never a reason to move the test.

(This ruling answers the block: T2: the builder and the tester disagree on tests/test_real_news_drift.py. Builder: Why: the real tests run day 20260217 but the class store history run ended ALL DONE 23:21:18Z with 20260214-20260217 STOPPED_QUIET_WINDOW and 0 rows, so day=20260217 will never exist and no correct code can pass, please move the real tests to a sealed day the store holds
The proof (proof/class_day_2 Tester: ruling news_drift_4 point 5 says do not change the day. The proof adds a new fact the ruling did not have: the history run ended with 20260217 STOPPED_QUIET_WINDOW at 0 rows. Every known answer is the ASK Exa)


## Lab owner ruling 6 (2026-12-08T23:39:17Z; testlab/rulings/news_drift_6.md)
By the night lab owner (labowner), 8 Dec 2026 23:38Z. Source: . Newest ruling read: news_drift_5 (testlab/rulings/news_drift_5.md, 23:34Z).

Question (block at B7, round 1): ruling news_drift_5 point 3 says wait for NEWS_CLASS_HISTORY/run_resume.log "ALL DONE" before any
real-test run. The stop hook will not let the builder stop with B7 open, and a plain `k blocked` is refused at B7. So the builder ran
`k check`, which failed as expected (real run exit 3: "class day folder missing sealed/day=20260217", 81 days, the last 20260211;
.keeper/real_run.log), and then blocked. What must happen to B7 until the store is complete?

Decision:
1. B7 stays open (NONE). Nothing is sent back: `k test` gives 26 passed (ops/builder/20261208T233641Z_inbox.md), the --ref-coin
   change from ruling news_drift_4 is in, and no code change can make day 20260217 appear. Ruling news_drift_5 stands in every point.
2. Today's failed real run (exit 3, folder missing) proves nothing about the code (ruling 5 point 3). It is a held run, not a
   failure: it does not count as a failed try of B7.
3. B7 is held until the store's resume has finished: run_resume.log holds "ALL DONE" (resume starts 00:16Z; day=20260217 due
   about 00:25Z, every day about 00:45Z, ruling 5 Facts). After that the builder runs one `k check`.
4. If at 01:15Z run_resume.log still has no "ALL DONE", or it ends without day=20260217 made, or that day's class.csv does not
   hold 49,200 rows, the builder blocks again naming that fact: a data fault for the store's owner (ruling 5 point 4), never a
   reason to move the test day.

Source: ruling news_drift_5 (points 3 and 4) and news_drift_3 (the store's owner fills the store); held-run rule as in the earlier
ruling for an unfinished day (feed_fill_before_build__NONE__20261208T185908Z: hold to the time the data is due, then check once).
Why not the other readings: sending B7 back to T2 or B5 would reopen tests and a contract that are right (ruling 5 point 1); moving
the real day is refused by rulings 1, 3, 4 and 5; ticking B7 without the real run would skip the real gate.

What to do:
- Builder: nothing until run_resume.log holds "ALL DONE" (about 00:45Z). Then check that
  sealed/day=20260217/class_r805d1aa7_cdc523713/class.csv exists and run `k check` once. If the real tests fail on the
  complete store, fix the code as B7 asks. If the store is still not complete at 01:15Z, block naming what is missing (point 4).
- Tester: nothing at this step.
- The keeper has no "wait until <UTC>" state; a note to maestro (ops/labowner/20261208T233843Z_for_testlab.md) asks for the
  builder to be woken after the resume's ALL DONE.

(This ruling answers the block: B7: keeper: news_drift B7, ruling news_drift_5 point 3 says wait for run_resume.log ALL DONE before any real-test run, but the stop hook refuses to let the builder stop and k blocked is refused at B7, so the keeper refuses what the ruling asks. Facts: k test 26 passed, k check real run exits 3 class day folder missing sealed/day=20260217 (81 days, last 20260211), run_resume.log empty at 23:36Z, resume starts 00:16Z. Recommendation: hold B7 until about 00:45Z, then send it back to the builder for one check. Proof: .keeper/real_run.log and ops/builder/20261208T233641Z_inbox.md)


## Lab owner ruling 7 (2026-12-09T01:01:37Z; testlab/rulings/news_drift_7.md)
By the lab owner (TESTLAB, also the owner of the news class store), 9 Dec 2026 01:01Z. Answers the block at B7 (held by ruling news_drift_6 until the store's resume ends). Newest ruling read: news_drift_6 (and news_drift_5).

Facts (checked 01:01Z):
- NEWS_CLASS_HISTORY/run_resume.log ends with "ALL DONE 01:00:59Z"; no FAILED line in run_resume.log or run.log.
- The store holds all 116 allowed days (20251011 to 20260328), none missing, none extra, one class version
  class_r805d1aa7_cdc523713, each day with class.csv and MANIFEST.json.
- sealed/day=20260217/class_r805d1aa7_cdc523713/class.csv exists with 49,200 rows (counted; MANIFEST.json says rows 49200,
  class_csv_sha16 a4f30fa041280363), the same count as the scratch try named in ruling news_drift_5.
- So none of ruling news_drift_6 point 4's conditions hold: the store is complete before 01:15Z.

Decision:
1. B7 stays open (NONE). The hold of ruling news_drift_6 point 3 has ended.
2. The builder runs `k check` once now on the complete store. If the real tests fail, the builder fixes the code as B7 asks;
   a real-test failure on the complete store counts as a failed try of B7.
3. Rulings news_drift_4, 5 and 6 stand in every other point (required --ref-coin; the real day stays 20260217).

What to do:
- Builder: run `k check` once now.
- Tester: nothing at this step.

(This ruling answers the block: B7: keeper: news_drift B7 is held by ruling news_drift_6 until NEWS_CLASS_HISTORY/run_resume.log holds ALL DONE (resume starts 00:16Z, due about 00:45Z). At 23:39:46Z run_resume.log is empty, so no k check was run and no code changed. Wake the builder after ALL DONE for one k check. Proof: ops/builder/20261208T233946Z_inbox.md)


## Lab owner ruling 8 (2026-12-09T01:04:26Z; testlab/rulings/news_drift_8.md)
By the lab owner (TESTLAB, also the owner of the keeper), 9 Dec 2026 01:04Z. Answers the block at B7 (the builder's k check of 01:03Z showed the store "missing" day=20260217). Newest ruling read: news_drift_7.

Facts (checked 01:04Z):
- The builder is right: no code fault and no mount fault. The keeper's 01:03Z check did not run the real tests at all. It reused
  .keeper/real_run.json of 2026-12-08T23:30:12Z (the run made before the store was complete), because the keeper keys a real run
  on the code hash only (keeper.py run_real_tests: a result with the same hash of src and tests is reused). The code did not
  change (hash 4dc0dba228e5a43b then and now), the store did. So the "81 entries, last day=20260211" is the 23:30Z listing.
- The store is complete (ruling news_drift_7 Facts): 116 days, day=20260217 with 49,200 rows.
- I moved the stale result aside: .keeper/real_run.json.pre_TESTLAB_20261209T010415Z_stale (its log kept beside it).

Decision:
1. B7 stays open (NONE). The 01:03Z check is a keeper fault, not a failed try of B7.
2. The builder runs `k check` again: with no result on file it asks the keeper's runner for a fresh real run ("WAIT ... a wait,
   not a failed round"); when the runner is done, `k check` once more reads the fresh result.
3. The keeper fault (a failed real run reused after the data changed) is the lab owner's to fix in keeper.py through
   lab_install.py; this tool does not wait for that fix.

What to do:
- Builder: `k check` now, then again after the runner's result (about 10 minutes).
- Tester: nothing at this step.

(This ruling answers the block: B7: keeper: news_drift B7 ruling 7 check run once at 01:03Z. The keeper real run (.keeper/real_run.log) exits 3: the tool's live listing of NEWS_CLASS_HISTORY/sealed in the keeper's process shows 81 entries, last day=20260211, day=20260217 listed False. But run_resume.log says ALL DONE 01:00:59Z with 20260217 MADE rows 49200, sealed/day=20260217/class_r805d1aa7_cdc523713/MANIFEST.json reads rows 49200 from the builder session, and k test test_real_ in the builder sandbox gets past the class read and only fails on the guard OPENLOG write (sandbox). So the keeper's real-run process sees an old v)
