# Scope: yday_high_fix

## Job
For a coin, find which price series and day end the producer of register C11.S06 (yesterday's high, % distance from the close) and its twins C11.S07, C11.S01 and C11.S02 uses, fix it so "yesterday" is the full previous UTC day including its last minute, and write a corrected register edition beside the REG files (ASK.md Job).

## Not its job
- No change to the reader's LEVELS logic: it only copies the register (ASK.md Not its job).
- Never overwrites the current REG files: the corrected values go in a new edition beside them (ASK.md Not its job).
- Never gives a value from a partial day: a day whose previous day is not allowed gets "not known (NaN) with the reason" (ASK.md Example 3).
- No other register column: C11.S01, C11.S02, C11.S06 and C11.S07 are its only outputs (ASK.md Output).

## Who calls it
The sequence reader's LEVELS and Sleuth's minute picture, for the decision the ask names word for word: "is the price above or below yesterday's and today's high and low" (ASK.md Who uses it and for which decision). The request comes from the lab owner for Sleuth (STRATEGY), 09 Dec 2026 13:02Z (ASK.md Requester).
