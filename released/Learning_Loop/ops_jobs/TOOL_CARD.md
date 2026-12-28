# TOOL CARD: ops_jobs OPS_JOBS_V2_1 (V2.1)
bridge-row words of a run: next free op id, first free rel queue, the JOBS.tsv row writers and the job census check (v2.1: check refuses a malformed JOBS row and an empty census).

## Commands
- `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/ops_jobs/current/tree/team/SCOUT/pack_kit/ops_jobs_v2_1/ops_jobs_v2_1.py nextop --ledger $LED --task $RK_TASK [--jobs $RK_WORK/JOBS.tsv] | relq --runner $ROOTQ --seat $RK_SEAT | check ...`

Full path of the main command: `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/ops_jobs/current/tree/team/SCOUT/pack_kit/ops_jobs_v2_1/ops_jobs_v2_1.py nextop --ledger $LED --task $RK_TASK [--jobs $RK_WORK/JOBS.tsv] | relq --runner $ROOTQ --seat $RK_SEAT | check ...`

## Reads and writes
- Reads: the ops ledger, the runner queues, work/JOBS.tsv.
- Writes: one word or a census line (SAME or DIFFER).
- Never: never writes the ledger; read only.

## Refusals
BAD_JOB_ROW, BAD_OPDONE_ROW, EMPTY_CENSUS (v2.1, check, rc 3), BAD_INTENT (rc 3), BAD_LEDGER, BAD_JOBS, BAD_WORD, BAD_FIELD, NO_INTENT, NO_JOBNAME, DUP_OP, NOT_FILED, NO_OPDONE, DUP_DONE, NO_FILE, NO_QUEUE, BUSY_SELF; DIFFER rc 3; usage rc 2.

## How to read the output
rc 0 is done; any refusal prints its word first, then the reason, and writes nothing. Read the word, fix the input it names, run again.

## Status
RELEASED 2026-11-06 by SCO-A160 (PLAYGROUND tool, TEST, not reviewed). Settings: $LED, $RK_TASK, $RK_SEAT, $RK_WORK, $ROOTQ: lines of ops/RUN_ENV.sh (run_kit init).

## How to change it
See README.md (a new edition through the volat-release skill).
