# ARCHITECTURE: feed_fill_before_build_v1_1 V1.1 (Builder 3, 2026-12-13; status: BUILT, made equal to the code at B8)

Sources: ASK.md (request and design), lab owner rulings 1 to 15 (testlab/rulings/feed_fill_before_build_v1_1_1.md to _15.md; the
newer goes before the older text, and all before ASK.md), SCOPE.md, answers.toml (the contract), decisions.toml, the B3 rows, and code read for
B6: edition 1.0 (testlab/tools/feed_fill_before_build/src), feedunion_v2.py, feedbook_v3.py, feedcommon_v1.py,
feedpack_derivative_ticker_v1.py, FEEDDAY_V3.job.sh, remake_aside_v1.py, and the recorder's sealer feed_v2_seal.py (LIVE_FEED_V1_13).
At B8 this text was made equal to src/ as it passed B7, T3 and V1. Every number names its file or the keeper's run that gave it.
D is the day asked for, P the day before. "File hour" is the hour in a sealed file's name.

## 1. Identity
| field | value |
|---|---|
| tool | feed_fill_before_build_v1_1 (testlab/tools/feed_fill_before_build_v1_1) |
| version | V1.1 |
| area | Daily build, between the fill and the day files |
| owner seat | Builder 3 (build), lab owner TESTLAB (request and design) |
| reviewers | the step keeper's independent reviewer; the testers (T and V steps: tester2, tester3) |
| status | built; B7, T3 and V1 ticked (testlab/tools/feed_fill_before_build_v1_1/.keeper/state.json, "runs") |
| asked by | TESTLAB seat, 13 Dec 2026 06:57Z (ASK.md) |
| related | edition 1.0 (called for fill and check), the nightly feed programs (called by union), day_rebuild_seller (reads the union root) |

## 2. Purpose and scope
### 2.1 The question it answers
What would the day look like if the line had not been slow? Rows that came late get the arrival time of a normal connection, as an
estimate, and the day files are made from that.
### 2.2 What it does NOT do
| expected thing | who does it instead |
|---|---|
| fetch or fill lost trades | edition 1.0, called unchanged |
| leave out old packs of D in a rebuild | day_rebuild_seller (ruling 1, point 1) |
| open a day tar | the seat unpacks it |
| make aggTrades zips, topLongShort or Hyperliquid files | nobody here; the rebuild takes them from the live union (ruling 2, point 3) |
| change the recorder, the live layer, the nightly job or lab days | nobody here |
| keep the order per connection instead of the recorder's order | nobody in this edition; a next edition if the seat asks (ruling 14, point 5) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| TESTLAB seat | late, then union, for 11 to 13 Dec | the printed lines, LATE_(D).parquet |
| day_rebuild_seller, remake_aside_v1 | --fu | the union root and its LATE_ and FILL_ receipts (stream, symbol and status only: remake_aside_v1 lines 35 to 46, ruling 8) |
### 2.4 Done means
ASK.md "Accepted when", with point 1 as ruling 1 point 3e words it, point 3 as rulings 9, 11, 12, 13 and 14 judge it, point 4 at first use
(ruling 9, point 9), and late on one day under 5 minutes.

