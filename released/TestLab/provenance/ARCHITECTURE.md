# ARCHITECTURE: provenance V0.1 (BUILDER, 7 Dec 2026; registered at B8, 8 Dec 2026)

Command (answers.toml command, word for word):
testlab/.venv/bin/python -B testlab/tools/provenance/src/provenance.py trace --ledger LEDGER_DIR --file PATH --direction down|up --out OUT_DIR, and for a caller that is not Python: testlab/.venv/bin/python -B testlab/tools/provenance/src/provenance.py stamp --ledger LEDGER_DIR --output PATH --program PATH --version TEXT --run-id TEXT --input PATH (repeated, one per input read). Part 1 is the function stamp(ledger, output, program, version, run_id, inputs) in the same file, which a Python tool calls when it writes an output, and the stamp command calls that function (ask: Part 1, the stamp: a small function any tool calls when it writes an output; Part 2, the trace: given one file, list every output built on it, down, and given one output, list everything it was built from, up). The receipt is written by the receipt tool testlab/tools/receipt run as its own command through subprocess, never imported (ask, research row lab_tools)
Files of src/: src/provenance.py (the one file; every function is listed in 6.1).
Proven: F1-F10 and the B5 claims proven at T3 (levels 2-5 passed, 100% of src/ lines run, survivors named in answers.toml), receipt receipts/receipts.parquet. Real sample (test_real_ tests on testlab/tools/compare/receipts/receipts.parquet) proven at T3, receipt receipts/receipts.parquet. Fresh-agent trial proven at X1, receipt receipts/receipts.parquet.

## 1. Identity
| field | value |
|---|---|
| tool | provenance (testlab/tools/provenance), V0.1, test lab, owner seat BUILDER, status registered (B8); B7 ticked round 2, T3 ticked 2026-12-08T00:53:46Z |
| reviewers | tester T1-T3, judge J1 (testlab/keeper/flow.toml) |
| asked by | ASK.md |
| related | called by any tool that writes an output; runs testlab/tools/receipt as its own command |

## 2. Purpose and scope
2.1 Question: when a file turns out bad, every output built on it to any depth, and for one output everything it was built from, each edge stale or not (ASK.md lines 1, 4-6).
2.2 Not done: fix, rebuild or delete files; change a ledger file; define the receipt shape; write a text report; tie to one tool or file kind (SCOPE.md).
2.3 Users: a Python tool calls stamp(); a non-Python tool runs the stamp command; whoever finds a bad file runs trace --direction down or up and reads edges.parquet and the receipt.
2.4 Done: on a planted ledger, down lists every edge to every output built on the file at the right depth, so every transitive dependent of a changed upstream file is listed (the look-up proof: change one upstream file, check every dependent is flagged); up lists every edge it was built from (inputs and program). Stale is marked per edge, on the edge's own recorded input_fp, not spread down the chain. This departs from the proof's wording on purpose: the ask says stale "when an input's fingerprint today differs from the one recorded" (line 6), a deeper output's recorded inputs did not change, and answers.toml output_row (agreed at B5) fixes stale on the fingerprint recorded for that edge. Whether stale should spread down is open for the judge (section 19).

## 3. Requirements
| id | the tool must (tests: tester, T2) |
|---|---|
| F1 | stamp: write one new parquet file in LEDGER_DIR, one row per input read (one row with empty input when none) |
| F2 | stamp: absolute paths, 16-hex sha256 fingerprints, version, run id, UTC time in whole seconds |
| F3 | stamp: never change or remove an existing ledger file |
| F4 | trace down: every edge on a path from the file to an output built on it, any depth, from the latest stamp of each output |
| F5 | trace up: every edge on a path from anything the output was built from (each input and the program) to it |
| F6 | depth 1 for an edge touching the given file, n for n steps away |
| F7 | an input edge is stale when the from file's fingerprint today differs from the input_fp in the latest stamp, or it is gone; a program edge has stale false |
| F8 | edges.parquet: from, to, depth, stale; zero rows and four columns when no edge |
| F9 | one receipt through the receipt tool run as its own command |
| F10 | unreadable ledger: no edges.parquet, no receipt, exit non zero |
Non-functional: speed under 1 s besides the receipt tool on a planted ledger; 1 core; same rows in the same order on a re-run; plain types string, int64, bool; memory and availability N/A (small lab, not a service).
Constraints: testlab/.venv with pyarrow; no graph library, so a plain breadth-first walk; hashlib sha256 (look-up libraries).
Owner laws: RULES.md R1-R7, R9, R11-R14 and lessons CL01-CL05, TL01 (set at B2).

