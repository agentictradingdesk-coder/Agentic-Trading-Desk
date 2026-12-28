# The strategy guide

From a trading idea to a strategy, or to an honest no.

Having an idea is easy. This guide asks what has to be answered before an idea is a strategy: six questions about you, twelve about the
market. Your AI agent asks them one at a time, you answer in your own words, and small programs answer the rest from **your own prices**.
At the end stands a rule that held on prices nobody had seen, or a page that says why it did not. Most ideas end with a no. That no is
worth having before the money is in.

![The page of a finished study: what follows the event, could it be luck, what it did to the money, and the final test](examples/sharp_falls/map.png)

*The page the guide draws, here for [shares that do not exist](examples/sharp_falls/README.md), so everybody can check that the answer is right. A study with the
other ending: [the best of twenty](examples/the_best_of_twenty/README.md), a rule that looks wonderful and is nothing but luck.*

## Use it

In [Claude Code](https://code.claude.com/docs/en/overview):

    /plugin marketplace add agentictradingdesk-coder/Agentic-Trading-Desk
    /plugin install strategy-guide@agentic-trading-desk

Then say what you see: "I think shares that fall hard on a lot of trading come back within a week. Here are my prices." Or bring a file and
ask what it can tell you. You need Python 3.9 or newer (the one on a Mac is enough) and a table of prices: a date, a name and a closing
price, better with open, high, low and volume. Nothing to install, nothing leaves your computer except your talk with the agent.

## The questions

| | | Who answers |
|---|---|---|
| A to F | What do you want to trade? How long? How much may be lost? What is worth your time? What do you see? What stays closed? | you |
| 1 | What happens exactly? | you say it, the prices show five examples and how often |
| 2 | Why does it pay, and who is on the other side? | you, and one thing that must be true if you are right is tested |
| 3 | When does it work, and when not? | the prices |
| 4 | Which ones? | the prices |
| 5 | How much can you win, and how far does it go against you first? | the prices |
| 6 | When do you get in? | you, at a price you can really have |
| 7 | When do you get out, winning or losing? | you, and the prices show what a stop costs |
| 8 | What does it cost? | you |
| 9 | How much in each trade, and how many at once? | worked back from the loss you allow |
| 10 | Could it be luck? | the prices, with every try counted |
| 11 | Does it hold on prices nobody has seen? | one test, once |
| 12 | When do you stop using it? | a line from the past, drawn before you need it |

What each one is for and where people fool themselves: [QUESTIONS.md](QUESTIONS.md), with the studies behind it.

## What keeps everybody honest

- **The last 30 percent of the prices are locked away** on the first day. No program shows them, a guard stops the agent from reading them,
  and they are opened once, after a clear yes from you. What will count as a yes is written down before.
- **Every rule that was tried is counted**, by a program. Twenty tries make a lucky one almost certain, so the test gets harder with each.
- **The agent cannot tick a question.** The map comes from the evidence the programs wrote. When the rule changes, the old answers are open again.
- **Two more agents look before the last test**: one counts the result again with its own code, one looks only for what could be wrong.
- **Trades as they really go**: in at the next price you can have, not the one that told you to buy. Stop and target on one day: the stop
  counts. A price that opens beyond the stop is your price. Names that disappeared are in it.

## How often is it wrong?

Counted on 360 markets that a program made up, because only there the right answer is known:

| In the market | The guide said |
|---|---|
| a comeback of 4 percent after sharp falls | found in 33 of 40 markets |
| a comeback of 2 percent, close to what luck can do with this much data | found in 16 of 40 |
| nothing, one rule tried | a wrong yes in 2 of 240 |
| nothing, the best of twenty rules picked | no wrong yes in 40. With only that one counted, luck would have passed as skill in 7 |

How it was counted, and everything that went wrong on the way: [tests/RESULTS.md](tests/RESULTS.md).

## Try it without an agent

Everything on this page runs by hand too. First some shares that do not exist, with a comeback after sharp falls hidden in them:

```sh
python3 strategy_guide/examples/make_prices.py ../prices.csv --seed 11 --effect 3 --names 80 --days 1200
python3 strategy_guide/guide.py look ../prices.csv
```

```text
80 names, one row for each day, from 2021-01-04 to 2025-08-08
I suggest the last 30 percent
```

Then a folder for the study. The two pages come filled in from the example, so you can go straight to the prices:

```sh
python3 strategy_guide/guide.py start ../my_study
cp strategy_guide/examples/sharp_falls/PERSON.toml strategy_guide/examples/sharp_falls/RULE.toml ../my_study/
python3 strategy_guide/guide.py data ../my_study ../prices.csv
python3 strategy_guide/guide.py can ../my_study
```

```text
Closed until the final test
What these prices can tell you
```

Now the questions, one after the other. Each command says what it found and what comes next:

```sh
for q in event after why try luck doubts when which size stop; do
  python3 strategy_guide/guide.py $q ../my_study || exit 1
done
```

```text
separate times
What follows, from the first price you can have
So: luck alone does this in
stop below, percent of your money
```

And the last one. The first line says what to expect, the second opens the closed part, once:

```sh
python3 strategy_guide/guide.py final ../my_study
python3 strategy_guide/guide.py final ../my_study --yes "yes, open it"
python3 strategy_guide/guide.py end ../my_study
```

```text
Written before the look
YES: … percent for each trade on prices nobody had seen
written to STRATEGY.md
```

Open `../my_study/MAP.html`. Then do it again with `--effect 0`, where nothing is hidden, and see where it stops.

## What it does not do

- No advice, no orders, no connection to a broker. It studies old prices and writes pages.
- It knows what stands in your table and nothing else: no news, no taxes, no order book, unless you bring them as a column.
- One rule at a time: one event, one way in, one way out. Up to about 3 million rows, minutes to weeks.
- The lock is a fence, not a wall. Somebody who wants to look into the closed part can. Then the last test proves nothing, and only they know.
- A yes is a yes for one stretch of time. Trade it on paper first, then small. [The desk](../firm/README.md) leads an idea along that road, with limits and signatures.

This guide is one part of a lab in which AI agents study a market every day: [the whole project](../README.md). The lab's own answers to these
questions, and its final rules, are not in here.
