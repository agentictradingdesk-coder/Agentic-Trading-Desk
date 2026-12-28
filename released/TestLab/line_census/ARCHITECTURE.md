# ARCHITECTURE: line_census V0.1 (BUILDER2, 7 Dec 2026; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | line_census (testlab/tools/line_census) |
| version | V0.1 (first edition, no CHANGELOG entry yet) |
| area | Test lab (testlab), not in volat_release |
| owner seat | BUILDER2 |
| reviewers | the step keeper's tester steps T1-T3 and the door's fresh-agent trial (testlab/keeper/flow_one.toml) |
| status | DRAFT |
| asked by | ASK.md line 1: "Build the line census for the test lab. A reader or a cache that loses lines loses them silently" |
| related | calls the lab's receipt tool (testlab/tools/receipt/src/receipt.py) as its own command; called by any check of a reader or cache whose output keeps source and row (SCOPE.md) |

## 2. Purpose and scope
### 2.1 The question it answers
For each source file a reader read: how many lines it holds, how many output rows name it, and which of its lines are missing or kept twice, plus which output rows come from no source line, in parquet, with one lab receipt (ASK.md lines 4-7).
### 2.2 What it does NOT do
| nearest expectation | who does it |
|---|---|
| fix, fill or drop lines; change sources or output | nobody: the census only reads (SCOPE.md) |
| know one reader's format | the caller, through SOURCES.parquet and --file-col / --row-col (ask line 7-8, R7) |
| compare the values of lines | the compare tool (testlab/tools/compare) |
| decide pass or fail for a gate | the gate, reading the receipt (R4) |
| define the receipt shape | the receipt tool, used as it is (R4) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| a lab check of a reader or cache | runs the one command | files.parquet, lines.parquet, the receipt, exit code |
| the tester | runs it on planted sources and outputs (lines dropped, doubled, from no source) | the two tables, the receipt, exit codes |
### 2.4 Done means
On every planted case of the tester's tests the counts of files.parquet and the rows of lines.parquet equal a separate recount (R9), and a census of ten million output lines takes under 60 s (ask line 8, R11).

## 3. Requirements
### 3.1 Functional (tests are the tester's, named at T2)
| id | the tool must | test |
|---|---|---|
| F1 | count each source's lines from the file itself: parquet metadata rows, csv data rows, text lines, or its row_col values | test_known_* |
| F2 | count lines_out: output rows naming each source file | test_known_* |
| F3 | list each missing source line (no output row) as kind missing | test_planted_* |
| F4 | list each source line named by 2+ output rows as kind doubled, with n_out | test_planted_* |
| F5 | list each output (file, row) not a source line, or with an empty file or row, as kind no_source, with n_out | test_planted_* |
| F6 | write files.parquet (file, lines_in, lines_out, missing, doubled) and lines.parquet (file, row, kind, n_out), sorted | test_known_* |
| F7 | refuse an unreadable source, a text source with a row_col, or a --file-col/--row-col not in the output, writing nothing | test_planted_* |
| F8 | write one receipt in the lab shape with the counts of answers.toml | test_known_* |
| F9 | equal a separate recount by different code | test_recount_* |
| F10 | never change any input | test_property_* |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | ten million output lines in under 60 s (ask line 8) | test_speed_* |
| N2 | memory peak | the two output columns and the source line numbers once, in arrow arrays | N/A: not measured in V0.1 |
| N3 | disk written per run | files.parquet, lines.parquet (size of the listed lines), draft and receipt | test_known_* |
| N4 | cores | 1 (pyarrow may use its own thread pool inside group_by and join) | |
| N5 | same output every time | both tables byte-identical on a re-run; the receipt differs only in its times | test_property_* |
| N6 | availability | N/A: not a service | |
| N7 | readable by any parquet reader | plain pyarrow types | test_known_* |
### 3.3 Constraints
Mac mini; the lab env testlab/.venv, pyarrow 25.0.0 (card look-up "libraries"). No runner job: a run takes seconds to under a minute.
### 3.4 Owner laws that apply
Lab rules of 7 Dec 2026 (testlab/keeper/RULES.md) set at B2 on the card: R2, R3, R4, R5, R6, R7, R9, R10, R11, R12, R13; lessons CL02-CL05.

