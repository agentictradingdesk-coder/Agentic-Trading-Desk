# ops_jobs OPS_JOBS_V2_1 (V2.1): bridge-row words of a run: next free op id, first free rel queue, the JOBS.tsv row writers and the job census check (v2.1: check refuses a malformed JOBS row and an empty census)

Edition OPS_JOBS_V2_1 of ops_jobs, area Learning_Loop, owner SCOUT. RELEASED 2026-11-06 by SCO-A160 (PLAYGROUND tool, TEST, not reviewed).

## What changed in V2.1
OPS_JOBS_V2 (ops_jobs_v2.py f67aee8f46ce45ff kept byte equal in the tree, so TOOLS_V20 pins still hold) plus ops_jobs_v2_1.py: check reads every JOBS.tsv row strictly (job row: 5 fields, utc, <TASK>-OP<nn>, <number>_judge_<name>; opdone row: 3 fields naming a job row above) and refuses BAD_JOB_ROW, BAD_OPDONE_ROW, EMPTY_CENSUS instead of printing SAME. Fix R2 (H6) of GPT REVIEW 79f65b1023788453.

## Preparation
python3 3.9 or newer, standard library only. Run from any folder; the tool reads only the paths you give it.

## Settings
$LED, $RK_TASK, $RK_SEAT, $RK_WORK, $ROOTQ: lines of ops/RUN_ENV.sh (run_kit init).

## Command
`python3 -B ${HOME_DIR}/volat_release/Learning_Loop/ops_jobs/current/tree/team/SCOUT/pack_kit/ops_jobs_v2_1/ops_jobs_v2_1.py nextop --ledger $LED --task $RK_TASK [--jobs $RK_WORK/JOBS.tsv] | relq --runner $ROOTQ --seat $RK_SEAT | check ...`

All commands: see TOOL_CARD.md.

## Output
one word or a census line (SAME or DIFFER).

## Refusals
BAD_JOB_ROW, BAD_OPDONE_ROW, EMPTY_CENSUS (v2.1, check, rc 3), BAD_INTENT (rc 3), BAD_LEDGER, BAD_JOBS, BAD_WORD, BAD_FIELD, NO_INTENT, NO_JOBNAME, DUP_OP, NOT_FILED, NO_OPDONE, DUP_DONE, NO_FILE, NO_QUEUE, BUSY_SELF; DIFFER rc 3; usage rc 2.

## Scope
Inputs: the ops ledger, the runner queues, work/JOBS.tsv. Never: never writes the ledger; read only. SCOPE.md and ARCHITECTURE.md beside this page.

## Evidence
VM (SCO-A160): tests/test_ops_jobs_v2_1.py 14 of 14 (red first on v2: 8 of 14); the v1 suite on ops_jobs_v2_1.py 18 of 18.
Tests from the install: runner job 20270257 on the Mac (writable copies of the installed edition, proven equal with diff -rq), receipts team/SCOUT/loop_day_20261105/v20_fix/receipts/20270257/RESULTS.tsv, one row per test with its rc and last line; SCO-A160 REPORT.md quotes them.
Test commands (from a writable copy of this edition): `cd tree/team/SCOUT/pack_kit/ops_jobs_v2_1 && python3 -B tests/test_ops_jobs_v2_1.py`; `python3 -B ../ops_jobs_v1/tests/test_ops_jobs_v1.py $PWD/ops_jobs_v2_1.py`

## How to change it
Change the code or data in the dev tree (twin first), run its tests, stage a new edition (next number), write these pages for it, install it held by a runner job, rerun the tests from the install, then move current (skill volat-release). Never edit an installed edition.
