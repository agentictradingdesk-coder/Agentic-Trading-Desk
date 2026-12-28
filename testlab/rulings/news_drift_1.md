By the night lab owner (labowner), 8 Dec 2026 22:28Z UTC. Source: .

Question (tester, R0, blocked 22:27:40Z): examples 1 and 2 give the same call (coins BTC,ETH; days 20260217) and the
visible page names no expected value. Which output values should the reader give for each, and which edge does example 2
test? The events need GDELT tone through the reader and guard_v9g prices, which R0 cannot work out by hand.

Decision:
1. R0 expects no value that has to be read from data: no t_first, no tone, no breadth from stored rows, no price moves,
   and no guard_v9g refusal text or ALLOWED_CD membership. The ruling is the same as news_watch_1 point 2,
   price_from_aggtrade_1 point 1, part_census_1 point 3 and feed_day_move_2. Those values are checked with code at T2
   (planted rows and planted prices) and at V1 (Accepted when (1): "the rows of examples 1 and 2 come out as written").
2. Two examples with the same call are allowed. Example 1 is the normal row content of one story. Example 2 is the edge
   behaviour found in the same run's output. One run proves both.
3. What the reader gives from the request and design alone:
   - Example 1 (normal): five files are written to out: EVENTS, MATCHED, TABLE, BIG_FALLS and COUNTS (.parquet), plus the
     receipt (design step 10). A MARKET story gives one row per asked coin (meaning 8), so BTC and ETH each get one row per
     kept checkpoint: 0, 15 and 30 min, at most 6 rows for each story. A checkpoint is kept only when level_at is P1, P2 or
     P3 (step 5). cost_bps is 17 for BTC and ETH (cost line; HYPE alone is 13). half is H2, because 20260217 is in
     2026-01-01..2026-03-28 (meaning 12). The rules, written as the request words them:
     - direction: tone_mean <= -3 is down, >= +3 is up, anything else (or empty) is none (meaning 4).
     - state: prior over t_c-900..t_c, in the story's direction, in cost units: >= +1 is with, <= -1 is against,
       otherwise flat (meaning 5).
     - signed_cu_h: the move in the story's direction / cost_bps. A down story with a positive log move therefore has a
       negative signed_cu.
     - abs_cu_h: |move| / cost_bps.
     The story's numbers go in as "checked at T2/V1 (ruling news_drift_1)".
   - Example 2 (edge) tests three edges, each taken straight from the design:
     (a) A horizon the guard refuses (meaning 7). When t_c + 1440 min reaches a day guard_v9g refuses, move_bps_1440 and
         signed/abs_cu_1440 are empty. why_not_1440 carries the guard's reason, and COUNTS counts the row. The horizon is
         never 0 and never filled. Whether 20260218 is such a day is a guard fact, so it is checked at T2/V1.
     (b) A doubled item. Two class rows with the same item_id at one checkpoint count once: n_items is the distinct
         item_id count, and tone_mean is the mean over distinct GDELT items (step 5). level_at still takes the best level
         among all rows known at t_c, so a duplicate row with a higher level can raise it.
     (c) The checkpoint edge. Only rows with known_at_utc <= t_c count. A row known exactly at t_c is in that checkpoint.
         A row known after t_c is only in later checkpoints (step 5; Accepted when (3), the row planted 1 s after).
   - Example 3 (must refuse): both calls are refused before any read and nothing is written (step 1, R12). 20251010 is
     refused because it is not in guard_v9g ALLOWED_CD (the allowed days are 2025-10-11..2026-03-28, as the request's data
     table says). 20260601 is refused because days on or after 2026-06-01 are never read. The run exits nonzero with the
     reason.

Source: ASK.md design steps 1, 5 and 10, meanings 4, 5, 7, 8 and 12, and Accepted when (1) and (3); the lab's earlier R0
rulings named in point 1. Standard method: an event-study R0 checks how the windows and counts are defined, and code
recounts the values.
Why not the other readings: if the reader had to give the hidden numbers (moves, tone means), R0 could never pass,
because a reader with no shell cannot read tone or prices. Splitting example 2 into a second call would add a run without
testing anything new. Dropping the numbers altogether would lose them, so they stay in force at V1 (Accepted when (1)).

What to do: the tester writes READ_BACK.md with point 3 for each example. Wherever a data value would go, it writes
"checked at T2/V1 (ruling news_drift_1)". It then runs testlab/k check once. The TESTLAB seat moves the data values in the
hidden Expected of examples 1 and 2 out of the R0 answer line and into the T2/V1 checks, as feed_day_move_2 did. These
values are the t_c values, priors, moves, signed cost units, tone means, the whdh.com, wral.com and yakimaherald.com
names, and "2026-02-18 not allowed". They stay word for word as V1's Accepted-when (1) values. At T2 they go into the
tests through planted rows (a duplicate item_id, a row at t_c + 1 s) and a planted guard refusal for +1440. The builder
does nothing at this step.
