# A rule that held on prices nobody had seen

**The idea.** Shares that fall hard on a day with a lot of trading come part of the way back within a week

**The final test**, opened once, on 2026-12-24 09:07. YES: +2.20 percent for each trade on prices nobody had seen.

## The rule

- The event: `change(1) <= -7 and volume_ratio(20) >= 1.8`. A share closes at least 7 percent lower than the day before, and at least 1.8 times as much as usual was traded
- Buy at the next open. Out after 5 steps, stop 0 percent, target 0 percent (0 is none).
- 5 percent of the money in each trade, at most 10 at once. Costs 0.1 percent on each side.

## The twelve answers

1. **What happens exactly?** A share closes at least 7 percent lower than the day before, and at least 1.8 times as much as usual was traded ✓ 79 separate times
2. **Why does it pay, and who is on the other side?** Some owners must sell on that day, whatever the price, and push it too low ✓ what the reason predicts is there: +1.57 percent better
3. **When does it work, and when not?** Always. I have no reason to leave a time out ✓ it wins in rising and falling, wild and calm times
4. **Which ones?** All of them ✓ 72 names, and it does not hang on one of them
5. **How much can you win, and how far does it go against you first?** ✓ +3.08 percent on average after 5 days, in 1 of 10 cases 6.62 against you first
6. **When do you get in?** At the open of the next day. I see the fall only in the evening ✓ +0.52 percent of the move is gone before the first price you can have
7. **When do you get out, winning or losing?** After a week, whatever happens. No stop: it would sell in the moment in which I want to buy ✓ +2.96 percent for each trade after costs
8. **What does it cost?** 0.1 percent for fee and gap, each time ✓ it could pay 1.58 percent on each side, you pay 0.1
9. **How much in each trade, and how many at once?** 5 percent of the money in each, ten at once at most ~ it stays inside your loss, but half of it gives +4.21 percent a year and you want 8
10. **Could it be luck?** ✓ luck alone does this in 0.1 in 100, with one try; 8 doubts, all of them hold
11. **Does it hold on prices nobody has seen?** ✓ YES: +2.20 percent for each trade on prices nobody had seen
12. **When do you stop using it?** When it falls under the line, or when 15 percent of the money is gone ✓ stop when it is under -1.18 percent of your money after 20 trades

Rules tried on these prices: 1, all of them in TRIES.tsv.

## Before any money

It held once, on one stretch of time. Trade it on paper first, compare it with the line in question 12 (`python3 guide.py since`), then start small.
The programs know prices and nothing else: no taxes, no news, no broken connection, nobody who sells you less than you wanted.

This is a record of a study, not advice to buy or sell anything.
