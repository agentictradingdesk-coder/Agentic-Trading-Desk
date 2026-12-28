# classify_line CLASSIFY_LINE_V2_1 (V2.1): read the one VERDICT line of a novelty decision in novelty_v5 forms (COPY, NEW SIDE, MIRROR, NEAR, NEW)

Edition CLASSIFY_LINE_V2_1 of classify_line, area Learning_Loop, owner SCOUT. RELEASED 2026-11-06 by SCO-A160 (PLAYGROUND tool, TEST, not reviewed).

## What changed in V2.1
Documents only: the tree of CLASSIFY_LINE_V2 byte for byte (no code changed); README.md and TOOL_CARD.md added (fix R4 of GPT REVIEW 79f65b1023788453: the 6 Nov editions had SCOPE and ARCHITECTURE only).

## Preparation
python3 3.9 or newer, standard library only. Run from any folder; the tool reads only the paths you give it.

## Settings
none: every input is an argument.

## Command
`python3 -B ${HOME_DIR}/volat_release/Learning_Loop/classify_line/current/tree/team/SCOUT/pack_kit/classify_line_v2/classify_line_v2.py --idea IDEA --v V --lean FADE|FOLLOW --claim-kind SIDE|SIZE --decide work/DECIDE_V1.txt`

All commands: see TOOL_CARD.md.

## Output
novelty word and rc.

## Refusals
NO_VERDICT, BAD_WORD, BAD_COUNT, TRUE_MISMATCH, USAGE.

## Scope
Inputs: the decide file of a run. Never: never guesses a verdict word. SCOPE.md and ARCHITECTURE.md beside this page.

## Evidence
Code equal to CLASSIFY_LINE_V2 (tests then: Mac and VM: 5 of 5 pass).
Tests from the install: runner job 20270257 on the Mac (writable copies of the installed edition, proven equal with diff -rq), receipts team/SCOUT/loop_day_20261105/v20_fix/receipts/20270257/RESULTS.tsv, one row per test with its rc and last line; SCO-A160 REPORT.md quotes them.

## How to change it
Change the code or data in the dev tree (twin first), run its tests, stage a new edition (next number), write these pages for it, install it held by a runner job, rerun the tests from the install, then move current (skill volat-release). Never edit an installed edition.
