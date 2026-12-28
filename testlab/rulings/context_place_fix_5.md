# Ruling on context_place_fix, step T2 (lab owner)
Newest ruling of this tool: context_place_fix_4.md.

Question: the target (ruling 4) is the 3-second recount, but the design copies V0_1, which takes the range from minute-end mids;
that gives 14.6 not 17.6 at 12:04Z and 29.6 not 30.9 at 12:05Z.

Decision: the tool takes the range from 3-second prices; the target stays as ruling 4.
1. For each minute m, read the 3-second prices of guard_v9g G.prices once per coin-day and keep three numbers per minute: the
   minute's 3-second high, its 3-second low and its last 3-second price (the close at the minute end).
2. For every window (1h, 4h, 24h, 3d, 7d) ending at minute t: high = the max of the minute highs over every minute of the window,
   low = the min of the minute lows, close = the last 3-second price of minute t; place = (close - low) / (high - low) * 100.
   The window's minutes are all of its minutes, not V0_1's sampled steps.
3. new lows, new highs, since low, since high, fall, rise, net and eff keep V0_1's path method on the minute closes, with the window
   ending at t (ruling 2). Only place uses the 3-second range.
4. The minute highs, lows and closes are written once as parquet and reused on the next run; only new days are added. The builder
   measures one coin before the full run (limit 300 s a coin).
5. The expected values of Example 1 are Sleuth's: 12:04Z 17.6, 12:05Z 30.9, 12:06Z 28.5, each within 1 point.
