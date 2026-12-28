# ARCHITECTURE: ops_jobs OPS_JOBS_V2_1 (SCOUT, 2026-11-06; status: RELEASED)

From Templates/ARCHITECTURE_TEMPLATE_V1.md, short form.

## 1. Identity
ops_jobs, edition OPS_JOBS_V2_1, area Learning_Loop, owner SCOUT; code `tree/team/SCOUT/pack_kit/ops_jobs_v2_1/ops_jobs_v2_1.py` (sha16 in RELEASE_OPS_JOBS_V2_1.json). Edition before: OPS_JOBS_V2.

## 2. Purpose and scope
bridge-row words of a run: next free op id, first free rel queue, the JOBS.tsv row writers and the job census check (v2.1: check refuses a malformed JOBS row and an empty census). Does NOT: never writes the ledger; read only.

## 3. Requirements
Python 3 standard library only; the header text of the code is the specification.

## 5. Data
- Inputs: the ops ledger, the runner queues, work/JOBS.tsv.
- Outputs: one word or a census line (SAME or DIFFER).
- Settings: $LED, $RK_TASK, $RK_SEAT, $RK_WORK, $ROOTQ: lines of ops/RUN_ENV.sh (run_kit init).
- Time: UTC from the clock.
- Refusals: BAD_JOB_ROW, BAD_OPDONE_ROW, EMPTY_CENSUS (v2.1, check, rc 3), BAD_INTENT (rc 3), BAD_LEDGER, BAD_JOBS, BAD_WORD, BAD_FIELD, NO_INTENT, NO_JOBNAME, DUP_OP, NOT_FILED, NO_OPDONE, DUP_DONE, NO_FILE, NO_QUEUE, BUSY_SELF; DIFFER rc 3; usage rc 2.

## 6. Design
The code and its pinned helpers kept at their dev paths under tree/.

## 7. Interfaces
- `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/ops_jobs/current/tree/team/SCOUT/pack_kit/ops_jobs_v2_1/ops_jobs_v2_1.py nextop --ledger $LED --task $RK_TASK [--jobs $RK_WORK/JOBS.tsv] | relq --runner $ROOTQ --seat $RK_SEAT | check ...`

## 9. Placement
`${HOME_DIR}/volat_release/Learning_Loop/ops_jobs/OPS_JOBS_V2_1/tree/` keeps the dev layout, so pinned sibling paths resolve; read only.

## 12. Tests
VM (SCO-A160): tests/test_ops_jobs_v2_1.py 14 of 14 (red first on v2: 8 of 14); the v1 suite on ops_jobs_v2_1.py 18 of 18. Tests from the install: runner job 20270257 on the Mac (writable copies of the installed edition, proven equal with diff -rq), receipts team/SCOUT/loop_day_20261105/v20_fix/receipts/20270257/RESULTS.tsv, one row per test with its rc and last line; SCO-A160 REPORT.md quotes them.

## 13. Release
OPS_JOBS_V2 (ops_jobs_v2.py f67aee8f46ce45ff kept byte equal in the tree, so TOOLS_V20 pins still hold) plus ops_jobs_v2_1.py: check reads every JOBS.tsv row strictly (job row: 5 fields, utc, <TASK>-OP<nn>, <number>_judge_<name>; opdone row: 3 fields naming a job row above) and refuses BAD_JOB_ROW, BAD_OPDONE_ROW, EMPTY_CENSUS instead of printing SAME. Fix R2 (H6) of GPT REVIEW 79f65b1023788453.

## 15. Safety
No git, no rm, no network. never writes the ledger; read only.
