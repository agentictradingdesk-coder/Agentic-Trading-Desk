# ARCHITECTURE: luck_fdr V0.1 (BUILDER7, 8 Dec 2026; status: built, at B8 register)

## 1. Identity
| field | value |
|---|---|
| tool | luck_fdr (testlab/tools/luck_fdr), V0.1, test lab, owner seat BUILDER7 |
| reviewers | tester T2-T3, judge J1 (judge = tests), fresh trial X1 (testlab/keeper/flow_one.toml) |
| asked by | the owner's analysis shelf (ASK.md) |
| related | runs testlab/tools/passline_ledger count (for N) and testlab/tools/receipt as their own commands |

## 2. Purpose and scope
2.1 Question: which of N results survive once every try is counted (ASK.md line 1).
2.2 Not done: re-implement any correction statsmodels does; take N from an argument or by hand; read market minutes or coin-days (real_days no, answers.toml); a return after costs (no return is read, ask lines 10-11); raw p from --t alone (refused, section 19); a text document as output.
2.3 Users: the analysis shelf and any lab member run the one command and read results.parquet; the tester's tests.
2.4 Done: the tester's tests pass in testlab/.venv_analysis: corrected p and kept flags equal statsmodels multipletests on known cases; N comes from the ledger; refusals write no results file.

## 3. Requirements
| id | the tool must | in the code |
|---|---|---|
| F1 | read N as n_tries of the passline_ledger count row for --check and --question, run as its own command; no argument for N | read_n |
| F2 | refuse when no ledger row exists or N is smaller than the table's rows | read_n, run |
| F3 | count the N minus rows tries not in the table as p = 1 in the correction (as R p.adjust n does), never write them | correct |
| F4 | raw p = --p as is; --t alone is refused with exit 2 (raw p from t is open, section 19) | read_results |
| F5 | p_by, kept_by, p_bh, kept_bh from multipletests fdr_by and fdr_bh at --rate, as statsmodels gives them | correct |
| F6 | kept_t3 = t strictly greater than 3 (T_BAR), null with no --t | result_table |
| F7 | write results.parquet: id, raw_p, t, p_by, kept_by, p_bh, kept_bh, kept_t3, n_tries (answers.toml output_row) | result_table, run |
| F8 | on any refusal write no results file, only the receipt FAIL, and exit non-zero; never change an input, never overwrite an output | run, main |
| F9 | one receipt through the receipt tool run as its own command | write_receipt |
Non-functional: seconds per run (R11); 1 core; same rows in the same order on a re-run; memory: the id, p and t columns only. Availability N/A.
Constraints: testlab/.venv_analysis (statsmodels); imports set at B4: statsmodels, numpy, pyarrow, subprocess, json; the code also uses the standard argparse, datetime, hashlib, os and sys.
Owner laws: RULES.md R1-R14; lessons CL01-CL05, TL01, TL05, L-007-L-009 (set at B2).

## 4. Context
RESULTS.parquet + LEDGER.parquet (through passline_ledger count) -> [luck_fdr] -> OUT_DIR/results.parquet, OUT_DIR/receipts -> analysis shelf, tester. Contracts: answers.toml (B5); the receipt draft schema DRAFT_SCHEMA in src/luck_fdr.py, as testlab/tools/receipt/src/receipt.py takes it.

## 5. Data
5.1 Inputs (arguments, never copied):
- --input RESULTS.parquet: one row per result; --id names the id column; --p a column of raw p-values (0 to 1); --t a column of t-statistics. Only these columns are read.
- --rate: strictly between 0 and 1, given to multipletests alpha.
- --ledger LEDGER.parquet: a pass-line ledger written only by the released tool passline_ledger (~/volat_release/TestLab/passline_ledger, PASSLINE_LEDGER_V1_0, the lab copy testlab/tools/passline_ledger), never a table made by hand (a hand-made table has no fp column and passline_ledger count stops on it). luck_fdr reads it only through `passline_ledger.py count`. N is the number of try rows for --check and --question; it must be at least the number of result rows.
- How to make a ledger for a trial (each --out folder must exist first, lab owner ruling luck_fdr_2):
  `testlab/.venv/bin/python -B testlab/tools/passline_ledger/src/passline_ledger.py stamp --ledger L.parquet --out OUT1 --check CHECK --tool TOOL --question Q --line "TEXT" --numbers 0.05 --who NAME`,
  then once per try: `... passline_ledger.py try --ledger L.parquet --out OUT2 --check CHECK --tool TOOL --question Q --started UTC_NOW_AFTER_THE_STAMP --receipt ANY_RECEIPT_PARQUET` (for example OUT1/row.parquet). Then run luck_fdr with --ledger L.parquet --check CHECK --question Q.
