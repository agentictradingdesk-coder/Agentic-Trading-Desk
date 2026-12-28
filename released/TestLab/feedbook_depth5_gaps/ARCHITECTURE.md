# ARCHITECTURE: feedbook_depth5_gaps V1.0 (builder2, 12 Dec 2026, made equal to the code at B8 on 13 Dec 2026; status: registered at B8, not released)

Sources used throughout: ASK.md of this tool (request and design by the lab owner, 12 Dec 2026), SCOPE.md, answers.toml (B5),
decisions.toml, testlab/rulings/feedbook_depth5_gaps_1.md to _12.md (_3: the required --quote argument, gzip off the imports; _5 to _9: how the
real tests are run; _10 to _12: how V1 measures the speed), src/feedbook_v3.py as built, and the code it extends,
${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/tools/feedbook_v1/feedbook_v2.py (line numbers below are of
that file as read on 12 Dec 2026).

## 1. Identity
| field | value |
|---|---|
| tool | feedbook_depth5_gaps (the program: feedbook_v3.py, the next edition of feedbook_v2.py, ASK.md "Closest existing tool") |
| version | V1.0 (first edition of feedbook_v3) |
| area | Daily_Build (the feed day's book step, FEEDDAY_V3 line 62, ASK.md Job) |
| owner seat | builder2 (test lab build); requester Baker |
| reviewers | the keeper's independent B6 review, then the tester (T steps) and the fresh reader X1 |
| status | built and tested (B7, T3, V1, X1 passed), registered at B8; not released: the nightly still runs feedbook_v2 until the lab owner's release |
| asked by | Baker's request ops/baker/requests/feedbook_depth5_gaps/REQUEST.md, written up by the lab owner in ASK.md, 12 Dec 2026 |
| related | upstream: the feed sealed root (depth, depthSnapshot) and the recorder depth5 stream; calls feedbook_v2.py and feedcommon_v1.py; read by the BASE book parts, BOOKX and Baker's hole list (ASK.md Who uses it) |

## 2. Purpose and scope
### 2.1 The question it answers
On a day when Binance cut our depth line, the book of a coin has gap stretches with no rows (feedbook_<D>_gaps.tsv). For each coin with
depth5 rows on day D, the tool fills every gap stretch from the recorder's depth5 stream, and keeps every byte outside the gaps equal to
feedbook_v2 (ASK.md Job).
### 2.2 What it does NOT do
| not done | done instead by |
|---|---|
| change the recorder, or the gaps of coins without depth5 (they stay, filled_by NONE) | the recorder (Live/feed) |
| rebuild an old day | day_rebuild_seller |
| change anything outside a gap stretch | nothing: feedbook_v2's bytes are kept |
| edit feedbook_v2.py in place | a new file feedbook_v3.py (ASK.md Closest existing tool) |
| add rows to the gaps file | nothing: it gains columns, never rows (ruling 2 point 2) |
| levels 6-25 inside a gap | nothing: depth5 has 5 levels, they stay empty (Meanings decided 1) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| the nightly feed day (FEEDDAY_V3 line 62) | runs the one command for day D with --depth5 | exit code, stdout lines COIN and FEEDBOOK |
| BASE book parts, BOOKX | read the book_snapshot_25 and quotes day files (packs built from the csv) | rows, now also inside gaps |
| Baker | reads feedbook_<D>_gaps.tsv | filled_by and rows_filled, to decide "day built whole" |
### 2.4 Done means
ASK.md Accepted when: examples 1-3 pass on real days 20261210 and 20261211 in a test root; outside the gaps the output is byte-equal to
feedbook_v2 on both days; one night's feed day time grows by at most 10 %. Example 1 is read as ruling 1 says (all 31 BTCUSDT breaks of
hour 13, shape only); example 2 as ruling 2 point 2 says. What was measured, and what was not, is in 12.6.

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | with --depth5 absent, write book_snapshot_25, quotes, coins and packs byte-equal to feedbook_v2; gaps rows as feedbook_v2 plus filled_by NONE, rows_filled 0 | tester's byte-equal test on the no-depth5 run |
| F2 | outside every gap stretch, keep every book and quotes byte equal to feedbook_v2 on the same day | real-day byte-equal test (Accepted when 2) |
| F3 | inside a gap stretch of a coin with depth5 rows, write one book_snapshot_25 row per depth5 message whose row text differs from the last book row written, levels 1-5 from depth5, levels 6-25 empty | example 1 test (ruling 1 point 3) |
| F4 | inside a gap, write one quotes row per depth5 message whose best bid or best ask, price or amount, differs from the last quotes row written | quotes-in-gap test |
| F5 | give rows from depth5 timestamp = E x 1000 and local_timestamp = recv_wall_ns // 1000 | time test |
| F6 | append filled_by (depth5 or NONE) and rows_filled to each gaps row, keep every stored row and column | gaps file test (rulings 1 and 2) |
| F7 | refuse, exit 2, nothing written, when --depth5 has no day=D folder or a depth5 hour file of D has columns or types other than the 14 known | example 3 test |
| F8 | fill both kind start and kind break rows | kinds test |
| F9 | read only coins, days and roots from the arguments and the files; no coin or day in src | generic test on a second coin and day |
| F10 | take the quote suffix from the required --quote argument (no default): --coins BTC with --quote USDT means BTCUSDT, and only symbols ending in the quote are kept; a command without --quote exits 2 (argparse) and writes nothing | must-refuse test without --quote (ruling 3) |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | at most 10 % more than feedbook_v2's time for day 20261210 (ASK.md Speed budget) | the tester's timed run, both editions on the same test root |
| N2 | memory peak | only one coin's depth5 data at a time: its light columns of the touched hours plus the last row group read | 6.6; by design, the peak was not measured |
| N3 | disk written per run | feedbook_v2's output plus the gap rows only (csv.gz) | sizes in the manifest |
| N4 | cores | one process (one heavy job at a time, ASK.md Rules that apply), plus one helper thread that takes the sha16 of the depth5 files | 6.4 |
| N5 | same output every time | byte-identical on a re-run (gzip mtime=0 as feedbook_v2's GzSink, sorted rows) | re-run test |
| N6 | availability | N/A: a batch step, no service | - |
| N7 | real data | test_real_* run on the real_sample stores (keeper REAL GATE) | keeper at B7 and T3 |
### 3.3 Constraints
The Mac mini, the lab's Python env (${HOME_DIR}/volat_env, pyarrow 25.0.0 per B3 `k libs`), one heavy job at a time. The depth5 root
and the feed root are read-only. The feedbook_v2 output folder rule stays: every file opened 'x', never over an existing file.
### 3.4 Owner laws that apply
- Raw data is never changed (role file, Never); the tool reads the recorder's days 20261209 on, as ASK.md "days allowed" says.
- Parquet in, parquet out for tool outputs: the outputs here are the feed day's own csv.gz day files and packs that feedbook_v2 already
  writes (ASK.md Output); no text document is made as output.
- Rules R1 R2 R4 R5 R6 R7 R9 R10 R13 R14 R15 (ASK.md Rules that apply; card rules).

## 4. Context
```
 feed sealed root (depth, depthSnapshot)  --> [ feedbook_v2 engine, unchanged ] --+
                                                                                  +--> [ feedbook_v3 ] --> csv.gz + packs + gaps.tsv + coins.tsv + manifest
 recorder sealed root day=D/depth5 ---------> [ depth5 gap filler (new)      ] --+                      --> BASE book parts, BOOKX, Baker
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| feed sealed root | in | depth and depthSnapshot hour parquet files | feedcommon_v1.hour_files, read by feedbook_v2 | recorder |
| recorder depth5 root | in | day=D/depth5/hour=HH.parquet | the 14 columns of 5.1, types of receipts/real_sample_schema.parquet | recorder |
| feedbook_v2.py | in (code) | run_coin (which uses its own CoinBook, GzSink and readers), CoinBook (wrapped by attach), read_snaps, rg_map, dec, load_module, prev_day, sha16_file, Refused, STAT_COLS, its constants, and its FC = feedcommon_v1 | its file, loaded by path, its sha16 in the manifest | LAYERS |
| L0 home reader modules | in (code) | prod_reader_book_snapshot_25_v1, prod_reader_quotes_v2 (HEADER, path_of, build_pack, d0_us) | as feedbook_v2 | LAYERS |
| out folder | out | the files of 5.2 | feedbook_v2's names | feed day |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| feed depth and depthSnapshot hours | --feed | sealed/day=D/{depth,depthSnapshot}/hour=HH.parquet (and D-1 hour 23 to warm) | parquet, feed_v2 | as today | feedbook_v2's rule: every hour of D sealed, else REFUSED | the recorder, not this tool |
| depth5 hours | --depth5 | <root>/day=D/depth5/hour=HH.parquet | parquet; columns symbol (string, BTCUSDT form), U, u (int64 update ids), T, E (int64 ms), b_px_m, b_px_e, b_q_m, b_q_e, a_px_m, a_px_e, a_q_m, a_q_e (lists, up to 5 levels, best first, value = m x 10^e; the _m lists hold int64, the _e lists int8), recv_wall_ns (int64 ns) | one hour of 5 coins at 100 ms | depth5_check: the day=D folder exists; each hour=HH.parquet holds the 14 columns of D5_COLS with the types of d5_type_ok (those of receipts/real_sample_schema.parquet); other file names in the folder are skipped | the recorder |
| L0 reader code | --home-code | a folder with prod_reader_book_snapshot_25_v1.py and prod_reader_quotes_v2.py (see below) | python | - | loaded as feedbook_v2 does; not checked by us, a missing file stops the run with a Python error, exit 1, before any write | - |
| feedbook_v2.py | FEEDBOOK_V2 (module constant, see 10) | found by find_v2: the file beside feedbook_v3.py when present, else TradingPlatform_repo/volat-agent/forensics/team/LAYERS/tools/feedbook_v1/feedbook_v2.py under a folder above feedbook_v3.py, then above the working folder | python | - | exists, else REFUSED exit 2 before any write | - |

What a sealed feed day must hold (feedcommon_v1.py, the one definition; asked by the X1 fresh reader). Under <feed>/sealed/day=D/:
- SEALED_<D><HH>.ok, one empty mark for each of the 24 hours;
- MANIFEST.tsv, tab-separated with a header line: stream, hour (YYYYMMDDHH), kind (main or late), file (the path from sealed/, for example
  day=D/depth/hour=00.parquet), sha16, rows, and any further columns;
- depth/hour=HH.parquet and depthSnapshot/hour=HH.parquet for all 24 hours, each listed in MANIFEST.tsv as kind main.
A missing mark or unlisted hour is REFUSED, exit 2. The same two files of D-1 hour 23 are used to warm the book when they are sealed, and
skipped when not (or with --no-warm). --feed is the folder above sealed/; --depth5 is the sealed/ folder itself.

What --home-code must hold: the L0 home's two reader modules. feedbook_v3 uses d0_us and _read_meta of the book reader and _meta_of of
the quotes reader; feedbook_v2's run_coin uses their HEADER, path_of and build_pack. Pass the folder FEEDDAY_V3 line 62 passes today; its
path was not looked up here.
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| book_snapshot_25 day file per coin | <out>/csv, named by the reader's path_of | csv.gz (data seller), as feedbook_v2 | exchange, symbol, timestamp, local_timestamp, asks and bids interleaved per level 0-24 | build_pack, BASE, BOOKX |
| quotes day file per coin | <out>/csv | csv.gz, as feedbook_v2 | exchange, symbol, timestamp, local_timestamp, ask_amount, ask_price, bid_price, bid_amount | build_pack, readers |
| packs | <out>/packs (none with --no-pack) | npz by the readers' build_pack | as feedbook_v2 | readers |
| feedbook_<D>_gaps.tsv | <out> | tsv | symbol, kind, from_us, to_us, from_utc, to_utc, seconds, msgs_dropped, hours, filled_by, rows_filled | Baker |
| feedbook_<D>_coins.tsv | <out> | tsv, unchanged | as feedbook_v2 | feed day |
| feedbook_<D>_manifest.json | <out> | json | feedbook_v2's fields (tool and tool_sha16 now name feedbook_v3.py), plus module, module_sha16, feedbook_v2 (its path), feedbook_v2_sha16, depth5_root (null without --depth5), depth5_files (path, sha16, the rows of the built coins found in it; only files a gap made us open), gaps_depth5, gaps_none, rows_filled_book, rows_filled_quotes (answers.toml receipt_fields), depth5_rows_unequal (D14) | feed day, audits |
### 5.3 Time
All clocks UTC. A row's timestamp is the exchange time E (ms) x 1000 in microseconds; local_timestamp is recv_wall_ns // 1000 (Meanings
decided 3). A gap stretch is [from_us, to_us) on the book timestamp; a depth5 message is inside it when from_us <= E x 1000 < to_us
(decisions.toml; feedbook_v2 closes a gap at the E of the message that restarts the book and writes its own row there, lines 205 and
251-262). Day edges as feedbook_v2: a message is a row of day D when its receive time lies in [d0, d0 + 86400 s) (line 242,
M:arrival_day); a gap open at the end of the day closes at d0 + 86400 s (line 275). No lookahead question arises: the tool only copies
messages received inside the stretch; nothing is predicted.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| levels 6-25 of a depth5 row | empty price and amount pair ',' as feedbook_v2 writes a missing level | a copy of an older level |
| a gap with no depth5 message inside | filled_by NONE, rows_filled 0 | a guessed row |
| a coin with no depth5 rows on D, or --depth5 absent | its gaps rows filled_by NONE, rows_filled 0 | a dropped gaps row |
| a day=D folder with no depth5 folder | every gap NONE, not refused | a refusal |
| a depth5 message whose price and amount lists differ in length | not used (counted in the manifest as depth5_rows_unequal) | a level made up |
| --depth5 with no day=D folder, or a depth5 hour file of D with other columns or types | REFUSED: <reason> on stderr, exit 2, nothing written | a partial out folder |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 arguments | argparse: feedbook_v2's arguments plus --depth5 and the required --quote | argv | named paths and the quote suffix | the only place a run's paths and quote come from |
| L2 readers | feedbook_v2's own readers (read_snaps, rg_map, and those inside run_coin); plan_hours (the sealed hours); depth5_check (schemas only); Depth5Coin.hour and Depth5Coin.rows (one coin, one hour, ParquetFile.read_row_groups with columns) | paths | values as stored | read only |
| L3 compute | feedbook_v2's CoinBook engine, its file unchanged, its gap close wrapped by attach; Filler.fill, Filler.in_gap, side_texts, row_text, quote_text, engine_quote_text: the depth5 rows of one gap turned into row texts | engine state, depth5 rows | book and quote row texts with their times | one definition each (6.3) |
| L4 writers | feedbook_v2's GzSink and the readers' build_pack (both through run_coin); build_coins (coins file), write_gaps with utc (gaps file), main (manifest) | rows | files opened 'x' | never over a file |
| L5 entry | main(argv), with find_v2 and load_v2 | user arguments | exit 0 / 2 | refuses before any output (feedbook_v2 found, depth5_check, hours sealed) |
### 6.2 Components
```
feedbook_v3.main
  |-- find_v2(), load_v2(path)                   -> V2 module (its FC = feedcommon_v1) | REFUSED exit 2
  |-- depth5_check(root, D)                      -> {hour: path} of the depth5 hour files | REFUSED exit 2
  |-- plan_hours(V2, feed, D, warm)              -> the hours to read, as V2.main | REFUSED exit 2
  |-- V2.load_module (the two L0 readers), V2.read_snaps, V2.rg_map
  |-- a helper thread: V2.sha16_file of every depth5 hour file
  |-- build_coins: attach(V2, ctx) once, then for each coin
  |      |-- Filler(V2, Depth5Coin or None, d0, counts) put in ctx
  |      |-- V2.run_coin: its CoinBook, GzSink and the readers' build_pack; when the engine closes a gap (_gap_close),
  |      |      Filler.fill writes the gap's depth5 rows into the same GzSink
  |      |-- the coin's line of the coins file
  |      `-- write_gaps (V2's columns + filled_by, rows_filled)
  `-- the manifest, at the end
```
attach replaces CoinBook only in the copy of feedbook_v2 loaded for this run; its file is never changed.
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| the levels of one side as text | feedbook_v3.side_texts | (price, amount) texts | one side's four lists of a depth5 message, each value as V2.dec(m, e) | None when the lists differ in length (D14) |
| depth5 row text | feedbook_v3.row_text | data seller csv text | side_texts of asks and bids | levels 1-5, levels 6-25 ',' |
| the engine's last quote as text | feedbook_v3.engine_quote_text | csv text | feedbook_v2's last_q, sp, sq | what the first quote of a gap is compared with |
| depth5 quote text | feedbook_v3.quote_text | csv text | level 1 of each side, in V2's order ask_amount, ask_price, bid_price, bid_amount (line 268) | best bid / ask |
| inside a gap | feedbook_v3.Filler.in_gap | microseconds | E x 1000, from_us, to_us, recv_wall_ns, d0 | from_us <= E x 1000 < to_us and receive time in the day |
| rows_filled | feedbook_v3.Filler.fill (the gap's 'filled') | rows | book rows written from depth5 inside that stretch | gaps column |
| filled_by | feedbook_v3.write_gaps | word | rows_filled > 0 -> depth5, else NONE | gaps column |
A value's text is V2.dec(m, e): the shortest decimal with no trailing zeros, the same text V2 writes for the same value at the coin's
scale (V2.dec(v x 10^(e-k), k) equals V2.dec(m, e) for every k <= e). So no rescaling is needed and no depth5 value can refuse a coin.
### 6.4 Processes, threads and limits
One process. The build runs on one thread, as feedbook_v2; one helper thread takes the depth5 files' sha16 beside it. Started by the feed day (FEEDDAY_V3), stopped when main returns. A hang is the runner's kill
limit, as for feedbook_v2.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| --depth5 given and no <root>/day=D folder | refuses before any write | 2, REFUSED: depth5 root has no day=D folder | stderr |
| a depth5 hour file of D lacks one of the 14 columns or has another type | refuses before any write | 2, REFUSED: depth5 <file>: columns differ | stderr |
| feedbook_v2.py not found | refuses before any write | 2, REFUSED | stderr |
| a feed hour of D not sealed (feedbook_v2's own refusal) | refuses before any write, same text as feedbook_v2 | 2 (feedbook_v2 exits 1 there; exit codes decision: 0 done, 2 refused) | stderr |
| a coin feedbook_v2 refuses (scale, pack there) | as feedbook_v2: coin named REFUSED in coins.tsv, run goes on | 0 | coins.tsv, stdout |
| a command without --quote, or another argparse error | argparse stops it before any write | 2, usage text | stderr |
| MANIFEST.tsv lists a feed file that is not there | feedcommon_v1 stops the run while the hours are planned, before any write | 1, REFUSED: the MANIFEST lists ... (not 2: feedcommon_v1's own exit, passed on) | stderr |
| an L0 reader file missing from --home-code | Python error before any write | 1 | stderr |
| --out already holds this day's files | Python error FileExistsError at the first file that is there; nothing is written over | 1 | stderr |
| done | | 0 | stdout FEEDBOOK line, manifest |
The manifest is written at the end (it holds the gap counts), opened 'x'.
### 6.6 Speed and memory design
Depth5 is read only for coins that have a gap, and only the hours a gap touches plus the hour before and the hour after (inside D), so a
message near an hour's edge is not missed whatever hour key the recorder files it by; extra hours read change no output (in_gap decides).
Two reads keep it light. Depth5Coin.hour reads the light columns (symbol, u, E, recv_wall_ns) once per touched hour, from the coin's own
row groups when the file has one symbol per group (V2.rg_map), else from all of them with a symbol filter. Depth5Coin.rows then reads the
price and amount lists only from the row groups that hold a message inside the gap, keeping the last row group read. All of it is dropped
when the coin is done. The depth5 files' sha16 is taken on the helper thread. The measured times are in 12.6.
### 6.7 Same output every time
Depth5 rows of a gap are written in time order: sorted by recv_wall_ns, then u (Binance's final update id, unique and rising per
symbol), as V2 sorts by receive time first (line 315). gzip mtime=0 and compresslevel=1 come from V2.GzSink. No wall clock goes into the
csv or gaps files; the manifest holds timings only as V2's coins.tsv does.
### 6.8 Extension
A second fill source would be another Filler beside the depth5 one, called from the gap close that attach wraps; feedbook_v2 is never edited.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (run) | the book of day D with gaps filled from depth5 | python3 -B testlab/tools/feedbook_depth5_gaps/src/feedbook_v3.py <D> --feed <feed_v2 root> --out <new folder> --home-code <L0 home code dir> --quote <quote suffix> [--coins BTC,ETH] [--no-warm] [--side] [--no-pack] [--depth5 <recorder sealed root>]. feedbook_v2 own arguments as today, its docstring line 29 and FD5 --no-pack (ASK.md Input: "feedbook_v2s own arguments, as today, unchanged"), plus --depth5, the recorder sealed root, for example ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed, plus --quote, required with no default, the quote suffix of the symbols, for example --quote USDT (ruling: testlab/rulings/feedbook_depth5_gaps_3.md point 1): --coins BTC with --quote USDT means the symbol BTCUSDT, and only symbols that end in the quote are kept; with --quote USDT every byte equals feedbook_v2, whose own arguments stay unchanged. A command without --quote is refused by argparse, exit 2, nothing written. The nightly FEEDDAY_V3 line 62 must pass --quote USDT when it switches to feedbook_v3. --depth5 absent = feedbook_v2 behaviour, every output byte-equal to feedbook_v2 (ASK.md Input). Exit 0 done, exit 2 refused with nothing written (ASK.md Meanings decided 4, Example 3). | the files of 5.2 | 0 / 2 |
check, units, read and submit: N/A: the test lab runs its tests with testlab/k test and the feed day runs the one command; no other subcommand is asked.
"--depth5 absent = feedbook_v2 behaviour" means the book, quotes, coins and pack bytes equal feedbook_v2; the gaps file still carries the
two new columns (NONE, 0) and the manifest its new fields (decisions.toml, filled_by decision; ruling 2 point 1).
The usage lines in the docstring of src/feedbook_v3.py leave out --quote. The command above is the right one: --quote is required.
### 7.2 Files and APIs other tools read
The gaps tsv gains two columns at its end; a reader that reads columns by name sees no change. The csv.gz files keep the data seller header of
the L0 readers (RB.HEADER, RQ.HEADER).
### 7.3 TOOL.json
N/A in the test lab: testlab/k check writes the tool's row in the lab's tools index at B8.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab env ${HOME_DIR}/volat_env | testlab keeper | PSF |
| pyarrow | 25.0.0 (`k libs arrow`, B3) | lab env | Apache 2.0 |
| numpy | the lab env's (feedbook_v2 imports it) | lab env | BSD |
| csv, argparse, collections, concurrent.futures, datetime, hashlib, importlib.util, json, os, re, sys, time, typing | standard library (gzip is not imported: every csv.gz goes through feedbook_v2's own GzSink, ruling 3 point 2) | - | PSF |
### 8.2 Code rules
docs/CODING.md and the check hook; pyright clean (pc.call_function for pyarrow.compute, CA013); every parquet read of our own is
ParquetFile.read_row_groups with columns (CA023); attach puts its engine into the loaded copy of feedbook_v2 via vars(V2)['CoinBook']
(CA003); run with -B; docstrings say inputs, outputs, refusals.
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| none: feedbook_v2.py is loaded from its own file, not copied | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/tools/feedbook_v1/feedbook_v2.py | code | written in the manifest each run | no |
| none: feedcommon_v1.py, loaded by feedbook_v2 itself (its lines 35-36) | .../LAYERS/tools/feedcommon_v1/feedcommon_v1.py | code | - | no |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/feedbook_depth5_gaps/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/feedbook_v3.py          the one program (B7)
  tests/                      the tester's tests: test_feedbook_depth5_gaps.py, test_extra_t3_lines.py, test_extra_t3_survivors.py, test_zz_probe.py, conftest.py
  judge/recount_real.py       the V1 judge on real days (tester2)
  receipts/                   real_sample_schema.parquet, real_sample_rows.parquet, receipts.parquet (keeper)
```
At release the file goes beside feedbook_v2.py in LAYERS/tools/feedbook_v1/ (ASK.md Closest existing tool), where it finds feedbook_v2.py
as its sibling.
### 9.2 Outside the home
| what | where |
|---|---|
| run output | --out, a new folder per run (every file opened 'x') |
| caches | none on disk; depth5 rows in memory per coin |
| live outputs | N/A: batch step |
| runner jobs | the feed day's own job (FEEDDAY_V3) |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --feed, --out, --home-code, --coins, --no-warm, --side, --no-pack | as feedbook_v2 | as FEEDDAY_V3 line 62 | as feedbook_v2 |
| --depth5 | the recorder sealed root | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed | no (absent = no fill) |
| --quote | the quote suffix of the symbols: wanted symbols are c + quote, kept symbols end with quote; no quote word in src (R7, ruling 3) | USDT | yes, no default |
| FEEDBOOK_V2 | module constant: the path of feedbook_v2.py from the folder that holds TradingPlatform_repo, searched upwards by find_v2; the sibling feedbook_v2.py wins when present | TradingPlatform_repo/volat-agent/forensics/team/LAYERS/tools/feedbook_v1/feedbook_v2.py | yes, one of the two |
No settings file: the command of answers.toml takes arguments only.

## 11. Running it on the Mac
### 11.1 Runner job
N/A for this tool's own job: it runs inside the feed day's job (FEEDDAY_V3 line 62), which declares WRITES and minutes; that line gains
--depth5 and must pass --quote USDT when it switches to feedbook_v3 (ruling 3, What to do).
### 11.2 Live services
N/A: no service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L1-L5 | tests/ (the tester's, T2) | made-up depth and depth5 tables with the real schema of receipts/real_sample_schema.parquet | F1-F10 | testlab/k test |
| real | the test_real_* tests in tests/test_feedbook_depth5_gaps.py | none: the real day 20261210, BTC and ADA, feedbook_v2 and feedbook_v3 each run once (ruling 7) | bytes outside gaps, example 1 shape, example 2 on ADA, day edge, refusal, speed | keeper REAL GATE, 1500 s limit (ruling 7) |
### 12.2 Proof of meaning
The independent answer is feedbook_v2 itself: on the same real day, every byte outside the gap stretches equal; inside, each row's levels
1-5 equal its depth5 message and levels 6-25 are empty (ruling 1 points 3-4; B3 proof row, golden master).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no coin or day in src | keeper level-1 scan |
| direction | calls go down the layers | review of 6.1 against the code |
| nothing unused | every function used | ruff and the tester's line count |
| one definition | each quantity once | 6.3 against the code |
| type check | zero errors | pyright in testlab/k check |
| same output | re-run byte-identical | re-run test |
| mutants | tests catch planted faults | keeper's mutant run (T3) |
### 12.4 Change and refactor gate
With --depth5 absent, feedbook_v3 and feedbook_v2 side by side on the same inputs: book, quotes, coins and packs EQUAL (F1).
### 12.5 Performance
Both editions timed on days 20261210 and 20261211 in a test root; feedbook_v3 at most 1.10 x feedbook_v2 (N1), wall time, in the order
v2, v3, v3, v2, the smaller time of each edition, each run under a mean 1-minute load of 12 (ruling 12). Result in 12.6.
### 12.6 What was measured
| step | result | file |
|---|---|---|
| B7 and T3, real sample | 6 of 6 test_real_* passed, 700 s, day 20261210, BTC and ADA | .keeper/state.json |
| T3, every test | 35 passed, 1 skipped (the real speed test, which skips itself under coverage, ruling 5); 247 of 247 counted lines of src/ run | .keeper/t3_outside.json |
| T3, planted faults | 60 of 60 caught, a fixed random sample of 1358 | .keeper/t3_outside.json |
| V1, 20261210, BTC and ADA | 12 of 12 checks; 99 gaps: 86 filled from depth5, 13 NONE (9 of ADA, which has no depth5, and 4 of BTC); 29,596 book rows and 29,261 quotes rows filled; speed ratio 0.991 | ops/tester2/V1_feedbook_depth5_gaps_first.tsv |
| V1, 20261211, BTC and ADA | 12 of 12 checks; 12 gaps: 10 filled, 2 NONE (ADA); 142 book rows and 142 quotes rows filled; speed ratio 0.953 | ops/tester2/V1_feedbook_depth5_gaps_second.tsv |
| X1, a fresh agent | ran the command on a made-up day, exit 0; its two questions are answered in 5.1 | .keeper/x1_trial_20261213T015251Z.json |

V1 speed failed at 1.559 in the first measurement (20261210; 20261211 gave 0.737), whose load was not controlled, was measured again under
ruling 12, and gave 0.991 on 20261210 and 0.953 on 20261211, both within 1.10. The passing verdict is the judge's try 2 under that ruling;
ruling 12 allows a new try only after a try with no verdict. The first measurement is kept in ops/tester2/V1_feedbook_depth5_gaps_first_run1.tsv and _second_run1.tsv.

Not measured: packs. Every test and the V1 judge ran with --no-pack and a stand-in for the L0 readers, so feedbook_v3 has never made a pack
with the real readers. Also not measured: a whole night with every coin, and the memory peak. All three belong to the release run.

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| 1 change | B7 code in src/, testlab/k test | testlab/tools/feedbook_depth5_gaps | keeper B7 |
| 2 edition | B8 register | testlab | keeper B8 |
| 3-7 install, current, records, commit | the lab owner's release of the feed day edition with feedbook_v3.py beside feedbook_v2.py | volat_release Daily_Build/feed_day | the release receipt |
Reviews: the keeper's independent reviews at each step. Rollback: FEEDDAY points back to feedbook_v2.py.

## 14. Operations
### 14.1 Watching it
The feed day's log: COIN and FEEDBOOK lines as feedbook_v2, and the manifest's gaps_depth5, gaps_none, rows_filled_*. Baker reads the
gaps tsv each morning.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| depth5 root wrong or not mounted | REFUSED, exit 2 | nothing written | fix the --depth5 path, re-run into a new folder |
| recorder changed its depth5 columns | REFUSED, exit 2 | nothing written | a new edition with the new schema |
| depth5 line itself cut in a gap | gaps row NONE, rows_filled 0 | the gap stays | nothing more from this tool |
| run too slow | feed day time over budget | the job's kill limit | report to the lab owner (N1) |
| disk full | gzip write error | the run stops, files so far kept | free space, re-run into a new folder |
### 14.3 Runbook
Normal run: the 7.1 command with --depth5. Re-run: the same command into a new --out folder. Rollback: run feedbook_v2.py instead.

## 15. Safety
Read-only on every input store; writes only inside --out, every file 'x' (never over a file); nothing deleted; no secret in any file.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request and design (lab owner) |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5) |
| decisions.toml | every design decision with its source |
| README.md, REQUIREMENTS.md, CHANGELOG.md, TOOL_CHECKLIST.md, TOOL_CARD.md | N/A in the test lab: made at release from these files |

## 17. Decisions
The source column names the line each decision rests on; decisions.toml names the keeper source of each one: ruling 1, 2 or 3
(testlab/rulings/feedbook_depth5_gaps_1.md, _2.md, _3.md) where a ruling states it, else the owner message
a message of the owner under which the lab owner wrote ASK.md, with the ASK.md line quoted.
| id | decision | options considered | why this one | consequence | source |
|---|---|---|---|---|---|
| D1 | levels 6-25 empty inside a gap | copy older levels / empty | depth5 has 5 levels | rows inside gaps hold 5 levels | Meanings decided 1 |
| D2 | a row only when the row text differs from the last book row written; the first depth5 message of a gap is compared with feedbook_v2's last row before it | every message / on change | ask's rule | fewer rows | Meanings decided 2 |
| D3 | timestamp = E x 1000, local_timestamp = recv_wall_ns // 1000 | - | ask | same clocks as feedbook_v2 | Meanings decided 3 |
| D4 | quotes row when best bid or ask, price or amount, changes | - | same test as feedbook_v2 line 266 | - | ASK.md Job |
| D5 | inside = from_us <= E x 1000 < to_us | closed / half-open | feedbook_v2 writes its own row at to_us | no double row at the gap's end | ruling 2; decisions.toml |
| D6 | filled_by depth5 when rows_filled > 0, else NONE (rows_filled 0) | - | ruling 1 points 1-2 | Baker reads the hole list | ruling 1 |
| D7 | gaps file gains columns, never rows | add rows for coins without gaps / not | ruling 2 point 2 | AAVEUSDT gets no row | ruling 2 |
| D8 | both kinds start and break filled | - | ask | - | ASK.md Job |
| D9 | refusal on no day=D folder or other columns or types, before any write; no depth5 folder in day=D is not refused | - | Example 3 | nothing written on refusal | ASK.md Example 3 |
| D10 | exit 0 done, 2 refused (feedbook_v2's own unsealed-hour refusal also 2) | keep feedbook_v2's 1 / 2 | Meanings decided 4 | one refusal code | Meanings decided 4 |
| D11 | the engine's own last row and last quote are never changed by depth5 rows; the filler keeps its own | share / separate | a shared last row would change feedbook_v2's first row after the gap, a byte outside the gap | bytes outside gaps equal | ASK.md Job "Outside gaps every byte equals feedbook_v2" |
| D12 | depth5 rows of a gap in recv_wall_ns then u order | E order / receive order | feedbook_v2 orders by receive time (line 315) | same order rule both sources | ASK.md Steps 3 "Merge in time order"; decisions.toml |
| D13 | a depth5 row is a row of D only when received in [d0, d0 + 86400 s) | E only / receive time | feedbook_v2's arrival-day rule (line 242) | day edge as feedbook_v2 | answers.toml real_days; decisions.toml |
| D14 | a depth5 message whose price and amount lists differ in length is not used | refuse the run / not used | Example 3: a source whose shape is not shown is never used | one message lost, counted | ASK.md Example 3 Worked by; decisions.toml |
| D15 | value text = V2.dec(m, e) | rescale to the coin's scale / direct | equal text, and no coin refused for a finer depth5 exponent | no new refusals outside gaps | 6.3; decisions.toml |
| D16 | the quote suffix comes from a required --quote argument, no default; symbols built as c + quote, kept when they end with quote | literal as in v2 / default / split string / settings file / argument | R7 refuses a coin word in src; a default or split string hides the same literal (refused in day_recount and news_drift) | FEEDDAY_V3 line 62 passes --quote USDT; bytes equal v2 with it | ruling 3 point 1 |

## 18. Words used
| word | means |
|---|---|
| gap stretch | one row of feedbook_<D>_gaps.tsv: [from_us, to_us) of one coin where feedbook_v2 wrote no row |
| depth5 message | one row of a depth5 hour file: the 5 best levels each side at one E |
| row text | the part of a book_snapshot_25 line after local_timestamp: asks and bids interleaved per level 0-24 |
| filled | a gap with at least one book row written from depth5 |
| V2 | the feedbook_v2.py module loaded by feedbook_v3 |
| d0 | the start of day D in microseconds (RB.d0_us(D)) |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| the arrow types of the 14 depth5 columns are in the code (d5_type_ok) and a test compares them with receipts/real_sample_schema.parquet | closed | B7 | builder |
| the recorder may file late parts of a depth5 hour beside hour=HH.parquet; only hour=HH.parquet is read, as feedbook_v2 reads only main parts, and other names are skipped without a note | risk | a ruling if a real day has late parts | lab owner |
| answers.toml command says "--depth5 absent = every output byte-equal"; the filled_by decision adds NONE columns to the gaps file then; read here as book, quotes, coins and packs equal (7.1); the B6 review passed with this reading in the file | closed | B6 | reviewer |
| feedbook_v2 is found by searching upwards for FEEDBOOK_V2, or beside feedbook_v3.py; at release only the sibling is used. The last B7 check passed with it | revisit | release | lab owner |
| N1 depends on how many gaps a night has; on a night of many cuts the reads grow. 20261210, with 99 gaps in two coins, gave 0.991 | risk | the first nights after release | Baker, lab owner |
| packs, the real L0 readers and a whole night with every coin were never run through feedbook_v3 (12.6) | open | before release: one full day without --no-pack, packs compared with feedbook_v2's for a coin with no depth5 | lab owner |
| a feed file listed in MANIFEST.tsv but missing exits 1, not 2 (6.5); nothing is written | open | release, or the next edition | lab owner |
| the docstring of src/feedbook_v3.py leaves out --quote in its usage lines (7.1) | open | release, or the next edition | builder |

## 20. Release checklist
For the lab owner's release; no box is ticked at B8. What the test lab measured is in 12.6.
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed (job numbers)
- [ ] Guards of 12.3 all pass; mutants all caught
- [ ] Proof of meaning: the independent answer and the rebuild of a known real result EQUAL
- [ ] Performance measured on the full workload within section 3.2 (job number)
- [ ] Tests from the install with the dev tree and GitHub forbidden: check, units, one real run, ISOLATION OK
- [ ] Docs of section 16 up to date in this edition; the agent card set passed a blind agent
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md and BASELINE.tsv written; the same RELEASE sha16 in home, install and GitHub