## 4. Context
any tool -stamp-> LEDGER_DIR (one file per stamp); caller -trace-> reads LEDGER_DIR and the files it names -> OUT_DIR/edges.parquet, draft -> receipt tool -> OUT_DIR receipt. Contracts: answers.toml; receipt DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py.

## 5. Data
5.1 Inputs: --ledger folder of parquet (trace: must read, else refused); --output, --program, --input any file kind, read only for the fingerprint, must exist; --version, --run-id not empty; --file a path that may be gone; --direction down or up.
5.2 Outputs: ledger file columns output_path, output_fp, program_path, program_fp, version, run_id, time_utc, input_path, input_fp; edges.parquet from, to, depth, stale; receipt draft and receipt in OUT_DIR (answers.toml).
5.3 Time: UTC whole seconds everywhere (the receipt tool refuses sub-second times); no market data, no real day.
5.4 Empty and refused: no input read gives one row with empty input; no edge gives zero rows; a from file gone today is stale true; bad arguments or unreadable ledger: REFUSED on stderr, nothing written, exit non zero.

## 6. Design
6.1 Layers: L1 settings N/A (all arguments, R7, R13; module constants LEDGER_SCHEMA, EDGE_SCHEMA, DRAFT_SCHEMA, PASS_LINE, CHECK, RECEIPT_LIMIT_S); L2 readers fingerprint, read_ledger; L3 compute edges_from_ledger, walk, mark_stale, given_fp (no writes); L4 writers write_new (exclusive create, never overwrite), stamp, draft_table, find_receipt_tool, run_receipt, refuse; L5 parse_args, run_stamp, run_trace, main.
6.2 Flow: stamp -> run_stamp -> stamp() -> write_new LEDGER_DIR/stamp_TIME_OUTPUTFP_N.parquet (N counts up until the name is free). trace -> run_trace -> read_ledger -> given_fp (today, or the latest recorded when gone) -> edges_from_ledger (the latest stamp of each output: each input to the output, and the program to the output; the same from and to once) -> walk down or up -> mark_stale -> write_new OUT_DIR/edges.parquet -> draft_table -> write_new OUT_DIR/draft.parquet -> run_receipt (find_receipt_tool, subprocess) -> receipt in OUT_DIR; draft.parquet is removed after (finally, when it is a file).
6.3 Quantity register:
| quantity | defined in | source |
|---|---|---|
| fingerprint | fingerprint | decisions.toml fingerprint |
| edge | edges_from_ledger | decisions.toml edge, which stamp |
| depth | walk | decisions.toml depth |
| stale | mark_stale | decisions.toml stale |
| receipt counts, result | draft_table | answers.toml receipt_fields; pass_line "no edge found is stale" (PASS_LINE), pass_line_utc = the trace's start second |
6.4 One process; one child for the receipt tool through subprocess (60 s limit); no threads.
6.5 Exit codes: 2 bad arguments, empty version or run id, a file to stamp missing, or a traced file gone and never stamped; 3 ledger unreadable, edges.parquet or draft.parquet already in OUT_DIR, a write fails, or the receipt tool fails or times out; 0 written, paths on stdout, also when the receipt says FAIL (stale edges are in the receipt, not the exit code).
6.6 Ledger read once with the needed columns; walk over a deque and a path-to-edges map; each file fingerprinted at most once per trace.
6.7 Edges sorted by depth, from, to; fixed columns and types.
6.8 Extension N/A: "Keep it small" (ASK.md line 8).

## 7. Interfaces
provenance.py trace --ledger LEDGER_DIR --file PATH --direction down|up --out OUT_DIR; provenance.py stamp --ledger LEDGER_DIR --output PATH --program PATH --version TEXT --run-id TEXT --input PATH (repeated); function stamp() in the same file (answers.toml command). TOOL.json N/A: the lab card holds the command.

