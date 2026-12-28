# Six hard problems, one computer

These are problems that keep people in trading and investing firms busy for days, or that nobody gets to at all. Each one is solved here from the beginning to the end, with an [ability](../abilities/README.md): a program counts, AI agents read
and judge, a keeper lets nobody jump over a step, and a person decides.

All data here is made up, and we put the answer in ourselves. So you can see whether the right thing comes out. See one of them happen, in less than a minute and without any AI. In the folder `firm`:

    python3 problems/demo.py bets /tmp/bets

| Who says it | The problem | What came out |
|---|---|---|
| A quant | [This backtest is too good](#this-backtest-is-too-good) | It earned 4.80% per trade. Without tomorrow's prices in it: -0.20% |
| Operations | [The broker says something else](#the-broker-says-something-else) | 65 differences in a month. 56 are only written another way, 9 are mistakes |
| An analyst | [300 company reports by tomorrow](#300-company-reports-by-tomorrow) | 3,600 numbers in one night, 53 short questions for a person, no wrong number left |
| A portfolio manager | [40 shares, but how many bets?](#40-shares-but-how-many-bets) | It looks like 37 bets and is 4. 47% of the money hangs on one customer |
| A trader | [What does an order really cost?](#what-does-an-order-really-cost) | The bill says 0.01%. It is 0.34% |
| A researcher | [It fell 15% today. Does it come back?](#it-fell-15-today-does-it-come-back) | Without news it came back. After bad numbers it fell on |

**Who did the agents' work?** In the demo a program plays them, and makes a mistake on purpose. The broker's month, the bets, the orders and the falls were also done once by a real one, Claude, without a look at the answers. It said what each of the 485 falls was about without a mistake, and got 63 of the 65 differences
right at once. The keeper caught the other two. For the 300 reports the AI is played by a program that makes as many mistakes as the best ones did in [a test with eight of them](https://daloopa.com/benchmark/benchmarking-ai-agents-complex-financial-retrieval).

## With your own files

Your broker calls it `Net Cash`, your order system writes `05.01.2026` and `1.234,56`, and at the end of the file stands a total. That is what [bring-your-file](../abilities/ready/bring-your-file/ability.toml) is for:

    python3 abilities/ability.py start bring-your-file file=export.xlsx need=what-orders-cost.orders

An agent says which column is which, a second one says it again without knowing the first answer, and a program does the rest. It counts every row before and after, and it stops where it could only guess:

```
wanted: other numbers in this file can only be read like 1.234,56. So 1.200 is 1200, not 1.2
date: read as month day year the days jump back and forth 5 times, as day month year only 0 times
decided: is it Limit, 1.234,56, or Arrival, 1.234,56?
```

CSV and Excel both work. One column for each share, or one file for each share, works too. The answer is kept in `map.csv`, and next month the same file does it again without any AI:

    python3 abilities/ready/bring-your-file/bring.py write next_month.xlsx what-orders-cost.orders runs/bring-your-file-1/map.csv

`demo.py files` shows it: the broker's month as two real systems would write it, one American and one European. In the end stands the same list of mistakes.

**The same four steps for every problem**

1. **Get it.** In [Claude Code](https://code.claude.com/docs/en/overview): `/plugin marketplace add agentictradingdesk-coder/Agentic-Trading-Desk`, then `/plugin install ability-builder@agentic-trading-desk`. Another AI, or none? Download this repository, everything works in a terminal.
2. **Say what you need, and name your files.** "These are my orders of the last six months. What did they really cost?" If your titles are different, your agent brings the file in first.
3. **Begin with a case whose answer you know.** A month that somebody checked by hand. Does the same come out?
4. **Then let it run,** and name the person who is asked when two agents do not agree. That stands on the settings page: `then_ask`.

Your files stay on your computer. The agent reads what its step may see, and what it reads goes to the AI that you use.

---

## This backtest is too good

*A quant has a rule that would have earned a lot. Is it that good, or does it know something it could not have known?*

**Why it is hard.** One line is enough: an average that reaches ten days ahead, the best setting chosen at the end, a company number that was published five weeks later. The program runs, the curve goes up, and nobody sees it. Reading the code does not find it for sure either.

**How it is solved.** The backtest is run again on a changed future: up to a certain day all prices stay the same, afterwards they are others. What an honest rule did before that day stays the same. If its past changes, it has seen tomorrow. That needs no trust and no reading.

| | |
|---|---|
| A program | runs the backtest on 48 other futures and says on which days its past changed |
| An agent | finds the line that does it, and repairs it |
| The program | does it all once more. It has to stay silent now, and the rule still has to trade |

**What came out.** Twelve backtests that look ahead in twelve different ways, the same twelve repaired, and four honest ones, in a market made of dice where nobody can earn anything. All twelve were found, none of the sixteen others was accused. The best of them earned 4.80% per trade, and -0.20% when it was repaired.

**In your lab.** Your backtest has to be a program that is started from a terminal, reads its prices from a file and writes its orders into one. A notebook can be saved as a program. Say where it gets them with DATA and ORDERS:

    python3 abilities/ability.py start sees-tomorrow data=prices.csv start="python3 /home/me/backtest.py DATA ORDERS" more=none

Try it first on one that you have spoiled on purpose: let it buy at the close it decides with.

*It does not see:* that you tried two hundred rules and show the best one. [try-a-rule](../abilities/ready/try-a-rule/ability.toml) counts the tries.

See it: `python3 problems/demo.py backtest /tmp/backtest`

---

## The broker says something else

*At the end of the month your book and the broker's statement do not agree. 300,000 euros are missing. Where?*

**Why it is hard.** Most of the differences are none: one order comes back in five pieces, a trade is booked a day later, a share was split, the fee is hidden in the price. In between stand the real mistakes. In [a survey of 250 managers](https://ffnews.com/newsarticle/four-in-five-firms-are-at-breaking-point-with-reconciliation-data-volumes-new-study-finds/) four of five said that their firm struggles with the amount of data, and more than half still do it in spreadsheets.

**How it is solved.** What fits, a program puts together. For what is left an agent says the reason, and the program proves it: when a trade was "in five pieces", then the pieces, the average price and the fees have to add up. What cannot be proved is a mistake.

| | |
|---|---|
| A program | takes away everything that fits: 1,850 of our 1,904 lines |
| An agent | puts together what belongs together, and says why it is different |
| The program | proves every reason, down to the cent |
| A person | gets the mistakes, the biggest first, with a sentence for the broker |

**What came out.** 65 differences. 56 are only written another way. 9 are mistakes, among them a trade that was booked twice, two swapped digits and a purchase that was booked as a sale. The two books are 303,306.55 euros apart, and the nine mistakes explain it down to 81 cents of rounding.
Claude wanted to let two of the mistakes pass, worth 519,000 euros. The keeper did not.

**In your lab.** Two exports of the same days: your own trades and the broker's statement. Bring both in (`need=match-the-broker.ours` and `need=match-the-broker.theirs`), then:

    python3 abilities/ability.py start match-the-broker ours=ours.csv theirs=theirs.csv events=events.csv

`events.csv` has the splits and the new names of the month: date, name, what, value. If nothing happened, only this first line. Begin with a month that somebody has checked by hand.

See it: `python3 problems/demo.py broker /tmp/broker`

---

## 300 company reports by tomorrow

*All companies have reported. Which of them cannot pay back what is due next year?*

**Why it is hard.** An AI reads 300 reports in a night. But it takes last year's number, a number from another line, or thousands for millions. Three or four wrong ones in a hundred are enough to accuse healthy companies, and nobody knows which ones they are.

**How it is solved.** Every number comes with the sentence it stands in. It has to fit into a sum with the others: what is due next year and what is due later make all debt. A second agent reads the report again without knowing the first answers. Where the two do not agree, both look again, and neither hears what the other one said.
Only then a person is asked, about one number, not about a report.

| | |
|---|---|
| An agent | finds the numbers, each with its sentence |
| A program | looks for the sentence in the report, and adds up |
| Another agent | reads the report again with fresh eyes |
| A person | decides where the two still do not agree |

**What came out.** 20 of the 300 companies cannot pay.

| | wrong numbers of 3,600 | not found | cannot pay, found | healthy, and accused | nobody can say |
|---|---|---|---|---|---|
| one AI alone | 104 | 14 | 20 of 20 | 9 | 5 |
| with the keeper, and 53 short questions for a person | 0 | 0 | 20 of 20 | 0 | 0 |

It depends on the table you ask for. With eight numbers for each company, two of which fit into no sum, six wrong ones got through. **Give every number a sum it has to fit into.**

**In your lab.** The reports as texts (`pdftotext -layout report.pdf` makes one from a PDF), and a table with the numbers you want: item, what, unit, must_be. Take [this one](../abilities/ready/read-a-report/tests/wanted.csv) and change it. Then all of them at once:

    python3 abilities/ability.py many read-a-report report="reports/*.txt" wanted=wanted.csv year=2026 --ask claude --until 07:00

In the morning one table has all of the numbers, and the questions stand in another one. Begin with ten reports that you have read yourself.

See it: `python3 problems/demo.py reports /tmp/reports`

---

## 40 shares, but how many bets?

*A fund holds forty companies from twelve industries, none bigger than 4%. It looks safe. Is it?*

**Why it is hard.** A list of industries does not show that a cable maker, a builder of cooling plants and a maker of steel beams all sell to the same customer. Prices show that they fall together, and not why. And whoever signed with that customer last month does not even show it in the prices yet.

**How it is solved.** A program finds what falls together on bad days, more often than luck can explain. An agent finds out what these companies have in common, in their own words. Another one looks for the same words in all the others.

| | |
|---|---|
| A program | finds the names that have their bad days together |
| An agent | reads what they wrote, and finds what connects them. A reason that everybody has is none |
| Another agent | looks who else hangs on it, and how much |
| The program | counts the bets |

**What came out.** It looks like 37 bets and is 4. Sixteen names from seven industries hang on one customer: 47% of the money, and 76% of what was lost on the ten worst days. Two of them can only be seen in the texts. In twenty books in which only luck was at work, it saw a group once.

**In your lab.** Your positions (`need=count-the-bets.book`), a year of closing prices or more (`need=count-the-bets.prices`), and for each name a text: what it does, who its largest customers are, what it owes. Those pages from the annual report are enough.

    python3 abilities/ability.py start count-the-bets book=book.csv prices=prices.csv about=about.csv

Begin with the book of a month that went badly. Does it find what hurt?

See it: `python3 problems/demo.py bets /tmp/bets`

---

## What does an order really cost?

*The idea earns 0.9% per trade in the test. The broker takes 0.01%. So why is so little left?*

**Why it is hard.** The bill is the smallest part. The price runs away while you buy, and more so the more you want. What you did not get went on without you. In a single order that cannot be told from luck. In three thousand it can, if the ones with a typing mistake are taken out, and only those.

**How it is solved.** A program measures all orders against the price at which somebody wanted them, without what the market did anyway. The strangest ones go to an agent, with their notes and without a word on whether they were dear or cheap. So nobody can throw out only what hurts.

| | |
|---|---|
| A program | measures what each order cost, and finds the strangest ones |
| An agent | reads their notes: a wrong number, or only a bad day? |
| Another agent | reads them again |
| The program | says what one order costs, and how big the idea can get |

**What came out.**

| | |
|---|---|
| the bill | 0.01% |
| the price ran away while we bought | 0.16% |
| what we did not get went on without us | 0.16% |
| **one order, all in all** | **0.34%**, 0.05% more or less |

In and out that is 0.67% of the 0.9%. The idea earns most at 1.6 times today's size, and from 3.5 times on it loses money. We had built the cost into the orders ourselves, and in 60 made-up firms the answer was as close as it said it would be.

**In your lab.** A few hundred orders from your order system (`need=what-orders-cost.orders`). The column that matters is the price at the moment when somebody wanted it, often called arrival or decision price. Your system does not know the volume of the day and the usual move? They are taken from a table of prices.

    python3 abilities/ability.py start what-orders-cost orders=orders.csv prices=prices.csv earns=0.9

Begin with the orders of an idea that earned less than its test had promised.

See it: `python3 problems/demo.py orders /tmp/orders`

---

## It fell 15% today. Does it come back?

*A share loses 15% in a day. For some it is a gift, for others the beginning of the end. Which one is it today?*

**Why it is hard.** All falls together say nothing: the average is about zero. It depends on the reason. But whoever looks for the reason and already knows how it ended finds one for it.

**How it is solved.** A program finds every fall and keeps what came next to itself. An agent writes down for each one why it fell, with the words of that day's news. A second one does it again. Only when all of the reasons are written down does the program say what each of them was worth.

| | |
|---|---|
| A program | finds every fall, and what people could read that evening |
| An agent | says why, with the words of the news |
| Another agent | says it again, without knowing the first answer |
| The program | opens what came next. "Comes back" has to hold in the last third of the time too |

**What came out.** 485 falls in a made-up market, 472 of them old enough to know what came next.

| why it fell | falls | ten days later | so it |
|---|---|---|---|
| nothing known | 98 | +4.49% | comes back |
| own bad numbers | 116 | -2.21% | falls on |
| other own news | 64 | -1.18% | nobody can tell |
| the whole industry fell | 194 | -0.38% | nobody can tell |
| all together | 472 | +0.34% | nobody can tell |

That is how we had built this market, and [real ones have looked like that](https://repository.upenn.edu/handle/20.500.14332/34495) in the past. In 30 markets in which nothing was to be found, it never claimed anything.

**In your lab.** Two years of closing prices for a hundred shares or more, with those that are not traded any more. Without them every fall looks better than it was, and the program tells you when none is missing. Then the news with the day on which people could read it, and the industry of each share.

    python3 abilities/ability.py start after-a-fall prices=prices.csv news=news.csv names=names.csv

You will not get the same numbers. That is the point: your market says what holds there.

See it: `python3 problems/demo.py falls /tmp/falls`

---

None of this is advice on what to buy or sell.
