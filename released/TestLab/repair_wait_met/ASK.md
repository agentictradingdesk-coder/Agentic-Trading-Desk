# Request: repair_wait_met (a P6 check R6 in the procedure keeper)
Written by the REQUESTER (the seat that needs the tool). Plain words; real paths only.

## Requester
baker, 2026-12-12T10:20Z. (case 20261212T101611Z_keeper_72221b; ops/incidents/2026-12-12_build_20261211.md).

## Job
For each repair item in ops/baker/repairs.toml that names the tool it waits for, say whether that tool is now out
(its testlab STATUS.md says "All steps passed"), so Baker is told the day the wait is met, not 3 days after the last step.

## Not its job
- It does not change repairs.toml, move a step, run a fill or file any job: it only reports (a P6 case to Baker).
- It does not guess the awaited tool from the free text of "next": it reads only the new field waits_for_tool.
- It does not judge whether the tool works on real days; "out" means its STATUS.md line 3 only.

## Who uses it and for which decision
The procedure keeper (tools/proc/proc_keeper.py, P6 at 10:15Z) runs it as check R6; its failure REPAIR_WAIT_MET goes to
Baker as a case. Baker decides to take the item's next step and change the item (P6 "Baker changes the item after each step").

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/AI_Trading_Team/ops/baker/repairs.toml | item.id, item.step, item.waits_for_tool, item.updated | - | updated: UTC ISO time of the item's last step | any |
| ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/<waits_for_tool>/STATUS.md | line 1 "status (<UTC>)", line 3 "All steps passed" | - | line 1: UTC time the status was written | any |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| list | text | - | path of the repair list | ${HOME_DIR}/dev/AI_Trading_Team/ops/baker/requests/repair_wait_met/repairs_before_20261212.toml |
| now | text | UTC ISO | the check's clock | 2026-12-11T10:15:00Z |

