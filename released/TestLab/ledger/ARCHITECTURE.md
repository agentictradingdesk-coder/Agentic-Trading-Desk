# ARCHITECTURE: ledger V0.1 (BUILDER2, 11 Dec 2026; status: built and tested)

Sources: "ruling N" is the lab owner's ruling N at the end of ASK.md; "ask" is ASK.md; "ideas.py" is ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/STEPS/tools/ideas.py as read on 11 Dec 2026; "D1" to "D18" are the entries of decisions.toml in their order (section 17).

## 1. Identity
| field | value |
|---|---|
| tool | ledger |
| version | V0.1 |
| area | test lab (testlab/tools/ledger) |
| owner seat | TESTLAB (lab owner) |
| reviewers | the keeper's independent review of each step |
| status | built (src/ledger.py), tested at T3. LEDGER_V1_0 is released and lacks D17 and D18; the next edition, this home as it stands, is not yet released (ruling 5). src says V0.1 in its first line |
| asked by | STRATEGY, written by the lab owner, 11 Dec 2026 (ask: Requester) |
| related | ideas.py (the first version, one ledger); idea_pool and tools/lessons.py stay as they are (ask: Not its job) |

## 2. Purpose and scope
### 2.1 The question it answers
Was this tried, how did it end, what is open: in any ledger of the lab, each a settings folder (ask: Job, Who uses it).
### 2.2 What it does NOT do
It judges nothing, reads no market data, and replaces neither tools/lessons.py nor idea_pool; it can search their files (ask: Not its job).
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| every member, before an idea | the command, find | the found lines and notes |
| Scout, steps 1 and 2 of the process | find, open | the same |
| STRATEGY | adds lines; top, for the lines with the most points | the new id; the lines |
### 2.4 Done means
The five points of ask "Accepted when", point 4 at 20,000 lines (D1), the verb top of rulings 2 and 3, and ruling 5 (D17, D18).

## 3. Requirements
### 3.1 Functional
The tests named here are the tester's, in tests/.
| id | the tool must | test |
|---|---|---|
| F1 | refuse by name a settings file, column, key or value that is missing or unknown | test_planted_settings_*, test_extra_settings_* |
| F2 | add one line when every field keeps its rule, else write nothing and print the refusal | test_known_example_1_ids_and_find, test_planted_wrong_line_is_refused |
| F3 | refuse update and delete; check names the first line changed, taken away or put in round the tool | test_planted_the_database_refuses_change, test_planted_change_in_the_database_is_named_by_check |
| F4 | keep every line of two programs that add at once, no id twice | test_planted_two_programs_write_at_the_same_second |
| F5 | find: all the words, else any; same-meaning words; no word of a person breaks it | test_known_all_the_words_else_any, test_planted_odd_words_never_break_the_search |
| F6 | search the sources, reading a file again only when it changed; name a source that is not there | test_known_a_changed_source_is_read_again, test_planted_source_not_there_is_named |
| F7 | list, show, open as ideas.py prints | test_known_list_show_open_speak_as_ideas_py |
| F8 | load an older ledger into an empty TABLE, naming lines that break a rule | test_known_load_keeps_id_and_time_and_names_a_bad_line |
| F9 | run a ledger with other tables on settings only | test_known_ledger_of_decisions_on_settings_only |
| F10 | show nothing for an empty ledger with no sources | test_known_empty_ledger_shows_nothing |
| F11 | top: the lines of a table with the most points first (rulings 2 and 3) | tests/test_ledger_top.py |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | find, 20,000 lines and 5 MB of sources | 1 s; 3 s when a source changed (D1) | test_speed_find_on_20000_lines_in_one_second, test_speed_find_after_a_source_changed_in_three_seconds |
| N2 | an add | under 0.5 s (ask: Speed budget) | test_speed_add_in_half_a_second |
| N3 | memory peak, disk per run | no limit in the ask; an add writes one line and its index row | N/A |
| N4 | cores | 1 | by design, no threads |
| N5 | same output every time | the same ledger and words print the same lines | test_known_the_same_words_print_the_same_lines |
| N6 | availability | N/A: no service | N/A |
### 3.3 Constraints
Python of testlab/.venv, sqlite3 with fts5 (3.40.1, ask: Reuses), pyarrow 25.0.0. No path from the environment (ask: Meanings decided 1).
### 3.4 Owner laws that apply
R1 R2 R4 R5 R6 R7 R9 R10 R13 R14 R15; R3 with its exception: the ledger is a database because it is searched and written by many at once (ask: Rules that apply).

