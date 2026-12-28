# repair_wait_met: scope

## Job
For each item of a repair list (ops/baker/repairs.toml) that has the field waits_for_tool, it reads that tool's testlab/tools/<tool>/STATUS.md (line 1 time, line 3 "All steps passed") and prints one tab-separated line per item (id, tool, out, status_time, result) and a check line that says REPAIR_WAIT_MET when the tool is out and the item's updated is strictly before the status time.

## Not its job
- It does not change repairs.toml, move a step, run a fill or file any job: it only prints (stdout), writes nothing, deletes nothing.
- It does not guess the awaited tool from the free text of "next" or "waiting_on": it reads only waits_for_tool.
- It does not judge whether the awaited tool works on real days, and never reads the step table, receipts, release folders or file mtimes: "out" is STATUS.md line 3 only, the time is STATUS.md line 1 only.
- It does not read any tool folder outside the tools root it is given: a waits_for_tool that is not one plain folder name (with "/", "\\", "..", a leading "." or empty) is refused (exit 2) before any STATUS.md is read.
- It does not depend on the P6 checks R1-R5 and does not change their results; it reads only id, updated and waits_for_tool.
- It reads no market data day and writes no parquet; it does not send the case to Baker (P6 does).
- It holds no path or time in its code: list, now and tools root are all required arguments.

## Who calls it
The procedure keeper (tools/proc/proc_keeper.py, P6 at 10:15Z) runs it as check R6 with `repair_wait_met check --list <toml> --now <UTC ISO> --tools-root ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools`; exit 1 becomes bad("REPAIR_WAIT_MET", item lines), exit 0 ok(check line), exit 2 bad("REPAIRS_BROKEN", refusal). Baker reads the case and decides to take the item's next step and change the item.
