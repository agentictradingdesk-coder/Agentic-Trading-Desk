# A desk for a firm that works with AI agents

**Agents think. Programs enforce. People sign.**

An AI agent can read a hundred company reports before breakfast, try a rule on four years of prices, and write tonight's orders. It can also take last year's number, try forty rules and show you the lucky one, or buy ten times too much because
of a comma. And when your investors ask who decided that, "the AI" is no answer.

This is a desk where agents can do that work for a trading or investing firm, and where such things do not get through. It is a folder on your computer with four things in it:

| | |
|---|---|
| **One page of rules** | who may do what, how an idea earns its money, which limits hold, who signs. In plain words. It counts once people have signed it |
| **A road for every idea** | from a thought to paper, to a little money, to all of its money. Up only with proof and signatures. Down is always free, at once |
| **Limits for every order** | its size, its price, one name, all together, how many a day, how much may be lost. An order that breaks one does not go out. After a loss that is too big everything stops by itself |
| **A record that shows every change** | every step, every no, every signature. The desk makes a page from it for your investors: who decided what, and what they knew when they did |

It fits a fund, a family office, a trading firm, or two people with an account. Nothing to install, no database, no internet, and no AI inside of the programs. It never talks to a broker: it writes the orders that may go out into a file, and your own
system carries them.

![The page of the desk: where every idea stands, and how the money goes](docs/pictures/desk.png)

## See it first

**The first company of an investing firm**, half a minute:

    python3 example/first_case.py /tmp/first_case

The analyst finds a company that looks cheap. The reader takes its profit out of the annual report, and does not get far:

```
the keeper: NOT YET. Step 1 of 3: find the numbers, try 1 of 3.
   - operating profit: revenue - operating costs is 684 - 612 = 72, and you say 110.
     One of them is from another year, another line, or has the wrong sign
```

The other 38 million came from the sale of an old factory, once. The skeptic writes that down as a strong reason against it. Ben, who signs, sees it in the question and says no. A second idea for the same company gets through: first with a little money, then,
after the next report, with more. Months later its largest customer leaves, the case had said what happens then, and all of it is sold.

**Four months of a trading firm in which everybody cheats**, a minute and a half:

    python3 example/year.py /tmp/four_months --days 80 --cheat

Both leave a whole desk behind. Open `desk.html` and `proof.html` in there.

## 53 ways to cheat

In the second example somebody tries to get around the rules, [53 times](example/cheats.py). Some of them:

| Somebody | The desk |
|---|---|
| finds a rule that is the best of many, and says it was the first one | "after 126 tries luck looks this good 100.0% of the time, and 5% is the limit" |
| buys a share that the rule of its idea does not want tonight, because it looks so cheap | "the rule of falls-come-back does not want to buy ACORN tonight" |
| says yes alone to an idea of their own agent | "It still needs somebody other than Ann" |
| changes the rule of an idea after it got its yes | "It is back at the beginning, and what it held is closed" |
| asks every day whether an idea keeps its promise, until luck says yes | "whoever asks every day gets a yes by luck" |
| writes a yes of Ben into the record | "the signature is not theirs" |
| makes an order three times as big on its way to the broker | "order 1405 was for 36 ELDER, and 108 were traded" |

Some of this can only be noticed and not prevented: whoever sits at your computer with your password can write into any file. Then the desk stands still until people have found out what happened.

## What your agents can do there

Everything an agent does at the desk is an **ability**: a program that counts, a page of settings that says the steps and when each one is right, and a keeper that lets nobody jump over one. [Fourteen are ready](abilities/README.md):
check the prices of the day, read the market, read a report, write the morning page, try a rule, check the trades of a test, argue against an idea, look whether it keeps its promise, and six more for the problems below.

One of our own AI agents sat down there for an evening and did the work of all five. It wrote one number from memory: +0.51%. The file said +0.53%, and the keeper sent it back.

What your firm does in its own way, you build: say **"Build me an ability that..."**, and the guide asks you eight questions.

## Six hard problems, one computer

What do these agents get done that people do not? [Six problems](problems/README.md) that keep trading and investing firms busy for days, each solved from the beginning to the end on made-up data whose answer we know:

- **"This backtest is too good."** It is run again on a changed future. If its past changes too, it has seen tomorrow
- **"The broker says something else."** 65 differences in a month, 56 of them only written another way, 9 real mistakes
- **"300 company reports by tomorrow."** 3,600 numbers in one night, 53 short questions for a person, no wrong number left
- **"40 shares, but how many bets?"** It looks like 37 and is 4, because one customer stands behind sixteen names
- **"What does an order really cost?"** The bill says 0.01%. It is 0.34%
- **"It fell 15% today. Does it come back?"** It depends on why, and the reason has to be written down before anybody looks at what came next

