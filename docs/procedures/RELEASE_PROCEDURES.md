# Release procedure: tested tools are released, and called only from the release (V1, 9 Dec 2026)

Why: finished tools live in the released folder and the GitHub lab folder, the permanent places every tool is called from;
this procedure releases a tool once it is tested.

Why: on 9 Dec six tools had passed every step and were never released (the release failed once, the failure sat in a shared log
that did not name the tool, and nobody read it), and Sleuth's 48 scripts, the keeper and 17 released tools called the day guard
from a work folder (MODEL1/tool_v4), so MODEL1 could not be deleted.

## The rules
1. **A tool is finished only when it is released.** "All steps passed" is not the end: the release in
   `~/volat_release/<Area>/<tool>/current` and the copy in the GitHub lab folder (`~/dev/trading_lab/work/_candidates/<tool>`,
   committed by the owner) are.
2. **Every tool is called from its release only**: `~/volat_release/<Area>/<tool>/current/src/...`. Never from a dev home
   (`testlab/tools/<tool>/src`), a work folder or a model folder. The day guard: `~/volat_release/TestLab/day_guard/current/src`.
3. **A release that fails is an open case**, never a log line.
4. **A fix is a new edition.** An installed edition is never edited (volat-release skill).

## The steps (who does what)
1. The keeper ticks the last step: STATUS.md says "All steps passed".
2. The flow guard (every minute) starts `testlab/keeper/release_testlab.py <tool>`, once; its output goes to the tool's own log
   `ops/flow_guard/release_<tool>.log`. The release stages the edition, runs the tests from a copy, installs read-only, adds the
   area row, runs the index check, moves `current`, and makes the GitHub lab copy with the owner's paste line.
3. The release watch (`testlab/keeper/release_watch.py held`, every minute from the flow guard) lists every tested tool that has
   no `current` in `ops/labowner/RELEASE_HELD.md` with its reason, and writes a lab owner note the first time a tool is held.
4. The lab owner fixes the cause through the keeper (a ruling or a new ask: tests, pages, the document gate). When the tool's
   src, tests or judge change after the hold, the watch sets the hold aside and the flow guard tries the release again.
5. The release watch (`release_watch.py callers`, every minute) lists every call of a tool from a work folder in
   `ops/labowner/CALLS_FROM_WORK.md` (a MODEL1 path, or the dev src of a released tool) and writes a lab owner note when a new
   file appears. The lab owner repoints the lab's own code and asks the owner seat to repoint its scripts
   (`testlab/move_out_of_model1/repoint_guard.py` shows how: a dry run first, a twin of every file).
6. A tool built outside the lab that others call (as the day guard was) is released by the lab owner as its own edition, byte for
   byte, with a test that the release gives the same answers as the old copy on real data.

## Checks
- `testlab/requests/release_procedure/test_release_watch.py` (planted lab: held list, reasons, one note, retry after a fix,
  calls found, twins and a tool's own home left out).
- The flow drill `testlab/keeper/flow_drill.py` passes with the release watch in the guard.
