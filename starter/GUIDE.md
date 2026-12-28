# How to fit the kit to a project (for the agent that does it)

You are in a plain session with the owner, not one of the crew. The owner wants this kit, or a piece of it, in a project of
their own. This page is the way to do it. `<kit>` is the folder `kit/` beside this page.

## Rules while you fit it
1. Ask one question at a time, in plain words, and wait. Never fill in an answer for the owner.
2. Change nothing that is there already without showing it first. When two files want the same place, join them by hand,
   show the result, and keep the stricter line each time.
3. Never make a limit softer to get something to work. Say what is refused, why, and what opening it would allow; the owner
   decides.
4. The programs in tools/ stay as they are. If a program seems to need a change for this project, look for the setting first
   (part 4). If there is none, say so: that is a fault of the kit, not a reason for a private copy.
5. Say what you did not check. A page that "should work" has not been tried.
6. These are the owner's, always: money, passwords, anything published, installing on their computer, the minute clock, and
   marking a question ready.

## 1. Which way
Ask what the project is and what should be different in a month. Then:

| the owner has | do |
|---|---|
| an idea, no folder yet | part 2: a whole project |
| a project, and one trouble with their agents | part 3: the piece that ends it (table below) |
| a project, and wants the whole crew in it | part 2 in a new folder beside it, and give the crew read-only sight of the old one (team.toml [read_reach]) |

| the trouble | the piece |
|---|---|
| "it did something I never allowed" | doors |
| "I have to start everything myself" / "they do not talk to each other" | mail, then clock |
| "it stopped in the night and nobody noticed" | keeper, clock |
| "in the night it was used up, and in the morning everything lay on my desk" / "for an hour it did not answer" | ai-away |
| "do I need another agent for this?" / "what are they all for?" | who |
| "may it do this without asking me?" / "I want to go away for two weeks" | alone |
| "everything runs, and nothing comes of it" | alone |
| "it answered another question than mine" / "the numbers do not add up" | questions |
| "it does not know what our words and numbers mean" | needs, numbers |
| "where is this file from, and are we allowed to use it?" / "on some days the numbers look odd" | origin |
| "every morning it starts from nothing" / "it works all night and gets nowhere" | state |
| "it tries the same thing again" / "why did we decide that?" | ledger |
| "it took the wrong file" / "nobody knows what we have, or what is missing" | index |
| "in the morning a table was half finished" / "it ran twice, and everything is in there twice" | night |
| "it is always sure, and often wrong" / "afterwards everybody has known it" | calls |
| "it takes the best of twenty tries for the truth" / "every round it finds the same thing again" | known |
| "it quotes an article that nobody has ever written" | sources |
| "we change one thing, and three others break" / "the plan says one thing, and the house another" | sheet |
| "it says it works, and then it does not" | fair-test |
| "it makes the same mistake again" | lessons |
| "I changed the model and it got worse" | exam |
| "the disk is full" | disk |
| "tools change under my feet" | releases |

## 2. A whole project
1. **The brief.** `python3 <kit>/tools/team_design.py brief BRIEF.md` writes ten empty answers. Ask for them one at a time.
   `check-brief BRIEF.md` until it passes. A deadline is a date, a budget is a number, a goal says what must be true.
2. **The team.** First the jobs, without names: everything that has to be done, a line each. Go down this list with every one of them and
   stop at the first that fits. Can somebody write down the steps beforehand? A program. Does it need thinking, and may one of the others do
   it? A box: a page of know-how with its programs (.claude/skills/). Is it a hundred pages of reading, and only the result matters? A helper for an
   hour. Only what comes back again and again, and nobody else may do, gets an agent of its own. There are three reasons why nobody else may:
   it needs a key that another must never have, it looks with fresh eyes at what another has made, or it cannot wait until another has finished.
   Then look how people do this work today (who does what in a shop, a newsroom, a lab), with sources, and write
   TEAM_DESIGN.md in the shape of `examples/flower_stall/TEAM_DESIGN.md`. Two to four roles are enough to start. Each has one
   job, its own place to write, someone who judges it who is not itself, and a source or "my opinion". Keep `caretaker` from the
   kit when the project will run by itself. `check TEAM_DESIGN.md BRIEF.md` until it passes.
