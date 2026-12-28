# SCOPE: receipt_num RECEIPT_NUM_V3_1 (SCOUT, SCO-A160, 2026-11-06)

- For: seal a number from an input file into a receipt and check it later (v3: DUP_HEADER refused, exact decimal count_ge).
- Inputs: a TSV or JSONL input.
- Outputs: receipt lines with the number and the input sha16.
- The one command: `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/receipt_num/current/tree/team/SCOUT/pack_kit/receipt_num_v3/receipt_num_v3.py add --receipt R --name N --op OP --input F [--column C] [--value V] [--format tsv|jsonl] | check --receipt R`
- Refusals: DUP_HEADER, NOT_NUMBER, BAD_ROW, BAD_LINE, NO_INPUT, NO_HEADER, NO_COLUMN, FILTER_FORMAT.
- Never: never compares numbers as floats; never edits an input.
- Tests: Code equal to RECEIPT_NUM_V3 (tests then: Mac and VM: 9 of 9 pass). Tests from the install: runner job 20270257 on the Mac (writable copies of the installed edition, proven equal with diff -rq), receipts team/SCOUT/loop_day_20261105/v20_fix/receipts/20270257/RESULTS.tsv, one row per test with its rc and last line; SCO-A160 REPORT.md quotes them.
- Owner: SCOUT.
- Status: RELEASED 2026-11-06 by SCO-A160 (PLAYGROUND tool, TEST, not reviewed).
