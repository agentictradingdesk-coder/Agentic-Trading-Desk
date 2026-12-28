# Try it in ten minutes

No AI, no account, no market data, no cost. You need git and Python 3.11 or newer; on Linux also `bubblewrap` (it is the lock a
model runs behind). Every command writes into a new folder beside this one. Delete those folders when you are done.

```sh shown-only
git clone https://github.com/agentictradingdesk-coder/Agentic-Trading-Desk.git
cd Agentic-Trading-Desk
```

A program runs every command on this page and compares what comes out with what stands here: `python3 tools/run_page.py docs/TRY_IT.md`.

## 1. A night when nobody was there

The lab works at night. In the morning one program reads what the night left behind and says whether eleven promises were kept
([ops/MORNING.toml](../ops/MORNING.toml)). Here is a made-up night:

```sh
cp -R ops ../a_night
python3 tools/night_world.py make ../a_night --day 2026-12-01 --until 2026-12-02T07:00
python3 tools/morning.py --ops ../a_night --day 2026-12-01
```

```text
GREEN: 11 met, 0 breached, 0 not measured (of 11)
```

Now the same night with one thing wrong. Something was missing in the recording at three in the morning, and nobody wrote it down:

```sh
cp -R ops ../a_bad_night
python3 tools/night_world.py make ../a_bad_night --day 2026-12-01 --until 2026-12-02T07:00 --fault '{"kind": "R2", "hour": "2026-12-01T03:00"}'
python3 tools/morning.py --ops ../a_bad_night --day 2026-12-01
```

```text
RED: 10 met, 1 breached, 0 not measured (of 11)
R2 | gaps marked | BREACHED | … holes without a mark: 2026120103 BTC 1
```

It names the promise, the hour and the coin. Try `R1` or `R9` instead of `R2`.

**And who does something about it?** Not a person, and not an AI either. Every member of the crew has a keeper, a program that looks at
fixed times whether everything is as it should be. What it knows, it repairs. For the rest it wakes somebody. Before anybody changes a
keeper, it has to pass all the bad nights that the lab has ever written down, and many of them really happened. Play them all. It takes
about a minute:

```sh
python3 tools/bad_nights.py
```

```text
C02  The night of 7 December: the clock of the build stood still after midnight, and every worker was dead
C18  The morning of 8 December: one program ran away with 25 gigabytes
… everything was right.
```

One of them in full, with everything that the keeper had to do right:

```sh
python3 tools/bad_nights.py tidy C18
```

```text
ok        second minute: MEMORY_ALARM, one case to tidy
ok        the case tells Tidy to follow P3 and never stop a process
```

## 2. An agent looks for a pattern, and you hold the answer

To know whether an agent can find something, you need a market where you know what there is to find. This makes one: five coins,
nine months, no real price in it. In this market one kind of sharp drop comes back more often than the others. An agent studied it in
December 2026 without being told which kind, or whether there was one at all. Its finished study is copied in:

```sh
python3 tools/try_market.py ../market_lab
cd ../market_lab
```

```text
the lab is ready: …
```

**Read what it did.** The question the owner wrote is in `work/world-question/QUESTION.md`, the report in `REPORT.md`, the four tries
in `TRIES.md`. The first two models it planned did worse than guessing the average. The fourth try passed the bar by a little, and the
report says so in its first lines: "Proposed, not found".

**Is every number in the report real?** A program looks each one up in the file it came from:

```sh
python3 tools/check_report.py work/world-question
```

```text
all PASS
```

**Could it be luck?** The outcomes are shuffled a thousand times. How often does a shuffled market do as well, once all four
tries are counted?

```sh
python3 tools/luck.py work/world-question run_004
```

```text
charged for 4 tries: corrected chance 0.0040 (must be under 0.05)
PASS
```

**Count everything again.** This runs the four tries once more and compares every line:

```sh
python3 tools/recount.py work/world-question
```

```text
FAIL  results/run_004.csv: the rerun gives the same file (first difference … -2.1280 … -2.1375
4 FAIL
```

It says FAIL, and it should. After this study the lab closed a hole: one drop in the last hour of February was used to learn from,
although its outcome was only known in March. Today's count leaves it out, so the result is 1.746 percent and no longer 1.748. The
difference is tiny, and the program still refuses to call the two the same. That is its job.

**Now look at the answer.** What did the agent propose, and what was hidden in this market?

```sh
cat work/world-question/results/run_004.cmd
grep planted ../market_lab_answer.json
```

```text
--cell after_news:yes --cell book_thin:no
"planted": "after_news=yes & book_thin=no"
```

It is the same kind of drop. The agent found it, and it did not claim more than it knew.

```sh
cd - > /dev/null
```

## 3. Start a team of your own

The same parts work for any project. This starts one for a bakery:

```sh
python3 tools/new_team.py ../bakery --name "Corner Bakery" --goal "Throw away less bread" --subjects NORTH,CENTRE --subject-field shops --subject-word shop
```

```text
check_setup: all PASS
check_drift: no drift: every shared file is the same
```

You now have the rules, the roles, the locks, the forms and the checks, and no data yet. [The starter kit](../starter/README.md) says what
to do next, and how to take only one piece of it into a project you already have.

