# How often is the guide wrong?

Counted on markets that a program made up, because only there the right answer is known: 80 shares over 1,200 days, wild and calm times, sudden
jumps, shares that disappear ([examples/make_prices.py](../examples/make_prices.py)). In each of them one person walks through the whole guide,
from the first question to the final test. Counted on 24 December 2026 with [many_markets.py](many_markets.py).

## The whole way

| What was in the market | Markets | YES | WEAKER | NO | Stopped before the final test |
|---|---|---|---|---|---|
| a comeback of 4 percent, and the person looks for it | 40 | 31 | 2 | 6 | 1 |
| a comeback of 2 percent, and the person looks for it | 40 | 16 | 0 | 12 | 12 |
| nothing, and one rule is tried | 240 | **2** | 0 | 12 | 226 |
| nothing, and the best of twenty rules is picked | 40 | **0** | 0 | 1 | 39 |

Three things to take from it:

- **A small effect often gets a no.** Two percent for each trade is close to what luck can do with 1,200 days. The guide says so before you
  start (`guide.py can`), and it would rather miss something small than sell you something that is not there.
- **Trying many rules is the real danger.** Of the best of twenty rules, 7 in 40 would have passed the check for luck if nobody had counted the
  other nineteen. With all of them counted, none did.
- **It is wrong now and then.** Where nothing was hidden, 2 of 240 rules still got a yes, about 1 in 100. A yes is a reason to go on paper, not a reason to go to the bank.

## The check for luck alone

Seven kinds of rules on 160 markets with nothing in them. A check that allows 5 mistakes in 100 should make about 5 or fewer.

| Rule, where nothing is hidden | Rules tested | Said "not luck" |
|---|---|---|
| `change(1) <= -6`, buy, 5 days | 160 | 5.0 in 100 |
| `change(1) <= -6`, sell first, 5 days | 160 | 4.4 in 100 |
| `change(5) >= 12`, buy, 10 days | 160 | 6.2 in 100 |
| `change(3) <= -9 and volume_ratio(20) >= 1.3`, buy, 3 days | 160 | 3.1 in 100 |
| `below_high(60) >= 0`, buy, 20 days | 160 | 0.0 in 100 |
| `market(change(1)) <= -1.5`, buy, 5 days | 140 | 1.4 in 100 |
| `change(20) <= -20`, buy, 10 days | 158 | 2.5 in 100 |
| all together | 1,098 | 3.3 in 100 |

## What went wrong while we built it

Each of these looked right until it was counted. All are repaired, and a test holds each of them.

1. **The check for luck was wrong four times too often.** It compared the average of the trades with the average of the same trades at other
   times. But sharp falls come in wild weeks, and in wild weeks luck is larger. In up to 21 of 100 cases it said "not luck" where nothing was
   hidden. Now every average is counted in its own error, a second way is worked out beside it, and the worse of the two counts.
2. **The made-up market was not fair.** Wild shares rose a little on average, so "buy the wild ones" won without anything being hidden. The guide
   was right and the market was wrong.
3. **One lucky trade set the line.** A single win of 204 percent lifted the average of the open part so much that a real effect got a no in the
   final test. Now the line leaves out the best 2 of 100 trades, and there is a verdict between yes and no: WEAKER.
4. **One row was missing.** The reader lost row 4,001 of every file. Nothing looked wrong. A test that counted the rows found it.
5. **An honest miss, and nothing to repair.** In market 13 an effect of 3 percent was hidden and visible in the open part, and the closed part
   said no. A year is short, and luck goes both ways.

## What this does not show

These shares are simpler than real ones. Real prices have holes, mistakes, news, and people who read the same books as you. A guide that is right
here can still be wrong on yours, in ways that nobody has thought of. Count again: `python3 tests/many_markets.py 40`, about ten minutes.
