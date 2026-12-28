# TOOL CARD: classify_line CLASSIFY_LINE_V2_1 (V2.1)
read the one VERDICT line of a novelty decision in novelty_v5 forms (COPY, NEW SIDE, MIRROR, NEAR, NEW).

## Commands
- `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/classify_line/current/tree/team/SCOUT/pack_kit/classify_line_v2/classify_line_v2.py --idea IDEA --v V --lean FADE|FOLLOW --claim-kind SIDE|SIZE --decide work/DECIDE_V1.txt`

Full path of the main command: `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/classify_line/current/tree/team/SCOUT/pack_kit/classify_line_v2/classify_line_v2.py --idea IDEA --v V --lean FADE|FOLLOW --claim-kind SIDE|SIZE --decide work/DECIDE_V1.txt`

## Reads and writes
- Reads: the decide file of a run.
- Writes: novelty word and rc.
- Never: never guesses a verdict word.

## Refusals
NO_VERDICT, BAD_WORD, BAD_COUNT, TRUE_MISMATCH, USAGE.

## How to read the output
rc 0 is done; any refusal prints its word first, then the reason, and writes nothing. Read the word, fix the input it names, run again.

## Status
RELEASED 2026-11-06 by SCO-A160 (PLAYGROUND tool, TEST, not reviewed). Settings: none: every input is an argument.

## How to change it
See README.md (a new edition through the volat-release skill).
