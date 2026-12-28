# ARCHITECTURE: read_once READ_ONCE_V2_1 (SCOUT, 2026-11-06; status: RELEASED)

From Templates/ARCHITECTURE_TEMPLATE_V1.md, short form.

## 1. Identity
read_once, edition READ_ONCE_V2_1, area Learning_Loop, owner SCOUT; code `tree/team/SCOUT/pack_kit/read_once_v2/read_once_v2.py` (sha16 in RELEASE_READ_ONCE_V2_1.json). Edition before: READ_ONCE_V2.

## 2. Purpose and scope
read a file or a QUESTIONS step once and log it; a second read needs --again and a why (v2: the check is inside the log lock). Does NOT: never prints content on a refused read.

## 3. Requirements
Python 3 standard library only; the header text of the code is the specification.

## 5. Data
- Inputs: a file, the run log work/READ_ONCE.tsv.
- Outputs: the text read and one log row.
- Settings: none: every input is an argument.
- Time: UTC from the clock.
- Refusals: SECOND_READ, BAD_LOG, BAD_RANGE, BAD_QUESTIONS, NO_WHY, NO_QUESTIONS, NO_FILE.

## 6. Design
The code and its pinned helpers kept at their dev paths under tree/.

## 7. Interfaces
- `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/read_once/current/tree/team/SCOUT/pack_kit/read_once_v2/read_once_v2.py read --log work/READ_ONCE.tsv --file F [--lines A-B] --why "<why>" [--again]`

## 9. Placement
`${HOME_DIR}/volat_release/Learning_Loop/read_once/READ_ONCE_V2_1/tree/` keeps the dev layout, so pinned sibling paths resolve; read only.

## 12. Tests
Code equal to READ_ONCE_V2 (tests then: VM: 7 of 7 pass. Mac: 3 of 7 (race tests n01, n02, n03, n07 fail): the race guard is unproven on the Mac). Tests from the install: runner job 20270257 on the Mac (writable copies of the installed edition, proven equal with diff -rq), receipts team/SCOUT/loop_day_20261105/v20_fix/receipts/20270257/RESULTS.tsv, one row per test with its rc and last line; SCO-A160 REPORT.md quotes them.

## 13. Release
Documents only: the tree of READ_ONCE_V2 byte for byte (no code changed); README.md and TOOL_CARD.md added (fix R4 of GPT REVIEW 79f65b1023788453: the 6 Nov editions had SCOPE and ARCHITECTURE only).

## 15. Safety
No git, no rm, no network. never prints content on a refused read.