## 3. Requirements
### 3.1 Functional (the tests are the tester's; the last column says what each must show)
Every requirement below is proven at T3, receipt receipts/receipts.parquet: 165 tests pass, every line of src/ run by a test (782 of 782),
60 planted faults with 1 survivor named with its reason (.keeper/state.json "runs", T3 at 2026-12-13T14:45:13Z). F19 and F20 came with
ruling 12 and were red on the code before it.
| id | the tool must | test |
|---|---|---|
| F1 | give a late row E plus the normal lag of its stream, coin and hour | ASK.md example 1 |
| F2 | never set a recorder row before the recorder row in front of it, nor later than it was | example 2; a recorder restart, where arrival_seq begins again |
| F3 | refuse a day without FILLED_(D).ok, a sha16 that does not fit, a forbidden root, a late_(D) or a .part folder that is there, a link to no file | example 3 and one planted case each; nothing written |
| F4 | leave filled trades out of the median, the count of 20, the late rows and the running maximum | the two planted cases of ruling 1 |
| F5 | use the median over all coins under 20 on-time rows, and keep the arrival under 20 there too | 19 on-time rows; a stream with 19 in all |
| F6 | fold late parts in, each row once | one new and one double trade; a bookTicker part alone; a part with only doubled rows (ruling 8) |
| F7 | write the MANIFEST.tsv of D and of P as ruling 1 points 3c and 3d, ruling 6 point 2 and ruling 8 point 3 say | the feed opens with feedcommon_v1.hour_files for 24 hours and for hour 23 of P |
| F8 | link everything on a day with no late row and no late part | every file of D is a link, MANIFEST.tsv too |
| F9 | put a row around midnight in exactly one of the two days | the 23:59 case of ruling 1, late run for D and for D+1 |
| F10 | prove ids, row count and order in the same run, else exit 3 without LATE_(D).ok | a planted fault between writing and proof |
| F11 | make the day files with the nightly's programs, then the receipts | a small day; receipts read by remake_aside_v1's own reader |
| F12 | refuse a settings file that lacks a key or names a path that is not there, naming the key | one case per key |
| F13 | pass fill and check on unchanged, also edition 1.0's own --settings, and give back its exit code | a stand-in program that prints its arguments |
| F14 | leave every file under --feed and the fill's out-root as it was | sha16 before and after |
| F15 | read the trade hour 23 of P from P's fill when FILLED_(P).ok is there, and refuse a sha16 that does not fit | the 23:59:59.9 case and the doubled trade of ruling 3: in P only, once; a wrong sha16: exit 2, nothing written |
| F16 | without P's fill, go on and print how many trades of that hour now arrive at or after midnight | the same case without the fill: exit 0, the number 1 |
| F17 | compare hour 23 of LATE_(P).parquet with hour -1 of this run and print each difference, with this run's --late-s | a late part added after P's run: stream and coin printed, exit 0 |
| F18 | print a line for a kept row of file hour 22 of D that arrived at or after midnight | one such row; one just before midnight gives no line |
| F19 | count a filled trade, which has an empty E, in the UTC hour of its T for file hours 0 to 22; hour 23 stays its file (ruling 12, point 1) | filled trades in hours 0, 5, 22 and 23, in a mixed row group and in one where every E is empty; filled sums to what fill added |
| F20 | stop with exit 3, no LATE_(D).ok, on a row with an empty E that is not a filled trade, naming stream, coin, file hour and rows (ruling 12, point 2) | one such recorder row |
### 3.2 Non-functional
| id | need | target | measured |
|---|---|---|---|
| N1 | speed of late | under 5 minutes for one day, 4 workers (ruling 1, point 5; limit 300 s stays, ruling 8 point 5) | 158.6 s for 20261210 with the tool's own pool, in V1 (ruling 14, from ops/tester3/V1_feed_fill_before_build_v1_1_first_20261213T205327Z.txt); 232.4 s and 168 s earlier with a stand-in pool of 4 processes (proof/time_four_processes.parquet; proof/late_on_real_fill.py) |
| N2 | speed of union's own work | under 5 minutes; the nightly's programs are printed one by one and not counted | printed seconds; not added up in this text |
| N3 | memory | one coin-hour per worker | largest worker, move stage, bookTicker hour 15 of 20261210: 4.23 GB, 2.83 GB with MallocLargeCache=0 (proof/memory_of_move.py); largest worker on the whole day 3.5 GB (proof/late_on_real_fill.py); late and its workers together 10,909 MB in the stage move (ruling 13, point 4); 5,692 MB at most in V1 (ruling 14) |
| N4 | disk | only hours written anew; printed in GB | printed |
| N5 | same output | a second late into another out-root gives byte-identical files | a test; in V1 late again gave 235 of 235 files with the same sha16 (ruling 14) |
### 3.3 Constraints
The lab's Mac, 64 GB of memory (ruling 8), shared with the live layer. testlab/.venv with numpy 2.4.6 and pyarrow 25.0.0 (B3). The unpacked
root must stay until union has ended, because links point into it.
### 3.4 Owner laws that apply
Real data always (testlab/keeper/RULES.md). Rules R1 R2 R3 R6 R7 R9 R10 R12 R13 R14 R15 R15b R16. Exceptions to parquet only: the text files
that edition 1.0, the recorder or the nightly's programs read and write as text (ASK.md, Rules that apply).