3. **The owner's yes.** `proposal TEAM_DESIGN.md BRIEF.md` makes one page. Show it, ask its open questions, wait.
4. **Build.** `python3 <kit>/tools/new_team.py <folder> --name ... --goal ... --subjects ... --design ... --brief ...`. The subjects
   are what the work is counted by: shops, products, languages, customers. It must end with "check_setup: all PASS".
   Then `python3 tools/who.py check` in the new folder. It names what the design did not know about each agent: what wakes it, what it may decide
   alone, and what keeps it from doing what it must never do. A sentence on a page keeps nothing. Build a lock, or write "a wish" there, so that
   nobody takes it for one. crew/WHO.toml is the owner's: you propose the line, the owner writes it.
   Then `python3 tools/knock.py`: it knocks at every door on docs/DOORS.toml, once for each agent, and says who said no. Ask the owner which doors
   this project has besides: what must never be opened, changed or sent here, and by whom? A new agent, or a changed page: knock again.
   Then the sheet, docs/SHEET.toml, before anything else is built. The owner draws: what comes in, what each room hands on to the next, what goes out, and on
   the back what must never happen, one sentence for each room. You write it down and run `python3 tools/sheet.py build`. On the first evening nearly
   everything is "planned". That is right: "stands" is a word that a room gets from a program, when its proof has held.
5. **The owner's list.** docs/OWNER_TODO.md in the new folder: services to connect, open questions. Go through it together.
6. **The data**, if there is any: prompts/data_in_files.md or prompts/data_in_download.md in the new folder. Before the first file gets in, its source has a
   card on docs/ORIGIN.toml. You propose it, the owner reads what is allowed and writes the day beside it. `python3 tools/origin.py check` must pass.
7. **The first task**, with the owner watching: `tools/start_agent.sh <role> <task>`. Read what it did together before the next.

## 3. One piece into a project that is there
1. Look at the project first: its rules page (CLAUDE.md, AGENTS.md), .claude/, its folders tools/, prompts/, docs/, and what runs
   on a clock today. Say in five lines what you found.
2. `python3 import_piece.py show <piece>`: its files, its settings, what has to be fitted.
3. `python3 import_piece.py <piece> --into <folder>` shows what would happen. Nothing is written. Read the lines IN THE WAY:
   - **.claude/settings.json**: add the kit's deny lines to theirs, take over the sandbox block, add the hooks. Never drop one of
     their lines.
   - **CLAUDE.md / AGENTS.md**: put all rules in AGENTS.md, under 200 lines, and let CLAUDE.md hold `@AGENTS.md`. Leave out the
     parts about programs that were not taken.
   - **a program with the same name**: keep theirs, stop, and ask.
4. With the owner's yes, the same line with `--write`. It runs the piece's own check.
5. Do every line under "yours to fit", then part 5 for the agents that will use it.

## 4. What stays, and what you change
Everything about one project is on one page, team.toml. Nothing else in the kit names a project.

| section | what to ask or look for |
|---|---|
| [project] | the goal in one sentence, as something that must be true |
| [data] | which months the work may read. The months after them are held back for one last test. No data: leave it |
| [question] | what a study is about (shops, languages, machines), the units, the ways to split a result, words that hide a number here ("busy", "soon", "good") |
| [crew.writes] | for each agent the one place it writes. Two agents never share a place |
| [crew.forbidden_tools] | what each may not use. Whoever reads the web does not read private data; whoever checks does not edit |
| [inbox] | who has a mailbox, who takes what is stuck (flow_to), jobs at a fixed time ([[inbox.duty]], in UTC), and what the owner wants to be asked about (owner_is_asked_about): with MONEY and SAFETY there, an agent decides everything else itself and says what it did |
| [alarm] | how one line of text reaches the owner's phone or screen |
| [read_reach] | folders outside the project an agent may look at and never write |
| [connectors] | outside services: only what a job needs, read before write, each with its reason |
| [models], [usage] | the effort and the limit of one unattended run. Exact model names are in the role files, never "latest" |
| [tidy] | what may be thrown away, after how many days, and how it is made again |

