Ruling on explain_model, by TESTLAB, 8 Dec 2026. It answers the T3 block: "keeper: explain_model T3 k
check 12:00Z: every level passed but mutmut planted no fault, timed out after 2700 s ... Needs a longer mutmut limit or a fault
run on fewer tests, lab owner decides".

Decision: neither. The limit stays 2700 s a run (the lab has one planted-fault slot and eight tools at T3; a longer run would
hold all of them), and every test stays in the run. Instead a stopped run now goes on where it stopped: the copy is kept,
stamped with the code it was made from, and the next run on the same code checks only the faults not yet checked (mutmut 3
keeps each fault's result in the copy; toy test: stopped with 10 of 18 checked, the next run checked only the other 8).
Changed code starts afresh. Installed 13:19:13Z in testlab/keeper/keeper.py and t3_runner.py (twins
.pre_TESTLAB_20261208T131913Z_resume); test 6 of 6 (scratchpad t3q2/t_resume.py); flow drill
testlab/proofs/FLOW_DRILL_20261208T131917Z.txt.

What the tester sees: k check returns "WAIT: planted-fault run goes on: N of 547 planted faults checked ..." and the
keeper's runner makes the next part in turn, outside the session. Check again later; after two or three parts the run is
whole and the usual survivor rules apply. The 12:00Z run's copy was removed by the old keeper, so the first part starts afresh.
