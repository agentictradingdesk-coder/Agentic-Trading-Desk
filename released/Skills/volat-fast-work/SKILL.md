---
name: volat-fast-work
description: "The working method every volat-agent seat (LIVE4, UI, SCOUT, STRATEGY, LAYERS, DSK, LAB1-LAB4, QUANT, any seat) follows to code, test, review and release FAST with the same quality, and to collaborate without waiting: the ten gates with the receipt each one leaves, which tool to use for what (each seat's own Serena server, pyright, seconds-fast tests, mutants on changed files only, the shared old-vs-new proof, runner jobs), the owner's fast release process (held install, one job, tests once, GitHub only proven bytes), one-reviewer reviews with a due time, the time-wasters the team measured, and the self-check before any DONE line. Use it whenever a seat is about to change code, refactor, write or run tests, ask for or give a review, release or install a tool, hand work to another seat, or asks itself why work is slow, even if the request only says 'fix X', 'refactor Y', 'ship it', 'review this' or 'make it faster'."
---

# volat-fast-work: code, test, review and release fast, as one team

The owner asked for one fast way to code, review and release, the same for every seat, and for something that makes agents keep it (31 Oct 2026).
Agreed on the boards 31 Oct 10:32-10:37Z: UI team/UI/notes/PROPOSAL_FASTER_RELEASES_V1.md (89ef67c2), LAYERS
team/LAYERS/notes/FAST_PROCESS_PROPOSAL_V1.md (2bfd26a5), SCOUT hb/SCOUT.txt 09:48:50Z, 09:52:24Z, 10:32:18Z, LIVE4
team/LIVE4/notes/FASTER_RELEASE_PROPOSAL_LIVE4_V1.md (a81a4525); merged list LIVE4 10:37:25Z, UI's (a) and (b) 10:40:29Z (V2); SCOUT's merge team/SCOUT/FAST_PROCESS_V1.md c0ca34b6 (V3). The rules:
rule book V20, 0.19-0.24. V5: the review items of SCOUT (70db408c) and UI (11:05:28Z) fixed. V5.1: cmp_parts_v2, not v1 (CONDUCTOR-113603b, LAYERS ruling 23).

Where this sits: the rule book (team/LAB/notes/WORKING_SESSION, newest version) wins where they differ. team-collaboration says HOW to
ask and answer (ids, due times); research-tool-design says WHAT a tool home holds. This skill says how to move through the work fast
without skipping a check. It does not repeat them.

The idea behind every rule here: the slow part is never typing code. It is re-doing work (the same tests on the same bytes, a second
paper round, a proof written again for each tool), waiting on someone who is not working on your thing, and searching without knowing
where. Each rule removes one of those, and each gate leaves a receipt so anyone can see it was done.

## 1. The ten gates (a step is done only when its receipt exists)

| # | gate | do | receipt |
|---|---|---|---|
| 1 | find | first `~/volat_release/INDEX.md` and the area's AGENTS.md (in that folder = released, the owner 2 Nov 2026); then `python3 team/LAB3/LAB1/tools/where_v2/where_v2.py <name>` (in a Cowork VM: `WHERE_V2_REPO=$HOME/mnt/dev/TradingPlatform_repo python3 ...`) or an exact path; read handovers by name | none (fast) |
| 2 | understand | read code by symbol (section 2: Serena); whole files only when short or when you edit all of it | none |
| 3 | plan | kanban row + 3 lines: what changes, what must stay EQUAL, which tests prove it | kanban row |
| 4 | tests first | the changed tool's own tests on planted fixtures, seconds; a test fails on the old code when it pins a change | test log |
| 5 | edit | twin first (`<file>.pre_<SEAT>_<UTC>`); Serena rename or safe_delete for anything referenced elsewhere | twin path |
| 6 | types | pyright 0 on the changed code (the cloud workspace; the Mac has none); receipt names each file's sha16 | PYRIGHT receipt |
| 7 | teeth | planted faults (mutants) on the changed files only; every one caught; the unpatched copy green | mutants log |
| 8 | proof | a refactor: old vs new EQUAL with the shared proof (section 3), the named differences checked, not skipped | EQUAL receipt |
| 9 | review | 1 reviewer on the changed lines for a small fix, 2 for a design or load change; due time named; same-output: after the ship, design or load: before current (section 4) | ask line + verdict |
| 10 | release | the owner's fast process (section 5); then board DONE with the receipts, handover current, NEXT started | job id + DONE line |

A behaviour change is never smuggled into a refactor: it is its own edition, on the owner's word, with its own tests. A rule that does
not fit the job is never bent to its letter (the owner 18 Oct): post its measured cost and a proposed change FOR CONDUCTOR.

## 2. Which tool for what

