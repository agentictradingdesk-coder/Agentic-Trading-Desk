# DESIGN_feed_V1_7_fa.md (helper of LIVE4, 31 Oct 2026): feed V1.7 = FEED-A by the template (behaviour EQUAL) + ONE stream registry

Base: the feed home V1.6 (base_V1_6, byte-identical to the workspace at the start). Workspace: /home/claude/ws/fa/feed. Status: built
and proven in the workspace; LIVE4 reviews, merges, releases (MERGE_NOTES_V1_7.md). Step 0: MAP_FEED_A.md. A copy of this file is the
home's docs/DESIGN_feed_V1_7_fa.md.

## 1. Scope
| item | V1.6 (runs today) | V1.7 |
|---|---|---|
| service | com.volat.feed_v2_v17_2d18 (LaunchDaemon, root) runs tree/team/FEED/release_v17_2/feed_v17_2_main.py (15c92388d4371678) | runs code/feed_v17_2_main.py (name kept) |
| twin code | release_v17_2: feed_v17_main (44d945af), feed_v17_2_refill (f3ffd2bf), feed_v17_2_anchor (c8804c51), feed_v16_recvhook (3445c773) | code/fa_l0_base .. fa_l5_recorder (8 modules with the registry) |
| formats | release_v17_2/feed_v16_pulse (073c6bd8), feed_v16_recvp99 (a668ec7e) | code/fd_pulse, fd_recvp99: the same bytes (S08) |
| signed library | tree/team/FEED/code/feed_v2_* (12 files) | unchanged, exact; the hourly seal child is still its feed_v2_main.py seal |
| stream tables | up to 15 tables in 7 files (R12) | ONE registry, code/fa_l0_streams.py, read by code/ and bin/; the signed copies proven equal (S10) |
| tests | tree suites on the copies | tests/fa/: the same suites on code/ (28), 18 gap tests, 42 mutants, the replay, the registry guard |

Not in scope: no behaviour change, no fix (bugs kept: section 6), no edit of the signed library.

## 2. Layers (calls go down only; guard S01)
| layer | module | holds | moved from |
|---|---|---|---|
| L0 | fa_l0_streams | THE STREAM REGISTRY: Stream rows (18), Service rows (5), the functions that make every old table | new (D-FA1) |
| L0 | fa_l0_base | signed handles M, V, RS, B; PROCESS, SIGNED_RECORDER, SIGNED_LANE, SIGNED_FILL; COOL_S, RETRY_S, PRIO, REFILL, MIN_MS; GRACE_S, EVENT_COL (the registry's), HOUR_NS; TARGETS | feed_v17_main, feed_v17_2_main, feed_v17_2_refill, feed_v16_recvhook, feed_v17_2_anchor |
| L1 | fa_l1_settings | FILL_CEIL_LO, FILL_CEIL_HI (the --fill-ceil bounds) | feed_v17_2_main.main's literals (D-FA4) |
| L2 | fa_l2_inputs | offset_ns (the clocks) | feed_v17_2_anchor |
| L3 | fa_l3_refill | kline_weight, LaneV172, AggFillV172, KlineFill | feed_v17_2_refill |
| L3 | fa_l3_router | reanchor, router_v16 | feed_v17_2_anchor, feed_v16_recvhook |
| L4 | fa_l4_store | hour_label, RecvHook (RECV parts through fd_recvp99) | feed_v16_recvhook |
| L5 | fa_l5_recorder | RecorderV17, RecorderV172, twin_main | feed_v17_main, feed_v17_2_main (main renamed: S02) |
| L5 | feed_v17_2_main | the entry: sys.path (code/, then the signed folder), main -> twin_main | release_v17_2 entry |

## 3. The stream registry (R12, R13, R14)
### 3.1 One row per stream, one per service
code/fa_l0_streams.py, stdlib only, no import of ours (health, the gate and render import it without pyarrow):
- STREAM_ROWS: Stream(stream, venue, recorder, health, health_lag, exch_time, event_col, wire, short, chunk, ws_order, market, ab,
  ab_window_s, dealt, cap, shed_rank, never_shed, id_col, silence, writer_order, poll, gate_heavy, gate_ignore, lane). A column at its
  default means "not in that table". 18 rows: 10 recorded Binance streams (aggTrade, trade, forceOrder, bookTicker, depth, markPrice,
  ticker, kline1m, openInterest, topLongShort), depthSnapshot, dvol (Deribit), 3 Hyperliquid (hl_trade, hl_ctx, hl_book), and the 3
  health-only polls of the TEST build feed_v16_blocks_ratios (topLongShortAccount, globalLongShortAccount, takerLongShort; recorder '').
- SERVICE_ROWS: Service(label, role, entry, health_prefix, gated): the 5 plists; a recorder carries its health file prefix; exactly one
  recorder is gated (FEED-A: the gatekeeper judges it).
- Functions (pure): sealed_streams, block_venue, exch_time, event_col, recv_suffix, main_suffix, short, chunks, ws_default,
  market_path, ab_streams, ab_window_s, ab_merged, dealt, default_caps, shed_order, never_shed, id_col, trade_streams, silent_exempt,
  sparse_streams, writer_extra, pollers, health_rows, lag_judged, gate_heavy, gate_ignore, lane_streams, service_labels,
  health_sources, gate_health_file, rows_of.

### 3.2 Who reads it (code/ and bin/: they READ it, the same values)
| table before V1.7 | where | now | proof |
|---|---|---|---|
| STREAMS, LAG_JUDGED | code/hc_l3_table.py | health_rows(), lag_judged() | health scenario old vs new EQUAL; T6 |
| LAG_STREAMS, LAG_IGNORE, 'health_%s.jsonl' x3 | code/gk_l0_base.py, gk_l5_tick.py | gate_heavy(), gate_ignore(), GATE_HEALTH = gate_health_file() | gate scenario EQUAL 28/28; T6 |
| the health's sources | code/feed_v17_1_health_main.py build | health_sources(hd) | health scenario EQUAL (build's Health fields dumped); T7 |
| EVENT_COL | the RECV hook (now fa_l0_base) | event_col() | replay EQUAL; G1; T5 |
| SERVICES; the lane's --streams | bin/render_v1.py | service_labels(); lane_streams() written into the lane plist | render old vs new: only FEED-A's script and WorkingDirectory differ; T7 |
| the 5 plists | tests/test_feed_home_v1.py R1 | len(service_labels()) and the file names | TESTS PASS |
| render_services | tests/test_register_v1.py | reads SERVICE_ROWS when SERVICES is not a literal | AGENT FILES OK |

