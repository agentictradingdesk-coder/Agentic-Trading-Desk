# TOOL CARD: read_once READ_ONCE_V2_1 (V2.1)
read a file or a QUESTIONS step once and log it; a second read needs --again and a why (v2: the check is inside the log lock).

## Commands
- `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/read_once/current/tree/team/SCOUT/pack_kit/read_once_v2/read_once_v2.py read --log work/READ_ONCE.tsv --file F [--lines A-B] --why "<why>" [--again]`

Full path of the main command: `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/read_once/current/tree/team/SCOUT/pack_kit/read_once_v2/read_once_v2.py read --log work/READ_ONCE.tsv --file F [--lines A-B] --why "<why>" [--again]`

## Reads and writes
- Reads: a file, the run log work/READ_ONCE.tsv.
- Writes: the text read and one log row.
- Never: never prints content on a refused read.

## Refusals
SECOND_READ, BAD_LOG, BAD_RANGE, BAD_QUESTIONS, NO_WHY, NO_QUESTIONS, NO_FILE.

## How to read the output
rc 0 is done; any refusal prints its word first, then the reason, and writes nothing. Read the word, fix the input it names, run again.

## Status
RELEASED 2026-11-06 by SCO-A160 (PLAYGROUND tool, TEST, not reviewed). Settings: none: every input is an argument.

## How to change it
See README.md (a new edition through the volat-release skill).