## 4. Context
```
 source files --+
 SOURCES.parquet+--> [ line_census ] --> OUT_DIR/files.parquet, OUT_DIR/lines.parquet --> caller
 OUTPUT.parquet-+          |
                           +--draft parquet--> [ receipt tool ] --> OUT_DIR/receipt_*.parquet --> gate
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| SOURCES.parquet | in | name, path, row_col, first_row per source | answers.toml input | the caller |
| the source files | in | parquet, csv or text | answers.toml input | the reader's owner |
| the reader's output | in | any parquet table with the two named columns | answers.toml input | the reader's owner |
| receipt tool | out (called) | one-row draft parquet | DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py | BUILDER |
| the caller | out | files.parquet, lines.parquet | answers.toml output_row, key_columns | BUILDER2 |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| sources list | --sources | given by the caller | parquet: name (string), path (string), row_col (string, null or empty = none), first_row (int64) | small | readable, four columns, names distinct; else refused | the caller's |
| each source | path in SOURCES | given | .parquet / .csv / other = text | up to ten million lines in total | exists, readable, row_col in it when given; else refused | the caller's |
| the output | --output | given | parquet, any schema | up to ten million rows | --file-col and --row-col in its schema; else refused | the caller's |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| files.parquet | --out OUT_DIR | parquet | file (string), lines_in, lines_out, missing, doubled (int64) | the caller |
| lines.parquet | --out OUT_DIR | parquet | file (string), row (int64), kind (string: missing / doubled / no_source), n_out (int64) | the caller |
| receipt_draft.parquet | --out OUT_DIR | the receipt tool's DRAFT_SCHEMA | draft fields | the receipt tool |
| receipt_*.parquet | --out OUT_DIR (by the receipt tool) | RECEIPT_SCHEMA | receipt fields | the gate |
### 5.3 Time
No market clock: lines are counted, not timed. started_utc is the wall clock (UTC, seconds) at the start; run_s the seconds to the draft. Lookahead does not apply (no time axis); R12 holds because the tool reads only the files it is given (answers.toml real_days).
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| output row with an empty file or row | one lines.parquet row, kind no_source, file or row null | dropped |
| no listed line | lines.parquet with zero rows and its columns | no file |
| a source with zero lines | files.parquet row with lines_in 0 | dropped |
| unreadable input, missing column, text with row_col | REFUSED on stderr, exit 2, nothing written | a partial output |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | N/A: every path is an argument (R7, R13) | | | |
| L2 readers | read_sources, source_lines (per kind), read_output | arguments | the source lines table (file, row) and the output table (file, row) | read only; refuse before any output |
| L3 compute | census | the two tables | files table, lines table | one definition each of lines_in, lines_out, missing, doubled, no_source; no I/O |
| L4 writers | write_tables, write_receipt (draft, then the receipt tool as a subprocess) | the tables, counts | files in OUT_DIR | never overwrite |
| L5 entry | main (argparse) | argv | exit code | refuses before any output |
### 6.2 Components
```
src/line_census.py  main -> read_sources -> source_lines (parquet | csv | text) -> read_output
                         -> census (group_by (file,row) count -> joins) -> write_tables
                         -> write_receipt (receipt_draft.parquet; subprocess: sys.executable -B <receipt.py> DRAFT OUT_DIR)
