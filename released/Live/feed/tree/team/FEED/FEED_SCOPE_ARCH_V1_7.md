# FEED_SCOPE_ARCH_V1_7: the feed (the recorder) as a tool: scope, requirements and architecture (26 Oct 2026)

**V1.7 (this edition)** = V1.6 (FEED_SCOPE_ARCH_V1_6.md d033fe8ee5ac7ab5, kept unchanged) plus Codex's smallest fix for each residual
of the feed review round 2 (REVIEW_FEED_SCOPE_V1_EXT_V2.md a5134fc3ffa7ed5c: B02, B03, B05, B06, B07, B09, B10 PARTLY; regressions N01,
N02), the owner's rulings (RULINGS_RECORD_FINAL_SET.md 115e07c5, 26 Oct ) and the 5 s recorder pulse.
Round 2 was the last external round; V1.7 goes to an internal diff-only close. Each change is tagged [V1.7 Bnn], [V1.7 Nnn] or
[V1.7 PULSE]. Text that contradicted a fix was changed in place. Every closure test below exists as code in the TEST build
(R/team/FEED/code_v17_test, tests_v17, run_all_v17.sh) and passes, except the read-mode tests, which need the Mac's Python with pyarrow.

| Finding | What V1.7 does (Codex's smallest fix) | Where | Closure test (TEST build) |
|---|---|---|---|
| B02 | The late-rows window gets an explicit deadline transition: H+2 sealed and verified = DONE; still open at D+1 18:00Z = UNFILLABLE late_window_deadline, which freezes the verified snapshot of H with the unresolved late coverage named. A missing or failed seal of H itself still never gives FINAL. | 3.4 (FINAL_INPUTS_V2), E34, T37 | test_v16_final test_late_window: valid H + failed H+2 at the deadline, valid H + completed H+2, invalid H; snapshot unchanged by later arrivals |
| B03 | Per-kind proof: a kind is provable only if it writes one record per block (O5: node_fills_by_block and misc_events_by_block both do), so a complete file of H holds EXACTLY the spine's heights. A truncated, interior-missing, empty or sparse file fails; a kind without that proof is never GOOD (node_unproven). | 5.6, R11, E35, T31 | test_v16_nodecheck: complete control passes; truncated, interior-missing and empty non-spine files fail; kind without proof never GOOD |
| B05 | The live row is the first declared copy, unchanged: its own recv_wall_ns and first_declared_ns. The earliest receipt over all copies is a separate later-known AUDIT column with its own availability (audit_known_ns), never written into the first emission. | 3.2, 3.3, E37, T46 | test_v16_read: stalled first receiver, roles reversed, audit unknown while a copy is undeclared |
| B06 | forceOrder liveness window = 120 s of connection frames (the signed recorder's replacement timer): AMBER after 120 s, RED after 360 s, rows never needed. | 5.4 table, E38, T28 | test_v16_health test_b06_forceorder_frame_window: 119.9, 120, 120.1, 359.9, 360, 360.1 s and recovery |
| B07 | RECV_P99 is named a CENSORED percentile (censored = LOW or HIGH, neg_rows, ovf_rows published); the 1 ms bound holds only in range. Every recorder run (epoch) writes a start file and a part per receipt hour; a missing part makes the hour complete=N with an empty p99 (w_cap), never a zero part. The statistic is recv_delay_wall with exact answers for both clock-step directions; the monotonic figure is a separate diagnostic name. | 5.4, E14, E32, T44 | test_v16_recvp99: censored label, missing part not zero (A 1,000 ms / B 4,000 ms), zero-count part and restart, both clock-step directions; test_v16_health_proc, test_v16_recvhook epochs |
| B09 | The reader takes the caller's window and opens no path of a day outside it (OUTSIDE_WINDOW), the midnight neighbour included. Run identity is frozen at admission and checked again just before commit; a change refuses publication. | 3.3, T48, T51 | test_v16_read test_in_window_neighbour_and_outside; test_v16_recvp99 test_identity_frozen_until_commit |
| B10 | Gate A: F2 was approved by the owner at 11:46Z (rulings record 115e07c5), so the node lane is built under an approved ruling; a pending or denied F2 builds nothing (NoBuild). DVOL hour-boundary fixture added. | 11, E24, E40, T35, T53 | test_v16_restrefill test_b10_hour_boundary_candles: (10,14,8,12) at 23:59:59 and (12,16,9,15) at 00:00:00, own hours, src dvol_rest_ohlc, null receipt |
| N01 | One exact reader signature with a grade selector: read_hour(root, hour, stream, coins=None, columns=None, mode='RECONSTRUCT', cutoff_ns=None, grade=None, window=None). feed_known_ns is the first-declaration clock everywhere; BUILD F5, its FINAL call and F5b, and SHARED item 1 must cite this exact text. | 3.3, 13 | test_v16_read test_signature_binds, test_absent_seal_all_modes, test_first_declaration_clock (receipt 6, declaration 11, cut 10 excluded; declaration 10 included), test_final_grade |
| N02 | R7 restated: a power cut keeps every batch whose declaration completed before the cut and loses every row not yet covered by one (queued rows, the open batch, closed batches still in fsync). No hard age bound; 250 ms p99 is a measured percentile. | 4 R7, E36, T45 | test_v16_cadence: the 149 ms fixture loses r1 to r4 (age 148 ms) and keeps every completed batch |
| PULSE | Each recorder twin writes ROOT/health/PULSE_<process>.json every 5 s (frames and rows counters); HEALTH judges liveness and PROCESS DOWN on it. The 60 s health lines stay as they are. | 5.4, 5.5 | test_v16_health_proc test_pulse_5s |

**V1.6** = V1.5 (FEED_SCOPE_ARCH_V1_5.md 15c40b5b7b2c8bf8, kept unchanged) plus Codex's smallest fix for each blocker of the
feed review round 1 (REVIEW_FEED_SCOPE_V1_EXT_V1, 529059d0b6d5b9c8, B01 to B10) and the feed items of the cross review round 2
(REVIEW_CROSS_SCOPE_V1_EXT_V2, R2-01 and R2-02, as listed in CROSS_R2_FIXES_BY_DOC). Each change is tagged [V1.6 Bnn] or [V1.6 R2-nn].
Text that contradicted a fix was changed in place, so the document has one meaning per rule.

| Finding | What V1.6 does (Codex's smallest fix) | Where | Closure test |
|---|---|---|---|
| B01, R2-02 | read_hour gets two named modes (the names of BUILD V1_5 and shared contracts V1_5 item 1): RECONSTRUCT admits the committed, verified sealed hour NOW and then filters rows and metadata at the cutoff t + w; GRADE_KNOWN_AT keeps the strict marker rule for "did this grade exist at t". Gap diagnoses known later are later-known metadata. The marker keeps its true time; nothing is backdated. | 3.2, 3.3, 13 | E30, E33, T42 |
| B02 | One registry of every input that can change a venue hour (FINAL_INPUTS), each with its terminal reasons and the deadline; valid seal is a prerequisite; FINAL bound to an immutable manifest snapshot; anything arriving after FINAL is LATE_SOURCE, never applied. aggTrade at the deadline gets reason agg_deadline. | 3.4, 6, R3 | E4, E7, E17, E34, T37 |
| B03 | Node GOOD needs coverage proof: the next hour's file exists and block heights are continuous inside the hour and across both edges on a spine kind that records every block. Until SCOUT names that spine (O5) no hour is GOOD; it ends UNFILLABLE node_unproven. | R11, 5.6 | E11, E35, T31 |
| B04 | Visibility means declared (flushed AND fsynced). Declare cadence is 100 ms (one fsync per file per 100 ms batch with new rows), so R5a 250 ms p99 and R5b match. Flush latency and declare lag are two named statistics; the old write-lag figures are relabelled flush latency. | 1.2, 3.1, 4, 5.4 | E36, T45 |
| B05 | One canonical merge: each key keeps earliest receipt (recv_wall_ns) and first declaration (first_declared_ns); feed_known_ns of a live row = first_declared_ns. A completeness watermark capped by the oldest held row, with heartbeats for quiet streams, is separate from freshness. FINAL-only sources (.refill files) never enter live, PROVISIONAL or AS_KNOWN reads. | 3.2, 3.3, 3.5, 5.3 | E37, T46 |
| B06 | One per-stream table of field, cadence, liveness and lag meaning; one status reducer (worst wins, dwell, recovery); event time E for receive lag, never kline bar open; the snapshot numbers corrected; GAP counts labelled reported gaps; HL limits stated with direction and pacing. | 0, 2.3, 4 R13, 5.4, 5.5 | E38, T28 |
| B07, R2-01 | RECV_P99 from exact mergeable histograms (1 ms bins) kept by each recorder per receipt hour, not from minute summaries; population, clock, rounding pinned; availability = the .ok's committed_at_ns; the build's per-step rule (use it only for steps at or after that commit, else w_cap); the 30 s target is only an alert. | 5.4, 5.5, 13 | E32, T44 |
| B08 | COINLIST .ok carries sha16, committed_at_ns and effective_from_utc; one shared admission (schema, stages, unique mappings, KEEP preserved unless the owner's removal row, venue limits); first start with no valid list records the keep-list only; restart picks the same list. | 2.1, 13 | E31, E39, T43 |
| B09 | Kit rows 3, 4, 7, 11, 14 and 17 get exact plants, expected answers and entry paths. | 10 | T47 to T52 |
| B10 | Gate A dependency table with pending and denied outcomes; F2 cost basis and cap; F3 recommendation; D8 bound to F2, D3 bound to O3; S11 to S13 need a public-access check before D5; DVOL fill named as 1 s OHLC candles, its own source. | 2.2, 6, 11, 12 | E40, T35, T53 |

**V1.5** = V1.4 (FEED_SCOPE_ARCH_V1_4.md 5449e3d3535814b8, kept unchanged) with one change, tagged [V1.5 K1]: the feed
writes RECV_P99_<H>.tsv plus .ok at each hour end, the input of the build's shared wait_for(stream, hour) (BUILD V1_4 c2a3ab457fcfd1c8,
shared contracts V1_4 60aec55d60c14e90). Sections 3.2, 5.4, 5.5, E32, T44, D15, 13.

**V1.4** = V1.3 (FEED_SCOPE_ARCH_V1_3.md deec302e0fc3936c, kept unchanged) with two changes from the internal alignment
check, tagged [V1.4 K5]: a late COINLIST takes effect at the next 00:00Z after its .ok, for all three tools together (BUILD E44)
(sections 2.1, 5.5, E31, G7, 13); w_b, the PROVISIONAL cutoff wait, is the one shared value BUILD V1_4 defines (section 3.2).

**V1.3** = V1.2 (FEED_SCOPE_ARCH_V1_2.md d3c470d4c7206e13, kept unchanged) with one change, tagged [V1.3]: COINLIST
follows the updated BUILD V1_3 shared contract 6 (SHARED_CONTRACTS_FOR_FEED_LIVE_V1_3.md 7d4c4eb985b6a79e): a stage column (RECORD_ONLY,
ROSTER, KEEP) replaces source; the feed records every row, the build and the live layer use only ROSTER and KEEP; ROSTER_<Monday>.csv
becomes a view generated from COINLIST; the writer's owner is ruling 7 for the owner (recommended LAYERS). Sections 2.1, E31, G7, D14, 13.

**V1.2** = V1.1 (FEED_SCOPE_ARCH_V1_1.md ab8c95e355f4f911, kept unchanged) plus the feed items of the external cross
review REVIEW_CROSS_SCOPE_V1_EXT_V1 (1dddc807ad0bd544). Each change is tagged [V1.2 Cnn] with the review's item number:
- C01: the feed's clocks are actual and never backdated; every marker carries written_at_ns; read_hour takes known_by_ns (AS_KNOWN) and
  labels an uncut FINAL read MODELLED, so a consumer that declares AS_KNOWN can refuse it (sections 3.2, 3.3, 3.4, E30, T42, kit row 6).
- C04: clock limits are strict ("over"); boundary fixtures at 50, just over 50, 250, just over 250 and 300 ms; the status goes unchanged
  to HEALTH_NOW, ALL_HEALTH_NOW and the live indicator (5.5, E29, T41). The feed side was already RED at 300 ms; LIVE E17 must say RED.
- C05: every <D> in feed markers is the SOURCE day; DAY_FINAL is raw terminal, not BUILT (section 3.4).
- C07: one coin list for all three tools, COINLIST_<Monday>.tsv with its .ok, published by the LAYERS roster task at Sunday 22:20Z; the
  feed only reads it (2.1, E31, T43, G7, D14, kit row 2).
- Codex B03: the build action of the FINAL markers points to BUILD's can_promote, never manifest only (3.4).
- Matches BUILD V1_3's shared contracts (SHARED_CONTRACTS_FOR_FEED_LIVE_V1_3.md 2d054821ee7d6924) items 1, 5, 6 and 7.
- Backlog done while here: read_node's short text says UNFILLABLE gives a typed NO_FILE, never waits (3.3). Backlog not done: the 60 s
  vs 120 s missing-health-file alert wording (LIVE and the watcher agree it when the watcher schema is written).

**V1.1** = V1 (FEED_SCOPE_ARCH_V1.md 76f3505da0c1ec13, kept unchanged) plus the feed items of the alignment review
ALIGN_REVIEW_FEED_BUILD_LIVE_V1 (941891339c88724d). Each change is tagged [V1.1 Bn] or [V1.1 Nn] with the review's item number:
- B4: an HL node hour (and a raw trade refill) reaches a TERMINAL state by D+1 18:00Z, so one lost node file never blocks a Binance day
  (sections 3.4, 4 R3 and R11, 5.6, 6, 8 E3, E4, E10, E11).
- B5: seal and FINAL markers per venue group (binance, hl, deribit) plus one all-venue marker; one name format for <H> and <D> (section 3.4).
- B8: the feed owns the clock limits (amber over 50 ms, red over 250 ms, as V1; LIVE V1_1 cites the same numbers); planned restarts only after
  every SEALED_<H-1> marker and between HH:20 and HH:50 (sections 4 R6, 5.5, 7.1, 8 E20); known_at of refilled rows defined (section 3.2).
- N1: kit rows 1 and 5 applied (sections 3.3, 7.2, 10). N2: one watcher reads the build's and the live layer's health files too (5.4).
  N3: speed budgets written before measuring (5.1). N4: a DOWNTIME across midnight (7.2). N5: how a new raw field is added (1.4).


Status: V1.7 for the internal diff-only close after the external feed review round 2 (no round 3). The TEST build (code_v17_test) is code; the running feed was not touched. V1.6 was the DRAFT for round 2 (V1.2 was the DRAFT for the external review (V1.1 was the DRAFT for the alignment review (with the hourly build and live layer documents), then the external team; V1.6 answers its round 1)). Document only: no code
was written and the running feed was not touched. Author: the feed-plan thread. Feed owner: LIVE4. Reviewer: LAB1. Tester: TEST1.

Builds on, and replaces as the design of record once signed:
- ARCH_FEED_V3 (LAB1, 22 Oct, signed by the owner 22 Oct 12:32 Berlin): the recorder design. Everything in it that is still true is kept.
- team/FEED/README.md, README_FEED_HL_V1.md, INTERFACE_FEED_V2.md, DESIGN_FEED_AB_SPLIT_V1.md, DRAFT_HL_AND_BUILD_INPUTS_V1.md.
- FEED_HEALTH_V3.
- The feed plan of today (claude.ai doc "Feed plan V1", 08:49Z health read), whose numbers are quoted here.

The owner's words this edition follows (26 Oct 09:13Z):
well, it needs a proper health monitor, maybe a live lag indicator and other health features ... Raw data storage, health monitoring,
stream read, how many connections per stream, how we can fill the missing trades if possible, how we are going to keep the feed stable,
how we are going to deal with downtime, lag". Earlier (22 Oct 11:11 Berlin): "very stable, never miss trades and log everything we want
24/7 with no interruptions and the minimum lag possible".

Paths: TP = ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics (the record root lives here). R = ${HOME_DIR}/dev/TradingPlatform_repo/
volat-agent/forensics (team/ code and docs). ROOT = TP/_feed_ssd/feed_v2.

---

## 0. One page for the owner

**What the feed is.** The only tool that talks to the exchanges. It writes down, exactly as sent, every message we need from Binance
futures, Hyperliquid and Deribit, with the time we received it. Nothing is computed in it. The hourly build and the live layer read it.

**Where it stands today (read 26 Oct 08:49Z).**
- Steady: no restart since 23 Oct 14:25Z; 88 of 88 hours sealed, 0 failed; RAM 532 MB (Binance) and 121 MB (Hyperliquid).
- Still losing raw trades: reported raw trade gaps (GAP marks, before any refill reconciliation, so not yet terminal unfillable totals)
  1.09 M ids on 23 Oct, 471 k on 24 Oct, 41 k on 25 Oct, 5.8 k on 26 Oct by 08:49Z [V1.6 B06].
- Missing: BONK and OP (in the 52-coin alarm universe and in the HL52 coin list, not in the roster); 3 Binance crowd ratios; the
  Hyperliquid node files that 43 of the 52 HL metrics need (last file 24 Oct 04:00Z, no daily lane).
- No health monitor beyond log files: the Mac clock offset is never measured, and nobody is alerted.

**What V1 changes, in eight lines.**
1. Coins: the 52-coin universe is a keep-list the weekly roster can never drop (adds BONK and OP now).
2. Hyperliquid: a second connection for HL trades, and a DAILY node-file lane (fills, positions, ledger) that feeds the 43 HL metrics.
3. Raw trades: the A and B copies in two processes (A/B split), plus a next-day refill from Binance's free daily trade files.
4. Binance: three more REST polls (top-trader account ratio, global account ratio, taker buy/sell ratio).
5. Health: one monitor process with a live lag indicator per stream (green, amber, red), a clock check, and alerts.
6. Downtime: every stop, planned or not, leaves a DOWNTIME record with what was lost and what was refilled.
7. Hours have two grades per venue: PROVISIONAL at seal (H+1:10) and FINAL after the refills, at the latest D+1 18:00Z, so the build and the live layer know what they read and nothing waits forever.
8. Storage: Mac SSD for the newest hours, SEAGATE8 as the raw archive of record (one copy, owner 25 Oct), named retention per tier.

**Decisions asked of the owner (section 11):** F1 our own Hyperliquid node later or not; F2 the HL node-file download (AWS transfer,
small cost); F3 where alerts go (board only, or also your phone); F4 a backup recorder in Tokyo (memory tokyo-server-sizing: about
165 dollars a month) now or after 2 clean weeks.

---

## 1. Scope (step 1: uses and levels; step 2: purpose)

### 1.1 Purpose
Answer one question: **what did each stream we need send, complete and proved, and when did we get it?** (ARCH_FEED_V3 design note,
kept.) A row is one exchange message, or one event inside a batched message, or one REST answer, or one row of a downloaded venue file.

### 1.2 Who uses it (readers) and at what level
| Reader | What it reads | Level it needs | Rule |
|---|---|---|---|
| Live layer (LIVE4, ARCH_LIVE_LAYER) | live segments through follow_declared, within seconds | LIVE: a row declared (flushed and fsynced) within 250 ms of receipt (p99), declare cadence 100 ms [V1.6 B04] | reads only declared batches; uses the completeness watermark (3.5) for completeness and freshness for age, never one for the other [V1.6 B05] |
| Hourly build (LAYERS, the build's own document) | sealed hours through read_hour (MODELLED) and replay_as_known (AS_KNOWN) [V1.6 B01] | PROVISIONAL at H+1:10, FINAL next day | builds an hour on HOUR_SEALED; on HOUR_FINAL promotes it if can_promote, else rebuilds it [V1.2 Codex B03] |
| HL metrics producers (HLLIQX, HLPOSM, HLPOSX, HLFLOWX, HLPX) | HL node files of the day, via the build | FINAL (node file hour GOOD with coverage proof, 5.6) | never read a node hour that is not GOOD; NO_FILE for UNFILLABLE [V1.6 B03] |
| Research tools (context, profile, pre-move, grader, decide, exit engine) | never the feed directly; lab_days built from it | FINAL only | unchanged: they read lab_days |
| Health monitor and UI | health, marks, HEALTH_NOW.json | LIVE | read only |
| DSK | sealed files, marks, manifests | after seal | copies to SEAGATE8, frees the SSD after a GOOD copy |

### 1.3 What it is NOT (kept from V3, extended)
- No derived value: no bar, no minute, no book rebuild inside the recorder (the reader's read_book25 is a reader function), no alarm,
  no outcome, no metric. The HL node-file lane downloads and checks files; it does not compute any HL metric.
- No trading, no keys, no account calls. Public data only.
- No research download lanes (Tardis backfills, the TradFi pulls): those are separate jobs that obey the feed's load gate.

### 1.4 Out of scope for V1 (named so nobody assumes them)
Binance spot, Bybit liquidations, Coinbase (V3 phases P1c and later); our own Hyperliquid node (F1); a Tokyo backup recorder (F4);
the TradFi perps (separate thread, Tardis). Each can be added later as one block plus its catalog rows.

**How a new raw field or stream is added (the feed side of the new-metric protocol) [V1.1 N5].**
1. Who asks: a metric card (BUILD 10, LIVE LV-M1) names a raw input the catalog does not have. The asking seat writes one line to
   LIVE4: venue, endpoint or channel, fields, rate, why.
2. LIVE4 answers within the same day: already recorded (catalog row), can be recorded (load estimate against section 2.3 limits), or
   cannot (no public source).
3. Build: one new block in feed_v2_blocks (never an edit of an old block), catalog regenerated (--check equal), tests first (parse
   exact, stamps, seal read-back, a mutant), the T16 load test rerun if the rate is above 10 messages a second.
4. Review LAB1; owner install in the restart window (7.1). The first sealed hour with the field is its start date; no history is
   invented. History before it comes from a download (Tardis, Binance daily files, node files) by the build's backfill, never by the feed.

---

## 2. Inputs (step 4, part 1): venues, streams, connections

### 2.1 Coins
- **Binance:** every row of the week's COINLIST (below) [V1.3]. Its content: the weekly roster (top 80 by market cap plus the kept list:
  84 today; ROSTER_<Monday>.csv becomes a view generated from COINLIST) UNION the **keep-list** = every coin of the 52-coin alarm universe (UNIVERSE_ALARMS_V1 13c4722a) and of the HL52 coin list. Today that adds
  BONK (1000BONKUSDT) and OP (OPUSDT). A keep-list coin leaves only by the owner's word (a KEEP_REMOVALS row) or a delisting.
- **Hyperliquid:** the Binance coin set mapped to HL names (1000PEPE -> kPEPE, 1000SHIB -> kSHIB, 1000BONK -> kBONK), intersected with
  HL's meta list (72 today, 74 with BONK and OP). Coins not on HL are logged once per start (12 today).
- **Liquidations (Binance !forceOrder@arr):** all symbols, as today.
- Every roster change is a ROSTER mark with its time. **Change from today:** the roster switch must not exit the process (today it exits
  and restarts: a few seconds lost every Monday 00:00Z). New coins are subscribed and old ones dropped in place (requirement R12).
- **One coin list for all three tools [V1.2 C07; V1.3; BUILD V1_3 shared contract 6].** Publisher: the weekly roster task
  (roster_rule_v2), moved to Sunday 22:20Z; who owns the writer is ruling 7 for the owner (recommended LAYERS). File: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/knowledge/roster/
  COINLIST_<Monday YYYYMMDD>.tsv, committed by COINLIST_<Monday>.ok holding its sha16; effective Monday 00:00:00Z exactly. Columns: coin,
  binance_symbol, hl_name, stage, first_week. stage is one of:
  - RECORD_ONLY: 8 or 9 weeks in the top 80; recorded by the feed only, never used by the build or the live layer;
  - ROSTER: in the weekly roster; recorded and used;
  - KEEP: the keep-list of this section (52-coin universe plus HL52 coins); recorded and used even when the roster drops it.
  The feed records every row whatever its stage; the build and the live layer use only ROSTER and KEEP rows. ROSTER_<Monday>.csv is a
  view generated from COINLIST by the same writer; no tool reads it for the coin set.
  - The feed, the hourly build and the live layer read only this file. The feed switches its subscriptions from it at the effective time
    (R12) and stamps its sha16 on the ROSTER mark, so the three coin sets can be compared by hash. A file without its .ok, or whose
    sha16 differs from the .ok, does not exist for anyone.
  - **The .ok carries the clocks [V1.6 B08].** COINLIST_<Monday>.ok holds three fields: sha16 of the TSV, committed_at_ns (wall time taken
    just before the atomic rename that publishes the .ok) and effective_from_utc. effective_from_utc = Monday 00:00:00Z when committed_at
    is at or before it, else the first 00:00:00Z after committed_at (a commit at Monday 23:59:59 is effective Tuesday 00:00; at Tuesday
    00:00:01, Wednesday 00:00). Every reader recomputes effective_from_utc from committed_at_ns and refuses the list if the two differ.
    File times (mtime) are never used.
  - **Which list governs at time t (restart-proof) [V1.6 B08].** Among the admitted lists, the one with the latest effective_from_utc at or
    before t. A reader that starts late, or restarts, reaches the same answer from the files alone.
  - **One shared admission, admit_coinlist(path) in feed_v2_read, imported by the build and the live layer [V1.6 B08].** A list is admitted
    only if: the .ok checks (sha16, the effective rule); the columns are exactly coin, binance_symbol, hl_name, stage, first_week; stage is
    RECORD_ONLY, ROSTER or KEEP; no coin, no binance_symbol and no non-empty hl_name appears twice; every coin of the pinned keep-list file
    (its sha16 in the .ok's writer settings) is present with stage KEEP, unless a row in KEEP_REMOVALS.tsv names it with the owner's word and
    date; the recording load fits the venue limits of 2.3 (streams per connection, HL subscriptions) for ALL rows, RECORD_ONLY included.
    A list that fails is treated as uncommitted: the previous admitted list stays, COINLIST alert RED, refused before any subscription
    change. Load is sized from the actual admitted list; 86 Binance and 74 HL coins are today's planning numbers, not an upper bound.
  - **First start with no admitted list ever [V1.6 B08].** The feed records the pinned keep-list only (stage KEEP) and raises COINLIST RED;
    the build and the live layer refuse with COINLIST_MISSING (no population is guessed).
  - Late, missing or uncommitted at Monday 00:00Z: all three keep the previous week's list and go AMBER (COINLIST alert). Never a partial
    list. A late list takes effect at its effective_from_utc (the next 00:00Z after its committed_at_ns), for the feed, the build and the
    live layer together (BUILD E44), announced by a ROSTER mark with the new sha16 [V1.4 K5, V1.6 B08].
  - A coin stops only when it leaves the effective COINLIST, so a keep-list coin the roster drops stays (stage KEEP). A coin moving
    between stages keeps being recorded with no gap. HL rows follow
    hl_name (empty when not on HL).

### 2.2 Streams: what we record, connections per stream (now -> V1)
"A/B" = two connections carrying the same data; the first arrival is kept (dedupe key). In V1 the A copy runs in process FEED-A and the B
copy in process FEED-B (the A/B split), so one stalled process does not lose both copies.

| # | Venue, stream | How | Connections now | Connections V1 | Can a lost row be fetched again? | Status V1 |
|---|---|---|---|---|---|---|
| S1 | Binance aggTrade | websocket | 5 groups x A/B = 10 (AGG1A..AGG5B), one process | 10, A in FEED-A, B in FEED-B | yes: REST aggTrades by id, last 48 h | kept |
| S2 | Binance trade (raw) | websocket | 5 x A/B = 10 (TRD1A..TRD5B), one process | 10, split A/B | REST needs a key (refused); **next-day Binance daily trade files** | refill added (section 6) |
| S3 | Binance forceOrder (all symbols) | websocket | A/B = 2 (FORCEA, FORCEB) | 2, split A/B | no (and the stream itself is at most 1 per symbol per second) | kept; stated as a lower bound |
| S4 | Binance bookTicker | websocket | 7 single (BOOK1..7) | 7 single | no; may be shed under load | kept |
| S5 | Binance depth 100 ms diffs + REST snapshots | websocket + REST | 9 single chains (DEP1..9) | 9 single, REST resync | snapshot on a broken chain (RESYNC mark) | kept |
| S6 | Binance markPrice 1 s | websocket | 2 (MARK1, MARK2) | 2 | no | kept |
| S7 | Binance ticker 24 h | websocket | 1 (TICK1) | 1 | no | kept |
| S8 | Binance kline 1m | websocket | 2 (KL1, KL2) | 2 | yes: REST klines | kept |
| S9 | Binance open interest | REST poll | every 30 s, 84 coins | every 30 s, 86 coins | REST openInterestHist (5 min grain, 30 days) as a check only | kept |
| S10 | Binance topLongShortPositionRatio | REST poll | every 5 min | every 5 min | yes: endpoint keeps 30 days | kept |
| S11 | Binance topLongShortAccountRatio | REST poll | none | every 5 min, only if the public-access check passes (B10 below) | yes: 30 days | **NEW, conditional** [V1.6 B10] |
| S12 | Binance globalLongShortAccountRatio | REST poll | none | every 5 min, same condition | yes: 30 days | **NEW, conditional** [V1.6 B10] |
| S13 | Binance takerlongshortRatio | REST poll | none | every 5 min, same condition | yes: 30 days | **NEW, conditional** [V1.6 B10] |
| S14 | Deribit DVOL | websocket | 1 (DVOL) | 1, plus a next-day REST fill of 1 s OHLC candles as its own source (6) | REST gives OHLC candles, not the lost ticks | fill added, different meaning [V1.6 B10] |
| S15 | Hyperliquid trades | websocket | 1 (with ctx and book) | **2**: HL-A (trades, ctx, book), HL-B (trades only) | not live; next-day check and fill from node fills | **B added** |
| S16 | Hyperliquid activeAssetCtx | websocket | 1 | 1 (HL-A) | no | kept |
| S17 | Hyperliquid l2Book (20 levels) | websocket | 1 | 1 (HL-A) | no | kept |
| S18 | Hyperliquid node files: node_fills_by_block, misc_events_by_block (positions in the hourly funding events, ledger events) | daily download, S3 | none (one-off download 23-24 Oct) | **daily lane** (section 5.6) | it IS the fill | **NEW** |
| S19 | Binance daily trade files (data.binance.vision futures/um/daily/trades) | next-day download, only for coins and hours with raw trade holes | none | **refill lane** (section 6) | it IS the fill | **NEW** |

**Public access of S11 to S13 [V1.6 B10].** Binance's current documentation lists an API-key header for topLongShortAccountRatio, while
S10 (topLongShortPositionRatio) is polled today without a key. Before D5 is built, LIVE4 makes one anonymous call to each of S11, S12 and
S13 and records the HTTP answer in the catalog. An endpoint that refuses without a key is NOT_AVAILABLE (named coverage gap in the
catalog and the daily report); no key is ever added (scope 1.3).

Load of the additions (opinion, to measure in T16): S11-S13 add 86 x 3 calls every 5 min, about 52 calls a minute, against a REST budget
of 2,400 weight a minute that peaked at 1,280 used (health 08:48Z). HL-B adds 74 subscriptions (HL limit: 1,000 per IP; HL-A uses 222)
and one connection (limit 10 per IP).

### 2.3 Venue limits the design stays inside (kept from V3 s5.4)
Binance: a connection lives 24 h; 10 incoming messages a second; 1,024 streams per connection; REST 2,400 weight a minute per IP.
Hyperliquid: 10 websocket connections, 1,000 subscriptions, 2,000 messages a minute SENT TO HL per IP (our subscribe and ping messages,
not the market data we receive), 30 new websocket connections a minute; REST 1,200 weight a minute [V1.6 B06]. Pacing: on reconnect
subscriptions are re-sent at most 20 messages a second; at most 10 connection attempts a minute per process.
Binance futures/data endpoints (S10-S13) keep 30 days only.

---

## 3. Outputs (step 4, part 2): what the feed hands to others

### 3.1 Storage tiers (raw data storage)
| Tier | Where | What | Kept | Written by | Freed by |
|---|---|---|---|---|---|
| LIVE | ROOT/live/hour=<H>/<stream>.<role>.r<k>.arrow + .fsync.tsv | every row, with raw payload bytes, Arrow IPC, batch 100 ms, each batch with new rows fsynced and then declared (declare cadence 100 ms) [V1.6 B04] | 12 h on the SSD (owner yes 25 Oct), until the SEAGATE8 copy is GOOD | FEED-A, FEED-B, FEED-HL | DSK purge, after a GOOD copy |
| SEALED | ROOT/sealed/day=<D>/<stream>/hour=<HH>.parquet (+ .late, + .refill) + MANIFEST.tsv + HOUR markers | one Parquet per stream-hour, zstd, sorted (symbol, exchange time, id, arrival) | on the SSD until the day is DAY_FINAL and BUILT; then archived | the sealer (and the refill lane for .refill files) | DSK, after the day tar on SEAGATE8 is GOOD |
| ARCHIVE | /Volumes/SEAGATE8/volat_archive/feed_v2/ (sealed day tars, live hour tars) | the raw record of record | forever | DSK | never |
| HL NODE | /Volumes/SEAGATE8/volat_archive/hl_node_data/<kind>/<YYYYMMDD>/<H>.lz4 + DAY_CHECK_<D>.json | node files as downloaded, never changed | forever | the HL node lane | never |
| REFILL SOURCE | /Volumes/SEAGATE8/volat_archive/binance_vision_trades/<SYM>/<SYM>-trades-<D>.zip + CHECKSUM | Binance's daily trade files used for a refill | forever | the refill lane | never |
| STATE | ROOT/state, ROOT/health, ROOT/marks, ROOT/downtime | ids, health lines, marks, downtime records | 90 days on the SSD, then archive | each process | DSK |

Sizes measured on 25 Oct: a sealed day is about 8 GB (depth 3.9 GB, bookTicker 2.3 GB, trade 0.43 GB, aggTrade 0.29 GB, HL 0.42 GB);
live hours about 2.7 GB each. HL node files: about 0.5 GB of fills and 0.2 GB of misc events a day (from the 28 Feb 2026 manifests).
The Mac keeps at most 12 live hours (about 32 GB) plus the open and unbuilt sealed days (about 8 GB each).

Rule kept from V3: append only. A sealed file is never rewritten. A late row goes to hour=<HH>.late.parquet; a refill goes to
hour=<HH>.refill.parquet. Repeated arrivals for one hour get numbered immutable parts (.late.<n>, .refill.<n>), never an append to an
existing part. The reader merges them; every row says where it came from (src) [V1.6 B02].

### 3.2 Row fields (kept from V3 s4, one addition)
Exact decimals (mantissa int64 + power of ten int8), exchange times as sent, recv_wall_ns and recv_mono_ns, conn, frame_seq,
other_recv_mono_ns, arrival_seq, write_wall_ns, src, req_sent_ns and used_weight on REST rows, raw bytes in live segments.
**Added:** `role` (A, B, HL-A, HL-B, REST, REFILL) and `src` values `vision_refill` (S19 rows) and `node_check` (HL trades confirmed by
node fills). **Clocks of a row [V1.1 B8].** Every row has three times, never mixed:
- the exchange time (as sent; the sealer files rows by it, as Tardis's files do);
- recv_wall_ns: our live receive time. Null on .refill rows (src vision_refill, node_check, dvol_rest_ohlc, ratio_hist, kline_rest_fill):
  they were never seen live [V1.6 B05];
- **first_declared_ns (NEW column) [V1.6 B05]:** the declaration time (fsync line) of the first declared copy of the row across A and B;
- **feed_known_ns (NEW column):** when the row became usable in our record. Live rows (A, B, HL-A, HL-B and REST-role rows written to live
  segments, aggTrade rest_fill included): feed_known_ns = first_declared_ns, not the receive time, because a received row that is not yet
  declared cannot be read by anyone [V1.6 B05]. Rows of .refill parts (FINAL-only sources, 3.3): the time the refill lane read and checked
  the source file, and these rows are never eligible for live, PROVISIONAL or RECONSTRUCT reads.
**Canonical A/B merge, one function (merge_key) used by follow_declared, the sealer and read_hour [V1.6 B05, V1.7 B05].** One row per
dedupe key. The row is the FIRST DECLARED copy, unchanged: its payload, its own recv_wall_ns, first_declared_ns = its declaration
(= feed_known_ns) and role_first_declared. Nothing in that row depends on a copy not yet declared, so live and replay give the same row
(copies of one key are byte-equal by the dedupe rule; a difference is a DUP_CONFLICT mark). Later-known AUDIT metadata sits in separate
columns: min_recv_wall_ns_audit (the earliest receipt over all copies), role_first_received_audit, and audit_known_ns (the declaration of
the last copy, the time the audit value became known; NEVER while a copy is undeclared). A RECONSTRUCT read at a cutoff returns the audit
columns only where audit_known_ns <= the cutoff. follow_declared emits a key at its first declaration and never again, and never revises
an emitted row; a copy that is received first but stalled before declaration never invents an earlier availability.
What this means for readers: a PROVISIONAL hour holds only rows with feed_known_ns at or before its seal. A FINAL hour may hold rows
known a day later; it is "as complete as the exchanges later published", never "as known live". The live layer never claims to equal
FINAL, only PROVISIONAL. The feed puts in every hour's MANIFEST row, per stream, the count of late, rest_fill and refill rows, so the
build can stamp them per part.

**Availability, never backdated [V1.2 C01; V1.6 B01, R2-02; shared contracts V1_5 item 1].** feed_known_ns is the actual time a row
became usable and is never rewritten, in FINAL hours too. Every marker of section 3.4 carries written_at_ns, the actual time it was written,
and that time is never moved. Stored hours are read in exactly one of three named modes:
- **RECONSTRUCT(cutoff_ns)** (PROVISIONAL values of the hourly build, the live layer's replay of a stored hour, the tie): admits the
  hour's committed PROVISIONAL artifact as it is NOW (SEALED marker present, MANIFEST and file sha16 verified; the marker's true
  written_at_ns is returned in the header), then returns only rows with feed_known_ns <= cutoff_ns from the main and .late parts. Rows of
  .refill parts are never returned. Metadata (marks, DOWNTIME rows, gap reasons) is filtered the same way by its known_at_ns. The build
  calls it with cutoff_ns = t + w, w from the build's wait_for(stream, hour, step_t). A missing seal answers NOT_SEALED and a failed or
  changed seal raises FeedIntegrityError: the whole artifact is refused, never partly read; an unfinished live hour is never read here.
  Rows known after the cutoff and up to the seal are the build's LATE_BEFORE_SEAL corrections.
- **GRADE_KNOWN_AT(known_by_ns)** (a caller asking whether a grade itself existed at a past time): answers the grade only if its marker's
  written_at_ns <= known_by_ns, else NOT_KNOWN_AT. It is never used to rebuild an earlier live step.
- **MODELLED** (the corrected historical record, the meaning lab_days has had with Tardis files): grade FINAL, no cutoff, all parts. The
  result header says clock_mode = MODELLED and gives, per stream and coin, the max feed_known_ns of the rows returned, so the build can
  compute avail_ns and its retro flag (retro = avail_ns > t + w, the build's one predicate). It is a different label, never a late
  timestamp renamed to an earlier cutoff.
The one admission function (the build's) refuses MODELLED parts and retro values to every consumer that declares AS_KNOWN.
**Missing values [V1.6 R2-03 feed side; shared contracts V1_5 item 1].** Every gap record (GAP, RESYNC, RECONNECT marks, DOWNTIME rows) keeps
its own known_at_ns. A diagnosis is visible to a RECONSTRUCT read only when its known_at_ns <= the cutoff; a diagnosis found later (for
example a DOWNTIME row written at 10:06 for a stop that began at 10:01) is later-known metadata with its own known_at_ns, never attached at
an earlier cutoff. The feed never writes a live row for a time a process was down.

### 3.3 The reader (one reader, as today)
`team/FEED/code/feed_v2_read.py` stays the only way to read the record:
- `follow_declared(root, stream, roles)`: the live layer's reader; merges A and B by merge_key (3.2): each key once, at its first
  declaration, with both clocks [V1.6 B05].
- `read_live_hour(root, hour, stream)`, `read_sealed(root, day, stream, coins, columns, with_late=True, with_refill=True)`.
- **The one signature [V1.7 N01]:** `read_hour(root, hour, stream, coins=None, columns=None, mode='RECONSTRUCT', cutoff_ns=None,
  grade=None, window=None)`. Section 3.2 gives each mode's meaning; the grade selector and results are exact:
  - mode RECONSTRUCT: cutoff_ns required; grade None or PROVISIONAL (grade FINAL raises ValueError: FINAL is never cut); rows with
    feed_known_ns <= cutoff_ns, no .refill parts; NOT_SEALED if no seal; FeedIntegrityError if the seal fails.
  - mode GRADE_KNOWN_AT: cutoff_ns required; grade None returns the best grade whose marker written_at_ns <= cutoff_ns (FINAL,
    PROVISIONAL or NOT_KNOWN_AT); grade G returns G if G (or better) was known by then, else NOT_KNOWN_AT. No rows.
  - mode MODELLED: no cutoff; grade PROVISIONAL (default) reads the sealed main, .late and .refill parts; grade FINAL reads exactly the
    files of the HOUR_FINAL snapshot (each sha16 checked; a mismatch raises FeedIntegrityError), or answers NOT_FINAL before it exists.
  - window = (first_day, last_day), the caller's source days: the reader opens no path of a day outside it. An hour outside answers
    OUTSIDE_WINDOW; hours 22 and 23 whose late parts sit in the next day's MANIFEST answer OUTSIDE_WINDOW when that day is after
    last_day [V1.7 B09].
  - The clock is feed_known_ns = first_declared_ns (3.2): a row received at 6 and declared at 11 is NOT returned at cutoff 10; one
    declared at exactly 10 is. BUILD F5 and F5b, BUILD's FINAL call (grade='FINAL', mode MODELLED) and SHARED item 1 cite this text.
- **FINAL-only sources [V1.6 B05].** .refill parts (src vision_refill, node_check, dvol_rest_ohlc, ratio_hist, kline_rest_fill) are read
  only by MODELLED, whatever time their source became available, before the seal or after it.
- `read_book25(root, day, coins)`: book_snapshot_25 at Tardis's cadence from depth + snapshots (built, LAB1 PASS 23 Oct).
- **NEW** `read_node(root_hl, day, kind, hours)`: HL node files through one parser. A GOOD hour (with coverage proof, 5.6) returns its
  rows; an UNFILLABLE hour returns the typed NO_FILE with its reason (an empty answer, never a payload and never waiting); a not yet
  terminal hour returns NOT_TERMINAL, and the build's entry refuses to compute on it [V1.6 B03].

**Absent vs corrupt (kit row 1) [V1.1 N1].** Every reader decides "not there" from the MANIFEST and the markers only, never by catching
an exception:
- an hour with no SEALED marker and no MANIFEST row is NOT_SEALED (a typed answer, not an error);
- an hour the MANIFEST lists whose file is missing, has a different sha16, or fails to decode raises FeedIntegrityError (never NOT_SEALED);
- a node hour UNFILLABLE in DAY_CHECK is a typed NO_FILE with its reason; a node hour DAY_CHECK calls GOOD whose file then fails to decode
  or hash raises FeedIntegrityError; a DAY_CHECK file that does not parse raises FeedIntegrityError.

### 3.4 Markers: the contract with the hourly build [V1.1 B4, B5]
**Name formats, the same in all three documents:** <H> = YYYYMMDDHH, the UTC EXCHANGE hour (the hour the sealer files rows by);
<D> = YYYYMMDD, the UTC day. Every new file uses them (DOWNTIME_<D>.tsv too). The existing marks_<YYYY-MM-DD>.tsv and
health_<YYYY-MM-DD>.jsonl names stay as they are (renaming running files is not worth a restart); the reader maps them.
**Venue groups:** binance (S1-S13), hl (S15-S17 live, S18 node files), deribit (S14). All markers live in ROOT/sealed/day=<D>/.

| Marker | Written when | Means | Build action |
|---|---|---|---|
| SEALED_<H>.<venue>.ok (NEW, per venue group) | every stream of that venue group for hour H sealed and read back equal (about H+1:10) | hour H of that venue is PROVISIONAL: complete as far as the live feed goes | build the codes of hour H that read only that venue |
| SEALED_<H>.ok (exists today) | all three venue markers of H written | hour H is PROVISIONAL for every venue | build every code of hour H |
| HOUR_FINAL_<H>.<venue>.ok (NEW) | SEALED_<H>.<venue>.ok is valid (present, verified) AND every input of that venue in the FINAL_INPUTS registry below is in a terminal state for H [V1.6 B02] | that venue's hour H will not change any more | promote the PROVISIONAL part only when BUILD's can_promote is true (equal FINAL manifest AND equal full run identity AND no LATE_BEFORE_SEAL rows in the hour); otherwise rebuild that venue's codes of H. Never manifest only [V1.2 Codex B03] |
| HOUR_FINAL_<H>.ok (NEW) | all three venue FINAL markers of H written (it waits for each venue) | hour H will not change | as above (can_promote) |
| DAY_FINAL_<D>.<venue>.ok and DAY_FINAL_<D>.ok (NEW) | 24 HOUR_FINAL markers of D for that venue (or all venues), the day MANIFEST written | the day is complete for that venue (or all) | close the day; DSK may archive after DAY_FINAL_<D>.ok and BUILT |
| DOWNTIME record (NEW, section 7) | every stop | which streams and coins lost which interval, and what was refilled | the build marks the affected cells NOT KNOWN, never 0 |

**FINAL_INPUTS: every input that can change a venue hour, its terminal states and its deadline [V1.6 B02].** One registry
(settings file FINAL_INPUTS_V2.tsv 1c440c0b7ff995cb, pinned; the code reads it, never a private list) [V1.7 B02]. An input is terminal when it is DONE (nothing
missing, or every missing item filled) or UNFILLABLE with one of its listed reasons. At the deadline, source day D+1 18:00Z
(final_deadline_utc), every input of day D still open becomes UNFILLABLE with its deadline reason.
| Venue | Input | Done when | UNFILLABLE reasons (deadline reason last) |
|---|---|---|---|
| all | valid seal of H (prerequisite, never deadlined) | SEALED_<H>.<venue>.ok present and verified | none: without a valid seal of H there is no FINAL, at the deadline too (FINAL alert RED, SEAL FAILED) |
| all | late-rows window | the seal of H+2 is done and verified | late_window_deadline: still open at D+1 18:00Z (for example the H+2 seal failed). The verified snapshot of H is frozen with the unresolved late coverage named in the daily report; rows that arrive later are LATE_SOURCE [V1.7 B02] |
| binance | aggTrade holes (S1) | every GAP id filled by REST (rest_fill) | agg_rest_refused (REST says the id is gone), agg_deadline |
| binance | raw trade holes (S2) | every GAP id found in the Binance daily file (vision_refill) | vision_missing (file lacks the ids), vision_late (deadline, file not published) |
| binance | kline minutes (S8) | every missing minute fetched by REST klines | rest_missing (REST does not return it), kline_deadline |
| binance | ratio points (S10 to S13, 5 min) | every missing 5-minute point fetched from the 30-day history endpoint | rest_missing, ratio_deadline; NOT_AVAILABLE streams (2.2) are not inputs |
| hl | node fills and misc events (S18), which also carry the HL trade cross-check (R16) | the hour is GOOD with coverage proof (5.6) | node_missing, node_partial, node_corrupt, node_unproven (deadline: coverage never proved) |
| deribit | DVOL seconds missed live (S14) | 1 s OHLC candles fetched for every missed second (6) | rest_missing, dvol_deadline |
Not inputs (they never change a sealed hour): the OI 5-minute history check (a check only), bookTicker, markPrice, ticker, depth between a
break and its snapshot, HL ctx and book (missing intervals are named by DOWNTIME and marks).
- the 43 node metrics of an UNFILLABLE node hour are NO_FILE (BUILD 6.6); every other code of that hour is FINAL.
**FINAL is a snapshot and never changes [V1.6 B02].** HOUR_FINAL_<H>.<venue>.ok carries the sha16 of a manifest snapshot listing every
part (main, .late.<n>, .refill.<n>) with its sha16. Anything that arrives for H after that marker (a late live row, a refill, a source
published after its UNFILLABLE) is archived as its own part, logged as LATE_SOURCE in the daily report, and never enters the FINAL
snapshot or its digest. Applying it needs a new day version by the owner's word.
**hour_grade(root, hour)** returns the grade per venue group ({binance, hl, deribit} -> NOT_SEALED, PROVISIONAL or FINAL) plus the
all-venue grade, so Binance codes can go FINAL before HL.

Every marker carries the MANIFEST sha16 of what it covers, so the build can bind its run identity to exact inputs (kit R4, R11), and
written_at_ns, the actual time it was written (3.2) [V1.2 C01].
**Source day only [V1.2 C05].** Every <D> and <H> in a feed marker is the SOURCE day or hour whose exchange rows the files hold. Source day
X is terminal at the latest at X+1 18:00Z. DAY_FINAL_<X> means "raw inputs terminal", not "built": the build's BUILT mark, the normals pack
and the live layer's adoption are later, separate milestones the feed does not write and nobody may infer from the deadline (BUILD V1_3 shared contract 5: BUILT_X within 3 h after DAY_FINAL_X). Example:
source day 20261201 has DAY_FINAL_20261201 by 20261202 18:00Z at the latest; a normals pack applied on 20261202 is another document's.

### 3.5 The contract with the live layer
- The live layer reads only declared batches (follow_declared), A and B merged by the reader, never by itself.
- **Two different things, never one for the other [V1.6 B05].**
  - **Completeness watermark** per stream (and per role), computed by the canonical reader (the existing oldest-held cap): W = the
    smallest of (a) the newest receive time that is declared on every live role of the stream, and (b) the receive time of the oldest
    row received but not yet declared, minus 1 ns. For a stream that can be quiet, W also advances with heartbeats: each connection
    declares a heartbeat line (last frame or ping received, declared like a batch) every second, and W may move up to the heartbeat's
    receive time when nothing is held. Every row with receive time <= W is declared. A live value whose window end is after W is STALE.
  - **Freshness** = now minus the newest declared row's receive time: how old the newest data is. It says nothing about completeness.
- FINAL-only sources (.refill parts) never reach the live layer, even when their source is published before the seal.
- **Day transition:** live files are filed by RECEIVE hour, sealed files by EXCHANGE hour (V3 s5.9). The live layer never reads a sealed
  file for today; at 00:00Z it keeps following the same live files. A row with exchange time 23:59:59.9 received at 00:00:00.3 is in
  live hour 00 and sealed day D (V3 T25). The live layer's own day roll is its document's job; the feed promises only that no row is
  lost or doubled across the hour and day edges.
- **Restarts:** after any feed restart, the live layer finds the new part (r<k+1>) by the reader; a DOWNTIME record tells it which
  interval to mark NOT KNOWN.

---

## 4. Requirements (step 5), testable
Kept from ARCH_FEED_V3 s2: R1 back within 10 s after any stop; R2 a drop of N s loses at most N s and the trade part is filled; R4 every
field as sent; R5a visible within 250 ms p99; R5b durable within 1.1 s p99; R7 (restated below);
R8 bounded memory, no day in memory; R9 the same seal gives the same sha16. Changed or new:
- **R5a and R5b, one event [V1.6 B04]:** a row is visible when it is declared, and it is declared only after its batch is flushed AND
  fsynced. Declare cadence 100 ms (each file with new rows is fsynced at each 100 ms batch end). R5a: declare lag (first_declared_ns
  minus recv_wall_ns) p99 within 250 ms, measured per stream including queues, scheduling and disk. R5b: durable is the same event, so
  also 250 ms p99. Measured in T16/T17 against these fixed numbers; a miss is reported and goes to the owner (more fsync cost or a
  slower target), never relabelled.
- **R7, power cut [V1.7 N02]:** a crash of the process loses 0 declared batches; a power cut keeps every batch whose declaration (its
  fsync line) completed before the cut and loses every row not yet covered by one: rows still queued, the open batch, and closed
  batches whose fsync had not completed. There is no hard bound on the age of a lost row: 250 ms p99 is a measured percentile, not a
  maximum (a row received at 1 ms in a batch closed at 100 ms whose fsync ends at 150 ms is lost by a cut at 149 ms, aged 148 ms). A hard
  bound would need its own mechanism and a maximum-latency test; none is promised in V1.

| Id | Requirement | Measured by |
|---|---|---|
| R3 (changed) | Every input of FINAL_INPUTS (3.4) for an hour reaches a terminal state by the deadline: every aggTrade id present or UNFILLABLE (agg_rest_refused, agg_deadline); every raw trade id present after the next-day refill or UNFILLABLE (vision_missing, vision_late); kline minutes, ratio points and DVOL seconds likewise [V1.1 B4, V1.6 B02]. Unfilled raw ids per day after refill: 0 is the target; above 0 names each hole. | marks + refill report |
| R6 (made real) | Clock: the NTP offset to two servers is measured every minute and written in every health line; amber above 50 ms, red above 250 ms. The feed owns these limits; the build and the live layer read the offset and its status from HEALTH_NOW.json and never measure it themselves [V1.1 B8]. Lag numbers are reported both raw and with the offset taken out. | health line field ntp_offset_ms (today always empty) |
| R10 (new) | Coverage: every keep-list coin is recorded on Binance and, where listed, on HL, every hour. | T24 extended |
| R11 (new) | HL node lane: each day's node fills and misc events are downloaded and each hour checked for decode, sha16 and COVERAGE PROOF (5.6: the next hour's file exists; block heights continuous inside the hour and across both edges on the spine kind; every other kind holds exactly the spine's heights [V1.7 B03]) by D+1 12:00Z; an hour without the proof is retried until D+1 18:00Z, then UNFILLABLE with its reason, so the hour reaches FINAL (43 node metrics NO_FILE for it, every other code FINAL) [V1.1 B4, V1.6 B03]. | DAY_CHECK_<D>.json |
| R12 (new) | A roster change adds and drops coins without stopping the process; no DOWNTIME at the Monday switch. | T24 + a planted roster file |
| R13 (new) | Health monitor: a separate process writes HEALTH_NOW.json every 5 s; every alert of section 5.5 changes status within 60 s after its condition, including its dwell, is met, and recovers within 60 s after the condition has been clear for its recovery time [V1.6 B06]. | planted faults T28-T33 |
| R14 (new) | A/B independence: stopping FEED-A for 60 s (SIGSTOP) leaves no raw trade, aggTrade or liquidation hole (B covered it). | DESIGN_FEED_AB_SPLIT_V1 smoke |
| R15 (new) | Downtime record: every stop of any feed process writes one DOWNTIME row (start, end, streams, coins, cause, planned or not, rows refilled after). | T1, T2, T10 extended |
| R16 (new) | HL cross-check: each day, HL trades recorded live vs node fills by trade id; missing ids listed and filled from the node file as src=node_check rows in the .refill file. | daily HL check |
| R17 (new) | Load: at 3x the busiest hour, queues do not grow, declare lag p99 stays inside R5a and receive lag inside its stream row (5.4), with the two processes, the 100 ms fsync cadence, the RECV_P99 histograms and the new polls running (T16) [V1.6 B04]. | T16 |

---

## 5. Architecture (step 3: definition)

### 5.1 Processes
| Process | Does | Supervisor | Priority | RAM ceiling (exit cleanly above) |
|---|---|---|---|---|
| FEED-A (com.volat.feed_v2, exists) | all single connections + the A half of S1, S2, S3; the REST lane (one weight budget); the hourly sealer child | launchd KeepAlive | ProcessType Interactive, nice 0 | 1 GB (today 532 MB) |
| FEED-B (com.volat.feed_v2_b, new) | the B half of S1, S2, S3 only | launchd KeepAlive | Interactive, nice 0 | 400 MB |
| FEED-HL (com.volat.feed_hl, exists) | HL-A and HL-B connections | launchd KeepAlive | Interactive, nice 0 | 400 MB (today 121 MB) |
| HEALTH (new) | reads health, marks, fsync logs, seal markers and the clock; writes HEALTH_NOW.json and alerts; never touches a socket | launchd KeepAlive | nice 5 | 100 MB |
| HL-NODE lane (new) | daily download and check of HL node files | launchd calendar job, 02:30Z daily + hourly retry until GOOD | nice 10, bandwidth cap, obeys BACKFILL_GATE | 300 MB |
| REFILL lane (new) | next-day raw trade refill from Binance daily files; DVOL REST fill; the 3 ratio endpoints' 30-day check | launchd calendar job, 03:00Z daily + retry | nice 10, bandwidth cap, obeys the gate | 1 GB |
| Gatekeeper (exists, feed_gatekeeper_v4) | pauses research downloads when the feed's lag rises (BACKFILL_GATE.txt, HL_DOWNLOAD_GATE.txt) | launchd | nice 5 | 100 MB |

One lock per process (flock): a second start exits 0 with `already running` (kept). Each process has its own health and marks files;
the HEALTH process merges them.

**Speed budgets, written before any measurement (kit R15) [V1.1 N3].** Measured later at normal disk priority, nice as in the table, by
phase; a miss is reported, never relaxed afterwards.
| Process | Budget (CPU, time) | Stop and look at |
|---|---|---|
| FEED-A | at most 1 core on average in the busiest hour of a normal day | 1.5 cores |
| FEED-B | at most 0.3 core | 0.5 core |
| FEED-HL | at most 0.2 core | 0.4 core |
| HEALTH | at most 5% of one core; each 5 s cycle under 0.5 s | cycle over 2 s |
| HL-NODE lane | one day (2 kinds x 24 files) downloaded and checked in under 30 minutes at the bandwidth cap; at most 1 core while checking | 60 minutes |
| REFILL lane | one day's raw trade refill (only coins with holes) in under 20 minutes; at most 2 cores | 45 minutes |
| sealer (child of FEED-A) | all streams of one hour sealed in under 8 minutes (today about 1 to 2 minutes after H+1:01) | 15 minutes |

### 5.2 Why this split
- A stall of one process (GIL, disk, a tree walk) no longer cuts both copies (23 Oct 12:11Z: TRD1A and TRD1B cut together, 5,881 ids
  lost; 24 Oct 14:16Z and 15:17Z drop bursts, 470,997 ids).
- HL stays apart from Binance (a HL fault never touches Binance).
- The downloads that refill and check run outside the recorders, at low priority, behind the gate.
- What the split does not buy: a whole-Mac stall or a home-line outage hits every process. That is covered by the next-day refills
  (trades) and, if the owner wants it, by a backup recorder in Tokyo (F4).

### 5.3 Reading the streams (kept from V3, with the fixes found since)
- Receivers: threads with the old recorder's stdlib websocket client (LAB1 10:53:32Z), one reader thread per connection, a bounded
  queue per stream, one writer per file.
- Rotation every 23 h with 60 s overlap, staggered 20 s per connection (exists). A connection silent 10 s is replaced (HL 60 s, its
  streams are quiet; the FORCE connections 120 s, the signed max(silent_s, silent_s_sparse), which is also forceOrder's liveness
  window in 5.4 [V1.7 B06]).
- Dedupe keys (V3 s5.3, kept); the A/B merge moves to the read side (DESIGN_FEED_AB_SPLIT_V1 s2): FEED-B writes <stream>.b.r<k>.arrow,
  the reader and the sealer merge with the one function merge_key (3.2): each key once, as its first declared copy; the earliest
  receipt over all copies is later-known audit metadata [V1.6 B05, V1.7 B05].
- Id proof: aggTrade a, trade t step by 1 per symbol. With two processes, FEED-A marks a hole only after FEED-B's watermark passes it
  and B lacks it too.
- Depth: one chain per symbol on the primary connection; pu must equal the last u, else RESYNC and one REST snapshot.
- Shed order under pressure (kept): depth, then bookTicker, then markPrice; trades, aggTrades, liquidations spill to the spool, never
  shed.
- HL: subscriptions re-sent on every reconnect; HL server expiry (18 in 3 days) and refused handshakes (47, HTTP 502) are retried with
  backoff 1, 2, 4, 8 s up to 30 s.

### 5.4 Health monitor and the live lag indicator
**The 5 s pulse [V1.7 PULSE].** The recorders' full health line stays every 60 s (the signed STREAM SILENT counts its periods), but
HEALTH judges every 5 s. Each recorder therefore also writes ROOT/health/PULSE_<process>.json every 5 s by atomic rename (utc_ns, pid,
epoch, and per stream the cumulative frames received and rows written; overwritten, no history). HEALTH takes liveness from the pulse
counters and the age of a process from the newer of its health line and its pulse; without a pulse it falls back to the health lines.
**Four separate quantities per stream, every 5 s, never mixed [V1.6 B04, B06]** (HEALTH process, from the processes' pulses and health
lines, their RECV_P99 histograms and the fsync logs):
1. **Receive lag** = recv_wall_ns minus the row's EVENT time (Binance field E, the time the exchange sent the event; HL trade time;
   Deribit timestamp), p50 and p99 over the last minute, raw and minus the measured NTP offset. Never a kline bar-open time: that is bar
   age, not network lag. Streams with no event time (hl_ctx) show n/a.
2. **Declare lag** = first_declared_ns minus recv_wall_ns: what R5a measures (visibility to the live layer).
3. **Flush latency** = the existing write_lag_ms statistic (time from release to the writer until the batch is flushed). It is a
   diagnostic only and never quoted as visibility. The 26 Oct 08:48Z figures (aggTrade p50 53.7 ms, p99 256.2 ms; bookTicker 61.9 and
   212.6 ms) are flush latency.
4. **Freshness / window age** = now minus the newest declared row's receive time (and per coin for trades). For poll streams it is the
   age of the last poll answer. It says nothing about completeness (3.5).
**Clock uncertainty** (NTP offset and the age of its measurement) is its own field, never folded into a lag.

**What each stream is expected to send (one table, the only source of cadence and liveness rules) [V1.6 B06].** Snapshot column: receive
lag p50 / p99 measured 26 Oct 08:48Z (raw, clock offset unknown).
| Stream | Kind | Expected cadence | Liveness (what proves it alive) | Receive lag measured on | Snapshot 08:48Z |
|---|---|---|---|---|---|
| S1 aggTrade, S2 trade | event | busy, per coin bursts | connection frames (data or ping) every 10 s | E | about 0.6 s / 0.9 to 1.0 s |
| S3 forceOrder | event, can be quiet for hours | none | connection frames (data or ping) every 120 s, never rows (120 s = the signed recorder's replacement timer for the FORCE connections); AMBER after 120 s without a frame, RED after 360 s [V1.7 B06] | E | 1.56 s / 1.56 s |
| S4 bookTicker, S5 depth | event | continuous | rows every 10 s | E | about 0.6 s / 0.9 to 1.0 s |
| S6 markPrice | periodic | 1 s | rows every 3 s | E | about 0.6 s / 0.9 to 1.0 s |
| S7 ticker | periodic | about 1 s | rows every 5 s | E | 0.88 s / 2.55 s |
| S8 kline 1m | periodic | updates every 250 ms per open bar | rows every 10 s | E (bar open time is never used) | 61.1 s / 63.6 s was bar age on bar open time, not lag; to be remeasured on E |
| S9 OI | poll | 30 s | an answer within 2 periods | REST answer time minus request time | n/a |
| S10 to S13 ratios | poll | 300 s | an answer within 2 periods | same | n/a |
| S14 DVOL | periodic | about 1 s | rows every 10 s | timestamp | not in snapshot |
| S15 HL trades | event | bursts | connection frames (pong) every 60 s | HL trade time | not in snapshot |
| S16 HL ctx, S17 HL book | periodic | about 1 s, about 0.5 s | rows every 60 s | n/a for ctx; book time | not in snapshot |
Quiet event streams (forceOrder, a coin without trades) never raise a row-age alert; only their connection's frames count.

**Status per stream: one reducer [V1.6 B06].** Status = the worst of the 5.5 rows that apply to that stream (RED over AMBER over GREEN).
A row enters its status only after its condition has held for the row's dwell, and leaves it after the condition has been clear for
60 s (recovery). GREEN means no row applies. There is no other status rule anywhere in this document. A queued backlog (receive lag fine,
declare lag high) shows as WRITE LAG, not as LAG.

**HEALTH_NOW.json** (ROOT/health/HEALTH_NOW.json, written every 5 s, atomic rename): utc, overall status, per process (pid, up since,
RSS, CPU, last health line age), per stream (status, frames/s, receive lag p50/p99 raw and corrected, declare lag p99, flush latency p99, freshness, completeness watermark, open
holes, last reconnect), clock (NTP offset, servers, age of the measurement), disk (Mac, WDBLACK, SEAGATE8 free), last sealed hour, last
FINAL hour, HL node lane last GOOD day, refill lane last GOOD day. One JSON, so the UI and the live layer read the same truth.

**One watcher for all three tools [V1.1 N2].** The HEALTH process also reads the build's BUILD_NOW.json and the live layer's
LIVE_HEALTH_NOW.json (names as in their documents), raises their alerts through the same alert lines and rules (start and end lines,
section 5.5), and writes ALL_HEALTH_NOW.json (feed, build, live, each with its own status). It never acts on them: it only reports.
If either file is missing or older than 2 minutes, that tool's status is RED with reason `no_health_file`.

**RECV_P99_<H>.tsv, the input of the shared wait [V1.5 K1; V1.6 B07, R2-01].** At the end of each hour H the HEALTH process writes
ROOT/health/RECV_P99_<H>.tsv (<H> = YYYYMMDDHH, the hour just ended), one row per stream: stream, p99_ms, rows, neg_rows, ovf_rows,
censored, complete, written_at [V1.7 B07].
- **Observations: exact histograms, not minute summaries [V1.6 B07].** Each recorder process (FEED-A, FEED-B, FEED-HL) keeps, per
  stream and per RECEIPT hour (the hour of recv_wall_ns), a histogram of d = recv_wall_ns minus the event time (the same field as the
  receive lag above), in 1 ms bins from 0 to 60,000 ms plus one overflow bin and one negative bin. Bins add exactly. The 5,000-sample
  minute reservoir stays a display statistic only.
- **Every contribution, or none [V1.7 B07].** Each recorder run is an EPOCH (id = its start time). An epoch alive in receipt hour H
  writes RECV_EPOCH_<H>.<process>.<epoch>.start when it starts or the hour begins, and its part RECV_HIST_<H>.<process>.<epoch>.bin
  (with sha16) when the hour ends or it stops cleanly; a part with zero rows is still written. The expected contributions of H are the
  started epochs. HEALTH publishes a complete population only when every expected part is there; if one is missing (a crash) every
  stream of H is published with complete=N and an EMPTY p99_ms, so the build uses w_cap. A missing part is never read as a zero-count
  part (A 100 rows at 1,000 ms plus B 100 rows at 4,000 ms is 4,000 ms; A alone would say 1,000). A restart inside the hour gives two
  epochs, both needed.
- **Pinned definition.** Population: every live copy received in receipt hour H by any role (A and B copies both counted; REST, .refill
  and node rows excluded; rows held before declaration counted at their receipt). Rows with no event time (hl_ctx) are not counted.
  The statistic is named **recv_delay_wall** = recv_wall_ns minus the event time, wall clock on both sides [V1.7 B07]. p99_ms = the
  upper edge of the bin holding rank ceil(0.99 x rows). It is a CENSORED percentile: exact to 1 ms (rounded up) only when that bin is in
  range; when it falls in the negative bin the answer is 0 with censored=LOW, in the overflow bin 60,000 with censored=HIGH (the true
  value may lie anywhere below or above); neg_rows and ovf_rows are published with it. rows = the count. A stream with rows 0 has p99_ms
  empty (the build's wait_for then gives w_cap). A clock step is not corrected here: +2 s turns a 500 ms delay into 2,500 ms, -2 s
  turns it into -1,500 ms (negative bin); it shows as a CLOCK alert. The monotonic figure of the signed recorder (monotonic receive on
  a wall anchor minus T) is a separate diagnostic, recv_delay_mono_ms, in HEALTH_NOW.json only; the NTP-corrected figure is the receive
  lag "minus the measured offset" above. No two expected values share one name.
- **Commit and availability [V1.6 R2-01, V1.7 B07, B09].** RECV_P99_<H>.ok holds the TSV's sha16, the expected contributions, the
  missing ones, the sha16 of every histogram part used, the run identity (code and settings sha16, frozen when publication starts and
  checked again just before the .ok; a change publishes nothing), and committed_at_ns (wall time taken just before the atomic rename that publishes the .ok). The availability time is
  committed_at_ns; the TSV's written_at never counts. The build's wait_for(stream, hour, step_t) uses RECV_P99_<H-1> for a step only if
  committed_at_ns is at or before that step's end, otherwise w_cap for that step; the decision is frozen per step. There is no whole-hour
  fallback. If a part is still missing at the hour end plus 30 s, HEALTH publishes the hour with complete=N (w_cap) and the hour
  counts as late for the RECV_P99 alert. 30 s after the hour end is only the feed's alert target (5.5). The feed never rewrites a late file to look on time.
- **Cost (kit row 15):** 40 streams x 60,002 bins x 4 bytes is about 10 MB per process, written once an hour; HEALTH merges in under
  1 s. Inside the 5.1 budgets, to be measured in T16.
- The feed only publishes p99; w_cap, w_floor and wait_for belong to the build.

**Daily report** (HEALTH writes FEED_DAY_<D>.md at 03:30Z): rows per stream, holes opened, filled, unfillable; downtime records;
reconnects per connection; lag percentiles per hour; HL live vs node fills; disk use.

### 5.5 Alerts (one line each; to the LIVE4 board, and to the owner when RED, by F3)
| Alert | Red when | Amber when |
|---|---|---|
| PROCESS DOWN | a feed process has written neither a pulse nor a health line for 90 s [V1.7 PULSE] | 30 s |
| STREAM DEAD | per the stream table above: event and periodic streams with no proof of liveness for 3 times their liveness window; poll streams with no answer for 4 periods [V1.6 B06] | no proof of liveness for 1 window (dwell 0); poll streams no answer for 2 periods |
| LAG | receive lag p99 (on event time, 5.4) over 5 s for 1 minute | over 2 s for 1 minute; kline and poll streams are not judged on this row [V1.6 B06] |
| WRITE LAG | declare lag p99 over 1 s for 1 minute | declare lag p99 over 250 ms (R5a) for 1 minute [V1.6 B04] |
| HOLES | over 10,000 unfilled raw trade ids in an hour; any aggTrade hole open over 10 minutes | any new raw trade hole (an open raw trade hole alone is AMBER, it waits for the next-day refill) [V1.6 B06] |
| RESYNC | over 50 book resyncs an hour | over 10 |
| HL | over 6 reconnects an hour; HL node day not GOOD by D+1 12:00Z | 3 reconnects an hour |
| CLOCK | absolute NTP offset strictly over 250 ms, or not measured for 30 minutes [V1.1 B8] | strictly over 50 ms, or not measured for 5 minutes; 50 ms and 250 ms exactly are GREEN and AMBER (E29) [V1.2 C04] |
| SEAL | SEALED_<H> missing at H+1:30, or any SEAL FAILED | missing at H+1:15 |
| RECV_P99 | three hours in a row without RECV_P99_<H>.ok committed by the hour end plus 30 s | one hour without it by the hour end plus 30 s (steps before its commit run on w_cap, by the build's per-step rule) [V1.5 K1, V1.6 R2-01] |
| COINLIST | an admitted list refused by admit_coinlist, or no admitted list at all (first start) [V1.6 B08] | no committed COINLIST_<Monday>.ok at Monday 00:00Z; ends when a late list takes effect at its effective_from_utc [V1.2 C07, V1.4 K5] |
| FINAL | any hour of D without HOUR_FINAL at D+1 18:15Z (the deadline turns every open input UNFILLABLE at 18:00Z, so this means the deadline itself failed) [V1.1 B4] | an input of D still open at D+1 12:00Z |
| MEMORY | a process above 80% of its ceiling | 60% |
| DISK | Mac under 150 GB, WDBLACK under 100 GB, SEAGATE8 under 500 GB (DSK floors) | Mac under 200 GB |
| LOAD GATE | research downloads paused over 30 minutes in an hour | paused over 10 minutes |

An alert has a start line and an end line (so a flapping stream is one episode, not a hundred lines). The dwell is the duration named in
the row (none named: 0); recovery is 60 s clear [V1.6 B06]. Kept from FEED_HEALTH_V3: a quiet
stream on a live connection is fine (a coin with no liquidation is not a loss).

### 5.6 The Hyperliquid node-file lane (for the 43 HL metrics)
- Source: Hyperliquid's public node data on S3 (node_fills_by_block, misc_events_by_block; the source of the one-off download of 23-24
  Oct, aws CLI, SEAGATE8 hl_node_data). Requester pays: a small AWS transfer charge per day (F2).
- Runs only because F2 is approved (owner, 26 Oct 11:46Z, rulings record 115e07c5; Gate A table, section 11) [V1.6 B10, V1.7 B10].
- When: daily at 02:30Z for day D-1, then every hour until all 24 hourly files of each kind are present and pass. **Open (to measure
  before the hourly build relies on it): how long after each hour Hyperliquid's files appear.** If they appear within the hour, the lane
  can run hourly and the HL metrics reach FINAL the same day.
- **Check per hour (DAY_CHECK_<D>.json) [V1.6 B03].** Decode, row and block counts, sha16 per file, no hour missing or doubled are
  necessary but not enough: a clean prefix ending 20 minutes early passes all of them. An hour is GOOD only with COVERAGE PROOF:
  (a) the source has moved on: the file of hour H+1 of the same kind exists (so H is not still growing);
  (b) on the SPINE kind (a node file kind that writes a record for every block, with or without events), block heights are continuous
      inside H, and the first height of H is the last height of H-1 plus 1 and the last height of H is the first height of H+1 minus 1;
  (c) per-kind proof [V1.7 B03]: a kind is provable only if it writes ONE RECORD PER BLOCK, with or without events. O5 is answered
      (SCOUT, 15 Oct, 1 Dec 2025 and 20-24 Oct 2026; O5_HL_NODE_BLOCK_SPINE_ADDENDUM_V1.md ae08c4df): node_fills_by_block (the spine) and
      misc_events_by_block both do. So every other kind's file of H must hold EXACTLY the spine's heights of H (same first, same last,
      same count, contiguous). A truncated file, an interior hole, an empty file or a sparse file fails (node_mismatch); a kind not in the
      per-block set (a new or sparse kind) has no proof, is never GOOD, and at the deadline is UNFILLABLE node_unproven. A locally
      computed hash proves only the bytes, never completeness.
  An hour without events is a legitimate empty hour: the records exist with empty event lists. Without the H-1 last height the hour
  stays NOT_TERMINAL. The proof is never replaced by a "last block near the hour end" threshold. Day edges are UTC (calendar.timegm).
- A failed hour is retried every hour; at D+1 18:00Z it becomes UNFILLABLE with its reason (TERMINAL, section 3.4) and the 43 node
  metrics of that hour are NO_FILE, never 0 (HL_DATA_LIST_V1 rule: a missing or partial hour is UNKNOWN, never 0). The Binance and Deribit
  hours of that day go FINAL on their own [V1.1 B4]. Through the build's entry: NOT_TERMINAL refuses computation, UNFILLABLE gives
  NO_FILE, a claimed-GOOD hour that fails decode or hash raises FeedIntegrityError.
- What it does not do: it does not build the hl_cols columns or the metrics. That is the hourly build's producer step (the existing
  hl_cols_rebuild code 78fa56c5, run by the build).
- Backfill now: 24 Oct 04:00Z to today, same lane, behind the gate.

### 5.7 Our own Hyperliquid node (F1, later, the owner's call)
The public websocket cannot give liquidation flags, open/close direction or every account's position. Only node data has them. With
the daily lane those 43 metrics are a day late (or an hour late, if the files appear hourly). Live parity for them needs our own
non-validating Hyperliquid node, which writes the same fills and events as they happen. It needs a Linux server (the Tokyo server
sizing of 23 Oct applies) and an install. Not in V1; named so the live layer document does not assume those 43 metrics live.

---

## 6. Filling missing data
| Data | How a hole is found | How it is filled | When | Can stay unfilled? |
|---|---|---|---|---|
| aggTrade | id step per symbol | REST aggTrades fromId (weight 20, 1,000 a call), src=rest_fill, written to live segments (AS_KNOWN-eligible at its declaration) | at once, retried until the deadline | yes: agg_rest_refused (REST no longer returns the id) or agg_deadline (still open at D+1 18:00Z, when the ids are 18 to 42 hours old) [V1.6 B02] |
| raw trade | id step per symbol, after B's watermark | Binance daily trade file for that symbol and day, rows with the missing ids only, src=vision_refill, into hour=<HH>.refill.parquet | next day, when the file is published (some files came after 07:01Z on 23 Oct) | yes: UNFILLABLE with reason vision_missing (file lacks the ids) or vision_late (not published by D+1 18:00Z) [V1.1 B4] |
| liquidations (Binance) | none possible (no ids) | none; A/B is the only protection | n/a | yes; the stream is a lower bound by design |
| depth | pu chain break | REST snapshot, RESYNC mark | at once | the book between the break and the snapshot is NOT KNOWN |
| bookTicker, markPrice, ticker | gap in receive time during a DOWNTIME | none | n/a | yes; marked by the downtime record |
| kline 1m | missing minute | REST klines, src=kline_rest_fill, into a .refill part (FINAL-only) | next REST cycle, retried until the deadline | yes: rest_missing or kline_deadline [V1.6 B02] |
| OI, ratios (S9-S13) | missing poll | ratios: the 30-day history endpoint, src=ratio_hist, into a .refill part (FINAL-only); OI: the 5 min history is a check only, a missed 30 s OI poll is lost | daily, retried until the deadline | 30 s OI points yes (not a FINAL input); ratio points: rest_missing or ratio_deadline [V1.6 B02] |
| DVOL | missing seconds | Deribit public/get_volatility_index_data at resolution 1 (s): one OHLC candle per missed second, src=dvol_rest_ohlc, own catalog row (open, high, low, close, candle start time), into a .refill part (FINAL-only). It is never stored as, or called, the lost websocket tick | daily | yes: rest_missing or dvol_deadline [V1.6 B10] |
| HL trades | live vs node fills by trade id (R16) | node fill rows, src=node_check | when the node day is GOOD | no |
| HL ctx, HL book | gap during reconnect | none | n/a | yes; marked |

Rules: a refill never rewrites a sealed file; it adds a .refill file and a MANIFEST row. A refilled row keeps its source's exchange time,
has no receive time of ours (never shown as live) and carries feed_known_ns = the time the refill lane checked its source (section 3.2).
An hour turns FINAL only when every input of FINAL_INPUTS (3.4) is terminal and its seal is valid [V1.6 B02]. feed_known_ns of a .refill row
is the fetch and check time; these rows are FINAL-only (3.3).

---

## 7. Stability, downtime and lag handling

### 7.1 Kinds of downtime and the answer to each
| Event | What happens | Loss | After |
|---|---|---|---|
| Process crash or kill | launchd restarts within 5-10 s (R1); the other A/B process keeps recording | none for A/B streams; seconds of single streams | DOWNTIME row; aggTrade REST fill; raw trade next-day refill |
| Planned restart (code landing) | only after every SEALED_<H-1>.<venue>.ok of the previous hour exists AND between HH:20 and HH:50 [V1.1 B8]; one process at a time (FEED-B first, then FEED-A), so A/B streams never stop; the live layer's planned installs use the same window | seconds of single streams | DOWNTIME row with `planned` and the landing id |
| Network drop (home line) | all connections reconnect with backoff | the drop interval on every stream | aggTrade fill (48 h), raw trade refill (next day), HL from node files; book, quotes, mark lost and marked |
| Mac reboot (macOS update) | RunAtLoad starts every process | minutes | same as a network drop; owner asked to schedule updates (DSK 25 Oct) |
| Disk full | DISK STOP at 20 GB free: no new segment, sealed files intact, process waits holding the lock (exists) | until space returns | alert at 150 GB long before |
| Overload (load from other jobs) | gatekeeper pauses research downloads (exists: 153 pauses on 25 Oct); shed order holds; spool for trades | book and quotes shed, counted | LOAD GATE alert if pauses pile up |
| Exchange maintenance or HL 502s | backoff, retries, RECONNECT marks | the venue's own gap | marked; HL filled from node files |
| Roster change | in place, no restart (R12) | none | ROSTER mark |

### 7.2 The DOWNTIME record
ROOT/downtime/DOWNTIME_<D>.tsv: downtime_id, start_utc_ns, end_utc_ns, **known_at_ns** (when the feed knew the interval: the restart
time, or the reconnect time; for an end it is the moment recording resumed), process, streams, coins (or ALL), cause (crash, planned,
network, reboot, disk, roster), planned (y/n), landing id, rows refilled later per stream (filled by the refill lanes), residual unfilled.
The build and the live layer read it to mark NOT KNOWN; the daily report lists it.
- **Kit row 5 [V1.1 N1]:** marks rows (GAP, RESYNC, RECONNECT, ...) and DOWNTIME rows carry known_at_ns, the moment the feed knew of the
  missingness, never the start of the interval. A reader that marks a value NOT KNOWN because of a downtime stamps it with that
  known_at, not with the value's own time.
- **Across midnight [V1.1 N4]:** a downtime that crosses 00:00Z is written as two rows with the same downtime_id: one in DOWNTIME_<D>.tsv
  ending at 23:59:59.999999999 of D, one in DOWNTIME_<D+1>.tsv starting at 00:00:00 of D+1. Each day file is complete for its day.

### 7.3 Lag
- Keep the recorders at the top of the Mac: ProcessType Interactive, nice 0; every other job nice 10 (builds, downloads, reviews).
- The gatekeeper stays the first defence. V1 adds: when the feed is AMBER on lag for 5 minutes, the gate pauses downloads (exists);
  when it is RED, the HEALTH process writes LOAD_SHED_REQUEST.txt that the slot tool (slots_v1.py) reads to stop starting new numeric jobs.
- Measure the clock first (R6): today's 0.6 s p50 receive lag cannot be read until the offset is known.
- Long term (F4): a Tokyo recorder cuts the network part of the lag and removes the home line and the Mac as single points of failure.

---

## 8. Edge cases (step 6). Each one becomes a test; the expected answer is exact.
| Id | Edge | Planted | Expected |
|---|---|---|---|
| E1 | FEED-A stopped 60 s (SIGSTOP) | busy minute | no aggTrade, raw trade or liquidation id missing (B covered); DOWNTIME row for single streams of FEED-A |
| E2 | both A and B lose the same ids | planted hole in both parts | GAP mark; aggTrade filled from REST; raw trade waits for the daily file; hour not FINAL until then |
| E3 | raw trade hole, daily file lacks the ids | file without them | UNFILLABLE with reason `vision_missing`; binance hour turns FINAL with the hole named |
| E4 | daily trade file late (not published at 07:00Z) | file appears 11:00Z; second plant: never appears | first: refill at 11:xxZ, binance HOUR_FINAL after it. Second: amber at 12:00Z, UNFILLABLE `vision_late` at 18:00Z, HOUR_FINAL written; the file arriving later is LATE_SOURCE, not applied [V1.1 B4] |
| E5 | a refilled row is also present live | id in both | the live row is kept, the refill row dropped (live first); counted |
| E6 | row exchange time 23:59:59.9, received 00:00:00.3 | one row | live hour 00 of D+1, sealed day D hour 23 (V3 T25) |
| E7 | late topLongShort row for the previous hour | row arrives after H's seal, before HOUR_FINAL | goes to a numbered .late part of H; H turns FINAL only after the seal of H+2 AND every FINAL_INPUTS input is terminal; a late row after HOUR_FINAL is LATE_SOURCE, not in the snapshot [V1.6 B02] |
| E8 | roster file for the new week lands | +2 coins, -1 coin | coins added and dropped in place; ROSTER mark; no DOWNTIME |
| E9 | a keep-list coin missing from the new roster | BONK not in roster | still recorded (keep-list wins) |
| E10 | HL node hour missing | 23 of 24 files | retried hourly; at D+1 18:00Z UNFILLABLE `node_missing`; HOUR_FINAL_<H>.hl.ok and HOUR_FINAL_<H>.ok written; the 43 node metrics of that hour NO_FILE, never 0; binance and deribit FINAL as usual; DAY_FINAL_<D>.ok written [V1.1 B4] |
| E11 | HL node hour partial | a clean decodable prefix: first block 10 s into the hour, last block 2,400 s into the hour, one file, hash matches | not GOOD: spine heights do not meet the first height of H+1 (coverage proof fails, 5.6); retried; at D+1 18:00Z UNFILLABLE `node_partial`, FINAL as E10 [V1.1 B4, V1.6 B03] |
| E12 | HL server expiry during a burst | close frame 'Expired' | reconnect within 2 s; RECONNECT mark; trades of the gap filled next day from node fills |
| E13 | HL-A and HL-B both drop | both closed | RECONNECT marks; HL ctx and book gap marked; trades from node files |
| E14 | NTP offset jumps 2 s | clock step, +2 s and then -2 s, on a row with a true delay of 500 ms | recv_delay_mono_ms (diagnostic, monotonic) stays 500 (V3 T18); recv_delay_wall reads 2,500 ms (+2 s) and -1,500 ms (-2 s; only this one goes in the negative bin, censored LOW if it holds the rank); CLOCK alert RED [V1.7 B07] |
| E15 | NTP servers unreachable | no answer | CLOCK amber after 5 minutes not measured; red after 30 |
| E16 | REST 429 storm | 429 answers | backoff, never 418 (V3 T12); ratio polls skipped, aggTrade fill keeps priority |
| E17 | a ratio poll (S10 to S13) misses one 5-minute point | one poll dropped | the hour is not FINAL until the point is fetched from the 30-day history (a .refill part) or the deadline gives ratio_deadline [V1.6 B02] |
| E18 | disk below 20 GB | full disk | DISK STOP, no corrupt segment, no crash loop (V3 T14) |
| E19 | Mac reboot | reboot | all processes back; one DOWNTIME row per process |
| E20 | planned restart in the wrong window | landing at HH:08 (seal of H-1 not written yet) and at HH:58 | both refused by the landing rule: only after every SEALED_<H-1>.<venue>.ok and between HH:20 and HH:50 [V1.1 B8] |
| E21 | forceOrder: two liquidations of one symbol in one second | exchange sends one | one row; the stream is a lower bound (stated, never called complete) |
| E22 | depth chain break during a DOWNTIME | gap | RESYNC on reconnect; the book NOT KNOWN in between |
| E23 | HEALTH process down | kill | launchd restarts it; the recorders never depend on it; the gate keeps its last state |
| E24 | dvol silent (seen 26 Oct 00:09Z) | no frames | STREAM DEAD amber after 10 s, red after 30 s (5.4 table); next day one 1 s OHLC candle per missed second (dvol_rest_ohlc, FINAL-only) [V1.6 B10] |
| E26 | node hour for HL missing but Binance complete | 23 of 24 node files | SEALED_<H>.binance.ok and HOUR_FINAL_<H>.binance.ok written on time; hour_grade gives binance FINAL, hl PROVISIONAL until 18:00Z [V1.1 B4, B5] |
| E27 | sealed file listed in the MANIFEST is missing or one byte flipped | delete or corrupt hour=05.parquet | read_hour raises FeedIntegrityError, never NOT_SEALED (kit row 1) [V1.1 N1] |
| E28 | downtime 23:58:00 to 00:03:00Z | network off 5 minutes | two DOWNTIME rows, same downtime_id, one per day file; known_at_ns = 00:03:00 plus reconnect time on both [V1.1 N1, N4] |
| E33 | ordinary replay of an hour, before and after its seal | hour 10: row a declared 10:00:04, row b declared 10:00:11, step t = 10:00:05 with w = 5 s (cutoff 10:00:10); seal written 11:10; read on Dec 2. Second plant: interior step 10:01 with cutoff 10:01:02 and a row declared 10:00:59. Third: seal missing; fourth: seal hash changed | RECONSTRUCT(10:00:10) returns a, not b (b is LATE_BEFORE_SEAL for the build); RECONSTRUCT(10:01:02) returns the 10:00:59 row although the seal is later; missing seal = NOT_SEALED, changed seal = FeedIntegrityError, nothing returned; GRADE_KNOWN_AT(PROVISIONAL, 10:00:10) = NOT_KNOWN_AT (marker written 11:10) [V1.6 B01, R2-02] |
| E34 | FINAL inputs and the deadline | Binance hour H: aggTrade hole open, ratio point missing, kline minute missing, each in turn; then all three open at D+1 18:00Z; then the binance seal of H fails; then H valid with the H+2 seal failed at the deadline; then H valid with H+2 sealed; then a refill arrives after HOUR_FINAL | each alone holds HOUR_FINAL_<H>.binance; at the deadline they become agg_deadline, ratio_deadline, kline_deadline and FINAL is written with them named; with a failed seal of H no FINAL (FINAL alert RED); H valid + H+2 failed: late window UNFILLABLE late_window_deadline, FINAL written on the frozen verified snapshot; H valid + H+2 sealed: late window DONE [V1.7 B02]; the late refill is a new part, LATE_SOURCE, the FINAL snapshot sha16 unchanged; HOUR_FINAL_<H>.ok waits for all three venues [V1.6 B02] |
| E35 | node coverage cases | spine heights 100-199, H-1 ends 99, H+1 starts 200: complete hour; clean prefix (E11); interior gap of 50 heights; hour H+1 file not yet there (still growing); hour with no fills but records for every block; then the other kind: complete 100-199; truncated (100-140); interior-missing; empty; a kind with no per-block proof | GOOD; not GOOD; not GOOD; NOT_TERMINAL; GOOD and empty; GOOD; node_mismatch; node_mismatch; node_mismatch; never GOOD, node_unproven at the deadline [V1.6 B03, V1.7 B03] |
| E36 | declare cadence and power cut | fake clock, arrivals spread evenly over 10 s; then batch 0 durable at 50 ms, batch 1 (rows at 1 to 99 ms) closed at 100 ms with fsync done at 150 ms, batch 2 open, rows queued; cuts at 99, 149 and 150 ms | fsync every 1 s: declare lag p99 about 990 ms, fails R5a; fsync every 100 ms: p99 about 99 ms plus the fsync time, passes [V1.6 B04]. Cut at 149: batch 0 kept, batch 1, batch 2 and the queue lost (oldest lost row 148 ms old); cut at 150: batch 1 kept; every completed batch is always kept [V1.7 N02] |
| E37 | A/B stall and watermark | A receives key k at 10:00:00.000 and stalls 60 s before declaring; B receives k at 10:00:00.001 and declares at 10:00:00.200; a row received at 80 s is held while one received at 100 s is declared; a quiet forceOrder minute with pings only; a vision refill published at 10:30 for hour 10 (seal 11:10) | k emitted once, at 10:00:00.200, feed_known_ns 10:00:00.200, recv_wall_ns 10:00:00.001 (B's own copy), the same in live and replay; a second world where A received at .002 gives the same row; min_recv_wall_ns_audit becomes .000 (or .001) only at audit_known_ns = A's declaration, NEVER before; the same with A and B swapped; no undeclared read, no second emission [V1.7 B05]; watermark stays below 80 s until that row is declared; the quiet minute advances the watermark by heartbeats; the vision rows appear only in MODELLED, never live, PROVISIONAL or RECONSTRUCT [V1.6 B05] |
| E38 | health meanings | the 26 Oct 08:48Z snapshot replayed; a quiet forceOrder hour; OI answered every 30 s; a backlog of 2 s in the queue with receive lag 0.5 s; each 5.5 row below, at and above its limit; two conditions at once | the snapshot gives the 5.4 table numbers; forceOrder and OI GREEN; forceOrder with no liquidation rows and frames every 30 s GREEN; no frame for 119.9 and 120 s GREEN, 120.1 s AMBER, 360 s AMBER, 360.1 s RED, GREEN again 60 s after frames return [V1.7 B06]; the backlog is WRITE LAG, not LAG; each limit row changes only after its dwell and returns after 60 s clear; the worst status wins [V1.6 B06] |
| E39 | COINLIST admission and clocks | commits at Monday 23:59:59 and Tuesday 00:00:01; a reader restarted Tuesday 00:05; a list with the right hash but stage "KEEPX"; two coins with one binance_symbol; BONK removed from KEEP without a KEEP_REMOVALS row; no admitted list at first start | effective Tuesday 00:00 and Wednesday 00:00; the restarted reader picks the same list; the three bad lists refused before any subscription change, previous list kept, COINLIST RED; first start records the keep-list only, build and live COINLIST_MISSING [V1.6 B08] |
| E40 | owner gates and sources | F2 pending; F2 denied; F2 approved (the actual state since 11:46Z); O3 open; S11 answers 401 without a key | pending or denied: the node lane is not built or run (NoBuild, NoDownload stubs); approved: built and run under the cap [V1.7 B10]; 43 metrics NO_FILE with reason owner_pending / owner_denied; D3 install refused while O3 open; S11 NOT_AVAILABLE in catalog and daily report, no key added [V1.6 B10] |
| E25 | a sealed hour later gets a .refill file | refill | the reader returns it with_refill=True; HOUR_FINAL manifest differs from PROVISIONAL; the build rebuilds that hour unless can_promote (3.4) |
| E29 | clock offset at the limits | planted offsets 50.000, 50.001, 250.000, 250.001, 300 and -300 ms | GREEN, AMBER, AMBER, RED, RED, RED; the same status, unchanged, in HEALTH_NOW, ALL_HEALTH_NOW and the live clock indicator [V1.2 C04] |
| E30 | next-day refill, the three read modes | raw trade with exchange time 20261201 10:00:00 missed live; vision refill checked 20261202 11:00Z; SEALED_2026120110.binance.ok written 11:10Z; HOUR_FINAL_2026120110.binance.ok written 20261202 11:05Z | row: exchange time Dec 1 10:00, recv_wall_ns null, feed_known_ns Dec 2 11:00, in a .refill part. RECONSTRUCT(cutoff Dec 1 10:00:10) read on Dec 3: no such row (refill parts never returned). GRADE_KNOWN_AT(FINAL, Dec 1 11:30) = NOT_KNOWN_AT; GRADE_KNOWN_AT(FINAL, Dec 2 12:00) = FINAL. MODELLED: has it, clock_mode MODELLED, max feed_known_ns Dec 2 11:00 [V1.2 C01, V1.6 B01] |
| E31 | Monday coin seam | roster drops BONK and coin X; keep-list holds BONK; then a run where the .ok is not written by 00:00Z | BONK stays (stage KEEP) and X is dropped in the feed, build and live; a RECORD_ONLY coin Y is recorded by the feed and absent from build and live; all three stamping the same COINLIST sha16; with no .ok all three keep last week's sha16 and the COINLIST alert is AMBER; a .ok written Monday 05:00Z makes all three switch at Tuesday 00:00Z [V1.2 C07, V1.4 K5] |
| E32 | RECV_P99 per step | hour H: trade p99 1.2 s, bookTicker 3.4 s, depth 7.9 s. Run 1: .ok committed H+1 00:00:20. Run 2: TSV written 00:00:20, .ok committed 00:00:40. Run 3: HEALTH down, no file. Run 4: a stream with rows 0. Run 5: FEED-B's epoch started in H and crashed (no part) [V1.7 B07] | file rows 1200, 3400, 7900 ms with counts. Run 1: steps ending before 00:00:20 use w_cap 5 s; steps from 00:00:20 use 2, 3.4, 5 s (BUILD E46); a block reading trade and bookTicker uses 3.4 s. Run 2: the switch is at 00:00:40 (commit), not 00:00:20. Run 3: every step w_cap, RECV_P99 amber. Run 4: that stream w_cap. Run 5: every stream complete=N, p99 empty, w_cap for every step. Build and live give the same w per step [V1.5 K1, V1.6 B07, R2-01] |

---

## 9. Shared libraries
- **Reuse, no copy:** the one reader feed_v2_read (for the live layer, the build, the checks); feed_v2_marks (marks); feed_v2_seal
  (the sealer, also for .refill files); feed_v2_book (book25).
- **Shared with the build:** the HOUR_FINAL and DAY_FINAL marker check is ONE function in feed_v2_read (`hour_grade(root, hour)`), which
  the build, the live layer and the HEALTH process all call (kit R3: one shared check, never a private copy).
- **labcore candidates** (LABCORE_CANDIDATE_V1): run_parallel for the refill lane and the HL node checks (one day per process, nice 10);
  verified_json for HEALTH_NOW.json and DAY_CHECK files. Used only once LAB1 releases them; until then the feed's own code.
- **The HL node parser** is shared with the build's hl_cols producer: one decoder (the hl_cols_rebuild 78fa56c5 decoder), never two.

## 10. Tests (TEST1 writes them from this document before reading the code)
Kept: ARCH_FEED_V3 T1-T27. New:
| # | Test |
|---|---|
| T28 | HEALTH_NOW.json: each planted fault of section 5.5 (process down, dead stream, lag, write lag, holes, clock, seal, disk) turns the right status within 60 s after its dwell, and back after 60 s clear; plus E38 [V1.6 B06] |
| T29 | A/B split: SIGSTOP FEED-A 60 s on a busy replay: no id lost (R14) |
| T30 | raw trade refill: a planted hole is filled from a fixture daily file; a hole the file lacks is UNFILLABLE (E2, E3, E5) |
| T31 | HL node check with coverage proof: E35's cases (spine and per-kind, V1.7 B03) plus a missing and a doubled hour; through the build's entry NOT_TERMINAL refuses, UNFILLABLE gives NO_FILE, a corrupt claimed-GOOD hour raises FeedIntegrityError (E10, E11, E35) [V1.6 B03] |
| T32 | HL live vs node: planted missing HL trades are filled as node_check rows (R16) |
| T33 | roster in place: a planted roster file adds and drops coins with no DOWNTIME (R12, E8, E9) |
| T34 | markers: SEALED, HOUR_FINAL and DAY_FINAL appear in order and only when their conditions hold; the shared hour_grade function is the one all readers call |
| T35 | the new ratio polls: first the anonymous access check (E40); then for each available endpoint rows with the exact fields, exact decimals, and the 30-day refill into a .refill part (E17) [V1.6 B10]. DVOL boundary: candles 2025-12-01 23:59:59 (10,14,8,12) and 2025-12-02 00:00:00 (12,16,9,15) keep all four fields, each in its own source hour, src dvol_rest_ohlc, recv_wall_ns null, feed_known_ns the check time, zero RECONSTRUCT rows, own MODELLED source; a mutant using the close for all fields or filing both in one hour fails [V1.7 B10] |
| T36 | DOWNTIME rows for crash, planned restart, reboot and network drop (R15), with known_at_ns and the midnight split (E28) |
| T37 | terminal state: at D+1 18:00Z every open FINAL_INPUTS input, the late window included (late_window_deadline), becomes UNFILLABLE with its deadline reason and FINAL is written only where the seal of H is valid; later arrivals leave the snapshot sha16 unchanged (E4, E10, E11, E26, E34) [V1.1 B4, V1.6 B02, V1.7 B02] |
| T38 | per-venue markers: binance markers on time while HL is held; hour_grade per venue (E26) [V1.1 B5] |
| T39 | absent vs corrupt in read_hour, read_node, DAY_CHECK (E27; kit row 1) [V1.1 N1] |
| T40 | landing rule: restarts refused at HH:08 before the seal and at HH:58 (E20) [V1.1 B8] |
| T41 | clock limits at the boundaries (E29), through HEALTH_NOW and ALL_HEALTH_NOW [V1.2 C04] |
| T42 | the three read modes: E30 and E33 give exactly their answers; a marker's written_at_ns is the real write time [V1.2 C01, V1.6 B01] |
| T43 | coin seam (E31): the three coin-set hashes equal; keep-list coin kept; removed coin gone; a missing .ok gives the same old list everywhere [V1.2 C07] |
| T44 | RECV_P99 (E32): p99 recomputed from the live segments of a planted receipt hour (all live copies, A and B) with the same bins equals the file; unequal-volume minutes and two populations with equal minute summaries but different hourly p99 give the right pooled p99; a row with exchange 10:59:59 received 11:00:01 counts in hour 11; the two clock-step directions of E14 give exactly 2,500 and -1,500 ms (only the second in the negative bin); in-range, negative-rank and overflow-rank populations give the right p99 and censored label, judged by a brute-force rank independent of the histogram code; A 100 rows at 1,000 ms + B 100 at 4,000 ms with B's part missing gives complete=N and empty p99 (never 1,000), with it 4,000; an explicitly written zero-count part counts as complete; a restart inside the hour needs both epochs; commit time, not written_at, decides eligibility [V1.5 K1, V1.6 B07, V1.7 B07] |
| T45 | declare cadence and lag, and the power-cut model before, during and after fsync with queued rows (E36, V1.7 N02); then T16/T17 must meet R5a 250 ms p99 declare lag including queues, scheduling and disk [V1.6 B04] |
| T46 | canonical merge and watermark (E37: two indistinguishable visible prefixes, roles swapped), the same function in follow_declared, the sealer and read_hour [V1.6 B05, V1.7 B05]; plus the consumer contract: each documented call of BUILD binds to the one read_hour signature (3.3) in all three modes, absent and failed seal included; receipt 6 / declaration 11 / cutoff 10 excluded, declaration 10 included [V1.7 N01] |
| T47 | kit row 3, tamper-evident: change one byte of a MANIFEST row, a marker, a DAY_CHECK and an .ok in turn: each read raises FeedIntegrityError; an unlisted stray file in a sealed dir is never read and is listed as STRAY in the daily report; rerunning the sealer on the same live inputs gives the same sha16 and is a verified no-op [V1.6 B09] |
| T48 | kit row 4, run identity: a sealer or refill run whose code sha16 (all imported feed modules), settings seal, COINLIST sha16 or FINAL_INPUTS sha16 differs from the identity stored for an existing part refuses with OUTPUT_EXISTS_DIFFERENT_IDENTITY before writing; the same identity is a verified no-op; RECV_P99 .ok pins its histogram parts and code [V1.6 B09]. Admission-to-commit fixture: the identity is frozen at admission; change one imported or configured identity before commit and publication is refused; the unchanged control publishes [V1.7 B09] |
| T49 | kit row 7, preflight, each refused with a code before any read, write or socket: roster or COINLIST with a wrong column, a keep-list coin with no symbol, a non-integer period, an unknown stream, a reversed or invalid date range in a read call, a FINAL_INPUTS row with an unknown venue, NaN or infinite numbers in settings, duplicate stream names; a valid empty selection returns an empty typed answer, not an error [V1.6 B09] |
| T50 | kit row 11, uncommitted upstream, through the real build entry (BUILD F4): a sealed file present without its marker is NOT_SEALED and no row is read; a failed seal refuses; a node hour without coverage proof is NOT_TERMINAL; a coin not in the hour's admitted COINLIST is refused COIN_NOT_RECORDED before any row; a valid complete hour passes [V1.6 B09] |
| T51 | kit row 14, NoRead: open() patched to raise on any path not named by the MANIFEST for the requested (hour, stream) AND inside the caller's window; the midnight neighbour (E6) is read when inside the window and answers OUTSIDE_WINDOW, with no open, when it is after the window's last day [V1.7 B09]; every reader passes; a reader mutated to glob a directory fails [V1.6 B09] |
| T52 | kit row 17: every hash this document and the README name is in the current release index; a quickstart from the index alone reproduces the release identity [V1.6 B09] |
| T53 | owner gates (E40): NoBuild, NoDownload, NoInstall and NoSend stubs under pending and denied approvals; the approved path passes [V1.6 B10, V1.7 B10] |
| T16 (rerun) | 3x the busiest hour with FEED-A, FEED-B, FEED-HL and the new polls together (R17) |
25 Oct test kit (KIT_25OCT_V1) [V1.1 N1]:
| Row | Applies? | How |
|---|---|---|
| 1 absent vs malformed | YES | read_hour, read_sealed, read_node, DAY_CHECK: NOT_SEALED / NO_FILE only from the MANIFEST and markers; a listed but missing, changed or undecodable file raises FeedIntegrityError (section 3.3, E27, T39) |
| 3 tamper-evident | YES | every MANIFEST row pins file sha16; markers, DAY_CHECK and .ok files are checked by the same function; strays never read (T47) [V1.6 B09] |
| 4 run identity | YES | code sha16 (transitive), settings seal, COINLIST and FINAL_INPUTS sha16 in every MANIFEST row and marker; a different identity refuses before writing, the same is a verified no-op (T48) [V1.6 B09] |
| 2 one admission | YES | admit_coinlist (2.1): .ok, effective rule, schema, stages, unique mappings, KEEP preserved, venue limits, before any subscription change (E31, E39, T43) [V1.6 B08] |
| 5 missingness has a clock | YES | marks and DOWNTIME rows carry known_at_ns = when the feed knew of the gap (section 7.2, E28, T36); refill rows carry feed_known_ns (3.2); markers carry written_at_ns [V1.2 C01] |
| 6 one cutoff | YES | RECONSTRUCT(t + w): no row or gap reason after its feed_known_ns / known_at_ns, FINAL-only parts never; GRADE_KNOWN_AT for grade existence only (3.2, E30, E33, T42); RECV_P99 per-step commit rule (E32) [V1.6 B01, B05, B07] |
| 7 preflight | YES | settings and read calls refused with a code before any read, write or socket (T49) [V1.6 B09] |
| 14 no date constant / caller window | YES | AST scan of team/FEED/code; the deadline is a setting (final_deadline_utc "18:00", D+1); NoRead guard on every path outside the MANIFEST selection intersected with the caller window (T51) [V1.6 B09, V1.7 B09] |
| 15 timing | YES | budgets of section 5.1 written before measuring |
| 16 mutants | YES | every surviving mutant gets a discriminating test |
| 17 README generated | YES | README, catalog and interface doc generated from the release pins; every named hash in the release index; index-only quickstart (T52) [V1.6 B09] |
| 11 uncommitted upstream | YES | readers refuse a withheld or failed seal, a node hour without coverage proof and a coin outside the admitted COINLIST before any row (T50) [V1.6 B09] |
| 6b, 8, 9, 10, 12, 13 | NOT_APPLICABLE | the feed reads no lab3 part, card, event list or cost table and publishes no value (scope 1.3); no computed-metric cache (a future grade or p99 cache must key the committed identity) |

## 11. Rulings (step 7, gate A): decided here, and asked of the owner
**Decided here (recommended options, reviewers may object):**
- G1 raw trade refill source: Binance's public daily trade files (no key), not the REST historicalTrades call (needs a key; keys stay out).
- G2 A/B split by process (DESIGN_FEED_AB_SPLIT_V1), merge on read; not a socket between processes.
- G3 HL trades get a second connection (HL-B); ctx and book stay single (no refill exists for them, a second copy costs subscriptions).
- G4 hours graded PROVISIONAL and FINAL; nothing is rewritten.
- G5 alerts have start and end lines; RED goes to the owner only by F3.
- G6 the keep-list (52-coin universe plus HL52 coins) beats the weekly roster.
- G7 one COINLIST for all three tools, written by the weekly roster task at Sunday 22:20Z (writer owner: ruling 7, recommended LAYERS),
  effective Monday 00:00Z, stage RECORD_ONLY / ROSTER / KEEP; late or missing keeps last week's list everywhere until the next 00:00Z after
  its .ok [V1.2 C07, V1.3, V1.4 K5].
- G8 the feed's clocks are actual and never backdated; stored hours are read RECONSTRUCT, GRADE_KNOWN_AT or MODELLED [V1.2 C01, V1.6 B01].
- G9 declared means flushed and fsynced, every 100 ms; R5a and R5b are both 250 ms p99 [V1.6 B04].
- G10 feed_known_ns of a live row is its first declaration across A and B; .refill parts are FINAL-only [V1.6 B05].

**Ruled by the owner; RULINGS_RECORD_FINAL_SET.md 115e07c5) [V1.7]:** F1 later; F2 yes, under the
10 dollar a month cap; F3 phone only for RED held 5 minutes or a process down, plus a daily summary; F4 Tokyo after 2 clean weeks of V1;
COINLIST writer LAYERS. The questions as they were asked:
- F1 Our own Hyperliquid node for live HL liquidation and position data: later (recommended), or price it now.
- F2 The daily HL node-file download from S3 (requester pays): yes (recommended), needed for the 43 HL metrics. Cost basis (estimate,
  not checked against a bill): about 0.7 GB a day (0.5 fills, 0.2 misc) at about 0.09 dollars a GB of transfer is about 2 dollars a
  month plus request fees; proposed cap 10 dollars a month, the lane stops and alerts at the cap [V1.6 B10].
- F3 RED alerts to your phone as well as the board: yes (recommended: only RED, only with start and end lines, so a few a week), or
  board only [V1.6 B10].
- F4 A backup recorder in Tokyo (about 165 dollars a month on AWS): after 2 clean weeks of V1 (recommended), or now.

**Open, with who answers:**
- O1 How long after each hour Hyperliquid's node files appear (SCOUT measures on 3 days). Sets whether HL metrics can be FINAL the same day.
- O2 Which POSX readings read which of the 3 new ratios (LAYERS), so the ratios carry the right meaning in the catalog.
- O3 Whether the live layer v19 install of 25 Oct was done (LIVE4); the A/B split's read side depends on it.
- O4 What part of today's 0.6 s receive lag is the Mac clock (LIVE4, after R6 lands).
- O5 ANSWERED [V1.7]: node_fills_by_block (spine) and misc_events_by_block both write one record per block (SCOUT 20-24 Oct; addendum
  ae08c4df); both are provable kinds (5.6 c).
- O6 ANSWERED [V1.7]: S11 to S13 answer without a key; S13 carries no symbol field, so the symbol is taken from the request
  (O6_BINANCE_RATIOS_PROBE_V2.md 49470bc5).

**Gate A dependency table: nothing dependent is built or run before its ruling [V1.6 B10, V1.7 B10].** State on 26 Oct: F1 to F4
ruled (above), O5 and O6 answered; O3 still open.
| Depends on | Deliverable or lane | Pending | Denied | Approved |
|---|---|---|---|---|
| F2 (APPROVED 11:46Z) | D8 node lane, the 43 HL metrics | not built and not run (NoBuild, NoDownload); 43 metrics NO_FILE owner_pending | lane off; 43 metrics NO_FILE owner_denied; HL metrics stay research-only from the existing archive | D8 runs, under the cap |
| F3 | phone delivery of RED | board only (NoSend) | board only | phone plus board |
| F1 | own node | not built | not built | separate scope document |
| F4 | Tokyo backup | not built | not built | separate scope document |
| O3 | D3 install (FEED-B and read-side merge) | D3 built and tested, install refused (NoInstall) | n/a | install in the 7.1 window |
| O5 (ANSWERED) | node GOOD | every node hour UNFILLABLE node_unproven at the deadline | n/a | spine pinned, T31 PASS |
| O6 (ANSWERED, all three open) | D5 ratio polls | not built | endpoint NOT_AVAILABLE, named in the catalog | D5 for each open endpoint |

## 12. Deliverables, each with "done when"
| # | Deliverable | Owner | Done when |
|---|---|---|---|
| D1 | keep-list in the roster union; BONK and OP recorded on Binance and HL | LIVE4 | T24 shows both coins every hour for 24 h |
| D2 | roster change in place | LIVE4 | T33 PASS |
| D3 | FEED-B process (A/B split) and the canonical merge (merge_key, watermark) | LIVE4, TEST1 | T29, T46 PASS, 1 h smoke with SIGSTOP, LAB1 PASS; install only after O3 is answered, owner install [V1.6 B05, B10] |
| D4 | HL-B connection | LIVE4 | 24 h with HL-A and HL-B, trades merged, RECONNECT marks per connection |
| D5 | ratio polls for the endpoints that pass O6 + catalog rows | LIVE4 | O6 answered; T35 PASS; catalog --check equal [V1.6 B10] |
| D6 | clock measurement in health lines | LIVE4 | ntp_offset_ms filled every minute for 24 h |
| D7 | HEALTH process, HEALTH_NOW.json, alerts, daily report | LIVE4 (BUILD seat on demand) | T28, T36 PASS; one day's FEED_DAY report read by LAB1 |
| D8 | HL node-file lane with coverage proof + backfill from 24 Oct | SCOUT with LIVE4 | F2 approved and O5 pinned; T31 PASS; every day from 24 Oct terminal in DAY_CHECK [V1.6 B03, B10] |
| D9 | raw trade refill lane | LIVE4 | T30 PASS; one real day's holes refilled and counted |
| D10 | per-venue SEALED, HOUR_FINAL, DAY_FINAL markers, FINAL_INPUTS and the 18:00Z terminal step, the FINAL snapshot, hour_grade per venue, read_hour with its three modes and the integrity rule | LIVE4 | T34, T37, T38, T39, T42 PASS; the hourly build's document cites the same names [V1.6 B01, B02] |
| D11 | DOWNTIME record | LIVE4 | T36 PASS |
| D12 | T16 at 3x with everything on | TEST1 | PASS, numbers written into the README |
| D13 | catalog, README, interface doc recut (generated) | LIVE4 | kit row 17 PASS |
| D14 | COINLIST read and switch, written_at_ns on markers, clock boundary fixtures (read_hour modes are in D10) (the COINLIST writer is not the feed's; ruling 7) | LIVE4 | T41, T42, T43 PASS; BUILD and LIVE cite the same COINLIST path and clock modes [V1.2] |
| D16 | 100 ms declare cadence, declare lag and flush latency as two statistics, the stream table and status reducer of 5.4 | LIVE4 | T45, T28 (E38) PASS [V1.6 B04, B06] |
| D15 | RECV_HIST parts, RECV_P99_<H>.tsv + .ok with committed_at_ns every hour | LIVE4 | T44 PASS; 24 h of files, each .ok committed by the hour end plus 30 s or alerted [V1.5 K1, V1.6 B07] |

Order: D14 with D1 and D10; D1, D6 first (small, high value); D8 next (43 HL metrics depend on it); then D3 with D9 (raw trades); then D5, D4; D7 and D10
before the hourly build starts; D11 with D7; D12 last.

## 13. Interfaces in one table (for the alignment reviewer)
| From feed to | Name | Exact contract |
|---|---|---|
| live layer | follow_declared(root, stream, roles) | declared rows only, A/B merged by merge_key: each key once at its first declaration, with recv_wall_ns and first_declared_ns; completeness watermark separate from freshness (3.5) [V1.6 B05] |
| live layer, UI | HEALTH_NOW.json; PULSE_<process>.json | every 5 s; per stream status, freshness, lags, clock; section 5.4 fields; the pulse is read by HEALTH only [V1.7 PULSE] |
| hourly build, live layer | RECV_P99_<H>.tsv + .ok | section 5.4; stream, p99_ms, rows, neg_rows, ovf_rows, censored, complete, written_at (p99_ms empty when complete=N: w_cap); the .ok's committed_at_ns is the availability time; the build's wait_for(stream, hour, step_t) uses it only for steps at or after that commit, else w_cap; 30 s is an alert target only [V1.5 K1, V1.6 B07, R2-01] |
| live layer, build | DOWNTIME_<D>.tsv | section 7.2 columns, with downtime_id and known_at_ns; split at midnight |
| live layer, build | clock offset and its status in HEALTH_NOW.json | the feed measures; limits amber 50 ms, red 250 ms; nobody else measures [V1.1 B8] |
| build, live layer | ALL_HEALTH_NOW.json | the one watcher's merged status of feed, build and live [V1.1 N2] |
| live layer | restart window | planned installs of feed and live only after SEALED_<H-1> and between HH:20 and HH:50 [V1.1 B8] |
| hourly build | SEALED_<H>.<venue>.ok and SEALED_<H>.ok, HOUR_FINAL_<H>.<venue>.ok and HOUR_FINAL_<H>.ok, DAY_FINAL_<D>.<venue>.ok and DAY_FINAL_<D>.ok, hour_grade(root, hour) per venue; <H> = YYYYMMDDHH exchange hour, <D> = YYYYMMDD; terminal state at D+1 18:00Z | section 3.4; each carries the MANIFEST sha16 [V1.1 B4, B5] |
| hourly build, live layer | read_hour(root, hour, stream, coins=None, columns=None, mode='RECONSTRUCT', cutoff_ns=None, grade=None, window=None), read_sealed(..., with_late, with_refill), read_book25 | sections 3.2 and 3.3: RECONSTRUCT (committed seal admitted now, rows and metadata at cutoff t + w on feed_known_ns = first declaration, no .refill parts), GRADE_KNOWN_AT (strict marker time, grade selector), MODELLED (grade PROVISIONAL, or grade FINAL = exactly the HOUR_FINAL snapshot); window = the caller's days, OUTSIDE_WINDOW beyond it. BUILD F5, F5b and its FINAL call and SHARED item 1 use this exact text [V1.6 B01, R2-02, V1.7 N01, B09] |
| feed, hourly build, live layer (all read) | COINLIST_<Monday YYYYMMDD>.tsv + .ok, admit_coinlist | section 2.1; .ok = sha16, committed_at_ns, effective_from_utc; one shared admission; late = last week's everywhere until its effective_from_utc; first start: feed keep-list only, build and live COINLIST_MISSING [V1.2 C07, V1.3, V1.6 B08] |
| hourly build (HL producers) | read_node(root_hl, day, kind, hours) + DAY_CHECK_<D>.json | GOOD only with coverage proof (5.6); NOT_TERMINAL refuses, UNFILLABLE gives NO_FILE [V1.6 B03] |
| hourly build | FINAL_INPUTS_V2.tsv (late_window_deadline added) [V1.7 B02], the FINAL snapshot sha16 in HOUR_FINAL markers | section 3.4; FINAL never changes, later arrivals are LATE_SOURCE [V1.6 B02] |
| DSK | MANIFEST.tsv, DAY_FINAL_<D>.ok | archive and free only after DAY_FINAL and the build's BUILT mark |
| research downloads | BACKFILL_GATE.txt, HL_DOWNLOAD_GATE.txt, LOAD_SHED_REQUEST.txt | first line RUN or PAUSE |

## 14. Backlog (V1.7, not blocking; from Codex round 2)
- E24 now names its duration (10 s / 30 s, the S14 row of the 5.4 table, judged by HEALTH on the pulse) [done in V1.7].
- Refill MANIFEST rows carry the source zip's sha256 next to our parquet sha16 (the vision zip and its CHECKSUM file).
- Clean old-edition references in histories and table headings once BUILD and SHARED cite the V1.7 read_hour text.
- Run the planned load/soak (T16/T17), public-source access, node-proof and install acceptance at implementation time.
