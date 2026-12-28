# The questions between an idea and a strategy

For the agent that leads the talk: read the part of a question before you ask it. For the person: this is everything that
gets asked, so you can think about it on a walk.

A trading idea is easy. A strategy is an idea with twelve answers. Most ideas lose their life at question 8 (it does not
carry its costs), 10 (it was luck) or 11 (it does not hold on prices nobody has seen). That is what the questions are for:
a no costs an afternoon here, and money later.

## Six questions about you

No program can answer these. They come first, because they decide what a good result even is.

| | Question | What it decides |
|---|---|---|
| A | What do you want to trade, and where? | Which prices are needed, and what a trade costs |
| B | How long do you want to hold a trade? | What the price file must have in it (days, hours, minutes), and how often the event can happen at all |
| C | How much money is it about, and how much of it may be gone before you stop? | The size of every trade. Ask for the loss in money, not only in percent: "3,000 gone, would you still sleep?" |
| D | What result in a year would make it worth your time? | When a rule that works is still not worth it |
| E | What do you see in the market, and why should it happen again? | The idea, in the person's words. If there is none yet, start with what they know from their work or their life |
| F | From which date on do the prices stay closed? | The only honest test at the end. The last 30 percent is a good habit |

Two answers often do not fit each other: a large wish and a small allowed loss. `guide.py person` says so. Let the person
change one of them, do not change it for them.

## 1. What happens exactly?

**Decides** whether two people looking at the same prices would point at the same moments.
**Ask** "On which day would you have said: now? What did you see that was not there the day before?" Let them name one real case.
**Write** the sentence under `[event] words`, the condition under `if`. The words a condition may use: `guide.py words`.
**Run** `event`. Show the five examples and ask: is this what you mean? If not, the words are wrong, not the prices.
**Traps** "Falls sharply" is not an event, "closes 8 percent lower" is. A pattern that can only be seen afterwards ("the low") is
no event. Under 20 separate times nothing can be learned. Many names on one day are one time, not many: they move together.

## 2. Why does it pay, and who is on the other side?

**Decides** whether there is a reason for it to go on.
**Ask** "Somebody sells to you at that price. Who, and why do they accept it?" Good answers: they must (borrowed money, a rule, a
fund that is leaving), they want something else (safety, speed), they are slow. A weak answer: they are stupid.
**Then ask** "If that is right, what else must be true in the prices?" This is the test of the reason, for example: if forced selling
is the reason, then days with more selling must come back more.
**Write** `words`, `other_side`, `then_also` and, for the program, `then_also_if`. **Run** `why`.
**Traps** A reason that was thought up after the result fits everything. Write it down before you look. If the opposite of what it
predicts is true, the reason is wrong, even when the rule wins. A rule without a reason needs a much stronger result.

## 3. When does it work, and when not?

**Decides** whether you have a strategy or just a good year.
**Ask** "In which kind of market would you expect it to fail?" before you show the table.
**Run** `when`: the same trades in rising and falling, wild and calm times, year by year.
**Traps** In a rising market every buyer looks clever. A condition that is picked from the table counts as as many tries as the table
has groups, because one of them always looks best. The program does that counting.

## 4. Which ones?

**Decides** what you may trade, and whether the win hangs on one name.
**Ask** "Why should it work in this one and not in that one?"
**Run** `which`: much traded or little, wild or calm, cheap or expensive, and what is left without the best name.
**Traps** A list of today's shares has no losers in it: the ones that went broke are missing, and every result looks better than it was.
Small names often show the best numbers and are the ones you cannot buy in size.

## 5. How much can you win, and how far does it go against you first?

**Decides** whether there is anything to win, and what you must be able to bear.
**Ask** "If it first falls another 8 percent, are you still in?"
**Run** `after`: what follows the event beside ordinary days, the best and the worst point on the way.
**Read it** with the last column: an average of 2 that could be off by 3 is nothing yet.

## 6. When do you get in?

**Decides** the first price you can really have.
**Ask** "When do you know it, and what can you do at that moment?" The event is known at the close. The next price is the next open.
**Run** `after` too: it says how much of the move is gone before you are in.
**Traps** Buying at the price that told you to buy. It is the most common mistake in tests that look wonderful.

## 7. When do you get out, winning or losing?

**Decides** how a trade ends, before it begins.
**Ask** "What would tell you that you were wrong? And when is the reason over?" The way out follows from the reason in question 2.
**Write** the number of steps, and a stop or a target if the person wants one. **Run** `try`.
**Traps** A close stop feels safe and often sells the bottom: look at what the trades would have made without it. When stop and target
are touched on the same day nobody knows which came first, so the program counts the stop.

