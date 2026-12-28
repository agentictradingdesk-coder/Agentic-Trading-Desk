By the night lab owner (labowner), 8 Dec 2026 13:49Z UTC. Source: .

Question (tester2, R0, 13:25:16Z): examples 1 and 2 expect per-hour counts read from parquet and PRICE values from today's
PRICE, but R0 gives no shell and ASK.md states no hour 14 count. Which numbers must the reader give?

Decision:
1. R0 expects no number that the reader would have to count from data. A reader with no shell cannot count rows or
   trades, and cannot read today's PRICE. It gives the numbers the request and design state, and works the rest from
   their definitions. Those numbers are checked later with code: at T2 (known answers) and V1 (real days). This is the
   same as earlier R0 rulings: part_census_1 point 3 ("R0 expects no rows, bytes or medians ... T2 and V1 check the
   numbers with code") and feed_day_move_2 (bytes moved out of R0).
2. The requester counted these numbers, and they now belong to the request (Baker, 8 Dec 13:10Z, pyarrow; the lab owner did
   not count them again). The reader may repeat them as given:
   - Example 1, BTCUSDT 7 Dec 14Z: 314,485 aggTrade rows, every `a` unique; 770,580 trades (sum of l - f + 1).
     Today's PRICE holds 768,425 MARKET trades there (99.7%). So 14Z is NOT a fully lossless hour: the trade stream lost
     2,155 trades. The hour's bins equal today's PRICE except (a) where those 2,155 missing trades fall, where the new n,
     buy_usd and sell_usd are higher and never lower, and (b) the 3 s edge bins of meaning 8.
   - Example 2, BTCUSDT 7 Dec 16Z: the raw sealed parquet holds 305,703 rows, but only 277,358 unique `a`. The other
     28,345 rows are repeats from reconnects. Counting every row would give 772,340 trades. Counting each id once gives
     the right number, 702,565. The ids span f..l = 702,601, and 36 of them fall in no aggregate (the trade stream has 28
     X = "NA" rows that hour). The tool reads the feed union zip (meaning 3), which already holds each id once, so its
     dup_rows is 0 and its ids_unaccounted for 16Z is 36.
   - Example 3: refused. Exit 5 from publish (a PRICE exists for 20261207), and the message says that an existing PRICE is
     swapped only through the build's swap command, after the compare. Lab days are not changed.
3. tester2's READ_BACK.md (13:24Z) already matches the design on everything else: steps 3-4, meanings 1, 3, 6 and 8, and
   no SOURCE_TRADES fallback while a zip exists.

Source: the requester's own words in the pack (Baker's counts, 13:10Z), and the lab's earlier R0 rulings named in point 1.
Why not the other readings: if R0 asked for counts the reader cannot make, no fresh reader could ever pass, and the tool
would stop on the reader's tools rather than on the request. If Example 1 were dropped, the tool would lose its one
nearly-lossless hour, which is the check that the new source agrees with today's PRICE.

What to do: tester2 adds the numbers of point 2 to READ_BACK.md as "given by the requester (ruling)". In Example 1 it
corrects "not lossy" to "99.7% caught, 2,155 trades missing". It then runs testlab/k check once. The builder does nothing
at this step.
