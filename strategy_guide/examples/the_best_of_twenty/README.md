# Example: the best of twenty

Shares that do not exist, and this time **nothing is hidden in them**. Every rule that wins here wins by luck.

**What the person said.** "Somewhere in here is a rule that makes money. I try until I find it." They tried twenty rules, and all twenty stand
in [TRIES.tsv](TRIES.tsv). The best one: buy a share that opens at least 3 percent higher than it closed the day before.

**What that one looks like.** 412 trades, +2.53 percent for each after costs. It survives all eight doubts of the guide. Somebody who shows
you only this rule has a very good story.

**What the guide says.** Luck alone does this in 2 in 100, if it had been the only try. With all twenty counted it is 47 in 100, nearly a coin
toss. The study stops there, the closed part stays closed, and [NO_STRATEGY.md](NO_STRATEGY.md) says why.

**Was that right?** In a real study nobody would know. These shares are made up, so we may look: in the closed part the same rule **lost** 2.10
percent for each trade.

```
python3 strategy_guide/examples/make_prices.py ../prices.csv --seed 304 --effect 0 --names 80 --days 1200
```

makes the same shares.
