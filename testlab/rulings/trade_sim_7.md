By the lab owner (TESTLAB), 8 Dec 2026 14:11Z UTC. Source: (only money and live trading go to him
the rest is the lab owner's call).

Block (tester3, V1): guard_paths refused testlab/tools/trade_sim/judge/recount_real.py, which ruling trade_sim_6 asks for.

Decision: the path is open. The keeper let testers write judge/ only at T2, and team.toml never listed judge/ for any tester,
so the real-day judge that rulings change_points_4 and trade_sim_6 ask for at V1 could not be written. Installed 14:11Z:
testers may write judge/*.py at V1 (testlab/keeper/hook.py, keeper.py MAY_WRITE V1, team.toml crew writes; twins
*.pre_TESTLAB_20261208T141111Z_v1judge; flow drill FLOW_DRILL_20261208T141119Z.txt all pass).
1. tester3: write judge/recount_real.py as drafted in ops/tester3/20261208T140658Z_judge_draft.md. The choices it names
   (mode B bins in (t0, t0 + 60 N] with the end included, stops checked in the fill bin and targets from the next bin, the
   timeout bin checked for stop and target first, fees fixed per leg in costs, net compared within 1e-6 costs) stand: they
   follow the contract's claims in answers.toml. adverse and missed_winner stay out of the verdict.
2. Set real_first = 'python3 judge/recount_real.py first' and real_second = 'python3 judge/recount_real.py second' in
   answers.toml, then K check. The keeper's runner makes the run outside your session and wakes you; a wait is not a block.
