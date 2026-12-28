# Procedure change request: release procedure
from: TESTLAB (lab owner), 2026-12-09
file: docs/procedures/RELEASE_PROCEDURES.md
why: asked for a procedure to release tools once tested; six tested tools were never released (failed once, unseen) and finished tools were called from work folders (MODEL1), so MODEL1 could not be deleted.
evidence: ops/flow_guard/release.log, ops/flow_guard/release_held_trade_sim, work/strategy_handoff/flush10_20261207/rescue2.py.pre_REPOINT_20261209T115617Z, testlab/move_out_of_model1/repoint_guard.py
what changes: a new procedure page; a new lab program testlab/keeper/release_watch.py (held list with reasons, notes, retry after a fix, calls from work folders); the flow guard runs it every minute and gives each release its own log.
how we will know it works: test_release_watch.py on a planted lab (fails with no release_watch.py, passes with it); the page test fails with no page; the flow drill passes with the new guard.
