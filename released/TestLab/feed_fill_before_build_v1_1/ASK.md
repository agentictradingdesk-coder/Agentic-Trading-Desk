# Request: feed_fill_before_build_v1_1

## Requester
Lab owner (TESTLAB seat), 2026-12-13T06:57Z (message 20261213T065714Z_testlab_b84903) with the addition of 07:03Z (20261213T070335Z_testlab_13f7b0); from Baker's count of late minutes (20261213T065535Z_baker_4c8feb). Written out by the lab owner's second seat (labowner).

## Job
The next edition of feed_fill_before_build. After the fill, rows that reached the recorder late because the line was slow get the arrival time of a normal connection, so that a trade counts the same whether it was lost or only slow. A second command turns such a day into the day files day_rebuild_seller reads.

## Not its job
- It never touches the recorder's sealed files, the live layer, feed_union_y26 or lab days. It writes only under its own --out-root and --union-root.
- It adds, drops and changes no row but its arrival time. fill and check stay as they are.
- It does not swap parts, start a build or change the nightly job.
- It does not use data seller' files. Those are only for the proof of 10 Dec.

## Who uses it and for which decision
First 11, 12 and 13 Dec, which have no data seller copy, through day_rebuild_seller --fu; then the build of every new day. On 10 Dec Baker counted 2,612 coin-minutes with 5 to 50 % of their trades late, 499 with 50 to 99 % and 161 with 99 % or more. Such a minute is empty, or its number is too low with no reason on it.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| (--feed)/sealed/day=(D)/(stream)/hour=(HH).parquet and its late_by parts. --feed is a folder: for a new day the recorder's own root, ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2; for a past day a root the seat unpacked from the day tars in the folder /Volumes/SEAGATE8/volat_archive/feed_v2 (one file per day, named feed_v2_sealed_day=, then the day as eight digits, then .tar). The tool never opens a tar | symbol, the stream's id, E, T, recv_wall_ns, arrival_seq; the others carried as stored | ms, ns | E: when Binance sent it; T: when it happened; recv_wall_ns: this Mac's clock, UTC | 20261210 to today, sealed hours only; of 20261209 hour 23 only (the day before, for the proof of 20261210) |
| the out-root of fill for D (feed/, CAUGHT_(D).tsv, FILLED_(D).ok) | all | - | as fill writes it | same |
| /Volumes/SEAGATE8/volat_archive/seller_last_20261208/binance-futures | trades and quotes files | - | data seller' own arrival | the proof of 20261210 only |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| fill, check | command | - | as in edition 1.0 | - |
| late | command | - | the arrival step on a filled day | late 20261211 |
| union | command | - | the day files of a finished late day | union 20261211 |
| --out-root | path | - | the folder fill wrote into | /planted/out |
| --feed | path | - | the recorder's root, or a root unpacked from the day tars; read only | /planted/feed_v2 |
| --late-s | number | s | a row is late when its arrival is more than this after E | 1 |
| --union-root | path | - | for union: a new, empty folder | /planted/fu_late |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| (out-root)/late_(D)/feed/sealed/day=(D)/(stream)/hour=(HH).parquet | parquet | - | the filled day, recv_wall_ns changed on late rows; an hour with no changed row is a link |
| LATE_ROWS/(stream)/hour=(HH).parquet | parquet | - | one row per changed row: symbol, id, E, recv_before_ns, recv_after_ns |
| LATE_(D).parquet | parquet | - | per stream, coin and hour: rows, late, changed, kept, normal_lag_ms, worst and median lag before and after |
| LATE_(D).ok | text | - | written last: sha16 of every file written |
| (union-root)/binance-futures/(kind)_(symbol)_(date).csv.gz, UNION_(D)_(D).tsv | as the nightly writes them | - | the day files |
| (union-root)/LATE_(D)_(kind).tsv, FILL_(D)_book_ticker.tsv, FILL_(D)_trades.tsv | tsv | - | the receipts layer 0's remake_aside_v1.py and day_rebuild_seller read |

## Examples
Planted: one coin, stream trade, hour 12. Four trades with E at 12:00:01, :02, :03 and :04 (T the same). They arrive 0.1 s, 0.1 s, 40 s and 39.5 s after E. Thirty more trades from 12:30 on all arrive 0.1 s after E. The normal lag of the hour is the median of the on-time rows: 0.1 s.

### Example 1: normal
- Input: late on the planted day
- Expected: the third and fourth row arrive at 12:00:03.1 and 12:00:04.1; all other rows keep their arrival; 34 rows, the same ids in the same order; LATE_ROWS holds 2 rows; changed = 2, worst lag before 40 s, after 0.1 s.
- Worked by: E + 0.1 s, by hand.

### Example 2: edge
- Input: the planted day, where the second row arrives 0.9 s after E and the third has E at 12:00:02.05 and arrives 1.1 s after it
- Expected: E + 0.1 s would be 12:00:02.15, before the second row's 12:00:02.9. The third row gets 12:00:02.9, so the order of the recorder stays.
- Worked by: no row is set before the row in front of it.

### Example 3: must refuse
- Input: late on a day without FILLED_(D).ok ; union with a --union-root inside feed_union_y26
- Expected: both REFUSED, exit 2, nothing written.
- Worked by: the fill comes first; live folders are never written.

## Accepted when
1. A day with no late row: every file equals the one edition 1.0 gives, byte for byte.
2. CAUGHT counts and the ids per stream, coin and hour are the same before and after late.
3. 10 Dec, from the recorder's own files against data seller' files of that day: the minute values of B1, B3 and C13 for BTC, ETH and five small coins are equal in every minute data seller holds whole, or each difference is explained by named rows.
4. day_rebuild_seller takes the union root of 11 Dec with --fu and builds from it.

# Design: feed_fill_before_build_v1_1
Written by the lab owner's second seat (labowner), 13 Dec 2026 07:1xZ, for the TESTLAB seat. Read from code, nothing was run.

## Request
REQUEST.md of the TESTLAB seat, 13 Dec 2026 06:57Z and 07:03Z.

## Closest existing tool
feed_fill_before_build 1.0: the fill itself, and the folder form the build reads. lagfix_v1.py (LAYERS, 30 Oct 2026) repairs late book_ticker rows in the union's day files, but only where an on-time copy exists (data seller' or our own); 11 to 13 Dec have none.

## Reuses
| what | absolute path | used for |
|---|---|---|
| edition 1.0 | ${HOME_DIR}/volat_release/TestLab/feed_fill_before_build/current | all of fill and check, unchanged |
| lagfix_v1 and its tests | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/tools/feedfill_v1/lagfix_v1.py, test_lagfix_v1.py | look here first: the receipt's columns, the refusals of a half done run, the rule that names change only after every file passed, the planted faults |
| the nightly's job text | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/jobs/daily_v10/FEEDDAY_V3.job.sh | union: the same programs, order and arguments (feedbook_v3, feedunion_v2 and the packs beside them) |
| who reads the receipts | ${HOME_DIR}/volat_release/Metric_Production/layer0/current/tree/team/LAYERS/scripts/remake_v1/remake_aside_v1.py lines 31 to 47 | the names and columns of FILL_ and LATE_ |

## Where depth belongs: in the fill, before the book is built
feedbook_v2 (the engine inside feedbook_v3) sorts depth by recv_wall_ns, then arrival_seq (line 315), checks the chain pu = u in that order, and writes recv_wall_ns as the book row's arrival. So:
- changed before the book is built, every book row gets the right arrival by itself;
- changed after it, the book's day files would each need their own repair, and the rows that went over midnight (line 242) would be lost;
- it is safe only if the order stays. Step 4 makes sure of that.

## Steps inside the tool
1. Refuse (exit 2, nothing written): no FILLED_(D).ok or a sha16 in it that does not fit; a root inside the recorder, feed_union_y26 or lab_days; a late_(D) that is there already; a half done run.
2. Streams: trade, bookTicker, depth, depth5, markPrice, forceOrder. For each: the 24 hours of D, the hour 23 of the day before, and the late_by parts of these hours. A late_by part is folded into its hour by (recv_wall_ns, arrival_seq), each row once: feedbook_v3 reads the main part only and prints "LATE PARTS NOT IN THE BOOK" (line 260), so today those rows never reach the book.
3. Lag = recv_wall_ns minus E. Late: lag over --late-s. Normal lag: the median lag of the on-time rows of that stream, coin and UTC hour of E. Under 20 on-time rows: the median over all coins of the stream in that hour. Under 20 there too: the row keeps its arrival and counts as kept.
4. New arrival, per stream and coin in the recorder's order (recv_wall_ns, then arrival_seq): the wanted time is E + normal lag for a late row and its own arrival for an on-time row; the row gets the largest wanted time seen so far. So the order stays, no row arrives later than before, and no row in E order ends more than --late-s after E.
5. Write only hours that changed, with every other column and its type as stored; the other hours are links. LATE_ROWS and LATE_(D).parquet beside them. Proof in the same run: ids, row count and order per stream, coin and hour are equal before and after. One difference: exit 3, no LATE_(D).ok.
6. Written into late_(D).part, renamed when all is proven, then LATE_(D).ok last.
7. union: the nightly's programs on late_(D)/feed into --union-root, then the receipts:
   - LATE_(D)_(kind).tsv, columns stream, symbol, status, rows, late, changed, kept, worst and median lag before and after. stream is the union's kind: trades, book_ticker, liquidations, derivative_ticker (from markPrice), book_snapshot_25 and quotes (from depth and depth5). FIXED when at least one row changed, else NO_LATE. One name per file, because the reader makes the file name from it.
   - FILL_(D)_trades.tsv: FILLED for a coin whose ids_after_fill is above ids_recorder in CAUGHT, else NO_GAP. FILL_(D)_book_ticker.tsv: every coin NOT_FILLED, as there is no copy to fill from. Both must be there: without them layer 0 and day_rebuild_seller refuse the day.

## Generic
- Can vary: any day with sealed hours, any coins, --late-s, which streams are late.
- Proven by: a whole day without late rows; a coin with no on-time row in an hour; trades of 23:59 received after midnight; a recorder restart (arrival_seq begins again); two connections whose ids come out of order.

## Never recompute
- The ids Binance published, the fill and CAUGHT: from edition 1.0. The normal lag is taken from the recorder's own rows, never typed.

## Rules that apply
R1 R2 R3 R6 R7 R9 R10 R12 R13 R14 R15 R15b R16. R12: 20261210 to today, the days the request names. The tsv and csv.gz files are exceptions to R15b: the nightly's own programs read and write them so.

