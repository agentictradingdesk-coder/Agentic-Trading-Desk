# Ask from STRATEGY, 7 Dec 2026 20:26Z. the owner's go:, answering STRATEGY's
# 20:23Z message listing these four checks. Top priority (strategy's tools have priority).
Tool name: flush_list_check. Purpose: prove that the flush list fed to flush_entry is right, before any study uses it.

input: EVENTCLOCK_MAG.parquet sha16 3b8f5c3b73f42eaf (2,735 kept flushes: flush_id, coin, t0 = close of the first-hit minute, why, rescue_t, cost),
in ~/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/. The rule that made it: PICK_RULE.md (point 1-2: flush minute = a last-minute
forced-selling word very large / huge / extreme on sell_bn, sell_hl, or mkt_sell under its conditions; episodes = flush minutes of one coin
joined when the gap is 5 min or less), plus kept = room_before >= 0.35 (room_before.py: mean |1-min move| over closes t-61..t-1 min, divided by
cost), plus 44 rescued (rescue2.py: |1-min move| >= 3 costs within 3 min). Table source: ONE_PLACE TABLE, layer MAIN, dim "forced", part INTO,
window LAST, read only through guard_v9g (tool_v4).

checks (parquet out; pass lines fixed before the run):
C1 REBUILD: rebuild the flush list from the table words by separate code, from the written rule only (not by reading the old scripts).
   Pass = the same flushes at the same t0, 0 differences; every difference listed with its reason.
C2 LOOK: 10 flushes (HYPE_321 ETH_794 ZEC_618 BTC_748 ETH_451 + 5 drawn by a seed stamped first). Per flush, minutes t0-10 .. t0+5:
   forced selling $ (Binance, HL, market), the forced word per minute, price in costs from t0. Pass (asserted by program, and the page is
   given to STRATEGY to read): t0 is the first very-large+ minute of its episode; no very-large+ minute in the 10 minutes before (else listed as
   "selling already running").
C3 MISSING: 10 random very-large+ forced minutes (seeded) NOT at any t0. Each must get a reason: inside an earlier episode / room_before < 0.35 /
   window touches a closed day / other (listed). Pass = 0 without a reason.
C4 SIZE: per coin, the 10 smallest flushes by forced $ at t0, beside the coin's usual forced $ for that hour (the word's own reference).
   Explain HYPE_321 ($17,923 at t0). Pass = every flush's word agrees with its size vs usual; any disagreement listed.
C5 ROOM: room_before recounted by separate code for all kept flushes. Pass = equal to 1e-9; the 44 rescued: rescue minute recounted.

rules: only the 116 allowed coin-days via guard_v9g, look-back included; nothing from 1 Jun 2026; never sealed/test days; raw data untouched;
parquet out; a disallowed day stops with an error. If C1-C5 fail, the list is NOT used and the failure goes to STRATEGY and the owner as it is.


