# The map: Shares that fall hard on a day with a lot of trading come part of the way back within a week

Written by a program from RULE.toml and evidence/. Changing it by hand changes nothing.

| | Question | Where it stands | In your words | What the prices say |
|---|---|---|---|---|
| 1 | What happens exactly? | ✓ holds | A share closes at least 7 percent lower than the day before, and at least 1.8 times as much as usual was traded | 79 separate times |
| 2 | Why does it pay, and who is on the other side? | ✓ holds | Some owners must sell on that day, whatever the price, and push it too low | what the reason predicts is there: +1.57 percent better |
| 3 | When does it work, and when not? | ✓ holds | Always. I have no reason to leave a time out | it wins in rising and falling, wild and calm times |
| 4 | Which ones? | ✓ holds | All of them | 72 names, and it does not hang on one of them |
| 5 | How much can you win, and how far does it go against you first? | ✓ holds |  | +3.08 percent on average after 5 days, in 1 of 10 cases 6.62 against you first |
| 6 | When do you get in? | ✓ holds | At the open of the next day. I see the fall only in the evening | +0.52 percent of the move is gone before the first price you can have |
| 7 | When do you get out, winning or losing? | ✓ holds | After a week, whatever happens. No stop: it would sell in the moment in which I want to buy | +2.96 percent for each trade after costs |
| 8 | What does it cost? | ✓ holds | 0.1 percent for fee and gap, each time | it could pay 1.58 percent on each side, you pay 0.1 |
| 9 | How much in each trade, and how many at once? | ~ weak | 5 percent of the money in each, ten at once at most | it stays inside your loss, but half of it gives +4.21 percent a year and you want 8 |
| 10 | Could it be luck? | ✓ holds |  | luck alone does this in 0.1 in 100, with one try; 8 doubts, all of them hold |
| 11 | Does it hold on prices nobody has seen? | ✓ holds |  | YES: +2.20 percent for each trade on prices nobody had seen |
| 12 | When do you stop using it? | ✓ holds | When it falls under the line, or when 15 percent of the money is gone | stop when it is under -1.18 percent of your money after 20 trades |

**12 of 12 have an answer.** Next: Nothing. This study has ended, read STRATEGY.md

✓ holds · ~ an answer with a weak spot · ✗ fails · – this data cannot tell · ○ open · ↺ open again, the rule changed

## Every try (1, counted as 1)

| | When | Rule | Out | Trades | Separate times | Average percent |
|---|---|---|---|---|---|---|
| 1 | 2026-12-24 09:07 | `buy at next open: (change(1) <= -7 and volume_ratio(20) >= 1.8)` | after 5, stop 0, target 0 | 244 | 75 | 2.957 |