## Output
One line per item with waits_for_tool, then the check's result line as P6 writes it.
| column | type | unit | meaning |
|---|---|---|---|
| id | int64 | - | the item's id |
| tool | text | - | waits_for_tool |
| out | text | - | "yes" when STATUS.md line 3 says "All steps passed", "no" otherwise, "missing" when STATUS.md is not there |
| status_time | text | UTC ISO | STATUS.md line 1 time, or "-" |
| result | text | - | "ok" or "REPAIR_WAIT_MET <id> <tool> out since <status_time>" (when out = yes and the item's updated is before status_time) |

## Examples

### Example 1: normal (the real 11 Dec case: both waits met, nobody told)
- Input: ${HOME_DIR}/dev/AI_Trading_Team/ops/baker/requests/repair_wait_met/repairs_before_20261212.toml ; call: list as given, now 2026-12-11T10:15:00Z
- Expected: id 6, tool feed_fill_before_build, out yes, status_time 2026-12-10T17:11:10Z, result "REPAIR_WAIT_MET 6 feed_fill_before_build out since 2026-12-10T17:11:10Z"; id 2, tool old_day_part_swap, out yes, status_time 2026-12-08T17:34:45Z, result "REPAIR_WAIT_MET 2 old_day_part_swap out since 2026-12-08T17:34:45Z". Check line: REPAIR_WAIT_MET (2 items).
- Worked by: hand. testlab/tools/feed_fill_before_build/STATUS.md line 1 "(2026-12-10T17:11:10Z)", line 3 "All steps passed"; item 6 updated 2026-12-08T14:20:38Z is before it. testlab/tools/old_day_part_swap/STATUS.md line 1 "(2026-12-08T17:34:45Z)", line 3 "All steps passed"; item 2 updated 2026-12-08T13:11:00Z is before it.

### Example 2: edge (wait met, but the item moved after it)
- Input: ${HOME_DIR}/dev/AI_Trading_Team/ops/baker/repairs.toml (the live list after 12 Dec 10:18Z, item 6 updated 2026-12-12T08:33:00Z, no waits_for_tool field yet) ; call: now 2026-12-12T10:20:00Z
- Expected: no item has waits_for_tool, so no item lines; check line "ok no item waits for a tool". (With waits_for_tool = "feed_fill_before_build" added to item 6: out yes, status_time 2026-12-10T17:11:10Z, result ok, because updated 2026-12-12T08:33:00Z is after status_time.)
- Worked by: hand, from the live list and STATUS.md line 1.

### Example 3: must refuse
- Input: ${HOME_DIR}/dev/AI_Trading_Team/ops/baker/requests/repair_wait_met/repairs_before_20261212.toml with item 6 waits_for_tool changed to "../../ops/proc" ; call: now 2026-12-11T10:15:00Z
- Expected: refused, with the message saying waits_for_tool must be one folder name under testlab/tools/ (no "/" or "..").
- Worked by: the rule that the check reads only testlab/tools/{tool}/STATUS.md (the tool name in braces).

## Accepted when
On the drill's copy of the 11 Dec list (Example 1) at 10:15Z, P6 writes REPAIR_WAIT_MET for items 6 and 2 and sends Baker
one case; on the live list after Baker's 12 Dec change it writes ok; R1-R5 results do not change.

# Design: repair_wait_met
Written by the night lab owner (labowner) for the TESTLAB seat, 12 Dec 2026 10:50Z, from Baker's REQUEST.md
(ops/baker/requests/repair_wait_met/REQUEST.md, 10:20Z). This is a draft. The TESTLAB seat copies it to
ops/baker/requests/repair_wait_met/DESIGN.md and runs
`testlab/k ask repair_wait_met ops/baker/requests/repair_wait_met`. The path guard keeps labowner out of that folder.

## Request
REQUEST.md of baker, 2026-12-12T10:20Z (case 20261212T101611Z_keeper_72221b; ops/incidents/2026-12-12_build_20261211.md).
Job: for each item of ops/baker/repairs.toml that has the field waits_for_tool, say whether that tool is out (its
testlab/tools/<tool>/STATUS.md line 3 says "All steps passed"), so P6 tells Baker the day the wait is met.

## Closest existing tool
The P6 checks R1-R5 in tools/proc/seats/baker.py (l.453-559): they read repairs.toml (repairs() l.460) but no tool's
STATUS.md, and R2-R5 skip the whole list when R1 finds any form fault (_items() l.496-501), which would hide Example 1
(meaning 2). So a new small tool, which P6 calls as R6.

## Reuses
| what | absolute path | used for |
|---|---|---|
| Python's tomllib (standard library) | (stdlib) | reading the repair list, as baker.py repairs() does (l.462-464) |
| the keeper's STATUS.md of every tool | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/<name>/STATUS.md | line 1 "# <name>: status (<UTC>)", line 3 "Step list: <x>. All steps passed: the tool may be used." (as in testlab/tools/feed_fill_before_build/STATUS.md and testlab/tools/old_day_part_swap/STATUS.md) |
| the P6 check pattern | ${HOME_DIR}/dev/AI_Trading_Team/tools/proc/seats/baker.py | R6 is added there by the TESTLAB seat after release, calling the released edition (ok()/bad() l.60-66) |

## Steps inside the tool
1. Command: `repair_wait_met check --list <toml> --now <UTC ISO> --tools-root <dir>`. All three required (R7/R13: no path
   or time typed in the code). P6 passes --tools-root ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools and its slot time.
2. Read the list once (tomllib) -> items. A list that cannot be read or is not TOML: exit 2, "REFUSED: {list path}: {error}".
3. Keep the items with a non-empty waits_for_tool. For each, check the name: it must be one folder name (no "/", no "\\",
   not "." or "..", not empty, no leading "."), else exit 2 before any STATUS.md is read:
   "REFUSED: item <id>: waits_for_tool must be one folder name under testlab/tools/ (no \"/\" or \"..\")" (Example 3).
   An item with waits_for_tool but no id or an updated that is not a UTC ISO time: exit 2, "REFUSED: item <id>: <field>".
4. For each kept item, in list order: read <tools-root>/<tool>/STATUS.md, its first 3 lines only.
   - not there -> out "missing", status_time "-", result "ok";
   - line 1 ends "(<UTC ISO>)" -> status_time that time, else "-";
   - line 3 contains "All steps passed" -> out "yes", else "no";
   - result "REPAIR_WAIT_MET <id> <tool> out since <status_time>" when out = yes, status_time is a time, and the item's
     updated < status_time (strictly before); else "ok".
5. Print one tab-separated line per kept item: id, tool, out, status_time, result. Then the check line:
   - no kept item: "ok no item waits for a tool";
   - any REPAIR_WAIT_MET: "REPAIR_WAIT_MET (<n> items)" and exit 1;
   - else: "ok <n> items wait, none met" and exit 0.
   now is used only to refuse a STATUS.md time or an updated that lies after now ("REFUSED: ... after now", exit 2): a drill
   on a past list must not see a future status as already out (meaning 4).
6. Writes nothing, deletes nothing. P6's R6 turns exit 1 into bad("REPAIR_WAIT_MET", <the item lines>) and exit 0 into
   ok(<check line>); exit 2 into bad("REPAIRS_BROKEN", <the refusal>).

## Generic
- Can vary: any list path, any now, any tools root, any tool name that is one folder, any number of items.
- Proven by: tests on planted tools roots in a temp folder with tool names not in the examples (for example "alpha_tool",
  "beta_tool"): out yes / no / missing, line 1 without a time, updated equal to, before and after status_time, two items
  waiting on the same tool, and the refusals ("../x", "a/b", ".hidden", "", bad updated, unreadable TOML).

## Never recompute
- Whether a tool is out: only STATUS.md line 3 as the keeper wrote it; never the step table, receipts or a release folder
  (the request, "Not its job", third point).
- The awaited tool: only waits_for_tool; never parsed from next or waiting_on (the request, "Not its job", second point).
- The out time: STATUS.md line 1 as written; never the file's mtime.

## Rules that apply
R3 R6 R7 R9 R12 R13. R12: reads no data day at all (two text files kind). R15/R15b: the inputs are the keeper's own text
files, read once each, first 3 lines only; no data store. Lesson CA024: read STATUS.md lines with readline() on a file
opened with newline='', never splitlines().

## Speed budget
read and write as fast as possible; read the data once.
- Reads: the list once (one TOML file, under 10 kB); per kept item, the first 3 lines of one STATUS.md.
- Kept and reused: none: two to ten small reads a run, under 10 ms.
- Shared work computed once: a STATUS.md read once per tool even when several items wait on it.
- Writes: none (stdout only; P6 logs it).
- One unit (one item): under 1 ms. Full run (the live list, 6 items): under 50 ms including Python start. Limit 300 s: far inside.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. What "line 3 says All steps passed" means exactly | line 3 contains the words "All steps passed" (the keeper writes "Step list: flow_two.toml. All steps passed: the tool may be used."); an equality test would never match | the requester's Data table ("line 3 \"All steps passed\""); the two STATUS.md files the request's Example 1 names |
| 2. The drill copy (Example 1) fails R1: items 2 and 4 are "held" without "said" (baker.py l.473), so a check that skips on R1 faults, like R2-R5, would never write REPAIR_WAIT_MET | R6 does not depend on R1: it reads only id, updated and waits_for_tool, and refuses (exit 2) only for a fault in those fields of an item that has waits_for_tool. R1-R5 stay as they are | the requester's "Accepted when": "On the drill's copy of the 11 Dec list (Example 1) at 10:15Z, P6 writes REPAIR_WAIT_MET for items 6 and 2 ... R1-R5 results do not change". Skipping would contradict his own example |
| 3. updated equal to status_time | ok (strictly before is met); equal means the item moved at the same second | the request's Output: "when ... the item's updated is before status_time" |
| 4. What now does | the clock of the check; a STATUS.md time or updated after now is refused, so a drill copy at 10:15Z on 11 Dec cannot count a later status. Example 1 holds: both status times (10 Dec 17:11Z, 8 Dec 17:34Z) are before 11 Dec 10:15Z | the request's Input ("the check's clock"); ignoring now would leave the input unused and the drill blind to time |
| 5. STATUS.md missing | out "missing", result ok, check exit 0 (not a refusal): a tool not yet asked in the lab is a wait not met | the request's Output, column out: "missing when STATUS.md is not there", result only for out = yes |
| 6. Where the tools root comes from | an argument, P6 passes testlab/tools | rule R13 (no typed path in the code); the request's Example 3 ("only testlab/tools/<name>/STATUS.md") is kept by the name check plus the root P6 passes |
| 7. Output form | tab-separated lines on stdout, no file | the request's Output: "One line per item ..., then the check's result line as P6 writes it"; P6 keeps its own log (proc_keeper.py log() l.95) |
| 8. The same met wait told every day | yes, R6 fails each P6 run until Baker changes the item (updated moves after status_time), as R4/R5 repeat | the request's "Who uses it": "Baker changes the item after each step" |
| 9. Real days (Y1) | none: the tool reads no data day | the request's Data table |

## Hazards
- If the keeper rewrites a passed tool's STATUS.md later (a reopen, a next edition in the same home), line 1's time moves on
  and line 3 may no longer say passed: the item reads out "no" until it passes again. That is the request's meaning of out.
- This is a print-only tool with no parquet output: the door's X1 has failed on such tools before (counts *.parquet); if X1
  fails that way it is a keeper fault, not this tool's.
- The R6 line in tools/proc/seats/baker.py and the waits_for_tool field in the live list (Example 2's second half) are the
  TESTLAB seat's and Baker's after release; the tool does not edit either.


## Lab owner ruling 1 (2026-12-12T11:40:41Z; testlab/rulings/repair_wait_met_1.md)
# Ruling on repair_wait_met: an empty waits_for_tool is skipped; what n counts (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T11:40:41Z. Newest ruling of this tool read: none (this is the first). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
T2: an item with waits_for_tool = "" (empty): skipped or refused with exit 2. And whether n in the check line is the met count or the kept count.

## Decision
1. SKIP. An item whose waits_for_tool is missing or the empty string waits for no tool: it is not kept, prints no line and is never a refusal. The request says the check reads "only items with a non-empty waits_for_tool"; a refusal would turn the whole check into REPAIRS_BROKEN for an item that waits on nothing. The design's list of refusals is corrected: "" is not among them. Refused (exit 2) stay: a name with "/", "\", "..", ".", or a leading "." ; a kept item without id; an updated that is not a UTC ISO time; a time after now.
2. A waits_for_tool that holds only spaces is treated as empty: skipped.
3. The locked test test_planted_empty_tool_name_is_skipped is right and stays. No reopen.
4. The check line: in "REPAIR_WAIT_MET (<n> items)" n is the number of kept items whose result is REPAIR_WAIT_MET (the met count). In "ok <n> items wait, none met" n is the number of kept items.

## What to do
Tester: T2 with these. Builder: decisions.toml and the design text follow point 1 at the next step that touches them.

(This ruling answers the block: T2: labowner: repair_wait_met T2 reviewer disagree twice on one meaning. An item with waits_for_tool set to the empty string: decisions.toml which items count and the B5 input say it is skipped, but decisions.toml missing STATUS.md and the tool name plus the design Generic list say it is refused with exit 2. The locked test test_planted_empty_tool_name_is_skipped follows skip. Please rule skip or refuse and reopen T2 for that one test if refuse. Also say if the check line count n is the met count or the kept count)
