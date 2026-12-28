# Abilities your AI agent can be trusted with

An AI agent says "done" when it is done, and also when it is not. It skips a step, takes last year's number, or writes down one that sounds right.
You notice it late, or never.

An **ability** is a job your agent can do again and again, and that you can rely on. It has three parts:

| | |
|---|---|
| **A program** | counts, compares and adds up. What can be counted is never left to the AI |
| **A page of settings** | says the steps, who does each one, and when it is right. In plain English, one page, no code |
| **A keeper** | leads the agent through the steps. It looks at everything the agent leaves behind, and lets nobody jump over a step |

The keeper is the same for all abilities, and there is no AI in it. You write the page, your agent helps you with the program.

## What it looks like

This is a step on the page of [read-a-report](ready/read-a-report/ability.toml), which takes the numbers out of a company report:

```toml
[[step]]
name     = "find the numbers"
by       = "agent"
ask      = "Read the report. For each number write one row: item, value, unit, and the whole sentence it stands in."
leaves   = "numbers.csv"
right_if = [
  "every item of wanted.csv is in numbers.csv",
  "every quote in numbers.csv stands in report.txt unless value is not found",
  "every value in numbers.csv stands in its quote unless value is not found",
]
```

The agent takes last year's costs from the right sentence. The keeper adds up:

```
NOT YET. Step 1 of 3: find the numbers, try 1 of 3.
   - operating profit: revenue - operating costs is 412 - 359 = 53, and you say 41.
     One of them is from another year, another line, or has the wrong sign
```

It repairs it, and only then the next step opens. After three wrong tries a person is asked.

## Fourteen that are ready

**For every day**

| | What it does | What gets caught |
|---|---|---|
| [check-prices](ready/check-prices/ability.toml) | Finds what is strange in new prices, measured by each name's own past. The agent finds out why, with a link | a split nobody noticed, a frozen price, "probably news" |
| [read-a-report](ready/read-a-report/ability.toml) | Takes the numbers you want out of a report, each with its sentence. A second agent reads it again without knowing the first answer | last year's number, a made-up quote, a missing minus |
| [morning-page](ready/morning-page/ability.toml) | One page on your positions: what moved, what it brought, why. A person signs it | a wrong digit, the news of another company, a promise about tomorrow |
| [read-the-market](ready/read-the-market/ability.toml) | Turns today's numbers into words measured by each name's own past, and answers your questions with them. Two agents answer, and only where both say the same it counts | a reading that says something else, an answer without a reason |
| [try-a-rule](ready/try-a-rule/ability.toml) | You write a rule in a plain sentence, it is tried on the past with every setting you name, and all of them are shown | a hundred tries until one looks good, a rule that only its owner understands |
| [check-the-trades](ready/check-the-trades/ability.toml) | Counts the trades of a test again from the prices, and says what is left after costs and luck | a price that nobody ever got, a trade decided before anybody could know, the luckiest of forty |
| [argue-against](ready/argue-against/ability.toml) | Looks for the strongest reasons why an idea is wrong. Another agent says how strong each one is | "markets can change", reasons that nobody can check, an owner who calls them all weak |
| [keeps-its-promise](ready/keeps-its-promise/ability.toml) | Compares what a strategy really traded with what its test had promised | a test that was too good, trades that do not follow the rule |

**For hard problems**, each shown from the beginning to the end in [six hard problems, one computer](../problems/README.md)

| | What it does | What gets caught |
|---|---|---|
| [sees-tomorrow](ready/sees-tomorrow/ability.toml) | Runs your backtest on a changed future. If its past changes too, it has seen tomorrow. An agent finds the line and repairs it | an average that reaches ahead, a setting chosen at the end, "I looked at the code, it is fine" |
| [match-the-broker](ready/match-the-broker/ability.toml) | Puts your book and the broker's statement together, and says why each difference is there | a trade booked twice, two swapped digits, a mistake that is talked away |
| [count-the-bets](ready/count-the-bets/ability.toml) | Finds what falls together in your book, and what these companies have in common | one customer behind sixteen names, a reason that everybody has |
| [what-orders-cost](ready/what-orders-cost/ability.toml) | Measures what your orders really cost, and how big an idea can get | a price that runs away, a dear order thrown out because "the day was bad" |
| [after-a-fall](ready/after-a-fall/ability.toml) | Writes down why each big fall happened, and only then looks at what came next | a reason found afterwards, a chance that was only luck |