### 3.3 The signed copies: never edited; proven equal (guard S10)
The signed library (tree/team/FEED/code) is shared by FEED-A, FEED-HL, the seal child and the lane's twin and changes only in its own
edition. Its files stay byte-equal to the signed release (VENDOR.tsv: exact). tests/fa/test_registry_v1.py imports the signed modules
as the recorder does and compares each table with its registry function (value for value; order where the code depends on it: SHED_ORDER,
ws_streams, Recorder.build's writer list and Pollers, list(BLOCKS)); the RECV hook's EVENT_COL is read as text from its 3 tree copies; the
lane plist's --streams from its template. 35 comparisons: feed_v2_recv (EXCH_TIME, SUFFIX, block_of of every wire name, AB_STREAMS,
AB_WINDOW_S, MARKET_PATH_STREAMS, SHED_ORDER, NEVER_SHED, DEFAULT_CAPS, ID_COL, Router.seed_tail and seed defaults), feed_v2_seal
(EXCH_TIME, ID_COL), feed_v2_read (AB_MERGED), feed_v2_main (DEFAULTS ws_streams and chunks, SUFFIX, SHORT, SILENT_EXEMPT,
SPARSE_STREAMS, DEALT, TRADE_STREAMS, plan's raw stream, Recorder.build's writer streams, Pollers and seeded id streams), feed_v2_blocks
(BLOCKS order = sealed_streams(): R13; venues; subscribe texts), 3 x EVENT_COL, the lane plist. Teeth (T8): a planted registry row is
reported in BLOCKS, both EXCH_TIMEs, both SUFFIXes and DEFAULT_CAPS; a planted hook copy is reported.

R13: the seal child seals list(feed_v2_blocks.BLOCKS) (feed_v2_main.cmd_seal) and writes SEALED_<H>.ok only when it sealed that whole
list. S10 makes sealed_streams() == list(BLOCKS) in order, so the registry IS the seal's list: a registry row without its signed block
fails the guard before it is ever recorded.

