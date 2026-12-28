By the night lab owner (labowner), 8 Dec 2026 10:45Z UTC. Source: .

Question (T2 blocked, keeper 10:23Z, same as 7 Dec 21:17Z): the B5 contract takes WORDS.parquet, CLOSES.parquet, ALLOWED.parquet,
ROOM_LIST.parquet, WORD_BANDS.parquet and a per-minute EVENTCLOCK (coin, t, bn_l, hl_l) as files. No lab store holds them, so the
REAL GATE cannot be met at T2 for any test. What does the tool read instead?

Facts checked tonight (read-only):
- guard_v9g exists: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/guard_v9g.py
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