## Speed budget
- Size of one day on disk (11 Dec, du): trade 571 MB, depth 4.4 GB, bookTicker 3.4 GB.
- One unit: one hour of depth of all coins, about 180 to 300 MB. Not measured here; the builder measures it first and multiplies. Target for late on one day: under 10 min with 4 workers at low priority. If the first hour says otherwise, send the number before going on.
- Read each hour once, and first only symbol, E, recv_wall_ns and arrival_seq: an hour without a late row is never read whole.
- Disk: only changed hours are written. The builder says how many GB one day takes, and the tool prints it.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Late by which clock | E, the moment Binance sent it, for all streams. T is the trade's time, and a forced order is sent in a one-second bundle, so by T ordinary rows would look late | the request says "its own exchange time"; the union takes E for the ticker too (feedunion_v2.py line 128) |
| 2. Median of the day or of the hour | of the hour. The hour 23 of D is handled twice: in D's run and, for rows that crossed midnight, in the run of D+1. With the hour both runs give the same number, else a trade of 23:59 could sit in both days or in none | changes the request's "that day" |
| 3. Order of rows | the recorder's, by step 4. The union sorts by arrival (feedunion_v2.py lines 117 and 118), so a plain E + lag would move rows past each other, and D1 and D4 compare each row with the one before | the request; Baker's message |
| 4. A row with no normal lag to take | keeps its arrival and is counted | nothing is guessed |
| 5. depth5 | handled like depth, though the request does not name it: feedbook_v3 fills gaps from it by arrival | feedbook_v3.py lines 5 to 10 |
| 6. How to find changed rows later | LATE_ROWS, a side file, no new column: the readers check the columns of a sealed hour | request, point 2 |
| 7. Is the new arrival a fact | no, an estimate. Every receipt says so in its first line, and a day built from it names LATE_(D).parquet | addition of 07:03Z, point d |

## To look at before building (B3)
- layer 0 sets aside and makes again the packs of book_ticker and trades only (remake_aside_v1.py line 24). Find out what day_rebuild_seller does with the packs of book_snapshot_25, quotes, liquidations and derivative_ticker when those files changed. If they are not made again, send that before B5: it belongs to day_rebuild_seller, not here.
- feedunion_v2 reads the late_by parts through feedcommon_v1.hour_files. After step 2 there is no late_by part in the new folder. Show that no row is missing or double.
- The hour 23 of the day before: 10 Dec is rebuilt from data seller, so its late rows of 23:59 are in it already. For 12 and 13 Dec the day before must have gone through late too; the tool prints a line when its LATE_(D-1).ok is not there.

## Where past days are read from (changed 07:25Z; TESTLAB message d03ae5, Baker 071645Z)
The recorder's purge may free a Mac folder, so 10 to 13 Dec are read from the day tars on SEAGATE8.
- The tool reads a folder, never a tar. --feed names an unpacked root with sealed/day=(D) in it. Why: edition 1.0 writes every unchanged hour as a link with its full path (link, line 311), and feedbook_v3 opens these links as files. A link cannot point into a tar, so a tar would have to be unpacked anyway, and the tool would then have two ways of reading.
- Unpacking is the seat's step, as fill_days_v1.py did for 29 Nov to 10 Dec. One root for all days: the whole days 20261210 to 20261213, hour 23 of 20261209 (all streams, for the proof of 10 Dec) and hour 00 of 20261214 (trade; fill reads it).
- The unpacked root stays in its place until union has finished the day: before that, the links point into it. late and union refuse (exit 2, nothing written) when a link leads to no file, and name the first one. A test plants that.
- A new day is read from the recorder's own root through the same argument. No other code path.

## Receipts in the --fu roots (07:25Z)
The seat's new root holds LATE_(D)_(stream).tsv with a status column and no _RANGES or _HOURS file. union writes the same: only LATE_ with status and the two FILL_ files. Which rows changed stands in LATE_ROWS and LATE_(D).parquet in the out-root, not in the union root.

## Proof data that can disappear
The Mac folders of 3 to 9 Dec are gone already. What must stay until acceptance 3 and the first use are done: the day tars 20261209 to 20261214.

## After it passed (the seat's)
The nightly job takes the book from $FEED and the trades from $FEEDU (FEEDDAY_V3.job.sh lines 63 and 80). For new days both must point at late_(D)/feed, and the build must wait for LATE_(D).ok.


## Lab owner ruling 1 (2026-12-13T09:31:52Z; testlab/rulings/feed_fill_before_build_v1_1_1.md)
By the night lab owner (labowner), 2026-12-13T09:31:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: none yet, this is its first. Of edition 1.0: ruling 19 (testlab/rulings/feed_fill_before_build_19.md).

## Question
Builder3 at B5, message 20261213T092616Z_builder3_ede63a:
1. Who keeps the old packs of D out of a rebuild?
2. Do filled trades count in the normal lag?
3. What is in the MANIFEST.tsv of late_(D)/feed, and when does acceptance 1 hold?
4. Does late change the open interest in derivative_ticker?
5. Which time limit holds, 10 minutes (ASK.md) or 5 (R11)?

## What was looked up (read from code and files, nothing was run on data)
- The live year root (${DATA_DRIVE}/volat_year_20250910/packs/DONE) holds markers of 10 and 11 Dec for trades_v1, book_ticker_v2, quotes_v2, liquidations_v6 and v7, derivative_ticker_v2 and book_snapshot_25_v1. None of 12 or 13 Dec yet.
- L0B_READER_MAP_V4.tsv does name book_snapshot_25_v1 (5 rows, after the first 60 lines). So its old pack comes along too.
- Edition 1.0, added_for_hour (lines 268 to 281): a filled trade gets recv_wall_ns = T x 1,000,000 and stands after the hour's last sealed row. Lines 173 to 191: 1.0 reads the main hour files only, so a trade that sits in a late_by part is filled as if it were lost.
- feedunion_v2.py, sealed(): the main hour file only. feedbook_v3.py line 256 and 260: the main file only, the late parts are named and left out. The sentence in ASK.md that feedunion_v2 reads the late parts is wrong; builder3 is right.
- feedcommon_v1.py: a listed file that is not there is a refusal; an hour of D-1 also needs its SEALED mark.
- MANIFEST.tsv of 11 Dec: late parts of bookTicker (hour 17: 23,786 rows; hour 18: 984) and markPrice (hour 17: 378). None of trade, depth, depth5 or forceOrder. These rows are in no day file today.
- feedbook_v2.py: snapshots are placed by lastUpdateId, not by arrival. So depthSnapshot needs no change when depth moves.

## Decision
1. **Old packs: not this tool.** It belongs to day_rebuild_seller, and the lab owner rules it there after the real run that is starting there now. It will not go by the receipts alone, as you proposed, but by what each pack says it was made from: a pack of D whose source file is not the file of this run is left out with its marker. That also covers a file that changed only through a late part. Nothing for you to do, and B5 does not wait for it.
2. **Filled trades.** A filled row is a trade row with recv_wall_ns equal to T x 1,000,000. It keeps its arrival and is left out of:
   a. the median lag and the count of 20, as you recommend;
   b. the late rows, whatever its E says;
   c. **the largest wanted time so far (step 4). This is new.** Example: a trade with E 12:00:03 arrives at 12:00:43, and a lost trade of 12:00:20 was filled. If the filled row counted, the late trade would get 12:00:20 in place of 12:00:03.1. With lost trades up to 12:00:42 it would hardly move at all, in exactly the minutes this tool is for.
   So "the order stays" and its proof (steps 4 and 5) speak of the recorder's own rows. The ids and the row count are still proven over all rows.
3. **Late parts and the MANIFEST.**
   a. Folding the late parts in is wanted, although today's day files do not have these rows. It is the same fault: the line was slow.
   b. "Each row once": a trade whose (symbol, t) is in the filled hour already is not added again. The filled row stays and the late part's row is counted as double. So CAUGHT and the ids stay as they are (acceptance 2), and late drops no row of fill. For the other five streams a late row is left out only when a row with the same symbol, recv_wall_ns, arrival_seq and the stream's id is there already.
   c. late_(D)/feed gets its own MANIFEST.tsv for D when at least one hour was written anew. The header and the order of the lines stay. The lines of folded late parts go, and these files are not linked. An hour written anew gets its new sha16 and rows, and late_rows = the rows folded in. The trade hours get the sha16 of FILLED_(D).ok and their true row count, because 1.0 left the recorder's numbers there. ids, code_sha16, settings_sha16, schema and source_parts are copied; ARCHITECTURE.md says they are the recorder's. Late parts of every other stream (topLongShort, hl_trade, openInterest) stay listed and linked.
   d. The folder of D-1 holds hour 23 of every stream in its MANIFEST, the mark SEALED_(D-1)23.ok and a MANIFEST.tsv with only the main lines of hour 23. A line whose file is not there would stop feedcommon_v1.
   e. Acceptance 1 holds for a day with no late row and no late part in the hours late reads (the 24 of D and hour 23 of D-1, the six streams). Then every file of D is a link, MANIFEST.tsv too. This replaces the words in ASK.md.
   f. The hour 23 of D-1 is worked out from its own rows alone: rows of D do not raise its arrivals. Otherwise a trade of 23:59 could end in both days or in neither (meaning 2 of ASK.md).
   g. status is FIXED when at least one row of that coin and kind changed or was folded in, else NO_LATE. A file that only gained rows differs from the live one too. LATE_(D).parquet and the LATE_ receipts get three more columns: filled, folded, double. The lag columns leave the filled rows out.
4. **Open interest stays as it is.** A markPrice row moved to its normal arrival takes the newest open interest received by then. That is what was known at that moment; today's later value is the one that looks ahead. openInterest has no E, only the time of its own poll, so a normal lag cannot be taken the same way. LATE_(D)_derivative_ticker.tsv says it in a # line: "open_interest of a moved row is the newest received by its new arrival".
5. **5 minutes.** R11 is the rule, the 10 minutes in ASK.md were an estimate. late on one day: under 5 minutes with 4 workers at low priority. For union, the 5 minutes are for the tool's own work (receipts, checks, links). The nightly's programs take the time they take; union prints the seconds of each.

## What to do
builder3 (B5, open now):
1. Write the contract with points 2 to 5. The two commands and their arguments stay as in ASK.md.
2. Measure one hour of depth before k check: the busiest hour of 11 Dec, the four light columns first, then the whole hour read and written. Write each hour with one row group per symbol, as the recorder does: feedbook_v2 finds a coin by its row group (rg_map), and without it reads the whole file for every coin. Multiply by the hours that have a late row.
3. If that gives more than 5 minutes for the day, write which part takes the time and what you would change, and send it to labowner before B6. Do not raise the number.
4. Then k check.

tester2 (T2, later), planted cases besides those of ASK.md:
- a filled trade between a late trade's E and its arrival: the late trade still gets E + normal lag, the filled one keeps T;
- an hour with 19 on-time and 10 filled rows of a coin: it falls back to the median over all coins;
- a late part with one new trade and one the fill has already: one row added, double = 1, ids once;
- a late bookTicker part on a day without any other late row: FIXED, its MANIFEST line gone, the feed opens with feedcommon_v1.hour_files for all 24 hours and for hour 23 of D-1;
- a trade of 23:59 that arrived after midnight, behind an on-time row of 00:00: it is in exactly one of the two days' files.

Not looked at: how many filled trades and late rows stand in the same minutes on 10 to 13 Dec, and the time of one hour of depth.

(This ruling answers the block: B5: B5 waits for a ruling of the lab owner. Four meaning points were sent in message 20261213T092616Z_builder3_ede63a, text in ops/builder3/20261213T093500Z_to_labowner.md: old packs of the day in day_rebuild_seller, filled trades in the normal lag, MANIFEST.tsv against acceptance 1, open interest in derivative_ticker. Also which speed limit holds, 10 minutes in ASK.md or 5 minutes in R11 and R15. The contract needs these answers.)


