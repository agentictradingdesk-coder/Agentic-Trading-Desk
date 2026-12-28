# ARCHITECTURE: receipt_num RECEIPT_NUM_V3_1 (SCOUT, 2026-11-06; status: RELEASED)

From Templates/ARCHITECTURE_TEMPLATE_V1.md, short form.

## 1. Identity
receipt_num, edition RECEIPT_NUM_V3_1, area Learning_Loop, owner SCOUT; code `tree/team/SCOUT/pack_kit/receipt_num_v3/receipt_num_v3.py` (sha16 in RELEASE_RECEIPT_NUM_V3_1.json). Edition before: RECEIPT_NUM_V3.

## 2. Purpose and scope
seal a number from an input file into a receipt and check it later (v3: DUP_HEADER refused, exact decimal count_ge). Does NOT: never compares numbers as floats; never edits an input.

## 3. Requirements
Python 3 standard library only; the header text of the code is the specification.

## 5. Data
- Inputs: a TSV or JSONL input.
- Outputs: receipt lines with the number and the input sha16.
- Settings: none: every input is an argument.
- Time: UTC from the clock.
- Refusals: DUP_HEADER, NOT_NUMBER, BAD_ROW, BAD_LINE, NO_INPUT, NO_HEADER, NO_COLUMN, FILTER_FORMAT.

## 6. Design
The code and its pinned helpers kept at their dev paths under tree/.

## 7. Interfaces
- `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/receipt_num/current/tree/team/SCOUT/pack_kit/receipt_num_v3/receipt_num_v3.py add --receipt R --name N --op OP --input F [--column C] [--value V] [--format tsv|jsonl] | check --receipt R`

## 9. Placement
`${HOME_DIR}/volat_release/Learning_Loop/receipt_num/RECEIPT_NUM_V3_1/tree/` keeps the dev layout, so pinned sibling paths resolve; read only.

## 12. Tests
Code equal to RECEIPT_NUM_V3 (tests then: Mac and VM: 9 of 9 pass). Tests from the install: runner job 20270257 on the Mac (writable copies of the installed edition, proven equal with diff -rq), receipts team/SCOUT/loop_day_20261105/v20_fix/receipts/20270257/RESULTS.tsv, one row per test with its rc and last line; SCO-A160 REPORT.md quotes them.

## 13. Release
Documents only: the tree of RECEIPT_NUM_V3 byte for byte (no code changed); README.md and TOOL_CARD.md added (fix R4 of GPT REVIEW 79f65b1023788453: the 6 Nov editions had SCOPE and ARCHITECTURE only).

## 15. Safety
No git, no rm, no network. never compares numbers as floats; never edits an input.
