# add_row ADD_ROW_V2 (V2): append one LESSONS, RESULTS, TRIED, GAPS, CHANGES, PROMPTS or KNOWLEDGE row of the learning loop safely (twin first, clock stamp, column check, unique id), and check a KNOWLEDGE table (rules, REVIEW view, the page of one mechanism)

Edition ADD_ROW_V2 of add_row, area Learning_Loop, owner SCOUT. Built by SCO-A166R (SCOUT, 2026-11-06), released through the volat-release skill.

## What changed in V2
Asked for by the owner (plan team/RESEARCH/plans/PLAN_KNOWLEDGE_STORE_20261106.md section 12: no new tools, extend the learning loop). add_row.py takes a third kind of table, KNOWLEDGE_<SEAT>_V1.tsv (market knowledge rows); loop_check.py --knowledge checks it, shows REVIEW rows and prints one mechanism's page. One rule set (common.knowledge_problems) for both. Old tables behave as in ADD_ROW_V1 (their tests unchanged and passing). Diff: tree/.../KNOWLEDGE_DIFF.txt.
Files: add_row.py, common.py, loop_check.py (changed), test_knowledge.py (new), loop_init.py, loop_find.py, checks_run.py, seed_runs.py, preflight.py, lint.py, test_loop.py, test_scripts.py (unchanged); RECEIPT.md and DIFF.txt of the V1 fix; KNOWLEDGE_DIFF.txt of V2. sha16 of each in RELEASE_ADD_ROW_V2.json.

## Preparation
python3 3.9 or newer, standard library only. Run from any folder; the tool reads only the paths you give it (and, for a KNOWLEDGE table, team/LAB3/METRICS_V1.tsv up from it).

## Settings
none: every input is an argument.

## Command
`python3 -B ${HOME_DIR}/volat_release/Learning_Loop/add_row/current/tree/team/RESEARCH/PLAYGROUND/tools/PG20261105_add_row_vm_fix/code/add_row.py <file.tsv> key=value [key=value ...]`
`python3 -B ${HOME_DIR}/volat_release/Learning_Loop/add_row/current/tree/team/RESEARCH/PLAYGROUND/tools/PG20261105_add_row_vm_fix/code/loop_check.py <KNOWLEDGE_<SEAT>_V1.tsv> --knowledge [--mechanism <M>]`

All commands: see TOOL_CARD.md.

## The KNOWLEDGE table
Header exactly: kid utc seat mechanism layer claim metric_codes evidence_ref evidence_kind waves tries status depends_on supersedes curator_ref topic (tab separated). The alarm table: team/RESEARCH/KNOWLEDGE/ALARM/KNOWLEDGE_SCOUT_V1.tsv.
- layer OBSERVE MECHANISM ARCHETYPE GOOD BAD BACKGROUND; evidence_kind OUR_GRADE OUR_CARD PAPER NOTE; status HYPOTHESIS SUPPORTED REFUTED REVIEW RETIRED; waves and tries a whole number or none; no field blank.
- SUPPORTED or REFUTED only with evidence_kind OUR_GRADE, waves a whole number and an evidence_ref naming a receipt file that exists (path from the forensics root, absolute or ~); a PAPER row only HYPOTHESIS; every row names its evidence (not none or unknown).
- metric_codes none or comma codes that exist in team/LAB3/METRICS_V1.tsv (found up from the table, at most 8 levels; no tree walk). depends_on and supersedes none or kids already in the table.
- utc from the clock (a hand stamp later than the clock refused), seat from the file name (another seat refused), curator_ref none unless given (the curator gives it). A used kid is refused. A correction or status change is a new row whose supersedes names the old kid.

## Output
add_row: one new row (and the file with its header when missing), a twin of the table first; prints the new id.
loop_check --knowledge: KNOWLEDGE line (rows, live, review), one REVIEW line per live row that depends on a REFUTED or RETIRED row or on a REVIEW row (computed, the file is never edited), PAGE lines of the mechanism asked (layer order, shown status), PROBLEM lines, SUMMARY, VERDICT PASS or FAIL (exit 1).

## Refusals
a column not in the table, a missing column, a bad word, a blank field, a used id, a hand stamp, and for KNOWLEDGE every rule above: refused, nothing written.

## Scope
Inputs: one loop table (.tsv) and key=value fields. Never: never rewrites a row; loop_check is read only. Not here: the CLAIM gate check (the pack's next version). SCOPE.md and ARCHITECTURE.md beside this page.

## Evidence
VM (SCO-A166R, stage copy, TMPDIR=/dev/shm): test_knowledge.py TESTS PASS, mutants killed 38 of 38 (on the changed lines of add_row.py, common.py, loop_check.py); test_loop.py TESTS PASS, mutants 42 of 42; test_scripts.py mutants 14 of 14 (both unchanged from ADD_ROW_V1). Logs team/SCOUT/loop_day_20261105/knowledge_a166r/vm_tests.
Tests from the install: runner job 20270409 (Q_V18), writable copy of the installed edition proven equal with diff -rq, receipts team/SCOUT/loop_day_20261105/knowledge_a166r/receipts/20270409/RESULTS.tsv.
Test commands (from a writable copy of this edition): `cd tree/team/RESEARCH/PLAYGROUND/tools/PG20261105_add_row_vm_fix/code && python3 -B test_knowledge.py`; `python3 -B test_loop.py`; `python3 -B test_scripts.py`

## How to change it
Change the code in the dev tree team/RESEARCH/PLAYGROUND/tools/PG20261105_add_row_vm_fix/code (twin first), run its tests, stage a new edition (next number), write these pages for it, install it held by a runner job, rerun the tests from the install, then move current (skill volat-release). Never edit an installed edition.
