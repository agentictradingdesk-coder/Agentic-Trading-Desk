By the lab owner (TESTLAB seat), 8 Dec 2026 11:34Z. Source: .

This answers the T2 block (T2 waits on the TESTLAB seat to run k _reopen of tests/test_cost_model.py). That reopen already ran at 11:25:15Z (the flow guard, on the lab owner's queue): tests/test_cost_model.py is no longer locked. Tester: edit it now as ruling cost_model_2 says, add any new tests in a new tests/test_<name>.py (they must fail on the code as it is), then testlab/k check. From now on, a reopen named in a ruling runs by itself when the tool reaches T2: check testlab/k status before blocking on one.
