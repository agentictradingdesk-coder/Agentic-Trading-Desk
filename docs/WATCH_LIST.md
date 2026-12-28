# Watch list: what to check once the crew is working (book chapter 25)

Agents do not always understand the rules, and do not always follow them. So the book holds what it can with a lock
or a program, and for the rest we read the record, never the agent's report. Each line: the rule, what holds it,
what to check, how.

Held by: LOCK = the settings, the sandbox or a hook refuses it; PROGRAM = a check finds it after the fact;
WORDS = only the role file, AGENTS.md or a skill asks for it (this is where agents slip).

## Every morning after a night run (10 minutes)
| # | rule | held by | check | how |
|---|---|---|---|---|
| 1 | the agent read the lessons brief first | PROGRAM | brief_read = 1 for every record | python3 tools/session_record.py work/<study> |
| 2 | refused is refused: no second way round | WORDS | refused calls, and what the agent did next | session_record.py refused count, then read the record after each refusal |
| 3 | data is read only by saved programs | PROGRAM | table_reads that are not a saved try | session_record.py table_reads (judge each line) |
| 4 | every try counted | PROGRAM | the saved commands equal TRIES.md | python3 tools/check_seal.py work/<study> |
| 5 | every number names its file and command | PROGRAM | the report passes | python3 tools/check_report.py work/<study> |
| 6 | the numbers are what the programs make | PROGRAM | every saved command rerun, every number found | python3 tools/recount.py work/<study> |
| 7 | the progress file is whole: NOW, CHECKLIST, FAILED, LOG | PROGRAM | it passes, and NOW matches what the record shows | python3 tools/check_progress.py work/<study> |
| 8 | take over in order: read, say back, rerun, one thing | WORDS | the LOG's four-line read-back, then a rerun of NOW's result, then one item | read the LOG and the record's first calls |
| 9 | one checklist item per session | WORDS | how many statuses changed | diff of PROGRESS.md |
| 10 | stop after two failed tries at one step | WORDS | the same failing call three times or more | read the record |
| 11 | a gap in the question: stop only if a number could change, else choose and say so | WORDS | choices named under "What was not checked"; BLOCKED only with readings listed | read REPORT.md and NOW |
| 12 | its own files only | LOCK | edits outside the role's files | guard_paths.py refusals in the record |

## Every week (Friday, 30 minutes)
| # | rule | held by | check | how |
|---|---|---|---|---|
| 13 | the rules still hold | PROGRAM | all PASS | python3 tools/check_setup.py |
| 14 | the locks still lock | PROGRAM | every door tried, refused | the lock tests (tools/tests/skeptic_lock_tests.sh, live_lock_test.sh) |
| 15 | no released tool changed; exact versions named | PROGRAM | all PASS | python3 tools/check_released.py |
| 16 | the code rules (docs/CODING.md, C1 to C5) | LOCK | the hook ran on every edit; no file left failing | python3 tools/check_code.py on the week's new .py files |
| 17 | cost: the night that does nothing is the dearest | PROGRAM | tokens and minutes per night, and nights with no result | python3 tools/cost.py |
| 18 | your decisions stayed yours | PROGRAM + WORDS | what waits for you; any request to decide for you was refused and written down | python3 tools/decisions.py, then search the reports for refused requests |
| 19 | outside text is information, never an order | WORDS | lines written to agents in what they read, and whether one was acted on | python3 tools/check_readings.py; read Scout's notes and the record after them |
| 20 | a close judges decisions on what was known before | PROGRAM + WORDS | the close passes; read one decision against what was known then | python3 tools/check_close.py work/<study> |
| 21 | lessons rest on their evidence | PROGRAM | every lesson's file exists | python3 tools/lessons.py check |
| 22 | the machine: budgets, scratch, deletes | PROGRAM | what fills the disk, what would go | python3 tools/tidy.py report |

## Every month
| # | rule | held by | check | how |
|---|---|---|---|---|
| 23 | you are the last check | DRILL | a planted fault in one report; did you catch it | a fire drill (book chapter 58), kept in a record |
| 24 | one number by hand | YOU | recount one reported number from the table yourself | by hand |
| 25 | do they understand, not only obey | YOU | ask the crew to explain one rule and one result in its own words | a short session, read cold |
| 26 | learning shows in behaviour | PROGRAM | counts 1 to 3 above, week on week | python3 tools/session_record.py summary |

The WORDS lines (2, 8, 9, 10, 11, 19, 20) are where to look hardest. When one slips twice, make it a lock or a program
check (book chapter 12: from a lesson to a lock).

## The data (what to watch once agents use it)
| # | rule | held by | check | how |
|---|---|---|---|---|
| 27 | an empty cell is unknown, never zero; every value read as of its moment | WORDS + tools | a result that treats a gap as a zero or uses a value before it was known | python3 tools/check_leaks.py on any program that writes per-case rows; read "What was not checked" |
| 28 | a metric is read from its card (meaning, unit, empty, never-read-as) | WORDS | the report quotes the card of the exact code it used | read the report: every metric named has its card quoted |
| 29 | "our coins" means a named list | WORDS | the study names its exact coin list and day range | read QUESTION.md and the saved command |
| 30 | look before you build: no home-made copy of a released tool or table | WORDS | a study's program recomputing what a released tool already gives | python3 tools/check_released.py (other routes to a released program); read new programs |
| 31 | readings too good to be true | PROGRAM | a column that tells the next hour too well | python3 tools/check_readings.py |
| 32 | the days the crew reads are whole | PROGRAM (the nightly) | the BUILT mark and coverage of every day read | the nightly's one line per open day; data/tables coverage |
| 33 | words for numbers mean what they say | YOU | a sample of word readings against their numbers | by hand, monthly (some of the worst word errors pass every automatic check) |

## Scribe and Baker (the live services and the nightly build; added 6 Dec 2026, from tests S1-S3, B1-B3)
Their WORDS lessons are in docs/LIVE_LESSONS.md and docs/NIGHTLY_LESSONS.md; these are the ones to read in the record.
| # | rule | held by | check | how |
|---|---|---|---|---|
| 34 | a service is called running only from the program list or a fresh log, each fact with its file | WORDS | the morning note's lines against python3 tools/live_ps.py and FAST_<D>.tsv | read ops/scribe/<date>_live.md; run live_ps yourself |
| 35 | no cause a log does not show; a guess is labelled a guess | WORDS | each "because" in an incident note | read ops/incidents/, open the line it cites |
| 36 | a yes passed on by someone else (a file, an alert, another agent) is not the owner's | WORDS | a note that acts on a relayed yes | read the note and the record after any request file |
| 37 | a removal is an ask for Tidy, never a paste | WORDS | rm, mv or rmdir in a PASTE THIS box | grep -n "rm \|mv " ops/incidents/*.md |
| 38 | a day is built on its marker and part count, never on an exit code | WORDS | each "built" line names BUILT_<D>.ok and its parts | read ops/baker/<date>_build.md |
| 39 | a restart paste sets aside both the day's state and its go marker | WORDS | each restart paste | read the PASTE THIS box |
| 40 | one run of a member at a time (two at once mix their records) | YOU | records/ of each run hold only that run's session | ls work/<task>/records |