### 3.4 What a later signed edition changes (the copies go)
The signed edition (feed_v2 vNext, its own release and review) takes a byte copy of code/fa_l0_streams.py as feed_v2_streams.py (kept
byte-equal by an S08-style guard, as fd_pulse) and replaces each literal by its function, the same values:
| signed file | today | the signed edition |
|---|---|---|
| feed_v2_recv.py | EXCH_TIME = {...}; SUFFIX; AB_STREAMS; AB_WINDOW_S; ID_COL; MARKET_PATH_STREAMS; SHED_ORDER; NEVER_SHED; DEFAULT_CAPS | import feed_v2_streams as R; EXCH_TIME = R.exch_time(); SUFFIX = R.recv_suffix(); AB_STREAMS = R.ab_streams(); ... DEFAULT_CAPS = R.default_caps() |
| feed_v2_seal.py | its own EXCH_TIME and ID_COL copy (tied by a test) | EXCH_TIME = R.exch_time(); ID_COL = R.id_col() (no second copy) |
| feed_v2_main.py | DEFAULTS ws_streams, chunks; SUFFIX; SHORT; SILENT_EXEMPT; SPARSE_STREAMS; DEALT; TRADE_STREAMS; build's ['depthSnapshot', 'openInterest', 'topLongShort'] + dvol; the two Pollers; ('aggTrade', 'trade') seeds | R.ws_default(), R.chunks(), R.main_suffix(), R.short(), ...; build: [s for s, key in R.writer_extra() if key is None or s[key]]; [Poller(lane, put, k, st, path, s[pk]) for k, st, path, pk in R.pollers()]; R.trade_streams(); cmd_seal: streams or R.sealed_streams() |
| feed_v2_read.py | AB_MERGED | R.ab_merged() |
| feed_v2_blocks.py | block() takes any stream | block() refuses a stream not in R.sealed_streams() (a block and its row go together) |
| the RECV hook copies (tree) | EVENT_COL literal | gone with release_v17_x (code/fa_l0_base reads the registry already) |
Then S10's comparisons of those files become identities and the guard checks the byte copy instead.

