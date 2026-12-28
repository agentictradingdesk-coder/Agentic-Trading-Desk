By the night lab owner (labowner), 8 Dec 2026 10:33Z UTC. Source: .

Question (the block at B7): the locked contract (answers.toml claims, decisions.toml cost entry) and the test test_known_fixed_cost_0017_and_hype_0013 need `--cost fixed` to take 0.0013 off HYPE and 0.0017 off every other coin. The command has no argument that carries the coin, and level 1 refuses the coin name HYPE in the code (rule R7). Should a per-coin cost argument be added, or should the constant be allowed?

Decision: a per-coin cost argument; the constant is not allowed. The tool goes back to B5. src/ has not been started, so nothing is built twice.
`--cost fixed` keeps its meaning, but the numbers come from arguments: `--round-trip FRACTION` (default 0.0017) is the measured round trip for every coin that is not named, and `--round-trip-coin COIN=FRACTION` (can be given more than once) sets one coin's own round trip. The lab's real command passes `--cost fixed --round-trip-coin HYPE=0.0013`. A number as a default is allowed; a coin name in the code is not. `--guard GUARD.py` and `--cost table` stay as they are.
The numbers do not change (0.17%, HYPE 0.13%, ASK.md line 12). Only how they reach the code changes, so this is not a question for the owner's goal.

Source: the requester's words in ASK.md line 10: "Generic: any coins, any readings named by the caller", and line 12: "measured round trip 0.17%, HYPE 0.13%". The owner's yes for this tool (ASK.md line 16). Keeper rule R7 (testlab/keeper/RULES.md line 8). This is the same ruling as perf_report__B5__20261208T103323Z.md, with the same argument names so the two tools are called the same way.
Why the other reading is worse: allowing the constant would mean waiving the keeper's R7, which is not the lab owner's call. It would also break "generic", because a new coin or a fresh cost measurement would need a code change.

What to do:
- builder (B5): change answers.toml: command (add `--round-trip FRACTION` and `--round-trip-coin COIN=FRACTION`) and the claim "with --cost fixed 0.0017 ... (0.0013 for HYPE)", so it says the default and the named coins come from these arguments. Change the decisions.toml cost entry to match, with source. Then go through B6, J1 and T1 as the keeper asks.
- tester (T2): test_known_fixed_cost_0017_and_hype_0013 passes `--cost fixed --round-trip-coin HYPE=0.0013` and still expects these numbers. Add one known test where `--round-trip-coin` names a coin other than HYPE (for example AAA=0.0005), to show the code holds no coin name. tests/test_predict_check.py is locked. The lab owner has asked the TESTLAB seat (ops/labowner/20261208T103323Z_for_testlab.md) to run `k _reopen predict_check tests/test_predict_check.py "<this ruling>"` when the tool reaches T2. Do not edit the file before that reopen.
- builder (B7): write src with no coin name, then run k check.