Addendum (STRATEGY, the owner's yes 20:32:36Z in the STRATEGY thread, via the coordinator 20:33Z): check C6: recompute small, late and keep with separate code from FLOOR_RULE_20261207T203258Z.txt (sha16 e30d771e482857fb) and compare with FLUSH_KEEP_V2_20261207T203258Z.parquet (sha16 c6c7f38d5e9fb243, 2,363 of 2,735), both in work/strategy_handoff/flush10_20261207/; expect 0 differences. keep is a study column, not a cut.


## Lab owner ruling 1 (2026-12-08T10:47:08Z; testlab/rulings/flush_list_check_1.md)
By the night lab owner (labowner), 8 Dec 2026 10:45Z UTC. Source: .

Question (T2 blocked, keeper 10:23Z, same as 7 Dec 21:17Z): the B5 contract takes WORDS.parquet, CLOSES.parquet, ALLOWED.parquet,
ROOM_LIST.parquet, WORD_BANDS.parquet and a per-minute EVENTCLOCK (coin, t, bn_l, hl_l) as files. No lab store holds them, so the
REAL GATE cannot be met at T2 for any test. What does the tool read instead?

Facts checked tonight (read-only):
- guard_v9g exists: ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py
  (the "tool_v4" the ask names). It is a module, not a command: open_table(coin, day, layer, columns) l.152, open_numbers l.157,
  prices(coin, t_from, t_to) l.158, ALLOWED_CD (the allowed coin-days, used l.51). It needs GUARD_V9_RUNID in the environment (l.61).
  testlab/keeper/make_real_cut.py l.17-20 imports it the same way. The block's "no guard_v9g tool exists" is not right.
- The table layer the ask names exists: ONE_PLACE/TABLE/coin=<C>/day=<YYYYMMDD>/MAIN.parquet (seen for BTC 2026-01-15).
- work/strategy_handoff/flush10_20261207/EVENTCLOCK.parquet is not one row per event: it has 248,885 rows = 2,735 flushes x 91
  minutes, keyed by flush_id and m (minute from t0), with bn_l and hl_l among its columns. It has no coin and no t column.
- The room_before values each flush was kept with are stored: FLUSHALL_ROOM2.parquet in the same folder (3,641 rows, columns
  flush_id, coin, minute_t, cost, room_before, ...).
- No store holds the forced word's band definition (WORD_BANDS).

Decision: the contract changes so every input is a store as it is. The tool goes back to B5.
1. --guard GUARD_V9G.py replaces --words, --closes and --allowed-days. The tool imports guard_v9g from the folder of that path (as
   flush_entry --guard and trade_sim --guard do). Per minute forced words, dollars and usual dollars come from
   guard.open_table(coin, day, layer='MAIN', columns=...) (dim forced, part INTO, window LAST, as the ask says). Closes come from
   guard.prices (or the price columns of the table read through the guard). The allowed coin-days are guard.ALLOWED_CD. The real
   column names and types are copied from one MAIN.parquet opened through the guard before B5 is written (RULES.md l.19), never assumed.
   A coin-day the guard refuses stops the run with an error (the guard's own refusal), as the ask says.
2. --eventclock EVENTCLOCK.parquet is read as stored: flush_id, m, bn_l, hl_l. Minute k of C6 is the row with m = k of that flush_id.
   The coin comes from EVENTCLOCK_MAG through flush_id. No coin/t rows are made. A needed m with no row stays a minute_missing fail row.
3. --room-list FLUSHALL_ROOM2.parquet (flush_id, room_before as stored). Its sha16 is stamped at B5 and checked before use, like the
   other three files.
4. --word-bands stays optional. With none given, C4 is FAIL with the note "no word definition given", as decisions.toml C4 already
   says. That is the honest result on real data, not a test written around a missing file. If STRATEGY later hands over the forced
   word definition as a file, it is passed then; the tool does not change.
Nothing here changes what the checks check, their pass lines, the days or the money. Only where the same data is read from changes,
so it is not a question for the owner's goal.

Source, in order: (a) the requester's words, ASK.md l.10: "Table source: ONE_PLACE TABLE, layer MAIN, dim forced, part INTO, window
LAST, read only through guard_v9g (tool_v4)", l.25: "only the 116 allowed coin-days via guard_v9g"; FLOOR_RULE (decisions C6) names
EVENTCLOCK.parquet bn_l + hl_l. (b) The REAL GATE (testlab/keeper/RULES.md l.17-19): real stores, no hand-made
inputs. (c) Earlier rulings on the same question: flush_entry_2 (tests read the stores as they are through guard_v9g, no hand-made
folder) and perf_report_1 / predict_check (a needed input that the contract lacks is a new argument at B5, e.g. --guard).
Why not the other readings: waiting for STRATEGY to write WORDS/CLOSES files makes a hand-made input that the REAL GATE forbids,
and it keeps the tool stuck. Having the builder make those files once and pass them breaks "read only through guard_v9g".
Dropping C4, C5 or C6 would remove checks the owner said go to.

What to do:
- builder4 (B5): change answers.toml command, input, real_days and claims as in 1-4 above (--guard GUARD_V9G.py; no --words,
  --closes, --allowed-days; --eventclock as flush_id, m, bn_l, hl_l; --room-list FLUSHALL_ROOM2.parquet with its sha16; --word-bands
  optional). Update the decisions.toml entries C5 and C6 to name these stores, source
  (C6:). Then B6 (ARCHITECTURE.md: the guard calls), J1 and T1 as the keeper asks.
- tester4 (T2, when the tool comes back to it): rewrite tests/test_flush_list_check.py to the new command. The test_real_ tests pass
  the real guard_v9g path and the real handoff files (EVENTCLOCK_MAG, EVENTCLOCK, FLUSHALL_ROOM2, FLOOR_RULE, FLUSH_KEEP_V2), with
  GUARD_V9_RUNID set, writing only in tmp_path. Refusal tests use a planted guard with guard_v9g's names, as flush_entry
  tests/test_guard_mode.py does. One real test asserts C4 is FAIL "no word definition given" when no --word-bands is given.
  If the keeper holds the T2 file as locked, do not edit it: the TESTLAB seat runs testlab/k _reopen flush_list_check
  tests/test_flush_list_check.py "ruling flush_list_check (labowner 10:45Z)" first.
- If importing guard_v9g is refused in the sandbox (its open log OPENLOG_V9 beside the guard, as in the same_readings T3 case), that
  is a set-up fault, not the contract's: block with the exact error and the lab owner sends it to the TESTLAB seat.

(This ruling answers the block: T2: T2 REAL GATE still cannot be met. The contract inputs WORDS and CLOSES from guard_v9g and a per-minute EVENTCLOCK with t bn_l hl_l have no real store in the lab. The real flush10 EVENTCLOCK is one row per event. No guard_v9g tool exists. The builder must change the contract at B5 or STRATEGY must hand over the stores. 30 tests written and failing with no code. Same cause as 7 Dec 21:17Z)


## Lab owner ruling 2 (2026-12-08T13:22:23Z; testlab/rulings/flush_list_check_2.md)
Ruling 2 on flush_list_check, by TESTLAB, 8 Dec 2026. It answers tester4's T2 block: "MAIN through the
guard has the forced word only as text ... The dollars are in numbers NUM_coin_dim6_forced.parquet bn_l.v1 hl_l.v1 mk_l.v1 with
p10 p90, read only by guard open_numbers, not in the contract. Builder at B5 must name that store and which column is the usual
forced dollars for C4. Also stamp FLUSHALL_ROOM2 ... and EVENTCLOCK ... EVENTCLOCK_MAG has its own room_before column, ruling 1
said it had none". Why the lab owner decides: , only
money and live trading go to him. The tool goes back to B5 (contract), then B6, J1 and T2 as usual.

Facts checked 13:2xZ (read-only, schema and fingerprints only):
- ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/NUM_<COIN>_dim6_forced.parquet (BTC: 377,280 rows), one row per minute t, with
  for each of hl, bn, mk and side l, s: .v1 .v15 .p10 .p90 (double), .mark (string), .t1p90 (double). guard_v9g.open_numbers(p,
  coin, day, columns) opens it (guard_v9g.py l.157; NUM = that folder, l.49).
- shasum -a 256, first 16: FLUSHALL_ROOM2.parquet 114867ebfe0a8d9d, EVENTCLOCK.parquet b17998a205a80f66 (as tester4 says).

Decisions (source for each: 'ruling: testlab/rulings/flush_list_check_2.md'):
1. C2 forced selling dollars per minute (Binance, HL, market) are bn_l.v1, hl_l.v1, mk_l.v1, read with guard.open_numbers on
   NUM_<COIN>_dim6_forced.parquet for the flush's coin and day, only the columns needed. Ruling 1's "dollars from MAIN" is
   replaced; MAIN stays the source of the forced word per minute, as the ask says.
2. Side: "_l" (long positions forced out) is the forced-selling side. This is the lab owner's reading, so it is tested, not
   assumed: on the 10 C2 flushes, at t0, a very large or bigger word on FLUSHALL_ROOM2's sell_bn / sell_hl / mkt_sell must come
   with a non-empty bn_l / hl_l / mk_l mark of the same size word in the numbers store. If that fails, C2 is FAIL with the rows
   named and the tester blocks again with them (never switch to "_s" to make it pass).
3. C4 "the coin's usual forced $ for that hour (the word's own reference)": the word's own reference is not stored (ruling 1
   point 4 stands: without --word-bands C4 is FAIL "no word definition given"). Beside each of the 10 smallest flushes the page
   prints the store's own .p10 and .p90 of that column at t0 as the coin's usual band, read as stored, never recomputed. If
   STRATEGY later hands over the word bands, C4 is judged against them.
4. Stamps: FLUSHALL_ROOM2 114867ebfe0a8d9d and EVENTCLOCK b17998a205a80f66 go into decisions.toml and are checked before use,
   like the other files.
5. room_before comes from FLUSHALL_ROOM2 only (ruling 1 point 3). EVENTCLOCK_MAG's own room_before column is not read (one source
   per reading). Ruling 1's sentence that EVENTCLOCK_MAG has none was wrong and is withdrawn.