Also yours: the role files (.claude/agents/), the start messages (prompts/), docs/CONVENTIONS.md (the meanings that hold
everywhere), and tools/proc/procedures/ (the steps the keeper checks).

The same three settings in three projects:

| | a flower stall | a translation office | a web shop's software |
|---|---|---|---|
| subjects | EAST, WEST | DE, FR, ES | cart, search, login |
| a step for the keeper | today's order sheet is there by 07:00 | every finished text has its second reader's page | the test run of the night ended well |
| what only the owner does | prices, buying stock | what is sent to the customer | what goes live |

## 5. What each agent needs, to think right and to get further
The fences stop an agent. They do not make it good. What makes it good is what is on its table when it starts, and what comes with
each answer it gets. Do this with the owner before anything runs alone.

1. **The fifteen questions.** docs/AGENT_NEEDS.tsv holds the questions every agent has: eight to think right (what was I asked, what
   does this number mean, what is not mine to decide, who tells me that I am wrong ...), seven to get further (what has been tried,
   where did we stop, are we getting closer ...). Go through them for this project. The answer is a place: a page, a program, a
   person. "In somebody's head" means that the agent will invent one. `python3 tools/agent_needs.py check` names the empty ones.
2. **A card for every number.** Each column of the project's tables gets one page in docs/numbers/: what is counted, over what time, in
   what unit, when it is known, what an empty field means, how it must not be read. You write the questions, the owner knows the
   answers. `python3 tools/number_card.py get <number> <subject> <when>` gives the card, the number, and whether it is a lot here.
3. **When each thing arrives.** Four ways: on the table (the start message), with the answer (a line that a program brings along), by name
   (the agent knows that it exists and fetches it), at the door (a program refuses until it is right). Put a thing as late as it can
   come and still in time. A rule that was broken twice moves one step closer to the door.
4. **One page for where a job stands.** work/<job>/PROGRESS.md begins with NOW: nine lines, replaced at every stop. What is a feeling, or
   history, does not belong there. Before the next run a program makes the last result again; if it comes out different, finding
   out why is the first task.
5. **A yardstick for each job.** work/<job>/YARDSTICK.toml: what is still missing, as one number that a program of the owner counts (not
   what has been done: that grows every night). After so many runs without progress the job stops and asks. Let the owner say what is still
   missing, as a number; if nobody can say it, cut the job smaller until somebody can.
6. **Two books.** What was tried, and what we have. `examples/two_books/` plays both with a small brewery.
   - The ledger (tools/ledger.py) begins empty and fills itself. Go through the owner's last three months together and write down the decisions that
     hold, each with its reason: the owner types those. What was tried before is worth a line for each, the failed ones first.
   - The index (tools/index.py): open the folder that everybody uses and count the files that are called "new" or "final 2". One page for each thing
     that there really is. You begin it with a program; the sentence "not to be mistaken for" comes from whoever made the thing. Ask for it.
7. **How sure is it?** An agent sounds the same when it knows and when it guesses. Look for one thing that it says every day about something still to
   come, and make a call of it on docs/CALLS.toml: what exactly, by when, what counts when it is equal, and which program looks it up. After a month its own
   list stands on the card before each new call: "when you said 90, it came 60 times". `examples/umbrella_stall/` plays a hundred evenings.
8. **What do many tries come to?** When a crew tries again and again to make one thing better, no single night decides. Write docs/KNOWN.toml with the owner before
   the first try: what is counted, against which yardstick, how much is worth having, and which part of the cases goes into the locked drawer. From then on a program
   says "a guess", "supported", "confirmed" or "refuted", and the next one reads that page before it begins. It takes three: one tries, another says what
   it means, a third has the key. The way of working is the ability `.claude/skills/next-round/`, with fifteen questions for the day on which nothing
   moves. `examples/what_sells/` plays it, and shows how often the page is right when the truth is known.
9. **Is it really there?** A model invents a source as easily as a sentence. So a source is an address, and the words for which you quote it: `<address> says "..."`.
   A program opens it and looks for the words. Another number, other words, or no such page: it does not count. Write with the owner, on docs/SOURCES.toml, which
   machines a program may ask without anybody. `examples/the_pile/` plays it with eight sources, and two of them hold.