## 4. Bring an idea of your own

Do you believe that something in a market happens again and again? [The strategy guide](../strategy_guide/README.md) takes the idea and a file with prices, and
goes with you from question to question until there is a rule that held, or an honest no. Its front page has a study you can run in a minute.

## 5. Go away for three weeks

What does a house do that has to run alone? This one is a flower stall, and its agent orders the flowers. Three weeks go by in a few seconds:

```sh
python3 starter/examples/three_weeks/play.py
```

```text
Mon 15 Feb  nothing sent  nobody is at home: "button" is out of date: done on Mon 8 Feb, good for 7 days   RED: stall_planner
YOUR FIRST HOUR BACK …
```

[What happened there](../starter/examples/three_weeks/README.md), day by day, and why one line is red although everything runs.

## 6. What stands, and what is only planned?

People draw the house that they want. Ours is on [one sheet](SHEET.md), and a person has drawn that too. But the words "stands" and "planned" on it come from a
program. It runs the proof of every room, and it reads out of the programs themselves which room really takes something from which other one. That takes about a minute:

```sh
python3 tools/sheet.py check
```

```text
PASS: 10 rooms, … 12 of 15 stand, and the house looks as it is drawn
```

On the back of the sheet stand five things that must never happen. A sentence alone stops nobody, so each of the five has a program that can say no. Here each
of them is shown a good case and a bad one:

```sh
python3 tools/tests/say_no.py
```

```text
all right  An answer has seen the day that it is about
           tools/check_leaks.py says no: 18 cut(s) show the program used the future
5 of 5 let the good case pass and say no to the bad one
```

And before anybody repairs something, one question: what hangs on it?

```sh
python3 tools/sheet.py touches tools/limits.py
```

```text
tools/crew/limits.py belongs to: The decisions
Further on, everything in these rooms hangs on it: The last door, What you see
```

[Does it run by itself?](RUNS_ITSELF.md) asks this lab six more questions, and shows the program behind each answer.

## 7. The test that the lab runs on itself

At home the lab tests its own programs with one long file, `tools/tests/run_tests.py`. It has more than a hundred parts, and in each of them somebody has planted a
mistake whose right answer is known. Most of it runs on your computer too, part by part. Here are two parts: the mail between the agents, and the rule that nobody
stops a program that belongs to somebody else:

```sh
python3 tools/tests/run_here.py KG1 IB1
```

```text
right  KG1 … 6 checks
right  IB1-IB14 … 15 checks
All right: 2 parts, 21 checks.
```

With the word `quick` instead of the two names it runs everything that takes less than 20 seconds a part. `list` says what each part is about, and what it waits for
when it cannot run here.

## 8. Four markets whose answer you know, and one hour of the night

In two of these four markets one kind of fall comes back more often than the others, and in two there is nothing to find. You know which. The referee does not:

```sh
python3 examples/four_markets/example.py ../four_markets
```

```text
planted book_thin=no & weekend=yes; right answer: yes
planted nothing; right answer: yes
planted nothing; right answer: yes
planted book_thin=no & weekend=yes; right answer: no
ALL DONE
```

[Why the last one says no](../examples/four_markets/README.md), and why that is the price of never saying a wrong yes.

The other half of a lab is the data. [One hour of data](../examples/data_hour/README.md) plays a made-up exchange, lets the lab's real recorder listen to it, and turns the hour
into files and prices. If you like, something breaks in the middle, and you find out what. It needs three packages (pyarrow, pandas and numpy), so it stands on its own page.

[Everything else that runs on your own computer](../examples/README.md) is on one list.

## 9. An investing firm, and a profit that is too good

One of its agents has found a company that looks cheap. Another one takes the numbers out of the annual report, and they do not add up:

```sh
python3 firm/example/first_case.py ../first_case
```

```text
the keeper: NOT YET. Step 1 of 3: find the numbers, try 1 of 3.
revenue - operating costs is 684 - 612 = 72, and you say 110
says no: A third of this profit came from selling a factory
says yes. pearl-has-orders is on case now
The record has 669 lines, and 13 of them are signatures
```

That takes half a minute. A program plays the agents and the people here, so that everybody sees the same case. [The desk](../firm/README.md) is made for your own
agents, and it needs you: nothing gets money there until people have signed.

## 10. Forty shares, but how many bets?

A fund holds forty companies from twelve industries, and none of them is bigger than four percent. How many bets are that?

```sh
python3 firm/problems/demo.py bets ../bets
```

```text
try 1. The keeper: NOT YET.
every name of groups.csv is in reasons.csv:  Basil is missing in reasons.csv
It looks like 37.0 bets. It is 3.9.
16 names hang on one customer: 46.9% of the money, and 75.7% of what was lost on the ten worst days.
```

That takes five seconds. There are [five more of these problems](../firm/problems/README.md), and the page says how you do each one with your own files.

## What you have not seen here

These commands show the programs around the agents, not the agents at work: that needs Claude Code and an account. The live services
need a market feed, and the decision system is not public. [How the book maps to this repository](BOOK_MAP.md) says, chapter by
chapter, what is here in full, what in part and what is missing.