- --out OUT_DIR: made if missing.
Refused before any results file (exit 2): a missing input file or column, a p outside 0 to 1 or null, a rate outside 0 to 1, no --p.
5.2 Outputs in OUT_DIR: results.parquet (key id; F7); draft.parquet (the one-row receipt draft); receipts/ (the receipt tool's output). OUT_DIR/ledger_count/ holds passline_ledger count's output while N is read and is removed after. stdout: one JSON line {results, receipt, faults}.
5.3 Time: N/A: no market time is read; receipt times are UTC whole seconds.
5.4 Empty and refused: t null and kept_t3 null with no --t; a refusal writes REFUSED and the faults on stderr, the receipt FAIL, and no results file.

## 6. Design
6.1 Layers (all in src/luck_fdr.py, the only file of src/):
| layer | functions |
|---|---|
| L1 settings | N/A: all arguments (R7, R13); constants TOOL, DRAFT_SCHEMA, LAB_LAYOUTS, RECEIPT_PARTS, LEDGER_PARTS, CHILD_LIMIT_S = 120 s, COUNT_DIR, T_BAR = 3.0 |
| L2 readers | file_bytes, read_results, column_floats, ancestors, find_tool (searches the folders above the code and the working folder, never ../..), remove_tree, read_n (subprocess passline_ledger count) |
| L3 compute | correct (pads N minus rows p = 1, multipletests fdr_by and fdr_bh, the table's rows out), result_table (raw_p, t, kept_t3, n_tries) |
| L4 writers | sha16, write_receipt (draft.parquet, then subprocess receipt tool into OUT_DIR/receipts) |
| L5 entry | parse_args, to_second, run, main |
6.2 Flow: main -> parse_args -> run: read_results (refuse, exit 2) -> read_n -> refuse if no row, N under rows or results.parquet exists (exit 3) -> result_table -> correct -> write results.parquet -> main: draft -> write_receipt -> JSON on stdout.
6.3 Quantity register:
| quantity | defined in | source |
|---|---|---|
| N | read_n | decisions.toml which N |
| raw_p | result_table | --p as given |
| p_by, kept_by, p_bh, kept_bh | correct (statsmodels) | decisions.toml which corrections |
| kept_t3 | result_table, T_BAR | decisions.toml the t > 3 bar |
| receipt n_cases, n_pass (kept_by), n_fail, result | run, main | answers.toml receipt_fields |
6.4 One process; children for passline_ledger and the receipt tool through subprocess, each under CHILD_LIMIT_S; no threads.
6.5 Exit codes: 0 written, results and receipt paths on stdout; 2 bad or missing input; 3 ledger count failed, no ledger row, N under rows, results.parquet exists, statsmodels refused, a write failed or the receipt tool failed.
6.6 Only the named columns are read; two multipletests calls per run.
6.7 Rows in input order of id; fixed columns and types; no wall clock in results.parquet.
6.8 Extension N/A: one job, the ask's one table.

## 7. Interfaces
The card's command: testlab/.venv_analysis/bin/python -B testlab/tools/luck_fdr/src/luck_fdr.py --input RESULTS.parquet --id COL (--p COL | --t COL | both) --rate ALPHA --ledger LEDGER.parquet --check NAME --question ID --out OUT_DIR. In this version --p is needed (F4). TOOL.json N/A.

The card's command, word for word: testlab/.venv_analysis/bin/python -B testlab/tools/luck_fdr/src/luck_fdr.py --input RESULTS.parquet --id COL (--p COL | --t COL | both) --rate ALPHA --ledger LEDGER.parquet --check NAME --question ID --out OUT_DIR (ask: a table of results with their p-values or t-statistics, N read from the pass-line ledger never typed by hand, at the caller rate, runs in the analysis env testlab/.venv_analysis. N is read by running testlab/tools/passline_ledger count on --ledger as its own command through subprocess, never imported, and taking n_tries of the row for --check and --question, research row lab_tools; there is no argument for N)

## 8. Implementation
Python in testlab/.venv_analysis; statsmodels.stats.multitest.multipletests, numpy, pyarrow (B4). R13: with for every open, no bare except, no machine path, lab tools found by find_tool, -B, ruff and pyright clean (B7 level 1). Shared code N/A (shared base empty, B3).

## 9. Where everything is placed
Home testlab/tools/luck_fdr: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/luck_fdr.py, tests/. Outside: inputs and OUT_DIR from arguments; no caches.

## 10. Settings
N/A: all arguments (R7, R13).

## 11. Running it on the Mac
N/A: run directly in the lab, seconds.

## 12. Tests
The tester's tests (tests/test_luck_fdr.py, tests/test_extra_*.py, tests/conftest.py). The keeper's T3 run (testlab/tools/luck_fdr/.keeper/state.json, runs): known answers and planted inputs, random inputs, the separate recount, speed, chance, every line of src/ run, and the real-sample test; the planted faults that survive are named with reasons in the card (survivor_reasons). Fresh-agent trial X1: passed after ruling luck_fdr_3.

## 13. Release and install
N/A: test lab tool; B8 registers it in the lab's tools index.

## 14. Operations
Watch the exit code, stderr and the receipt. Runbook: the section 7 command, with a ledger made as in 5.1.

## 15. Safety
Inputs read only; never overwrites results.parquet; writes only in OUT_DIR.

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions (each in decisions.toml)
| id | decision | source |
|---|---|---|
| D1 | N from the ledger; N below rows refused | ask line 1 |
| D2 | kept_t3 = t strictly above 3 | ask line 1 |
| D3 | fdr_by and fdr_bh at --rate, outputs as statsmodels gives | ask line 1 |
No return after costs is worked out: the tool reads no returns, so it is no decision (ask lines 10-11, "where ... is needed").

## 18. Words used
result: one row of RESULTS.parquet. try: one counted try in the pass-line ledger. N: n_tries of the ledger row. kept: reject true from multipletests at --rate. BY: fdr_by. BH: fdr_bh.

## 19. Risks, open questions, what to revisit
| item | kind | who |
|---|---|---|
| the N minus rows tries enter multipletests as p = 1 (as R p.adjust n does, B3 outside row); taken by the J1 review and the tests | settled by the tests, no owner word | judge |
| raw p from --t alone (one- or two-sided, normal or Student t) is not chosen: --t without --p is refused | open, no owner source | owner, judge |
| receipt n_pass = kept by BY; pass_line text "kept by Benjamini-Yekutieli at rate R over the ledger's N tries" | answers.toml, no owner word beyond it | judge |
| the guard: the tool reads no coin-day (real_days no), so guard_v9g is not run | to confirm | owner |

## 20. Release checklist
N/A: not released; the keeper's steps stand in for it.
