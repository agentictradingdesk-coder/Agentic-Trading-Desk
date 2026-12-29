---
name: get-results
description: Finds where money is lost in trading data, and why, and makes one page with the results. Use it when somebody gives a trading file (trades, a broker statement, an exchange export, orders, positions, prices, news, a backtest; CSV, Excel, HTML or zip) or asks "Where am I losing money, and why?", whether a strategy or backtest is real, whether their own list agrees with the broker, what their orders cost, how many bets their positions really are, or whether anything in prices repeats.
---

# Get results

The programs in this folder do the counting. You run them, show the page, and say the result in plain words.

## 1. Run it

```
python3 <this folder>/look.py <all files or folders they gave you> --out <output folder>
```

- Give it everything at once, just as it is. It finds out by itself what each file is. Trades that stand in two files are counted once.
- The output folder is where the person can open files: `/mnt/user-data/outputs/results` in a chat, else a folder `results` beside their files. Never write into this folder here.
- It needs Python 3.9 or newer and nothing else. On Windows the command can be `python`.
- A PDF or a picture: write its rows into a CSV first, exactly as they stand there, and compare the number of rows and the sums with the original.

**It prints ASK?** Then it does not understand a file. Look at the rows it shows, find out which column is what, and run it again with `--say`, as it explains. Ask the person only if you cannot tell from the rows, and then one short question.

## 2. Show it

1. Show or link `results.html`. That page is the result.
2. Then write at most six short lines: the headline, and the first three answers with their reason. If it says `ALSO`, one line for that.
3. Say what it is not sure of, when it changes the result (`left_out` in `results.json`: a day that could be read two ways, a file it could not use, trades in another currency).

## 3. Keep to what was counted

- Every number you say stands in what the program printed or in `results.json`. Do not count in your head, and do not add a reason of your own.
- "Nothing stands out" is a result. Say it, and do not go looking for something nicer.
- "Luck alone does this once in 50 times" means: once in 50 times, trades without any pattern look like this too. All questions are already counted in it.
- It is about the past. Do not promise anything, and do not tell them what to buy or sell.

## 4. When they ask more

| They ask | Do this |
|---|---|
| Only the evenings, only SOL, only shorts, only Fridays | `look.py cut <output folder> --only "hour=18-23"`, or `name=SOL side=short weekday=Friday month=2026-03`; `--by hour` (or weekday, name, side, size, month, mark, trade-of-the-day, after-loss, others-open) shows it as a table |
| Which trades should I look at again? | `look.py cut <output folder> --worst 3` (also `--best 3`) |
| Is it better since March? | run it again with `--since 2026-03-01` (and `--until`), into a second output folder |
| Do I close too early? | they need a file with prices of the same names. Run it again with both files |
| How many bets is it really? What would bigger orders cost? | the same: run it again with the prices |
| What are the differences to my broker? | `differences.csv` in the output folder has every line |
| What if I hold it for three days? Other costs? (prices alone) | `--hold 3`, `--cost 0.1` |

If they look at a part because it looked bad, say that a part that is picked afterwards always looks worse than it is.

## 5. Prices and news

After a run with prices and news it writes `to_read.csv`: every big fall that had news. To say which kind of news matters, read it and write `reasons.csv` with the columns `nr,why,quote`:

- `why`: `own numbers` (sales, profit, forecast), `other own news` (a court, a recall, a boss who leaves), `whole industry`, or `nothing in it` (the news do not explain a fall).
- `quote`: the words of the news that say it, copied exactly. The program refuses a quote that does not stand there.

Read every line. Do not guess from the size of the fall. Then run it again with `--reasons reasons.csv`.
