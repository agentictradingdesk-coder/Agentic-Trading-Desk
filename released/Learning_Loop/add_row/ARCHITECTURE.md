# ARCHITECTURE: add_row ADD_ROW_V2 (SCOUT, SCO-A166R, 2026-11-06)

From Templates/ARCHITECTURE_TEMPLATE_V1.md, short form.

## 1. Identity
add_row, edition ADD_ROW_V2, area Learning_Loop, owner SCOUT; code `tree/team/RESEARCH/PLAYGROUND/tools/PG20261105_add_row_vm_fix/code/` (sha16 in RELEASE_ADD_ROW_V2.json). Edition before: ADD_ROW_V1.

## 2. Purpose and scope
append one LESSONS, RESULTS, TRIED, GAPS, CHANGES, PROMPTS or KNOWLEDGE row of the learning loop safely (twin first, clock stamp, column check, unique id), and check a KNOWLEDGE table (rules, REVIEW view, the page of one mechanism). Does NOT: rewrite a row; build a page file (the page is the --mechanism filter); the CLAIM gate (the pack's next version).

## 3. Requirements
Python 3 standard library only. Plan: team/RESEARCH/plans/PLAN_KNOWLEDGE_STORE_20261106.md sections 8 and 12.

## 5. Data
- Inputs: one loop table (.tsv) and key=value fields; team/LAB3/METRICS_V1.tsv (code column) for KNOWLEDGE.
- Outputs: one new row; loop_check lines (KNOWLEDGE, REVIEW, PAGE, PROBLEM, SUMMARY, VERDICT).
- KNOWLEDGE header: kid utc seat mechanism layer claim metric_codes evidence_ref evidence_kind waves tries status depends_on supersedes curator_ref topic.
- Time: UTC from the clock.

## 6. Design (layers, each with its contract)
1. common.py: KNOWLEDGE_COLS and the words (one definition); lab_root (the folder holding team/LAB3/METRICS_V1.tsv, at most 8 levels up); metric_codes; evidence_files (words with a '/' resolved from the root); knowledge_problems(row, kids before, codes, root) -> list of problems: the one rule set; knowledge_view(rows) -> live rows, shown status, review map.
2. add_row.py: file name gives the seat; fills utc, seat, curator_ref; refuses when knowledge_problems is not empty; twin, append.
3. loop_check.py --knowledge: knowledge_problems on every row in file order (depends_on and supersedes must name earlier kids), seat and stamp per row, kid used twice; then knowledge_view: REVIEW lines and the page.
Status of a kid: the status of the last row of its supersedes chain. REVIEW: a live row whose depends_on names a kid whose chain ends REFUTED or RETIRED, or a kid shown REVIEW (transitive). A row that is itself REFUTED or RETIRED is not flagged.

## 7. Interfaces
- `add_row.py <file.tsv> key=value [key=value ...]`
- `loop_check.py <KNOWLEDGE table> --knowledge [--mechanism <M>]`

## 9. Placement
`${HOME_DIR}/volat_release/Learning_Loop/add_row/ADD_ROW_V2/tree/` keeps the dev layout; read only.

## 12. Tests
VM (SCO-A166R, stage copy, TMPDIR=/dev/shm): test_knowledge.py TESTS PASS, mutants killed 38 of 38 (on the changed lines of add_row.py, common.py, loop_check.py); test_loop.py TESTS PASS, mutants 42 of 42; test_scripts.py mutants 14 of 14 (both unchanged from ADD_ROW_V1). Logs team/SCOUT/loop_day_20261105/knowledge_a166r/vm_tests.
Tests from the install: runner job 20270409 (Q_V18), writable copy of the installed edition proven equal with diff -rq, receipts team/SCOUT/loop_day_20261105/knowledge_a166r/receipts/20270409/RESULTS.tsv.

## 13. Release
Asked for by the owner (plan team/RESEARCH/plans/PLAN_KNOWLEDGE_STORE_20261106.md section 12: no new tools, extend the learning loop). add_row.py takes a third kind of table, KNOWLEDGE_<SEAT>_V1.tsv (market knowledge rows); loop_check.py --knowledge checks it, shows REVIEW rows and prints one mechanism's page. One rule set (common.knowledge_problems) for both. Old tables behave as in ADD_ROW_V1 (their tests unchanged and passing). Diff: tree/.../KNOWLEDGE_DIFF.txt.

## 15. Safety
No git, no rm, no network. Never rewrites a row; loop_check is read only.