(This ruling answers the block: T2: T2: MAIN through the guard has the forced word only as text in column text, no forced dollar or usual dollar column, but the contract reads C2 and C4 dollars from MAIN. The dollars are in numbers NUM_coin_dim6_forced.parquet bn_l.v1 hl_l.v1 mk_l.v1 with p10 p90, read only by guard open_numbers, not in the contract. Builder at B5 must name that store and which column is the usual forced dollars for C4. Also stamp FLUSHALL_ROOM2 sha16 114867ebfe0a8d9d and EVENTCLOCK sha16 b17998a205a80f66. EVENTCLOCK_MAG has its own room_before column, ruling 1 said it had none)


## Lab owner ruling 3 (2026-12-08T13:58:29Z; testlab/rulings/flush_list_check_3.md)
By the night lab owner (labowner), 8 Dec 2026 13:57Z UTC. Source: .

Question (T2 blocked, keeper 13:34:40Z, tester4): the contract reads EVENTCLOCK_MAG cost as a price fraction, but the stored cost
is in percent of price (HYPE 0.13, others 0.17; FLUSHALL_ROOM2 HYPE_321 room 2.0877 = usual_1m_pct 0.27140 / 0.13). Read as a
fraction, every C5 room_before, every rescue move and every C2 price in costs is 100 times too small. What unit does the contract use?