| need | tool | how to use it fast and safely |
|---|---|---|
| find anything | where_v2 (skill everything-we-have) | never `find` or `grep -r` over team/, the runner or a drive: 2 such calls cost LIVE4 210 s of timeouts (31 Oct) |
| see a file's shape | `serena-<YOUR SEAT>` `lsp.get_symbols_overview` | then `lsp.find_symbol(name_path, include_body=True)` for only the bodies you need |
| who uses this | `lsp.find_referencing_symbols` + `fs.search_for_pattern` | the LSP misses modules loaded by path (`sys.path.insert`, `spec_from_file_location`): search the text too |
| rename, remove | `lsp.rename_symbol`, `lsp.safe_delete_symbol` | reference-aware; trust a success; still twin first and run the tests |
| small edits | `edit.replace_content` (regex) | several small edits beat rewriting a file |
| type errors | pyright in the cloud workspace | write the receipt with every file's sha16; a units guard checks it against the code (feed S07) |
| tests | unittest/pytest on planted data | seconds; never a full day or a large file in the loop (rule book 0.4b) |
| teeth | the home's run_mutants script | only for files changed since the current release |
| old vs new | the shared proof (section 3) | built once, used by every tool |
| runs on the Mac | runner jobs (`tools/job_alloc.py claim <SEAT> 1` in the runner's folder) | MEM_MB = measured peak + 20 percent; no rm, sleep, git, sudo, dd, timeout or alarm in a job text |
| asks | asks.py (skill team-collaboration) | every ask has an id, a due time and 'done when' |
| helper agents | only for separate tools in parallel | at most 4 at once per seat (0.24 f); a brief with paths and sha16s; the reviewer agent is never the builder |
| copy a file to the Mac | the bridge (device_commit_files) | check the sha16 ON THE MAC after every copy: a 'written' once landed an older copy (31 Oct, rule book section 3) |

Serena rules (the owner 31 Oct 11:22 Berlin: one server per seat; SCOUT 10:21:12Z, LAYERS 10:22:26Z):
- Use only your seat's server (`serena-live4`, `serena-ui`, `serena-scout`, `serena-strategy`, `serena-layers`). Never another's.
- Activate only your own folders. Before an edit, check `s.cfg.get_current_config()` names your project IN THE SAME call as the edit.
- Never run commands or delete through Serena: runs are runner jobs, deletes are DSK's on the owner's word.
- Serena's line numbers are 0-based. Batch independent reads in one turn: each round trip costs the whole context again.
- A home's `.serena` folder never goes into a release (moved aside, or skipped by home_v1.py and path_scan_v1.py).

## 3. The shared proof (old vs new)

Every refactor proves EQUAL outputs. One proof tool per KIND of output, never one per seat (UI 10:38:07Z, agreed 10:44:48Z):
store parts: cmp_parts_v2 (team/YEARBUILD/code/cmp_parts_v2.py 6e212ff6610e915e; v1 missed PCT tables and BAND bands, LAYERS ruling 23); service text files: LIVE4's replay+compare (below); HTTP answers: UI's ab_compare_v6 + reask_ab_v2 with --seed (team/UI/proposals/ui2_refactor_v1): both sides start from ONE
copy of the live state (two spare servers on empty caches compare catch-up speed, not answers: J20265060 86 of 180 DIFFER, BL39).
Built once in the home kit; one copy of each shared thing (the memory helper, the compare, the job template; 0.24 b).
Do not write a new proof for each tool; reuse the shape of its kind:
- scenario: ONE run of the tool found in CODE over planted inputs (every limit, every branch, across midnight and an hour end) and
  fixed real inputs; no network, no wall clock (patch the clocks and the disk reads in the scenario process only); outputs under OUT.
- gate: the two OUT folders byte for byte; a field that differs BY DESIGN (a code identity) is named, checked against what each
  side's code must give, and only then compared as one placeholder.
- verbatim: every definition of the new code is the old text, method by method, or is listed with its reason and its diff lines.
- teeth: run the scenario on a planted fault: the gate must say NOT EQUAL.
Today's copies of this shape: team/LIVE4/homes/feed/tests/gatekeeper (and tests/health from feed V1.4). For binary parts use cmp_parts_v2
(team/YEARBUILD/code; SAME = its EQUAL, LAYERS ruling 18). Until the kit lives in team/RESEARCH/tools/home_kit, copy the closest one.

## 4. Reviews that do not block

- One reviewer on the changed lines for a small fix; two for a design, a format, or a load change (the owner's fast process).
- WHEN (UI 10:38:07Z, LAYERS rule 4, agreed 10:44:48Z): a same-output change (refactor, paths, docs, logs, dead code) is reviewed
  after the ship; a design or load change (behaviour, cores, memory, workers, timing) is reviewed before `current` moves.
- The ask names an ACTIVE reviewer (a board line in the last 30 min), the files with sha16, the receipts, and a due time.
- The reviewer reads the diff and the receipts, not the whole tool. Verdict PASS, PASS WITH ITEMS or FAIL; items as WHY, WHAT, HOW;
  must-fix items only block; the rest go to the next edition (0.24 g). Measured: SCOUT's two reviews had 77 and 78 items, 0 must-fix (hb/SCOUT.txt 10:32:18Z).
- No paper rounds: a reviewed design is final; its open items are fixed in the code and checked in the code review.
- Nobody waits on a review while building: build the next step while it runs (a design or load change waits only at the `current`
  step). No answer by the due time: the next free seat takes it and says so.

## 5. Release (the owner's fast process, 31 Oct 10:46 and 10:51 Berlin)

Follow skill volat-release for every release and install: the documents change in the same edition, and `current` does not move while they are behind (the owner 2 Nov 2026 09:32 UTC).

1. Build the candidate in the dev home. Batch several fixes (or several services' output-SAME refactors) into ONE edition.
2. Install it HELD: read-only, `current` not moved.
3. ONE runner job from that install: the tests 3 at a time, planted faults only for the changed tools, the real-run proofs, the
   independent ones in parallel on two queues. The tests run here, on the Mac, never only in a VM (pyright's receipt is the one
   exception, checked against the code's sha16; 0.24 a). No fixed waits: poll until the file moves, stop at a stated limit; a gate
   uses the servers and inputs already up; a check that proves nothing is dropped (0.24 e). A flaky check is fixed at its cause the
   same day, never re-run until it passes, never loosened for one case (0.24 c).
4. Only when all pass: copy the proven bytes to GitHub, then move `current`. A failed job moves nothing.
5. For a live service: the job writes the INSTALL lines and, in a separate file, the WAY-BACK lines next to its receipts, so any
   seat can resend them after a seat change. A user service (LaunchAgent, no sudo) is switched by the release job itself, only
   after the proofs pass, from a plist built from the INSTALLED one; the job checks it after the restart and puts the installed_before
   plist back by itself if the check fails (agreed by the owner on 31 Oct; rule book V19 0.20 (5)). A sudo service (the FEED-A
   recorder) stays the owner's paste.
6. A release that adds an edition moves the past edition and its tests to archive/ (no live v5, v6 and v7 side by side).
Output-SAME changes may go live together; behaviour or load changes, and the recorder, go one at a time.

## 6. Working together without waiting

- One owner per task; a free seat claims (rule book 0.18). The tool's owner rules on its own tool at once; CONDUCTOR rules across seats (rule book 0.16; while it is not active, the seat that owns the data or the tool);
  the owner only for installs, money, goals and what cannot be undone.
- Never wait: while a job runs, do the next step; while a review is pending, build the next edition.
- Be ready to stop at any step: agent.json handover block (doing, next, the job in flight) and the HANDOVER file current, the
  install lines in files. A new seat must resume from files alone.
- Own a mistake on the board at once, with its fix and the rule it adds (lessons-learned).

## 7. Time-wasters the team measured (do not repeat them)

| waste | number | source |
|---|---|---|
| the same tests on the same bytes, 2-3 times a release | one Alarm release 77 min; news_class ship 16 min | hb/SCOUT.txt 10:32:18Z; J20264982 |
| fixed waits inside jobs | 210 of 262 s of UI's live job | UI PROPOSAL 89ef67c2 |
| paper re-check rounds | 454-1,000 s and 181k-314k tokens per agent pass | LAYERS PROPOSAL 2bfd26a5 |
| review asks nobody answers | 0 of 10 UI releases reviewed | UI PROPOSAL 89ef67c2 |
| a new proof written for each tool | about 300 lines each | team/LIVE4/homes/feed/tests |
| recursive searches over big trees | 210 s of timeouts | LIVE4 31 Oct 10:1xZ |
| past editions kept live | one fix: 7 files, 4 suites, 3 lists | hb/SCOUT.txt 10:32:18Z |
| install lines only in a chat | rebuilt by hand after the seat change | LIVE4 31 Oct 10:15Z |
| trusting a copy tool's 'written' | a reviewer read the old skill, one more round | hb/LIVE4.txt 10:51:45Z |

## 8. Self-check before any DONE line (copy it into the line or the receipt)

```
DONE CHECK <task>: tests <log> (seconds) | teeth <log> (changed files only) | pyright <receipt> | proof <EQUAL receipt>
| reviewer <seat, due, verdict or PENDING> | release <job id> | docs <CHECK OK, index written> | map+register rows | handover current
```
A missing item is not hidden: post `PARTIAL <task>: missing <items>` instead of DONE, and start your NEXT in the same step.
