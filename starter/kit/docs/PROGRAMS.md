# The programs of this project

Every program, in groups, one line each: what it says itself in its first lines. Start any of them with no words after
its name to read how it is used. Only Python is needed. Which chapter of the book tells why is behind each group.

## The whole project: start a project, and check that it still follows its rules

Book: 19, 25

- `tools/new_team.py`: Start a new team from the empty project (starter/kit/, or this project): the folder, its data store, its settings, its first commit, and the checks
- `tools/team_design.py`: Start any project: the owner's brief, a team designed from the job, and the team built from that design
- `tools/check_setup.py`: Check that the project's agent setup still follows its rules
- `tools/check_drift.py`: Compare the files a project shares with the empty project it was made from (starter/kit/)
- `tools/new_bench.py`: Make or remove a bench: a separate working copy of the project for one study (a git worktree on its own branch)
- `tools/drill.py`: Drills for the owner: a finished report with one silent fault planted where the checks cannot see it, or none

## Doors: one door every agent starts through: a clean start, only its own tools, read-only data, a spend limit, one run at a time

Book: 2, 13, 22

- `tools/start_agent.sh`: The one door an agent starts through
- `tools/team.py`: The project's own settings, read from team.toml at the project root
- `tools/lines.py`: How every check prints its result lines: a failure always, a pass only when asked (--all)
- `tools/mcp_config.py`: The outside tool servers (MCP servers) one agent may use, for its start line; and the rules they must follow
- `tools/session_rules.py`: Will Claude Code load this project's rules (CLAUDE.md, which imports AGENTS.md) by itself? Prints "loaded" or "append"
- `tools/read_reach.py`: The folders outside the project a member may read, and the sandbox that keeps them read-only
- `tools/run_lock.py`: One run per member at a time: the member's lock, taken before a night run and given back at its end
- `tools/run_watchdog.py`: Run one crew command and stop it when it gets no work done
- `tools/keep_record.py`: Keep a night run's record: copy the session transcript Claude Code wrote into the study, where the crew can read it
- `tools/check_question.py`: Check a study's QUESTION.md before any agent works on it
- `tools/check_code.py`: Check a Python program against the project's coding rules (docs/CODING.md, C1-C5)
- `tools/plan.py`: Seal a study's plan before its first result: the ideas, the tries, which one is proposed and when to stop
- `tools/scan_text.py`: Look for text a person would not see, and for lines written to AI agents, in files the crew reads
- `tools/with_answer.py`: What belongs to a program comes with its answer: a rule or a lesson, shown in the second in which it is needed
- `tools/knock.py`: Knock at every door of this project, once for each agent, and see who says no

## Mail: agents write to each other, and a program starts the one the message is for; duties at fixed times; the owner's page

Book: 21, 29

- `tools/inbox.py`: The members' inboxes, and the 1-minute tick that wakes the right member
- `tools/owner_ask_check.py`: What the owner is asked, and what the crew decides itself
- `tools/board.py`: The owner's board: every message, who works on what, what ended today and what needs the owner
- `tools/flow_check.py`: The 15-minute flow check: what is off in the crew's flow, told to Maestro only when something is
- `tools/learning_check.py`: The evening learning loop's check: what the loop should have left today, each gap a ledger line the owner's board shows
- `tools/session_record.py`: Read a study's session records (kept by tools/keep_record.py) and count what the record shows, run by run
- `tools/scratch_check.py`: Did a member's run leave scratch behind?
- `tools/api_credit.py`: The crew's runs on the owner's free API credit

## Keeper: a program that checks each step on a clock, repairs what it knows, and sends one case for the rest; you write settings, no code

Book: 9, 53, 54

- `tools/proc/proc_keeper.py`: The keeper: runs the checks of every step on a clock, repairs what it knows, and sends one case for the rest
- `tools/proc/proc_drill_caretaker.py`: The keeper's planted faults: each one must be found, repaired or turned into one case, and never stop the keeper
- `tools/proc/seats/caretaker.py`: A member's checks and repairs for the keeper, written as settings only: no new code for a new step
- `tools/key_check.py`: The key check: no exchange key, private key or broker's order address anywhere in the lab

## Clock: this computer runs the mail and the keeper every minute, and a second line tells you when that stops

Book: 29, 54

- `tools/clock.py`: The project's minute clock: this computer's own scheduler runs the mail and the keeper every minute, and a second line watches that it does

## Button: one button that stops everything at the same moment, then looks whether it really stands still, and names what does not

Book: 23, 25, 62

- `tools/big_button.py`: The big button: stop everything at the same moment, and then look whether it really stands still

## Ai-away: for the hours in which the AI is used up or does not answer: nobody is started and nobody has failed, the programs go on, you are told once, and afterwards one starts after the other

Book: 3, 24

- `tools/ai_away.py`: When the AI is away: it is used up, or it does not answer

## Alone: for weeks without you: a page that says why it may run alone, a door that looks at it before anything leaves, one line for each job with the last thing somebody used, and a page for your first hour back

Book: 62, 63

