# SCOPE: read_once READ_ONCE_V2_1 (SCOUT, SCO-A160, 2026-11-06)

- For: read a file or a QUESTIONS step once and log it; a second read needs --again and a why (v2: the check is inside the log lock).
- Inputs: a file, the run log work/READ_ONCE.tsv.
- Outputs: the text read and one log row.
- The one command: `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/read_once/current/tree/team/SCOUT/pack_kit/read_once_v2/read_once_v2.py read --log work/READ_ONCE.tsv --file F [--lines A-B] --why "<why>" [--again]`
- Refusals: SECOND_READ, BAD_LOG, BAD_RANGE, BAD_QUESTIONS, NO_WHY, NO_QUESTIONS, NO_FILE.
- Never: never prints content on a refused read.
- Tests: Code equal to READ_ONCE_V2 (tests then: VM: 7 of 7 pass. Mac: 3 of 7 (race tests n01, n02, n03, n07 fail): the race guard is unproven on the Mac). Tests from the install: runner job 20270257 on the Mac (writable copies of the installed edition, proven equal with diff -rq), receipts team/SCOUT/loop_day_20261105/v20_fix/receipts/20270257/RESULTS.tsv, one row per test with its rc and last line; SCO-A160 REPORT.md quotes them.
- Owner: SCOUT.
- Status: RELEASED 2026-11-06 by SCO-A160 (PLAYGROUND tool, TEST, not reviewed).