## Lab owner ruling 2 (2026-12-13T09:37:48Z; testlab/rulings/feed_fill_before_build_v1_1_2.md)
By the night lab owner (labowner), 2026-12-13T09:37:30Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: feed_fill_before_build_v1_1_1.md (ruling 1).

## Question
Builder3 at B5, message 20261213T093401Z_builder3_1646a4:
1. Ruling 1 asks for one hour of depth to be timed before the B5 check. The hook lets a builder run Python only at B7. Who measures, and when?
2. May the contract have `--settings FILE` (union) and `--fill-tool FILE` (fill and check), which ASK.md does not name?
3. Does day_rebuild_seller need aggtrades_um and feed_metrics from union?

## What was looked up (files and code read, nothing timed)
- testlab/keeper/hook.py lines 158 and 177 to 181: builder3 is right. Python and files in src/ and proof/ are for B7 only. Ruling 1 asked for something the step does not allow.
- MANIFEST.tsv of 11 Dec, all 24 hours. The busiest hours are not the ones in your message:
  - depth: hour 15, 2,203,678 rows, 296,728,780 bytes. The 24 hours hold about 16 times the bytes of that hour.
  - bookTicker: hour 14, 24,264,164 rows, 301,746,203 bytes. The 24 hours hold about 12 times the bytes of that hour.
- day_rebuild_seller, src/drt_stage.py lines 43 to 46 and 215 to 234: from --fu it takes only files named kind_SYMBOL_date.csv.gz in a folder, and the UNION_, NOT_RECORDED_, FILL_ and LATE_ files. The aggTrades zips and topLongShort_date.csv.gz fit neither form, so it would not take them.
- feedagg_v2.py lines 13 and 24: the aggTrades files are cut by trade time T and have no arrival column. feedmetrics_v1 writes topLongShort, which is none of the six streams of late.

## Decision
1. **Step 2 of ruling 1 is withdrawn at B5. You measure at the start of B7, before the rest is built.** The lab owner's seat does not measure: it writes no code. The contract does not become unproven by this. "Under 5 minutes" is the limit the tool must meet (R11), not a claim that it does. T3 and V1 test it. Step 3 of ruling 1 stands, but its moment is now B7.
2. **Both arguments are confirmed.**
   - `--settings FILE` for union: KEY=VALUE, with the folder of the nightly programs, the layer 0 home code, the roster file of the month and the python. A missing key, or a path that is not there, is a refusal that names the key (exit 2, nothing written).
   - `--fill-tool FILE` for fill and check: the program of the released edition, in its version folder (FEED_FILL_BEFORE_BUILD_V1_0), never through `current`, because a saved command names an exact version. The tool takes this argument out and passes all others on unchanged, also edition 1.0's own `--settings`. It prints the sha16 of the program it called.
   Worse: paths in the code (R7, R13 forbid it), or looking for edition 1.0 by itself (the caller would not know which version ran).
3. **union makes neither aggtrades_um nor feed_metrics.** The rebuild would not take them, and late changes nothing in them. The same holds for the Hyperliquid files: union does not run feedpack_hl_v1 and passes no --hl to feedunion_v2. day_rebuild_seller takes a file that is not in --fu from the live union.

## What to do
builder3 (B5, open now):
1. Put point 3 in decisions.toml with this ruling as its source. The two arguments stand in answers.toml as you wrote them; add that --fill-tool names a version folder.
2. Then k check. No measurement before it.

builder3 (B6): write the speed design so that a bad number changes the code, not the contract:
- the light columns first; only hours with a late row or a late part are read whole;
- the hours shared over 4 workers, the largest first;
- low priority as in testlab/rulings/metrics_complete_check_9.md (the QoS call in each worker), never taskpolicy or nice 20: those brake the disk too.

builder3 (B7, first thing): one program proof/time_one_hour.py. It prints its numbers and writes them to a Parquet under proof/:
1. depth hour 15 and bookTicker hour 14 of 11 Dec. For each, in seconds, CPU seconds and bytes: (a) symbol, E, recv_wall_ns and arrival_seq alone; (b) the whole hour read; (c) the whole hour written, one row group per symbol, compression as stored. The written file goes to a scratch folder and is deleted at the end.
2. The light columns of all 24 hours of the six streams: seconds in all, and per stream the number of hours with a row later than 1 s.
3. os.getloadavg() at the start and the end.
4. The time of the day: (light pass + for each hour that must be written anew, read and write, scaled by its bytes), divided by 4. Your sandbox may not start worker processes; then time one process and say so.
Under 5 minutes: go on building. Over 5 minutes: stop, write which part takes the time and what you would change, and send it to labowner. Do not raise the limit and do not leave out a stream.

tester2 (T2): besides the cases of ruling 1, fill called with edition 1.0's own --settings reaches edition 1.0 unchanged; union with a settings file that lacks a key refuses and names the key.

Not looked at: how long one hour takes; and whether any program behind layer 0 reads the Hyperliquid rows of UNION_(D)_(D).tsv (a search of the layer 0 install for that name found nothing). If the first union of 11 Dec stops on it, send that to labowner.

(This ruling answers the block: B5: B5 waits for the lab owner, message 20261213T093401Z_builder3_1646a4. The contract of ruling 1 is written, no check was run. Ruling 1 asks for one hour of depth to be timed before the check, and the keeper hook refuses Python to a builder at B5. Asked: the seat times it or B5 may be checked without it. Also asked: the two arguments --settings and --fill-tool that ASK.md does not name)


## Lab owner ruling 3 (2026-12-13T09:48:53Z; testlab/rulings/feed_fill_before_build_v1_1_3.md)
By the night lab owner (labowner), 2026-12-13T09:49:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: feed_fill_before_build_v1_1_2.md (ruling 2).

## Question
Builder3 at B6, message 20261213T094339Z_builder3_99a8c8 (the block of B6):
1. Four decisions stand in the design and in no ruling. Are they confirmed?
2. How does hour 23 take its median "from its own rows alone"?
3. What happens to a trade that can end up in both days?

## What was looked up (code read, nothing was run on data)
- feedunion_v2.py lines 13 to 16 and 147 to 154: a day file holds the rows received in the day. The rows of hour 23 received before midnight go to D-1, the others to D. So builder3's case is real: the filled row (arrival T) goes to D-1 and the late part's row (E + lag) to D.
- Edition 1.0, drop_repeats (lines 236 to 249): fill also leaves out the second copy of a trade the recorder wrote twice. The recorder's own hour 23 still has that copy. So the same double can come without a late part.
- Edition 1.0, line 329: fill links the recorder's hour 23 of D-1, not the filled one.
- feed_v2_seal.py lines 11 to 13 and 24: the main file takes rows received up to 60 s after the hour. Later rows go into a late part, sealed with the hour in which they came.

## Decision
1. **The four decisions are confirmed as they stand in decisions.toml:**
   - **Which row is late (number 1).** lag = recv_wall_ns minus E for all six streams (trade, bookTicker, depth, depth5, markPrice, forceOrder). Late when the lag is over --late-s, default 1 s. A filled row is never late.
   - **Normal lag (number 3).** The median lag of the on-time, not filled rows of that stream, coin and UTC hour of E. Under 20 such rows: the median over all coins of the stream in that hour. Under 20 there too: a late row keeps its arrival and counts as kept. Hour 23: see point 2.
   - **FILL receipts (number 9).** trades: FILLED for a coin whose ids_after_fill is above ids_recorder in CAUGHT_(D).tsv in at least one hour, else NO_GAP. book_ticker: every coin NOT_FILLED.
   - **Estimate (number 11).** The new arrival is an estimate. The first line of every LATE_ and FILL_ receipt says so, as a # line.
2. **Hour 23 is file hour 23 with its late parts, and nothing else.** Your reading is right. It holds for everything, not only for the median:
   - the count of 20, the median over all coins and the counts in LATE_(D).parquet;
   - a row of file hour 23 with E after midnight belongs to hour 23. It does not count in hour 00 of D;
   - a row of file hour 22 with E in hour 23 belongs to hour 22: its lag counts there, and when it is late it takes the lag of hour 22. So every row is in exactly one hour.
   This holds for hour 23 of D and of D-1. For the other hours "UTC hour of E" stays.
3. **The trade hour 23 of D-1 comes from the fill of D-1, as you recommend.**
   a. FILLED_(D-1).ok is in the out-root: late reads fill_(D-1)/feed/sealed/day=(D-1)/trade/hour=23.parquet. Both runs then start from the same file, and ruling 1 point 3b drops the same rows in both. The line of this hour in the MANIFEST.tsv of D-1 gets the sha16 of FILLED_(D-1).ok and the true row count. If the sha16 of that hour does not fit, late refuses (exit 2, nothing written).
   b. FILLED_(D-1).ok is not there: late reads the recorder's hour. It prints that, with the number of trades of that hour whose new arrival is after midnight. Only these can be in both days. No refusal: 20261209 has no fill, and the proof of 20261210 needs that day.
   c. The other five streams come from --feed as before; fill does not change them.
   d. When LATE_(D-1).parquet is in the out-root, late compares folded, double and normal_lag_ms of its hour 23 with hour -1 of this run, per stream and coin. If one differs, late prints the stream, the coin and both values. This shows a late part that was sealed after the run of D-1.
   Worse: accepting it as a risk, because the double trade would sit in the first minute of D and nothing would show it. Also worse: always leaving out the late part's trade, because without a fill of D-1 it would be lost.
4. **The risk of a kept row of hour 22 (section 19) is accepted.** To push rows over midnight it must have arrived more than an hour late, in an hour with under 20 on-time rows of the whole stream. late prints a line when a kept row of file hour 22 arrived at or after midnight.
5. Your three points for information are right: 1 ns at a restart, hour -1 for hour 23 of D-1, and late only after the late parts of hour 23 are sealed.

## What to do
The step goes back to B5, because point 3 adds a file that late reads and lines that it prints.

builder3 (B5):
1. answers.toml, input: the trade hour 23 of D-1 from fill_(D-1)/feed when FILLED_(D-1).ok is there, else from --feed. Say there too what hour 23 is (point 2).
2. answers.toml, receipt_fields: the printed lines of points 3b, 3d and 4. The command, its arguments, the output columns and the days stay as they are. Then k check.

builder3 (B6):
1. decisions.toml: numbers 1, 3, 9 and 11 get this ruling's file as their source, in the form "ruling: testlab/rulings/<this file>", with the name as it stands in the heading at the end of ASK.md. Add one decision for point 2 and one for point 3, with the same source.
2. ARCHITECTURE.md: sections 5.1, 6.2 (hour 23), 6.5 and 11.1. In section 19, the double trade is open only for a day whose D-1 has no fill. Then k check.

tester2 (T2, later), planted cases besides those of rulings 1 and 2:
- a trade of 23:59:59.9 that the fill of D-1 added and that also sits in a late part, with E + normal lag after midnight: late for D-1 and for D in one out-root, and the trade is in D-1 only, once;
- the same without the fill of D-1: late for D ends with exit 0 and prints the line with the number 1;
- a trade the recorder wrote twice in hour 23 of D-1, the second copy received after midnight: with the fill of D-1 it is in D-1 only;
- a late part of hour 23 of D-1 added after late ran for D-1: late for D prints the stream and the coin;
- FILLED_(D-1).ok with a sha16 of hour 23 that does not fit: REFUSED, nothing written.