## 4. Context
```
 settings folder (parquet) --+
 sources (text, read only) --+--> [ ledger ] --> printed lines --> members, Scout
 load FILE (parquet) --------+        |
                                      +--> the database at DB_PATH, and the notes index beside it
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| settings folder | in | five parquet files | section 10 | TESTLAB |
| sources | in | text, for example LEARNINGS.md and LESSONS.tsv | section 5.1 | their owners |
| the database | in and out | lines | section 5.2 | the ledger's users |

## 5. Data
### 5.1 Inputs
| input | where | format | checked |
|---|---|---|---|
| settings, tables, columns, sources, same | the --settings folder | parquet | every column and key, section 10 |
| sources | sources.path | text. split a pattern: a line whose start matches it starts a new note, lines before the first match are a note too, title = the note's first line. split empty: a tab table, first line the names, each later line that is not blank a note, title = its first field | there or not (D14); one that cannot be read counts as not there |
| FILE of load | the argument | parquet, all text: id (a table with an id_form), parent (a table with a parent), at, then the table's columns | all columns there, no empty cell of null, no id missing or twice, TABLE empty; else refused whole |
### 5.2 Outputs
| output | where | fields | who reads it |
|---|---|---|---|
| one sqlite table for each TABLE | DB_PATH | id (key), parent (when it has one), at, its columns, mark | the tool |
| line_order | DB_PATH | n (autoincrement), table_name, id, mark | check |
| seek (fts5, porter unicode61) | DB_PATH | id and table (not indexed), own, around | find |
| the notes index | DB_PATH with ".notes" added | sources (path, stamp); notes (path, title, body), itself an fts5 table | find, note; may be deleted at any time, the next find makes it again |
The database's own tables (line_order, seek and the tables fts5 keeps for it, any name that starts with sqlite_) and the columns id, parent, at, mark, n, rowid, oid and _rowid_ belong to the tool: a ledger that names one of its tables or columns so, or a table like a verb, is refused by name, in capitals or not.
### 5.3 Time
at is UTC, YYYY-MM-DDTHH:MMZ, the minute of writing (ideas.py now); load keeps the file's. No market data, so no lookahead.
### 5.4 Empty values and refusals
| case | shown | never |
|---|---|---|
| no database, or one with no line | find: "IDEAS: none" then "the ledger is empty" (D15); list and open: nothing; top: "nothing"; show: REFUSED. check: FAIL, no ledger at the path, when there is no file or no table in it; PASS, 0 lines, when the ledger's tables are there (D17) | a file made by reading (find with sources makes the notes index only) |
| a line end or a tab in a field | stored as given, shown as a space (ask: Meanings decided 7) | a line broken in two |
| top with no line to print | "nothing" | a blank |
| nothing with all the words | "IDEAS: none has all the words; the nearest:" (D12) | silence |
| no line at all | "IDEAS: none" | a blank |
| a source not there | "source not there: " and its path (D14); its old notes are not shown | silence |
| no source row | no NOTES line (D2) | "NOTES: the 0 nearest" |

## 6. Design
### 6.1 Layers
Calls go down, with three calls up: L2's insert takes the mark (mark_of) and put_seek the search text (search_text) from L3, so that each has one definition, and L2's in_notes asks L5's is_busy.
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L5 entry | main: the verb to its function, exit codes | arguments | printed lines | one REFUSED line, on stderr, and its exit code (6.5) |
| L4 verbs | add, load, find, list, show, open, note, top, check | a Ledger (settings and connection) | lines of text | one function a verb |
| L3 meaning | rules of a field, next id, mark, state, found line, question | values | values | one definition each (6.3) |
| L2 store | open, create, read and insert; the notes index | L1 | rows | all writing in one transaction |
| L1 settings | the loader and its refusals | the folder | one Settings value | the only reader of the folder |
### 6.2 Components
One file, src/ledger.py, in the order L1 to L5. A name of the settings reaches SQL only as a quoted identifier; a value only as a parameter.
### 6.3 The quantity register
| quantity | function | definition |
|---|---|---|
| new id | next_id | D11: the form's {n} or {n:0Kd} is one more than the highest of that form; loaded ids of another form (F1) are not counted, as in ideas.py. An empty id_form gives the line's number in its table, as text |
| mark | mark_of | D6: first 16 letters of the sha256 of: the mark before ("" for the first line), table, id, parent ("" when none), at, the columns in order; each as its length, a colon and its text, so no two lines read alike |
| state | state_of | D4 |
| found table | found_tables | D5: the parent of the state's table; else the deepest table (all of them when several are equally deep) |
| search text | search_text | D9: own = the found line's columns; around = the columns of the lines above it and of all lines under it |
| question | question | the words, small letters, without "the a of and in to is we what was" (ideas.py words); each word becomes its group (D13), each member in double quotes; joined by AND, then by OR. No word left: REFUSED: give words |
| stamp of a source | in read_sources | size, time of change and split |
| points of a line, for top | number_in | the first number written in the field, with its sign and decimals; none when it holds no digit (rulings 2 and 3). Commas between groups of three are read as part of it: 1,000 is 1000, -12,500.5 is -12500.5; any other comma ends it: 12,5 is 12, 1,0000 is 1, and 0,500 is 0 (D18) |
### 6.4 Processes, threads and limits
One process, no threads. A writer waits 20 s for the lock (ask: Steps 2), then REFUSED: the ledger is busy.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit |
|---|---|---|
| done, or check PASS | prints its lines | 0 |
| check FAIL | "FAIL" and the line's name, or "FAIL  no ledger at " and DB_PATH (D17); on stdout | 1 |
| a field breaks its rule | the refusal of its row in columns.parquet; when that is empty, the table and column by name; the first field that breaks wins | 1 |
| no such verb, wrong number of fields, parent not there, no such id, bad settings, DB_PATH not absolute or its folder not there, a database whose tables are not those of the settings | REFUSED, naming it; nothing written | 1 |
| top with a TABLE or a column that is not there (ruling 2) | REFUSED, naming it | 2 |
| any other error of the database | "REFUSED: the database of the ledger: " and sqlite's words | 1 |
| note N not there | "no such note" (ideas.py) | 0 |
### 6.6 Speed and memory design
Only the parquet reader of pyarrow is imported, for start-up time. An index on each parent column. find reads eight found lines at most, and the lines right under each. The notes index is kept; a source is read once, whole, only when its stamp changed. The list, show and open read the lines under a line by one query on the index of the parent column; check reads each table whole, once, and then the lines round each found line for its search row.
### 6.7 Same output every time
Printed order: D10. Equal search ranks: by line order. The clock appears only in at and in check's seconds.
### 6.8 Extension
A new ledger is a new settings folder. No table, field, path or word of a ledger stands in src (ask: Generic).
### 6.9 How each verb works
- add (a TABLE): BEGIN IMMEDIATE first; then, inside it, make the tables and triggers if they are not there, check the parent and each field, take the next id, insert the line and its line_order row, make the seek row of the found line anew, commit. A refusal rolls back, and a database file the run itself made empty holds no line.
- A field's rule, in this order: choices (exactly one of them, when given), least_letters (its length), needs_digit, unique (no line of the same parent has it, capitals the same).
- load: the same transaction for the whole file, in file order; a line that breaks a rule, or whose parent is not there, is written and printed as "TABLE ID: " and the refusal; last line "loaded N" (D16).
- find: section 6.3's question on seek, 8 at most; then, when there are sources, on the notes, 5 at most, each "note N  title" and a piece of its text, cut as ideas.py cuts them (100 and 230 letters).
- A found line, children holding the state: "ID  STATE tried Nx  own columns but the last"; STATE padded to the longest state (choices and STATE_NONE), a column with choices to its longest choice, two spaces between; then, eight spaces in, the last three columns of the last line under it, "name: value" (the state's column never among them), or with none the line's own last column under the name of the state table's last column; that last one is left out when empty or "-" (ideas.py show).
- A found line that holds its own state, or with no state: "ID  STATE  columns but the state and the last", then "name: value" of the last column.
- list: for each line of a first table "ID  first column", then "     N ways: 1 LEAD, 1 NEVER TRIED" over its found lines; no second line when the first table is itself the found table.
- show ID looks only in tables that have an id_form, in the order of tables.parquet. It prints the first column of the topmost line; then every found line under ID; for a found line itself that line, then each line under it: "   TABLE k  at  STATE  name: value  name: value".
- open: the found lines whose state is in OPEN.
- top TABLE COLUMN WORD BY (rulings 2 and 3): first only the newest line of each parent is kept (every line, in a table with no parent), then of those the lines whose COLUMN is exactly WORD, capitals too. So a line scored again counts only as it was scored last. Largest number in BY first (6.3), equal ones by line order, lines with no number last. One line each: id, parent id, BY, the other columns in their order, two spaces between, each cut at 230 letters. 40 lines at most, then "and N more"; none: "nothing". COLUMN and BY are columns of columns.parquet.
- check (it takes the write lock, so it sees no half-written line, and changes nothing): first, with no database file or one with no table in it: FAIL, no ledger at DB_PATH, and no file is made; so a new ledger fails check until its first add or load (D17). Then (1) line_order's numbers run 1, 2, 3 up to the highest sqlite ever gave (its own sqlite_sequence); a missing one is named by its number (D8). (2) along that order each line is in its table and its mark is the one computed (D6, D7). (3) no table holds a line that is not in the order. (4) the seek rows are those computed from the lines, and fts5's own integrity-check passes. PASS, the number of lines, the newest mark, the seconds; or FAIL and the first that does not fit.

## 7. Interfaces
### 7.1 The one command
The card's words:

testlab/.venv/bin/python -B testlab/tools/ledger/src/ledger.py --settings DIR [find WORDS | show ID | open | note N | TABLE FIELDS... | load TABLE FILE | check]. No words after DIR prints the list. TABLE is a table of the settings; its FIELDS are the id of the parent line first when the table has a parent, then the columns in their order. --settings is the only path given; none comes from the environment (ask: Meanings decided 1). Exit 0 done or check PASS; 1 check FAIL or REFUSED, one line that starts with "REFUSED: ", and nothing is written (ideas.py stop).

Those words were set before ruling 2, which adds one verb, top TABLE COLUMN WORD BY, and its exit 2. All of them, after DIR:
| words | does | writes | exit |
|---|---|---|---|
| none | the list | nothing | 0 |
| find WORDS | ideas and notes | the notes index only | 0 / 1 |
| show ID | one line and those under it | nothing | 0 / 1 |
| open | what is still open | nothing | 0 |
| note N | one note whole: its source, its text | nothing | 0 / 1 |
| top TABLE COLUMN WORD BY | the lines with the most points first (6.9), for example top score verdict OUT total | nothing | 0; 2 no such table or column; 1 not four words |
| TABLE FIELDS | adds a line: the parent's id first when there is one, then the columns; prints the id, or "written" with an empty id_form | one line | 0 / 1 |
| load TABLE FILE | an older ledger | its lines | 0 / 1 |
| check | proves the ledger | nothing | 0 / 1 |
### 7.2 Files and APIs other tools read
None: other programs call the command.
### 7.3 TOOL.json
N/A: the test lab's card is this section.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where |
|---|---|---|
| Python, with sqlite3 and fts5 | testlab/.venv; sqlite 3.40.1 (ask: Reuses) | the lab's own |
| pyarrow | 25.0.0 | testlab/.venv |
Imports (B4): sqlite3, pyarrow, hashlib, re, datetime, pathlib, sys; and of Python's own also time, contextlib, collections.abc and typing.
### 8.2 Code rules
One job a function; no path in the code; no bare except; every open and every connection closed; pyright clean (R13).
### 8.3 Shared code and copies
None. The shared base holds nothing yet (look-up, shared_base). ideas.py is the pattern, not imported.

## 9. Where everything is placed
### 9.1 The home
testlab/tools/ledger/: ASK.md, READ_BACK.md, SCOPE.md, ARCHITECTURE.md, decisions.toml, answers.toml, src/ledger.py (the only file of src), tests/.
### 9.2 Outside the home
The database where DB_PATH says, its notes index beside it, the settings folders where the lab owner places them. Tests write only in pytest's own folder (ask: Hazards).

## 10. Settings
| file | columns | rule |
|---|---|---|
| settings.parquet | key, value (text) | the keys DB_PATH (absolute), STATE_COLUMN ("table.field" or empty), STATE_NONE, OPEN (commas between); all four, no other |
| tables.parquet | table, parent, id_form (text) | parent empty or a table; no ring; id_form empty or with one {n}; {parent} only where there is a parent |
| columns.parquet | table, column (text), order (int), choices (text), least_letters (int), needs_digit, unique (bool), refusal (text) | table is one of tables; each table has a column |
| sources.parquet | path, split (text) | may have no row; split is a pattern Python can read |
| same.parquet | group (int), word (text) | may have no row; a word in two groups keeps the first |

All five files must be there. A cell of null or of another type is refused, and so is a STATE_COLUMN that is no column, or an OPEN word that is none of the state's choices.

An example, a ledger of ideas that the ask's three examples run on (the lab owner places the real ones). An empty cell is the empty text "", a 0 the number 0:
| file | rows |
|---|---|
| settings | DB_PATH = /a/whole/path/ideas.db; STATE_COLUMN = try.status; STATE_NONE = NEVER TRIED; OPEN = LEAD,NEVER TRIED |
| tables (table, parent, id_form) | idea, "", N{n}; way, idea, {parent}.{n:02d}; try, way, "" |
| columns of idea | name: order 1, least_letters 20, unique |
| columns of way | side: order 1, choices buy,sell,both; way: 2, least_letters 10, unique; first: 3, least_letters 10 |
| columns of try | status: order 1, choices WORKS,LEAD,NO; tried: 2, least_letters 10; result: 3, needs_digit, refusal "a result has a number"; receipt: 4, least_letters 5; next: 5, least_letters 2 |
| sources (path, split) | a whole path to LEARNINGS.md, #; a whole path to LESSONS.tsv, "" |
| same (group, word) | 1, buy; 1, bounce |

## 11. Running it on the Mac
### 11.1 Runner job
N/A: a command of one second.
### 11.2 Live services
N/A: none.

## 12. Tests
### 12.1 Unit tests per layer
Section 3.1's names; the ask's three examples as READ_BACK.md worked them.
What T3 found (.keeper/state.json, 11 Dec 2026 11:47Z, after ruling 5): proven at T3, receipt receipts/receipts.parquet: 261 of 261 known and planted tests, 3 of 3 random, 1 of 1 recount, 3 of 3 speed, every line of src/ run. The real runner passed 4 test_real_*. 60 planted faults were tried: 58 caught, 2 change nothing a person sees and are named.
### 12.2 Proof of meaning
Random adds, finds and checks beside a plain model in memory, with hypothesis (test_property_random_lines_beside_a_plain_model); the marks recounted on their own (test_recount_marks_are_one_chain_over_all_tables); the list, show and open in the words of ideas.py.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| the chain | acceptance 1 | drop the triggers; change, delete, cut off and add lines in the database; check must name each |
| the index | it is that of the lines | change a seek row; check must say FAIL |
| two writers | acceptance 2 | two real processes add at the same second |
| real files | test_real_* | LESSONS.tsv and LEARNINGS.md searched as they stand, only read |
| mutants | the tests catch planted faults | the keeper's run at T3 |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
test_speed_*: 20,000 lines and 5 MB of made text; section 3.2.

## 13. Release and install
By the lab's release step after T3; the version is named in full by its users.

## 14. Operations
### 14.1 Watching it
check, by whoever keeps the ledger.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| the database is gone | check: FAIL, no ledger at DB_PATH; the other verbs speak as of an empty ledger | an add would begin a new, empty ledger there | before any add: put the backup back at DB_PATH (a new ledger: none needed, add its first line) |
| check FAIL | the line's name | nothing is repaired | the ledger's owner looks at that line; a backup of the database |
| busy for 20 s | REFUSED: the ledger is busy | nothing written | run it again |
| the notes index is damaged | REFUSED, naming the file | lines are safe | delete that file; find makes it again |
### 14.3 Runbook
Section 7.1.

## 15. Safety
The tool never changes or deletes a line and never writes a source. A database is never made by reading. Words of a person are data: each is quoted before the search (ask: Hazards).

## 16. Documents of the tool
SCOPE.md, ARCHITECTURE.md, decisions.toml, answers.toml.

## 17. Decisions
decisions.toml holds each with its source.
| id | decision |
|---|---|
| D1 | size and speed |
| D2 | an empty ledger |
| D3 | list and show speak as ideas.py |
| D4 | the state of a line |
| D5 | what one found idea is |
| D6 | the mark, and what check proves |
| D7 | a line cut off the end |
| D8 | the newest line cut off together with its row in the order |
| D9 | what the search reads, and the weights |
| D10 | the order of the printed lines |
| D11 | which number a new id gets |
| D12 | nothing found with all the words |
| D13 | words that mean the same |
| D14 | a source that is not there |
| D15 | a database that is not there |
| D16 | which lines load takes |
| D17 | check on a ledger that is gone (ruling 5) |
| D18 | a number with commas, for top (ruling 5) |

## 18. Words used
| word | means |
|---|---|
| line | one row of a TABLE, written once |
| found line | a line find can print (D5) |
| state | the word of D4 |
| note | one piece of a source |
| mark | the 16 letters that tie a line to the one before it |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| someone who rewrites the whole database, marks and count too, is not found by check alone (D8); the printed newest mark, kept elsewhere, shows it | risk | known limit, the look-up's outside row | TESTLAB |
| check does not look whether the triggers are still there; it finds what was changed, not that changing became possible | risk | a later edition | TESTLAB |
| ideas.py as read at B8 prints a way's newest score when it shows the way; find and show of a way here print no such line of their own: show ID of the way lists its score lines, and top ranks them | revisit | a later edition | STRATEGY |
| ids are sorted as text, as ideas.py does, so N10 stands before N2 | revisit | a later edition | STRATEGY |
| ideas.py puts the way's first-try words among the fields that count 1; here they count 3, as the settings do not tell that column apart | revisit | a later edition | STRATEGY |

## 20. Release checklist
- [x] Every section filled or N/A with its reason
- [x] Every requirement has a test that passed (T3)
- [x] Guards of 12.3 pass; mutants caught or named (T3)
- [x] Proof of meaning equal (12.2, T3)
- [x] Speed within 3.2 (T3)
- [x] A fresh agent ran it (X1, 11 Dec 2026 11:48Z); what it found unclear, check with no database, is now in 5.4
