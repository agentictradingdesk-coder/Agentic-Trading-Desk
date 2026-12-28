# Example: shares that come back after a hard fall

A whole study, from the first question to the last. The shares do not exist: a program made them and hid something in them, so everybody
can check that the guide found what is there.

![The page of the study](map.png)

**What was hidden.** After a day with a fall of 7 percent or more and a lot of trading, the price comes back by about 3 percent within a week.

**What the person said.** Six answers about themselves ([PERSON.toml](PERSON.toml)) and the rule in their own words ([RULE.toml](RULE.toml)):
shares that fall hard on a lot of trading come part of the way back, because some owners must sell on that day, whatever the price.

**What the prices answered** ([MAP.md](MAP.md)):

- It happens at 79 separate times in three years. After costs a trade makes +2.96 percent, 73 of 100 win. The worst lost 19 percent.
- The reason was tested too: if somebody must sell, then more trading on that day should mean more comeback. It does, +1.57 percent.
- Luck alone does this in 0.1 in 100. Only one rule was tried ([TRIES.tsv](TRIES.tsv)).
- One weak spot: half of the win would be about 4 percent a year, and the person wants 8.

**The last test.** 360 days had been locked away on the first day. They were opened once, after a yes: +2.20 percent for each trade, where at
least +1.24 had been written down before. That is a yes, and [STRATEGY.md](STRATEGY.md) says what it means and what it does not.

## Do it yourself

```
python3 strategy_guide/examples/make_prices.py ../prices.csv --seed 11 --effect 3 --names 80 --days 1200
```

makes the same shares. The [front page](../../README.md#try-it-without-an-agent) goes through all the commands. With `--effect 0` nothing is hidden: see
where it stops.