## 4. Context
```
 recorder root or unpacked root --+
                                  +--> late --> (out-root)/late_(D)/feed --> union --> (union-root) --> day_rebuild_seller --fu
 fill out-root: fill_(D)/feed ----+                                           |
                                              the nightly's programs ---------+
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| recorder | in | sealed hours, late parts, MANIFEST.tsv, SEALED marks | feed_v2_seal.py | feed |
| edition 1.0 | in, and called | fill_(D)/feed, CAUGHT_(D).tsv, FILLED_(D).ok | its ARCHITECTURE.md | the lab |
| feedunion_v2, feedbook_v3, feedbook_v2 | called | late_(D)/feed in, day files out | FEEDDAY_V3.job.sh lines 57 to 82 | LAYERS |
| day_rebuild_seller, remake_aside_v1 | out | union root | names kind_SYMBOL_date.csv.gz, LATE_ and FILL_ files | the lab |

## 5. Data
### 5.1 Inputs
| input | argument | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| sealed hours | --feed | sealed/day=(D)/(stream)/hour=(HH).parquet, and hour 23 of P | parquet, one row group per symbol | 11 Dec: trade 571 MB, depth 4.4 GB, bookTicker 3.4 GB (ASK.md) | all there, in MANIFEST.tsv, SEALED marks there | refuse |
| late parts | --feed | the MANIFEST lines of kind late for these hours and the six streams | parquet | 11 Dec: 3 parts (ruling 1) | listed file there | refuse |
| filled trades | --out-root | fill_(D)/feed/sealed/day=(D)/trade | parquet, not grouped by symbol; E empty (the refill writes none, ruling 12) | as trade | sha16 of FILLED_(D).ok | refuse; run fill |
| trade hour 23 of P, filled | --out-root | fill_(P)/feed/sealed/day=(P)/trade/hour=23.parquet | parquet, not grouped by symbol | one trade hour | FILLED_(P).ok there: sha16 of that hour fits, else refuse | FILLED_(P).ok not there: the recorder's hour from --feed, with a printed line (ruling 3, point 3b) |
| LATE_(P).parquet | --out-root | late_(P) | parquet: stream, symbol, hour, folded, double, normal_lag_ms | small | there or not | not there: no comparison, one printed line |
| CAUGHT_(D).tsv, FILLED_(D).ok | --out-root | fill_(D) | text | small | there, sha16 | refuse; run fill |
| nightly's programs, roster, layer 0 code, python | --settings | KEY=VALUE | text | small | every key there, every path there | refuse |
| the first day allowed | none | real_days in answers.toml, which goes along with a release (ruling 8, point 1; first_day in src/ffb_late.py) | text | one line | there, else refuse | refuse |

The words "from 20261210 to today" in real_days of answers.toml are part of the contract (ruling 8, point 1).
Of P only the hour 23 lines of its MANIFEST.tsv are read: a line of another hour whose file is not there is no refusal and is named nowhere;
a line of hour 23 of the six streams whose file is not there is refused (ruling 6, point 2). feedcommon_v1.day_files and received_parts are
never called on --feed for P.

How the recorder cuts files (feed_v2_seal.py): by T for trade, bookTicker, depth, depth5 and forceOrder, by E for markPrice. A row received
more than 60 s after the hour's end goes to a late part. So a few rows at the end of a file can have their E in the next hour.

The five other streams of P's hour 23 always come from --feed, because fill does not change them.
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| the late day | (out-root)/late_(D)/feed | as the recorder | as stored | union, later the nightly |
| LATE_ROWS, LATE_(D).parquet, LATE_(D).ok | (out-root)/late_(D) | parquet, parquet, text | answers.toml; details below | the seat, union |
| day files and receipts | (union-root) | as the nightly writes them; tsv | answers.toml | day_rebuild_seller |

- LATE_ROWS.id is t for trade and u for bookTicker, depth and depth5. markPrice and forceOrder have no id of their own: arrival_seq.
- LATE_ROWS holds moved rows only, never a filled one. Hour 23 of P stands there as "hour=-1.parquet".
- LATE_(D).parquet.hour is 0 to 23 for D and -1 for hour 23 of P, so the key (stream, symbol, hour) stays unique.
- In one cell: changed counts rows whose arrival is not the stored one. A late row can stay where it is because the row in front of it
  arrived at that time: then it is late, but neither changed nor kept. A row held behind the row in front of it can keep a new arrival more
  than 1 s after its E; that is example 2 of the request at work (ruling 14, points 1 and 2).
- The median lag in the LATE_ receipts of union is the middle of the medians per hour, weighted by rows (ruling 8, point 4). It is a number
  for people; the exact medians per hour are in LATE_(D).parquet, and nobody may quote the receipt's number as the median of the day.
- The MANIFEST.tsv of D, when written anew: ids, code_sha16, settings_sha16, schema and source_parts are copied. They are the recorder's
  words about its own file, not this tool's.
### 5.3 Time
E and T are int64 ms, recv_wall_ns int64 ns, all UTC. The lag is recv_wall_ns minus E x 1,000,000. The new arrival is an estimate made
after the day, from rows of the whole hour; it is not what was known live, and every receipt says so in its first line.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| no normal lag for a cell | normal_lag_ms null, its late rows counted in kept | a typed or guessed lag |
| a cell with filled rows only | lag columns null | 0 |
| a coin with no row in a stream | no row in LATE_(D).parquet | a row of zeros |
| a listed file that is not there | REFUSED with its path | going on without it |
| a filled trade, E empty | counts in the UTC hour of its T (hour 23 stays its file); the file keeps E empty | E set to T, or hour 0 (ruling 12, point 1) |
| an empty E on a row that is not a filled trade | exit 3 in the measure stage, before late_(D).part is made; stream, coin, file hour, rows (stop_without_e in src/ffb_late.py) | an arrival in 1970 (ruling 12, point 2) |
| a row group in which every E is empty | no span of E: it can hold no hour by E | "can hold any hour" (src/ffb_store.py, layout_of) |

## 6. Design
### 6.1 Layers (calls go down only)
| layer | file | holds | main functions | contract |
|---|---|---|---|---|
| L5 | src/feed_fill_before_build_v1_1.py | arguments, exit codes, passing fill and check on | main, parse, a_day, pass_on | refuses before any write |
| L4 | src/ffb_late.py | the late command: plan, pool, proof, rename | run_late, make_plan, first_day, measure, move, look_again, prove, sharing, stop_without_e, cells_table, lay_out, correct, tell; classes Plan, Crew | all or nothing |
| L4 | src/ffb_union.py | the union command: settings, nightly's programs, receipts | run_union, read_settings, make_day_files, book_group, write_receipts, write_receipt, lag_text, coins_filled; class Nightly | all or nothing |
| L3 | src/ffb_arrival.py | lag, normal lag, new arrival, counts; arrays in, arrays out | cells_of, filled_rows, normal_lags, median_ns, middle, worst_and_median_ms, wanted_arrival, recorder_order, settle, order_holds | no file, no clock |
| L2 | src/ffb_store.py | parquet read and write, MANIFEST, marks, links, sha16, low priority | layout_of, light_columns, hour_writer, read_manifest, write_manifest, read_marks, check_mark, check_root, link, sha16, numbers, low_priority; classes Layout, Source, Reader, Refused, Failed | named columns only |
### 6.2 Components
late, in this order:
```
 1 checks and refusals (nothing written)
 2 layout_of: the row groups of every hour, with their spans of E and recv_wall_ns from the footer
 3 measure, one task per stream and file hour: light columns, filled rows marked, counts and lags per cell, normal lag
 4 move, only file hours with a late row or a late part: new arrivals, whole hour read one row group at a time, written anew
 5 look_again: every hour written anew is read back; ids, row count and order are checked
 6 links, MANIFEST.tsv of D and P, marks, LATE_(D).parquet, then late_(D).part becomes late_(D), then LATE_(D).ok