```
src/ holds one file: src/line_census.py.
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| lines_in | source_lines | lines | the source file | files.lines_in |
| lines_out | census | output rows | output rows naming the file | files.lines_out |
| n_out | census | output rows | group_by (file,row) count of the output | lines.n_out |
| missing | census | lines | source lines with n_out 0 | files.missing, kind missing |
| doubled | census | lines | source lines with n_out >= 2 | files.doubled, kind doubled |
| no_source | census | distinct (file,row) | output keys not in the source lines | kind no_source |
| n_cases, n_pass, n_fail | main | lines | decisions.toml receipt counts | receipt fields |
### 6.4 Processes, threads and limits
One process; one child process for the receipt tool. pyarrow's own thread pool in group_by and join; no threads of its own.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| wrong arguments | usage on stderr (argparse) | 2 | stderr |
| an input unreadable, a column missing, text with row_col | REFUSED, names it, nothing written | 2 | stderr |
| an output already in OUT_DIR, or the receipt tool refuses | REFUSED, says which | 3 | stderr |
| done (PASS or FAIL in the receipt) | the output paths on stdout | 0 | stdout |
### 6.6 Speed and memory design
Parquet sources count rows from metadata (pq.ParquetFile(path).metadata.num_rows), reading no data unless a row_col is given (then ParquetFile(path).read(columns=[row_col])). csv: pyarrow.csv reading only row_col when given. Text: bytes read in blocks, newlines counted. Source line numbers are built as arrow int64 ranges (first_row + 0..n-1). The output is read for the two columns only; one Table.group_by([file,row]).aggregate count gives n_out; a left join of source lines to it gives missing (null n_out) and doubled; a left anti join of the counts to the source lines gives no_source. No Python loop over lines (decisions.toml, ask line 8).
### 6.7 Same output every time
Fixed column order, both tables sorted (decisions.toml), written by pyarrow with default settings: byte-identical on a re-run. The receipt's times are its named by-design difference.
### 6.8 Extension
N/A: one job by scope (ask: keep it small); a new source kind would be one more branch of source_lines.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (none) | the census and its receipt | --sources SOURCES.parquet --output OUTPUT.parquet --file-col COL --row-col COL --out OUT_DIR | files.parquet, lines.parquet, receipt_draft.parquet, one receipt | 0 / 2 / 3 |

The card's one command, word for word:

testlab/.venv/bin/python -B testlab/tools/line_census/src/line_census.py --sources SOURCES.parquet --output OUTPUT.parquet --file-col COL --row-col COL --out OUT_DIR (ask: the source files, how each counts its lines, the reader output table and the output column that names each line source file and row; all are arguments, so any reader whose output keeps the source and row, generic)

Functions of src/line_census.py named by the T3 mutation run (card: survivors): parse_args, load_table, read_sources, count_text, source_lines, read_output, kind_rows, per_file, census, fingerprint, find_lab_tool, draft_table, write_receipt, main.
### 7.2 Files and APIs other tools read
files.parquet and lines.parquet (answers.toml output_row, key_columns); the receipt (RECEIPT_SCHEMA of the receipt tool).
### 7.3 TOOL.json
N/A: the lab card (testlab/k page) holds the command.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3.11 | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv | Apache-2.0 |
Imports (B4, card): pyarrow, pyarrow.parquet, pyarrow.csv, pyarrow.compute, argparse, subprocess, sys.
### 8.2 Code rules
R13: every open() in a with-statement, no bare except, one job per function, no machine path in code (the receipt tool is searched in the folders above the code and the working folder, never ../.. from __file__). Run with -B. ruff and pyright clean (B7 level 1); pyarrow.compute called through pc.call_function where pyright does not know a generated function.
### 8.3 Shared code and copies
N/A: the shared base holds nothing (look-up shared_base); the receipt tool is called, not copied.

## 9. Where everything is placed
### 9.1 The home (testlab/tools/line_census)
```
line_census/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/line_census.py     the one command (the only file of src/)
  tests/                 the tester's locked tests
