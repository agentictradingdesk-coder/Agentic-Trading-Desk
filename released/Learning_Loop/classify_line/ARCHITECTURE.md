# ARCHITECTURE: classify_line CLASSIFY_LINE_V2_1 (SCOUT, 2026-11-06; status: RELEASED)

From Templates/ARCHITECTURE_TEMPLATE_V1.md, short form.

## 1. Identity
classify_line, edition CLASSIFY_LINE_V2_1, area Learning_Loop, owner SCOUT; code `tree/team/SCOUT/pack_kit/classify_line_v2/classify_line_v2.py` (sha16 in RELEASE_CLASSIFY_LINE_V2_1.json). Edition before: CLASSIFY_LINE_V2.

## 2. Purpose and scope
read the one VERDICT line of a novelty decision in novelty_v5 forms (COPY, NEW SIDE, MIRROR, NEAR, NEW). Does NOT: never guesses a verdict word.

## 3. Requirements
Python 3 standard library only; the header text of the code is the specification.

## 5. Data
- Inputs: the decide file of a run.
- Outputs: novelty word and rc.
- Settings: none: every input is an argument.
- Time: UTC from the clock.
- Refusals: NO_VERDICT, BAD_WORD, BAD_COUNT, TRUE_MISMATCH, USAGE.

## 6. Design
The code and its pinned helpers kept at their dev paths under tree/.

## 7. Interfaces
- `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/classify_line/current/tree/team/SCOUT/pack_kit/classify_line_v2/classify_line_v2.py --idea IDEA --v V --lean FADE|FOLLOW --claim-kind SIDE|SIZE --decide work/DECIDE_V1.txt`

## 9. Placement
`${HOME_DIR}/volat_release/Learning_Loop/classify_line/CLASSIFY_LINE_V2_1/tree/` keeps the dev layout, so pinned sibling paths resolve; read only.

## 12. Tests
Code equal to CLASSIFY_LINE_V2 (tests then: Mac and VM: 5 of 5 pass). Tests from the install: runner job 20270257 on the Mac (writable copies of the installed edition, proven equal with diff -rq), receipts team/SCOUT/loop_day_20261105/v20_fix/receipts/20270257/RESULTS.tsv, one row per test with its rc and last line; SCO-A160 REPORT.md quotes them.

## 13. Release
Documents only: the tree of CLASSIFY_LINE_V2 byte for byte (no code changed); README.md and TOOL_CARD.md added (fix R4 of GPT REVIEW 79f65b1023788453: the 6 Nov editions had SCOPE and ARCHITECTURE only).

## 15. Safety
No git, no rm, no network. never guesses a verdict word.