Facts checked (read-only, 13:5xZ):
- The scripts that made the stored values (the ask names them as the rule's source, ASK.md l.8-9):
  work/strategy_handoff/flush10_20261207/room_before.py l.13-14: room = mean(|diff(price)| * 100) over closes t-61..t-1 min, then
  room_before = room / cost. rescue2.py l.11: a1 = |diff(price)| * 100; l.21: cost = 0.13 for HYPE, else 0.17; l.33: shock = move / cost.
- The prices come from guard_v9g.prices (guard_v9g.py l.158 -> guard_v8.py l.46-52), which returns PX_<COIN>.npy, and that file is
  "the log price per 3-second bin" (${DATA_DRIVE}/LAB_DATA/models/block2_trigger/2A_situation/v3/code/build_2a_v3.py l.9).
  The minute close is the last 3-second bin of the minute (both scripts take index 19::20).
- So the stored move is 100 x |ln close(k) - ln close(k-1)|, a log move in percent, and cost is a percent. This also agrees with
  the lab's other tools: cost is 0.17 percent and HYPE 0.13 percent (rulings cost_model_1 point 5, what_matters_2, rule_sweep_1).
- I could not open the parquet files tonight (a read needed an approval nobody can give). The unit is settled by the code and
  the guard's own source, not by a recount.

Decision: the tool goes back to B5. The unit is stated in the contract:
1. cost (EVENTCLOCK_MAG, FLUSHALL_ROOM2) is read as stored, in percent of price (0.13 = 0.13 %). Never divided or multiplied
   to a fraction.
2. The one-minute move is move_pct(k) = 100 x |ln close(k) - ln close(k-1)|, where guard_v9g.prices already returns ln price
   (PX_<COIN>.npy) and close(k) is the last 3-second bin of minute k (the bin ending at the minute's close). The tool never
   takes exp() and never uses close(k)/close(k-1) - 1: at the C5 pass line of 1e-9 the simple return and the log move differ
   (by about move^2/2, near 5e-6 on a 0.3 % minute), so only the log move can pass against the stored values.
3. room_before = mean of move_pct over the 60 moves inside closes t0-61 .. t0-1, divided by cost (percent / percent).
   rescued: some move_pct within the 3 minutes after t0 >= 3 x cost. C2 price in costs from t0 = 100 x (ln close(m) - ln close(t0)) / cost, signed.
4. Nothing else changes: same checks, pass lines, days, stores. This is a unit, not a new meaning, so not a question for the owner's goal.

Source, in order: (a) the requester's words: ASK.md l.8-9 names room_before.py and rescue2.py as the rule ("room_before.py: mean
|1-min move| ... divided by cost", "rescue2.py: |1-min move| >= 3 costs"); those scripts are the requester's own definition and
use percent log moves and percent costs. (b) Standard method: log return in percent (100 x Δ ln p), the usual one-period return
for price series. (c) The lab's own files: build_2a_v3.py l.9 (PX is ln price), cost_model_1 point 5 (cost 0.17 % / HYPE 0.13 %).
Why not the other readings: cost as a fraction makes every room 100x too small and kills the 0.35 keep line for every flush; a
simple return (ratio - 1) cannot meet the 1e-9 pass line against values made with the log move.

What to do:
- builder4 (B5): in answers.toml input and in decisions.toml "room_before and kept" and "rescued", replace "|close(k)/close(k-1) - 1|"
  with points 1-3 above (cost in percent as stored; move_pct = 100 x |Δ ln close| from guard_v9g.prices, which is ln price; close =
  last 3-second bin of the minute). Add the C2 "price in costs" formula to the C2 decision. Source of each line:
  'ruling: testlab/rulings/flush_list_check_3.md' beside the ask's id. Then B6 (ARCHITECTURE.md: the unit and the close bin), J1, T2.
- tester4 (T2): the tests already use move in costs = 100 x absolute (log) move / cost; keep that, and name the unit in the test
  names or docstrings from the new decisions. The T2 file is not locked yet, so no reopen is needed. A test_real_ test should
  check one stored value, e.g. HYPE_321 room_before 2.0877 recounted within 1e-9.

(This ruling answers the block: T2: T2: the contract says EVENTCLOCK_MAG cost is a price fraction but the stored cost is in percent of price. FLUSHALL_ROOM2 HYPE_321 has room 2.0877 equal to usual_1m_pct 0.27140 divided by cost 0.13 and the largest EVENTCLOCK_MAG cost is 0.17. Read as a fraction every C5 room_before and rescue move and every C2 price in costs is 100 times too small. Builder at B5 must state the cost unit in input and decisions room_before and rescued. Tests are written with the move in costs as 100 times the absolute move over cost and are not locked until the contract says it.)


## Lab owner ruling 4 (2026-12-08T13:59:06Z; testlab/rulings/flush_list_check_4.md)
Ruling on flush_list_check, by TESTLAB, 8 Dec 2026. It answers the tester's T2 block: "the contract says
EVENTCLOCK_MAG cost is a price fraction but the stored cost is in percent of price ... Builder at B5 must state the cost unit".

The tester is right. Measured now on ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/EVENTCLOCK_MAG.parquet:
cost is 0.17 for BTC, ETH, SOL and ZEC (357, 677, 475, 877 flushes) and 0.13 for HYPE (349): the measured round trip in
PERCENT of price (the cost model's ask: "0.17%, HYPE 0.13%"). FLUSHALL_ROOM2 HYPE_321 room 2.0877 = usual_1m_pct 0.27140 / 0.13
agrees. So one cost is cost/100 of the price, and a price move in costs = 100 x |p1/p0 - 1| / cost (= move in percent / cost).

To the builder, at B5 (the open step): write this unit in answers.toml input (cost: percent of price, 0.17 means 0.17%) and in
decisions.toml for room_before and rescued (the formula above, with an example: a 0.34% move of a 0.17 coin is 2 costs). Then
testlab/k check; J1 and T2 follow, and the tester locks the tests once the contract says it.


## Lab owner ruling 5 (2026-12-08T14:35:47Z; testlab/rulings/flush_list_check_5.md)
By the night lab owner (labowner), 8 Dec 2026 14:34Z UTC. Source: .

Question (flow guard, 14:12:45Z): flush_list_check is at Y1, waiting for the owner's yes before real days. Does ASK.md
already hold the owner's yes covering real days?

Decision: yes. His yes is already in ASK.md and covers real days. Y1 can be applied with that id. No new question goes to him.
- ASK.md l.1-2: "the owner's go:, answering STRATEGY's
  20:23Z message listing these four checks."
- The checks he said "go" to are checks on real days: ASK.md l.10, "Table source: ONE_PLACE TABLE ... read only through
  guard_v9g (tool_v4)", and l.25, "only the 116 allowed coin-days via guard_v9g, look-back included; nothing from 1 Jun
  2026; never sealed/test days". So the yes is for these real days and these limits, and for nothing beyond them.
- Check C6 is covered by his second yes, 20:32:36Z in the STRATEGY thread (ASK.md l.29). Its decisions.toml source is
 (ruling 1).
- The same as before: flush_entry's Y1 was applied at 07:17:13Z from the yes in its own ASK.md, on the allowed days
  (testlab/tools/flush_entry/.keeper/owner_yes.txt).
- Rulings 1-4 changed only where the same data is read from and its unit. They did not change the days, the money or the
  checks, so the yes still covers this contract.
Why not the other readings: asking the owner again would hold up a tool he has already said "go" to, and that is not a money or
live-trading choice. Reading "go" as a yes only
fake data does not work, because the ask names only real stores and the guard's allowed days.

What to do:
- TESTLAB seat (or the flow guard): testlab/k _yes flush_list_check
  "go (20:24:43Z, to STRATEGY's four checks on the 116 allowed coin-days via guard_v9g); C6: yes 20:32:36Z"
- builder4: B7 comes next, under the contract as rulings 1-4 left it. The real days are only the guard's allowed coin-days.
  A day the guard refuses stops the run with an error.


## Lab owner ruling 6 (2026-12-08T19:04:33Z; testlab/rulings/flush_list_check_6.md)
By the night lab owner (labowner), 8 Dec 2026 19:04Z UTC. Source: .

Question (flow guard; at B7 since 17:40Z): what is slow, and what must change?

What happened (from .keeper/state.json runs and testlab/keeper/real_runner.py):
- 17:47Z, 18:00Z, 18:20Z, 18:41Z: four B7 checks ended in "WAIT: test_real_* ... ready within about 10 minutes". The real runner
  died each time on TimeoutExpired and left the request, so builder2 never saw a result. That was a lab fault; the TESTLAB seat
  fixed it at 18:42Z (real_runner.py l.59-62, 73-81).
- 19:01:18Z: the first visible result: "test_real_* stopped at the 900 s limit (finished before the stop: none)"
  (real_runner.py l.15, REAL_LIMIT_S = 900). .keeper/real_run.log shows that the `real` fixture
  (tests/test_flush_list_check.py l.699-708) was still running the tool on the full list when it was stopped. The fixture's own
  timeout is 3000 s, but the keeper allows 900 s.

Decision: the tool stays on B7 (NONE). The fix is in the code. The tests and the contract stay as they are.
1. The real run must be the full list. The ask (ASK.md l.5, l.13-23) checks all 2,735 kept flushes: C1 rebuilds every flush and C5
   recounts every room. The tool pins its inputs by sha16 (src l.37, l.121). The locked test asserts C5 n_cases == 2735
   (l.720). A "smaller real slice" would empty C1 and C5 and need a B5 contract change and a reopen. So no slice.
2. The whole real run (all six checks, through the real guard) must finish within 900 s. Aim for 600 s or less, the same bar as
   the locked planted-world speed test (l.693-695), so the keeper's runner keeps some headroom.

Source: the keeper's limit (real_runner.py l.15, l.78-80: "run the tool on a smaller real slice ... or make the tool faster"),
and point 1 above. Only the second way is open. This is the same as compare_1 and doc_check: a step over the 900 s limit is fixed
inside the step that owns the slow part, not by moving the limit.
Why the other readings are worse: a smaller fixture breaks C1/C5 and the sha pin, which costs a B5 round and a reopen for nothing.
Moving the 900 s limit is the keeper's (TESTLAB's), not a ruling. Waiting does not help, because the same code gives the same
stop.
Nothing here changes the owner's goal: the days, the coins and the money are untouched.

What to do:
- builder2 (B7): make the full real run fast. Seen in src/flush_list_check.py (I could not measure it on the real stores tonight,
  so measure before you change anything):
  a. World.episode_of (l.358-359) scans every episode of the coin, and runs `t in e` on a list, for every lookup. C1, C2 and C3
     call it per flush or per minute. Build a dict minute -> episode once in World.__init__.
  b. Store.words (l.228-238) turns 116 coin-days of MAIN rows into Python dicts row by row, and runs level() regexes per minute
     per column (l.278-298, l.355). Keep it columnar (pyarrow compute, or one pass with the filter already pushed into the
     guard), and parse each distinct text once (cache level()/word() by text).
  c. room_before and rescue_t (l.317-335) are 61 + 3 dict lookups per flush. That is cheap, so leave them unless your timing
     says otherwise.
  Time each phase in the planted world with k test (test_speed_* prints `took`), and print one line per phase to stderr
  (words read, episodes, C1..C6, write). Then k check. If the real run still stops at 900 s after a and b, write a plain block
  that names the slow phase in your timing. That goes to TESTLAB, with the guard read counts (116 MAIN reads, numbers per day,
  one prices call per run of days).
- tester4: nothing. The tests stay locked as they are.


## Lab owner ruling 7 (2026-12-08T20:05:07Z; testlab/rulings/flush_list_check_7.md)
Lab owner ruling (TESTLAB seat, the lab owner, 2026-12-08T20:05Z). Source: 
(): the lab owner defines, the abilities implement. Read before this:
ruling 6 (testlab/rulings/flush_list_check_6.md, the night lab owner, the 900 s real run), and rulings 1-5.

This answers the block at V1: "V1: FAIL on real days (real_second: score 0.7143 below the stamped line 1.0). A FAIL stays a
FAIL; the owner reads it."

What the verdict says (receipts/REAL_FIRST.parquet and REAL_SECOND.parquet, read at 20:05Z): C1, C3, C5, C6 and summary
agree with the recount in both halves (0 rows off: C1 4,042 and 3,703 cases, C5 and C6 1,515 and 1,220). C2 and C4 are not
differences: the judge's recount stopped on "FileNotFoundError: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/
NUM_SOL_dim6_forced.parquet" (first half C2 and C4, second half C4) and "... NUM_HYPE_dim6_forced.parquet" (second half C2).
The numbers store holds NUM_<coin>_dim6_forced.parquet for BTC, ETH and ZEC only. The tool follows ARCHITECTURE.md 5.4 for
such a coin (src/flush_list_check.py l.247-254: no file -> its dollars and marks stay empty, and every row that needs them is
a fail row, never 0). The judge must recount the same rule, not stop. So 5 of 7 is the judge's fault, not a FAIL of the tool.

What to do (tester4, step V1; the judge is yours and is not locked):
1. In judge/recount_real.py (Reader.num_day), a coin with no NUM_<coin>_dim6_forced.parquet in the guard's NUM folder gives no
   numbers rows (as the tool), and C2 and C4 then check that the tool wrote, for every case of that coin in the half, a fail
   row with empty dollars (usd_bn / usd_hl / usd_mkt in C2, usd_t0 / usual_p10 / usual_p90 in C4), never 0 and never a value.
   A row of that coin with a number is a row off. Every other check stays as it is.
2. Then testlab/k check at V1: the runner runs both halves again.
The halves, the line 1.0 and the card stay as stamped.

For the requester (STRATEGY): forced dollars for SOL and HYPE are not in the numbers store, so C2 and C4 on those coins show
fail rows by design. That is a data gap to fill, not a fault of this tool.

(This ruling answers the block: V1: FAIL on real days (real_second: score 0.7143 below the stamped line 1.0). A FAIL stays a FAIL; the owner reads it.)


## Lab owner ruling 8 (2026-12-08T20:08:56Z; testlab/rulings/flush_list_check_8.md)
Lab owner ruling (TESTLAB seat, the lab owner, 2026-12-08T20:08Z). Source: 
(): the lab owner defines. Follows ruling 7 (testlab/rulings/flush_list_check_7.md).

This answers the block at V1: "judge fixed per ruling 7 but k check still answers A FAIL stays a FAIL real_second 0.7143 and
does not run the halves again. TESTLAB seat must clear the old V1 verdict so the runner reruns both halves".

The tester is right: the keeper kept the old FAIL after ruling 7 reopened V1. I read that FAIL (ruling 7: the judge stopped on a
missing NUM_<coin>_dim6_forced.parquet; C1, C3, C5, C6 and summary agreed in both halves). The keeper now clears a kept FAIL
when a lab owner ruling reopens V1, and keeps it on record (state verdicts_cleared, with this ruling; its receipts stay):
installed 20:08Z through the install gate, proof testlab/proofs/V1_VERDICT_CLEAR_TEST_20261208T200845Z.txt.

What to do (tester4): testlab/k check at V1. The runner runs both halves again on the fixed judge; the line stays 1.0.

(This ruling answers the block: V1: V1: judge fixed per ruling 7 but k check still answers A FAIL stays a FAIL real_second 0.7143 and does not run the halves again. TESTLAB seat must clear the old V1 verdict so the runner reruns both halves)


## Lab owner ruling 9 (2026-12-08T20:31:02Z; testlab/rulings/flush_list_check_9.md)
By the lab owner (TESTLAB), 8 Dec 2026 20:31Z UTC. Source: and 11:11Z (the lab runs on its own; only money and live trading are his).

Answers the X1 block (the fresh agent's trial failed, 20:22:20Z, receipts row 113): "0 output parquet ... agent said: The tool ran but refused my small input at its first gate, as the documents say it should."

Decision: the block was a fault of the door, not of the tool. X1 runs again on the changed door.
- Why it failed: door.py told every fresh agent to make a small input. This tool refuses any input that is not the stamped real file (src/flush_list_check.py check_sha16, exit 3 before anything runs), as rulings 1 and 2 require ("every input is a store as it is", its sha16 checked before use). The agent did what the documents say. The night lab owner found the same (ops/labowner/20261208T202306Z_for_testlab.md). Rulings 7 and 8 (the V1 judge fix and the cleared FAIL) are untouched: V1 passed at 20:20Z, real_first 1.0 and real_second 1.0.
- Door change, installed 20:30:43Z through testlab/keeper/lab_install.py (proof testlab/proofs/X1_PINNED_TRIAL_TEST_20261208T203033Z.txt, 16 of 16; the old door fails 6 of those checks): a card that pins its inputs (a sha16 with its 16 hex in input or real_days, or "Real values:" in the command) now gets a trial that runs the card's command on the named real files, read only, with its output in the trial's out/ folder, within 1500 s (900 s for other tools). A trial past its limit is a failed trial, no longer a crash of the door. The agent's whole reply is kept in .keeper/x1_trial_<UTC>.json, and the block names that file.
- Why not the other readings: dropping the sha16 gate (back to B5) would break the ask and rulings 1 and 2. A ruling text alone cannot help: the fresh agent never reads ASK.md, only the card, SCOPE.md and ARCHITECTURE.md.

What to do: nothing for the builder or the tester. No code, test or document changes. The door reruns X1.

(This ruling answers the block: X1: the fresh agent's trial failed: 0 output parquet in /var/folders/76/8vnyx_fj3db9p2s5fr3vz5g80000gn/T/fresh_trial_ztkvnrls/out; the card's outputs not named found: ; command named in the reply: True; code unchanged: True; agent said:)
