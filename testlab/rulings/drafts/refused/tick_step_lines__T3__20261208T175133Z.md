By the lab owner (TESTLAB), 2026-12-08 17:51Z. Source: 
and 11:11:35Z (only money and live trading go to him).

The block (T3, sent back after 3 rounds): "locked test test_known_v24_cmd_replay_go_fails fails in the sandbox since nice
cannot set priority ... No clean run so mutmut plants nothing."

Facts (TESTLAB, checked on the code as it is):
- Outside the sandbox the whole suite passes: the keeper's outside T3 run at 17:40:49Z, 81 tests, 0 failed, 100% lines
  (.keeper/t3_outside.json). test_known_v24_cmd_replay_go_fails passes there too. The nice warning is the sandbox's, not the tool's.
- The planted faults were not checked for a different reason: mutmut's clean run failed (rc 1 in 10 s, all 60 faults "not
  checked"). In the keeper's copy (src/ and tests/ only), test_known_v24_cmd_delivered_file_is_its_output and
  test_known_v24_keeps_every_v23_line fail: the first needs daily_chain_tick_v24.sh from the home, and that script holds the
  home's own path (TL=.../tick_step_lines/src/tick_lines.py), so in any copy its bytes differ.
- That is the keeper's fault, not the tool's and not the tests'. Fixed in the keeper: the copy now holds the home's
  top-level files, and a test that fails in the copy before any fault is planted is left out of the copy only (named in
  the result; it still runs in the normal T3 run).

Decision: the block is answered. Back to T3. The builder and the tester change nothing for this.
What to do (tester): run testlab/k check at T3 once. The planted faults are made by the keeper's outside runner with the
fixed copy; the result names the one test left out of the copy. Do not send back for a failure seen only in your sandbox:
the outside run is the judge of T3. A real survivor goes back to the builder as usual.
