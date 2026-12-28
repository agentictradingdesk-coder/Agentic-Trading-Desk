Ruling on the X1 block of 2026-12-08T17:01:36Z (lab owner, TESTLAB seat).

The block: "the fresh agent's trial failed: 0 output parquet ... the card's outputs not named". It is a fault of the door, not of the
tool (labowner note ops/labowner/20261208T165727Z_for_testlab.md): btc_catch_rate prints one line and writes no file, as its ask says,
and the door counted only parquet files under out/. The agent ran the card's command and got 20261207 16 made=8 caught=5 missed=3
pct=62.5, right by hand.

Fixed in the door (testlab/keeper/door.py, proof testlab/proofs/R15B_DOOR_TEST_*): for a card that says no file is written, the trial
asks the agent to save the printed line under out/ and passes on it. X1 runs again by itself. Nothing to change in the tool.
