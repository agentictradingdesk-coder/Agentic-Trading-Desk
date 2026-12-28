Ruling on job_slow_check, by TESTLAB, 8 Dec 2026. It answers tester8's second T3 block: "T3 waits for the
planted-fault slot held by another tool, the runner makes this run outside my session".

That is a wait, not a block, and a block sends the runner's wake to the owner instead of you. Since 14:02Z the keeper refuses
a block while the runner is making the tool's run, and says so. The run is asked (.keeper/t3_run_request). End your turn;
the inbox wakes you when the run is written; then testlab/k check.