```
### 9.2 Outside the home
| what | where |
|---|---|
| files, lines, draft, receipt | OUT_DIR given by --out |
| caches | N/A: none |

## 10. Settings
N/A: no settings file; every path is an argument (R7, R13).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: under a minute; run directly.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2-L5 | tests/test_*.py (the tester's, T2) | small parquet, csv and text sources with lines dropped, doubled and from no source; empty values; missing columns | F1-F10, N1, N5 | testlab/k test |
### 12.2 Proof of meaning
A separate recount (collections.Counter over the output's (file,row) pairs against the source lines) must equal both tables (R9; look-up "proof": small fixtures with known planted gaps).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | B7 level 1 check |
| schemas | both tables have their columns and types | test_known_* |
| mutants | the tests catch planted faults | T3 planted faults |
| inputs unchanged | every input's bytes are the same after a run | test_property_* |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
test_speed_* (ten million lines, the tester's limit), read from testlab/k check.

## 13. Release and install
N/A for V0.1: kept in testlab/tools/line_census; B8 writes its row in the lab's tools index.

## 14. Operations
### 14.1 Watching it
The caller sees the exit code and the tables; the gate sees the receipt.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a column or source missing | exit 2 | nothing written | fix the arguments or SOURCES.parquet |
| OUT_DIR already holds the tables | exit 3 | nothing replaced | give a new OUT_DIR |
| receipt refused | exit 3, the receipt tool's faults on stderr | tables kept, no receipt | read the faults |
### 14.3 Runbook
`testlab/.venv/bin/python -B testlab/tools/line_census/src/line_census.py --sources SOURCES.parquet --output OUTPUT.parquet --file-col COL --row-col COL --out OUT_DIR`

Tests, full line coverage and planted faults (caught or named in card: survivor_reasons): proven at T3, receipt receipts/receipts.parquet. test_real_* on the real sample (lab owner ruling 2: 2 passed): proven at T3, receipt receipts/receipts.parquet.

## 15. Safety
Reads its inputs only; never overwrites; writes only into OUT_DIR; reads no real day (answers.toml real_days).

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the ask |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5) |
| decisions.toml | every design decision with its source |

## 17. Decisions (each also in decisions.toml with its source)
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | sources given as SOURCES.parquet (name, path, row_col, first_row) | many flags / one table | ask line 2-3: how each one counts its own lines | the caller sets naming and numbering | ASK.md line 2 |
| D2 | numbering by row count starts at first_row, given per source | fixed 0 / fixed 1 / caller | ask line 3; census chooses no numbering | any reader's numbering | ASK.md line 3 |
| D3 | source kind by name ending; text with row_col refused | sniffing / ending | ask line 2 lists three kinds | simple, no guessing | ASK.md line 2 |
| D4 | match output to source on --file-col = name, --row-col = line number | path / basename / name | ask line 4 | generic | ASK.md line 4 |
| D5 | missing = n_out 0, doubled = n_out >= 2 (counted once per line) | count extra copies | ask line 5-6 | one row per line | ASK.md line 6 |
| D6 | no_source: file not a source, row not a line, or empty; listed once per distinct (file,row) | per output row | ask line 5-6 | lines.parquet holds it | ASK.md line 5 |
| D7 | lines_out = output rows naming the file, doubles counted | distinct lines | ask line 5 | in - missing + extra copies + bad rows | ASK.md line 5 |
| D8 | sort by file, then row | none | same output every time | stable | ASK.md line 6 |
| D9 | group_by + joins in pyarrow, no Python loop | Counter / loops | ask line 8 (ten million in a minute) | speed | ASK.md line 8 |
| D10 | receipt n_cases = source lines + no_source rows, n_fail = missing + doubled + no_source, PASS when 0 | other counts | ask line 7, answers.toml | the receipt shows any loss | ASK.md line 7 |
| D11 | pass_line 'missing, doubled and no_source are 0', pass_line_utc = started_utc | empty | the receipt tool refuses empty text | | ASK.md line 7 |

## 18. Words used
| word | means |
|---|---|
| source line | one record of a source file: a parquet or csv row, a text line, numbered by first_row or its row_col |
| output row | one row of the reader's output table |
| n_out | the number of output rows that name one (file, row) |
| missing | a source line with n_out 0 |
| doubled | a source line with n_out 2 or more |
| no_source | an output (file, row) that is not a source line |
| receipt | one parquet row in the lab shape, written by the receipt tool |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| the B4 imports have no hashlib (tool_fp, input_fp) and no time/datetime (started_utc, run_s), which the receipt needs | question | B7: if level 1 refuses an import outside B4, blocked to the owner | BUILDER2, owner |
| ten million lines in a minute with group_by and joins in memory | risk | test_speed_* at B7 | BUILDER2 |
| a source with repeated row numbers in its row_col | question | T2 tests; counted as lines as given | tester |
| csv header assumed (pyarrow.csv default) | revisit | if a caller has csv without header | BUILDER2 |

## 20. Release checklist
N/A for V0.1: not released; the step keeper's steps stand in for it in the test lab.