## 8. Implementation
Python 3.11, pyarrow; imports (B4) argparse, collections, datetime, hashlib, pathlib, pyarrow, pyarrow.parquet, subprocess, sys. R13: with for every open, no bare except, no machine path, receipt tool found by searching folders above the code and the working folder, -B, ruff and pyright clean. Shared code N/A (shared base empty).

## 9. Where everything is placed
Home testlab/tools/provenance: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/provenance.py (the only file of src/), tests/ (the tester's: conftest.py, test_provenance.py, test_extra_inprocess.py, test_extra_faults.py to test_extra_faults4.py), receipts/receipts.parquet (the keeper's). Outside: LEDGER_DIR and OUT_DIR from arguments; no caches.

## 10. Settings
N/A: all arguments (R7, R13).

## 11. Running it on the Mac
N/A: run directly in the lab.

## 12. Tests
Tester's tests/test_*.py at T2 on a planted ledger; proof of meaning: a small known graph, one changed upstream file, every transitive dependent listed at the right depth, and the edges recorded on the changed file stale (stale per edge, D4 and 2.4; spreading is a section 19 question); guards: paths at B7 level 1, append-only at T2, mutants at T3; change gate N/A (first edition). All proven at T3, receipt receipts/receipts.parquet.

## 13. Release and install
N/A: test lab tool; B8 registers it.

## 14. Operations
Watch the exit code and receipt. Runbook: testlab/.venv/bin/python -B testlab/tools/provenance/src/provenance.py trace --ledger LEDGER_DIR --file PATH --direction down --out OUT_DIR

## 15. Safety
Reads files only for the fingerprint; never changes or removes a ledger file; never overwrites; writes only in LEDGER_DIR and OUT_DIR.

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions (each in decisions.toml with its ask line)
| id | decision | source |
|---|---|---|
| D1 | edge = the program or one input of a stamp, from it to the output; the program is an edge | ask: every output built on it; everything it was built from (line 1, 5) |
| D2 | depth by breadth-first walk, each file once | ask line 5 |
| D3 | only the latest stamp of an output gives edges (answers.toml key_columns) | ask: the one recorded (line 6) |
| D4 | an input edge stale on the input_fp of the latest stamp, or file gone; a program edge stale false; stale per edge, not spread down (2.4) | ask: an input's fingerprint (line 6) |
| D5 | fingerprint = first 16 lowercase hex of sha256 | ask line 3 |
| D6 | one new ledger file per stamp | ask line 2 |
Receipt counts and result follow answers.toml receipt_fields (agreed at B5); the pass line text is not a decision here (section 19).

## 18. Words used
stamp: one call recording one output and what it was built from. ledger: the folder of stamp files. edge: the program or one input of a stamped output, from it to the output. depth: steps from the given file. stale: for an input edge, the from file's fingerprint today differs from the one recorded in the latest stamp, or it is gone. down / up: toward outputs built on the file / toward what it was built from.

## 19. Risks, open questions, what to revisit
What the code does on each item is below; the tester's locked tests pass on it at T3. None of these has an owner source; each stays open for the owner.
| item | what the code does (B7) | who |
|---|---|---|
| exit code of a trace whose receipt is FAIL (the ask names none) | exit 0; the FAIL is in the receipt (6.5) | owner |
| a given file in no ledger row | zero edges, PASS receipt; a given file gone and never stamped is refused, exit 2 | owner |
| the receipt pass_line text: the ask sets none, and the receipt tool refuses it empty | "no edge found is stale", pass_line_utc the trace's start second | owner |
| whether a changed program marks its edge stale (the ask names only an input) | false (D4) | owner |
| whether stale spreads down the chain to every transitive dependent | no: per edge, on the edge's own recorded input_fp (D4, 2.4) | owner |
| answers.toml words an edge as an input read; D1 also lists the program edge | the program edge is listed (D1) | owner |
| ledger file name without uuid or os (not B4 imports) | stamp_TIME_OUTPUTFP_N.parquet, N counts up until free (exclusive create) | done at B7 |

## 20. Release checklist
N/A: not released; the keeper's steps stand in for it.