**For your own files**

| | What it does | What gets caught |
|---|---|---|
| [bring-your-file](ready/bring-your-file/ability.toml) | Turns the export of your broker, your order system or an Excel sheet into the table that another ability needs | day and month the wrong way round, 1.200 read as 1.2, the limit taken for the price somebody wanted, a total counted as an order |

Every one of them was tried with a case whose answer is known, and with faults put in on purpose: `python3 ability.py try read-a-report`.

## Use it

In [Claude Code](https://code.claude.com/docs/en/overview):

    /plugin marketplace add agentictradingdesk-coder/Agentic-Trading-Desk
    /plugin install ability-builder@agentic-trading-desk

Then say what you need: "Check today's prices", "Take these ten numbers out of this report", or **"Build me an ability that..."**. It asks you eight questions, builds the page and the
program with you, and tries it on a case you know.

You need Python 3.9 or newer, the one on a Mac is enough. Nothing to install, and nothing leaves your computer except your talk with the agent.

**Your file has other titles?** Every system calls it something else. Begin with your file as it is: the keeper says which column is missing, and bring-your-file finds it.

**A whole pile?** Three hundred reports instead of one, over night. Each one gets agents of its own, the keeper looks at every step, and in the morning there is one table, and a list of questions for a person:

    python3 ability.py many read-a-report report="reports/*.txt" wanted=wanted.csv year=2026 --ask claude --until 07:00

**Another AI?** Everything works in a terminal (`python3 ability.py help`), and as a tool server for any program that speaks MCP:

    {"mcpServers": {"abilities": {"command": "python3", "args": ["/path/to/ability.py", "serve", "--as", "analyst"]}}}

Behind that door an agent can only read the files of its work, write what its step has to leave, and say done.

## Make your own

    python3 ability.py new my-ability          a small one that works already. Or: --like read-a-report
    python3 ability.py sentences               everything you can say in right_if
    python3 ability.py try my-ability          it can be used after this, and not before

A folder with the page, your program and the cases:

```
abilities/my-ability/
   ability.toml        the steps, who does each, and when it is right
   my_program.py       what can be counted
   tests/cases.toml    a case whose answer you know, and a fault on purpose for every step an agent does
```

- **A check that never said no may be blind.** So an ability is ready only when the keeper found a fault on purpose in every step of an agent, and let the right case through.
- **Change one letter and it has to be tried again.** Work that is open does not go on with other rules than it began with.
- **What a program cannot see, another agent looks at**, who does not know what the first one found: `by = "another agent"`. What costs money or leaves the house, a person decides: `by = "person"`.
- **When the two do not agree, nobody is told to repair it.** Whoever hears "the other one says 412" gives in, also when they were right. With `if_not` each of them looks again, without hearing what the other one said. Only then a person is asked.
- **Say what stands in your tables**, under `[columns]`: `close  price  the price at the end of the day`. Then nobody has to guess what your ability needs, and everybody can bring their own files.

## For a whole firm

[A desk for a firm that works with AI agents](../README.md) puts these abilities in a row: an idea goes from a thought to its money step by step, with proof, limits and the signatures of people.

## What it does not do

- It does not make an answer true. It makes sure that every number has its sentence, every reason its source, and that somebody else looked. A source can still be wrong.
- It keeps an agent from mistakes and shortcuts. It is no wall against somebody on your computer who wants to get around it. If that is what you need, let the agent work behind the door (`serve`), under a user of its own.
- It gives no advice on what to buy or sell.

## Check it

    python3 -m unittest discover -s tests

The tests try to get past the keeper: jump over a step, change a file afterwards, repair the log, answer for a person, look at the first reader's answer.
