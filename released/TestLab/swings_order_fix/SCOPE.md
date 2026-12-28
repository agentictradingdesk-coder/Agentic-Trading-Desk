# Scope: swings_order_fix

## Job
For any coin and allowed day, find why SWINGS_V0_1 gives point lists (start, p1, p2, p3) that are not in time order and whose kinds are swapped, fix the producer six_layers_v0_1.swings_one so the points' times are strictly falling, their kinds alternate and each is a real extreme of its span, and write SWINGS_V0_2 numbers and table lines for all coins and allowed days, linked to the table (ASK.md Job, Output).

## Not its job
- No new swing sizes or definitions: the dials (register C13) stay the source (ASK.md Not its job; ruling 1 point 1).
- Never overwrites SWINGS_V0_1: the fixed points go in the new edition SWINGS_V0_2 (ASK.md Not its job).
- Never gives a row for a day not in ALLOWED_CD: such a call is refused by the guard, with no row (ASK.md Example 3).
- Never keeps a point because V0_1 stored it, and never guesses a minute: a point whose minute cannot be found on a bar is not known (NaN, t -1) (ruling 1 point 2; ASK.md Meanings decided).

## Who calls it
The sequence reader (levels) and Sleuth's minute picture, for the last swing highs and lows before the minute, location only (ASK.md Who uses it and for which decision). The request comes from the lab owner for Sleuth (STRATEGY), 09 Dec 2026 13:02Z (ASK.md Requester).