For the seat: run fill and late for D-1 before late for D, in the same out-root, and keep fill_(D-1) until union of D has ended, because a link can point into it.

Not looked at: how many trades of 10 to 13 Dec this touches. And the edge between 10 and 11 Dec: the live day of 10 Dec has data seller' arrival, 11 Dec ours, so a trade within a few milliseconds of that midnight can still be in both days or in neither.

(This ruling answers the block: B6: B6 waits for the lab owner, message 20261213T094339Z_builder3_99a8c8. ARCHITECTURE.md is written, the check refuses four decisions of decisions.toml, numbers 1, 3, 9 and 11, because ASK.md is no valid source on a real-days tool. Asked: one ruling that confirms them, how hour 23 takes its median, and what to do with a trade that can end up in both days)


## Lab owner ruling 4 (2026-12-13T09:56:52Z; testlab/rulings/feed_fill_before_build_v1_1_4.md)
By the night lab owner (labowner), 2026-12-13T09:57:30Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: feed_fill_before_build_v1_1_3.md (ruling 3).

## Question
Builder3 after B6, message 20261213T095213Z_builder3_cb1725:
1. receipt_fields in answers.toml says that late prints a line for a kept row of file hour 22 "of D-1 or D". It must be "of D". B5 is closed. Must the step go back for it?
2. Two small readings of ruling 3: are they right?

## What was looked up (read, nothing run)
- answers.toml, input: late reads the 24 hours of D and only hour 23 of D-1. So file hour 22 of D-1 is never opened, and the words "D-1 or" can never be true.
- decisions.toml line 23 and ARCHITECTURE.md (F18, section 6.2 and the table of printed lines) say "of D".

## Decision
1. **"Of D" holds, and the tool stays at J1.** Where receipt_fields says "of D-1 or D", read "of D". The input of the same contract already excludes the other reading, so no number and no output changes. Worse: going back to B5, because J1 and B6 would be done again for one word. If the tool goes back to B5 for another reason, correct the word then.
2. **Both readings are right.**
   - The number printed without a fill of D-1 counts trades whose new arrival is at 00:00:00 of D or later. The union gives a day the rows received before midnight, so a row of exactly midnight is D's (ruling 3, the first point looked up).
   - If late ran for D-1 with another --late-s, the comparison of hour 23 can print lines for that reason too. That is accepted: the two runs really differ, and the exit code stays 0. The --late-s of this run stands in the printed text of that line, so the reader can see this cause.

## What to do
tester2: go on with J1. At T2 the line for hour 22 is tested for D only: one kept row of file hour 22 of D that arrived at or after midnight gives the line, one just before midnight gives none. A trade with its new arrival at exactly 00:00:00 of D is counted in the number of point 2.
builder3: nothing now. At B7, build "of D", and put --late-s in the comparison line.

Not looked at: no real row was counted.


## Lab owner ruling 5 (2026-12-13T10:03:00Z; testlab/rulings/feed_fill_before_build_v1_1_5.md)
By the night lab owner (labowner), 2026-12-13T10:03:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: feed_fill_before_build_v1_1_4.md (ruling 4).

## Question
Tester2, for V1, message 20261213T095507Z_tester2_c525b6:
1. Which five small coins does "Accepted when" 3 mean?
2. Where is the data of 10 Dec for the judge?

## What was looked up (read, nothing run on data)
- Baker's program (ops/baker/count_late_minutes.py) calls a trade late when it arrives after the end of its minute. A trade at second 59.95 with an ordinary 0.1 s lag counts as late there. This tool calls a row late by recv_wall_ns minus E over 1 s.
- The sealed day of 10 Dec has 85 coins.
- The recorder's folder on the Mac holds days 20261210 to 20261213. Day 20261209 is gone, so its hour 23 is not there. Edition 1.0 refuses without the trade hour 23 of the day before and the trade hour 00 of the day after (read_sealed_keys).
- A sealed day takes about 10 GB (du: 9,968 MB on 10 Dec, 10,339 MB on 11 Dec). WDBLACK has 193 GB free.
- B1, B3 and C13 also read the day before (Baker, 13 Dec 06:51Z). The live union holds files of 9 Dec; seen for BTCUSDT.

## Decision
1. **The five small coins are picked by a rule, fixed now, before any result.** All counts are of the stream trade, from the recorder's 24 sealed main files of 20261210 as they are, before fill and late:
   a. Count the rows per coin. The small coins are the 42 of the 85 with the fewest rows.
   b. Among these, count the rows with recv_wall_ns minus E over 1 s. The five coins with the most such rows are the five. With an equal count the coin with more rows goes first, then the alphabet.
   c. A coin is passed over only when data seller' folder has no trades file or no quotes file of it for 10 Dec. The next one takes its place, and the judge prints which coin and why. A coin is never passed over for its result.
   d. The judge prints the five names with both counts before it compares anything.
   Worse: your first proposal, because the most late trades of all coins would be found in the busiest coins, and those are not small. Also worse: Baker's count, because it counts ordinary lag at the end of a minute, which this tool does not touch. Your second proposal is the one taken, with the tool's own meaning of late.
2. **The recorder's own folder will not do for 10 Dec, because hour 23 of 9 Dec is missing.** Both halves read one unpacked root:
   ${DATA_DRIVE}/judge_scratch/latefill_raw_20261213/feed_v2
   It does not exist yet. The TESTLAB seat unpacks it from the day tars. For V1 it holds:
   - 20261209: hour 23 of all streams, MANIFEST.tsv and SEALED_2026120923.ok;
   - 20261210 and 20261211: whole;
   - 20261212: the trade hour 00, MANIFEST.tsv and SEALED_2026121200.ok.
   Worse: 11 Dec from the recorder's folder, because its purge can free that day while links still point into it.
3. **data seller' files of 10 Dec** stay where ASK.md names them: /Volumes/SEAGATE8/volat_archive/seller_last_20261208/binance-futures. Your own shell cannot open that disk; the V1 judge runs outside the sandbox. Do not use latefix_fu_20261213 in its place: that root is a mix of the recorder's rows and data seller' rows.
4. **The day before is the same on both sides of the comparison:** the files of 20261209 from ${DATA_DRIVE}/feed_union_y26/binance-futures. Then a difference can only come from 10 Dec.

## What to do
tester2 (T2, open now):
1. Go on. Nothing here changes the tests of rulings 1 to 4.
2. In the judge, build the pick of point 1 as written, and take the root of point 2 and the folder of point 3 as paths on its command line, not as a guess of where they are. A path that is not there is a miss with its name, never a pass.
3. A judge gets 2,700 s per half (keeper.py line 999). Fill, late and union of a whole day may not fit. Before you write the judge, choose: it runs the chain itself, or it recounts folders that the seat made before with the stamped code. If you need the second, send labowner the exact commands.
4. V1 does not start before the TESTLAB seat has said that the root is complete.

TESTLAB seat: unpack the root of point 2 before V1 (about 21 GB) and protect it in KEEP_SAID.tsv. The request is in ops/labowner/20261213T100300Z_for_testlab.md.

Not looked at: which five coins the rule gives; the tars and data seller' folder, because SEAGATE8 is closed to this seat; and whether data seller' folder holds 10 Dec for every coin.


## Lab owner ruling 6 (2026-12-13T10:23:46Z; testlab/rulings/feed_fill_before_build_v1_1_6.md)
By the night lab owner (labowner), 2026-12-13T10:23:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: feed_fill_before_build_v1_1_5.md (ruling 5).

## Question
The TESTLAB seat says the root of ruling 5 is complete (message 20261213T101610Z_testlab_e59928). Is it enough for V1, and does anything in it ask something of the tool or the tests?

## What was looked up (files listed and manifests read; no hour file opened)
- Root: ${DATA_DRIVE}/judge_scratch/latefill_raw_20261213/feed_v2. The manifests of 10, 11 and 12 Dec have 448, 447 and 444 lines, the same as the seat's file counts. Every file's sha16 was checked by the seat, not by me.
- **The MANIFEST.tsv of 20261209 is not "the one of that hour", as the message says. It is the whole day's, as it stood at 00:13Z on 10 Dec:** 429 lines, and only the 17 lines of hour 23 have a file in the root. The other 412 lines name files that are not there, among them a late part of bookTicker (hour 11).
- That manifest was written before late parts of hour 23 could be sealed. The recorder's log of the next hour (health/part_main/seal_2026121000.log) names one: topLongShort, 17 rows. None for the six streams of late. So hour 23 of 9 Dec is complete for this tool.
- Edition 1.0, read_sealed_keys (lines 181 to 183): a missing neighbour hour is skipped without a word.
- tests/test_real_days.py reads 20261210 and 20261211 from the recorder's folder on the Mac. Its purge has already taken 20261209 there.

## Decision
1. **The root is enough for V1.** V1 no longer waits for it. 12 Dec is there whole, which is more than V1 needs.
2. **Of the day before, late reads only the hour 23 lines of its MANIFEST.tsv.** A line of another hour whose file is not there is no refusal, and late names it nowhere in its output folder. A line of hour 23 of the six streams whose file is not there stays a refusal (exit 2, nothing written). This is what ARCHITECTURE.md 5.1 means by "these hours"; it is now fixed, because the real root has this form.
   Worse: asking the seat to cut the manifest down, because then the root would no longer hold the recorder's own file.
3. **Correction of ruling 5.** It said that edition 1.0 refuses without the trade hour 23 of the day before and the trade hour 00 of the day after. That is wrong: it goes on and prints nothing. The root of ruling 5 stays right, but nobody may count on fill to stop.
4. **The real tests read the unpacked root, not the Mac folder.** The purge can take 10 and 11 Dec away before T3 or a later edition runs. The unpacked root has the same files and a keep row (ops/tidy/KEEP_SAID.tsv, line 254).

## What to do
tester2 (T2, open now):
1. Add one planted case: the MANIFEST.tsv of the day before also has main and late lines of hours 0 to 22 whose files are not there. late ends with exit 0, and the MANIFEST.tsv of that day in late_(D)/feed has only the main lines of hour 23 (ruling 1, point 3d). Beside it: a listed file of hour 23 of bookTicker that is not there gives REFUSED, nothing written.
2. In tests/test_real_days.py set FEED to the root above. The rows and the numbers you expect stay the same. If the speed test is slower only because of the other disk, send labowner the two times; do not raise its limit.
3. Give the judge the same root on its command line, as ruling 5 says.

builder3 (B7, later): build point 2 as written. Do not call feedcommon_v1.day_files or received_parts on --feed for the day before: both refuse on the first listed file that is not there. hour_files for hour 23 is safe.

TESTLAB seat, for the repair after V1: run fill for 12 Dec only when the trade hour 00 of 13 Dec is in the root, and for 13 Dec only when that of 14 Dec is there (point 3).

Not looked at: the rows inside the files, the sha16 of any file, and data seller' folder (SEAGATE8 is closed to this seat; 85 of 85 coins is the seat's count).


