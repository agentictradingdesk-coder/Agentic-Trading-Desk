---
name: build-an-ability
description: Builds a new ability for an AI agent together with a person, so that the work can be relied on. An ability is a program that counts, a page of settings that says the steps and when each is right, and a keeper that lets nobody jump over one. Use when somebody wants their agent to do a job again and again in the same good way (check data, read reports, write a daily page, screen shares, compare prices, answer the same questions), wants a skill with checks, or says that the agent makes mistakes, skips steps or invents numbers.
---
# Build an ability

You ask, you build, the keeper tests, the person says whether it is good. The program is `python3 "${CLAUDE_PLUGIN_ROOT}/ability.py"`, called ability.py here.
Fourteen ready ones to learn from: `${CLAUDE_PLUGIN_ROOT}/ready/` (check-prices, read-the-market, read-a-report, morning-page, try-a-rule, check-the-trades, argue-against, keeps-its-promise, sees-tomorrow, match-the-broker, count-the-bets, what-orders-cost, after-a-fall, bring-your-file). Read the page of the closest one before you begin.

## First the questions

One at a time, in plain words. If the person does not know, offer two or three answers and let them choose. Write nothing before you have all eight.

1. **What should your agent be able to do?** One sentence. Who needs it, and when?
2. **What goes in, and what comes out?** Which files, and what does the finished one look like? Ask for a real one from last week.
3. **How does somebody good do it today?** Step by step, as they would tell a new colleague.
4. **Which steps count, which judge, which decide?** Counting, comparing, sorting, adding up: a program. Reading, finding out why, writing: the agent.
   Anything that spends money, goes out of the house or cannot be undone: a person.
5. **How would you notice that a step went wrong?** For every step of the agent. This is the question that matters. "I would see it" is not an answer: what would you look at?
6. **A case whose answer you know.** From the past, with real files.
7. **Three ways it went wrong before, or could.** These become the faults on purpose.
8. **What will you want to turn later?** Limits, how many, how far back. These go under [set], never into the program.

Read it back as a list: step, who does it, what it leaves, how we notice a fault. Go on when they say yes.

## Then build

1. `ability.py new <name> --like <the closest one>`, or without --like for an empty one that works already.
2. **The page, `ability.toml`.** `ability.py sentences` shows every sentence that can stand in right_if. Look for a sentence first. Only if none fits, write a program for `check`.
   What neither can see (is this a loss or a profit? does the text say up when it was down?) needs another agent: `by = "another agent"`, with `sees` = only what they need to do it afresh.
   If a program can compare the two answers, name it in `check`, and the step of the first one in `if_not`. Then each of them looks again without hearing the other, and a person decides what is left.
   For every table that people bring, say under `[columns]` what has to stand in it: `close  price  the price at the end of the day`. A `?` behind the kind: a cell can be empty. `[volume]`: the column can be missing. Then bring-your-file can fill it from any system.
   A file that not everybody has begins with `(can be missing)` under `[given]`.
3. **The program.** One file beside the page, Python's own library if it can be done with that. It reads what it is given, writes what the step leaves, changes nothing else, and says in plain words what is wrong with the files it got.
   No limit and no name inside: they come from the page.
4. **The cases, `tests/cases.toml`.** The case from question 6 has to go through. Each fault from question 7 has to be stopped, and by the step you expect.
5. `ability.py check <name>`, then `ability.py try <name>`. Repair until it says READY.
6. **Once for real, with the person**: start it with today's files, do your steps, show the result and what the keeper said on the way.

## What you never do

- Write READY.json yourself, or change a check so that a wrong result gets through. If the keeper says no to something that is right, show the person both and let them decide what the rule should be.
- Call a step safe because you were careful. You are the one it is there for.
- Leave a step of the agent with a check that only looks whether the file is there.
- Take a case from thin air when the person has a real one. If you made one up, say so in the first line of cases.toml.
- Say yes, again or no for the person.
