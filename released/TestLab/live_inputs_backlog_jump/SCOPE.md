# SCOPE: live_inputs_backlog_jump

## Job
A rule for live_inputs main that, as ASK.md's Job says, "when it is behind by more than N minutes, it jumps to the newest minute, marks the skipped minutes \"not built live\"" and "never publishes an old minute as if it were now", asked both at the start (the self-fill) and at each turn of the loop (ASK.md, Design, Steps inside the tool 2 and 3).

## Not its job
- "It does not fill the skipped minutes (the nightly build has them)." (ASK.md, Request, Not its job)
- "It does not restart anything." (ASK.md, Request, Not its job)
- The request also says "It does not change the cold or warm start steps". The lab owner's design, written after the request and in the same ASK.md, changes two start points on purpose: "Start: the self-fill asks the rule instead of going back to the first missed minute" (Steps inside the tool 2) and "Start kind: MAX_GAP_S becomes 7,200 s, the same limit as a planned stop" (Steps inside the tool 6). This scope follows the design, so those two changes are in its job. Nothing else in the cold or warm start steps changes, and if ll_warm_v1.py or the kit depend on the 120 s limit, "the block comes back to the lab owner" (ASK.md, Meanings decided, Why was an unplanned stop limited to 120 s).
- It does not change the released edition: "the released file is never changed" (ASK.md, Reuses).
- It does not recompute a minute's values: "the edition must publish the same values as V0_14_15 for every minute both publish" (ASK.md, Never recompute).
- It does not install the edition or restart the live jobs: "Scribe releases the edition by the release procedure; the restart of the live jobs needs the owner's yes" (ASK.md, Meanings decided, Who installs it).

## Who calls it
"Builder of live_inputs (next edition after LIVE_LIVE_INPUTS_V0_14_15), live layer and the screens: they decide to show \"not built live\" instead of a late minute." (ASK.md, Who uses it and for which decision). Inside the next edition, the main runner's start (the self-fill, changed on purpose by the design's step 2) and each turn of its loop ask the rule before they tick (ASK.md, Steps inside the tool 2 and 3).
