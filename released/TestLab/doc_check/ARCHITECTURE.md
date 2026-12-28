# ARCHITECTURE: doc_check V0.1 (BUILDER, 7 Dec 2026; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | doc_check (testlab/tools/doc_check) |
| version | V0.1 (first edition, no CHANGELOG entry yet) |
| area | Test lab (testlab), not yet in volat_release |
| owner seat | BUILDER |
| reviewers | the step keeper's tester steps (testlab/k); names given there |
| status | built (B7 ticked); B8 register |
| asked by | the card in testlab/tools/doc_check/.keeper/state.json (card.ask): "A tool is not finished while its documents are missing or wrong, and today no program checks them ... Keep it small." |
| related | calls the lab's receipt tool (testlab/tools/receipt, all steps ticked) as its own command; read later by the gate and the step keeper; imports in src/doc_check.py: markdown_it, pyarrow, pyarrow.parquet, hashlib, pathlib, subprocess, shlex, argparse, time (step B4), and os, re, sys from the standard library |

## 2. Purpose and scope
### 2.1 The question it answers
Are one tool folder's documents present, filled and true today: every template section of ARCHITECTURE.md there with text under it, SCOPE.md there, every written fingerprint equal to its file, every named path existing, every fenced command starting with --help, and the tool's row in the lab's tools index. Today nothing checks this by program.
### 2.2 What it does NOT do
| nearest expectation | who does it |
|---|---|
| fix or write a document, fingerprint, path or index row | the tool's builder |
| judge whether the text is good or right in meaning | the tester and reviewers |
| run the tool's real job or its tests | the tester (testlab/k test) |
| decide whether a tool may be used | the gate, from the receipt |
| write the receipt's shape | the receipt tool (testlab/tools/receipt) |
| check several folders in one run | the caller runs it once per folder |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| the step keeper or the tester | the one command on one tool folder before a tool is called finished | findings.parquet and the receipt |
| Builder | the one command on its own tool's folder before B8 register | findings.parquet |
| the gate (later) | reads the receipt only | the receipt parquet |
### 2.4 Done means
For every planted fault in section 12 (a missing section, an empty section, a wrong fingerprint, a missing path, a failing command, a missing index row, a missing SCOPE.md) exactly one finding row of the right kind; a clean folder gives zero rows and a PASS receipt; one tool folder in under 1 s plus the time of its --help commands.

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
| id | the tool must | test |
|---|---|---|
| F1 | read the level-2 headings of the template file given, never a copy in its code | the tester's tests for the template sections (names given at T1-T2) |
| F2 | find each template section in ARCHITECTURE.md by heading; missing gives kind missing, a heading with no text under it gives kind empty | as named by the tester |
| F3 | report a missing SCOPE.md or ARCHITECTURE.md as kind missing, place the file | as named by the tester |
| F4 | for every fingerprint written beside a file name (a sha256 of 64 hex or a short hash of 16 hex), compare it with the file's real hash today; differing gives kind wrong fingerprint | as named by the tester |
| F5 | for every file path named in the documents, check it exists (relative to the tool folder, then the lab root); missing gives kind missing path | as named by the tester |
| F6 | for every command in a fenced block, run it with --help, time-limited, never with a shell; a non-zero exit or a time-out gives kind command fails | as named by the tester |
| F7 | read testlab/TOOLS_INDEX.parquet (the --index file) and report kind missing when no row has tool equal to the folder name | as named by the tester |
| F8 | write OUT_DIR/findings.parquet with the seven text columns, zero rows with the same columns when no fault | as named by the tester |
| F9 | write one receipt through the receipt tool with result PASS when zero findings, else FAIL, and n_cases, n_pass, n_fail | as named by the tester |
| F10 | never change a file of the tool folder, the template or the index | as named by the tester |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | under 1 s for one tool, without its --help runs | run_s in the receipt |
| N2 | memory peak | N/A: a few small text files | |
| N3 | disk written per run | two small parquet files, under 100 KB | the tester's output tests |
| N4 | cores | 1 | |
| N5 | same output every time | the same findings rows in the same order on a re-run; the receipt times are the by-design difference | a re-run test |
| N6 | availability | N/A: not a service | |
| N7 | --help time limit | 10 s per command | the command fails test |
### 3.3 Constraints
Mac mini; the lab's Python in testlab/.venv (card.command); markdown-it-py 4.3.0 and pyarrow installed (state.json rows.libraries). No runner job: one folder takes about a second. No data from 1 Jun 2026 on; it reads no data tables at all.
### 3.4 Owner laws that apply (quote each with its date)
Lab rules of 7 Dec 2026 named in the card (card.rules): R1 check what exists first, R2 one shared base, R3 parquet in and out, R4 every check writes the same receipt, R5 every step timed, R7 one command and generic, R9 proven before used, R11, R13 code rules, R14 SCOPE and ARCHITECTURE as two files (testlab/keeper/RULES.md).

