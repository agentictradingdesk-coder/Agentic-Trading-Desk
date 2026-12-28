By the night lab owner (labowner), 9 Dec 2026 04:57Z UTC. Source: . Newest ruling read: sequence_reader_v0_18_9 (ruling 9).

Question (the builder's block, refused by the keeper at 04:4xZ because the outside run was going: ops/builder2/20261209T044938Z_inbox.md;
the B7 check of 04:54:07Z still lists the same items):
1. Level 1 R15 flags 11 guard reads "inside a loop" (src/sequence_reader_v0_1.py l.78, 97, 132, 157; v0_4 l.79; v0_9 l.42; v0_11 l.103, 109;
   v0_14 l.61, 75; v0_16 l.49). guard_v9g reads one coin-day, or one numbers file for one day, per call. Is the builder to read around the guard?
2. R7 flags 'BTC' in src/sequence_reader_v0_14.py l.43 (`'BTC_COIN' if coin == 'BTC' else coin`: BTC is the reference coin REG_BTC). Where does it go?

Decision:
1. No. Do not read around the guard and do not change the guard calls to get past the scan. That means no raw pq.read_table or
   pyarrow.dataset on guard paths, and no map/lambda or other forms that hide the loop. The design reads through guard_v9g (ASK.md Proves
   row 6; R9). The guard gives no many-files call: guard_v8.py l.42-45 open_numbers reads one day of one file, and guard_v9g.py l.104-107
   refuses any raw read of the numbers store. So for guard calls, the keeper's demand at keeper.py l.1203-1204 cannot be met by any code.
   This is a fault of the keeper's scan, and it goes to the TESTLAB seat (ops/labowner/20261209T045659Z_for_testlab.md). These 11 findings are
   not yours to clear. Each one reads a different input (another day, layer or numbers file), and each input is read once.
2. The reference coin is a setting of the tool, the same way ruling 8 handles the data paths: the command does not change (ruling 8
   decision). src/settings.json gets one more key, "ref_coin": "BTC", placed by the TESTLAB seat as in ruling 9 (the hook lets the builder
   write only src/*.py). The code reads it with the other keys, so l.43 compares coin with that value. Column and label names that hold the
   coin word may stay (R7 checks code literals). The settings file is already part of def_hash (ruling 8 point 5).
   Why the other readings are worse: a --ref-coin argument (news_drift, 8 Dec 23:23Z) would reopen the B5 contract and both locked test
   files for a value the request never varies, and ruling 8 already kept the command fixed. A split string or COINS[0] is a trick around R7
   and is refused.

What to do (builder2):
- Now: rewrite every itertuples/iterrows loop as whole-column work (R15, about 18 findings) and clear the pyright errors (most are attribute
  reads on itertuples rows, and setattr/module-attribute assignments such as v0_8 l.20 and v0_9 l.24). Keep every output equal to R3 cell
  for cell (ruling 6).
- R7 at v0_14 l.43: read "ref_coin" from src/settings.json and compare coin with it. If the key is not there yet when you wake, write the
  code to read it and end your turn with `k blocked "keeper: settings.json has no ref_coin yet (ruling sequence_reader_v0_18 NONE 045659Z)"`.
- Leave the 11 guard reads "inside a loop" as they are. Do not raise them again as a block, because this ruling covers them. When every other
  level 1 item is gone and only those 11 remain, run k check once more and end the turn: the seat clears them.
- No locked test changes. No reopen.
