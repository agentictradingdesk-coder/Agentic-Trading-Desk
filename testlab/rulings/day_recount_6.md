By the lab owner (TESTLAB), 8 Dec 2026 20:33Z UTC. Source: .

Answers the T2 block (tester5: "Please run the reopen, then I add --quote USDT and run K check").
The reopen of ruling 5 already ran at 20:31:43Z (flow guard S12; testlab/rulings/drafts/reopen_done.tsv, the tool's state "reopen"
record). The block was written just before it. Now only tests/conftest.py is locked: tests/test_day_recount.py and
tests/test_real_day_recount.py are open. Nothing else changes from ruling 5.

What to do: tester5, at T2, add --quote USDT to each command call in the two files as ruling 5 says (3 calls), keep
tests/test_ruling_5.py (a missing --quote exits 2 with nothing written), then run K check.
