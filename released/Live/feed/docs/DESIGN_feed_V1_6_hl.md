# DESIGN_feed_V1_6_hl.md (helper of LIVE4, 31 Oct 2026): feed V1.6 = FEED-HL, the Hyperliquid recorder, by the template (behaviour EQUAL)

Base: the feed home V1.5.2 (V1.5.1 snapshot + V1.5.2's agent files). Workspace: /home/claude/ws/hl/feed. Status: built and proven in
the workspace; LIVE4 reviews, merges, releases (MERGE_NOTES_V1_6.md).

## 1. Scope
| item | V1.5 (runs today) | V1.6 |
|---|---|---|
| service | com.volat.feed_hl_v17 runs tree/team/FEED/release_v17_1/feed_v17_hl_main.py (471f46b9523aac07, 47 lines) | runs code/feed_v17_hl_main.py (name kept) |
| recorder | tree/team/FEED/code/feed_hl_v1.py (42001bf996b0a859, 180 lines) | code/hl_l0_base .. hl_l5_recorder (7 modules, 263 lines) |
| test | tree/team/FEED/tests/test_feed_hl_v1.py (02818fd259f5c6df, 9 tests) | tests/hl/test_feed_hl_v1.py (import lines only) + test_hl_gaps_v1.py (24 tests) |
| signed library | feed_v2_main, feed_v2_recv, feed_v2_blocks (+ segment, wsreader, dedupe, rest, marks) | unchanged, exact copies in tree/team/FEED/code |

Not in scope: no behaviour change, no fix (bugs found are in section 6), no change to FEED-A or the signed library.

## 2. Layers (calls go down only; guard S01)
| layer | module | holds | moved from |
|---|---|---|---|
| L0 | hl_l0_base | signed handles M, V, B; WS_URL, INFO_URL, CHANNELS, HL_STREAMS, PING_S, SILENT_S, HEALTH_S, HL_MAX_SUBS; the file and line names | feed_hl_v1 constants; literals named (D-HL2) |
| L1 | hl_l1_settings | KEEP_DEFAULT (the keep-list path) | the entry (D-HL3) |
| L2 | hl_l2_inputs | listed_coins (info meta, else the saved list) | feed_hl_v1 |
| L3 | hl_l3_coins | hl_name (the one name rule), coin_set | feed_hl_v1, the entry |
| L3 | hl_l3_router | HLRouter (frame -> rows), subscriptions | feed_hl_v1 |
| L4 | hl_l4_store | write_mark, append_health | HLRecorder.mark / write_health bodies (D-HL4) |
| L5 | hl_l5_recorder | HLRecorder (connection, writers, pinger, health loop), recorder_main | feed_hl_v1 (main renamed, D-HL1) |
| L5 | feed_v17_hl_main | the entry: sys.path (code/, then the signed folder), main | release_v17_1 entry |

## 3. What stays in tree, what moves aside, and why
- Stays exact: tree/team/FEED/code/feed_v2_* (signed, shared with FEED-A; its hourly sealer seals every registered block, hl_* too).
- Stays exact: tree/team/FEED/release_v17_1/{feed_v17_main.py, feed_v16_*, settings/} (other services and guard S08 use them). The
  keep-list KEEP_ADD_V1.csv is read there, the same file as V1.5 (LIVE4 ruling 31 Oct; D-HL3).
- Moved aside (LIVE4 ruling 31 Oct): code/feed_hl_v1.py, release_v17_1/feed_v17_hl_main.py, tests/test_feed_hl_v1.py, to
  _moved_aside_V1_6/ (relative paths kept). Step 0: they were imported only by each other and the tree test; the hourly sealer,
  FEED-A, the build adapter and health do not import them. The old side of the gate and the way back are the OLD INSTALL's copies.
- New guard S09: no live .py imports a moved-aside module (V1.5.1's lesson).

## 4. Decisions
| id | decision | why |
|---|---|---|
| D-HL1 | feed_hl_v1.main -> hl_l5_recorder.recorder_main | S02: `main` only in entries; the entry still calls it with --coins |
| D-HL2 | literals named once in L0 (HL1, hl.lock, last_ids_hl.json, hl_coins.json, marks file and line, health file, ping text) | a new exchange's copy edits one file; same bytes (verbatim TEXT list) |
| D-HL3 | keep-list read from tree/team/FEED/release_v17_1/settings/KEEP_ADD_V1.csv | same file as V1.5; no second copy to keep equal |
| D-HL4 | marks and health lines as L4 functions | the two formats other tools read sit in one store layer |
| D-HL5 | STREAMS -> HL_STREAMS in L0, imported as STREAMS in L5 | S02 (hc_l3_table defines STREAMS); methods and the moved test keep V1.5's text |
| D-HL6 | the moved test imports `hl_l5_recorder as H` | it carries every name the test uses: import lines only |
| D-HL7 | FEED_SIGNED_CODE now names the signed LIBRARY folder only | feed_hl_v1 is no longer in it; the default is ../tree/team/FEED/code |

## 5. Proof (results in MERGE_NOTES_V1_6.md section 4)
- Moved test 9 + gap tests 24, seconds. Mutants: 33 on code/hl_* and the entry, all killed.
- REPLAY (equality_scenario_v1.py): the recorder's own entry runs in-process against a scripted websocket (127.0.0.1) and a planted
  info endpoint; one planted clock; a ping barrier after each frame group; the main loop advances only by granted steps. Covers 5 coins,
  3 channels, 8 malformed cases, an unknown coin, an unlisted field, 4 reconnect kinds (close frame, list JSON, silent 61 s across
  midnight, dropped socket), 9 health rows, 7 refusals. Gate: byte-equal except PID and MEMORY (checked). Old (V1.5 copy) vs new EQUAL;
  new twice EQUAL; gate teeth 16/16; replay teeth 8/8 (planted behaviour changes caught).
- Verbatim: 16 verbatim, 6 with named substitutions, 24 listed, 0 unexplained. Pyright 0. S01-S09 green.

## 6. Risks and bugs found (not fixed: a behaviour change is its own edition)
| item | kind | detail |
|---|---|---|
| a JSON frame that is not an object kills the session | bug | HLRouter.route calls d.get on a list: AttributeError, the Connection drops and reconnects; frames after it in the same chunk are lost. Pinned by the replay (session 2's end) |
| stop during a live read | known nondeterminism | the stop closes the socket the reader polls: drops +1 (OSError 9) in 3 of 5 runs here. The replay stops during a held handshake instead; macOS untested |
| recorder_main without --coins | dead in the service | only reached by direct calls (gap test G8); the service always passes --coins |
| writer timing not replayed | coverage | the replay sets batch_s/fsync_s far out (one batch per stream); batching cadence is the signed writer's, tested by its own suites |
| keep-list in release_v17_1 | revisit | when release_v17_1 retires, move KEEP_ADD_V1.csv to settings/ (one line in hl_l1_settings + a guard) |
| replay length | cost | about 17 s per run (two 5 s Connection.stop joins on the held handshake) |
| Python 3.13 here | proof | tests ran on 3.13; pyright targets 3.11; the Mac run (3.11) is the binding proof |

## 7. EXTENSION POINTS: a new exchange recorder is a documented copy of hl_
Exchange-specific (copy hl_ -> xx_, change only these):
| part | where (V1.6) | what a new exchange changes |
|---|---|---|
| URLs | hl_l0_base.WS_URL, INFO_URL | its websocket and listing endpoints |
| channels -> blocks | hl_l0_base.CHANNELS, HL_STREAMS | its channel names, its block names |
| rate limits, periods | hl_l0_base.HL_MAX_SUBS, PING_S, SILENT_S, HEALTH_S | its limits; refused in recorder_main before connecting |
| names | hl_l0_base.CONN_NAME, LOCK_FILE, IDS_STATE, COINS_STATE, MARKS_FILE, MARK_LINE, HEALTH_FILE, PING_TEXT | xx names (never another recorder's files) |
| listing | hl_l2_inputs.listed_coins | its meta call; same return (set, source) |
| coin-name map | hl_l3_coins.hl_name, coin_set | its name rule |
| router, subscriptions | hl_l3_router.HLRouter.route, subscriptions | its envelope and subscribe text; route(conn, text, recv_wall_ns, recv_mono_ns, frame_seq) stays |
| entry | code/feed_v17_hl_main.py | a copy importing xx_ |

Shared (never copied; changed only by their own edition):
| part | where | note |
|---|---|---|
| signed segment writer | tree/team/FEED/code/feed_v2_recv.Writers, feed_v2_segment.SegmentWriter | live parts + fsync logs |
| connection | feed_v2_recv.Connection, Held | reconnect, silent replacement, held stamps |
| block registration | feed_v2_blocks.block(Block(...)) | a signed edition (shared with FEED-A) |
| hourly sealer | feed_v2_main (FEED-A's seal child) | seals every registered block: nothing to add |
| health table rows | code/hc_l3_table.STREAMS, hc_l0_base (PROC_LIMITS_S, ceilings), feed_v17_1_health_main.build sources | a health edition |
| availability lane | code/av_l1_settings.streams_of (every registered block) | nothing to add |
| home files | tests/test_structure_v1.py (LAYER, ENTRIES, PREFIXES), feed.sh units/equal, bin/render_v1.py (SERVICES, mapping, WORKDIR), plist template, REGISTER.tsv, TOOL.json | one row each |