10. **Where is it from?** You believe what you are handed, and so does every agent after you. Ask the owner five things about each source: who has written it down,
   is it complete and how would we notice, when was each number known, what may we do with it, and what happens when it ends? The answers are its card on
   docs/ORIGIN.toml, and an agent gets the card beside the first number. "What may we do with it" the owner reads in person, in the source's own words: may an
   AI read it, may a result be shown, may it be in something that is sold? Write the list of names on the first day, and take nobody off it who did badly. When there are
   two sources, one of them fills the table and the other one disagrees: `python3 tools/origin.py day <day>` names every line that is not from the first.
   `examples/whose_numbers/` plays it in a bakery.
11. **What hangs on it?** Whoever repairs something in the first room has to know what hangs on it in the third. `python3 tools/sheet.py touches <file>` reads it out of
   the programs themselves: who imports it, who starts it, who opens it, and which rooms come after. `check` finds every connection that nobody has drawn, and
   every room that is said to stand and does not. People draw the house that they want, and an agent believes the drawing. So give the check to the keeper, for
   every night (procedure P10), and let the owner read it first.

| | a wind farm | a manual in a new language | a leak in a town's water pipes |
|---|---|---|---|
| a source and its card | the turbine's own computer: a line every ten minutes, none while the line is down | the word list of the maker, version 3: not to be passed on | the meters of the houses, read by hand twice a year |
| a number and its card | oil 70 degrees: normal in strong wind, a warning on a calm day | 412 sentences: made with version 3 of the word list | pressure 3.1 bar: at night, with no pumps running |
| what is not the agent's | starting a turbine again | "door" or "gate" | digging |
| still missing | faults with no cause named | chapters that no person has read | streets where the leak can still be |
| a call | will turbine 7 stand still tomorrow? | will the reader send chapter 4 back? | is the leak in this street? |
| many tries about | which reading warns before a gearbox fails | which way of asking gives fewer mistakes for the reader to find | which noise in a pipe means a leak |
| what must never happen | a turbine starts while somebody is on it | a warning is missing in the new language | a street is opened, and nobody has asked where the gas runs |

## 6. Let it run by itself
Only when each agent has done its job well once with the owner watching.
1. **Duties**: one [[inbox.duty]] block for each job at a fixed time. Its text says what to do, which file to write, and what a
   finished job looks like.
2. **Steps**: for each thing that must happen, one procedure in tools/proc/procedures/caretaker.toml: a check, its clock, and the
   repair if a program can do it (docs/procedures/CARETAKER_PROCEDURES.md). Four kinds of check need no new code.
3. **The night's work**: whatever has to be made again every day, from fetching a file to the last table, goes on one page, docs/NIGHT.toml.
   Ask for each piece: which program, where does the result lie, what does it need, does it count on from the day before, how long can it
   still be fetched, does it leave the house? Then ask which faults a day may pass with. What the owner does not name stops the line. The programs
   are theirs: each writes to {out}, and says in its last line why it failed. `examples/egg_farm/` plays five nights.
4. **The alarm**: set [alarm] command and try it once with the owner looking at the phone.
5. **The clock**: the owner runs `python3 tools/clock.py install`; `status` a minute later.
6. **The big button**, before the first night. docs/BUTTON.toml: what has to stand still when something goes wrong, what goes on and why, and where does
   the owner go with their own hand? `python3 tools/big_button.py check` names what runs and stands on neither list. Then the owner presses it once with
   everything running, and reads the table: a program that was told to stop is not a program that has stopped. `copy <folder>` makes a second one on
   another disk. `examples/big_button/` plays it with six small programs, one of which writes "Stopped." and goes on.
7. **The hour without the AI.** Everybody here drinks from one glass, and it can be empty. Ask the owner two things: who drinks first when it is full again
   (team.toml [ai_away] first), and which windows do they leave open that nobody can wake for them (by_hand)? Then ask the program whether it knows the
   sentence that their AI says when it is used up: `python3 tools/ai_away.py read "<the sentence>"`. If it does not, the beginning of the sentence goes under
   used_up. That sentence often names a time, and it is not always true, so one agent asks again every hour, alone (look_again_minutes). `examples/empty_glass/`
   plays one night twice, without the program and with it.