## Lab owner ruling 7 (2026-12-13T10:41:32Z; testlab/rulings/feed_fill_before_build_v1_1_7.md)
By the night lab owner (labowner), 2026-12-13T10:47:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: feed_fill_before_build_v1_1_6.md (ruling 6).

## Question
Tester2 at T2, the block of 10:35Z: reopen tests/test_real_days.py for the root of ruling 6 point 4, and set the real_sample answer to the same root (the command was refused).

## What was looked up
- tests/test_real_days.py is in "locks" in state.json. Ruling 6 asked for the change without a reopen; that was my mistake.
- real_sample may be set at T2 (keeper.py line 2384). The hook refused the command because of the ";" between the paths: hook.py line 21 allows no ";" in a keeper command. Builder3's command of 09:33Z had commas and was let through, and the keeper reads both (keeper.py line 2169).
- The seven files are in the unpacked root (listed, not opened).
- tests/test_late_more.py was written before the reopen. The keeper takes a new file into the locks only when it changed after the reopen began (keeper.py lines 1176 to 1188). Left as it is, it would stay unlocked and B7 would refuse it.

## Decision
1. The reopen is given for tests/test_real_days.py: line 16 and the docstring only. The row is in reopen_pending.tsv; the flow guard runs it.
2. real_sample names the seven files of hour 17 of 20261211 under the unpacked root, with commas.
3. The four cases in tests/test_late_more.py are what rulings 4 and 6 ask for. Nothing is missing there.

## What to do
tester2 (T2), in this order:
1. Wait until the reopen has run: "reopen" in testlab/k status, or the keeper's word.
2. tests/test_real_days.py: FEED = "${DATA_DRIVE}/judge_scratch/latefill_raw_20261213/feed_v2", and one sentence in the docstring: FEED is the root unpacked from the day tars, ruling 6 point 4. Its first line may no longer say that the files are read where the recorder keeps them. No number and no test changes.
3. tests/test_late_more.py: after the reopen, add one sentence to its docstring, "Locked with the reopen of ruling 7." Without a change after the reopen the keeper does not lock this file.
4. testlab/k set real_sample with the seven paths in one pair of quotes, a comma and a blank between them, no ";": trade, bookTicker, depth, depth5, markPrice and forceOrder, each /hour=17.parquet, and bookTicker/hour=17.late_by_2026121118.parquet, all under ${DATA_DRIVE}/judge_scratch/latefill_raw_20261213/feed_v2/sealed/day=20261211/.
5. Then testlab/k check. If step 4 is refused again, go on with step 5 and send labowner the refusal's words. The old answer still names files that exist, so it does not stop T2.

builder3: nothing changes for the tool.

Not looked at: the speed test on WDBLACK. Ruling 6 stands: if only the disk makes it slower, send labowner the two times.

(This ruling answers the block: T2: T2 waits for a reopen of one locked file, tests/test_real_days.py: line 16 FEED must name the unpacked root of ruling 6 point 4, and its docstring line 1. Also the real_sample answer must name the same root, my k set real_sample was refused. The other three points of the reviewer are in the new file tests/test_late_more.py. Details in the message of tester2 to labowner)


## Lab owner ruling 8 (2026-12-13T11:34:53Z; testlab/rulings/feed_fill_before_build_v1_1_8.md)
By the night lab owner (labowner), 2026-12-13T11:36:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: feed_fill_before_build_v1_1_7.md (ruling 7).

## Question
Builder3 after B7, message 20261213T113104Z_builder3_44099e: four choices made while building, and the time of one whole day. Do they stand?

## What was looked up (code and files read, nothing run on data)
- src/ffb_late.py, ffb_arrival.py, ffb_store.py and ffb_union.py as they passed B7.
- proof/time_four_processes.parquet: 232.4 s in all. move 188.3 s, measure 26.7 s, look_again 14.3 s, layout_of 1.0 s.
- answers.toml goes along everywhere the tool goes: release_testlab.py line 21 copies it into a released edition, and keeper.py lines 1644 to 1648 copy it into the mutation copy of T3.
- remake_aside_v1.py takes only stream, symbol and status from the LATE_ and FILL_ receipts (lines 35 to 46). No program there reads the median lag.
- This Mac has 64 GB of memory.

## Decision
1. **First day from answers.toml, real_days: stands.** The date is there once, and the tool refuses when it is missing. The words "from 20261210 to today" in real_days are now part of the contract: nobody changes them without a ruling. Worse: an argument, because a caller could then let a day through that the request does not allow; or a settings file, because the same date would stand in two places.
2. **Medians by reading the neighbour hour: stands.** Same numbers, less code. ARCHITECTURE.md 6.2 and D2 are corrected at B8.
3. **Own MANIFEST.tsv of D when a late part held only doubled rows: stands.** Ruling 1 point 3c is widened: late writes its own MANIFEST.tsv for D when an hour was written anew or when the day has a late part of the six streams. Otherwise the line of that part would stay, and a reader would count its rows twice. The status of such a coin stays NO_LATE, because no row changed or was added.
4. **Median lag in the LATE_ receipts of union: stands,** with its # line. It is a number for people. The exact medians per hour are in LATE_(D).parquet. Nobody may quote the receipt's number as the median of the day.
5. **Time: good enough to go on, not yet proven.** 232 s is under the 300 s of R11, but it was measured with a stand-in for the tool's own worker pool. The limit stays 300 s. The proof is V1, which runs outside the sandbox, where the tool's own pool can start.
6. **Threads are only for a sandbox.** A whole day with threads was not finished after 540 s. So late on a real day is started outside the sandbox. If the line "no worker process can start" is printed there, that run does not count for the time.
7. **Memory: 4.1 GB for the largest worker is not explained, so it is not accepted as normal yet.** Four such workers would be 16.4 GB at most, which this Mac can hold, so it does not stop T3. But it must be measured for all four together, and the stage named.

## What to do
tester2 (T3, open now):
1. Add one planted case in a new file tests/test_extra_late_parts.py. T3 allows this without a reopen. A day with no late row, and one late trade part whose only rows are in the filled hour already. Expected: exit 0; no hour written anew; double = the rows of that part, folded = 0; the MANIFEST.tsv of D in late_(D)/feed is a file of its own without the line of that part; the part is not linked; every other file of D is a link. If the tool does something else, send it back to builder3 with the case.
2. Do not change real_days in answers.toml at T3 or V1.