```
Each of the four stages layout_of, measure, move and look_again prints its seconds.

Step 3 takes a file one coin at a time. Filled trades are marked first (recv_wall_ns equals T x 1,000,000); their E is empty, and they count
in the UTC hour of their T (ruling 12, point 1). A coin's on-time rows whose E lies in the next hour belong to the next hour's median,
except around hour 23 (below). The neighbour hour is read where the footer's E of its row groups reaches into the cell, and the median is
taken over all lags of the cell (ruling 8, point 2); there is no window of lags around the middle. An even count takes the mean of the two
middle lags, rounded down to a whole ns. The lags of all coins together are treated the same way, only for a stream and hour in which some
coin has under 20.

Hour 23, of P and of D, is file hour 23 with its late parts and nothing else (ruling 3, point 2). This holds for the median, the count of 20,
the median over all coins and every count in LATE_(D).parquet:
- a row of file hour 23 with E after midnight belongs to hour 23; it never counts in hour 0 of D;
- a row of file hour 22 with E in hour 23 belongs to hour 22: its lag counts there, and when late it takes the lag of hour 22.

So every row is in exactly one cell, and D's run and D+1's run use the same lag for that hour. What is left to differ: D's run also lets
rows of file hour 22 raise the maximum, D+1's run does not have them. This can touch only the first rows of the hour, never the side of
midnight a row falls on, except for a row of hour 22 that was kept with a late arrival. That risk is accepted (ruling 3, point 4): late
prints a line with stream, coin and number when a kept row of file hour 22 of D arrived at or after midnight. Where receipt_fields in
answers.toml says "of D-1 or D", read "of D" (ruling 4, point 1).

The trade hour 23 of P (ruling 3, point 3) is chosen in step 1:
- FILLED_(P).ok is there: the hour of fill_(P)/feed, after its sha16 fitted. P's run read the same file, so the same late part rows are
  double in both runs, and a second copy the recorder wrote is gone in both. An hour that is only linked is linked to this file. Its line in
  the MANIFEST.tsv of P gets the sha16 of FILLED_(P).ok and the true row count.
- It is not there: the recorder's hour. After step 4 late prints that, with the number of trades of that hour whose new arrival is at
  00:00:00 of D or later (ruling 4, point 2). Only these can be in both days. The run goes on.

After step 6, when late_(P)/LATE_(P).parquet is there, its hour 23 is set beside hour -1 of this run, per stream and coin: folded, double
and normal_lag_ms. Each difference is one printed line with the stream, the coin, both values and this run's --late-s; a cell that only one
side has is printed with "none" on the other. It shows a late part sealed after P's run, or another --late-s in P's run (ruling 4, point 2).
None of the printed lines changes the exit code.

Step 4, per coin, in the recorder's order (recv_wall_ns, then arrival_seq; an empty arrival_seq counts as -1, as feedunion_v2 does;
recorder_order, wanted_arrival and settle in src/ffb_arrival.py):
- wanted is E plus the normal lag for a late row, never above its own arrival; else its own arrival;
- the new arrival is the largest wanted so far, filled rows left out;
- when arrival_seq goes back (a recorder restart) and the new arrival equals the one before, 1 ns is added, because every reader sorts by
  arrival_seq at equal arrival and would turn the two round. It never passes the row's own arrival.

Rows of other file hours can stand between these in the recorder's order. Only a row received after this file hour began can raise anything
here, so neighbours are read only in the arrival span of the coin's late rows: the row groups whose recv_wall_ns statistics reach into that
span, light columns only (sharing in src/ffb_late.py). Rows of D never go into the maximum of P's hour 23; P's rows do go into D's.

The MANIFEST.tsv of D is written by late itself when an hour was written anew or when the day has a late part of the six streams; then the
line of a folded part is not in it. A coin whose late part held only doubled rows stays NO_LATE (ruling 8, point 3, widening ruling 1
point 3c). Otherwise it is a link.

Writing: one row group per symbol in symbol order, rows in their stored order, folded rows behind them; schema and compression as stored,
the sealer's own writer settings (zstd level 3, no dictionary, statistics on). feedbook_v2 finds a coin by its row group.

union: checks, then in (union-root).part: coin list and quote from feedunion_v2's own coins_of; feedbook_v3 for four coin groups at once,
with feedbook_v2 for a group it refuses with exit 2, as the nightly does; feedunion_v2 with --derivative and the roster, without --hl.
All read late_(D)/feed, also for --depth5. Then the receipts, then the rename onto the empty --union-root. The hour chunks and the book
work folders this run made inside .part are removed before the rename. feedpack_hl_v1 is named in the B4 text but is not run: ruling 2,
point 3, overrules that line. feedunion_v2 writes T as the time of a trade and never reads E (chunk_table, lines 123 to 126, as the lab
owner read it); only book_ticker takes E, and no filled row goes there.
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| lag | ffb_arrival | ns; ms in the tables | recv_wall_ns, E | worst and median lag |
| late | ffb_arrival | rows | lag over --late-s, not filled | late |
| normal lag | ffb_arrival (normal_lags, median_ns) | ns; ms in the table | on-time, not filled rows of the cell | normal_lag_ms |
| new arrival | ffb_arrival (settle) | ns | 6.2, step 4 | recv_after_ns |
| filled, folded, double, kept, changed | ffb_arrival, ffb_late | rows | ruling 1, points 2 and 3; filled in the hour of T (ruling 12) | same |
| status of a LATE_ receipt | ffb_union | word | changed plus folded over the kind's streams, hour -1 included | FIXED, NO_LATE |
| status of a FILL_ receipt | ffb_union (coins_filled) | word | CAUGHT_(D).tsv, per hour: FILLED when ids_after_fill is above ids_recorder in at least one hour; never from sums per coin | FILLED, NO_GAP, NOT_FILLED |
| median lag of a LATE_ receipt | ffb_union (lag_text) | ms | the medians per hour, weighted by rows | median lag before and after |
### 6.4 Processes, threads and limits
late: 4 worker processes, the tasks shared out by file size, the largest first. Each worker makes one call at its start, the QoS call of
testlab/rulings/metrics_complete_check_9.md (low_priority in src/ffb_store.py); an answer other than 0 ends the run with that value. Never
taskpolicy or nice 20. The workers start with MallocLargeCache=0, so that macOS gives freed arrays back (4.23 GB to 2.83 GB for the largest
worker, proof/memory_of_move.py). Where no process can be started, threads take over and the tool prints so; threads are only for a
sandbox, and a run that prints that line does not count for the time (ruling 8, point 6). The limit stays 300 s. The V1 runs start at
normal priority (ruling 9, point 10). union starts the nightly's programs at nice 10, as the nightly does, and waits for them; when one
fails the others are ended and waited for.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code | logged where |
|---|---|---|---|
| missing or unfit input, forbidden or used root | REFUSED: why; nothing written | 2 | stderr |
| FILLED_(P).ok is there and the sha16 of P's trade hour 23 does not fit | REFUSED: the file and both sha16; nothing written | 2 | stderr |
| FILLED_(P).ok is not there | reads the recorder's hour; one line with the number of trades that could be in both days | 0 | stdout |
| hour 23 of LATE_(P).parquet differs from hour -1 of this run | one line per stream and coin, with both values and --late-s | 0 | stdout |
| a kept row of file hour 22 of D arrived at or after midnight | one line with stream, coin and number | 0 | stdout |
| an empty E on a row that is not a filled trade | names stream, the first coin found, file hour and rows; found in measure, before late_(D).part | 3 | stderr |
| the proof in late fails | names stream, coin and hour; late_(D).part stays to be looked at | 3 | stderr |
| a nightly program fails in union | names it and prints its last lines; (union-root).part stays | 3 | stderr |
| fill, check | edition 1.0's own code | as 1.0 | as 1.0 |
| done | one line with counts, GB and seconds | 0 | stdout |

The caller removes a .part that stayed; the tool refuses while it is there. A root is forbidden when it lies in, or around, --feed, or
when its real path has a folder named feed_union_y26 or lab_days.
### 6.6 Speed and memory design
Light columns first; whole hours only where a row moves or is folded in. Whole hours are read one row group at a time, so a worker holds one
coin-hour, and for the filled trade hours, which are not grouped, one hour. The largest coin-hour seen is one bookTicker coin of hour 15 of
20261210: 5,627,392 rows, 0.86 GB as a table (proof/memory_of_move.py). What a worker still holds after MallocLargeCache=0 is that table
and the arrays of its rows; it was not cut further. Late and its workers together reached 10,909 MB in the stage move (ruling 13, point 4),
below the 16.4 GB of ruling 8 point 7; what the workers hold beyond the coin-hour is not explained (ruling 13, point 4).
### 6.7 Same output every time
Tables sorted by stream, symbol, hour; coins in symbol order; no clock in any file of late; seconds only printed. The order in which workers
end changes nothing.
### 6.8 Extension
A further stream is one row in the stream table of ffb_store (STREAM_ID: name, id column, union kinds).

## 7. Interfaces
### 7.1 The one command
The command of answers.toml, word for word:
```
python3 -B testlab/tools/feed_fill_before_build_v1_1/src/feed_fill_before_build_v1_1.py late D --out-root DIR --feed FEED_ROOT, optional --late-s SECONDS (default 1) | union D --out-root DIR --union-root DIR --settings FILE | fill D and check D with the arguments of edition 1.0, passed on unchanged to the released edition 1.0 named by --fill-tool FILE. D is YYYYMMDD. --out-root is the folder fill wrote into, --feed the recorder root or a root unpacked from the day tars (read only), --union-root a new, empty folder. Two arguments are not in ASK.md, because no machine path may stand in the code (R7, R13): --settings (union) names a KEY=VALUE file with the folder of the nightly programs, the layer 0 home code, the roster file of the month and the python the nightly uses, and a missing key or a path that is not there is REFUSED by name; --fill-tool (fill and check) names the program of the released edition in its version folder (FEED_FILL_BEFORE_BUILD_V1_0), never through current; it is taken out, all other arguments go on unchanged, also the --settings of edition 1.0, and the sha16 of the called program is printed. Both confirmed by ruling 2. Exit 0 done; 2 REFUSED, nothing written; 3 the proof inside late failed, no LATE_(D).ok. fill and check keep the exit codes of 1.0
```
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| late D | the arrival step | --out-root --feed, optional --late-s (above 0, default 1) | (out-root)/late_(D) | 0 / 2 / 3 |
| union D | the day files | --out-root --union-root --settings | (union-root) | 0 / 2 / 3 |
| fill D, check D | edition 1.0 | --fill-tool, the rest passed on unchanged | as 1.0 | as 1.0 |

fill and check print the sha16 of the program they call (pass_on in src/feed_fill_before_build_v1_1.py). --fill-tool names a file in a
version folder; a path through "current" is refused.
### 7.2 Files and APIs other tools read
late_(D)/feed has the recorder's names, columns and types; it has no late part of the six streams when D's MANIFEST.tsv was written anew. The
receipts have a # line first (the estimate; for derivative_ticker also the open interest line of ruling 1 point 4), then the header, then one
line per coin that has a file of that kind in the union root.
### 7.3 TOOL.json
N/A: the keeper's B8 check writes the row in the lab's tools index; no TOOL.json was asked for.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv; the nightly's programs run with the settings' python | the lab | - |
| numpy | 2.4.6 | testlab/.venv | BSD |
| pyarrow | 25.0.0 | testlab/.venv | Apache 2.0 |
### 8.2 Code rules
docs/CODING.md, R13; no machine path, coin or quote name in src; pc.call_function; ParquetFile(p).read(columns=...); ruff and pyright clean
at the last B7 check (.keeper/state.json "runs", B7 at 2026-12-13T13:58:25Z).
### 8.3 Shared code and copies
N/A: no copy. Edition 1.0 and the nightly's programs are run as their own commands.

## 9. Where everything is placed
### 9.1 The home
testlab/tools/feed_fill_before_build_v1_1: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, judge/ (the tester's V1 judge,
recount_real.py), src/ (the five files of 6.1), proof/ (builder3's proof programs: time_one_hour.py, time_four_processes.py,
filled_hours.py, late_on_real_fill.py, memory_of_move.py, wait_real_run.py, and their parquet outputs), tests/ (the tester's), receipts/ (the
keeper's).
### 9.2 Outside the home
| what | where |
|---|---|
| the late day | --out-root |
| the day files | --union-root |

## 10. Settings
For union, KEY=VALUE, "#" lines skipped, read as text and never executed. Unknown keys are refused (read_settings in src/ffb_union.py).
| key | meaning | example | required |
|---|---|---|---|
| NIGHTLY_TOOLS | the folder with feedunion_v1/, feedbook_v1/, feedpack_v1/, feedcommon_v1/ | /planted/tools | yes |
| HOME_CODE | the layer 0 home code | /planted/code | yes |
| ROSTER | the roster file of the month | /planted/ROSTER.csv | yes |
| PYTHON | the python of the nightly | /planted/python3 | yes |

The first day late allows is no setting: it is read from real_days in answers.toml (ruling 8, point 1).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: the caller starts it. Order, in one out-root: fill and late for P, then late for D (ruling 3). late for a day waits until the late parts
of its hour 23 are sealed. When LATE_(P).ok is not there, late prints it and goes on. fill_(P) stays until union of D has ended, because a
link of late_(D) can point into it. late on a real day runs outside the sandbox, alone among the heavy jobs (ruling 8).
### 11.2 Live services
N/A.

## 12. Tests
### 12.1 Unit tests per layer
| layer | planted data | checks |
|---|---|---|
| ffb_arrival | hand-made arrays; random days against a plain loop (hypothesis) | F1, F2, F4, F5 |
| ffb_store, ffb_late | small roots with the real schema | F3, F6, F7, F8, F9, F10, F14, F15, F16, F17, F18, F19, F20 |
| ffb_union | stand-in programs, then the real ones on a small day | F11, F12 |
| entry | a stand-in edition 1.0 | F13 |

Results, proven at T3, receipt receipts/receipts.parquet (.keeper/state.json "runs", T3 at 2026-12-13T14:45:13Z): level 2 known answers
and planted inputs 71 of 71; level 3 random inputs 2 of 2; level 4 equal to the separate recount 1 of 1; speed 1 of 1; lines of src/ 782 of
782 run; level 5, 60 planted faults, 1 survived and named with its reason. test_real_*: 5 passed (B7 at 13:58:25Z and T3 at 14:45:13Z).
### 12.2 Proof of meaning
10 Dec against data seller' files of that day, minute by minute (ASK.md, Accepted when 3), by the tester's judge (judge/recount_real.py) with the
rules of rulings 9, 11, 12, 13 and 14. Proven at V1, receipt .keeper/state.json "runs", V1 at 2026-12-13T22:36:20Z: real_first (20261210)
score 1.0000, real_second (20261211) score 1.0000, line 1.0. The first judged run of real_first scored 0.9896 (405 of 10,045 coin-minutes
not explained, 21:16:24Z); ruling 14 found the judge's rule at fault, not the tool, and the run was made again with the judge changed.
In that first run every check of the tool's own work passed: 388,792,056 arrivals equal to the judge's recount, filled 874,570, ids once
85 of 85 (ruling 14).

Before V1, on the real fill of 20261210 (builder3, proof/): filled trades per coin and hour against CAUGHT_20261210.tsv, 2,040 cells, 0
differ, sum 874,570 (proof/filled_hours.py, proof/filled_hours.parquet); the whole late run 388,792,056 rows, late 39,729,934, changed
39,729,934, folded 111,725 (proof/late_on_real_fill.py).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| real data | the stores are read as they are | test_real_* on the real_sample files (hour 17 of 20261211 under the unpacked root, ruling 7), with the day edge |
| teeth | the proof inside late catches a lost, doubled or turned row | F10 |
| paths | nothing written outside the two roots | F14 |
### 12.4 Change and refactor gate
fill and check: the output of edition 1.0, byte for byte, because it is the same program.
### 12.5 Performance
proof/time_one_hour.py first at B7, as ruling 2 lists it; then one whole day: 232.4 s and later 168 s with a stand-in pool (proof/), 158.6 s
with the tool's own pool in V1 (ruling 14). The time of union's own work is printed, not added up here.

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| register | testlab/k check at B8 | the lab | the keeper's tick |
| first use | late, union for 11 Dec, then day_rebuild_seller --fu on that root under a test root | the seat's roots | exit 0 and its receipt names that root for every file of 11 Dec (ruling 9, point 9) |

Pointing the nightly job at late_(D)/feed is the seat's step. No day of 11, 12 or 13 Dec built from this tool is swapped into the live days
before the first use has passed (ruling 9, point 9).

## 14. Operations
### 14.1 Watching it
The last line of each command; the seconds of the four stages; LATE_(D).parquet per coin and hour.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| the recorder's purge took a linked file | REFUSED with the path | nothing written | unpack the day and run fill and late again |
| an ended run left a .part | REFUSED | nothing written | look at it, put it away, run again |
| disk full | the write fails | .part stays, no .ok | free space, as above |
| a recorder row with an empty E | exit 3, named | no .part, no .ok | send the row to the feed seat |
### 14.3 Runbook
fill and late for P in the same out-root first; then fill D, check D, late D, union D, then day_rebuild_seller with --fu. Every re-run takes a
new out-root or one without late_(D).

## 15. Safety
--feed, the fill's output and every nightly program are only read. Written is only late_(D) under --out-root and --union-root. Removed are
only the run's own work folders inside its .part. Days before the first day of real_days in answers.toml (20261210) are refused; of P only
hour 23 is read.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md, SCOPE.md | the request and rulings, the limits |
| ARCHITECTURE.md | this design |
| answers.toml, decisions.toml | the contract, the meanings |

## 17. Decisions
The meanings and their sources are in decisions.toml. The technical choices:
| id | decision | options considered | why this one | consequence | source |
|---|---|---|---|---|---|
| D1 | two passes, light columns first | read every hour whole | most hours may have no late row | a moved hour is read twice | ruling 2, B6 |
| D2 | medians from reading the neighbour hour where its E reaches into the cell, over all lags | a window of 201 lags around the middle (the B6 plan) | same numbers, less code | the neighbour's light columns are read in the measure stage | ruling 8, point 2 |
| D3 | 1 ns at a restart tie | leave the tie | the order must stay for readers that sort by arrival_seq | not visible in the day files, which hold microseconds | ASK.md, step 4 |
| D4 | hour -1 for P's hour 23 | a day column | the contract's key stays unique without a new column | readers must know it | ruling 1, 3d |
| D5 | union built in .part | write straight into the root | a half made root could be taken for a whole one | one rename | ASK.md, step 6 |
| D6 | first day read from real_days in answers.toml | an argument; a settings file | the date stands once and goes with a release | the tool refuses when it is missing | ruling 8, point 1 |
| D7 | MallocLargeCache=0 for the workers | none; handing back Arrow's own pool (tried, gave nothing) | 1.4 GB less for the largest worker | one setting at worker start | ruling 8, point 7 |

## 18. Words used
| word | means |
|---|---|
| late row | a recorder row that arrived more than --late-s after E |
| filled row | a trade edition 1.0 added: recv_wall_ns equals T x 1,000,000, E empty; it counts in the hour of its T |
| late part | the recorder's own file of rows received after an hour was sealed |
| folded | taken from a late part into its hour |
| cell | one stream, coin and hour |
| normal lag | the median lag of a cell's on-time rows |
| kept | a late row with no normal lag to take |
| held | a row whose new arrival is above its own wanted time, because a row in front of it set it (ruling 14, point 2) |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| late may take more than 5 minutes | risk | measured: 158.6 s in V1 (ruling 14) | closed |
| a trade of P's last moment in both days, through a late part or a second copy the recorder wrote: open only for a D whose P has no fill in the out-root; late prints how many trades it can be (203 for 20261211 without the fill of 20261210, ruling 8) | risk | ruled (ruling 3, point 3) | the seat runs P first |
| the midnight between 10 and 11 Dec: the live 10 Dec has data seller' arrival, 11 Dec ours, so a trade within a few ms of it can be in both days or in neither | risk | named in ruling 3, not looked at | the lab owner |
| a row of hour 22 that was kept (no normal lag) and arrived at or after midnight can raise rows of hour 23 in D's run only | risk | accepted, with a printed line (ruling 3, point 4) | the lab owner |
| a folded trade can change last_price in derivative_ticker, whose receipt looks at markPrice only | risk | covered in the rebuild by ruling 1, point 1 (it goes by each pack's source file) | the lab owner |
| a late part of P's hour 23 that was sealed after late ran for P is in D's run only | risk | late for D prints the stream and coin (ruling 3, point 3d) | the seat |
| whether anything reads the Hyperliquid rows of UNION_(D)_(D).tsv | question | first union of 11 Dec (ruling 2) | the lab owner |
| rows held behind the row in front of them keep an arrival more than 1 s after E (the recorder's order is kept on purpose) | limit | the count of held minutes per coin is in tester3's V1 hand-back; a next edition may keep the order per connection | the seat (ruling 14, point 5) |
| what the workers hold beyond the coin-hour (10,909 MB together) | open | the next time B7 opens | builder3 (ruling 13, point 4) |
| how feedbook_v3 and feedbook_v2 treat an empty E | open | not read; no filled row goes to book_ticker | not assigned |
| 20261211 with its real fill as a whole late run by builder3 | not measured by builder3 | judged in V1, real_second | closed by V1 |

## 20. Release checklist
- [x] Every section filled or N/A with its reason; every fact with its source
- [x] Every requirement has a test that passed (T3, receipt receipts/receipts.parquet)
- [x] late on one day under 5 minutes, measured (158.6 s, V1, ruling 14)
- [x] 10 Dec compared with data seller' files (V1 real_first 1.0000, .keeper/state.json)
- [ ] day_rebuild_seller built 11 Dec from the union root (first use, ruling 9 point 9)
- [ ] Registered at B8
