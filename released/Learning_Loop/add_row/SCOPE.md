# SCOPE: add_row ADD_ROW_V2 (SCOUT, SCO-A166R, 2026-11-06)

- For: append one LESSONS, RESULTS, TRIED, GAPS, CHANGES, PROMPTS or KNOWLEDGE row of the learning loop safely (twin first, clock stamp, column check, unique id), and check a KNOWLEDGE table (rules, REVIEW view, the page of one mechanism).
- Inputs: one loop table (.tsv) and key=value fields; for KNOWLEDGE, team/LAB3/METRICS_V1.tsv and receipt files.
- Outputs: one new row; loop_check lines.
- Commands: `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/add_row/current/tree/team/RESEARCH/PLAYGROUND/tools/PG20261105_add_row_vm_fix/code/add_row.py <file.tsv> key=value ...`; `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/add_row/current/tree/team/RESEARCH/PLAYGROUND/tools/PG20261105_add_row_vm_fix/code/loop_check.py <KNOWLEDGE table> --knowledge [--mechanism <M>]`
- Refusals: see README.md.
- Never: never rewrites a row. Not included: absent-feature: the CLAIM gate check (pack, next version); a generated page file.
- Tests: VM (SCO-A166R, stage copy, TMPDIR=/dev/shm): test_knowledge.py TESTS PASS, mutants killed 38 of 38 (on the changed lines of add_row.py, common.py, loop_check.py); test_loop.py TESTS PASS, mutants 42 of 42; test_scripts.py mutants 14 of 14 (both unchanged from ADD_ROW_V1). Logs team/SCOUT/loop_day_20261105/knowledge_a166r/vm_tests.
Tests from the install: runner job 20270409 (Q_V18), writable copy of the installed edition proven equal with diff -rq, receipts team/SCOUT/loop_day_20261105/knowledge_a166r/receipts/20270409/RESULTS.tsv.
- Owner: SCOUT.
