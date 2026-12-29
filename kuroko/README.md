# Kuroko

**Plug in your trading data. Get results.**

Kuroko is a free add-on for Claude, the AI app. Give it the file that you downloaded from your broker or exchange, and ask:

> Where am I losing money, and why?

You get one page, in plain words and pictures.

![A page with results: "Your trades lost $1,002. Without the fees they would have made $472." Below it the line of the account, trade by trade, and the first answer: "You lose between 20:00 and midnight."](results.png)

*(Made-up trades. It is [this file](examples/my_trades/my_trades.csv).)*

## Get it

**In the Claude app or on claude.ai:** open [Plugins](https://claude.ai/customize/plugins), choose "Add", then "Add marketplace", and paste

```
agentictradingdesk-coder/Agentic-Trading-Desk
```

Pick Kuroko. Then start a new chat, drop in your files and ask.

**In Claude Code:**

```
/plugin install kuroko --marketplace agentictradingdesk-coder/Agentic-Trading-Desk
```

**Without any AI:** it is a program. It needs Python 3.9 or newer, and nothing else.

```
python3 skills/get-results/look.py my_trades.csv --out results
```

## What you can give it

| Your file | What you get | Try it with |
|---|---|---|
| **Your trades**, from any broker or exchange | Where the money goes: the fees, an hour, a name, a side, the big trades, what you do after a loss, losers that you keep too long. And where it comes in | [my_trades](examples/my_trades) |
| **A broker statement and your own list** | The real mistakes, each with its amount. Everything that is only written another way is put aside | [broker_statement](examples/broker_statement) |
| **Your orders**, with the price at the moment you decided | What they really cost, next to what the bill says. And what bigger orders would cost | [orders](examples/orders) |
| **Your positions and their daily prices** | How many bets it really is, and what the worst days would have cost you | [positions](examples/positions) |
| **Prices** | What repeats, after costs, and still did in the last months, which are kept apart to test it. Often the answer is: nothing | [prices](examples/prices) |
| **Prices and news** | Which falls come back, and which go on | [prices_and_news](examples/prices_and_news) |
| **A backtest and prices** | Whether anybody could have got those prices, and what is left after costs | [backtest](examples/backtest) |

CSV, Excel, a saved web page or a zip, as it is. You do not have to clean anything. The columns can be in English, German, Spanish, French, Italian, Portuguese or Dutch. If it does not understand a file, Claude looks at it and tells it what the columns are.

Several files at once are fine. Trades that stand in two of them are counted once.

## Why you can believe the page

- **Programs count, Claude explains.** Every number on the page comes from a program that gives the same answer every time.
- **It knows about luck.** Who asks sixty questions finds something by luck alone. So it counts all of its questions, and speaks up only about what luck does not do. We gave it thousands of made-up files without any pattern in them. In at least 95 of 100 it called out nothing.
- **It finds what is there.** The seven examples are made up, and the answer is [built in](examples/make.py). It finds all seven.
- **It says what it does not know:** which rows it left out, which day could be read in two ways, what is missing in your file.

## Your data

Your files go to Claude, like every file that you give it. They do not come to us. The page loads nothing from the internet and sends nothing.

## What it does not do

It does not trade, and it does not tell you what to buy. It is about what happened, not about what comes next.

## Does it still work?

```
python3 tests/check.py
```

It reads the same trades in sixteen ways of writing them, solves the seven examples and compares them with what was built in, and gives itself files without any pattern to see whether it stays quiet. It takes a few seconds.
