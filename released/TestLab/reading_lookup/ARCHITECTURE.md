# ARCHITECTURE: reading_lookup V0.1 (BUILDER5, 10 Dec 2026; status: built, equal to the code at B8)

The command is in 7.1; src/ holds one file, src/reading_lookup.py; its functions are in 6.1; the proofs are in section 12.

## 1. Identity
| field | value |
|---|---|
| tool | reading_lookup (testlab/tools/reading_lookup), V0.1, test lab, owner seat BUILDER5 |
| asked by | the lab owner, ASK.md, for STRATEGY's message 20261210T214433Z_strategy_e3aa09, point 3 |
| related | calls the lab's open reader onefmt_open.py; reads the register METRICS_V2.tsv; reading_finder and reading_joiner are its neighbours |

## 2. Purpose and scope
2.1 Question: do we hold this reading, what does it mean, and what was its value then (ASK.md).
2.2 Not done: choosing or splitting readings, computing one, joining to triggers, opening a day or coin the reader refuses, writing a receipt (SCOPE.md).
2.3 Users: Scout, Nitpick and STRATEGY at any step; the lab owner reads the census.
2.4 Accepted when (ASK.md): the census over all 3,991 readings on 2025-10-10, 2026-03-15 and 2026-05-31 finds each by code and by name, reads 1,227 of the 1,230 marked BUILT and names the other three as missing (PCT24.n_empty, PCT24.n_none, PCT24.min_count: columns never stored, "the percent table has no such column"), so it exits 1 until the register's owner corrects those rows (ruling 6); reads or refuses by name every other; each find and read under 1 second inside one run.

## 3. Requirements
The tests are in section 12.
| id | the tool must |
|---|---|
| F1 | find: print every register row that holds all the words, the exact code first, then register order; 0 readings is exit 0 |
| F2 | read of a minute: the last step at or before it, with value or word, unit and known_at |
| F3 | read of a day: first, last, smallest, largest, steps, EMPTY steps; for words the first, the last and a count of each |
| F4 | EMPTY with its reason, never 0; a market reading asked for a coin is EMPTY at every step |
| F5 | mark CANDIDATE in every print when the register's build says so |
| F6 | refuse (exit 2, one line, no value, no file): unknown code, NOT_BUILT, a bad day or minute, or the reader's refusal in its own words |
| F7 | census: per day and build word found, read, refused, missing, seconds; slowest find and read; each missing and each refused code named; a printed line with the count named empty and each such code with its reason (D7); exit 0 only when missing is 0, else 1 (D8) |
| F8 | --out: one parquet table, whole rows, columns as in answers.toml |
| N1 | speed: 1 s a find or a read, 60 s a census day (design, Speed budget) |
Constraints: the crew's Python 3.11. Rules (B2): R1 R3 R4 R6 R7 R9 R12 R13 R14 R15.

## 4. Context
words, code, coin, time -> [reading_lookup] -> print, or one parquet. It reads METRICS_V2.tsv (what a reading is) and calls onefmt_open.py (its value), which alone opens the day's store and the candidate stores.

## 5. Data
5.1 Inputs, read only: settings.parquet (section 10); the register, UTF-8, "#" comment lines, one header line, then split on tabs only, columns by header name; the reader, imported from its file.
5.2 Outputs: print, and one parquet with --out. The reader writes its own open log, as it does for every caller.
5.3 Time: UTC. Step k of day D is the value as known at D 00:00 + k x step seconds. 00:00 of D is step 0 of D. known_at is int64 unix seconds in the parquet. A minute takes k = (minute - D 00:00) // step, so no later step is ever used. A percent table carries no time of its own: known_at is null, and a minute asked of it gives the whole day's rows.
5.4 Empty and refused: EMPTY with the reason the reader gives, or "the reader holds no value"; null in the parquet. A refusal is one line and no file.

## 6. Design
6.1 Layers, calls go down only:
| layer | one job | in src/reading_lookup.py |
|---|---|---|
| L1 settings | load the one row of settings.parquet | load_settings |
| L2 sources | load the register once into rows; import the reader once; keep codes(day) and the search texts once per run | load_register, load_reader, Lab (codes, search_texts) |
| L3 answer | search the rows; read one code for one coin and day into steps; take a minute | plain, name_of, mark_of, percent_code, find_rows, where_of, find_cells; parse_time, make_answer, array_answer, percent_answer, store_answer, read_day, add_times, cut_minute |
| L4 writers | the printed lines, the sums of a day; the parquet's columns | utc, step_table, shown, percent_lines, ends_line, day_lines, read_lines |
| L5 entry | the three verbs, arguments, refusals (class Refusal), exit codes | do_find, do_read, find_all, census_read, census_day, census_lines, do_census, parse_args, main |

