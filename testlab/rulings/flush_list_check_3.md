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