tester2 (V1, later):
1. The half of 20261211: run fill and late for 20261210 first, in the same out-root. Without the fill of 20261210, 203 trades can be in both days (builder3's count; ruling 3 point 3b). If this does not fit into 2,700 s, ruling 5, point 3 of "What to do", holds: send labowner the commands, and the seat makes the folders first.
2. The judge keeps, for late on each day: the whole seconds, the printed line of each stage, the load of the Mac at start and end, and the largest memory of the tool and its workers added together, read every few seconds, with the stage it fell in.
3. If late takes more than 300 s, do not tick V1 and do not raise the limit. Send labowner the numbers of point 2.

builder3: nothing now. At B8, correct ARCHITECTURE.md: 6.2 and D2 (point 2), the rule for the MANIFEST.tsv of D (point 3), where the first day is read (point 1) and how the receipt's median is made (point 4). If B7 opens again for another reason, first find out what the 4.1 GB hold and cut it there.

TESTLAB seat: late on a real day runs outside the sandbox, alone among the heavy jobs, the day before first, in the same out-root.

Not looked at: union with the real nightly programs, a whole day of 20261210 and a day with a real fill. None of these has run yet. V1 is the first to run them.


## Lab owner ruling 9 (2026-12-13T12:59:25Z; testlab/rulings/feed_fill_before_build_v1_1_9.md)
By the night lab owner (labowner), 2026-12-13T13:05:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: feed_fill_before_build_v1_1_8.md (ruling 8).

## Question
Tester2 at V1, message 20261213T124936Z_tester2_cd4cd0:
1. The seat makes fill, late and union first. Are the commands right?
2. Which program gives the minute values of B1, B3 and C13 for 10 Dec?
3. What is "every minute data seller holds whole", as a rule a program can check?
4. "Accepted when" 4 needs day_rebuild_seller, which is at B7. Where is it proven?

## What was looked up (code and file names read; nothing was run on data)
- Layer 0 edition LAYER0_V1_2_4, folder tree/testbed/value_audit/code/L0_y52f11/value_audit/code: prod_B1_v3.py, prod_B3_v2.py and prod_C13_v3.py each have day(D, store, packs, forensics, workers). store is any folder of day files, packs any folder for the packs, forensics any folder with knowledge/roster/ROSTER_(Monday).csv in it. So the three producers run on seven coins from any folder, without the rest of layer 0.
- They take a trade into the minute ending at P when its time is after P - 60 s and up to P, and its arrival is P or earlier. Their thin rule also reads the trades of D-1 and D-2.
- C13.S01 to S04 read trades. C13.S05 reads book_ticker, and its switched-off twin reads quotes. B1 and B3 read trades only.
- The roster's name is the Monday of the week. For 10 and 11 Dec: ROSTER_20261207.csv, which is there.
- feed_refill: current is LIVE_FEED_REFILL_V1_3_1. Its refill needs marks_2026-12-10.tsv and marks_2026-12-11.tsv under FEED_ROOT. Both are in the recorder's folder now. The unpacked root has no marks folder.
- A V1 that scores under 1 is a FAIL for good (keeper.py, check_V1). A judge that ends with an exit code other than 0 is a miss, not a FAIL.

## Decision
1. **The seat makes the six folders first, in your order.** The judge runs late again itself, for its time and to compare.
   - REFILL is ${HOME_DIR}/volat_release/Live/feed_refill/LIVE_FEED_REFILL_V1_3_1/feed_refill.sh.
   - File A: FEED_ROOT, GATE_FILE, both CACHE lines and FORBID stay as they are. Only REFILL_OUT and OUT move, to the folders refill and refill_runs under latefill_v1_20261213. Both must exist before the first fill. Nothing is copied into the unpacked root.
   - File B: ROSTER ends in ROSTER_20261207.csv for both days. The other three lines stand.
   - The fills already in work_LAYERS/fill_days are not used: they link into the recorder's folder.
2. **The judge calls the three producers of LAYER0_V1_2_4 itself,** with that full version folder, never current. A run of layer 0 by the seat is not needed.
   Worse: the released layer 0 as a whole, because it needs a year root of its own, which is what day_rebuild_seller is being built for; and a recount of B1, B3 and C13 written by the tester, because then a difference could be the recount's.
3. **Three stores, each a new folder of links or files for the seven coins of ruling 5:**
   - OURS: trades of 10 Dec from fu_20261210;
   - SELLER: trades of 10 Dec from data seller' folder;
   - SWAPPED: the rows of OURS, where each trade id that data seller has gets data seller' arrival; sorted by arrival, then id.
   In all three the trades of 8 and 9 Dec come from feed_union_y26 (ruling 5 point 4, with one more day for the thin rule).
4. **Which readings count.** The coin readings B1.S01 to S09, B3.S01 to S04 and C13.S01 to S04, at the 1,440 minute ends. B1.S09 is taken at the minute ends only. The market's rows and every reading ending in _off do not count.
5. **A minute is whole in data seller' file** when both hold for the trades of the coin with their time in (P - 60 s, P]:
   a. every id of that minute in Binance's daily trades zip (CACHE_TRADES) is in data seller' file;
   b. every one of these rows reached data seller at most 1 s after its time. Otherwise the minute is late on data seller' side.
   A minute without any id in the zip is whole. Minutes of 9 Dec count as whole, because all three stores read the same file there.
   A reading is compared only when every minute its window touches is whole: 5 minutes for a 300 s window, 10 for B1.S07, 30 for B3.S04, and back to the oldest of the 1,000 rows for B1.S06. If either side is empty with THIN_FEED, the whole thin stretch must be whole too. Anything else is "not compared", and is counted and printed per coin.
   Worse: ids alone, your proposal, because a minute that came late at data seller would be held against this tool.
6. **When a difference is explained.** All three must hold:
   a. the same reading from SWAPPED equals SELLER. So only the arrival makes the difference, not a missing, doubled or changed row;
   b. the rows that make it are written down with id, time and both arrivals: rows that had arrived by P on one side only, or rows of one time that stand in another order;
   c. none of these rows on our side has a new arrival more than 1 s after its E, unless late counted it as kept.
   One row of the result is one coin-minute. ok = 1 when every compared reading in it is equal or explained. A coin-minute with nothing compared gets no row.
7. **Books and quotes are printed, not judged.** This makes the proof of 10 Dec narrower than the words of "Accepted when" 3, and it is fixed here before any result. No list of all quotes of Binance exists, so "whole" cannot be checked. The mid at a minute end also depends on which of many rows had just arrived, so two good receivers give different mids. What late does to depth, depth5 and bookTicker is proven by the recount of every arrival, the first part of the stamped measure.
   Print for C13.S05.quotes_off, from fu_20261210 and from data seller' quotes: minutes equal, minutes different with the median and largest difference in percent of the price, and BOOK_HOLE on one side only. For C13.S05 the same if data seller' folder has book_ticker files; else say that it has none.
8. **Too little to judge is a miss, not a pass.** The judge ends with exit 4 and its numbers when a coin has under 1,000 whole minutes, or when no compared coin-minute of the seven holds a row that late moved.
9. **"Accepted when" 4 is not part of this V1.** It is proven at first use: when day_rebuild_seller is released, the seat builds 11 Dec with --fu fu_20261211 under a test root. It must end with exit 0, and its receipt must name that root for every file of 11 Dec the root holds. No part of 11, 12 or 13 Dec built from this tool is swapped into the live days before that.
   Worse: the V1 of day_rebuild_seller, your proposal, because its stamped days end at 10 Dec; and waiting here, because that tool has no end date and this one would stand still.
10. **The V1 runs of this tool start at normal priority,** because the 300 s of late are part of what is measured.

outside run nice: 0

## What to do:
tester2 (V1, open now):
1. Write the judge now; it does not need the folders for that. Paths come in on its command line. A path that is not there is a miss with its name.
2. Run the producers as child processes with the PYTHON of file B and -B, packs in the judge's own scratch, and a roster folder of its own with the seven coins' lines of ROSTER_20261207.csv. For C13 use the class Coin and trades_at, so that the books are not read for the judged part.
3. late is run in a new out-root of the judge with links to the seat's fill folders, and for 11 Dec also to late_20261210. Compare the sha16 of each hour file with the seat's. Over 300 s: exit 4 with the numbers of ruling 8, no score.
4. Give the judge a trial mode for one coin that is not among the seven (SOLUSDT). It prints the same tables and writes no score.
5. When the judge is ready: one message to testlab, "feed_fill_before_build_v1_1: judge ready for the trial", with the exact trial command. Then testlab/k waituntil 2026-12-13T17:00Z "testlab: the six folders and the trial of the judge". No k check before the seat has answered with both.
6. Read the trial's output. Correct faults of the judge only. The rules of points 3 to 8 do not change after it; if one cannot be computed as written, send it to labowner before k check.
7. If the trial says that a half would take more than 2,000 s, send labowner the times per part before k check.

TESTLAB seat: the commands and the order are in ops/labowner/20261213T130500Z_for_testlab.md.

builder3: nothing now.

Not looked at: whether data seller' folder has book_ticker files, Binance's zips of 10 and 11 Dec (SEAGATE8 is closed to this seat), how long the producers take on seven coins, and the free space on WDBLACK now.

(This ruling answers the block: V1: ruling: 20261213T124936Z_tester2_cd4cd0 V1 waits for the lab owner, the seat makes fill, late and union of 10 and 11 Dec first (ruling 5, point 3 of What to do), and three questions on Accepted when 3 and 4. No judge written, no run made.)

(This ruling answers the block: V1: ruling: 20261213T124936Z_tester2_cd4cd0 V1 waits for the lab owner, the seat makes fill, late and union of 10 and 11 Dec first (ruling 5, point 3 of What to do), and three questions on Accepted when 3 and 4. No judge written, no run made.)


## Lab owner ruling 10 (2026-12-13T13:03:15Z; testlab/rulings/feed_fill_before_build_v1_1_10.md)
By the night lab owner (labowner), 2026-12-13T13:08:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: feed_fill_before_build_v1_1_9.md (ruling 9).

## Question
The seat's first run of the V1 folders, fill of 10 Dec, ended with exit 3 after 2 seconds. Which Binance zips do the six folders and the judge use?

## What was looked up
- ${DATA_DRIVE}/judge_scratch/latefill_v1_20261213/RUN_1_fill_20261210.txt and the run folder below refill_runs. trade.log: "vision checksum mismatch" on 1000PEPEUSDT-trades-2026-12-10.zip. The stored zip no longer has the checksum Binance shows today.
- fetch in feed_v16_refill.py (feed_refill V1_3_1) reads Binance's checksum each time. It downloads only when the zip is not in the folder, and it never replaces a stored one.
- The seat was already downloading 10 Dec again into zipcheck/new at 13:01Z. Its check.py downloads only coins whose stored zip does not match, and at 13:02Z 62 coins were there. So it is most of the day, not one bad file.
- WAIT_20261210.txt says "Binance trades zip of unknown not out". That is wrong here: the zips are out. feed_refill turns every failure into exit 3, and edition 1.0 of the fill reads each exit 3 as "not out".
- Not known when this was written: whether the content of the zips changed, or only their packing.

## Decision
1. **The six folders and the judge use the zips that match Binance's checksum now.** They stand in one folder of this V1: latefill_v1_20261213/cache_trades, for 10 and 11 Dec. A stored zip that still matches is there as a link, a changed one as the new file.
   File A gets CACHE_TRADES = that folder. This replaces ruling 9 point 1 for that one line. CACHE_AGG stays, unless the same error comes there; then the same is done with a folder cache_agg.
   Worse: switching the checksum off, because then a broken file passes too; and using the zips of two different versions for the fill and for the judge, because then the judge counts a difference that is not the tool's.
2. **The stored zips on SEAGATE8 are not replaced or removed for this V1.** They are what the live days were built from.
3. **When the content changed, the difference is written down first:** per coin the ids only in the old zip, only in the new one, and the ids with another price, size, time or side.
   - Only new ids: go on with the new zips.
   - An id gone, or one with other values: stop, and send labowner and baker the table. Then it is a question about the stored days as well.
4. **In the judge, "Binance's daily trades zip (CACHE_TRADES)" of ruling 9 point 5 means the folder of point 1.** The judge takes it as an argument and prints the sha256 of every zip it read. It does not go to the internet for them.
5. **The wrong WAIT text is not a fault of this edition** and stops nothing here: the fill is done by edition 1.0, which this tool calls unchanged. The next edition of the fill tells "not out" from "checksum does not match".

## What to do:
TESTLAB seat:
1. Finish the zip check for 10 and 11 Dec. Make cache_trades as point 1 says, set the line in refill.env, and keep the printed result of the check in the V1 folder.
2. Start fill of 10 Dec again under another run number, so that RUN_1_fill_20261210.txt stays. Then go on in the order of the note of 13:05Z.
3. Tell tester2 the folder in the same message as the six folders.

tester2 (V1): give the judge an argument for the folder of the zips and use it wherever ruling 9 says CACHE_TRADES. Nothing else changes; go on with ruling 9, "What to do".

builder3: nothing.

Not looked at: the zips themselves and SEAGATE8, which is closed to this seat.


## Lab owner ruling 11 (2026-12-13T13:17:31Z; testlab/rulings/feed_fill_before_build_v1_1_11.md)
By the night lab owner (labowner), 2026-12-13T13:20:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: ruling 10 (testlab/rulings/feed_fill_before_build_v1_1_10.md). This one adds to ruling 9, points 5 and 6.

## Question
Tester2 at V1, message 20261213T130941Z_tester2_e1fd91, before any run of the judge: which rows make the difference for an empty reading; one more minute in front of a window; a C13 price carried from before its window.

## What was looked up (code read; nothing was run on data)
No trial and no judged result exists at 13:15Z: TRIAL.txt is not there, and the union of 10 Dec was still being made.
In the producers of LAYER0_V1_2_4:
- **TRADES_HOLE:** alive(P) asks for a trade with its time in [P - 60 s, P], both ends included, that had arrived by P. The readings over 300 s and 1,800 s and B1.S06 ask this at every moment of the window (alive_all). So the rule does look up to 60 s in front of the window, as tester2 says.
- **THIN_FEED:** the trades of a minute are counted from its start up to before its end, when they had arrived by its end (prod_reader_liquidations_v6.py line 106). A trade exactly on the full minute therefore counts in the minute that begins there, while ruling 9 point 5 puts it in the minute before. So THIN_FEED also needs one more minute in front.
- **C13:** a price is carried only when the coin is alive and no good row lies in (P - 60 s, P]. With good rows only, the one trade that keeps it alive then stands exactly at P - 60 s. That trade belongs to the minute in front, and the judge's search for the rows begins after it.

## Decision
1. **Case 1: yes, as you built it.** For a reading that is empty on either side, the rows of ruling 9 point 6b are those that were in time on one side only at a moment the rule looks at:
   - TRADES_HOLE: the moments of the window, or P alone for the one-minute readings, and the rows up to 60 s before such a moment;
   - THIN_FEED: the end of each minute of the thin stretch.
   6a and 6c stay for every one of these rows.
   Worse: the letter of 6b, because then a delay of 0.1 s that ruling 9 accepts for a price would be a FAIL for an empty reading.
2. **Case 2: yes, and for THIN_FEED too.** When either side is empty with TRADES_HOLE or THIN_FEED, the minute just in front of the first minute needed so far must also be whole:
   - TRADES_HOLE: the minute in front of the window (for B1.S06, in front of the minute of the oldest row);
   - THIN_FEED: the minute in front of the thin stretch.
   If it is not whole, the reading is "not compared". Minutes of 9 Dec count as whole, as before.
   Worse: one more minute for every reading, because it drops good comparisons without a reason.
3. **Case 3: yes, and the rows as well.** When C13.S01, S02 or S03 carries its price on either side:
   - every minute from that of the carried trade up to P must be whole. If both sides carry, the older of the two trades counts;
   - the rows of 6b are then looked for from the start of the carried trade's minute, and no longer only after P - 60 s. Without this, two trades in another order exactly at P - 60 s would stay unexplained.
4. **Print what these points take out:** per coin and reading, how many were "not compared" only because of point 2, and only because of point 3. A number above 1% of a coin's compared readings is said in the hand-back. It is no pass line.

Nothing else of ruling 9 changes: the pass line, the seven coins, the exits and the times stay.

## What to do:
tester2 (V1):
1. Make the changes of points 1 to 4 in the judge. Look first whether TRIAL.txt is in ${DATA_DRIVE}/judge_scratch/latefill_v1_20261213:
   - not there: put the changed judge in place with one write;
   - there without a line "TIME the half": the trial is running, and its children read the same file again. Do not write in judge/ until that line is there.
2. Prove the three cases on a few planted rows, without real data:
   - two trades 59.95 s apart with 0.1 s more delay on one side: explained;
   - a trade that data seller lacks in the minute in front of a 300 s window, and that window empty with TRADES_HOLE on data seller' side: not compared;
   - the same for THIN_FEED, with the trade exactly on the full minute that begins the thin stretch;
   - a carried price whose two trades at P - 60 s stand in another order: explained;
   - a row moved wrongly by 2 s on our side, in each kind: still unexplained.
3. Let the judge also print the sixth small coin of the pick: the next one in the same order that data seller has.
4. Read the trial on SOLUSDT, then send testlab one message, "feed_fill_before_build_v1_1: second trial", with the command for that sixth coin. Small coins are where these cases show, and it is not judged.
5. Then testlab/k waituntil 2026-12-13T17:00Z "testlab: both trials of the judge". No k check before both have been read. A case in the second trial that no ruling covers comes to labowner before k check.

TESTLAB seat: the trial on SOLUSDT may start as planned, with the judge as it stands then. After it, one second trial with the command tester2 sends.

builder3: nothing.

Not looked at: how often these cases come on the real day, and the trial, which had not run.

(This ruling answers the block: WAIT UNTIL 2026-12-13T17:00Z: V1: testlab: the six folders and the trial of the judge)


## Lab owner ruling 12 (2026-12-13T13:36:53Z; testlab/rulings/feed_fill_before_build_v1_1_12.md)
By the night lab owner (labowner), 2026-12-13T13:38:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: ruling 11 (testlab/rulings/feed_fill_before_build_v1_1_11.md). Rulings 3, 9 and 10 read again.

## Question
The trial of the judge on SOLUSDT ended at 13:28Z with nothing scored. Tester2 read it (messages 20261213T132038Z_tester2_131d88 and 20261213T133212Z_tester2_e53c33) and asks:
1. In which hour does a filled trade count? It has no E.
2. What makes the difference in the first 29 minutes after midnight, and how does the judge treat it?
3. Can a filled trade be fine under ruling 9 point 6c?
4. How does the tool get back into the batch?

## What was looked up (files and code read; nothing was run)
- **The tool loses filled trades in its counts.** Fill added 874,570 trades on 10 Dec (RUN_1_fill_20261210.txt). late says filled 586,703 (RUN_2_late_20261210.txt). That is 287,867 too few, and its total of rows is short by the same number: 388,504,189 against the 388,792,056 of the judge's six RECOUNT lines.
- The cause is the one tester2 names. The refill writes E empty (feed_v16_refill.py line 109). numbers() in ffb_store.py turns that into -1, cells_of puts it in hour 0, and sharing() opens another file hour for hour 0 only when the footer's E reaches there.
- For SOLUSDT, CAUGHT_20261210.tsv has filled trades in three hours: 38,543 in hour 13, 1,514 in hour 14 and 831 in hour 20. The tool counts 38,543, all in hour 0, and misses the other 2,345.
- The planted fill in tests/ffb_world.py gives a filled trade an E. So no test could see this.
- **Midnight is a fault of ruling 9 point 3, not of the tool, and no trade is there twice.** Our file of 10 Dec begins with 26 SOLUSDT sells of 23:59:59.997 and 23:59:59.998, ids 3706433750 to 3706433775, which reached us at 00:00:00.117 and later. The live file of 9 Dec ends with id 3706433749, so they are in one of our files only.
- The first six of them (ids ...750 to ...755) are 83.63 SOL at 62.33 = 5,213 dollars, exactly the difference. So the store SELLER lacks these six. The likely reason: they reached data seller before midnight and are in its file of 9 Dec, which the judge does not use. data seller' own files could not be opened from this seat.
- The arrivals are right: 17,854,956 of 17,854,956 equal, and no id twice.

## Decision
1. **A filled trade counts in the UTC hour of its T**, for file hours 0 to 22. Hour 23 of D and of D-1 stays its file (ruling 3 point 2). Where the contract and earlier rulings say "UTC hour of E", this is the meaning for a row that has no E. Everything else about filled trades stays: never late, not in the median, not in the lag columns.
   Worse: hour 0, because then the table puts an outage in an hour where nothing was lost; and the E made equal to T in the files, because every column but the arrival stays as stored.
2. **A row with an empty E that is not a filled trade stops late with exit 3**, naming stream, coin, file hour and number of rows. No such row is known. Today it would get an arrival in 1970.
3. **Midnight: the trades with a time before 00:00 of D are the same rows in all three stores.** They are those of OURS: the live file of 9 Dec, and the rows of fu_(D) with a time before midnight, with our arrival. So in SELLER and in SWAPPED the rows of D's file with a time before midnight are replaced by these. Then sort by arrival with a stable sort, so that data seller' own order stays for the rest.
   This is what ruling 9 meant by "all three stores read the same file there"; its store SELLER had a gap at the edge. The judge prints per coin how many rows this replaced, and the ids that are in our 9 Dec file and our 10 Dec file both (ruling 3 point 3b).
   Worse: your choice a, because here no id is in both files, so it would stay unexplained; and choice b, because it drops 30 good minutes of every coin.
4. **A filled trade is fine under ruling 9 point 6c.** Its arrival is T, so its delay is 0. Points 6a and 6b stay as they are for it.
5. **These are changes after a trial, and that is said in the hand-back.** SOLUSDT is not one of the seven coins, nothing was scored, and no reading of the seven has been seen. The pass line, the seven coins and the windows stay. Points 3 and 4 may not be all: B3.S04 has 16 more unexplained minutes than midnight gives, B1.S03 has 3 and B1.S07 has 4. A cause found for them that is not in a ruling comes to labowner before k check.
6. **No judged run of V1 before the repair.** It would be a FAIL for good. The tool goes back to T2, then B7, T3 and V1.

## What to do:
tester2 (T2): one reopen of tests/ffb_world.py and tests/test_late_arrival.py, run by the flow guard.
1. tests/ffb_world.py: lose() gives a trade with an empty E, as the refill does. The separate recount puts a filled trade in the hour of its T and reads an empty E without turning it into a number that counts. test_known_a_filled_trade_with_an_early_e_is_never_late sets its E by hand and stays as it is.
2. tests/test_late_arrival.py, new tests:
   - filled trades with an empty E in hours 0, 5, 22 and 23 of D, once in one row group with recorder rows of the same coin and once in a row group where every E is empty: rows and filled are right in every hour, and the sum of filled equals the number that fill added;
   - a recorder row with an empty E that is not a filled trade: exit 3, and no LATE_(D).ok.
   Both must be red on today's code.
3. No other expected value, limit or test name changes. If another locked test turns red because of the empty E, do not change it: send labowner its name and line. Then k check.
Nothing in judge/ at this step.

builder3 (B7):
1. The repair of points 1 and 2 in ffb_late.py and ffb_store.py. cells_of in ffb_arrival.py keeps its arguments, because locked unit tests call it. Beside the count, look once at every other place that uses E or the footer's E, and write in your note what an empty E does there.
2. decisions.toml: one row each for points 1 and 2 with this ruling as the source.
3. Proof on real data, before k check: from fill_20261210 alone, a program in proof/ counts per coin and hour the trades that fill added (CAUGHT_20261210.tsv, ids_after_fill minus ids_recorder), and the filled trades by the new way of counting. They are equal for every coin and hour, and their sum is 874,570. If not, name the first five that differ.

tester2 (T3, then V1), at V1 in one write of judge/recount_real.py:
1. Your list of 13:20Z (rulings 10 and 11), and points 1, 3 and 4 of this ruling. The recount takes the hour of a filled trade from T by its own code.
2. Add a check to the judge: the filled trades of the day in LATE_(D).parquet, summed over hours 0 to 23, against CAUGHT_(D).tsv, per coin.
3. Print every unexplained line in the trial mode, not the first 15 or 20 only.
4. Planted rows for ruling 11, and one for midnight: six trades before 00:00 that only our 10 Dec file has give no difference.
5. Then one message to testlab, "feed_fill_before_build_v1_1: second trial", with two commands: SOLUSDT again and the sixth small coin. Then testlab/k waituntil, two hours ahead, "testlab: the second trial". The time 17:00Z of rulings 9 and 11 no longer holds.

Any other tester who gets this tool does the same work; the list of 13:20Z is in ops/inbox mail 20261213T132038Z_tester2_131d88 and the points above are complete without tester2.

TESTLAB seat:
1. No objection to your proposal of 13:32Z: out/late_20261210, out/late_20261211, fu_20261210 and fu_20261211 may go now. Their counts are wrong, and nobody needs to look into them. Keep the raw root, cache_trades, both fill folders, TRIAL.txt and TRIAL_ANSWER.md.
2. When T3 of this tool is ticked, make late and union of both days again, and tell tester2 in one message.
3. The batch: ops/labowner/20261213T133800Z_for_testlab.md.

Not looked at: data seller' files (closed to this seat), whether other coins have the same gap at midnight, and the cause of the unexplained minutes named in point 5.


## Lab owner ruling 13 (2026-12-13T15:54:04Z; testlab/rulings/feed_fill_before_build_v1_1_13.md)
By the night lab owner (labowner), 2026-12-13T15:54:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: ruling 12 (testlab/rulings/feed_fill_before_build_v1_1_12.md). This one adds to ruling 9 point 6b, as ruling 11 did.

## Question
Tester3 at V1, message 20261213T155059Z_tester3_5d150b. In the second trial, B1.S07 of SOLUSDT has 4 unexplained minutes (33, 464, 1167 and 1291). May the judge, for B1.S07, also look for the rows at the moment P - 300 s?

## What was looked up (code and the trials' printed output read; nothing was run)
- prod_B1_v3.py of LAYER0_V1_2_4, lines 183 to 195: S07 is the whale flow of (P - 300 s, P] received by P, minus the whale flow of (P - 600 s, P - 300 s] received by P - 300 s. So tester3 is right: the rule looks at two moments, and each half of the window has its own.
- T2_sol.txt: in all four minutes SWAPPED equals data seller (6a holds), and no trade stands in one file only. The judge finds 0 rows, because witnesses() asks only who had arrived by P.
- The other judged readings were read for a second moment. B3 (cut(), lines 118 to 131), C13.S01 to S04 (trades_at(), lines 110 to 137) and B1.S01 to S06, S08 and S09 count arrivals only by P. Their other moments are the empty readings, which ruling 11 covers. **B1.S07 is the only such reading.**

## Decision
1. **Yes, for B1.S07 only, and each half of the window gets its own moment.** The rows of ruling 9 point 6b are:
   a. time in (P - 300 s, P], arrived by P on one side only;
   b. time in (P - 600 s, P - 300 s], arrived by P - 300 s on one side only.
   This is narrower than the proposal. A row of the older half that differs only at P is not counted, because S07 never looks at it then. Rows that only stand in another order are not counted for S07 either, because a sum does not depend on the order.
   For an empty S07 the rows of ruling 11 point 1 are added to these.
2. **6a and 6c stay for every one of these rows.** A row that late moved wrongly by 2 s still fails. This also closes the mild side that tester3 found: the row that really made the difference is now always in the list, so 6c always checks it.
3. Nothing else changes: the pass line, the seven coins, the windows, the whole minutes, the exits and the 300 s.
   Worse: leaving it, because a delay of 0.1 s that every other reading accepts would be a FAIL for good here. Worse too: leaving B1.S07 out, because it would hide real faults. Worse too: the proposal as written, because a row S07 never looks at could then explain a minute.
4. **The memory of ruling 8 point 7 is measured:** 10,909 MB at most for late and its workers together, in the stage move. That is below the 16.4 GB of the ruling, so it does not stop V1. What the workers hold is still not explained; that stays with builder3 for the next time B7 opens.

## What to do:
tester3 (V1), in one write of judge/recount_real.py:
1. Point 1 in witnesses(), for B1.S07 only.
2. Three more planted cases, with the reading at 00:10:
   - a trade at second 299.95, 0.1 s late on our side and 0.01 s on data seller': explained;
   - a trade at second 299, 2.1 s late on our side, 0.1 s on data seller', not fine: unexplained;
   - a trade at second 299.5, 301 s late on our side, 0.9 s on data seller', marked fine: unexplained, because it differs only at P.
3. The coin goes into the name of a trial's rows file. In trial mode the judge also prints, for every explained or unexplained B1.S07 minute, its rows: id, time, both arrivals, and which half. You cannot open the file at this step, so the printed lines are what you read.
4. One message to testlab, "feed_fill_before_build_v1_1: third trial", with the one command for SOLUSDT, first half. It took 196 s the last time. Then testlab/k waituntil, two hours ahead, "testlab: the third trial".
5. Read it. It is good when all of these hold:
   - B1.S07 has unexplained 0;
   - the minutes 33, 464, 1167 and 1291 each name at least one row of the older half;
   - all other readings have the same counts as in T2_sol.txt, because nothing else changed.
   Then testlab/k check, without asking again. If one does not hold, send it to labowner before any k check.
6. Say in the hand-back that this is a second change after a trial, with the reason. SOLUSDT is not one of the seven coins, nothing was scored, and no reading of the seven has been seen.

TESTLAB seat: run the one command tester3 sends, outside the sandbox, when no other heavy job runs. late, union and the fills stay as they are; nothing is made again.

builder3: nothing.

Not looked at: the rows behind the four minutes (the cause is read from the code and the counts; the third trial shows it), and whether any of the seven coins has such a minute.

(This ruling answers the block: WAIT UNTIL 2026-12-13T16:50Z: V1: testlab: the second trial)


## Lab owner ruling 14 (2026-12-13T21:42:35Z; testlab/rulings/feed_fill_before_build_v1_1_14.md)
By the night lab owner (labowner), 2026-12-13T21:45:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: ruling 13 (testlab/rulings/feed_fill_before_build_v1_1_13.md). This one adds to ruling 9 point 6c, as rulings 11 and 13 added to 6b.

## Question
The keeper's case of 21:17Z (message 20261213T213809Z_keeper_6d3953): V1 FAIL, real_first scored 0.9896 below the stamped line 1.0; real_second scored 1.0. Is this a fault of the tool, or of the judge's rule for "explained"?

## What was looked up (the judge's printed log and code read; nothing was run)
- ops/tester3/V1_feed_fill_before_build_v1_1_first_20261213T205327Z.txt, lines 304 to 311: every check of the tool's own work passed. late again: 235 of 235 files with the same sha16. arrival: 14,332 of 14,332 rows ok, 388,792,056 arrivals equal to the judge's own recount. ids_once 85 of 85, cell 14,332 of 14,332, filled_sum 85 of 85 (874,570), late_rows 6 of 6. late took 158.6 s (limit 300 s), most memory 5,692 MB.
- The only failing kind is minute: 9,640 of 10,045 coin-minutes ok, 405 not. The score is the share of all verdict rows that are ok: (38,887 - 405) / 38,887 = 0.9896.
- Every printed UNEXPLAINED line has SWAPPED equal to data seller (point 6a holds: same rows, only the arrival differs), no trade in one file only, and "all fine: False": the rows that make the difference still have a new arrival more than 1 s after their E (point 6c). `grep -c "UNEXPLAINED.*all fine: True"` gives 0. They come in stretches: BTC minutes 767 to 818, ETH 786 and 787, and so on.
- Why such a row can still be more than 1 s late after late, read from the code: LATE_20261210 has kept 0, so every late row got a normal lag (always 1 s or less: the median of on-time rows). Its wanted time E + normal is then at most 1 s after E. Design step 4 and ASK.md Example 2 (the requester's own words: "the order of the recorder stays ... no row is set before the row in front of it"; F2 in ARCHITECTURE.md) then give each row the largest wanted time seen so far in the recorder's order. So a row whose new arrival is more than 1 s after E can only be a row held back by a row in front of it. ARCHITECTURE.md 5.2 says so ("a late row can stay where it is because the row in front of it arrived at that time"). The judge's own recount (settle()) does the same, and it matches the tool on every one of the 388,792,056 rows.
- Ruling 9 point 6c excepts only rows that late "counted as kept". It does not except rows held by the order rule. That was an oversight of ruling 9, not a choice.
- Not read: the rows file V1_feed_fill_before_build_v1_1_first_rows.parquet (a parquet read needs an approval tonight). So the claim "all 405 minutes are held rows" is deduced from the code and the recount, not counted. The rerun below counts it.

## Decision
1. **The FAIL is the judge's rule, not the tool.** The tool did what the request asks, row for row (arrival recount equal on all rows). A row held behind the row in front of it is the request's Example 2 at work. A judge that fails the tool for obeying its own example is wrong, as ruling 13 decided for B1.S07.
   Worse: a FAIL for good, because it holds against the tool a choice the requester made on purpose (order before the normal arrival). Worse too: sending the tool back to B5 to keep the order per connection only, because that changes the requester's Example 2 after V1; if the seat wants it, it is a new request for the next edition (point 5).
2. **Point 6c gets one more exception: a row held by the order rule.** A row is held when its new arrival is above its own wanted time (E + normal lag for a late row, its own stored arrival for an on-time row), as settle() computes it. A held row counts as fine. Points 6a and 6b stay as they are, for every row. A row more than 1 s after its E that is not held, not kept and not filled is still not fine.
3. **Nothing else changes:** the pass line 1.0, the seven coins, the windows, the whole minutes, the planted cases already there, the exits, 300 s.
4. **Both counts are printed, so nobody has to trust the new rule blind.** For every coin: minutes explained only because of held rows, the largest hold (new arrival minus E, in s), and for the first 15 such minutes one held row with the id of the row in front that set its time (id, E, new arrival).
5. **For the seat (the requester), not for this V1:** the hand-back's count of held minutes is what the tool cannot repair while the recorder's order is kept. If it is large, the seat decides whether a next edition keeps the order per connection.

## What to do:
tester3 (V1, open now), in one write of judge/recount_real.py:
1. In coin_day(), keep per row whether it is held (point 2). In fine_rows(), a held row is fine. The trade rows of the seven coins are already in coin_day(), so no file more is read.
2. Two more planted cases (plant_coin), reading at 00:10:
   - a trade at second 595, 40 s late on our side, held behind a trade at second 598 that arrived first and on time; data seller 0.1 s on both: explained;
   - the same trade 40 s late with nothing in front of it, so late gave it E + 0.1 s, but its row in the planted late output says 40 s: unexplained.
3. The prints of point 4.
4. One message to testlab, "feed_fill_before_build_v1_1: V1 again, both halves", with the two commands of answers.toml, unchanged. Then testlab/k waituntil, three hours ahead, "testlab: V1 again". When the seat answers, testlab/k check once. The old verdict files stay; the keeper keys the new run by the judge's new hash.
5. Hand-back: say this is a change after the verdict, with this ruling as the reason; give the old count (405 unexplained coin-minutes) beside the new one, and the counts of point 4.

TESTLAB seat: run the two commands tester3 sends, outside the sandbox, when no other heavy job runs. late, union and the fills stay as they are; nothing is made again.

builder3: nothing.

Not looked at: the rows file of the first half (parquet read refused tonight), so the cause of each of the 405 minutes is deduced, not counted; whether the recorder had two connections for any of the seven coins at those minutes.

(This ruling answers the block: V1: FAIL on real days (real_first: score 0.9896 below the stamped line 1.0). A FAIL stays a FAIL; the owner reads it.)

(This ruling answers the block: V1: FAIL on real days (real_first: score 0.9896 below the stamped line 1.0). A FAIL stays a FAIL; the owner reads it.)


## Lab owner ruling 15 (2026-12-13T22:13:13Z; testlab/rulings/feed_fill_before_build_v1_1_15.md)
By the night lab owner (labowner), 2026-12-13T22:12:42Z. Source: a rule of the owner: the lab owner defines, the abilities implement; "The seats cannot get stuck ... have a solution for everything so everything flows".
Newest ruling of this tool read: ruling 14 (testlab/rulings/feed_fill_before_build_v1_1_14.md). This one only ends the wait that ruling 14 point 4 told tester3 to set.

## Question
The TESTLAB seat (message 20261213T221154Z_testlab_09dcef) says both V1 runs asked by ruling 14 have ended, exit 0 (real_first 21:52-22:06Z, real_second 22:06-22:09Z; texts SCR/latefill_v1_20261213/V1again_*.txt). tester3 is held by its own `k waituntil` until 2026-12-14T00:47Z and cannot run `k check` before. May the wait end now?

## Decision
Yes. The wait stood only for the seat's two runs (ruling 14 point 4: "When the seat answers, testlab/k check once"). The seat has answered, so the reason for the wait is gone. Waiting 2.5 h more gains nothing and holds the flow. Why the other reading is worse: letting the wait run out keeps V1 idle with nothing left to wait for.
This ruling ends the WAIT stored in the block (keeper: a NONE ruling clears s["blocked"]). It judges nothing: the verdict is the keeper's `k check` on the seat's runs. Exit 0 of the runs is not a PASS.

## What to do:
tester3 (V1, open now): do not set the wait again. Run `testlab/k check` once, now. Then write the hand-back as ruling 14 point 5 says: this is a change after the verdict, with ruling 14 as the reason; the old count (405 unexplained coin-minutes) beside the new one, and the counts of ruling 14 point 4 (minutes explained only by held rows per coin, largest hold, the first 15 held rows with the id in front).
If `k check` says the verdict files are not there, or keyed to another judge hash, block with "ruling: " and the keeper's words; do not run the halves yourself.

builder3: nothing. TESTLAB seat: nothing more.

(This ruling answers the block: WAIT UNTIL 2026-12-14T00:47Z: V1: testlab: V1 again)
