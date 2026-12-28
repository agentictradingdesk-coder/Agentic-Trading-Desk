# doc_check (DOC_CHECK_V1_0)

Edition DOC_CHECK_V1_0, released 2026-12-07T23:09:57Z by the TESTLAB seat. Every step of the test lab's fixed path (flow_one: scope, rules,
research, contract, architecture, judge, tests before code, owner's yes, build, every test level, verdict, a fresh
agent's trial, register) passed with an independent review; STATUS.md lists each step and its receipt.

What it does: Given one tool folder, check that its documents (SCOPE.md, ARCHITECTURE.md against every heading of the architecture template read from the template file, the README or tool card when present, and the tool's row in the lab's tools index) are present, filled and true today: every written fingerprint matches its file, every named path exists, and every command in a fenced block runs its --help without error; write one parquet row per finding and one receipt in the lab's receipt shape with the counts.

Run: `testlab/.venv/bin/python -B testlab/tools/doc_check/src/doc_check.py --tool-dir TOOL_DIR --template ARCHITECTURE_TEMPLATE.md --index TOOLS_INDEX.parquet --out OUT_DIR` from this folder, with `${HOME_DIR}/dev/AI_Trading_Team/testlab/.venv/bin/python`.
Input: one tool folder (the test lab layout: SCOPE.md, ARCHITECTURE.md, optional README.md or a tool card) read as it is, never changed. The architecture template file whose level-2 headings are the sections to find. The lab tools index parquet, one row per tool with a tool column; only the row whose tool equals the folder name is read. No time columns are compared; started_utc and written_utc in the receipt are UTC to the second
Output: OUT_DIR/findings.parquet: one row is one fault found in one document: tool, document (file name or the index), place (section heading or line number), kind (missing / empty / wrong fingerprint / missing path / command fails), expected, found, all as text. A folder with no fault gives zero rows with these columns
Real days: 

## How to change
A change is a new edition, never an edit here: ask the test lab (testlab/k ask doc_check <ask file>), the keeper takes the
tool through every step again, then `python3 -B testlab/keeper/release_testlab.py doc_check --version <next>` releases it.
