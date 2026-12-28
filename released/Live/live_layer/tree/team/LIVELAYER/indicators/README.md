# livelayer indicators (BUILD1, 23 Oct 2026; plan team/BUILDTEST/BUILD1/BUILD_PLAN_LIVE_INDICATORS_V6.md section 11, LAB1 PASS 06:08:56Z)

Protocol: research-tool-design V3 (the owner 23 Oct 06:11Z). Owner seat BUILD1; reviewer LAB1 (it runs live).

## Design note
1. QUESTION: what are the NAUTILUS catalogue values (first NAUTILUS.S01 SMA 20, S02 EMA 20, S09 VWAP from 00:00) of each coin at each
   minute end, live, exactly as layer 0's producer would compute them from the same trades?
2. UNIT: coin x minute end P (the producer's clock: 1 min, value at P).
3. KNOWN AT: the value at P uses only trades stamped in (P - 60 s, P] AND received by P (C13 rule 1), and the chain of candles before
   P; it is computed at the first live step at or after P + w (the trade stream's wait), known_at = that compute time (the live layer's
   stamp rule). Nothing after P enters the candle of P.
4. INPUTS: the live trade rows (feed_v5 follower, the same rows the engine's PRICE and A1 get); the engine's per-coin live spans and
   thin state (a1_v3, the same reader rules C13 uses); the producer prod_NAUTILUS_v4.py 2ad9df92f9f4f82f imported by sha16 (its
   Chain, Ema, q12; settings SETTINGS_NAUTILUS_V2.tsv by sha16). SETTINGS: published codes (S01, S02, S09), warm-up rule.
5. NOT IN IT: no new indicator definition (the catalogue's only), no outcome, no alarm built on them, no change to the producer; the
   other 81 NAUTILUS values are computed (the Chain gives all) but not published until asked.

## The one re-code: the candle (prod_C13_v3 trades_at + NAUTILUS candle(), rules 1 to 8 and 2)
- window rows: stamped in (P - 60 s, P], received by P; BAD rows out (bad price or amount);
- reason, in order: NO_FILE (live: never, the stream exists), TRADES_HOLE (not alive at P, or no good row and none to carry), THIN_FEED
  (the thin rule at P), BAD_INPUT (a bad row in the window): a reason gives no candle (the Chain is not stepped: rule 3);
- no good row in the window but alive: the last good row received by P is carried: o = h = l = c = its price, volume 0;
- else: open = the first good row (exchange order, then id), close = the last, high/low = max/min, volume = sum of the rows' amounts
  (dollar units over price on the day's scale, rule 2), known_at = the latest receive time of the rows;
- the live layer holds, per coin, the trades of the last 60 s with their receive time (a ring; tested in the RAM test).

## Tests (written first; test_livelayer_v1_ind_v1.py)
I1 CANDLE = PRODUCER: on a planted 3-day world of real-format files (holes, thin, carry, no trade, bad rows, duplicate ids, ties),
   the live candle of every coin-minute = prod_C13_v3 trades_at + prod_NAUTILUS_v4 candle() at the same P, field by field;
I2 VALUES = PRODUCER: the live S01/S02/S09 = prod_NAUTILUS_v4.day(D) on the planted world (every minute, every coin);
I3 KNOWN AT / PREFIX: a huge trade received 1 ms after P never changes the candle of P; cutting all rows after P changes nothing at P;
I4 RESTART: WARM (Chain state in the checkpoint) = uninterrupted; COLD warms the Chain from the sealed record (LAB1 MUST (1));
I5 PIN: a producer with another sha16 is refused at START with a named line, never a crash loop (LAB1 MUST (2));
I6 RAM: the 60 s ring of an 84-coin busy hour stays bounded (LAB1 MUST (3));
I7 COST: step p99 with 84 Chain steps a minute measured on a daycross replay (LAB1 MUST (4));
I8 MUTANTS: received-by dropped, carry dropped, open = last row, volume = qty: each must FAIL I1 or I2;
I9 CATALOG: every published code is a METRICS_V1 row (NAUTILUS.S01, S02, S09), checked from the file.
Then a REAL tie: one replayed day's S01/S02/S09 = the built NAUTILUS part of that day, every coin and minute, differences named.

## Checklist (V3)
- [x] looked first (METRICS_V1 NAUTILUS codes; prod_NAUTILUS_v4; prod_C13_v3; live_keep_NAUTILUS_v1 (the old live keeper, same idea))
- [x] design note
- [x] own folder with README (code and tests to come)
- [x] values through lab3.write (seal_v9 part IND_LIVE, CLOCK 60 s; test E7 reads it back)
- [x] tests I1-I10 with 6 mutants (test_livelayer_v1_ind_v2.py), engine E1-E8, shadow S18
- [ ] real tie (one replayed day = the built NAUTILUS part)
- [ ] LAB1 review; smoke on the real feed; START PASS; owner installs; 24 h shadow; external check (the live-vs-build tie)

## Files and status (23 Oct 07:3xZ)
- livelayer_v1_ind_v2.py 3a7ea01f: the block (v1 1b4e3b55 kept as the reference): candle built row by row in minute buckets (84-coin real
  probe: minute() mean 15 ms, max 108 ms); LEAN CHAINS (3 a coin, rule 13), not the producer's whole Chain (0.9 GB avoided).
- A LATE CHAIN (a fresh block: install, COLD): S01 after 20 candles, S02 after EMA_SETTLE 600 candles, S09 from the next 00:00; before:
  LIVE_WARMUP (stale). Named deviation, test I10 (all given values = the producer).
- test_livelayer_v1_ind_v2.py b9f06c39: 10/10, mutants 6/6. test_livelayer_v1_engine_v14_ind.py 85c3cfb2: 8/8 (engine v14 + seal v9).
- In the live layer: code/livelayer_v1_engine_v14.py, seal_v9, shadow_v15, launchd settings_shadow_v7 (engine ind true), plist_v11.
- OPEN: COLD backfill of the chains from the feed record (LAB1 MUST (1)): today a COLD start gives late chains (values as above).