6.2 Search: the four cells of a row (code, card_name, short, meaning) are joined once, in lower case with punctuation made into spaces; the typed words are treated the same way. A row is found when the joined text holds every word, also inside a longer word (D6). Where a reading is: its part in codes of the reader's last open day (the reader's own LAST); a percent table code prints "percent table" (D10); a BUILT code not in the store that day prints "not in the store that day" (D9); any other code not in the store that day prints candidate or not built, by its build word (D5). This text is made once per run, so a census searches prepared text.

6.3 Where a code is read, in this order:
| order | the code | the reader's function |
|---|---|---|
| 1 | not in the register, or build NOT_BUILT | none: refused |
| 2 | register scope is market and a coin is asked | none: EMPTY, "a market reading: ask for MARKET" |
| 3 | a percent table code, TABLE.column, TABLE starting PCT | pct(TABLE, day), that column for the rows whose owner is the coin; a table without that column is refused, "the percent table has no such column: CODE" (ruling 6) |
| 4 | in codes(day), kind ROWS | at(code, day, coin), at the reader's own default step: v, text, reason |
| 5 | in codes(day), kind CLOCK | read(code, "v", day, coin); when the reader says it has no field v, text(code, day, coin) |
| 6 | any other | candidate(code, "v", day, coin), a number or words |
In case 2 the day is first given to the reader's codes(day), so a day outside the open days is still refused, and the number of steps is that of the reading read for MARKET.

6.4 The step: the day's array has 86,400 / step columns, so step = 86,400 // columns. One rule for every kind.
6.5 Errors: the reader's Refused and the named refusals of its store library (NotBuilt, Duplicate, StaleInput, BlockChanged, WrongKind, Refused, all reached through the reader's own module) become exit 2 with their text word for word; a read adds the register's build word. A census day outside the open days is refused before anything is read. Refusals and faults go to stderr; a wrong command line is argparse's own usage text, exit 2. Any other error is a fault, exit 3, never shown as a refusal. In a census each reading's refusal is counted and the census goes on; a fault stops it.
6.6 Census, for each day: for each register row, find by code (the code is among the rows) and by name (card_name, or short when empty), then one read of the day for the census coin, or MARKET when the scope is market. The census coin is a third key of settings.parquet, census_coin (today HYPE), placed by the lab owner (ruling 5); no coin name is in the code. Each read ends as one of three:
| count | when | source |
|---|---|---|
| read | the reader answered, also when it is EMPTY at every step of the day (those are counted again as empty, a printed line with each code and its reason, not a column) | ruling 4, point 1 |
| missing | a BUILT reading the reader refuses or that is in no store | ruling 4, point 2 |
| refused | a reading of any other build word that the reader refuses; a NOT_BUILT one is refused from the register (section 6.3, row 1) and named | ruling 4, point 2; ASK.md, Accepted when |
The finds are made once per run, not again for each day. Each call is timed on its own. Printed for each day: its seconds, these counts by build word, the slowest find and read, the missing and refused codes and names, the empty line.
6.7 Speed: the register is read once; one value block per read; codes(day) kept; no reading of a file inside a loop by this tool, only the reader's calls. The design's unit: 3,161 stored readings of a day read in 5.3 s, the slowest 0.24 s.
6.8 Same output every time: register order; no wall clock in an answer. Only the census seconds differ between runs.
6.9 Extension: new readings, coins or days need no change here: they come from the register and the reader.

## 7. Interfaces
7.1 Command:
```
python3 -B src/reading_lookup.py find WORD [WORD ...] [--out FILE.parquet] | read CODE COIN WHEN [--out FILE.parquet] | census --day D [--day D ...]   (each verb takes [--settings DIR]. DIR holds settings.parquet and is settings/ in the tool home when not given. COIN is a coin or MARKET. WHEN and D are days as 2026-03-15, WHEN may be a minute in UTC as 2026-03-15T12:00. Exit 0 done, 1 census only: a BUILT reading was not read, 2 refused and no value printed, 3 failed)
```
7.2 Reader functions called: codes, kind, read, text, at, pct, candidate. The contract also names step, which 6.4 makes unneeded.
7.3 TOOL.json: N/A, the keeper's card stands in.

## 8. Implementation
Python 3.11, numpy, pyarrow 25.0.0. Imports: argparse, datetime, importlib (importlib.machinery), pathlib, re, sys, time, numpy, pyarrow, pyarrow.parquet (B4), and types, the standard library's, for the module the reader is loaded into; plus the reader by its path from settings. No path, coin name or code list in the code.

