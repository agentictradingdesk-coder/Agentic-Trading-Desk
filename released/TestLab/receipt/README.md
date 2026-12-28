# receipt (RECEIPT_V1_1)

Edition RECEIPT_V1_1, released 2026-12-07T21:51:15Z by the TESTLAB seat. Every step of the test lab's fixed path (flow_one: scope, rules,
research, contract, architecture, judge, tests before code, owner's yes, build, every test level, verdict, a fresh
agent's trial, register) passed with an independent review; STATUS.md lists each step and its receipt.

What it does: Write exactly one receipt per lab check, always in the same fixed shape, as a parquet file: tool name and version fingerprint, check name, input fingerprint, the pass line and when it was written, the result with its counts, and the run duration.

Run: `python src/receipt.py DRAFT_PARQUET RECEIPTS_DIR` from this folder, with `${HOME_DIR}/dev/AI_Trading_Team/testlab/.venv/bin/python`.
Input: one-row draft parquet from the check: tool str, tool_fp str (sha16 of the tool code), check str, input_fp str (sha16 of the input), pass_line str, pass_line_utc timestamp s UTC, started_utc timestamp s UTC, result str PASS or FAIL, n_cases int, n_pass int, n_fail int, run_s float seconds
Output: one receipt: one run of one check on one tool edition and one input, in the fixed receipt schema, written once and never rewritten
Real days: 

## How to change
A change is a new edition, never an edit here: ask the test lab (testlab/k ask receipt <ask file>), the keeper takes the
tool through every step again, then `python3 -B testlab/keeper/release_testlab.py receipt --version <next>` releases it.
