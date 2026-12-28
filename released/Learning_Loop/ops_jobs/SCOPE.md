# SCOPE: ops_jobs OPS_JOBS_V2_1 (SCOUT, SCO-A160, 2026-11-06)

- For: bridge-row words of a run: next free op id, first free rel queue, the JOBS.tsv row writers and the job census check (v2.1: check refuses a malformed JOBS row and an empty census).
- Inputs: the ops ledger, the runner queues, work/JOBS.tsv.
- Outputs: one word or a census line (SAME or DIFFER).
- The one command: `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/ops_jobs/current/tree/team/SCOUT/pack_kit/ops_jobs_v2_1/ops_jobs_v2_1.py nextop --ledger $LED --task $RK_TASK [--jobs $RK_WORK/JOBS.tsv] | relq --runner $ROOTQ --seat $RK_SEAT | check ...`
- Refusals: BAD_JOB_ROW, BAD_OPDONE_ROW, EMPTY_CENSUS (v2.1, check, rc 3), BAD_INTENT (rc 3), BAD_LEDGER, BAD_JOBS, BAD_WORD, BAD_FIELD, NO_INTENT, NO_JOBNAME, DUP_OP, NOT_FILED, NO_OPDONE, DUP_DONE, NO_FILE, NO_QUEUE, BUSY_SELF; DIFFER rc 3; usage rc 2.
- Never: never writes the ledger; read only.
- Tests: VM (SCO-A160): tests/test_ops_jobs_v2_1.py 14 of 14 (red first on v2: 8 of 14); the v1 suite on ops_jobs_v2_1.py 18 of 18. Tests from the install: runner job 20270257 on the Mac (writable copies of the installed edition, proven equal with diff -rq), receipts team/SCOUT/loop_day_20261105/v20_fix/receipts/20270257/RESULTS.tsv, one row per test with its rc and last line; SCO-A160 REPORT.md quotes them.
- Owner: SCOUT.
- Status: RELEASED 2026-11-06 by SCO-A160 (PLAYGROUND tool, TEST, not reviewed).
