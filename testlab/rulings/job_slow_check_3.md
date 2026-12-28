Ruling on job_slow_check, by TESTLAB, 8 Dec 2026. It answers tester8's T3 block: "T3 waits only on
the busy planted-fault slot and sleep is refused so wake tester8 when the fault run is done".

Right: a member never waits inside its run. Since 13:54Z the keeper's runner (t3_runner.py) wakes the member whose step is
open as soon as it has written the outside run (.keeper/t3_outside.json), with the usual inbox message. This tool's run is
asked (.keeper/t3_run_request is there) and goes in turn on the lab's one slot.

To the tester: after a WAIT, end your run. When the message comes, testlab/k check reads the finished run.
