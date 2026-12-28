# Autopsy of run_001 (world-question)

1771 cases of the working months, each forecast by the model trained on the months before it. 77 groups looked at; the luck line from 500 draws of outcomes from the model's own forecasts.

## Rules: where the model is wrong beyond luck

- When after_news=yes & book_thin=no: drops came back 16.7 points more often than the model said (282 cases; 7 of 8 months the same way; corrected chance 0.002; +14.9 points without its five best days).
- When after_news=yes: drops came back 11.2 points more often than the model said (372 cases; 7 of 8 months the same way; corrected chance 0.002; +9.5 points without its five best days).
- When volume_high=no & after_news=yes: drops came back 12.3 points more often than the model said (251 cases; 7 of 8 months the same way; corrected chance 0.008; +10.0 points without its five best days).
- When us_session=yes & after_news=yes: drops came back 17.2 points more often than the model said (124 cases; 8 of 8 months the same way; corrected chance 0.010; +14.1 points without its five best days).
- When funding_positive=yes & after_news=yes: drops came back 13.3 points more often than the model said (186 cases; 7 of 8 months the same way; corrected chance 0.014; +10.5 points without its five best days).

## What to change next

Give the model after_news=yes together with book_thin=no: it is the largest error beyond luck. Then run the autopsy again: groups that share a reading with it often vanish once it is fixed.

## The ten largest group errors (all, for the record)

| group | cases | error, points | corrected chance | without 5 best days | months same sign |
|---|---|---|---|---|---|
| after_news=yes & book_thin=no | 282 | +16.7 | 0.002 | +14.9 | 7 of 8 |
| after_news=yes | 372 | +11.2 | 0.002 | +9.5 | 7 of 8 |
| volume_high=no & after_news=yes | 251 | +12.3 | 0.008 | +10.0 | 7 of 8 |
| us_session=yes & after_news=yes | 124 | +17.2 | 0.010 | +14.1 | 8 of 8 |
| funding_positive=yes & after_news=yes | 186 | +13.3 | 0.014 | +10.5 | 7 of 8 |
| weekend=no & after_news=yes | 269 | +9.7 | 0.058 | +7.3 | 7 of 8 |
| weekend=yes & after_news=yes | 103 | +15.0 | 0.092 | +9.8 | 7 of 8 |
| after_news=no | 1399 | -3.9 | 0.134 | -2.8 | 7 of 8 |
| funding_positive=yes & after_news=no | 696 | -5.4 | 0.158 | -3.9 | 7 of 8 |
| after_news=no & book_thin=no | 1052 | -4.1 | 0.234 | -2.8 | 6 of 8 |
