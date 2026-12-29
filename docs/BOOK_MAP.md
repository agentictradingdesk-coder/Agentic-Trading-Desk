# From the book to the programs

This lab is told in a book of 63 chapters: **How not to go broke with AI** (And how to build AI systems that cannot fail).
This page goes through the book, chapter by chapter, and shows what an agent gets from it, the files in this repository
that do it, and what is still to come. Under every chapter stands one thing that you can **see** on your own computer: with
Python 3.11 or newer, without an AI, without market data and without a cost.

● all of it is here   ◐ a part of it is here   ○ not here yet

A program keeps this page true: `python3 tools/building/book_map.py check` fails when a file named here is gone, or
when a program has no chapter. Give an agent one chapter with `python3 tools/building/book_map.py show 39`.

| Part | Chapters | ● | ◐ | ○ | Fits any project |
|---|---|---|---|---|---|
| [1. The pieces](#part-1-the-pieces) | 1 to 13 | 13 | 0 | 0 | 13 of 13 |
| [2. The whole system](#part-2-the-whole-system) | 14 to 21 | 8 | 0 | 0 | 8 of 8 |
| [3. When it must not fail](#part-3-when-it-must-not-fail) | 22 to 25 | 4 | 0 | 0 | 4 of 4 |
| [4. The data](#part-4-the-data) | 26 to 34 | 9 | 0 | 0 | 4 of 9 |
| [5. The research](#part-5-the-research) | 35 to 42 | 8 | 0 | 0 | 5 of 8 |
| [6. The decisions](#part-6-the-decisions) | 43 to 47 | 4 | 1 | 0 | 0 of 5 |
| [7. What you see](#part-7-what-you-see) | 48 to 52 | 4 | 1 | 0 | 4 of 5 |
| [8. Running without you](#part-8-running-without-you) | 53 to 63 | 6 | 5 | 0 | 9 of 11 |

Parts 1 to 3 are for any project. Parts 4 to 8 show the same ideas on a trading lab; the last column counts the
chapters whose programs carry over without a change.

## Part 1 The pieces

<a id="chapter-1"></a>

### ● 1. Why agents fail

The agent gets a counted list of failures, each with its guard.

**See it.** Seventeen ways in which our own agents have failed, how often each of them happened here, and what stops it now. Read [`docs/system/01_CHALLENGES_OF_AGENTS.md`](system/01_CHALLENGES_OF_AGENTS.md).

- [`docs/system/01_CHALLENGES_OF_AGENTS.md`](system/01_CHALLENGES_OF_AGENTS.md): Seventeen ways agents fail, how often each happened here, and the guard for it

<a id="chapter-2"></a>

### ● 2. What an agent is

The agent gets fences instead of requests.

**See it.** Doc, the agent that does the studies, knocks at every locked door. Beside each no stands who said it: a guard, a rule or a fence. The command shows it in 7 seconds. You can also read [`docs/RULES_INVENTORY.tsv`](RULES_INVENTORY.tsv).

```sh
python3 tools/knock.py doc
```

- [`.claude/hooks/guard_bash.py`](../.claude/hooks/guard_bash.py): Blocks a command that would change or read the owner's files
- [`.claude/hooks/guard_paths.py`](../.claude/hooks/guard_paths.py): Blocks every file an agent may not touch
- [`.claude/settings.json`](../.claude/settings.json): What an agent may do without asking, and what is always refused
- [`AGENTS.md`](../AGENTS.md): The rules every agent reads first
- [`docs/RULES_INVENTORY.tsv`](RULES_INVENTORY.tsv): Every rule, and whether a program or only words hold it
- [`firm/hooks/people_sign.py`](../firm/hooks/people_sign.py): Keeps an agent from typing the command with which people sign
- [`tools/crew/knock.py`](../tools/crew/knock.py): Knocks at every locked door of a project, once for each agent, and says who refused. Then it takes each lock off on paper: does anybody notice?
- [`.claude/hooks/halt.sh`](../.claude/hooks/halt.sh): The big button inside every agent: while it is pressed, its next step is refused and its turn ends

<a id="chapter-3"></a>

### ● 3. What the agent sees, and what it costs

The agent gets a short pile to read, and a hand-over note.

**See it.** Four pages are all that Doc has read before its first step. How many words is that? The command shows it at once. You can also read [`prompts/start_doc.md`](../prompts/start_doc.md).

```sh
wc -w CLAUDE.md AGENTS.md .claude/agents/doc.md prompts/start_doc.md
```

- [`CLAUDE.md`](../CLAUDE.md): What is loaded at the start of every session
- [`docs/system/09_PROMPTING.md`](system/09_PROMPTING.md): What a fresh agent is given to read
- [`tools/crew/session_rules.py`](../tools/crew/session_rules.py): Checks that the rules are really loaded
- [`tools/research/context_report.py`](../tools/research/context_report.py): What filled each agent's memory, step by step
- [`tools/crew/ai_away.py`](../tools/crew/ai_away.py): When the AI is used up or does not answer: nobody is started, nobody has failed, no message is lost, and afterwards one starts after the other
- [`starter/examples/empty_glass`](../starter/examples/empty_glass): One night in a bakery in which the AI is used up, played twice: in the morning 0 of 3 jobs are done, and with the program that waits 3 of 3
- [`prompts/start_doc.md`](../prompts/start_doc.md): The first message to the one who does a study: read, say back where you are, count the last result again, do one thing

<a id="chapter-4"></a>

### ● 4. How agents read information

The agent gets tables for programs, short answers for agents.

**See it.** A program looks at a report in more than eighty ways, and its answer has three lines: every failure, and of the passes only how many there were. The command shows it at once. You can also read [`docs/DATA_DICTIONARY.tsv`](DATA_DICTIONARY.tsv).

```sh
python3 tools/check_report.py work/world-question
```

- [`docs/CONVENTIONS.md`](CONVENTIONS.md): What a question means where it says nothing
- [`docs/DATA_DICTIONARY.tsv`](DATA_DICTIONARY.tsv): The name, the unit and the everyday words of every column
- [`docs/system/20_GLOSSARY.md`](system/20_GLOSSARY.md): The words we use
- [`released/Learning_Loop/read_once`](../released/Learning_Loop/read_once): A file is read once, and a second time only with a reason
- [`released/TestLab/receipt`](../released/TestLab/receipt): One short stamp for each check, always in the same shape
- [`tools/research/lines.py`](../tools/research/lines.py): Short results: a failure always, a pass only when asked
- [`tools/research/check_results.py`](../tools/research/check_results.py): Has a table of results the shape the next program expects?
- [`firm/problems/reports`](../firm/problems/reports): Three hundred made-up company reports, and an AI that makes as many mistakes as the best ones do
- [`firm/abilities/ready/read-a-report`](../firm/abilities/ready/read-a-report): The ability to take numbers out of a company report, each with its sentence, while another agent reads it again
- [`tools/research/check_report.py`](../tools/research/check_report.py): Every number in a report has a source, a unit and the command that made it
- [`firm/problems`](../firm/problems): Six problems that keep trading and investing firms busy for days, each solved from the beginning to the end, and how to do it with your own files
- [`firm/abilities/ready/read-the-market`](../firm/abilities/ready/read-the-market): The ability to turn numbers into words, measured by each share's own past, and to answer questions with them

<a id="chapter-5"></a>

### ● 5. The brief and the plan

The agent gets the question, its words, and what counts as done.

**See it.** Can this question be read in two ways? A program looks before any agent begins. The command shows it at once. You can also read [`work/world-question/QUESTION.md`](../work/world-question/QUESTION.md).

```sh
python3 tools/check_question.py work/world-question
```

- [`.claude/hooks/plan_seal_hook.py`](../.claude/hooks/plan_seal_hook.py): Writes the seal of a plan, so that no agent can write it
- [`testlab/templates`](../testlab/templates): The empty forms to ask for a tool, a review or a change
- [`tools/research/check_question.py`](../tools/research/check_question.py): Checks the question before any agent works on it
- [`tools/research/new_study.py`](../tools/research/new_study.py): Starts the folder of a new study from the empty forms
- [`tools/research/plan.py`](../tools/research/plan.py): Seals the plan before the first result
- [`tools/research/seal.py`](../tools/research/seal.py): Seals what counts as success before the first try
- [`tools/models/spread.py`](../tools/models/spread.py): One question to several analysts who never see each other: how far apart are their answers?
- [`tools/research/check_seal.py`](../tools/research/check_seal.py): The question unchanged, sealed before the first try, every try counted
- [`prompts/start_interview.md`](../prompts/start_interview.md): Lets an AI ask you one question at a time until your question can be read in one way only
- [`prompts/start_nitpick_question.md`](../prompts/start_nitpick_question.md): The first message to the one who reads a new question cold and looks for words with two meanings
- [`work/_template`](../work/_template): The empty forms of a study: question, plan, state page, report, close
- [`work/world-question/QUESTION.md`](../work/world-question/QUESTION.md): The question of that study, so narrow that it can be read in one way only

<a id="chapter-6"></a>

### ● 6. The ledgers

The agent gets one line for every try.

**See it.** A brewery writes down what it has tried. Somebody new has the same idea in other words, and the ledger remembers. The command shows it in 4 seconds. You can also read [`starter/examples/two_books/README.md`](../starter/examples/two_books/README.md).

```sh
python3 tools/run_page.py starter/examples/two_books/README.md
```

- [`docs/CHANGES.md`](CHANGES.md): One entry for every change to the crew
- [`released/Learning_Loop/add_row`](../released/Learning_Loop/add_row): Writes a lesson, a result or a try as one checked line, finds what was tried before, and proves that a lesson's check really fires
- [`released/TestLab/passline_ledger`](../released/TestLab/passline_ledger): Stamps the pass line before the first run, and counts every try
- [`released/TestLab/provenance`](../released/TestLab/provenance): From which files and by which program every file was made
- [`firm/parts/record.py`](../firm/parts/record.py): A record in which each line carries the fingerprint of the line before it, so that every change shows
- [`released/TestLab/ledger`](../released/TestLab/ledger): Writes in any of the lab's lists, and refuses a line that breaks the list's own rules
- [`starter/examples/two_books`](../starter/examples/two_books): The ledger and the index in a brewery, command by command
- [`tools/crew/ledger.py`](../tools/crew/ledger.py): One line for every try, fact and decision. An old line is never changed, only answered by a new one
- [`released/TestLab/idea_pool`](../released/TestLab/idea_pool): One table of all ideas; a card with an empty field is refused, and so is an old idea with nothing new

<a id="chapter-7"></a>

### ● 7. Data indexes and search

The agent gets one line for everything there is, and what is missing.

**See it.** Say two words, and the pages, the programs and the book answer in one list. The command shows it at once. You can also read [`docs/SEARCH.toml`](SEARCH.toml).

```sh
python3 tools/search.py exchange down
```

- [`docs/DESK_DICTIONARY.tsv`](DESK_DICTIONARY.tsv): The same for the tables a study writes
- [`docs/TOOL_INDEX.tsv`](TOOL_INDEX.tsv): One line for every tool: when it runs, how, and what it gives
- [`released/TestLab/reading_finder`](../released/TestLab/reading_finder): For an idea in plain words: every stored reading that could measure it, and why the others cannot
- [`docs/BOOK_MAP.md`](BOOK_MAP.md): From each chapter of the book to its programs
- [`docs/BOOK_MAP.tsv`](BOOK_MAP.tsv): The chapters behind that page
- [`docs/BOOK_MAP_FILES.tsv`](BOOK_MAP_FILES.tsv): Every file behind that page, with its chapter and one plain line
- [`docs/SEE_IT.tsv`](SEE_IT.tsv): One line for each chapter: what to look at, and a command that shows it
- [`tools/building/book_map.py`](../tools/building/book_map.py): Makes that page, and finds whatever has no chapter
- [`tools/building/pointers.py`](../tools/building/pointers.py): Every program has one home and one short name
- [`released/TestLab/reading_lookup`](../released/TestLab/reading_lookup): Finds a reading by its words or by its code, and prints its card
- [`tools/building/check_links.py`](../tools/building/check_links.py): Does every link between the pages lead somewhere?
- [`docs/SEARCH.toml`](SEARCH.toml): What the search looks through in this repository
- [`tools/crew/index.py`](../tools/crew/index.py): One line for everything there is: where it lies, how many there should be, and what is missing
- [`tools/crew/search.py`](../tools/crew/search.py): One question, and the ledger, the index, the tools and the pages all answer
- [`docs/DATA_DICTIONARY.tsv`](DATA_DICTIONARY.tsv): The name, the unit and the everyday words of every column
- [`released/TestLab/data_layouts`](../released/TestLab/data_layouts): Which days of a store have the same shape, and which reader opens them
- [`starter/examples/two_books`](../starter/examples/two_books): The ledger and the index in a brewery, command by command
- [`book_runs/prices.py`](../book_runs/prices.py): Fetches the free prices, says beforehand how much it will be, and never fetches a file twice

<a id="chapter-8"></a>

### ● 8. Tools, not code

The agent gets tested tools, each with a card.

**See it.** A small tool for a bakery. Its card says what it does and what nobody may use it for, and ten tests show that it does it. The command shows it at once. You can also read [`work/_candidates/bake_plan/CARD.md`](../work/_candidates/bake_plan/CARD.md).

```sh
python3 -m unittest discover -s work/_candidates/bake_plan
```

- [`.claude/hooks/check_code_hook.py`](../.claude/hooks/check_code_hook.py): Runs the coding rules after every edit
- [`docs/CODING.md`](CODING.md): What a program may take from the computer, and the check behind each rule
- [`docs/system/16_RELEASES.md`](system/16_RELEASES.md): A released tool never changes, a new one takes its place
- [`docs/system/21_TEST_LAB.md`](system/21_TEST_LAB.md): How a tool is asked for, built, tested and released
- [`work/_candidates/window_share`](../work/_candidates/window_share): A small tool with its card and its test, waiting to be released
- [`work/_candidates/bake_plan`](../work/_candidates/bake_plan): The same for a bakery: tomorrow's baking plan
- [`released/TestLab/doc_check`](../released/TestLab/doc_check): Checks that the papers of a tool are complete
- [`testlab/PROCEDURE_TOOL_V1.md`](../testlab/PROCEDURE_TOOL_V1.md): How a tool is built, step by step
- [`testlab/QUEUE.toml`](../testlab/QUEUE.toml): The tools asked for, in order
- [`testlab/tools`](../testlab/tools): Tools that are being built
- [`tools/building/check_code.py`](../tools/building/check_code.py): Refuses code that breaks the coding rules
- [`tools/building/release.py`](../tools/building/release.py): Copies a tested tool into a folder that never changes again
- [`tools/cards`](../tools/cards): One card for each program: what it does, how to call it, when it stops
- [`tools/building/check_released.py`](../tools/building/check_released.py): No released tool has changed or gone, and every study names an exact version
- [`tools/building/check_trace.py`](../tools/building/check_trace.py): Every requirement of a tool is proved by a passing test
- [`tools/building/tool_audit.py`](../tools/building/tool_audit.py): How the crew used its tools: what failed, what was tried again in the same words, what flooded the screen
- [`tools/tests/run_tests.py`](../tools/tests/run_tests.py): The crew's own tests: planted mistakes whose right answer is known
- [`docs/LAB_TOOLS.md`](LAB_TOOLS.md): Every tool of the lab in one line: what it does, and where it is
- [`tools/building/try_released.py`](../tools/building/try_released.py): Lets the released tools that need nothing from the lab show on your computer that they work
- [`released/RUNS_ANYWHERE.toml`](../released/RUNS_ANYWHERE.toml): Which tools those are, and how each one is tested
- [`docs/BUILDING_TOOLS.md`](BUILDING_TOOLS.md): How a tool is built here: what it must do, what could go wrong, tests before code, and a check by somebody who did not build it
- [`released/TestLab/gate`](../released/TestLab/gate): Nothing passes until every check it needs has a stamped pass
- [`testlab/keeper`](../testlab/keeper): The program that holds the steps of building a tool
- [`testlab/templates`](../testlab/templates): The empty forms to ask for a tool, a review or a change
- [`tools/tests/run_here.py`](../tools/tests/run_here.py): The same test part by part, as far as it runs on your computer. What a part waits for, it names
- [`firm/abilities/skills/build-an-ability`](../firm/abilities/skills/build-an-ability): The guide that builds an ability with you: eight questions, and an exam with mistakes made on purpose
- [`book_runs/run.py`](../book_runs/run.py): Runs one experiment, or all of them, and holds what comes out against what the book says

<a id="chapter-9"></a>

### ● 9. Programs

The agent gets a program that holds the steps, and one settings page.

**See it.** On the morning of 8 December one program ran away with 25 gigabytes. Here is that morning once more, and what a keeper does about it in the second minute. The command shows it in 7 seconds. You can also read [`docs/procedures/TIDY_PROCEDURES.md`](procedures/TIDY_PROCEDURES.md).

```sh
python3 tools/bad_nights.py tidy C18
```

- [`team.toml`](../team.toml): The one settings page of the project
- [`docs/procedures`](procedures): The steps of each member's work, in order
- [`testlab/k`](../testlab/k): The one command a builder and a tester use
- [`testlab/keeper`](../testlab/keeper): The program that holds the steps of building a tool
- [`tools/crew/conductor.py`](../tools/crew/conductor.py): Starts the planned work by the clock, once, and stops when in doubt
- [`tools/crew/crew_lists.py`](../tools/crew/crew_lists.py): What each planned job has to do tonight
- [`tools/crew/team.py`](../tools/crew/team.py): Reads the settings page for every other program
- [`tools/proc/proc_keeper.py`](../tools/proc/proc_keeper.py): Checks that each member did every step of its work, on time
- [`firm/abilities/keeper`](../firm/abilities/keeper): That keeper: it leads an agent through the steps, and looks at everything the agent leaves behind
- [`ops/LIMITS.toml`](../ops/LIMITS.toml): The owner's limits, which no agent can change
- [`ops/running`](../ops/running): What the example lab runs every night, as files: the times, the settings, the versions, and who may write where
- [`firm/abilities`](../firm/abilities): The ability builder: a program that counts, a page that says when a step is right, and a keeper that lets nobody jump over one

<a id="chapter-10"></a>

### ● 10. The skeptic and the referee

The agent gets a line written down before the work begins.

**See it.** Somebody else counts a finished study again and says no four times, because of a hundredth of a percent. And that is right. The command shows it in 9 seconds. You can also read [`prompts/start_skeptic.md`](../prompts/start_skeptic.md).

```sh
python3 tools/try_market.py ../count_again && cd ../count_again && python3 tools/recount.py work/world-question
```

- [`testlab/PROCEDURE_REVIEW_V1.md`](../testlab/PROCEDURE_REVIEW_V1.md): How finished code is reviewed
- [`tools/crew/desk.py`](../tools/crew/desk.py): The writer and the checker take turns until nothing is open
- [`tools/crew/run_skeptic.sh`](../tools/crew/run_skeptic.sh): Starts the outside reviewer, an AI from another maker
- [`tools/research/referee.py`](../tools/research/referee.py): Judges a proposal on months the study never saw
- [`tools/research/check_thread.py`](../tools/research/check_thread.py): The talk between writer and checker, and what is still open
- [`tools/research/recount.py`](../tools/research/recount.py): Runs every saved command of a study again and compares each number
- [`firm/problems`](../firm/problems): Six problems that keep trading and investing firms busy for days, each solved from the beginning to the end, and how to do it with your own files
- [`firm/problems/demo.py`](../firm/problems/demo.py): Shows each of the six, with a mistake on purpose, and the broker's month once more as two real systems would write it
- [`firm/abilities/ready/argue-against`](../firm/abilities/ready/argue-against): The ability to look for the strongest reasons why an idea is wrong
- [`firm/abilities/agents/second-reader.md`](../firm/abilities/agents/second-reader.md): The agent that looks a second time, and does not know what the first one found
- [`strategy_guide/agents`](../strategy_guide/agents): One agent counts again with its own code, another looks only for what could be wrong
- [`book_runs`](../book_runs): The small experiments behind the numbers of the book: 78 programs that anybody can run again, on prices that cost nothing
- [`book_runs/run.py`](../book_runs/run.py): Runs one experiment, or all of them, and holds what comes out against what the book says
- [`prompts/start_nitpick.md`](../prompts/start_nitpick.md): The first message to the one who checks the work of last night
- [`prompts/start_nitpick_review.md`](../prompts/start_nitpick_review.md): The same for a longer review: every finding is one line in a thread, and only the finder closes it
- [`prompts/start_tally.md`](../prompts/start_tally.md): The first message to the one who counts every number of a report again
- [`prompts/start_skeptic.md`](../prompts/start_skeptic.md): The first message to the reviewer from outside, with the two classes of findings
- [`prompts/start_doc_desk.md`](../prompts/start_doc_desk.md): The first message to the one who does a study while the checker sits at the same desk and answers in a thread
- [`released/TestLab/passline_ledger`](../released/TestLab/passline_ledger): Stamps the pass line before the first run, and counts every try
- [`tools/research/final_test.py`](../tools/research/final_test.py): The one run on the months nobody has seen
- [`crew`](../crew): How the crew fits together, and the page of the outside reviewer
- [`prompts/start_nitpick_question.md`](../prompts/start_nitpick_question.md): The first message to the one who reads a new question cold and looks for words with two meanings
- [`tools/tests/skeptic_lock_tests.sh`](../tools/tests/skeptic_lock_tests.sh): Does the lock around the outside reviewer hold?
- [`firm/problems/reports`](../firm/problems/reports): Three hundred made-up company reports, and an AI that makes as many mistakes as the best ones do
- [`firm/abilities/ready/read-a-report`](../firm/abilities/ready/read-a-report): The ability to take numbers out of a company report, each with its sentence, while another agent reads it again
- [`docs/BUILDING_TOOLS.md`](BUILDING_TOOLS.md): How a tool is built here: what it must do, what could go wrong, tests before code, and a check by somebody who did not build it

<a id="chapter-11"></a>

### ● 11. Testing the crew

The agent gets jobs with known answers.

**See it.** In every part of the lab's big test somebody has planted mistakes whose right answer is known. Here are two parts of more than a hundred. The command shows it in 24 seconds. You can also read [`docs/TESTING_LESSONS.md`](TESTING_LESSONS.md).

```sh
python3 tools/tests/run_here.py KG1 IB1
```

- [`released/TestLab/blind_sheet`](../released/TestLab/blind_sheet): Draws cases to be judged by hand, with the tool's answer hidden
- [`released/TestLab/planted_errors`](../released/TestLab/planted_errors): Plants mistakes in a table to see whether a check finds them
- [`tools/archie/drill_archie.py`](../tools/archie/drill_archie.py): Planted cases for the program that collects the lessons
- [`tools/archie/drill_pages.py`](../tools/archie/drill_pages.py): Planted cases for the weekly clean-up
- [`tools/archie/drill_where.py`](../tools/archie/drill_where.py): Planted cases for the program that shows the lessons
- [`tools/crew/canary.py`](../tools/crew/canary.py): Two small jobs with known answers, run at night
- [`tools/crew/session_record.py`](../tools/crew/session_record.py): Counts from the records what an agent really did
- [`tools/proc/proc_drill.py`](../tools/proc/proc_drill.py): Planted mistakes for the keeper of the nightly build
- [`tools/proc/proc_drill_crew.py`](../tools/proc/proc_drill_crew.py): Planted mistakes for the keepers of the other members
- [`tools/proc/proc_drill_maestro.py`](../tools/proc/proc_drill_maestro.py): Planted mistakes for the keeper of the morning report
- [`tools/proc/proc_drill_tidy.py`](../tools/proc/proc_drill_tidy.py): Planted mistakes for the keeper of the disks
- [`tools/tests/run_here.py`](../tools/tests/run_here.py): The same test part by part, as far as it runs on your computer. What a part waits for, it names
- [`tools/tests/HERE.tsv`](../tools/tests/HERE.tsv): What has to come out on a fresh download, part by part
- [`firm/tests`](../firm/tests): Plays the made-up firm with all 53 ways to cheat, and types a whole first evening into a real terminal
- [`starter/tests/test_kit.py`](../starter/tests/test_kit.py): Tries the whole kit on your computer, with no AI and no cost
- [`.github/workflows/checks.yml`](../.github/workflows/checks.yml): What GitHub's own computers check at every change, and once a week even if nothing has changed
- [`tools/crew/bad_nights.py`](../tools/crew/bad_nights.py): Plays every bad night that a keeper has to pass, 92 of them, on any computer and with no AI
- [`tools/canary`](../tools/canary): The four small jobs that are always the same: a sum, a notice, and a page that tries to give the reader an order
- [`docs/TESTING_LESSONS.md`](TESTING_LESSONS.md): Lessons about testing
- [`released/TestLab/layer0_selftest_events`](../released/TestLab/layer0_selftest_events): A repair: a test waits for the event it is about, not for a number of seconds
- [`tools/tests/run_tests.py`](../tools/tests/run_tests.py): The crew's own tests: planted mistakes whose right answer is known
- [`tools/building/try_released.py`](../tools/building/try_released.py): Lets the released tools that need nothing from the lab show on your computer that they work
- [`tools/evals`](../tools/evals): The exam of an ability: the same small job with it and without it, three times each. Seven exams so far: three abilities were written, and none of them was better than the run without it

<a id="chapter-12"></a>

### ● 12. Learnings

The agent gets lessons that passed a test, and when each one applies.

**See it.** An agent is about to trust a clock. What has this lab learned about clocks? Two lessons come back, and each says what it rests on. The command shows it at once. You can also read [`lessons/LESSONS.tsv`](../lessons/LESSONS.tsv).

```sh
python3 tools/lessons.py find clock
```

- [`docs/CODING_LESSONS.md`](CODING_LESSONS.md): Lessons about writing programs
- [`docs/DISK_LESSONS.md`](DISK_LESSONS.md): Lessons about disks and storage
- [`docs/NIGHTLY_LESSONS.md`](NIGHTLY_LESSONS.md): Lessons about the nightly build
- [`docs/RESEARCH_LESSONS.md`](RESEARCH_LESSONS.md): What a result must never do
- [`docs/TESTING_LESSONS.md`](TESTING_LESSONS.md): Lessons about testing
- [`docs/system/07_LEARNING_LOOP.md`](system/07_LEARNING_LOOP.md): How a mistake becomes a lesson the next agent is shown
- [`lessons/LESSONS.md`](../lessons/LESSONS.md): The register of lessons
- [`lessons/LESSONS.tsv`](../lessons/LESSONS.tsv): All 369 lessons of our lab in one table: what to do, what it rests on, at which step it is shown, and whether it is proven
- [`released/Learning_Loop/learning_loop`](../released/Learning_Loop/learning_loop): The lab's own learning loop: its roles, rules and prompts, how each part was tried, and what was never proven
- [`tools/archie/curate_check.py`](../tools/archie/curate_check.py): The tests a lesson must pass before it is filed
- [`tools/archie/finish.py`](../tools/archie/finish.py): A fresh agent judges the night's lessons, never the one who wrote them
- [`tools/archie/pages.py`](../tools/archie/pages.py): Once a week: joins repeats and takes out what is wrong or out of date
- [`tools/archie/sweep.py`](../tools/archie/sweep.py): Reads every agent's notebook at night and collects what it learned
- [`tools/crew/lessons.py`](../tools/crew/lessons.py): Files the lessons of a study and briefs the next one
- [`tools/research/check_close.py`](../tools/research/check_close.py): A study closes only with its lessons and their evidence
- [`docs/trials`](trials): Sixteen lessons that wait for their trial: what is measured, and how much better is better, written down before the first run
- [`.claude/agent-memory`](../.claude/agent-memory): A notebook for each agent; here they are empty, the real ones stay at home
- [`docs/LIVE_LESSONS.md`](LIVE_LESSONS.md): What went wrong with the live services, and what stops it now
- [`released/Learning_Loop/add_row`](../released/Learning_Loop/add_row): Writes a lesson, a result or a try as one checked line, finds what was tried before, and proves that a lesson's check really fires
- [`tools/research/known.py`](../tools/research/known.py): What many tries together tell: a guess, supported, confirmed or refuted. A program counts it by bars written beforehand, and makes the page that is read before the next try
- [`starter/examples/what_sells`](../starter/examples/what_sells): Six ideas about what sells umbrellas, command by command: which one is confirmed, which only looked true, and the same in 50 made-up towns where the truth is known

<a id="chapter-13"></a>

### ● 13. Abilities

The agent gets one box for each kind of work.

**See it.** Three abilities had to show in an exam that an agent works better with them than without them. None of them did, so none was taken in. Read [`tools/evals/RESULTS.md`](../tools/evals/RESULTS.md).

- [`.claude/skills/find-ideas`](../.claude/skills/find-ideas): The ability to find ideas and write each one as a card before any result
- [`firm/skills/run-the-desk`](../firm/skills/run-the-desk): The ability to work at the desk for an evening
- [`firm/abilities`](../firm/abilities): The ability builder: a program that counts, a page that says when a step is right, and a keeper that lets nobody jump over one
- [`firm/abilities/keeper/many.py`](../firm/abilities/keeper/many.py): Does one ability for a whole pile of files in one night: an agent of its own for each, one table in the morning, and a list of questions for a person
- [`firm/abilities/skills/build-an-ability`](../firm/abilities/skills/build-an-ability): The guide that builds an ability with you: eight questions, and an exam with mistakes made on purpose
- [`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json): Four plugins for Claude Code: the desk for a firm, the ability builder, the starter kit and the strategy guide
- [`docs/ANSWERS.md`](ANSWERS.md): The 89 questions at the end of the parts of the book, each with its answer
- [`released/Skills`](../released/Skills): Eleven abilities the lab works with, each with the sign that tells an agent to open it
- [`tools/evals`](../tools/evals): The exam of an ability: the same small job with it and without it, three times each. Seven exams so far: three abilities were written, and none of them was better than the run without it
- [`tools/evals/run_arm.py`](../tools/evals/run_arm.py): Runs one side of an exam: makes the small world, starts the agent, marks the answer

## Part 2 The whole system

<a id="chapter-14"></a>

### ● 14. The full picture

The agent gets the fifteen questions every agent has, and where each one is answered.

**See it.** Fifteen questions that an agent has on its first evening, and where our lab answers each of them. The command shows it at once. You can also read [`docs/AGENT_NEEDS.tsv`](AGENT_NEEDS.tsv).

```sh
python3 tools/agent_needs.py
```

- [`tools/crew/agent_needs.py`](../tools/crew/agent_needs.py): Checks that every one of the fifteen questions has an answer, and that the answer is there
- [`docs/AGENT_NEEDS.tsv`](AGENT_NEEDS.tsv): The fifteen questions every agent has, and where this lab answers each one
- [`book_runs/ch14`](../book_runs/ch14): Two small runs to repeat. The first: "On how many days did Bitcoin fall by more than five in a hundred?" Why did two good answers to this question differ?
- [`prompts/start_doc.md`](../prompts/start_doc.md): The first message to the one who does a study: read, say back where you are, count the last result again, do one thing
- [`docs/system/00_WHAT_IT_IS.md`](system/00_WHAT_IT_IS.md): What the system is, on a few pages
- [`firm/begin/trading/agents`](../firm/begin/trading/agents): One page for each of the five agents of the desk: its job, what it may touch, and when it stops
- [`starter/GUIDE.md`](../starter/GUIDE.md): For your agent: how to fit the kit to your project, step by step
- [`docs/RUNS_ITSELF.md`](RUNS_ITSELF.md): Does it run by itself? Six questions, the answers of our own lab, a program that checks each answer, and what is still missing
- [`prompts/start_doc_desk.md`](../prompts/start_doc_desk.md): The first message to the one who does a study while the checker sits at the same desk and answers in a thread

<a id="chapter-15"></a>

### ● 15. Numbers with a card

The agent gets a card that comes with every number: what it means, and what it must never mean.

**See it.** Ask for a number, and its card tells you what it must never be taken for. 671 of our 691 cards say it already. The command shows it at once. You can also read [`docs/readings/README.md`](readings/README.md).

```sh
python3 tools/search.py funding --in reading
```

- [`docs/system/04_AGENTIC_METRIC_CARDS.md`](system/04_AGENTIC_METRIC_CARDS.md): The card that tells an agent what a number means and must never mean
- [`docs/system/05_MARKET_ANALYSIS_TOOLS.md`](system/05_MARKET_ANALYSIS_TOOLS.md): How the market around a moment is described, in numbers and in words
- [`released/Learning_Loop/receipt_num`](../released/Learning_Loop/receipt_num): Seals a number together with the file it came from, so that anybody can check it later
- [`tools/data/number_card.py`](../tools/data/number_card.py): A number and its card, always together, and whether it is a lot
- [`firm/abilities/ready/read-the-market`](../firm/abilities/ready/read-the-market): The ability to turn numbers into words, measured by each share's own past, and to answer questions with them
- [`docs/readings`](readings): Every number the lab measures: 691 readings, five whole cards, and the empty form
- [`book_runs/ch15`](../book_runs/ch15): Two small runs to repeat. The first: Forty-eight numbers about the last hours. How many different things do they say?
- [`docs/system/03_METRIC_PRODUCTION.md`](system/03_METRIC_PRODUCTION.md): How about 90 small programs make about 4,000 readings a day
- [`released/TestLab/reading_finder`](../released/TestLab/reading_finder): For an idea in plain words: every stored reading that could measure it, and why the others cannot
- [`released/TestLab/reading_lookup`](../released/TestLab/reading_lookup): Finds a reading by its words or by its code, and prints its card

<a id="chapter-16"></a>

### ● 16. The right thing at the right moment

The agent gets the rule that arrives in the second in which it is needed.

**See it.** A tester has come to its third step. Out of 369 lessons it gets five, and not one more. The command shows it at once. You can also read [`lessons/LESSONS.tsv`](../lessons/LESSONS.tsv).

```sh
python3 tools/archie/where.py tester:T3
```

- [`tools/archie/where.py`](../tools/archie/where.py): Shows a lesson at the step where it applies
- [`tools/crew/with_answer.py`](../tools/crew/with_answer.py): A rule or a lesson that comes with the answer of the program it belongs to
- [`book_runs/ch16`](../book_runs/ch16): A small run to repeat: A price has fallen on three days in a row. Is the next day different?
- [`lessons/LESSONS.tsv`](../lessons/LESSONS.tsv): All 369 lessons of our lab in one table: what to do, what it rests on, at which step it is shown, and whether it is proven
- [`tools/crew/agent_needs.py`](../tools/crew/agent_needs.py): Checks that every one of the fifteen questions has an answer, and that the answer is there

<a id="chapter-17"></a>

### ● 17. Where are we?

The agent gets one page for where the job stands, and a program that makes the last result again.

**See it.** Doc has gone home. This is the page from which the next one goes on, and a program looks whether it is whole and up to date. The command shows it at once. You can also read [`work/world-question/PROGRESS.md`](../work/world-question/PROGRESS.md).

```sh
python3 tools/check_progress.py work/world-question
```

- [`prompts`](../prompts): The first message each member gets
- [`released/Learning_Loop/ops_jobs`](../released/Learning_Loop/ops_jobs): The jobs a run asked for: the next free number, the rows of the list, and whether list and jobs agree
- [`tools/handover.py`](../tools/handover.py): Hands the whole crew over without losing where it stood
- [`tools/research/check_progress.py`](../tools/research/check_progress.py): Is the state page up to date, and did nobody remove anything from it?
- [`tools/crew/job_state.py`](../tools/crew/job_state.py): Makes the last result again before a run, counts what is missing after it, and stops a job that goes nowhere
- [`work/world-question/PROGRESS.md`](../work/world-question/PROGRESS.md): The page from which the next one goes on when the agent has gone home
- [`tools/crew/member_home.py`](../tools/crew/member_home.py): One page for each member: who it is, its tasks, its abilities
- [`work/_template`](../work/_template): The empty forms of a study: question, plan, state page, report, close
- [`strategy_guide/parts/map.py`](../strategy_guide/parts/map.py): Where each question stands, written from the evidence and never by hand
- [`prompts/start_doc.md`](../prompts/start_doc.md): The first message to the one who does a study: read, say back where you are, count the last result again, do one thing

<a id="chapter-18"></a>

### ● 18. Are we getting closer?

The agent gets a yardstick that a program counts, and a run that does not start when nothing moves.

**See it.** Six ideas about what sells umbrellas, tried in fifty made-up towns. One of them looks true in all fifty, and in the end it is confirmed in none. The command shows it in 7 seconds. You can also read [`starter/examples/what_sells/README.md`](../starter/examples/what_sells/README.md).

```sh
python3 starter/examples/what_sells/play.py towns 50
```

- [`released/TestLab/repair_wait_met`](../released/TestLab/repair_wait_met): A repair waits for a tool: is the tool out now? Said on the day it happens
- [`tools/crew/learning_check.py`](../tools/crew/learning_check.py): Did the evening leave behind what it should have learned?
- [`tools/models/gold.py`](../tools/models/gold.py): What the crew claimed beside what is true, where no agent can look
- [`tools/models/run_gold.sh`](../tools/models/run_gold.sh): Starts an AI from another maker as the judge, under limits
- [`work/_template/YARDSTICK.toml`](../work/_template/YARDSTICK.toml): The form for a job's yardstick: what is still missing, as a number
- [`starter/kit/.claude/skills/next-round`](../starter/kit/.claude/skills/next-round): The ability to play one round of a question that takes many tries, and fifteen questions for the day on which nothing moves
- [`book_runs/ch18`](../book_runs/ch18): A small run to repeat: The answer is a range, and the range is too wide. What makes it narrower: more companies, or more days?
- [`released/Learning_Loop/learning_loop`](../released/Learning_Loop/learning_loop): The lab's own learning loop: its roles, rules and prompts, how each part was tried, and what was never proven
- [`tools/research/known.py`](../tools/research/known.py): What many tries together tell: a guess, supported, confirmed or refuted. A program counts it by bars written beforehand, and makes the page that is read before the next try
- [`tools/research/score.py`](../tools/research/score.py): Scores a forecast, always beside the simple rule it has to beat
- [`tools/crew/job_state.py`](../tools/crew/job_state.py): Makes the last result again before a run, counts what is missing after it, and stops a job that goes nowhere
- [`starter/examples/what_sells`](../starter/examples/what_sells): Six ideas about what sells umbrellas, command by command: which one is confirmed, which only looked true, and the same in 50 made-up towns where the truth is known

<a id="chapter-19"></a>

### ● 19. The workbench

The agent gets the whole system on one sheet.

**See it.** One command, and a bakery has the same rules, locks, forms and checks as our lab. The command shows it at once. You can also read [`starter/README.md`](../starter/README.md).

```sh
python3 tools/new_team.py ../bakery --name "Corner Bakery" --goal "Throw away less bread" --subjects NORTH,CENTRE --subject-field shops --subject-word shop
```

- [`team.local.example.toml`](../team.local.example.toml): The page for the folders of your own machine
- [`tools/building/check_setup.py`](../tools/building/check_setup.py): Checks that the setup of the project still follows its rules
- [`tools/crew/machine_paths.py`](../tools/crew/machine_paths.py): Keeps the folders of this machine in one private page
- [`tools/crew/new_team.py`](../tools/crew/new_team.py): Starts a new project from this template
- [`tools/crew/scratch_check.py`](../tools/crew/scratch_check.py): Finds what a run left lying around
- [`tools/data/check_drift.py`](../tools/data/check_drift.py): Where a project has moved away from the template
- [`starter`](../starter): The starter kit: every part of this lab that has nothing to do with trading, for any project
- [`starter/import_piece.py`](../starter/import_piece.py): Takes one piece of the kit into a project that is there already, and changes nothing in it
- [`tools/crew/new_bench.py`](../tools/crew/new_bench.py): A separate copy of the project for one study
- [`tools/crew/team_design.py`](../tools/crew/team_design.py): Designs the crew from ten answers of the owner
- [`tools/crew/fence.py`](../tools/crew/fence.py): Runs one command with no internet, one folder to write in, and none of the owner's passwords
- [`starter/GUIDE.md`](../starter/GUIDE.md): For your agent: how to fit the kit to your project, step by step
- [`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json): Four plugins for Claude Code: the desk for a firm, the ability builder, the starter kit and the strategy guide
- [`docs/TRY_IT.md`](TRY_IT.md): Ten things to try on your own computer, with no AI, no market data and no cost

<a id="chapter-20"></a>

### ● 20. The crew

The agent gets a page with eleven lines about itself, and something that keeps each of them.

**See it.** Fifteen jobs. Which of them must never be in one hand, and how few agents would be enough? The command shows it at once. You can also read [`crew/WHO.toml`](../crew/WHO.toml). It stands on [our website](https://kurokolab.com/crew/) too, as it is right now.

```sh
python3 tools/who.py smallest
```

- [`tools/crew/who.py`](../tools/crew/who.py): Who is in the crew, and why? Eleven lines for each agent, what keeps each line, how few would do, and the keys of those who have left
- [`crew/WHO.toml`](../crew/WHO.toml): Our own crew on one page, a first draft: 15 agents and 15 copies, why each of them is there, and what keeps each of their lines
- [`starter/kit/crew/WHO.toml`](../starter/kit/crew/WHO.toml): The page of the starting crew: the jobs, the pairs that must never be in one hand, and eleven lines for each agent
- [`.claude/agents`](../.claude/agents): One page for each role: what it owns, what it may write, when it stops
- [`docs/system/08_CREW.md`](system/08_CREW.md): Who owns what every day, and who is only called for a job
- [`tools/crew/member_home.py`](../tools/crew/member_home.py): One page for each member: who it is, its tasks, its abilities
- [`tools/crew/team_design.py`](../tools/crew/team_design.py): Designs the crew from ten answers of the owner
- [`crew`](../crew): How the crew fits together, and the page of the outside reviewer
- [`firm/begin/trading/agents`](../firm/begin/trading/agents): One page for each of the five agents of the desk: its job, what it may touch, and when it stops
- [`book_runs/ch20`](../book_runs/ch20): A small run to repeat: Nine jobs. How few agents could do them, when some jobs must never be in one hand?
- [`prompts/start_labowner.md`](../prompts/start_labowner.md): The first message to the one who builds and tests the tools of all the others
- [`starter`](../starter): The starter kit: every part of this lab that has nothing to do with trading, for any project

<a id="chapter-21"></a>

### ● 21. Who has the keys?

The agent gets the keys it needs and no others, and a slip for whatever it needs from another desk.

**See it.** An agent wants its owner to choose between two tables. The door says no: decide it yourself, and say what you did. The command shows it at once. You can also read [`docs/system/22_MESSAGING.md`](system/22_MESSAGING.md).

```sh
echo "Which of the two tables should I take?" | python3 tools/owner_ask_check.py text -
```

- [`docs/system/22_MESSAGING.md`](system/22_MESSAGING.md): How the crew talks
- [`tools/crew/owner_ask_check.py`](../tools/crew/owner_ask_check.py): The owner's door: of all the questions that the agents have, only those about money, live trading or safety go through
- [`tools/crew/board.py`](../tools/crew/board.py): The board: who works on what, and what needs the owner
- [`tools/crew/inbox.py`](../tools/crew/inbox.py): Messages between members, and the tick that wakes the right one
- [`firm/parts/keys.py`](../firm/parts/keys.py): The signatures of people: a key for each of them, and a passphrase that no agent ever sees
- [`tools/tests/test_owner_ask_check.py`](../tools/tests/test_owner_ask_check.py): Fifteen questions that must not reach the owner, and eight sentences that may
- [`.claude/agents`](../.claude/agents): One page for each role: what it owns, what it may write, when it stops
- [`AGENTS.md`](../AGENTS.md): The rules every agent reads first
- [`firm`](../firm): A desk for a trading or investing firm that works with agents: who may do what, how an idea earns its money, which limits hold, and who signs
- [`firm/begin/trading/DESK.toml`](../firm/begin/trading/DESK.toml): The page of rules to begin with, for a firm that trades: the limits of every order, and what each agent may do
- [`firm/begin/investing/DESK.toml`](../firm/begin/investing/DESK.toml): The same page for a firm that owns a few companies for months or years
- [`firm/hooks/people_sign.py`](../firm/hooks/people_sign.py): Keeps an agent from typing the command with which people sign
- [`docs/ANSWERS.md`](ANSWERS.md): The 89 questions at the end of the parts of the book, each with its answer

## Part 3 When it must not fail

<a id="chapter-22"></a>

### ● 22. A safe workshop

The agent gets keys, locks, and nobody who says yes to strangers.

**See it.** Every agent knocks at every locked door. That makes about seven thousand knocks, and a program writes down who said no. The command shows it in 2 minutes. You can also read [`docs/DOORS.toml`](DOORS.toml).

```sh
python3 tools/knock.py
```

- [`tools/crew/knock.py`](../tools/crew/knock.py): Knocks at every locked door of a project, once for each agent, and says who refused. Then it takes each lock off on paper: does anybody notice?
- [`docs/DOORS.toml`](DOORS.toml): The locked doors of our own lab, a first draft: 25 that have to stay shut, 5 that have to be open, for whom, and which locks each of them has
- [`starter/kit/docs/DOORS.toml`](../starter/kit/docs/DOORS.toml): The page of the doors to begin with: 19 that have to stay shut, and five that have to be open
- [`released/TestLab/public_gate_leak_check`](../released/TestLab/public_gate_leak_check): Asks the public site for every page and looks for anything private in the answers
- [`released/TestLab/tidy_drive_holes`](../released/TestLab/tidy_drive_holes): Does any program still read this folder? It says "unknown" when it could not look everywhere
- [`released/TestLab/tidy_drive_notes_only`](../released/TestLab/tidy_drive_notes_only): After a folder is cleared, only its notes stay
- [`released/TestLab/tidy_drive_paths`](../released/TestLab/tidy_drive_paths): Finds the readers of a folder also when they build its name out of pieces
- [`released/TestLab/tidy_drive_readers_v1_1`](../released/TestLab/tidy_drive_readers_v1_1): A list that only names a folder does not count as its reader
- [`released/TestLab/tidy_drive_receipts`](../released/TestLab/tidy_drive_receipts): Every deletion leaves a small receipt, readable even when the program is stopped half-way
- [`released/TestLab/tidy_drive_release_keep`](../released/TestLab/tidy_drive_release_keep): A list of approved folders can say for each one what must stay
- [`tools/crew/check_publish_clean.py`](../tools/crew/check_publish_clean.py): Nothing is published with a name, a private message or a trading rule in it
- [`tools/tests/test_publish_clean.py`](../tools/tests/test_publish_clean.py): 25 lines that must never go out, and 12 that only look like them
- [`tools/crew/key_check.py`](../tools/crew/key_check.py): Looks for keys and order addresses, which may be nowhere in the lab
- [`.serena/project.yml`](../.serena/project.yml): Holds one connector to the seven tools that only read
- [`tools/crew/mcp_config.py`](../tools/crew/mcp_config.py): Which outside tools each agent may use
- [`tools/crew/new_bench.py`](../tools/crew/new_bench.py): A separate copy of the project for one study
- [`tools/crew/run_lock.py`](../tools/crew/run_lock.py): Only one run at a time for each member
- [`tools/crew/start_agent.sh`](../tools/crew/start_agent.sh): The one door through which an agent starts
- [`tools/disk/read_reach.py`](../tools/disk/read_reach.py): Which folders an agent may read
- [`tools/mcp/notes_server.py`](../tools/mcp/notes_server.py): A small server of our own, to see what a connector may do and to test the lock in front of it
- [`tools/research/scan_text.py`](../tools/research/scan_text.py): Finds text a person cannot see, and orders written to an AI
- [`tools/proc/drill_data/made_up.py`](../tools/proc/drill_data/made_up.py): Gives the real names in recorded process lists and folder lists made-up ones, and looks whether anything changes by it
- [`tools/tests/live_lock_test.sh`](../tools/tests/live_lock_test.sh): An agent tries every listed way out of its fence, and planted secrets show whether one of them is open
- [`tools/tests/skeptic_lock_tests.sh`](../tools/tests/skeptic_lock_tests.sh): Does the lock around the outside reviewer hold?
- [`tools/crew/fence.py`](../tools/crew/fence.py): Runs one command with no internet, one folder to write in, and none of the owner's passwords
- [`.claude/hooks/guard_bash.py`](../.claude/hooks/guard_bash.py): Blocks a command that would change or read the owner's files
- [`.claude/hooks/guard_paths.py`](../.claude/hooks/guard_paths.py): Blocks every file an agent may not touch
- [`released/UI/UI_CHAT`](../released/UI/UI_CHAT): A chat over the lab's data that can only read, with a guard at the door and one on every step
- [`firm/parts/keys.py`](../firm/parts/keys.py): The signatures of people: a key for each of them, and a passphrase that no agent ever sees
- [`docs/WATCH_LIST.md`](WATCH_LIST.md): Forty rules, and what holds each of them: a lock, a program, or only words. Where only words hold a rule, you look yourself

<a id="chapter-23"></a>

### ● 23. When it must not fail

The agent gets what must never happen, and two different doors in front of it.

**See it.** Somebody presses the big button at a flower stall. Everybody says that they stand still, and a program looks whether that is true. The command shows it in 16 seconds. You can also read [`starter/examples/big_button/README.md`](../starter/examples/big_button/README.md).

```sh
python3 starter/examples/big_button/play.py
```

- [`tools/crew/big_button.py`](../tools/crew/big_button.py): The big button: stops everything at the same moment, from outside, and then looks whether it really stands still. What stands on no list, it names
- [`.claude/hooks/halt.sh`](../.claude/hooks/halt.sh): The big button inside every agent: while it is pressed, its next step is refused and its turn ends
- [`docs/BUTTON.toml`](BUTTON.toml): What stands still in our own lab when somebody presses the big button, what goes on, and why: a first draft
- [`starter/kit/docs/BUTTON.toml`](../starter/kit/docs/BUTTON.toml): The page of the big button to begin with, and where you go with your own hand when it is broken too
- [`starter/examples/big_button`](../starter/examples/big_button): A flower stall, and somebody has to stop everything: an agent that says "Stopped" and goes on, a newsletter that comes back, two things that nobody had named
- [`ops/LIMITS.toml`](../ops/LIMITS.toml): The owner's limits, which no agent can change
- [`released/TestLab/gate`](../released/TestLab/gate): Nothing passes until every check it needs has a stamped pass
- [`released/TestLab/mac_watchdog`](../released/TestLab/mac_watchdog): A second computer asks every 30 seconds whether the first one still works
- [`tools/crew/limits.py`](../tools/crew/limits.py): Refuses an order that passes the owner's limits
- [`docs/KNOWN_RISKS.md`](KNOWN_RISKS.md): What our own checks do not catch: about 70 lines, each with an example, what stands behind it, and what would make it urgent
- [`tools/building/check_trace.py`](../tools/building/check_trace.py): Every requirement of a tool is proved by a passing test
- [`firm/example/cheats.py`](../firm/example/cheats.py): 53 ways to get around the rules of the desk, and what it says to each of them
- [`docs/RUNS_ITSELF.md`](RUNS_ITSELF.md): Does it run by itself? Six questions, the answers of our own lab, a program that checks each answer, and what is still missing

<a id="chapter-24"></a>

### ● 24. When it must be in time

The agent gets how long an answer is good for.

**See it.** At a quarter past two the AI is used up, and a bakery has three jobs for the night. You see the same night twice: once with a house that has never heard of it, and once with one that waits. The command shows it in 5 seconds. You can also read [`starter/examples/empty_glass/README.md`](../starter/examples/empty_glass/README.md).

```sh
python3 starter/examples/empty_glass/play.py
```

- [`tools/crew/ai_away.py`](../tools/crew/ai_away.py): When the AI is used up or does not answer: nobody is started, nobody has failed, no message is lost, and afterwards one starts after the other
- [`starter/examples/empty_glass`](../starter/examples/empty_glass): One night in a bakery in which the AI is used up, played twice: in the morning 0 of 3 jobs are done, and with the program that waits 3 of 3
- [`docs/system/15_INFRASTRUCTURE.md`](system/15_INFRASTRUCTURE.md): What runs on the machine, and within which limits
- [`released/TestLab/job_slow_check`](../released/TestLab/job_slow_check): Is tonight's job slower than it usually is?
- [`released/TestLab/speed_check`](../released/TestLab/speed_check): Runs small, bigger, bigger, and says how long the full job will take. Made on a Mac: on Linux the memory it reports for a small program is too high
- [`tools/building/run_budget.py`](../tools/building/run_budget.py): Runs a program under a limit of memory and time
- [`tools/run_watchdog.py`](../tools/run_watchdog.py): Stops a job that gets no work done
- [`tools/disk/space_watch.py`](../tools/disk/space_watch.py): Is there still room on the disk? A plain program looks every ten minutes, because an agent can be away
- [`released/TestLab/feed_fill_per_coin`](../released/TestLab/feed_fill_per_coin): The same filling coin by coin, so that it needs far less memory
- [`firm/abilities/keeper/many.py`](../firm/abilities/keeper/many.py): Does one ability for a whole pile of files in one night: an agent of its own for each, one table in the morning, and a list of questions for a person
- [`docs/SPACE.toml`](SPACE.toml): How much room must be left, and who is told

<a id="chapter-25"></a>

### ● 25. Your part, and your first week

The agent gets what only you can say yes to.

**See it.** A finished report about croissants. Is one line in it wrong? Read it the way you would read a report in the morning, and then ask the program. Read [`drills/20261224-01/README.md`](../drills/20261224-01/README.md).

- [`docs/system/18_GOVERNANCE.md`](system/18_GOVERNANCE.md): What only the owner decides
- [`tools/crew/decisions.py`](../tools/crew/decisions.py): Every decision of the owner, and what waits for one
- [`tools/research/publish_report.py`](../tools/research/publish_report.py): Nothing leaves without the owner's yes to exactly this version
- [`firm/docs/FIRST_WEEKS.md`](../firm/docs/FIRST_WEEKS.md): The first weeks with such a desk, day by day, until the first money goes in
- [`firm/docs/THEY_WILL_ASK.md`](../firm/docs/THEY_WILL_ASK.md): The 22 questions that investors and regulators ask a firm about AI today, and where the desk has the answer
- [`firm/skills/set-up-a-desk`](../firm/skills/set-up-a-desk): The guide that sets up a desk with you: eight questions, one page, and the first evening
- [`starter/GUIDE.md`](../starter/GUIDE.md): For your agent: how to fit the kit to your project, step by step
- [`docs/WATCH_LIST.md`](WATCH_LIST.md): Forty rules, and what holds each of them: a lock, a program, or only words. Where only words hold a rule, you look yourself
- [`prompts/start_practice.md`](../prompts/start_practice.md): A message for you to copy: your own agent sets the lab up and lets you practise, with two exercises
- [`tools/crew/big_button.py`](../tools/crew/big_button.py): The big button: stops everything at the same moment, from outside, and then looks whether it really stands still. What stands on no list, it names
- [`docs/CHARTER.toml`](CHARTER.toml): What the crew may study without asking
- [`drills/20261224-01`](../drills/20261224-01): A finished report for you to read: is one line wrong? The answer is sealed until you have given yours
- [`tools/crew/drill.py`](../tools/crew/drill.py): A finished report with one planted mistake for the owner to find
- [`docs/ANSWERS.md`](ANSWERS.md): The 89 questions at the end of the parts of the book, each with its answer
- [`tools/crew/alone.py`](../tools/crew/alone.py): Why may it run alone? A page that the owner signs, and a door that looks at it before anything leaves the house

## Part 4 The data

<a id="chapter-26"></a>

### ● 26. What we are building

The agent gets the map, and what no agent may do.

**See it.** Five things that must never happen, and five programs that can say no. Each of them gets a good case and a bad one. The command shows it in 10 seconds. You can also read [`docs/SHEET.md`](SHEET.md).

```sh
python3 tools/tests/say_no.py
```

- [`tools/building/sheet.py`](../tools/building/sheet.py): The whole house on one sheet. It runs the proof of every room and writes "stands" or "planned" beside it, and it finds every connection that nobody has drawn
- [`docs/SHEET.toml`](SHEET.toml): Our own lab on one sheet, a first draft: ten rooms, what each hands on to the next, and five things that must never happen
- [`docs/SHEET.md`](SHEET.md): The same sheet with its drawing, for people and for agents. The two words on it come from a program
- [`tools/tests/say_no.py`](../tools/tests/say_no.py): Shows the five programs on the back of the sheet a good case and a bad one, and looks whether they say no to the right one
- [`starter/kit/docs/SHEET.toml`](../starter/kit/docs/SHEET.toml): The sheet to begin with: four rooms, most of them planned
- [`README.md`](../README.md): The whole system, chapter by chapter
- [`docs/system/00_WHAT_IT_IS.md`](system/00_WHAT_IT_IS.md): What the system is, on a few pages
- [`book_runs/ch26`](../book_runs/ch26): A small run to repeat: The goal says "make money". Is that a goal? Let a coin decide, every evening.

<a id="chapter-27"></a>

### ● 27. Where it comes from

The agent gets a card for every source.

**See it.** A bakery asks its own files, and does not like the answers: nobody knows this file, this day is mixed, and flour is 25 times as dear as last month. The command shows it at once. You can also read [`starter/examples/whose_numbers/README.md`](../starter/examples/whose_numbers/README.md).

```sh
python3 starter/examples/whose_numbers/play.py
```

- [`tools/data/origin.py`](../tools/data/origin.py): One card for every source: who has written it down, what is missing in it, what we may do with it. It finds files without a card, a day that is mixed from two sources, and a name that means something else now
- [`docs/ORIGIN.toml`](ORIGIN.toml): The cards of our own sources, a first draft: three free ones behind the numbers of the book, and six that come into the lab
- [`starter/kit/docs/ORIGIN.toml`](../starter/kit/docs/ORIGIN.toml): The page of the cards to begin with
- [`starter/examples/whose_numbers`](../starter/examples/whose_numbers): A bakery, and what came in from outside: a file that nobody can explain, a mixed day, and a sack of flour that used to be a kilo
- [`docs/system/02_INFORMATION_RECORDING.md`](system/02_INFORMATION_RECORDING.md): Where the data comes from and how it is recorded
- [`firm/abilities/ready/bring-your-file`](../firm/abilities/ready/bring-your-file): The ability to turn the export of any system into the table that an ability needs, without a guess
- [`book_runs/prices.py`](../book_runs/prices.py): Fetches the free prices, says beforehand how much it will be, and never fetches a file twice
- [`book_runs/ch27`](../book_runs/ch27): Three small runs to repeat. The first: Your list has the coins that are there today. Which ones are missing from it?
- [`docs/readings`](readings): Every number the lab measures: 691 readings, five whole cards, and the empty form
- [`book_runs`](../book_runs): The small experiments behind the numbers of the book: 78 programs that anybody can run again, on prices that cost nothing

<a id="chapter-28"></a>

### ● 28. The recorder

The agent gets a list of holes, each with a name.

**See it.** Many things can happen to a message on its way. A recorder that only writes everything down notices none of them. The command shows it at once. You can also read [`examples/data_hour/README.md`](../examples/data_hour/README.md).

```sh
python3 book_runs/run.py show seven_faults
```

- [`released/Live/feed`](../released/Live/feed): The recorder: every trade and every change of the book, day and night
- [`released/Live/news_class`](../released/Live/news_class): Says which coin a story is about, and what kind of story it is
- [`released/Live/news_feed`](../released/Live/news_feed): Reads 48 free news sources and notes the second each story first appeared
- [`released/TestLab/news_class_v1_6`](../released/TestLab/news_class_v1_6): A repair: a line break inside a story must not break the table
- [`released/recorder`](../released/recorder): A small stand-in for the recorder, so that the example night has something to call; the real one is in released/Live/feed
- [`book_runs/ch28`](../book_runs/ch28): A small run to repeat: Seven things can happen to a message on its way. Which of them does a recorder notice?
- [`examples/data_hour`](../examples/data_hour): One hour of a made-up exchange, played through the lab's real recorder, refill, program for the day and price program, with four faults to look for
- [`docs/system/02_INFORMATION_RECORDING.md`](system/02_INFORMATION_RECORDING.md): Where the data comes from and how it is recorded
- [`released/Daily_Build/feed_day`](../released/Daily_Build/feed_day): Turns the recorder's sealed day into the day files that every other program reads
- [`released/TestLab/volx_dvol_store`](../released/TestLab/volx_dvol_store): A repair: a source that moved is read from its new place

<a id="chapter-29"></a>

### ● 29. Day and night

The agent gets a sign of life: is it quiet, or deaf?

**See it.** You want to be called when it has been quiet for five minutes. A share that is traded 40 times a day calls you 24 times a day for nothing. The command shows it at once. You can also read [`docs/system/15_INFRASTRUCTURE.md`](system/15_INFRASTRUCTURE.md).

```sh
python3 book_runs/run.py show false_calls
```

- [`ops/runner_keeper`](../ops/runner_keeper): Keeps the program that runs the jobs alive
- [`released/Live/live_watch`](../released/Live/live_watch): Asks every minute whether the live data is fresh and complete
- [`released/TestLab/layer0_selftest_events`](../released/TestLab/layer0_selftest_events): A repair: a test waits for the event it is about, not for a number of seconds
- [`released/TestLab/live_job_alarm`](../released/TestLab/live_job_alarm): Is each live job's newest minute in time? If not, an alarm goes to the crew and to the phone
- [`released/TestLab/live_watch_v1_2_6`](../released/TestLab/live_watch_v1_2_6): The same watch, which now also sees a file that is there but half empty
- [`tools/crew/deadman.py`](../tools/crew/deadman.py): Raises an alarm when a job gives no sign of life
- [`tools/crew/heartbeat.py`](../tools/crew/heartbeat.py): Every job leaves a sign when it starts and when it ends
- [`tools/disk/live_ps.py`](../tools/disk/live_ps.py): Which live programs run, since when, and in which edition
- [`book_runs/ch29`](../book_runs/ch29): Two small runs to repeat. The first: You want to be called when it has been quiet for five minutes. How often are you called for nothing?
- [`docs/system/15_INFRASTRUCTURE.md`](system/15_INFRASTRUCTURE.md): What runs on the machine, and within which limits
- [`released/TestLab/mac_watchdog`](../released/TestLab/mac_watchdog): A second computer asks every 30 seconds whether the first one still works
- [`tools/data/night.py`](../tools/data/night.py): The work of every night: each piece whole or not there, a stamp on each finished day, a cord that stops the line

<a id="chapter-30"></a>

### ● 30. Sealing and storing

The agent gets a seal: only finished files may be read.

**See it.** A program that deletes is led to a last copy in all kinds of ways. It has to keep its hands off every time. The command shows it in 4 seconds. You can also read [`docs/MUST_STAY.tsv`](MUST_STAY.tsv).

```sh
python3 tools/tests/tidy/test_no_hold_block.py
```

- [`docs/MUST_STAY.tsv`](MUST_STAY.tsv): What nobody may delete, whoever says yes to it. Without this list the program deletes nothing
- [`released/TestLab/feed_day_move`](../released/TestLab/feed_day_move): Copies a recorded day, proves the copy, and only then frees the space
- [`released/TestLab/data_layouts`](../released/TestLab/data_layouts): Which days of a store have the same shape, and which reader opens them
- [`released/TestLab/feed_cycle_packed_hours`](../released/TestLab/feed_cycle_packed_hours): The recorder's hourly upkeep: a packed hour is not copied a second time
- [`released/TestLab/feed_hour_copy_parts_only`](../released/TestLab/feed_hour_copy_parts_only): Copies an hour of the recorder without the parts that are already stored elsewhere
- [`released/TestLab/ui_live_hist_keep_days`](../released/TestLab/ui_live_hist_keep_days): The screens keep two days of live history, not more
- [`tools/disk/archive.py`](../tools/disk/archive.py): Moves old records to a sealed archive, read back first
- [`tools/disk/test_done.py`](../tools/disk/test_done.py): Marks the folder of a finished test so that it can be cleaned
- [`tools/disk/tidy.py`](../tools/disk/tidy.py): What may be deleted: decided by written rules, done in two steps
- [`tools/disk/tidy_drive.py`](../tools/disk/tidy_drive.py): What grew on the drives, and whom to ask
- [`book_runs/ch30`](../book_runs/ch30): Two small runs to repeat. The first: One character in a day of prices is changed. Who notices when the file is opened?
- [`tools/disk/last_copy.py`](../tools/disk/last_copy.py): Is something in this folder the last copy? Looked up file by file, before anybody deletes it
- [`docs/SPACE.toml`](SPACE.toml): How much room must be left, and who is told
- [`tools/cards/tidy_checker.md`](../tools/cards/tidy_checker.md): How a folder gets its yes before it is deleted early
- [`tools/tests/tidy`](../tools/tests/tidy): Planted disasters for the programs that delete: a last copy, a drive that is unplugged, a folder that must stay
- [`data/README.md`](../data/README.md): What lies in the lab's store, and who may open which folder
- [`released/Live/feed`](../released/Live/feed): The recorder: every trade and every change of the book, day and night
- [`released/TestLab/provenance`](../released/TestLab/provenance): From which files and by which program every file was made
- [`released/TestLab/feed_avail_from_archive`](../released/TestLab/feed_avail_from_archive): When did every recorded hour arrive? Also for hours that are already packed away
- [`released/TestLab/release_name_8digits`](../released/TestLab/release_name_8digits): A repair: old folders are cleaned up again after the job numbers grew longer
- [`released/TestLab/tidy_drive_holes`](../released/TestLab/tidy_drive_holes): Does any program still read this folder? It says "unknown" when it could not look everywhere
- [`released/TestLab/tidy_drive_notes_only`](../released/TestLab/tidy_drive_notes_only): After a folder is cleared, only its notes stay
- [`released/TestLab/tidy_drive_paths`](../released/TestLab/tidy_drive_paths): Finds the readers of a folder also when they build its name out of pieces
- [`released/TestLab/tidy_drive_readers_v1_1`](../released/TestLab/tidy_drive_readers_v1_1): A list that only names a folder does not count as its reader
- [`released/TestLab/tidy_drive_receipts`](../released/TestLab/tidy_drive_receipts): Every deletion leaves a small receipt, readable even when the program is stopped half-way
- [`released/TestLab/tidy_drive_release_keep`](../released/TestLab/tidy_drive_release_keep): A list of approved folders can say for each one what must stay
- [`tools/disk/space_watch.py`](../tools/disk/space_watch.py): Is there still room on the disk? A plain program looks every ten minutes, because an agent can be away

<a id="chapter-31"></a>

### ● 31. Is anything missing?

The agent gets a label on every day: complete, or what is missing.

**See it.** Five nights on an egg farm: a file that is only half written, a day that waits for its last piece, and a mistake that is found later. The command shows it in 29 seconds. You can also read [`starter/examples/egg_farm/README.md`](../starter/examples/egg_farm/README.md).

```sh
python3 tools/run_page.py starter/examples/egg_farm/README.md
```

- [`released/Live/feed_refill`](../released/Live/feed_refill): Fills the holes the recorder left, from the exchange's own daily files
- [`released/TestLab/btc_catch_rate`](../released/TestLab/btc_catch_rate): How many of the exchange's trades did we really catch?
- [`released/TestLab/line_census`](../released/TestLab/line_census): Counts the lines at the source and the lines that arrived
- [`released/TestLab/midnight_gap_check`](../released/TestLab/midnight_gap_check): Does the day begin with a hole at midnight?
- [`released/TestLab/part_census`](../released/TestLab/part_census): Is every part of a day there, and of its usual size?
- [`released/TestLab/row_count`](../released/TestLab/row_count): Counts the rows for every value of a column
- [`released/TestLab/build_fill_step`](../released/TestLab/build_fill_step): A step of the night: fill the recorder's holes first, build the day after it
- [`released/TestLab/cache_every_coin_zip`](../released/TestLab/cache_every_coin_zip): Has every coin its trade file of the day from the exchange? Fetches what is missing and checks its sum
- [`released/TestLab/feed_fill_before_build_v1_1`](../released/TestLab/feed_fill_before_build_v1_1): A trade that came late because the line was slow counts like one that came in time
- [`released/TestLab/feed_fill_per_coin`](../released/TestLab/feed_fill_per_coin): The same filling coin by coin, so that it needs far less memory
- [`released/TestLab/feedbook_depth5_gaps`](../released/TestLab/feedbook_depth5_gaps): Fills holes in the order book from a second, smaller recording, and marks what was filled
- [`released/TestLab/hl_book_merge`](../released/TestLab/hl_book_merge): Puts sixteen missing days into the stored order book of the second exchange
- [`released/TestLab/metrics_complete_check`](../released/TestLab/metrics_complete_check): Is every reading there for every minute, and does every empty cell say why?
- [`released/TestLab/row_count_print`](../released/TestLab/row_count_print): The same counts, printed on the screen
- [`firm/abilities/ready/match-the-broker`](../firm/abilities/ready/match-the-broker): The ability to put your book and the broker's statement together, and to prove the reason of every difference
- [`firm/abilities/ready/check-prices`](../firm/abilities/ready/check-prices): The ability to find what is strange in new prices, measured by each share's own past
- [`book_runs/ch31`](../book_runs/ch31): Three small runs to repeat. The first: A free file with 505 American companies, one line a day. Which lines are not there?
- [`released/Daily_Build/downloads`](../released/Daily_Build/downloads): Which raw files of the day are missing on the drives, then their download
- [`tools/data/night.py`](../tools/data/night.py): The work of every night: each piece whole or not there, a stamp on each finished day, a cord that stops the line
- [`starter/examples/egg_farm`](../starter/examples/egg_farm): Five nights on an egg farm, command by command: a half-written file, a day that waits, a mistake found later, 40 power cuts
- [`examples/data_hour`](../examples/data_hour): One hour of a made-up exchange, played through the lab's real recorder, refill, program for the day and price program, with four faults to look for

<a id="chapter-32"></a>

### ● 32. Time

The agent gets "known since" on every number.

**See it.** A rule that is worth nothing is right in 50 of 100 cases. Read its numbers one minute too late, tell nobody, and it is right in 78. The command shows it at once. You can also read [`docs/system/10_TRUTHFULNESS.md`](system/10_TRUTHFULNESS.md).

```sh
python3 book_runs/run.py show how_late
```

- [`docs/system/10_TRUTHFULNESS.md`](system/10_TRUTHFULNESS.md): How a wrong number is kept out of a report
- [`released/TestLab/context_place_fix`](../released/TestLab/context_place_fix): A repair: a window must end at its own minute, never after it
- [`released/TestLab/cutoff`](../released/TestLab/cutoff): Cuts the data at many moments: an answer from before the cut may not change
- [`released/TestLab/news_watch`](../released/TestLab/news_watch): The news we could already have known at one moment
- [`released/TestLab/swings_order_fix`](../released/TestLab/swings_order_fix): A repair: the points of a swing in their right order in time
- [`released/TestLab/yday_high_fix`](../released/TestLab/yday_high_fix): A repair: "yesterday" means the full day before
- [`released/TestLab/feed_avail_from_archive`](../released/TestLab/feed_avail_from_archive): When did every recorded hour arrive? Also for hours that are already packed away
- [`book_runs/ch32`](../book_runs/ch32): Three small runs to repeat. The first: A reading is taken a few seconds too late, and the line in the table does not say so. How clever does the rule look then?
- [`released/TestLab/feed_fill_before_build_v1_1`](../released/TestLab/feed_fill_before_build_v1_1): A trade that came late because the line was slow counts like one that came in time
- [`tools/data/check_readings.py`](../tools/data/check_readings.py): Finds readings that are too good to be true
- [`examples/data_hour`](../examples/data_hour): One hour of a made-up exchange, played through the lab's real recorder, refill, program for the day and price program, with four faults to look for

<a id="chapter-33"></a>

### ● 33. Building each day

The agent gets one stamp: the day is finished.

**See it.** Forty nights, and in every one of them the power goes out. How many half-finished pieces lie on the shelf in the morning? The command shows it in 13 seconds. You can also read [`released/Daily_Build/README.md`](../released/Daily_Build/README.md).

```sh
python3 starter/examples/egg_farm/power_cuts.py 40
```

- [`docs/system/03_METRIC_PRODUCTION.md`](system/03_METRIC_PRODUCTION.md): How about 90 small programs make about 4,000 readings a day
- [`released/Metric_Production/hl_live_day_tool`](../released/Metric_Production/hl_live_day_tool): The readings of the second exchange for one day
- [`released/Metric_Production/intel_day_tool`](../released/Metric_Production/intel_day_tool): What happened in the market on one day, as one table
- [`released/Metric_Production/lab`](../released/Metric_Production/lab): Makes the 47 lab readings of a day again, exactly as the night made them
- [`released/Metric_Production/layer0`](../released/Metric_Production/layer0): The first 38 programs of the nightly build
- [`released/Metric_Production/pct`](../released/Metric_Production/pct): Each reading compared with its own days before
- [`released/Metric_Production/price`](../released/Metric_Production/price): Prices in steps of three seconds
- [`released/Metric_Production/x1_chains`](../released/Metric_Production/x1_chains): The readings built on other readings: costs, volatility, positions, flows
- [`released/TestLab/day_recount`](../released/TestLab/day_recount): Counts a built day again from the raw trades
- [`released/Daily_Build/daily_chain`](../released/Daily_Build/daily_chain): The machinery of the night: every hour it looks which part of the finished day is missing and starts the next job
- [`released/Daily_Build/downloads`](../released/Daily_Build/downloads): Which raw files of the day are missing on the drives, then their download
- [`released/Daily_Build/feed_day`](../released/Daily_Build/feed_day): Turns the recorder's sealed day into the day files that every other program reads
- [`released/Daily_Build/hl_download`](../released/Daily_Build/hl_download): Fetches the day's files of the second exchange from its public store
- [`released/Daily_Build/roster`](../released/Daily_Build/roster): The week's list of coins: who joins and who leaves, by a written rule
- [`released/TestLab/hl_into_lab_days`](../released/TestLab/hl_into_lab_days): Puts the second exchange's parts of the day into the same day folder
- [`released/TestLab/release_name_8digits`](../released/TestLab/release_name_8digits): A repair: old folders are cleaned up again after the job numbers grew longer
- [`released/TestLab/volx_dvol_store`](../released/TestLab/volx_dvol_store): A repair: a source that moved is read from its new place
- [`tools/data/night.py`](../tools/data/night.py): The work of every night: each piece whole or not there, a stamp on each finished day, a cord that stops the line
- [`released/day_files`](../released/day_files): A small stand-in for the program that builds each day; the real one is in released/Daily_Build/feed_day
- [`released/Daily_Build/README.md`](../released/Daily_Build/README.md): How the five tools of the night work together, and what is not here
- [`starter/examples/egg_farm`](../starter/examples/egg_farm): Five nights on an egg farm, command by command: a half-written file, a day that waits, a mistake found later, 40 power cuts
- [`book_runs/ch33`](../book_runs/ch33): A small run to repeat: A thousand nights, and in every one of them the power goes out. How do you bake so that no broken piece is ever sold?
- [`released/TestLab/day_guard`](../released/TestLab/day_guard): Every read of the big table goes through it, and the held-back days stay shut
- [`released/TestLab/build_fill_step`](../released/TestLab/build_fill_step): A step of the night: fill the recorder's holes first, build the day after it
- [`examples/data_hour`](../examples/data_hour): One hour of a made-up exchange, played through the lab's real recorder, refill, program for the day and price program, with four faults to look for

<a id="chapter-34"></a>

### ● 34. Live and history

The agent gets an address on every number.

**See it.** Two programs are written from the same page. One of them counts from the last full hour, and misses 54 of 100 unusual moments. The command shows it at once. You can also read [`released/TestLab/compare/README.md`](../released/TestLab/compare/README.md).

```sh
python3 book_runs/run.py show two_programs
```

- [`released/Live/live_inputs`](../released/Live/live_inputs): Turns the stream into readings every minute
- [`released/Live/live_layer`](../released/Live/live_layer): Makes the readings of the history again, live
- [`released/TestLab/compare`](../released/TestLab/compare): Puts two tables side by side and lists every difference
- [`book_runs/ch34`](../book_runs/ch34): A small run to repeat: Two programs are written from the same page. How often do they disagree?
- [`docs/ANSWERS.md`](ANSWERS.md): The 89 questions at the end of the parts of the book, each with its answer

## Part 5 The research

<a id="chapter-35"></a>

### ● 35. What a good call is

The agent gets the form of a call with how sure it is, and a program that looks up every single one.

**See it.** A hundred evenings at an umbrella stall. Three helpers say beforehand how sure they are, and a program looks up every single call. The command shows it in 27 seconds. You can also read [`starter/examples/umbrella_stall/README.md`](../starter/examples/umbrella_stall/README.md).

```sh
python3 tools/run_page.py starter/examples/umbrella_stall/README.md
```

- [`released/TestLab/predict_check`](../released/TestLab/predict_check): Does this reading say anything about what comes next?
- [`tools/research/calls.py`](../tools/research/calls.py): A call that is written down before it is decided, with how sure it is; a program looks up every single one and holds it against a mug
- [`tools/research/measures.py`](../tools/research/measures.py): The owner's own count, the same one for everybody
- [`tools/research/score.py`](../tools/research/score.py): Scores a forecast, always beside the simple rule it has to beat
- [`tools/research/check_score.py`](../tools/research/check_score.py): Can the best possible forecast pass the mark, and can luck?
- [`released/Lab/scoring_kit`](../released/Lab/scoring_kit): Is this forecast good? Scored by a form that was fixed before the forecast, with 67 planted mistakes of its own
- [`starter/examples/umbrella_stall`](../starter/examples/umbrella_stall): A hundred evenings at an umbrella stall, command by command: three helpers say beforehand how sure they are, and one that shouts loses to a mug
- [`book_runs/ch35`](../book_runs/ch35): Three small runs to repeat. The first: You know that something happens in 53 of 100 cases. What does it cost you to say 90?
- [`tools/research/check_question.py`](../tools/research/check_question.py): Checks the question before any agent works on it
- [`docs/simulator`](simulator): The questions that the crew is given in a practice market, and its first message there
- [`work/world-question`](../work/world-question): A finished study on a made-up market: the question, the plan, four tries, a look into every miss, the report and the proposal

<a id="chapter-36"></a>

### ● 36. A practice market

The agent gets made-up markets whose answer is known.

**See it.** Four made-up markets. In two of them something is hidden, in two there is nothing, and only you know which. The command shows it in 30 seconds. You can also read [`examples/four_markets/README.md`](../examples/four_markets/README.md).

```sh
python3 examples/four_markets/example.py ../four_markets
```

- [`tools/data/make_world.py`](../tools/data/make_world.py): Makes a practice market whose answer only the owner knows
- [`tools/models/simulator.py`](../tools/models/simulator.py): Lets the crew work in practice markets and counts its wrong yes and its missed finds
- [`docs/simulator`](simulator): The questions that the crew is given in a practice market, and its first message there
- [`firm/example/year.py`](../firm/example/year.py): A whole year at a made-up fund: 25 ideas, and how far each of them gets
- [`docs/TRY_IT.md`](TRY_IT.md): Ten things to try on your own computer, with no AI, no market data and no cost
- [`tools/building/try_market.py`](../tools/building/try_market.py): Makes the market of the finished study again on your own computer, so that you can count everything again
- [`strategy_guide/examples/make_prices.py`](../strategy_guide/examples/make_prices.py): Made-up shares with something hidden in them, or with nothing
- [`strategy_guide/tests/RESULTS.md`](../strategy_guide/tests/RESULTS.md): How often the guide is wrong, counted on 360 made-up markets
- [`book_runs/ch36`](../book_runs/ch36): Three small runs to repeat. The first: Every step of this market is thrown with a coin. What is the best pattern that a keen reader finds in it?
- [`examples/README.md`](../examples/README.md): Everything that runs on your own computer, one line each
- [`examples/four_markets`](../examples/four_markets): Four made-up markets whose answer you know: a pattern that is found, one that is only luck, a reading that knew too much, and a pattern that is missed
- [`tools/models/spread.py`](../tools/models/spread.py): One question to several analysts who never see each other: how far apart are their answers?
- [`starter/kit/docs/KNOWN.toml`](../starter/kit/docs/KNOWN.toml): The empty page: what is counted, what it has to beat, how much is worth having, and which part of the cases lies in the locked drawer
- [`book_runs`](../book_runs): The small experiments behind the numbers of the book: 78 programs that anybody can run again, on prices that cost nothing

<a id="chapter-37"></a>

### ● 37. Learning over time

The agent gets every forecast with its date.

**See it.** One number for seven years: right on 54 of 100 days. Year by year it was anything between 48 and 59. The command shows it at once. You can also read [`work/world-question/TRIES.md`](../work/world-question/TRIES.md).

```sh
python3 book_runs/run.py show years
```

- [`docs/system/12_METHODOLOGY.md`](system/12_METHODOLOGY.md): Months to learn on, months to check, and months nobody has seen
- [`released/TestLab/change_points`](../released/TestLab/change_points): Finds the days on which a series began to behave differently
- [`tools/models/walk_forward.py`](../tools/models/walk_forward.py): Forecasts each month with a model that knows only the months before
- [`tools/models/model_io.py`](../tools/models/model_io.py): The one way a model learns and is asked, one hour at a time
- [`book_runs/ch37`](../book_runs/ch37): Two small runs to repeat. The first: Three learners say every evening how likely a wild day is tomorrow. One learned once, one learns from everything, one only from the last weeks. Who is best?
- [`tools/research/calls.py`](../tools/research/calls.py): A call that is written down before it is decided, with how sure it is; a program looks up every single one and holds it against a mug
- [`work/world-question`](../work/world-question): A finished study on a made-up market: the question, the plan, four tries, a look into every miss, the report and the proposal

<a id="chapter-38"></a>

### ● 38. Leaks

The agent gets the list of leaks, with a check for each.

**See it.** Two programs forecast the same days. One of them has looked at the answers, and a third one notices. The command shows it in 9 seconds. You can also read [`tools/data/check_leaks.py`](../tools/data/check_leaks.py).

```sh
python3 tools/tests/say_no.py future
```

- [`released/TestLab/day_guard`](../released/TestLab/day_guard): Every read of the big table goes through it, and the held-back days stay shut
- [`released/TestLab/open_log`](../released/TestLab/open_log): Writes down every file a run opens
- [`released/TestLab/openlog_pack`](../released/TestLab/openlog_pack): Packs that log hour by hour, and proves nothing was lost
- [`released/TestLab/approval_checks`](../released/TestLab/approval_checks): Four hard checks before a rule is approved: nothing from later, the same at other seconds, still good when late, no cliff
- [`released/TestLab/guard_compact_log`](../released/TestLab/guard_compact_log): The guard of the held-back days, with one short line for every file it opens
- [`released/TestLab/openlog_pack_v1_2`](../released/TestLab/openlog_pack_v1_2): The same packing, which also takes older files and sets unreadable ones aside
- [`tools/data/check_readings.py`](../tools/data/check_readings.py): Finds readings that are too good to be true
- [`tools/data/check_leaks.py`](../tools/data/check_leaks.py): Cuts the data, or changes what came after: an earlier answer may not change
- [`tools/data/blind.py`](../tools/data/blind.py): Hides names, dates and price levels before an agent studies a table, so that it cannot remember the answer
- [`firm/abilities/ready/sees-tomorrow`](../firm/abilities/ready/sees-tomorrow): The ability to find out whether a backtest has seen tomorrow: it is run again on a changed future
- [`strategy_guide/hooks/closed_part.py`](../strategy_guide/hooks/closed_part.py): Keeps the last part of the prices closed until the final test
- [`book_runs/ch38`](../book_runs/ch38): Three small runs to repeat. The first: There is hardly anything to find. How good does a learner look when tomorrow leaks into its table?
- [`docs/system/10_TRUTHFULNESS.md`](system/10_TRUTHFULNESS.md): How a wrong number is kept out of a report
- [`released/TestLab/cutoff`](../released/TestLab/cutoff): Cuts the data at many moments: an answer from before the cut may not change
- [`kuroko`](../kuroko): An add-on for Claude: it reads any trading file and answers "Where am I losing money, and why?" on one page
- [`firm/problems`](../firm/problems): Six problems that keep trading and investing firms busy for days, each solved from the beginning to the end, and how to do it with your own files
- [`firm/abilities/ready/check-the-trades`](../firm/abilities/ready/check-the-trades): The ability to count the trades of a test again, and to say what is left after costs and luck
- [`released/Live/paper_trading`](../released/Live/paper_trading): The paper-trade referee: works out what each decision would have earned after costs, and refuses whatever needed the future
- [`released/Lab/scoring_kit`](../released/Lab/scoring_kit): Is this forecast good? Scored by a form that was fixed before the forecast, with 67 planted mistakes of its own
- [`examples/four_markets`](../examples/four_markets): Four made-up markets whose answer you know: a pattern that is found, one that is only luck, a reading that knew too much, and a pattern that is missed

<a id="chapter-39"></a>

### ● 39. Luck

The agent gets the number of tries beside every result.

**See it.** The outcomes of a study are shuffled a thousand times. How often does a shuffled market do as well? The command shows it in 2 seconds. You can also read [`strategy_guide/examples/the_best_of_twenty/README.md`](../strategy_guide/examples/the_best_of_twenty/README.md).

```sh
python3 tools/try_market.py ../shuffled && cd ../shuffled && python3 tools/luck.py work/world-question run_004
```

- [`released/TestLab/chance_stability`](../released/TestLab/chance_stability): Is the result better than the same count on random moments?
- [`released/TestLab/luck_fdr`](../released/TestLab/luck_fdr): Corrects every result for the number of things that were tried
- [`released/TestLab/rule_sweep`](../released/TestLab/rule_sweep): Tries many settings of a rule and shows all of them, not only the best
- [`tools/research/luck.py`](../tools/research/luck.py): The best of many tries against the best that luck alone gives
- [`kuroko`](../kuroko): An add-on for Claude: it reads any trading file and answers "Where am I losing money, and why?" on one page
- [`kuroko/skills/get-results/parts/chance.py`](../kuroko/skills/get-results/parts/chance.py): How that add-on counts luck: who asks sixty questions finds something by luck alone
- [`firm/example/without.py`](../firm/example/without.py): The same year without the desk, and with nothing but the honest test
- [`firm/abilities/ready/check-the-trades`](../firm/abilities/ready/check-the-trades): The ability to count the trades of a test again, and to say what is left after costs and luck
- [`strategy_guide/parts/chance.py`](../strategy_guide/parts/chance.py): Could it be luck? Counted in two ways, with every try
- [`strategy_guide/examples/the_best_of_twenty`](../strategy_guide/examples/the_best_of_twenty): Twenty rules tried where nothing is hidden, and what is left of the best one
- [`book_runs/ch39`](../book_runs/ch39): Three small runs to repeat. The first: Every rule here is a list of coin tosses. How good is the best of ten thousand, and what does it do a year later?
- [`firm/abilities/ready/after-a-fall`](../firm/abilities/ready/after-a-fall): The ability to write down why a share fell, and only then to look at what came next
- [`firm/abilities/ready/try-a-rule`](../firm/abilities/ready/try-a-rule): The ability to try a rule from one plain sentence, with every setting you name, and to show all of them
- [`work/world-question`](../work/world-question): A finished study on a made-up market: the question, the plan, four tries, a look into every miss, the report and the proposal
- [`docs/TRY_IT.md`](TRY_IT.md): Ten things to try on your own computer, with no AI, no market data and no cost
- [`strategy_guide/tests/RESULTS.md`](../strategy_guide/tests/RESULTS.md): How often the guide is wrong, counted on 360 made-up markets
- [`examples/four_markets`](../examples/four_markets): Four made-up markets whose answer you know: a pattern that is found, one that is only luck, a reading that knew too much, and a pattern that is missed

<a id="chapter-40"></a>

### ● 40. The autopsy

The agent gets a card for each case.

**See it.** After the first try a model is taken apart: 1,771 cases in 77 groups. What is wrong beyond luck stands on top, and the next try begins there. Read [`work/world-question/results/run_001_autopsy.md`](../work/world-question/results/run_001_autopsy.md).

- [`docs/system/14_STRATEGY_CASES.md`](system/14_STRATEGY_CASES.md): Learning from single cases, one after the other
- [`released/TestLab/echo_share`](../released/TestLab/echo_share): How much of the activity is only an echo of itself?
- [`released/TestLab/explain_model`](../released/TestLab/explain_model): Which readings made a model answer as it did
- [`released/TestLab/flush_list_check`](../released/TestLab/flush_list_check): Checks a list of cases before any study uses it
- [`released/TestLab/lead_lag`](../released/TestLab/lead_lag): Which of two series moves first, and by how much
- [`released/TestLab/news_drift`](../released/TestLab/news_drift): How far a coin kept moving after a story
- [`released/TestLab/news_drift_v1_1`](../released/TestLab/news_drift_v1_1): The same on the real store, with a fair comparison
- [`released/TestLab/same_readings`](../released/TestLab/same_readings): Which readings say the same thing
- [`released/TestLab/sequence_reader_v0_19`](../released/TestLab/sequence_reader_v0_19): Reads the minutes before a moment as a row of steps
- [`released/TestLab/together_check`](../released/TestLab/together_check): Do two kinds of event come together more often than by chance?
- [`released/TestLab/what_matters`](../released/TestLab/what_matters): Which readings matter, once the copies are counted as one
- [`released/TestLab/sequence_reader_v0_20`](../released/TestLab/sequence_reader_v0_20): The same row of steps, with yesterday's levels taken from the repaired table
- [`tools/research/autopsy.py`](../tools/research/autopsy.py): Takes a forecast apart: case by case, then in groups, then only what is beyond luck
- [`firm/abilities/ready/after-a-fall`](../firm/abilities/ready/after-a-fall): The ability to write down why a share fell, and only then to look at what came next
- [`work/world-question`](../work/world-question): A finished study on a made-up market: the question, the plan, four tries, a look into every miss, the report and the proposal
- [`book_runs/ch40`](../book_runs/ch40): Two small runs to repeat. The first: Why did some falls come back and others not? Twelve explanations that were found in two years. Do they hold in the third?
- [`kuroko`](../kuroko): An add-on for Claude: it reads any trading file and answers "Where am I losing money, and why?" on one page
- [`firm/problems`](../firm/problems): Six problems that keep trading and investing firms busy for days, each solved from the beginning to the end, and how to do it with your own files
- [`work/world-question/QUESTION.md`](../work/world-question/QUESTION.md): The question of that study, so narrow that it can be read in one way only
- [`docs/TRY_IT.md`](TRY_IT.md): Ten things to try on your own computer, with no AI, no market data and no cost

<a id="chapter-41"></a>

### ● 41. Where ideas come from

The agent gets a card for each idea, with the line "Dead if", and sources that a program has opened.

**See it.** An agent has brought along eight sources, and all of them sound right. A program opens every one, and two are left. The command shows it at once. You can also read [`starter/examples/the_pile/README.md`](../starter/examples/the_pile/README.md).

```sh
python3 starter/examples/the_pile/play.py
```

- [`tools/research/quotes.py`](../tools/research/quotes.py): Opens every source that a page names, and looks for the quoted sentence, word for word. Another number, other words or no such page: it does not count
- [`docs/SOURCES.toml`](SOURCES.toml): Which machines a program of our own lab may ask for a source: a first draft
- [`starter/kit/docs/SOURCES.toml`](../starter/kit/docs/SOURCES.toml): The page of the sources to begin with: how a source is written down, and which machines a program may ask without the owner
- [`starter/examples/the_pile`](../starter/examples/the_pile): Eight sources that an agent has brought along, and two of them hold
- [`released/Learning_Loop/classify_line`](../released/Learning_Loop/classify_line): Reads the verdict on an idea (new, a copy, the mirror of an old one), and never guesses one that is not there
- [`released/TestLab/idea_pool`](../released/TestLab/idea_pool): One table of all ideas; a card with an empty field is refused, and so is an old idea with nothing new
- [`tools/research/known.py`](../tools/research/known.py): What many tries together tell: a guess, supported, confirmed or refuted. A program counts it by bars written beforehand, and makes the page that is read before the next try
- [`starter/examples/what_sells`](../starter/examples/what_sells): Six ideas about what sells umbrellas, command by command: which one is confirmed, which only looked true, and the same in 50 made-up towns where the truth is known
- [`starter/kit/docs/KNOWN.toml`](../starter/kit/docs/KNOWN.toml): The empty page: what is counted, what it has to beat, how much is worth having, and which part of the cases lies in the locked drawer
- [`book_runs/ch41`](../book_runs/ch41): A small run to repeat: Eight famous rules from old articles are tried once more. What is left of them?
- [`prompts/start_scout.md`](../prompts/start_scout.md): The first message to the one who looks up how professionals do it
- [`.claude/skills/find-ideas`](../.claude/skills/find-ideas): The ability to find ideas and write each one as a card before any result
- [`docs/CHARTER.toml`](CHARTER.toml): What the crew may study without asking
- [`released/Learning_Loop/learning_loop`](../released/Learning_Loop/learning_loop): The lab's own learning loop: its roles, rules and prompts, how each part was tried, and what was never proven
- [`tools/research/charter.py`](../tools/research/charter.py): Is this question inside what the owner allowed?
- [`work/world-question`](../work/world-question): A finished study on a made-up market: the question, the plan, four tries, a look into every miss, the report and the proposal
- [`starter/kit/.claude/skills/next-round`](../starter/kit/.claude/skills/next-round): The ability to play one round of a question that takes many tries, and fifteen questions for the day on which nothing moves

<a id="chapter-42"></a>

### ● 42. The answer

The agent gets the page written before, and all verdicts.

**See it.** A whole study of shares that fall hard, from the first question to the last test. The shares are made up, so you can see whether the guide has found what was hidden. Read [`strategy_guide/examples/sharp_falls/README.md`](../strategy_guide/examples/sharp_falls/README.md).

- [`tools/research/final_test.py`](../tools/research/final_test.py): The one run on the months nobody has seen
- [`tools/research/findings.py`](../tools/research/findings.py): What we know: only what the referee has passed
- [`tools/research/check_report.py`](../tools/research/check_report.py): Every number in a report has a source, a unit and the command that made it
- [`firm/example/first_case.py`](../firm/example/first_case.py): An investing firm and its first company: a number that does not add up, a no, a better case, and the day it is sold
- [`strategy_guide/parts/checks.py`](../strategy_guide/parts/checks.py): The answers from your prices: how much in each trade, when to stop, and the final test
- [`strategy_guide/examples/sharp_falls`](../strategy_guide/examples/sharp_falls): A finished study, from the first question to the final test
- [`book_runs/ch42`](../book_runs/ch42): Two small runs to repeat. The first: The question is on paper, the line is drawn, the drawer is opened once. What is the answer?
- [`released/TestLab/approval_checks`](../released/TestLab/approval_checks): Four hard checks before a rule is approved: nothing from later, the same at other seconds, still good when late, no cliff
- [`tools/research/known.py`](../tools/research/known.py): What many tries together tell: a guess, supported, confirmed or refuted. A program counts it by bars written beforehand, and makes the page that is read before the next try
- [`tools/research/referee.py`](../tools/research/referee.py): Judges a proposal on months the study never saw
- [`work/world-question`](../work/world-question): A finished study on a made-up market: the question, the plan, four tries, a look into every miss, the report and the proposal
- [`docs/TRY_IT.md`](TRY_IT.md): Ten things to try on your own computer, with no AI, no market data and no cost
- [`docs/ANSWERS.md`](ANSWERS.md): The 89 questions at the end of the parts of the book, each with its answer
- [`starter/examples/what_sells`](../starter/examples/what_sells): Six ideas about what sells umbrellas, command by command: which one is confirmed, which only looked true, and the same in 50 made-up towns where the truth is known
- [`strategy_guide`](../strategy_guide): From an idea to a strategy, or to an honest no: twelve questions, asked by your agent and answered with your own prices
- [`strategy_guide/QUESTIONS.md`](../strategy_guide/QUESTIONS.md): What each question decides, how to ask it, and where people fool themselves
- [`examples/four_markets`](../examples/four_markets): Four made-up markets whose answer you know: a pattern that is found, one that is only luck, a reading that knew too much, and a pattern that is missed

## Part 6 The decisions

<a id="chapter-43"></a>

### ● 43. The costs

The agent gets the bill, already taken off every number.

**See it.** You sell in the middle of a sharp fall. The gap between the two prices is twelve times as wide as before, and within five seconds the price moves fifty times as far as that gap. The command shows it at once. You can also read [`docs/system/19_COSTS.md`](system/19_COSTS.md).

```sh
python3 book_runs/run.py show gap
```

- [`docs/system/19_COSTS.md`](system/19_COSTS.md): What a trade really costs
- [`released/TestLab/cost_model`](../released/TestLab/cost_model): Fee, spread and price impact of every trade
- [`firm/abilities/ready/what-orders-cost`](../firm/abilities/ready/what-orders-cost): The ability to measure what your orders really cost, and how big an idea can get
- [`book_runs/ch43`](../book_runs/ch43): Two small runs to repeat. The first: You sell in the middle of a sharp fall. What does the gap between the two prices cost, and what do five seconds of waiting cost?
- [`tools/trading/trade.py`](../tools/trading/trade.py): Turns forecasts into trades with an emergency exit and every cost
- [`kuroko`](../kuroko): An add-on for Claude: it reads any trading file and answers "Where am I losing money, and why?" on one page
- [`firm/problems`](../firm/problems): Six problems that keep trading and investing firms busy for days, each solved from the beginning to the end, and how to do it with your own files
- [`firm/abilities/ready/check-the-trades`](../firm/abilities/ready/check-the-trades): The ability to count the trades of a test again, and to say what is left after costs and luck
- [`strategy_guide/parts/trades.py`](../strategy_guide/parts/trades.py): A rule as trades that could really have been made, with the costs already taken off

<a id="chapter-44"></a>

### ◐ 44. A rule

The agent gets when in, when out, and the emergency exit.

**See it.** A whole rule on one page: when to buy, when to sell, how much, and what it costs. Its market is made up, because our own rules stay at home. The command shows it at once. You can also read [`strategy_guide/examples/sharp_falls/STRATEGY.md`](../strategy_guide/examples/sharp_falls/STRATEGY.md).

```sh
python3 book_runs/run.py show break_even
```

- [`tools/trading/trade.py`](../tools/trading/trade.py): Turns forecasts into trades with an emergency exit and every cost
- [`firm/abilities/ready/try-a-rule`](../firm/abilities/ready/try-a-rule): The ability to try a rule from one plain sentence, with every setting you name, and to show all of them
- [`strategy_guide/QUESTIONS.md`](../strategy_guide/QUESTIONS.md): What each question decides, how to ask it, and where people fool themselves
- [`strategy_guide/parts/trades.py`](../strategy_guide/parts/trades.py): A rule as trades that could really have been made, with the costs already taken off
- [`book_runs/ch44`](../book_runs/ch44): Two small runs to repeat. The first: How often must a trade win, so that it pays?
- [`strategy_guide`](../strategy_guide): From an idea to a strategy, or to an honest no: twelve questions, asked by your agent and answered with your own prices

*Still to come: only an example rule is here, the lab's own rules stay private.*

<a id="chapter-45"></a>

### ● 45. On paper first

The agent gets the list that must be ticked before any money.

**See it.** Four traders bring their decisions on made-up prices. One of them wins every trade, until the referee asks again. The command shows it at once. You can also read [`released/Live/paper_trading/README.md`](../released/Live/paper_trading/README.md).

```sh
python3 book_runs/run.py show best_of_twenty
```

- [`released/TestLab/perf_report`](../released/TestLab/perf_report): How did a set of paper trades do?
- [`tools/trading/paper.py`](../tools/trading/paper.py): Runs the rule on new hours, each decision written before its result
- [`released/Live/paper_trading`](../released/Live/paper_trading): The paper-trade referee: works out what each decision would have earned after costs, and refuses whatever needed the future
- [`book_runs/ch45`](../book_runs/ch45): A small run to repeat: Twenty settings of one rule are tried on the old years. Does the best one still work afterwards?
- [`firm`](../firm): A desk for a trading or investing firm that works with agents: who may do what, how an idea earns its money, which limits hold, and who signs
- [`firm/abilities/ready/keeps-its-promise`](../firm/abilities/ready/keeps-its-promise): The ability to hold what a strategy really traded against what its test had promised

<a id="chapter-46"></a>

### ● 46. How much

The agent gets limits it can read and not change.

**See it.** A coin that is right 54 times in 100, and a thousand bets in a row. Whoever puts a quarter of the money on each bet ends with nothing. The command shows it at once. You can also read [`ops/LIMITS.toml`](../ops/LIMITS.toml).

```sh
python3 book_runs/run.py show stakes
```

- [`tools/trading/size.py`](../tools/trading/size.py): How big each trade may be, so that the worst loss stays the same
- [`firm`](../firm): A desk for a trading or investing firm that works with agents: who may do what, how an idea earns its money, which limits hold, and who signs
- [`firm/desk.py`](../firm/desk.py): Every command of that desk, from the first page of rules to the orders of tonight
- [`firm/begin/trading/DESK.toml`](../firm/begin/trading/DESK.toml): The page of rules to begin with, for a firm that trades: the limits of every order, and what each agent may do
- [`firm/begin/investing/DESK.toml`](../firm/begin/investing/DESK.toml): The same page for a firm that owns a few companies for months or years
- [`firm/parts/money.py`](../firm/parts/money.py): Counts the day, holds every order against its limits, and stops everything after a loss that is too big
- [`firm/abilities/ready/count-the-bets`](../firm/abilities/ready/count-the-bets): The ability to find out what falls together in your book, and what these companies have in common
- [`book_runs/ch46`](../book_runs/ch46): Two small runs to repeat. The first: A coin that is right 54 times in 100, and a thousand bets in a row. How much of your money do you put on each?
- [`ops/LIMITS.toml`](../ops/LIMITS.toml): The owner's limits, which no agent can change
- [`tools/crew/limits.py`](../tools/crew/limits.py): Refuses an order that passes the owner's limits
- [`kuroko`](../kuroko): An add-on for Claude: it reads any trading file and answers "Where am I losing money, and why?" on one page
- [`firm/problems`](../firm/problems): Six problems that keep trading and investing firms busy for days, each solved from the beginning to the end, and how to do it with your own files
- [`docs/TRY_IT.md`](TRY_IT.md): Ten things to try on your own computer, with no AI, no market data and no cost
- [`strategy_guide/parts/checks.py`](../strategy_guide/parts/checks.py): The answers from your prices: how much in each trade, when to stop, and the final test

<a id="chapter-47"></a>

### ● 47. When to stop

The agent gets the four ways a strategy ends.

**See it.** A jar fills with every day that falls short of the promise, and when it is full the rule stops. How often does it stop a good one? The command shows it at once. You can also read [`tools/crew/stop_rule.py`](../tools/crew/stop_rule.py).

```sh
python3 book_runs/run.py show jar
```

- [`tools/crew/stop_rule.py`](../tools/crew/stop_rule.py): The line that ends a strategy, written before its first trade
- [`firm/abilities/ready/keeps-its-promise`](../firm/abilities/ready/keeps-its-promise): The ability to hold what a strategy really traded against what its test had promised
- [`book_runs/ch47`](../book_runs/ch47): Three small runs to repeat. The first: "I will stop when I am back at zero." How often does a dead rule come back?
- [`tools/trading/lifecycle.py`](../tools/trading/lifecycle.py): The life of a strategy: in, up, down and out, one line for each move
- [`firm/parts/money.py`](../firm/parts/money.py): Counts the day, holds every order against its limits, and stops everything after a loss that is too big
- [`docs/ANSWERS.md`](ANSWERS.md): The 89 questions at the end of the parts of the book, each with its answer
- [`strategy_guide/parts/checks.py`](../strategy_guide/parts/checks.py): The answers from your prices: how much in each trade, when to stop, and the final test

## Part 7 What you see

<a id="chapter-48"></a>

### ◐ 48. A page you can trust

The agent gets three questions: what was wanted, what was sent, what was seen.

**See it.** Every number on a page carries the address of the cell it comes from. If one of them is from yesterday, a program finds it. The command shows it at once. You can also read [`docs/system/23_SCREENS.md`](system/23_SCREENS.md). It stands on [our website](https://kurokolab.com/) too, as it is right now.

```sh
python3 book_runs/run.py show page_trace
```

- [`docs/system/23_SCREENS.md`](system/23_SCREENS.md): How the screens are built and checked
- [`tools/data/build_day.py`](../tools/data/build_day.py): Builds the table of the day: one row for each coin, and every number that a page may show stands in it first
- [`screen`](../screen): The crew's small screen: three pages, each number with the cell it comes from, its age, and a word when it is late
- [`released/TestLab/screens_phone_check`](../released/TestLab/screens_phone_check): Opens every screen as a phone and as a computer, and lists what does not fit
- [`released/UI/UI2`](../released/UI/UI2): The website and its screens
- [`tools/research/trace_numbers.py`](../tools/research/trace_numbers.py): Traces every number on a page to one cell of a table
- [`tools/screens/page_check.py`](../tools/screens/page_check.py): Checks every page of a new edition of the website
- [`tools/screens/release_screen.py`](../tools/screens/release_screen.py): A new screen goes live only with its checks finished
- [`tools/screens/screen_gate.py`](../tools/screens/screen_gate.py): The old and the new edition side by side, on the same data
- [`tools/tests/test_screen.py`](../tools/tests/test_screen.py): The planted mistakes for the screens: late, missing and broken data
- [`tools/tests/test_trace_numbers.py`](../tools/tests/test_trace_numbers.py): The planted mistakes for the program that traces every number on a page
- [`book_runs/ch48`](../book_runs/ch48): Two small runs to repeat. The first: You own something, and you look at its price every so often. How often is it lower than at your last look?
- [`tools/research/trace_numbers_README.md`](../tools/research/trace_numbers_README.md): How a number on a page names the cell it comes from
- [`prompts/start_pixel.md`](../prompts/start_pixel.md): The first message to the one who changes the screen
- [`released/Learning_Loop/receipt_num`](../released/Learning_Loop/receipt_num): Seals a number together with the file it came from, so that anybody can check it later
- [`released/TestLab/public_gate_leak_check`](../released/TestLab/public_gate_leak_check): Asks the public site for every page and looks for anything private in the answers

*Still to come: the newest edition of the website.*

<a id="chapter-49"></a>

### ● 49. When data is late

The agent gets a best before date on every number.

**See it.** How old may a price be before it goes bad? After five minutes it is wrong by a tenth of a percent or more in 37 of 100 cases. The command shows it at once. You can also read [`screen/README.md`](../screen/README.md).

```sh
python3 book_runs/run.py show best_before
```

- [`released/Live/input_health`](../released/Live/input_health): May the program act now? Every input has its own limit for being late, and a refusal always names its reason
- [`released/TestLab/live_inputs_backlog_jump`](../released/TestLab/live_inputs_backlog_jump): Too far behind? Jump to the newest minute, mark what was skipped, never show an old minute as new
- [`tools/crew/stale_drill.py`](../tools/crew/stale_drill.py): Stops the feed under a running screen and watches what it says
- [`tools/data/live_feed.py`](../tools/data/live_feed.py): A made-up live feed to practise with
- [`tools/screens/screen_world.py`](../tools/screens/screen_world.py): Made-up data for the practice screen: late, missing and broken on purpose
- [`book_runs/ch49`](../book_runs/ch49): A small run to repeat: How old may a price be before it goes bad?
- [`screen`](../screen): The crew's small screen: three pages, each number with the cell it comes from, its age, and a word when it is late
- [`released/Live/live_watch`](../released/Live/live_watch): Asks every minute whether the live data is fresh and complete
- [`released/TestLab/live_watch_v1_2_6`](../released/TestLab/live_watch_v1_2_6): The same watch, which now also sees a file that is there but half empty
- [`tools/tests/test_screen.py`](../tools/tests/test_screen.py): The planted mistakes for the screens: late, missing and broken data

<a id="chapter-50"></a>

### ● 50. Questions in plain words

The agent gets the form with six lines.

**See it.** What did Bitcoin do on 13 March 2020? By the clock of London it rose by 16 percent, by the clock of Tokyo it fell by almost 12. The command shows it at once. You can also read [`released/UI/UI_CHAT/README.md`](../released/UI/UI_CHAT/README.md).

```sh
python3 book_runs/run.py show four_clocks
```

- [`released/UI/UI_CHAT`](../released/UI/UI_CHAT): A chat over the lab's data that can only read, with a guard at the door and one on every step
- [`tools/crew/ask.py`](../tools/crew/ask.py): Answers a question in plain words from the records
- [`tools/crew/chat.py`](../tools/crew/chat.py): One question, one answer that can only read, every number traced
- [`tools/crew/chat_hook.py`](../tools/crew/chat_hook.py): The lock of the chat: refuses everything that is not reading
- [`tools/tests/desk_part7.py`](../tools/tests/desk_part7.py): The planted mistakes for the trading report, the journal and the questions in plain words
- [`book_runs/ch50`](../book_runs/ch50): Two small runs to repeat. The first: What did Bitcoin do on 13 March 2020?
- [`screen`](../screen): The crew's small screen: three pages, each number with the cell it comes from, its age, and a word when it is late
- [`tools/research/report.py`](../tools/research/report.py): The trading report of a day or a week, every number traced to its line

<a id="chapter-51"></a>

### ● 51. The weekly report

The agent gets seven lines, always the same ones.

**See it.** Every sentence of a report is right in 99 of 100 cases. How many reports of fifty sentences have no mistake at all? The command shows it at once. You can also read [`tools/research/check_facts.py`](../tools/research/check_facts.py).

```sh
python3 book_runs/ch51/one_false.py 99 50
```

- [`tools/research/check_facts.py`](../tools/research/check_facts.py): Every number of a report has a line: from which record, in which words, and what it does not show. Each line is looked up or worked out again
- [`tools/trading/reconcile.py`](../tools/trading/reconcile.py): The second count: a program that has not seen the report counts the day again from the ledger, and says what the report leaves out
- [`tools/crew/api_credit.py`](../tools/crew/api_credit.py): Counts the runs that are paid from the credit
- [`tools/crew/cost.py`](../tools/crew/cost.py): What each agent, each study and each week costs
- [`tools/research/report.py`](../tools/research/report.py): The trading report of a day or a week, every number traced to its line
- [`firm/abilities/ready/morning-page`](../firm/abilities/ready/morning-page): The ability to write one page about what you hold: what moved, what it brought, and why
- [`book_runs/ch51`](../book_runs/ch51): Two small runs to repeat. The first: Every sentence of a report is right in 98.5 of 100 cases. How often is the whole report right?
- [`tools/research/publish_report.py`](../tools/research/publish_report.py): Nothing leaves without the owner's yes to exactly this version
- [`tools/tests/desk_part7.py`](../tools/tests/desk_part7.py): The planted mistakes for the trading report, the journal and the questions in plain words

<a id="chapter-52"></a>

### ● 52. Why did we do that?

The agent gets the reason on every slip.

**See it.** On the afternoon of 8 December a tester was stuck. The question, the decision and its reason still stand there, word for word. Without that, a reason is found afterwards for everything. The command shows it at once. You can also read [`testlab/rulings/btc_catch_rate_1.md`](../testlab/rulings/btc_catch_rate_1.md).

```sh
python3 book_runs/run.py show always_a_reason
```

- [`testlab/rulings`](../testlab/rulings): Every decision of the lab owner about a tool, with the reason
- [`tools/crew/journal.py`](../tools/crew/journal.py): Every decision with its reason, its data and what came of it
- [`tools/crew/records.py`](../tools/crew/records.py): Every ledger line and every trade as tables you can search
- [`tools/disk/keep_record.py`](../tools/disk/keep_record.py): Keeps the full record of a night's run
- [`book_runs/ch52`](../book_runs/ch52): Two small runs to repeat. The first: Can you always find a reason afterwards?
- [`tools/tests/desk_part7.py`](../tools/tests/desk_part7.py): The planted mistakes for the trading report, the journal and the questions in plain words
- [`docs/ANSWERS.md`](ANSWERS.md): The 89 questions at the end of the parts of the book, each with its answer

## Part 8 Running without you

<a id="chapter-53"></a>

### ● 53. What must be true every morning

The agent gets ten lines: met, broken, or not measured.

**See it.** A night in which something was missing at three o'clock, and nobody wrote it down. The morning page is red, and it names the hour. The command shows it at once. You can also read [`ops/MORNING.toml`](../ops/MORNING.toml).

```sh
python3 tools/night_world.py make ../a_red_night --day 2026-12-01 --until 2026-12-02T07:00 --fault '{"kind": "R2", "hour": "2026-12-01T03:00"}' && python3 tools/morning.py --ops ../a_red_night --day 2026-12-01
```

- [`ops/MORNING.toml`](../ops/MORNING.toml): What must be true every morning
- [`tools/crew/morning.py`](../tools/crew/morning.py): The morning page: met, broken, or not measured
- [`tools/data/night_world.py`](../tools/data/night_world.py): A made-up night with a planted fault, to test the morning page
- [`book_runs/ch53`](../book_runs/ch53): A small run to repeat: Every morning you ask whether yesterday's prices are complete. How often is the answer no?
- [`ops/running`](../ops/running): What the example lab runs every night, as files: the times, the settings, the versions, and who may write where
- [`docs/TRY_IT.md`](TRY_IT.md): Ten things to try on your own computer, with no AI, no market data and no cost
- [`tools/crew/brought.py`](../tools/crew/brought.py): When did each job last bring something that somebody has used? And one page for the owner's first hour back

<a id="chapter-54"></a>

### ● 54. Checks that never sleep

The agent gets beside every alarm, what to do now.

**See it.** In the night of 7 December the clock of the build stood still, and every worker was dead. Here is that night once more, with the programs that notice it now. The command shows it in 73 seconds. You can also read [`testlab/FLOW.md`](../testlab/FLOW.md).

```sh
python3 tools/bad_nights.py baker C02
```

- [`testlab/FLOW.md`](../testlab/FLOW.md): How no tool and no builder stays stuck
- [`tools/crew/alert_audit.py`](../tools/crew/alert_audit.py): Scores the alarms against planted faults
- [`tools/crew/alerts.py`](../tools/crew/alerts.py): The one list of alarms
- [`tools/crew/flow_check.py`](../tools/crew/flow_check.py): Every 15 minutes: is anything stuck?
- [`tools/crew/watch.py`](../tools/crew/watch.py): Reads the night's jobs and raises the alarm early
- [`tools/building/run_page.py`](../tools/building/run_page.py): Runs every command of a page and compares what comes out with what the page says
- [`book_runs/ch54`](../book_runs/ch54): A small run to repeat: An alarm rings. How often is it news?
- [`released/TestLab/live_job_alarm`](../released/TestLab/live_job_alarm): Is each live job's newest minute in time? If not, an alarm goes to the crew and to the phone
- [`tools/crew/deadman.py`](../tools/crew/deadman.py): Raises an alarm when a job gives no sign of life
- [`.github/workflows/checks.yml`](../.github/workflows/checks.yml): What GitHub's own computers check at every change, and once a week even if nothing has changed
- [`ops/runbooks`](../ops/runbooks): A page for every kind of trouble: what you see, what to do first, when to call the owner
- [`tools/crew/bad_nights.py`](../tools/crew/bad_nights.py): Plays every bad night that a keeper has to pass, 92 of them, on any computer and with no AI

<a id="chapter-55"></a>

### ● 55. Changes you can undo

The agent gets the way back for every change.

**See it.** Somebody wants to change a limit and has not tried the way back. The program says no. The command shows it in 2 seconds. You can also read [`docs/STANDARD_CHANGES.toml`](STANDARD_CHANGES.toml).

```sh
python3 tools/tests/say_no.py change
```

- [`docs/STANDARD_CHANGES.toml`](STANDARD_CHANGES.toml): The kinds of small change a program may adopt by itself
- [`docs/system/17_PROCESS_IMPROVEMENT.md`](system/17_PROCESS_IMPROVEMENT.md): How the crew changes its own way of working
- [`ops/running`](../ops/running): What the example lab runs every night, as files: the times, the settings, the versions, and who may write where
- [`released/TestLab/old_day_part_swap`](../released/TestLab/old_day_part_swap): Swaps one part of an old day, only after a comparison allows it
- [`released/TestLab/old_day_part_swap_v1_1`](../released/TestLab/old_day_part_swap_v1_1): The same swap for a whole row of days, all or nothing
- [`testlab/PROCEDURE_CHANGE_V1.md`](../testlab/PROCEDURE_CHANGE_V1.md): How a procedure is changed
- [`testlab/requests`](../testlab/requests): Changes to the test lab, each one asked for and answered
- [`tools/crew/change.py`](../tools/crew/change.py): A change whose way back was rehearsed first
- [`tools/crew/crew_change.py`](../tools/crew/crew_change.py): A change to how the crew works, with its reason and its way back
- [`tools/crew/standard_change.py`](../tools/crew/standard_change.py): The small changes the crew may make without asking
- [`tools/data/bias_world.py`](../tools/data/bias_world.py): Made-up weeks to test a small change to the crew before it is made
- [`book_runs/ch55`](../book_runs/ch55): A small run to repeat: You have changed something, and this week is different from last week. Was it you?
- [`screen_editions/E0001`](../screen_editions/E0001): The screen as it was released, sealed, so that one line brings it back
- [`docs/CHANGES.md`](CHANGES.md): One entry for every change to the crew
- [`tools/building/check_released.py`](../tools/building/check_released.py): No released tool has changed or gone, and every study names an exact version
- [`tools/models/gold.py`](../tools/models/gold.py): What the crew claimed beside what is true, where no agent can look

<a id="chapter-56"></a>

### ● 56. The day the intern changes

The agent gets the folder itself, and an exam for every new head.

**See it.** The new model is worse than the old one. With 50 questions in the exam it looks at least as good in 27 of 100 cases. The command shows it at once. You can also read [`tools/canary`](../tools/canary).

```sh
python3 book_runs/run.py show exam_length
```

- [`tools/crew/trial.py`](../tools/crew/trial.py): The same jobs with and without a change, judged by a rule written before
- [`tools/building/versions.py`](../tools/building/versions.py): Which AI model did each run, and is it the one we tested?
- [`book_runs/ch56`](../book_runs/ch56): Two small runs to repeat. The first: The new model is worse than the old one. How long must the entrance exam be so that you see it?
- [`tools/crew/canary.py`](../tools/crew/canary.py): Two small jobs with known answers, run at night
- [`tools/handover.py`](../tools/handover.py): Hands the whole crew over without losing where it stood
- [`tools/canary`](../tools/canary): The four small jobs that are always the same: a sum, a notice, and a page that tries to give the reader an order
- [`docs/trials`](trials): Sixteen lessons that wait for their trial: what is measured, and how much better is better, written down before the first run

<a id="chapter-57"></a>

### ● 57. When the exchange is down

The agent gets a page for every kind of trouble.

**See it.** The first exchange is silent. This page lay ready before that: how you know it, what the lab does by itself, and what you do. The command shows it at once. You can also read [`ops/runbooks/venue_down.md`](../ops/runbooks/venue_down.md).

```sh
python3 book_runs/run.py show after_the_gap
```

- [`tools/crew/gameday.py`](../tools/crew/gameday.py): The owner practises a breakdown on a copy, against the clock
- [`tools/data/outage_world.py`](../tools/data/outage_world.py): Made-up breakdowns of an exchange, to test the paper desk
- [`ops/runbooks`](../ops/runbooks): A page for every kind of trouble: what you see, what to do first, when to call the owner
- [`book_runs/ch57`](../book_runs/ch57): A small run to repeat: The exchange was gone for hours. Where is the price when it comes back?
- [`released/Live/input_health`](../released/Live/input_health): May the program act now? Every input has its own limit for being late, and a refusal always names its reason

<a id="chapter-58"></a>

### ◐ 58. Drills for you

The agent gets a pack of drills, and what each one found.

**See it.** Six pages for six troubles, and one drill a month. If a die decides, a page has still not come up after a year in 80 of 100 cases. The command shows it at once. You can also read [`drills/20261224-01/README.md`](../drills/20261224-01/README.md).

```sh
python3 book_runs/run.py show pack_of_cards
```

- [`drills/20261224-01`](../drills/20261224-01): A finished report for you to read: is one line wrong? The answer is sealed until you have given yours
- [`tools/crew/drill.py`](../tools/crew/drill.py): A finished report with one planted mistake for the owner to find
- [`firm/example/cheats.py`](../firm/example/cheats.py): 53 ways to get around the rules of the desk, and what it says to each of them
- [`book_runs/ch58`](../book_runs/ch58): A small run to repeat: Six pages for six troubles, one drill a month. Do you throw a die for the page, or do you draw from a pack of cards?
- [`tools/crew/gameday.py`](../tools/crew/gameday.py): The owner practises a breakdown on a copy, against the clock
- [`tools/data/night_world.py`](../tools/data/night_world.py): A made-up night with a planted fault, to test the morning page
- [`examples/data_hour`](../examples/data_hour): One hour of a made-up exchange, played through the lab's real recorder, refill, program for the day and price program, with four faults to look for

*Still to come: a drill that the owner has answered.*

<a id="chapter-59"></a>

### ● 59. What happened here?

The agent gets the report, and a repair with a test.

**See it.** A real fault of our own website, written down while it was happening. The first note says that nobody knows the cause yet. Read [`ops/incidents/20261212_ui_live_cache_late_2105.md`](../ops/incidents/20261212_ui_live_cache_late_2105.md).

- [`docs/LIVE_LESSONS.md`](LIVE_LESSONS.md): What went wrong with the live services, and what stops it now
- [`ops/incidents/20261212_ui_live_cache_late_2105.md`](../ops/incidents/20261212_ui_live_cache_late_2105.md): A real fault of our own website, written down as it happened, from the first sign to the repair
- [`testlab/LABOWNER_CASES.md`](../testlab/LABOWNER_CASES.md): The cases the programs could not solve, one after the other
- [`tools/crew/incident.py`](../tools/crew/incident.py): A fault, written down as it happens and closed with a repair
- [`book_runs/ch59`](../book_runs/ch59): A small run to repeat: After a crash, everybody finds a sign that somebody should have seen. How often is the sign there on any other day?
- [`firm/abilities/ready/match-the-broker`](../firm/abilities/ready/match-the-broker): The ability to put your book and the broker's statement together, and to prove the reason of every difference

<a id="chapter-60"></a>

### ◐ 60. A strategy's life

The agent gets one line for each rule: where it stands.

**See it.** Thirteen rules that were good in their first year. Do they get all the money at once, or do they climb a staircase? The command shows it at once. You can also read [`tools/trading/lifecycle.py`](../tools/trading/lifecycle.py).

```sh
python3 book_runs/run.py show stairs
```

- [`tools/trading/lifecycle.py`](../tools/trading/lifecycle.py): The life of a strategy: in, up, down and out, one line for each move
- [`strategy_guide`](../strategy_guide): From an idea to a strategy, or to an honest no: twelve questions, asked by your agent and answered with your own prices
- [`strategy_guide/parts/map.py`](../strategy_guide/parts/map.py): Where each question stands, written from the evidence and never by hand
- [`book_runs/ch60`](../book_runs/ch60): A small run to repeat: A rule is finished. Does it get all the money at once, or does it climb a staircase? The lives of 13 simple rules.
- [`firm`](../firm): A desk for a trading or investing firm that works with agents: who may do what, how an idea earns its money, which limits hold, and who signs
- [`firm/example/year.py`](../firm/example/year.py): A whole year at a made-up fund: 25 ideas, and how far each of them gets
- [`strategy_guide/examples/sharp_falls`](../strategy_guide/examples/sharp_falls): A finished study, from the first question to the final test

*Still to come: a first strategy in it.*

<a id="chapter-61"></a>

### ◐ 61. The next question

The agent gets the list of questions the crew may choose from.

**See it.** Which questions can our prices answer at all? If you want to know what Bitcoin does after its halving, you have to wait another 2,984 years. The command shows it at once. You can also read [`docs/CHARTER.toml`](CHARTER.toml).

```sh
python3 book_runs/run.py show answerable
```

- [`docs/CHARTER.toml`](CHARTER.toml): What the crew may study without asking
- [`tools/research/charter.py`](../tools/research/charter.py): Is this question inside what the owner allowed?
- [`book_runs/ch61`](../book_runs/ch61): Two small runs to repeat. The first: Which questions can our prices answer at all, and how long would we have to wait for the others?
- [`prompts/start_next_question.md`](../prompts/start_next_question.md): The first message to the one who drafts the next question, inside what the owner has allowed

*Still to come: a first study that the crew chose by itself.*

<a id="chapter-62"></a>

### ◐ 62. Why may it run alone?

The agent gets the proof behind every "it is safe".

**See it.** Why may our lab run alone? Six reasons with their proofs, what nobody can answer yet, and the line where the owner's name is still missing. The command shows it at once. You can also read [`docs/ALONE.toml`](ALONE.toml).

```sh
python3 tools/alone.py
```

- [`tools/crew/alone.py`](../tools/crew/alone.py): Why may it run alone? A page that the owner signs, and a door that looks at it before anything leaves the house
- [`starter/kit/docs/ALONE.toml`](../starter/kit/docs/ALONE.toml): The empty page: the sentence on top, each reason with its proof and its "unless", and what waits for the owner
- [`docs/RUNS_ITSELF.md`](RUNS_ITSELF.md): Does it run by itself? Six questions, the answers of our own lab, a program that checks each answer, and what is still missing
- [`docs/ALONE.toml`](ALONE.toml): Why may our own lab run alone? A first draft: six reasons with their proofs, two that are crossed out, and what nobody can answer yet
- [`book_runs/ch62`](../book_runs/ch62): Four small runs to repeat. The first: You are away for three weeks, and the intern turns out to be a crook who knows the future. How much can it take?
- [`tools/crew/big_button.py`](../tools/crew/big_button.py): The big button: stops everything at the same moment, from outside, and then looks whether it really stands still. What stands on no list, it names
- [`docs/BUTTON.toml`](BUTTON.toml): What stands still in our own lab when somebody presses the big button, what goes on, and why: a first draft
- [`starter/kit/docs/BUTTON.toml`](../starter/kit/docs/BUTTON.toml): The page of the big button to begin with, and where you go with your own hand when it is broken too
- [`firm/docs/THEY_WILL_ASK.md`](../firm/docs/THEY_WILL_ASK.md): The 22 questions that investors and regulators ask a firm about AI today, and where the desk has the answer
- [`starter/examples/three_weeks`](../starter/examples/three_weeks): A flower stall runs three weeks without its owner, played in a few seconds, with everything that goes wrong

*Still to come: the owner's name under the page of our own lab.*

<a id="chapter-63"></a>

### ◐ 63. Weeks without you

The agent gets the count of days without the owner.

**See it.** A flower stall runs three weeks without its owner, in a few seconds, with everything that can go wrong. The command shows it in 7 seconds. You can also read [`starter/examples/three_weeks/README.md`](../starter/examples/three_weeks/README.md).

```sh
python3 starter/examples/three_weeks/play.py
```

- [`tools/crew/unattended.py`](../tools/crew/unattended.py): Counts the days without the owner, and plays two weeks of them
- [`tools/data/world_feed.py`](../tools/data/world_feed.py): Thirteen made-up weeks, to test the crew without its owner
- [`tools/crew/brought.py`](../tools/crew/brought.py): When did each job last bring something that somebody has used? And one page for the owner's first hour back
- [`starter/kit/docs/BRINGS.toml`](../starter/kit/docs/BRINGS.toml): The empty page: what each job brings, and how often at the least
- [`docs/BRINGS.toml`](BRINGS.toml): What each job of our own lab brings, and how often at the least: a first draft
- [`starter/examples/three_weeks`](../starter/examples/three_weeks): A flower stall runs three weeks without its owner, played in a few seconds, with everything that goes wrong
- [`book_runs/ch63`](../book_runs/ch63): A small run to repeat: Of everything that was due, 98.8 in 100 has started. Is that good?
- [`tools/crew/owner_ask_check.py`](../tools/crew/owner_ask_check.py): The owner's door: of all the questions that the agents have, only those about money, live trading or safety go through
- [`docs/TRY_IT.md`](TRY_IT.md): Ten things to try on your own computer, with no AI, no market data and no cost
- [`docs/ANSWERS.md`](ANSWERS.md): The 89 questions at the end of the parts of the book, each with its answer
- [`docs/RUNS_ITSELF.md`](RUNS_ITSELF.md): Does it run by itself? Six questions, the answers of our own lab, a program that checks each answer, and what is still missing

*Still to come: the first two weeks, played and then real.*
