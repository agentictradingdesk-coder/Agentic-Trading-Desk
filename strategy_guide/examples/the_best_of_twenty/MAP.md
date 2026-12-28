# The map: Somewhere in here is a rule that makes money. I try until I find it

Written by a program from RULE.toml and evidence/. Changing it by hand changes nothing.

| | Question | Where it stands | In your words | What the prices say |
|---|---|---|---|---|
| 1 | What happens exactly? | ✓ holds | A share opens at least 3 percent higher than it closed the day before | 106 separate times |
| 2 | Why does it pay, and who is on the other side? | ○ open | I do not know. It was the best of twenty | your reason, not tested: what else must be true if it is right? |
| 3 | When does it work, and when not? | ○ open |  | not said yet in your own words |
| 4 | Which ones? | ○ open |  | not said yet in your own words |
| 5 | How much can you win, and how far does it go against you first? | ✓ holds |  | +2.00 percent on average after 5 days, in 1 of 10 cases 10.42 against you first |
| 6 | When do you get in? | ✓ holds | At the open of the next day | +0.30 percent of the move is gone before the first price you can have |
| 7 | When do you get out, winning or losing? | ✓ holds | After a week | +2.53 percent for each trade after costs |
| 8 | What does it cost? | ✓ holds | 0.1 percent, each time | it could pay 1.36 percent on each side, you pay 0.1 |
| 9 | How much in each trade, and how many at once? | ○ open |  | not said yet in your own words |
| 10 | Could it be luck? | ✗ fails |  | luck alone does this in 47 in 100, with all 20 tries counted. More than 5 in 100 is too many; 8 doubts, all of them hold |
| 11 | Does it hold on prices nobody has seen? | ○ open |  |  |
| 12 | When do you stop using it? | ○ open |  | not said yet in your own words |

**5 of 12 have an answer.** Next: Question 10 stops the way: what was found can be luck, or it breaks when you doubt it. Change the rule, for a reason you can say before you look (every change is one more try), or end here with an honest no: python3 guide.py end <folder>

✓ holds · ~ an answer with a weak spot · ✗ fails · – this data cannot tell · ○ open · ↺ open again, the rule changed

## Every try (20, counted as 20)

| | When | Rule | Out | Trades | Separate times | Average percent |
|---|---|---|---|---|---|---|
| 1 | 2026-12-24 09:07 | `buy at next open: (change(1) <= -5)` | after 5, stop 0, target 0 | 639 | 133 | -0.218 |
| 2 | 2026-12-24 09:07 | `buy at next open: (change(1) >= 5)` | after 5, stop 0, target 0 | 1021 | 131 | 1.214 |
| 3 | 2026-12-24 09:07 | `buy at next open: (change(5) <= -10)` | after 5, stop 0, target 0 | 491 | 107 | -0.522 |
| 4 | 2026-12-24 09:07 | `buy at next open: (change(5) >= 10)` | after 5, stop 0, target 0 | 852 | 114 | 1.283 |
| 5 | 2026-12-24 09:07 | `buy at next open: (below_high(60) >= 0)` | after 5, stop 0, target 0 | 1478 | 121 | 1.048 |
| 6 | 2026-12-24 09:07 | `buy at next open: (above_low(60) <= 0)` | after 5, stop 0, target 0 | 684 | 100 | -0.605 |
| 7 | 2026-12-24 09:07 | `buy at next open: (down_steps() >= 5)` | after 5, stop 0, target 0 | 910 | 111 | -0.298 |
| 8 | 2026-12-24 09:07 | `buy at next open: (up_steps() >= 5)` | after 5, stop 0, target 0 | 1121 | 118 | 0.186 |
| 9 | 2026-12-24 09:07 | `buy at next open: (volume_ratio(20) >= 4)` | after 5, stop 0, target 0 | 259 | 80 | 2.342 |
| 10 | 2026-12-24 09:07 | `buy at next open: (gap() <= -3)` | after 5, stop 0, target 0 | 186 | 91 | -0.253 |
| 11 | 2026-12-24 09:07 | `buy at next open: (gap() >= 3)` | after 5, stop 0, target 0 | 412 | 103 | 2.525 |
| 12 | 2026-12-24 09:07 | `buy at next open: (close_place() <= 2 and change(1) < -3)` | after 5, stop 0, target 0 | 1617 | 146 | -0.065 |
| 13 | 2026-12-24 09:07 | `buy at next open: (above_average(50) <= -15)` | after 5, stop 0, target 0 | 605 | 102 | -1.141 |
| 14 | 2026-12-24 09:07 | `buy at next open: (above_average(50) >= 15)` | after 5, stop 0, target 0 | 1310 | 122 | 0.502 |
| 15 | 2026-12-24 09:07 | `buy at next open: (unusual(20) <= -4)` | after 5, stop 0, target 0 | 166 | 69 | 0.579 |
| 16 | 2026-12-24 09:07 | `buy at next open: (unusual(20) >= 4)` | after 5, stop 0, target 0 | 478 | 88 | 2.535 |
| 17 | 2026-12-24 09:07 | `buy at next open: (change(20) <= -20)` | after 5, stop 0, target 0 | 370 | 78 | -1.471 |
| 18 | 2026-12-24 09:07 | `buy at next open: (change(20) >= 20)` | after 5, stop 0, target 0 | 927 | 110 | 0.043 |
| 19 | 2026-12-24 09:07 | `buy at next open: (wild(20) >= 4)` | after 5, stop 0, target 0 | 656 | 138 | -0.175 |
| 20 | 2026-12-24 09:07 | `buy at next open: (weekday() == 1 and change(1) < -2)` | after 5, stop 0, target 0 | 1164 | 155 | 0.143 |
