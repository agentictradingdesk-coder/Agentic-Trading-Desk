# receipt_num RECEIPT_NUM_V3_1 (V3.1): seal a number from an input file into a receipt and check it later (v3: DUP_HEADER refused, exact decimal count_ge)

Edition RECEIPT_NUM_V3_1 of receipt_num, area Learning_Loop, owner SCOUT. RELEASED 2026-11-06 by SCO-A160 (PLAYGROUND tool, TEST, not reviewed).

## What changed in V3.1
Documents only: the tree of RECEIPT_NUM_V3 byte for byte (no code changed); README.md and TOOL_CARD.md added (fix R4 of GPT REVIEW 79f65b1023788453: the 6 Nov editions had SCOPE and ARCHITECTURE only).

## Preparation
python3 3.9 or newer, standard library only. Run from any folder; the tool reads only the paths you give it.

## Settings
none: every input is an argument.

## Command
`python3 -B ${HOME_DIR}/volat_release/Learning_Loop/receipt_num/current/tree/team/SCOUT/pack_kit/receipt_num_v3/receipt_num_v3.py add --receipt R --name N --op OP --input F [--column C] [--value V] [--format tsv|jsonl] | check --receipt R`

All commands: see TOOL_CARD.md.

## Output
receipt lines with the number and the input sha16.

## Refusals
DUP_HEADER, NOT_NUMBER, BAD_ROW, BAD_LINE, NO_INPUT, NO_HEADER, NO_COLUMN, FILTER_FORMAT.

## Scope
Inputs: a TSV or JSONL input. Never: never compares numbers as floats; never edits an input. SCOPE.md and ARCHITECTURE.md beside this page.

## Evidence
Code equal to RECEIPT_NUM_V3 (tests then: Mac and VM: 9 of 9 pass).
Tests from the install: runner job 20270257 on the Mac (writable copies of the installed edition, proven equal with diff -rq), receipts team/SCOUT/loop_day_20261105/v20_fix/receipts/20270257/RESULTS.tsv, one row per test with its rc and last line; SCO-A160 REPORT.md quotes them.

## How to change it
Change the code or data in the dev tree (twin first), run its tests, stage a new edition (next number), write these pages for it, install it held by a runner job, rerun the tests from the install, then move current (skill volat-release). Never edit an installed edition.