- `tools/alone.py`: Why may it run alone? One page that the owner signs, and a door that looks at the page before anything leaves the house
- `tools/brought.py`: When did each job last bring something that somebody has used? One line for each job, and one page for your first hour back

## Needs: the fifteen questions every agent has and where your project answers them; and a line that comes with a program's answer

Book: 14, 16

- `tools/agent_needs.py`: The fifteen questions every agent has, and where this project answers each of them

## Origin: a card for every source: who has written it down, what is missing in it, what you may do with it. It comes beside the first number, a day mixed from two sources is found, and so is a name that means something else now

Book: 27

- `tools/origin.py`: Where does it come from? One card for every source, and no file without a card

## Numbers: a card for every number, shown together with it: what was counted, what empty means, how not to read it, and whether it is a lot

Book: 15

- `tools/number_card.py`: A number and its card, always together: what was counted, over what time, what empty means, and how it must not be read

## State: where a job stands and whether it gets closer: the last result is made again before a run, what is missing is counted after it, and a run that goes nowhere does not start

Book: 17, 18

- `tools/job_state.py`: Where are we, and are we getting closer? A program looks at a job before a run starts on it, and counts after the run
- `tools/fence.py`: Run one command in a room of its own: no internet, nothing written outside one folder, the locked data out of sight
- `tools/check_progress.py`: Check a study's PROGRESS.md: four sections, NOW as new as the last LOG line, and nothing removed since the last commit

## Questions: a question that can be read one way only, a report where every number names its file, and a program that counts it again

Book: 3, 4, 5, 10