## 4. Context
```
 tool folder + template + TOOLS_INDEX.parquet  -->  [ doc_check ]  -->  findings.parquet + receipt  -->  keeper, tester, gate
```
| neighbour | direction | what passes | contract (file, schema, sha16) | owner seat |
|---|---|---|---|---|
| the tool folder | in | SCOPE.md, ARCHITECTURE.md, README.md or tool card | read as text, never changed | the tool's builder |
| the architecture template | in | its level-2 headings | volat_release/Templates/ARCHITECTURE_TEMPLATE_V1.md | the owner |
| testlab/TOOLS_INDEX.parquet | in | the row whose tool equals the folder name | a tool column | the keeper (B8 register) |
| the receipt tool | out | a one-row draft | testlab/tools/receipt, 13 columns | BUILDER |
| the gate, keeper, tester | out | findings.parquet and the receipt | section 5.2 | the owner |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path (relative to its root) | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| tool folder | --tool-dir | any tool folder | markdown text | KB | must be a folder, else refusal 2 | N/A: the caller's folder |
| template | --template | Templates/ARCHITECTURE_TEMPLATE_V1.md | markdown | 15 KB | must exist and hold level-2 headings, else refusal 2 | N/A: the owner's file |
| index | --index | testlab/TOOLS_INDEX.parquet | parquet, a tool column | KB | must read and hold a tool column, else refusal 2 | testlab/k register |
### 5.2 Outputs
| output | where (OUT, never inside the home or volat_release) | format | fields (DATA_DICTIONARY.tsv) | who reads it |
|---|---|---|---|---|
| findings.parquet | --out OUT_DIR | parquet | tool, document, place, kind, expected, found (all text; key columns tool, document, place, kind, expected) | keeper, tester, Builder |
| the receipt | written by the receipt tool beside it in OUT_DIR | parquet, the receipt shape | tool, tool_fp, check, input_fp, pass_line, pass_line_utc, started_utc, result, n_cases, n_pass, n_fail, run_s, written_utc | the gate |
### 5.3 Time
No time column is compared. started_utc and written_utc are UTC to the second. No market data is read, so lookahead does not arise.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| no fault | zero rows with the same columns, result PASS | a missing file |
| a fault with nothing found | found is the text "absent" | a null |
| a bad argument | refusal, exit 2, nothing written | a partial output |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
| layer | holds | input | output | contract (each a test, section 12.3) |
|---|---|---|---|---|
| L1 arguments | argparse of the one command | the user's arguments | four paths | refuses a missing input before any output |
| L2 readers | read the template headings, the documents, the index row | paths | headings, sections, fenced blocks, text lines, index rows | read only |
| L3 checks | one function per kind: sections, fingerprints, paths, commands, index | readers' values | finding rows and a count of checks made | one definition per kind |
| L4 writers | findings.parquet, the receipt draft and the call of the receipt tool | L3 rows and counts | two parquet files | never overwrite |
| L5 entry | main | arguments | exit code | 0 done, 2 refused, 3 failed |
### 6.2 Components
```
src/doc_check.py: main -> parse_args -> read_inputs (read_text, level2_headings, read_index_tools)
              -> check_folder -> check_index, check_paths, check_fingerprints, check_commands, check_sections
                 (helpers: fences, prose_lines, named_paths, resolve, file_sha256, fence_commands, run_help, finding)
              -> write_parquet (findings_table, draft_table, sha16) -> run_receipt (the receipt tool as its own command)
              -> refuse on exit 2 or 3
```
### 6.3 The quantity register (one definition each)
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| n_cases | doc_check.check_folder | checks | every section, fingerprint, path, command, document and the index row looked at | receipt n_cases |
| n_fail | doc_check.main (number of findings rows) | checks | one per finding | receipt n_fail |
| fingerprint | doc_check.file_sha256 | hex text | the file's bytes | sha256, or its first 16 hex for a short hash |
### 6.4 Processes, threads and limits
One process. Each fenced command runs as a child process through subprocess.run with an argument list (shlex.split, no shell), --help added, cwd the lab root, a 10 s time limit; a time-out is a command fails finding and the child is killed by subprocess.run.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| a missing input | refuses before any output, names it | 2 | stderr |
| a failed step or check | stops, keeps what was written, says which step | 3 | stderr |
| done | findings and receipt written, whether PASS or FAIL | 0 | the receipt |
### 6.6 Speed and memory design
Everything in memory: a few KB of text. No cache. Commands run one after the other.
### 6.7 Same output every time
Findings sorted by document, place, kind, expected; no wall clock in findings; fingerprints from file bytes only.
### 6.8 Extension
A new kind of check is one new function in L3 returning finding rows and its count, added to the list main walks.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments (each with its rule) | writes | exit codes |
|---|---|---|---|---|
| (none, one command) | checks one tool folder | --tool-dir a folder, --template a file, --index a parquet file, --out a folder | findings.parquet, one receipt | 0 / 2 / 3 |

