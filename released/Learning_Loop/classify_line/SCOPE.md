# SCOPE: classify_line CLASSIFY_LINE_V2_1 (SCOUT, SCO-A160, 2026-11-06)

- For: read the one VERDICT line of a novelty decision in novelty_v5 forms (COPY, NEW SIDE, MIRROR, NEAR, NEW).
- Inputs: the decide file of a run.
- Outputs: novelty word and rc.
- The one command: `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/classify_line/current/tree/team/SCOUT/pack_kit/classify_line_v2/classify_line_v2.py --idea IDEA --v V --lean FADE|FOLLOW --claim-kind SIDE|SIZE --decide work/DECIDE_V1.txt`
- Refusals: NO_VERDICT, BAD_WORD, BAD_COUNT, TRUE_MISMATCH, USAGE.
- Never: never guesses a verdict word.
- Tests: Code equal to CLASSIFY_LINE_V2 (tests then: Mac and VM: 5 of 5 pass). Tests from the install: runner job 20270257 on the Mac (writable copies of the installed edition, proven equal with diff -rq), receipts team/SCOUT/loop_day_20261105/v20_fix/receipts/20270257/RESULTS.tsv, one row per test with its rc and last line; SCO-A160 REPORT.md quotes them.
- Owner: SCOUT.
- Status: RELEASED 2026-11-06 by SCO-A160 (PLAYGROUND tool, TEST, not reviewed).