## 9. Where everything is placed
Home testlab/tools/reading_lookup: ASK.md, READ_BACK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, settings/settings.parquet, src/reading_lookup.py (the only file of src/), tests/ (test_reading_lookup.py, test_zz_probe.py, test_extra_faults.py), judge/recount_real.py, proof/built_columns_not_in_store.py, receipts/, .keeper/. Output only at the --out path the caller types.

## 10. Settings
settings/settings.parquet, one row, all string, placed by the lab owner (ruling 3, point 7; ruling 5). Three keys: the card's input, written at B5, names only the first two.
| key | meaning |
|---|---|
| register | path of METRICS_V2.tsv |
| reader | path of onefmt_open.py |
| census_coin | the coin the census reads, today HYPE; a market reading is still read for MARKET |
A missing file, key or more than one row is refused.

## 11. Running it on the Mac
Run directly in the lab; no service and no schedule.

## 12. Tests (written first; small, planted, seconds; run by `units`)
Written by the tester at T2 from the contract: the three examples; the reader called directly as the separate recount (R9); a planted register with one code in no store, which the census must name; comment lines and quote marks in cells; each refusal of F6; the first and last step of a day; --out types; the census on the three days; speed (N1). At T3 tests/test_extra_faults.py was added.
Receipts, all in .keeper/state.json, runs:
- Proven at T3, receipt .keeper/state.json 2026-12-10T23:20:47Z: known answers and planted inputs 88 of 88, random inputs 2 of 2, the separate recount 2 of 2, speed 2 of 2, chance 1 of 1, every line of src/ run (296 of 296).
- Proven at T3, receipt .keeper/state.json 2026-12-10T23:20:47Z: 60 planted faults, 58 caught, the 2 others named with their reason; the real stores 15 of 15 (also receipt .keeper/real_run.log).
- Proven at V1, receipt .keeper/state.json 2026-12-10T23:27:12Z: the verdict on real days, both halves, score 1.0000 against the line 1.0.
- Proven at X1, receipt .keeper/x1_trial_20261210T232914Z.json: a fresh agent ran example 1 and got -4.1926 (it noted the missing third key, now in section 10, and that the unit prints as the register has it, bps, where the ask writes bp).

## 13. Release and install (H20-H22, the seven steps of H21)
N/A: registered in the lab's tools index at B8, not released.

## 14. Operations
Watch the exit code and the one refusal line. Census exit 1 names each missing reading (D8).

## 15. Safety
Read only. Days and coins are opened only through the reader, which refuses 1 June 2026 on and the held back coins. No shell, no child process.

## 16. Documents of the tool
ASK.md (with the design and rulings), READ_BACK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions (one row per decision; the reasoning kept)
Each is in decisions.toml: D1 to D6 from lab owner ruling 3, D7 to D10 from lab owner ruling 4. Later rulings change no row: ruling 5 (the census coin, section 10) and ruling 6 (the three register rows, 2.4).
| id | decision |
|---|---|
| D1 | under 1 second: inside one run, start-up not counted |
| D2 | a value at a minute: the step at or before it, as known then |
| D3 | a reading with no meaning closed: read, and marked CANDIDATE |
| D4 | found by its own name: its code is among the rows find prints for its card_name, or short when empty |
| D5 | where a reading lives: looked up on the reader's last open day; not in the store that day: candidate or not built, by its build word |
| D6 | a typed word matches inside a longer word; case and punctuation ignored |
| D7 | a BUILT reading the reader answers with EMPTY at every step of the day is read; the census also prints a count named empty and each such code with its reason; empty is a part of read |
| D8 | missing: a BUILT reading the reader refuses or that is in no store. Refused: any other build word that the reader refuses. Exit 0 only when missing is 0 |
| D9 | find, a BUILT code not in the store on the last open day: where is "not in the store that day" |
| D10 | find, a percent table code: where is "percent table" |

## 18. Words used (one definition each)
reading: a stored value with a code. register: METRICS_V2.tsv. reader: onefmt_open.py. step: one column of a reading's day. part: a folder of the day's store holding readings. build word: the register's build cell. EMPTY: the reader holds no value there.

## 19. Risks, open questions, what to revisit
| item | kind |
|---|---|
| the reader logs every open: a census adds several log lines per reading. Its size per census was not measured | still open |
| the register names three BUILT percent columns that were never stored, so a census exits 1 (ruling 6) | open, with the register's owner |
| the census's real seconds are printed at each run and are not kept in a receipt; the speed tests only say they are under the limits | note |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
N/A: not released; the keeper's steps stand in for it.