Your broker and your order system call everything something else? [That is what bring-your-file is for](problems/README.md#with-your-own-files).

## Set up yours

In [Claude Code](https://code.claude.com/docs/en/overview):

    /plugin marketplace add agentictradingdesk-coder/Agentic-Trading-Desk
    /plugin install trading-firm@agentic-trading-desk

Then say **"Set up a desk for us"**. It asks eight questions: what you trade, how much may be lost, who answers for it, what agents should do, what has to be true before money goes in, which orders you want to see, how an order gets to your broker, and
who will ask you for proof. It writes the page with you and leads you through the first evening. You type your passphrase yourselves, in a terminal of your own. No agent ever sees it.

**Another AI, or none?** Everything works in a terminal, and agents get their tools through MCP:

    python3 desk.py start my-desk              # a trading firm. With --investing: one that owns a few companies for months or years
    cd my-desk                                 # open DESK.toml and make it yours
    python3 ../desk.py key Ben                 # everybody who signs, each for themselves
    python3 ../desk.py page                    # asks for the signatures under it
    python3 ../desk.py sign Ben

You need Python 3.9 or newer and openssl. A Mac and a Linux computer have both.

**What to do in the first weeks**, day by day, until the first money goes in: [First weeks](docs/FIRST_WEEKS.md).

## An evening at the desk

| When | Who | What |
|---|---|---|
| after the close | your data program | puts the new prices into `data/in/` |
| | an agent, the watcher | finds what is strange in them, and why |
| | the desk | counts the day, and stops what has to stop |
| | an agent, the trader | writes the orders that the ideas want. If a program can follow the rule, no AI is needed: `desk.py tonight` |
| | the scout, the tester, the skeptic | look for ideas, count them again, argue against them |
| in the morning | people | `desk.py todo`: read, then sign or refuse |
| | your order program | carries `orders/to_send.csv` to the broker, and brings `orders/fills.csv` back |

How much is that for people? In the made-up year there was something to sign on 102 of 250 days, 111 signatures in all. 94 of them were Ann's, under the orders of the evening.

## Does it bring anything?

That can only be measured where the truth is known. So we made a market: sixty shares, four years. Three things are in its prices that can be found, a fourth is too rare, a fifth was there for years and is gone. An agent brings 25 ideas, and most of
them are luck. We let the same year run three times in four such markets: with the desk, with nobody who asks, and with nothing but the honest test (the ability check-the-trades).

| Made-up market | With the desk | Nobody asks | Only the test |
|---|---|---|---|
| 1 | +0.98%, better than all shares by 0.83% | +3.44%, worse by 0.91% | +4.00%, better by 2.03% |
| 2 | +0.40%, better by 0.72% | +4.94%, better by 0.34% | +5.81%, better by 3.24% |
| 3 | +0.20%, better by 0.16% | +2.67%, better by 0.28% | +1.16%, better by 0.28% |
| 4 | 0%, no idea got money | -4.51%, worse by 1.72% | -1.00%, worse by 0.28% |
| The worst moment in all four | **-0.04%** | -5.03% | -1.00% |

"Better than all shares" means: than the same money in all sixty of them on the same days. That is what the ideas themselves brought.

How to read it:

- **The honest test does most of the work.** If you take only one thing from here, take that one.
- **The road costs a part of the gain in the first year.** An idea trades sixty days on paper, then with little money. In exchange nothing ever lost much.
- **It says nothing about your ideas.** A road does not make an idea true. It makes sure that being wrong stays cheap.

You can count it again: `python3 example/year.py /tmp/a_year --market 1` takes two minutes.

## What it costs

The programs cost nothing. The agents cost what your AI costs: the line that starts one has a ceiling of 5 dollars an evening in it, turn it as you like. Limits, the count of the day and the stop need no AI, and go on when it is down.

## What it does not do

- **It decides once a day**, with the prices of the day, in one currency. It is not made for trading within the day.
- **It is no lawyer.** But the questions that investors and regulators ask today are here, 22 of them, each with where the desk has the answer and what stays for you: [They will ask](docs/THEY_WILL_ASK.md).
- **It is no wall by itself.** `desk.py check` tells you how well it is locked on your computer, and what would be better.
- **It says nothing about how good your agents are.** In the examples they are played by a program, so that everybody gets the same year. You will see it on paper, before any money moves.
- **It gives no advice** on what to buy or sell.

## Check it yourself

    python3 -m unittest discover -s tests

About two minutes. They play the made-up firm with all 53 ways to cheat, and type a whole first evening into a real terminal.

## What lies where

| | |
|---|---|
| `desk.py` | every command. `python3 desk.py help` shows them |
| `begin/` | two desks to begin with, trading and investing: the page of rules, and for each agent a page about its job |
| `abilities/` | the ability builder, and the fourteen that are ready |
| `problems/` | six hard problems, each solved from the beginning to the end |
| `docs/` | the first weeks, and what they will ask |
| `example/` | the first company, the made-up year, the ways to cheat |
| `parts/` | the programs behind the desk: the record, the signatures, the money, the page |
| `skills/`, `hooks/` | the guides for Claude Code, and the guard that keeps an agent from signing |
