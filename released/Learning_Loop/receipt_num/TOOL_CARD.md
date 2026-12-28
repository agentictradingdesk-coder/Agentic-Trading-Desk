# TOOL CARD: receipt_num RECEIPT_NUM_V3_1 (V3.1)
seal a number from an input file into a receipt and check it later (v3: DUP_HEADER refused, exact decimal count_ge).

## Commands
- `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/receipt_num/current/tree/team/SCOUT/pack_kit/receipt_num_v3/receipt_num_v3.py add --receipt R --name N --op OP --input F [--column C] [--value V] [--format tsv|jsonl] | check --receipt R`

Full path of the main command: `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/receipt_num/current/tree/team/SCOUT/pack_kit/receipt_num_v3/receipt_num_v3.py add --receipt R --name N --op OP --input F [--column C] [--value V] [--format tsv|jsonl] | check --receipt R`

## Reads and writes
- Reads: a TSV or JSONL input.
- Writes: receipt lines with the number and the input sha16.
- Never: never compares numbers as floats; never edits an input.

## Refusals
DUP_HEADER, NOT_NUMBER, BAD_ROW, BAD_LINE, NO_INPUT, NO_HEADER, NO_COLUMN, FILTER_FORMAT.

## How to read the output
rc 0 is done; any refusal prints its word first, then the reason, and writes nothing. Read the word, fix the input it names, run again.

## Status
RELEASED 2026-11-06 by SCO-A160 (PLAYGROUND tool, TEST, not reviewed). Settings: none: every input is an argument.

## How to change it
See README.md (a new edition through the volat-release skill).
