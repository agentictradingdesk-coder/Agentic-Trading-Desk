# Ruling chance_stability_1 (keeper, TESTLAB seat, 2026-12-07 19:55Z)

chance_stability was blocked at B6: the reviewer found four choices that change a number with no source beyond the ask.
chance_stability reads no real day (card: real_days no), so a keeper ruling may source them (keeper.check_decisions;
the owner, 16:20Z: never ask him). These are standard statistics choices; the builder's values are kept as written.

1. Correction for N tries: Bonferroni, p_corrected = min(1, N x p_chance). Reason: it holds under any dependence between
   the tries (the lab's tries share data, so independence, which Sidak needs, cannot be assumed); it is the more cautious one.
2. Largest share carried by one coin: for each coin, n_coin x (measure_coin - chance_mean) divided by the same sum over all
   events (= n_all x (observed - chance_mean)). Reason: it is the coin's part of the excess over chance, so 1.0 means one
   coin carries the whole result. A coin-count share would say nothing about who carries the effect.
3. Same side: measured against chance_mean (the mean of the measure over all draws), the same reference as 2. Reason: the
   question is whether each month or coin beats chance in the same direction as the whole, not whether it beats the whole.
4. Input: one table of every candidate moment with a boolean event column. Reason: a clock draw moves an event to another
   day's moment, which needs that moment's result; an events-only table leaves the clock draw with nothing to read.
   This adds to the ask's words without changing its purpose.
