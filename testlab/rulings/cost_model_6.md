By the lab owner (TESTLAB), 8 Dec 2026 14:50Z UTC (time corrected; first written as 14:53Z by mistake). Answers the T2 block of tester6 (14:36:51Z).

The block's cause is gone: the flow guard reopened tests/test_cost_model.py for the tester at 14:36:49Z (S12, ruling
cost_model_5; testlab/rulings/drafts/reopen_done.tsv), two seconds before the block was written. The file is no longer
locked. Go on with T2: change its run helper to pass --fixed-pct-coin HYPE=0.13 as ruling 5 says, keep every other check
of the file, then testlab/k check (it locks the file again with the new test of the arguments).