- `tools/new_study.py`: Create a new study folder from work/_template (the owner runs this, because QUESTION.md holds the owner's words)
- `tools/check_report.py`: Check a study's REPORT.md
- `tools/check_results.py`: Check a results CSV has the shape Tally's recount reads
- `tools/recount.py`: Recount a study's report from its own evidence: rerun every saved command, compare, and check every number

## Who: who is in your crew, and why: eleven lines for each agent and what keeps each of them, how few would do, and the keys of those who have left

Book: 20

- `tools/who.py`: Who is in the crew, and why? Eleven lines for each agent, what keeps each line, and the smallest crew that would do

## Reviewer: a reviewer from another family of AI models, who reads and never builds

Book: 10

- `tools/run_skeptic.sh`: Start Skeptic, the project's outside reviewer, in OpenAI's Codex, with the project's own limits
- `tools/tests/skeptic_lock_tests.sh`: Lock tests for Skeptic in Codex: every command below runs under the same limits as tools/run_skeptic.sh, with no model

## Ledger: one line for every try, every fact and every decision: an older try comes back before the new one begins, a wrong line shows what stands on it, and no line can be changed

Book: 6

- `tools/ledger.py`: The ledger: one line for every try, every fact and every decision
- `tools/search.py`: One search through everything this project has: the list of things, the ledger, the reports, the lessons, the cards, the programs

## Index: one line for everything you have: what it is, how many there should be, which are missing and why; no file gets its place without its line; and one search finds it

Book: 7, 31

- `tools/index.py`: The index: one line for everything this project has

## Night: the work of every night: each piece is whole or not there, a day gets a stamp when all of its pieces are there, a fault stops the line, and a power cut does no harm

Book: 29, 31, 33

- `tools/night.py`: The work of every night: each piece is whole or not there, and a day gets its stamp when all of its pieces are there

## Calls: what somebody says beforehand, with a number that says how sure: written down before it is decided, looked up by a program, every single one, and held against a mug that only knows how often it usually happens

Book: 35

- `tools/calls.py`: A call: something that is still to come, written down beforehand with a number that says how sure, and looked up by a program

## Known: many tries about one thing, and what they come to: a program calls each idea a guess, supported, confirmed or refuted, from the counted numbers alone; and one page that an agent reads before its next try

Book: 12, 18, 41

- `tools/known.py`: What many tries together tell: a guess, supported, confirmed or refuted

## Sources: a source counts only when a program has opened it and has found in it the quoted sentence, word for word

Book: 41

- `tools/quotes.py`: Is it really there? Opens every source that a page names, and looks for the quoted sentence, word for word

## Sheet: the whole project on one sheet: the rooms, what each hands on, what must never happen. A program says what really stands, and finds what is connected and nobody has drawn

Book: 26

- `tools/sheet.py`: The whole house on one sheet: which rooms there are, what each of them hands on, and what must never happen

## Lessons: each finished job leaves its lessons, one line each with its evidence; a lesson becomes a rule only after a fair trial

Book: 6, 12

- `tools/check_close.py`: Check a study's close (its after-action review): four parts, and every lesson tied to the evidence it came from
- `tools/lessons.py`: The crew's lessons, in one table: lessons/LESSONS.tsv
- `tools/trial.py`: A paired trial for a change to how the crew works: the rule written before the runs, the runs, and the verdict
- `tools/decisions.py`: The owner's decisions, read from where each one is already recorded, by week: what you decided, and what waits for you

## Fair-test: a bar sealed before the first try, data nobody has seen, every try counted, and a referee that opens the answer once

Book: 10, 36, 37, 38, 39, 40, 42

- `tools/seal.py`: Seal a study's question before its first try: what counts as success can no longer move
- `tools/check_seal.py`: Check that a sealed study kept its seal: the question unchanged, the seal before every try, every try counted
- `tools/final_test.py`: The final test: one try of a sealed study, run once on the held-back data, judged by the sealed rule
- `tools/measures.py`: The owner's own count for the project's standing question: one definition, used by the referee and the world maker
- `tools/referee.py`: The referee: judges a study's proposal with the owner's own count, on months the study never saw
- `tools/luck.py`: Luck: judge the best of many tries against the best that luck alone gives after as many tries, and ask whether the result lives on a few days
- `tools/score.py`: Score a forecast with the owner's count, always beside the floor: the simple rule it has to beat
- `tools/check_score.py`: Check a score and its bar before anyone forecasts: can the best possible forecast pass it, and can luck?
- `tools/walk_forward.py`: Walk a forecast forward month by month: each month forecast by a model trained only on the months before it
- `tools/model_io.py`: The one way a model talks to the walk: fit once on the training file, then forecast one hour at a time
- `tools/check_leaks.py`: Check that a program never uses the future: cut the tables after a moment, or plant other values after it, and nothing it said about earlier cases may change
- `tools/check_readings.py`: Find readings that are too good to be true: a column that tells the next hour too well was probably made from it
- `tools/make_world.py`: Make a world for the simulator: made-up tables in the project's own layout, with an answer the owner knows
- `tools/simulator.py`: The simulator: fly the research desk in made-up worlds whose answer the owner knows, before trusting it with real data
- `tools/spread.py`: Many analysts, one question: read the answers of K Docs who studied the same world without seeing each other's work
- `tools/blind.py`: Blind the tables before an agent studies them: real names and dates replaced, so a model cannot remember the answer
- `tools/autopsy.py`: The autopsy: what a forecast gets wrong, case by case, then in groups written as rules, then only what is beyond luck
- `tools/desk.py`: The desk: Doc and Nitpick take turns on one study, from one question, until nothing is open
- `tools/check_thread.py`: Check a study's THREAD.md, where Doc and Nitpick talk, and list the findings still open
- `tools/findings.py`: What the desk knows: a register of findings made only from the referee's openings, each in force until a later opening retires it, and a check that a report cites only findings in force
- `tools/charter.py`: The charter's check: a drafted question is INSIDE the owner's charter (every clause met) or OUTSIDE (the clause broken)

## Disk: a look every ten minutes whether there is still room, rules for what may be thrown away and when, a trash that keeps it a week, and a budget for heavy programs

Book: 24, 30, 55

- `tools/space_watch.py`: Is there still room on the disk? A plain program that looks every ten minutes
- `tools/tidy.py`: Tidy: what the crew's work leaves behind, measured; what may go, decided by written rules; every delete in two steps
- `tools/run_budget.py`: Run one program under a budget of memory and time, and write down what it used

## Releases: a tool gets a card before code, tests that carry the card's names, and a version that never changes

Book: 8

- `tools/release.py`: Release a tool: copy a tested, committed candidate into released/<name>/<version>/, which never changes again
- `tools/check_released.py`: Check that no released tool has changed, that none has been removed, and that every study names an exact version
- `tools/check_trace.py`: Check that every tool with a card is built the lab's way: requirements, hazards with guards, every requirement proved by a passing test, and, for level C, a review of the version in use

## Money: for a trading desk only: paper trades with every cost, the owner's limits before every order, how much, and when to stop

Book: 43, 44, 45, 46, 47

- `tools/trade.py`: The owner's money count: turn a forecast try into trades with a stop and every cost, and judge the money as the owner judges a strategy
- `tools/paper.py`: Paper trading: the decision rule run on hours as they arrive, every decision written before its outcome exists, in a ledger no one can rewrite
- `tools/limits.py`: The owner's limits, checked before every order of the paper account is written
- `tools/size.py`: How much: size every trade so that its worst known loss is the same share of the account, and see what bigger bets do to the account, by resampling the trades' days
- `tools/stop_rule.py`: When to stop a decision rule: a line written before the first live trade, from what the paper months promised

## Exam: small jobs with a known answer, run before and after every change of the model; the same for an ability, with it and without it; and what each run cost

Book: 11, 13, 56

- `tools/canary.py`: Run the canary jobs: two small fixed jobs with known answers, run by Doc at night in a scratch copy of the project
- `tools/versions.py`: Which model and which Claude Code version each recorded session ran on, and whether that is what the team checked
- `tools/cost.py`: What the crew costs: tokens and minutes per agent, per study and per week, from the night runs' records
- `tools/context_report.py`: What filled each agent's context, request by request, read from the session records
- `tools/tool_audit.py`: How the crew used its tools, read from session records: what failed, what was repeated, what flooded the screen
- `tools/evals/run_arm.py`: Run one arm of a skill test: usage run_arm.py <kit> <with|without> <work folder outside the lab> [scenario ...]. why: book chapter 13
