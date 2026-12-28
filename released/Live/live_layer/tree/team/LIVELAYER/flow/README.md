# livelayer flow block, batch 2a (BUILD1, 23 Oct 2026; plan team/BUILDTEST/BUILD1/BUILD_PLAN_LIVE_METRICS_B2_V1.md)

Protocol: research-tool-design V3. Owner seat BUILD1; reviewer LAB1. The owner 09:12-09:24Z: flow, whales and the order book live, each
with its band where a percentage table exists.

## Design note
1. QUESTION: what are B1 (taker flow: buy and sell dollars, 300 s net flow all / whale / retail, whale blocks, ratios, market drift),
   B2 (VPIN of the last 1,000 trades, market one-sided share) and B3 (trade counts, blocks, dollars a minute) of each coin and of the
   market at each step of their clocks, live, exactly as layer 0's producers give them; and where each value sits in its band?
2. UNIT: coin (or MARKET) x step (60 s minute ends; B1.S09 every 5 s).
3. KNOWN AT: a value at P uses only trades stamped by P and received by P (the producers' rule 1); computed at the first live step at or
   after P + w (the trade wait); known_at = that compute time. The band uses the newest built PCT part, never a table of its own (LAB1
   09:18:31Z): its table day is written beside it; none built yet: absent, TABLE_NOT_BUILT.
4. INPUTS: the live trade rows (feed_v5 follower: the engine's own rows, the NA rows already dropped by engine v15); A1's Thin (the
   reader rule the producers read for THIN_FEED); the producers prod_B1_v3 efc2bc52, prod_B2_v1 4db4f278, prod_B3_v2 20653ca1 imported
   by sha16: their own Tape methods (part, last1000, vals, ev, window, cut), mkt, drift, med run on a LIVE TAPE: the same arrays their
   Tape builds from the day files (t, arr, side, bad, dup, units, block, cumulative sums), made from the live rows of the last 7,800 s
   (or 3,000 rows, the producers' D-1 tail), with alive / alive_all from the same rows' live spans; the bands: lab3/bands p_window on the
   newest built PCT part read by lab3.tb.
5. NOT IN IT: no new definition, no outcome, no alarm built on them; FLOWX (whale flow, aggTrades) is batch 2a's second block, without a
   band (no % rule); the order book is batch 2b.

## The re-code (named, proven by the tests)
Only the Tape's CONSTRUCTOR is re-made (live rows instead of the day files); every value line is the producer's own method. A market
setting that looks back (B1.S13 and S14: 120 minute ends of S12) uses the live S12 of the minutes the layer computed; after a start the
missing minutes are LIVE_WARMUP and the setting is SHORT_HISTORY (the producer's own reason) until 120 minutes are held.

## Tests (written first: test_livelayer_v1_flow_v1.py)
F1 B1 = prod_B1_v3.day(D), F2 B2 = prod_B2_v1.day(D), F3 B3 = prod_B3_v2.day(D) on a planted 3-day world (whales, blocks of one stamp,
late rows, a hole, thin, a bad row, a repeated id, one-sided coins): every setting, every step, every coin and the market: value,
reason, stale, flags; F4 prefix and known-at (a whale received 1 ms after P never in P); F5 WARM restart = unbroken; F6 band = the
build's BAND.BASE.<G> cell for the same value and table (a planted PCT part); F7 cost (84 coins, a busy real hour); F8 mutants
(received-by dropped, whale 24,999, block by stamp only, thin ignored, table of D-2 used silently): each fails a test.
Then a REAL tie on 21 Oct: every B1-B3 value of the live replay = the built BASE.B1-B3 of that day; bands = BAND.BASE.B1-B3.

## Checklist (V3)
- [x] looked first (PCT_GROUPS_INPUTS_20261023.tsv; the three producers; PCTMAKER README; LAB1 09:18:31Z)
- [x] design note
- [ ] tests F1-F8 with mutants, then code; real tie; values through lab3.write (part FLOW_LIVE with the day)
- [ ] LAB1 review; smoke on the real feed; START PASS; owner installs; 24 h shadow; external check