8. **The page**: ops/board/index.html shows every message, who works on what, and what needs the owner.

## 7. Prove it
- `python3 tools/check_setup.py` says "all PASS" (a whole project), or each piece's own check passes.
- `python3 tools/knock.py` says "every door is as the page wants it". Then let one agent that really runs try three of the doors, and read what it got
  for an answer: the program asks your guards, and only reads what Claude Code itself has to keep shut.
- Break one thing on purpose, in front of the owner: take a file away that a step needs, and see the repair or the one case come.
- Send one message to an agent and see it answer.
- Change one value in a table behind a finished result, and see the next run refuse to start (tools/job_state.py open).
- One night with the owner's phone on. In the morning read ops/inbox/LEDGER.tsv and ops/proc/log.tsv together.
- Write in docs/BUILD_LOG.md what was fitted, what was refused, and what nobody has tried yet.

## 8. Weeks without the owner
Only when the nights of part 6 have gone well for a while. `examples/three_weeks/` plays all of it with a flower stall.
1. **The sentence on top.** docs/ALONE.toml, together with the owner. Whatever goes wrong, what is the worst of it, and what may it cost? Not "it
   is safe": nobody can check that. The number is one the owner can lose and still sleep.
2. **Because.** One block for each thing that makes the sentence true. "It cannot" is better than "it is locked in". Write down what rests on "it
   does not want to" or on "somebody says so" too, and see it crossed out: the sentence has to stand without it.
3. **The proof.** A command of theirs that ends with exit 0 when the thing is true, done again every morning. Best is an exam: send the door ten
   wrong things and two right ones. Three are there already: `tools/knock.py` (every door, for each agent), `tools/key_check.py` (no key lies
   about) and `tools/big_button.py tried 7` (pressed this week, and everything stood still). What only a person can see gets no command and a number of days; it says how long the house may run alone.
4. **Unless.** For each reason, what would make it false? Ask somebody who did not write the page, and give them a red pencil. What has no answer is
   written "open", and the owner signs it with the rest. Do not find a nice answer for the owner: an open line is worth more.
5. **Three lists.** What makes things smaller may always happen (stop, cancel, go back). What would need a yes, and may happen on a good day. What always
   waits. Whatever is on no list waits too.
6. **The door.** Each program that sends, pays, prints or publishes is started through it: `python3 tools/alone.py do <what> -- <the command>`.
   Look for other ways out of the house, and say which ones you found.
7. **Every job, by itself.** docs/BRINGS.toml: what does it bring, how often at the least, and how can a program see that somebody used it? Start with the
   jobs that think; they are the ones that a total hides.
8. **The owner's name.** `python3 tools/alone.py sign`, typed by the owner. You cannot do it, and you do not offer to.
9. **On purpose.** Let one proof go out of date, and see that nothing leaves. Stop one job, and see its line turn red.
10. **Back home.** `python3 tools/brought.py home` is the first page to read. The three words that the owner said every evening without noticing are in
   the list of what waits.

## 9. Later
- **Newer files of the kit**: `python3 import_piece.py update --into <folder>` shows what is newer. What the owner changed stays.
- **A new model or a new Claude Code**: `python3 tools/canary.py --label before`, change it, `--label after`, both in docs/CHANGES.md.
- **One more agent**: only after a night on which something went wrong, and after the list in part 2, step 2. The owner writes it into crew/WHO.toml with
  state = "new"; `python3 tools/who.py new <name>` shows the seven steps and which one is next: the night, the list, its page with "never" first, what
  keeps each line, an exam with planted mistakes, a week beside the old way, and a day on which you ask again what it is for.
- **One less**: `python3 tools/who.py smallest` says how few would do. When one goes, its keys come back first. The check finds each one that still
  works. Its page stays, and what was good in it becomes a box. After two weeks it asks whether anybody has missed it.
- **A project about markets or forecasts**: the pieces fair-test and money, and Parts 4 to 6 of the book. The program that walks a
  forecast through the months (tools/walk_forward.py) closes the sandbox of macOS around the model and does not run on Linux yet.