## 8. What does it cost?

**Decides** more ideas than any other question.
**Ask** for the fee at their broker, and add half of the gap between buyers and sellers for each side, and what slips away on a
wild day. For "sell first" also the price of borrowing.
**Run** `try`: it says at which cost nothing is left.
**Why it matters** Of 66,465 households at one broker, those who traded most made 11.4 percent a year while the market made 17.9
(Barber and Odean, 2000).

## 9. How much in each trade, and how many at once?

**Decides** whether you are still there when it works.
**Ask** nothing new: take the allowed loss from question C and let the program work backwards.
**Run** `size`: a thousand years that could have been, made from the past in a new order.
**Read it** with the line "half of it comes back". Plan with that one.
**Traps** Ten trades of 20 percent are twice your money. Ten falling shares on one bad day are one large trade.

## 10. Could it be luck?

**Decides** whether you found something, or only looked long enough.
**Ask** "How many other ideas did you try before this one?" Those count too: tell the program about them by trying them here.
**Run** `luck`, then `doubts`.
**Read it** as: of a hundred people who test nonsense, how many get a result this good? With twenty tries, one of them does.
**Traps** Changing a number until it looks better. Every change is a try and makes the test harder. If the person wants to "optimise",
say that, and let them decide. If one trade, one day or one name carries the result, there is no result.

## 11. Does it hold on prices nobody has seen?

**Decides** it.
**Ask** for a clear yes before you open it, and say what will be a yes, a weaker, and a no. The program wrote it down already.
**Run** `final`. It works once.
**Traps** Looking twice. A rule that was changed after the look has seen the answers, and needs new prices. A no is final for this rule.

## 12. When do you stop using it?

**Decides** how a strategy that has died is noticed before the money is gone.
**Ask** "After how many bad weeks would you stop?" Then show the line from the past.
**Run** `stop`. Later, with newer prices, `since`.
**Traps** Deciding it in the middle of a loss. That is the worst moment to think.

## Where the methods come from

- Counting every try, a reason before the test, simple rules, and only new prices as proof: Arnott, Harvey and Markowitz, "A Backtesting
  Protocol in the Era of Machine Learning", Journal of Financial Data Science, 2019, [doi](https://doi.org/10.3905/jfds.2019.1.064).
- With many tries a normal pass mark is far too low: Harvey, Liu and Zhu, "... and the Cross-Section of Expected Returns", Review of
  Financial Studies, 2016, [doi](https://doi.org/10.1093/rfs/hhv059); White, "A Reality Check for Data Snooping", Econometrica, 2000,
  [doi](https://doi.org/10.1111/1468-0262.00152).
- Taking half off a result from old prices is a common habit. Harvey and Liu show that it is too little for weak results and too much for
  strong ones: "Backtesting", Journal of Portfolio Management, 2015, [doi](https://doi.org/10.3905/jpm.2015.42.1.013).
- What is left afterwards: McLean and Pontiff, "Does Academic Research Destroy Stock Return Predictability?", Journal of Finance, 2016,
  [doi](https://doi.org/10.1111/jofi.12365).
- Many events on one day are not many events: Kolari and Pynnönen, "Event Study Testing with Cross-sectional Correlation of Abnormal
  Returns", Review of Financial Studies, 2010, [doi](https://doi.org/10.1093/rfs/hhq072). Trades that overlap: Newey and West, Econometrica,
  1987, [doi](https://doi.org/10.2307/1913610).
- Shares that were taken off the list: Shumway, "The Delisting Bias in CRSP Data", Journal of Finance, 1997,
  [doi](https://doi.org/10.1111/j.1540-6261.1997.tb03818.x).
- A guess of the gap between buyers and sellers from highs and lows: Corwin and Schultz, Journal of Finance, 2012,
  [doi](https://doi.org/10.1111/j.1540-6261.2012.01729.x).
- What trading does to private people: Barber and Odean, "Trading Is Hazardous to Your Wealth", Journal of Finance, 2000,
  [doi](https://doi.org/10.1111/0022-1082.00226). Of the people who kept day trading in Brazil for 300 days or more, 97 percent lost money:
  Chague, De-Losso and Giovannetti, "Day Trading for a Living?", 2020, [doi](https://doi.org/10.2139/ssrn.3423101).