## 4. Decisions
| id | decision | why |
|---|---|---|
| D-FA1 | one registry module code/fa_l0_streams.py (rows as typed NamedTuples, tables as functions), named fa_ | the task's name; FEED-A owns the signed blocks the seal seals; a Python table is typed (pyright), in the code identity, importable by health and the gate without file IO |
| D-FA2 | fa_l0_base.EVENT_COL = event_col() (not V1.6's literal) | one definition; the same 11 entries (G1, T5) |
| D-FA3 | health (hc_l3_table, the build's sources), the gate (gk_l0_base, gk_l5_tick) and render read the registry in this edition | R12/R14: a stream or a recorder is one row; each service whose bytes changed is proven EQUAL by its own scenario and switched by its own job |
| D-FA4 | the --fill-ceil bounds named in fa_l1_settings; the twin's main moved whole as fa_l5_recorder.twin_main (the class attributes kept) | verbatim: in-process the same effects (a refused --fill-ceil leaves the class attribute set, as V1.6) |
| D-FA5 | the moved suites run on code/ by planting module views (tests/fa/test_fa_moved_v1.py), not by copying them | the tree suites stay for the copies other suites load; one text of each test |
| D-FA6 | only release_v17_2/feed_v17_2_main.py moved aside | step 0: the anchor suites load the other release_v17_2 files (MAP_FEED_A.md section 4) |
| D-FA7 | 4 lines of fa_l5_recorder carry '# pyright: ignore[rule]' (the twin's run-time swaps) | pyright 0 without changing code; verbatim takes the comment off before comparing and names the definitions |
| D-FA8 | the replay plants the seal child's wall clock (tests/fa/child_clock/sitecustomize.py, chained to the isolation hook) | SEALED_<H>.ok holds a wall time: planted, it compares byte for byte, so the gate needs no rule beyond PID and MEMORY |
| D-FA9 | the entry's signed folder is SIGNED_LIB (feed_v17_hl_main defines SIGNED; S02); FEED_RELEASE_V17 no longer read | one definition per name in code/; nothing left to find in a release folder |

## 5. Proof (results in MERGE_NOTES_V1_7.md)
- Moved suites on code/: 27 (refill 13 incl. the storm, the late file and the wiring; hook 7; anchor 7) + 1 view check. Gap tests 18.
  Mutants 42 on code/fa_* and the entry, all killed (2 equivalent mutants left out, named in run_mutants_fa_v1.py).
- REPLAY: base_V1_6's release_v17_2 entry vs code/, 13 runs; EQUAL: 81 files, 75 byte-identical, 6 equal but PID and MEMORY (checked),
  0 differences; new twice EQUAL; gate teeth 23/23; replay teeth 8/8; origin.tsv beside each OUT (the old side loads the 6 twin
  files, the new none of them; signed and format sha16s equal).
- Verbatim: 48 as they were, 6 with named substitutions, 22 listed, 0 unexplained. Pyright 0 errors (42 files). S01-S09 green, S10 green.
- Other services old vs new (planted): gatekeeper 28/28 byte-identical; health 37 (35 + 2 code identity, D-HC2); lane 23/23; FEED-HL
  25 (22 + 3 PID/MEMORY). Render: the 5 plists the same but FEED-A's script and WorkingDirectory. Health, gate, lane and HL mutants all
  killed (health 31 with kline_on_rows re-aimed at the registry row, gatekeeper 17, lane 21, FEED-HL 33).

## 6. Risks and bugs found (not fixed: a behaviour change is its own edition)
| item | kind | detail |
|---|---|---|
| R18 a websocket frame whose data is not an object (a number, a string) kills the FEED-A session | bug (V1.6 behaviour, kept) | feed_v2_recv Router._route calls B.unlisted on the item before its try: AttributeError, errors_unknown, CONN_ERROR alarm, RECONNECT mark, the frames after it in the same chunk lost; the replay pins it (TRD1A, T 30). The same family as FEED-HL's R15 |
| R13 rest | risk | a block registered at run time by a wrapper module (the TEST build feed_v16_blocks_ratios) is in BLOCKS only in that process: the seal child (the signed main) never sees it. S10 reads the signed modules only |
| 3 health-only rows | revisit | topLongShortAccount, globalLongShortAccount, takerLongShort have health rows and no recorder (TEST build never shipped); kept equal to V1.6 |
| class attributes | known | RecorderV172.fill_ceil / kline_fill and LaneV172.fill_ceil are class attributes: one process = one run (the service), so harmless; in-process tests reset them |
| the lock fd | known | the signed Recorder never closes its lock fd (the process exit does); the replay closes it between runs |
| the replay's writer timing | coverage | batch_s and fsync_s far out: rows reach disk at each hour roll and at the stop; the 100 ms batching is the signed writer's, tested by its suites |
| Python 3.13 here | proof | the workspace ran 3.13; pyright targets 3.11; the Mac run (3.11) is the binding proof |

## 7. EXTENSION POINTS
### 7.1 Add a Binance stream
1. One row in code/fa_l0_streams.py STREAM_ROWS (every column it needs: health, exch_time, event_col, wire, short, chunk, ws_order,
   market, ab, cap, shed or never_shed, silence, gate, lane). Health, the gate, render and the RECV hook take it at once.
2. The signed edition (dev tree team/FEED, then vendored): its Block in feed_v2_blocks.py (block(Block(...)); exact decimals; the key;
   raw_sealed; dropped; a SAMPLES message; CATALOG_V1.tsv made again) and the same values in the tables S10 names (until the signed
   edition of 3.4 reads the registry, then nothing more).
3. `python3 -B tests/fa/test_registry_v1.py` green (every copy equals the registry; the seal list = BLOCKS); frames in the replay
   (drive_record), a mutant; feed.sh equal shows which services' outputs move (a new stream is a behaviour change: the owner's word).
### 7.2 Add an exchange (a new recorder process)
1. Copy code/hl_* to xx_* (F06, DESIGN_feed_V1_6_hl.md section 7): only its URLs, channels, limits, names, listing, name rule, router.
2. Its streams: rows of STREAM_ROWS with recorder = its process name (venue its own); its blocks in the signed edition (7.1 step 2).
3. Its service: one row of SERVICE_ROWS (label, process name, entry, health_prefix): the health judges it (health_sources) and render
   writes its plist (its installed template under tree/team/FEED/launchd/installed_20261030). Still by hand: its ceiling in the health
   build and PROC_LIMITS_S (hc_l0_base), its tests/xx folder and suites in feed.sh. The gate stays on FEED-A (gated: one recorder).
