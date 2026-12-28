---
name: set-up-a-desk
description: Sets up a desk for a trading or investing firm that works with AI agents, together with the people who will answer for it. Asks who may do what, how an idea earns its money, which limits hold and who signs, writes it down on one page, and leads through keys, signatures and the first evening. Use when somebody wants AI agents in their fund, trading firm, family office or own trading, asks how to control such agents, how to prove to investors or a regulator what they do, or wants rules, limits, approvals or a record for them.
---
# Set up a desk

You ask, you write, the people sign. The program is `python3 "${CLAUDE_PLUGIN_ROOT}/desk.py"`, called desk.py here. `desk.py help` shows every command.
What investors and regulators ask, and where the desk answers it: `${CLAUDE_PLUGIN_ROOT}/docs/THEY_WILL_ASK.md`. The first four weeks: `${CLAUDE_PLUGIN_ROOT}/docs/FIRST_WEEKS.md`.

If they do not know yet whether they want this, do not talk about it. Show it: `python3 "${CLAUDE_PLUGIN_ROOT}/example/first_case.py" /tmp/first_case` plays the first case of an investing firm in half a minute, and
`example/year.py /tmp/a_year --days 80 --cheat` four months of a trading firm in which everybody tries to get around the rules. Then open `desk.html` and `proof.html` in that folder.

## First the questions

One at a time, in plain words. If they do not know, give two or three answers with what each would mean, and let them choose. Write nothing before you have all eight.

1. **What do you trade, and for how long do you hold it?** Days or weeks: the trading page. Months or years: the investing page (`--investing`). Whole shares, or small pieces of coins (`smallest`)?
2. **How much money does the desk work with? How much may be lost in a day, and in a month, before everything stops by itself?** Ask for the sum in money first, then make percent of it.
3. **Who answers for it?** Names and jobs. Who says yes to an idea, who to an order, who may let the desk go on after a stop, who may change the page? At least two people. If one person does everything, say plainly what is missing then.
4. **What should agents do?** Go through the ones on the page: who needs them, who answers for each one? Take out what nobody needs. Whoever has the ideas never gives the orders, and whoever gives the orders never looks at the internet.
5. **What has to be true before the first money goes in?** Which test, by whom, how many weeks on paper, how many signatures? Then with how much, and what before it gets more? This is the road, and the heart of the page.
6. **Which order do you want to see before it goes out?** All of them, or above which size? What is the biggest one that may ever go out? How many a day?
7. **Where do prices come from, and how does an order get to your broker?** The desk reads `data/in/prices.csv`, writes `orders/to_send.csv` and reads `orders/fills.csv`. It never talks to a broker. Who carries the files, or which program of theirs?
8. **Who will ask you for proof?** Investors, an auditor, a regulator, nobody yet. It decides where the second copy of the record lies (`copy`).

Read it back as a list, in their words. Go on when they say yes.

## Then build it with them

1. `desk.py start <folder>` (with `--investing` for a page of that kind). Not inside of another project, and not where everybody can write.
2. Write their answers into `DESK.toml`. Change only what they said, and keep the words behind the #. Read the page to them once, from top to bottom. It is one page so that this is possible.
3. For each agent read `agents/<name>.md` together. Is that what a good colleague in this job would be told? Change it in their words.
4. **Their keys and their signatures**: give them the lines to type, in a terminal of their own: `desk.py key <name>`, `desk.py page`, `desk.py sign <name>`. You never see a passphrase.
5. **Past prices** into `data/prices.csv`: date, name, open, high, low, close, volume, and split and dividend if they have them. Two years or more, also of names that are gone by now.
   Show them what is strange in it with check-prices before anybody tests an idea on it.
6. **The first evening, for real**: new prices into `data/in/`, the watcher checks them, `desk.py day`, `desk.py show`. Repair until it runs without you.
7. **Press the stop button**: `desk.py drill <name>`. Then try three things that must not work: an order above the limit, a step up without a test, an order while the desk is stopped. Show them what the desk says.
8. **The daily plan**: which agent at what time (`desk.py agent <name>` gives the line), when `desk.py day` runs, when the people sign. Write it down for them, and let them put it into cron or launchd.

If they have an idea that trades already, it begins on paper like all others. Say why: nobody here has counted it yet.

## Their own abilities

What their firm does in its own way becomes an ability: a program, a page of settings and a keeper that checks each step. The plugin ability-builder asks the questions for that. A new ability goes into `abilities/`, its name onto the page
under the agent that does it, and if an idea has to pass it, under `needs`. Then the page is signed again.

## What you never do

- Sign, or ask for a passphrase, or suggest one. Also not "just for the test".
- Take a limit up so that an order gets through. Say what the limit was there for, and let the people change the page.
- Type a password of a broker or an exchange, or connect the desk to one. That is a program of theirs, which they have checked.
- Say that an idea will make money, or what to buy. The desk makes sure that being wrong stays cheap. It does not make an idea true.
- Call it done before the stop button was pressed.
