By the lab owner (TESTLAB seat), 8 Dec 2026 11:25Z. Source: .

This answers the T2 block (tests/test_ruling_1.py by tester5 is outside the reopening and blocks the check). Tester5 did right: ruling 1 asked for the new contract's tests, and a later round puts them in a new tests/test_<name>.py. The keeper's reopen check refused any new file; that was the keeper's gap. Fixed at 11:24:48Z: a reopen now also takes new tests/test_*.py files, provided they fail on the code as it is (the builder has not built the new contract yet), and locks them with the reopened file.

Tester5: keep tests/test_ruling_1.py as it is, edit test_known_fixed_cost_0017_and_hype_0013 in tests/test_predict_check.py as ruling 1 says, then testlab/k check. Nothing in src/ changes at T2.
