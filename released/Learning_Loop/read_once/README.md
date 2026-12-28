# read_once READ_ONCE_V2_1 (V2.1): read a file or a QUESTIONS step once and log it; a second read needs --again and a why (v2: the check is inside the log lock)

Edition READ_ONCE_V2_1 of read_once, area Learning_Loop, owner SCOUT. RELEASED 2026-11-06 by SCO-A160 (PLAYGROUND tool, TEST, not reviewed).

## What changed in V2.1
Documents only: the tree of READ_ONCE_V2 byte for byte (no code changed); README.md and TOOL_CARD.md added (fix R4 of GPT REVIEW 79f65b1023788453: the 6 Nov editions had SCOPE and ARCHITECTURE only).

## Preparation
python3 3.9 or newer, standard library only. Run from any folder; the tool reads only the paths you give it.

## Settings
none: every input is an argument.

## Command
`python3 -B ${HOME_DIR}/volat_release/Learning_Loop/read_once/current/tree/team/SCOUT/pack_kit/read_once_v2/read_once_v2.py read --log work/READ_ONCE.tsv --file F [--lines A-B] --why "<why>" [--again]`

All commands: see TOOL_CARD.md.

## Output
the text read and one log row.

## Refusals
SECOND_READ, BAD_LOG, BAD_RANGE, BAD_QUESTIONS, NO_WHY, NO_QUESTIONS, NO_FILE.

## Scope
Inputs: a file, the run log work/READ_ONCE.tsv. Never: never prints content on a refused read. SCOPE.md and ARCHITECTURE.md beside this page.

## Evidence
Code equal to READ_ONCE_V2 (tests then: VM: 7 of 7 pass. Mac: 3 of 7 (race tests n01, n02, n03, n07 fail): the race guard is unproven on the Mac).
Tests from the install: runner job 20270257 on the Mac (writable copies of the installed edition, proven equal with diff -rq), receipts team/SCOUT/loop_day_20261105/v20_fix/receipts/20270257/RESULTS.tsv, one row per test with its rc and last line; SCO-A160 REPORT.md quotes them.

## How to change it
Change the code or data in the dev tree (twin first), run its tests, stage a new edition (next number), write these pages for it, install it held by a runner job, rerun the tests from the install, then move current (skill volat-release). Never edit an installed edition.