The command (answers.toml, word for word):
testlab/.venv/bin/python -B testlab/tools/doc_check/src/doc_check.py --tool-dir TOOL_DIR --template ARCHITECTURE_TEMPLATE.md --index TOOLS_INDEX.parquet --out OUT_DIR
### 7.2 Files and APIs other tools read
findings.parquet (section 5.2) and the receipt (the receipt tool's 13 columns). A breaking change goes through the keeper's steps as a new edition.
### 7.3 TOOL.json
N/A: the test lab keeps the command in the card (card.command in .keeper/state.json) and the index row; no TOOL.json in the lab.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3.11 | testlab/.venv | PSF |
| markdown-it-py | 4.3.0 | the lab env (state.json rows.libraries) | MIT |
| pyarrow | 25.0.0 | the lab env | Apache-2.0 |
### 8.2 Code rules
Run with -B; pyright clean (testlab/k check); no machine path in code: every path comes from the arguments, and the receipt tool is found from the lab root (the folder holding the --index file), never from this file's own place, so the code still runs when src/ is copied elsewhere (the compare B7 Level 5 failure, 7 Dec 2026); docstrings say inputs, outputs, refusals; no literal document file names beyond what the card names.
### 8.3 Shared code and copies (H1-H3, H17, 0d)
N/A: the shared base holds no function yet (state.json rows.shared_base); no copies of other tools' code. The receipt tool is run as a command, not copied.

## 9. Where everything is placed
### 9.1 The home (dev tree: testlab/tools/doc_check)
```
doc_check/
  SCOPE.md ARCHITECTURE.md       (rule R14)
  answers.toml decisions.toml    the contract (B5) and decisions
  src/doc_check.py               the one command, all layers (the only file of src/)
  tests/                         the tester's tests (written at T1-T2, never edited by Builder)
  .keeper/                       the step keeper's state
```
### 9.2 Outside the home
| what | where |
|---|---|
| run folders | --out OUT_DIR given by the caller |
| caches | N/A: none |
| live outputs (services) | N/A: not a service |
| runner jobs | N/A: under a second, run directly |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --tool-dir | the tool folder to check | testlab/tools/receipt | yes |
| --template | the architecture template | ${HOME_DIR}/volat_release/Templates/ARCHITECTURE_TEMPLATE_V1.md | yes |
| --index | the lab's tools index | testlab/TOOLS_INDEX.parquet | yes |
| --out | the output folder | a run folder | yes |
Unknown arguments are refused by argparse (exit 2). No settings file.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: one tool folder takes about a second; it runs directly from the keeper or the tester, not as a runner job.
### 11.2 Live services (if any)
N/A: not a service.

## 12. Tests (written first; small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| all | testlab/tools/doc_check/tests/ (the tester's, T1-T2) | planted tool folders with one fault each | as written by the tester | testlab/k test |
### 12.2 Proof of meaning
A clean planted folder gives zero findings; each planted fault gives exactly one finding of its kind; a fingerprint is recomputed by a separate hashlib call in the tests.
### 12.3 Guards (each contract of section 6 as a test)
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | testlab/k check level 1 |
| type check | zero errors | pyright in testlab/k check |
| same output | a re-run gives equal findings | a re-run test |
| nothing changed | the tool folder is unchanged after a run | fingerprints before and after |
| mutants | the tests catch planted faults | the tester's Level 5 (mutmut) |
### 12.4 Change and refactor gate
N/A: first edition; no older outputs to compare.
### 12.5 Performance
run_s in the receipt on a real lab tool folder (receipt), under 1 s without its --help runs.

## 13. Release and install (H20-H22, the seven steps of H21)
| step | command | where | proof |
|---|---|---|---|
| 1 change | B7 build until the tester's tests pass | testlab/tools/doc_check | testlab/k test |
| 2 edition | N/A: the lab has no editions yet | | |
| 3 install | N/A: not installed in volat_release | | |
| 4 test from the install | N/A | | |
| 5 current | N/A | | |
| 6 records | B8 register: the row in testlab/TOOLS_INDEX.parquet | testlab | testlab/k check |
| 7 commit | the owner commits | git | commit id |
Reviews: the tester's steps in the keeper's flow. Rollback: N/A while unreleased.

## 14. Operations
### 14.1 Watching it
The receipt (result, counts, run_s); the keeper reads its check result.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| input missing | refusal 2, stderr names it | nothing written | give the right path |
| a --help command hangs | 10 s time limit | a command fails finding | fix the command in the document |
| disk full | write fails, exit 3 | the step that failed is named | free space, re-run |
### 14.3 Runbook
Normal run and re-run: the command in card.command with a new OUT_DIR. Reading: open findings.parquet with pyarrow.

## 15. Safety
Reads only; never writes inside the tool folder, the template or the index; runs commands only with --help, without a shell and time-limited; no secrets.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| README.md, REQUIREMENTS.md, CHANGELOG.md, TOOL_CHECKLIST.md | N/A in the lab: the keeper's state holds the card, rules, lessons and steps |

## 17. Decisions (one row per decision; the reasoning kept)
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | parse markdown with markdown-it-py | regex / markdown-it-py | headings and fenced blocks without hand parsing (rows.libraries: adapt) | one more import | card imports, 7 Dec 2026 |
| D2 | find the receipt tool from the lab root, the folder of --index | from this file's place / from the lab root | the compare B7 Level 5 failure showed a path from __file__ breaks in a copy | the index must sit at the lab root | none yet |
| D3 | commands run without a shell, --help added, 10 s limit | shell / argument list | no injection, no hang | a command needing a shell pipe is a finding | none yet |

## 18. Words used (one definition each)
| word | means |
|---|---|
| finding | one fault in one document, one row of findings.parquet |
| check | one thing looked at: a section, a fingerprint, a path, a command or the index row |
| fingerprint | a sha256 (64 hex) or its first 16 hex (sha16) written beside a file name |
| section | a level-2 heading of the template and the text under it until the next level-2 heading |
| lab root | the folder holding TOOLS_INDEX.parquet (testlab) |

## 19. Risks, open questions, what to revisit
| item | kind (risk / question / revisit) | when it is decided | who |
|---|---|---|---|
| which text counts as a file path (a word with a slash or a known suffix) | question | at T1-T2, by the tester's tests | tester |
| a fenced block that is a diagram, not a command | risk: false command fails | at T1-T2 | tester |
| level 1 refuses literal document file names in src (rule R3, lesson_drill B7) | risk | at B7 | owner |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed (job numbers)
- [ ] Guards of 12.3 all pass; mutants all caught
- [ ] Proof of meaning: the independent answer and the rebuild of a known real result EQUAL
- [ ] Performance measured on the full workload within section 3.2 (job number)
- [ ] Tests from the install with the dev tree and GitHub forbidden: check, units, one real run, ISOLATION OK
- [ ] Docs of section 16 up to date in this edition; the agent card set passed a blind agent
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md and BASELINE.tsv written; the same RELEASE sha16 in home, install and GitHub
