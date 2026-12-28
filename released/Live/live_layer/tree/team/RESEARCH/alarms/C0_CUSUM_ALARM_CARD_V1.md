# C0 THE CUSUM ALARM, card (QUANT, card owner; SCOUT reviews; 2026-10-20T17:40:14Z; template ALARM_CARD_TEMPLATE_V1 727bf58d; DRAFT)
## 1. Name, plain meaning, the moment it claims
- C0 CUSUM ALARM = BED's signed ALARM setting (bar 5, floor 0.30 pct; the owner signed 15 Oct 17:42 Berlin; team/BED/notes/CUSUM_ALARM_V1.md).
- Plain: the coin's price has just made a run, up or down, that is fast and unusual FOR THAT COIN (measured in its own normal moves).
- The moment: the sweep time t at which the coin's running total of step moves passes the bar while the run's raw move is >= 0.30 pct.
## 2. Definition (BED's code, frozen package c22, imported: cusum.trigger V9Textbook, cusum.driver.run, cusum.signed.ALARM)
- Inputs: the coin's 3 s closes (lab3.bins PRICE, purpose research; t = the last trade time tl; bins with trades only); equal to BED's
  PX3S2 (J32276). Fed as the live engine: a sweep every 3.2 s; a coin is fed when a new close has arrived and 20 s have passed (about
  22.4 s a step). Known at t (the sweep), from closes up to t.
- Rule: r = log step move; sigma from step-to-step changes (EWMA, about 2 h, read before the step); y = r / sigma held in [-3, +3];
  S_up = max(0, S_up + y - 1), S_dn = min(0, S_dn + y + 1); FIRE LONG when S_up > 5 and the run's raw move R_up >= 0.003 (log), then
  S_up = R_up = 0; SHORT the mirror. Warm-up: no fire in the first 800 s; a fire in the first 2 h of a span is flagged and never scored.
- Side = the PRICE direction into the fire (+1 LONG: it ran up; -1 down), the desk convention. S = the run's raw log move. Mode (label):
  VOLATILITY or CHANGE from the wildness counter (label only, never a fire).
- Not a fire: inside warm-up; a missing day ends a span and the next starts cold (COINDAYS_CUHALF NO_FILE days).
## 3. Settings (cusum.signed.ALARM, frozen c22 7e2a11d3; BED's sheet, CUSUM_ALARM_V1 section 3)
| setting | value | source |
|---|---|---|
| step (cadence_s) | 20 s (really about 22.4 s) | BED, signed |
| bar (h_bar) | 5 normal moves | BED, signed (bar 7 the first version, kept beside) |
| drift allowance (k_drift) | 1 | BED |
| floor (min_move) | 0.30 pct (0.003 log) | the owner's sign 15 Oct (0.10 pct = BAR5, kept beside) |
| step cap (y_cap) | 3 | BED |
| normal (scale, com_s) | diff, 7,200 s | BED |
| warm-up | 800 s no fire; 2 h flagged | BED, EDGE1 12:50:16Z 15 Oct |
| wildness (vol_k, vol_h, window, cap, q) | 0.75, 8, 180 steps, 3, 0.5 | BED (label only) |
## 4. Detection proof
D1 COMPUTED AS DEFINED: DONE. BED's rule on OUR bins gives CU-HALF's fires 11,884 of 11,884 (52 coins, 10 Sep to 31 Dec 2025, J32393
  62ca0f28); BED's own units and theory check (CUSUM_ALARM_V1 s4); our causality test (a span cut at a day keeps its fires).
D2 MEANING (named here before the read; per scored fire of DEV, from our bins):
  M1 the run is real: d x (log close at t - the opposite extreme of the closes in the 60 min before t) >= S - 1e-9, line >= 95 pct
     of fires (S telescopes to the run's start price; a run longer than 60 min is the only allowed miss).
  M2 the side agrees with the price: d x (log close at t - log close at t - 5 min) > 0, line >= 95 pct.
  M3 fast for that coin: d x (15 min move to t) over the coin's median absolute 15 min move at minute ends of the 7 days before, line:
     median >= 2 and >= 75 pct of fires above 1.
  Noise beside (BED's, not recomputed): shuffled-price fires as a share of real fires 7.3 pct for this setting (gate 3, 17 coins).
D3 RATE (named here): fires per coin-day per coin and per day; line: no coin above 5 pct of all fires, no day above 3 pct.
## 5. The offer test: DONE, PASS (J32324 2d2e1690, BED's matched N1): 15 min x1.85 [1.80, 1.90] Nov-Dec, x6.60 Sep-Oct; 3 round trips
   covered 80 vs 54 pct; t + 6 s the same.
## 6. Status: DRAFT (D2 and D3 to read; then SCOUT's review -> PROVEN). C1 (its own side as the trigger) was read before this card:
   KILLED (J32462), kept as a step 2 finding.
## 4b. Results (QUANT 2026-10-20T17:45:40Z; read once each)
- D2 MEANING (J32635, J32636; 11,781 scored fires): M1 the run of S is in the raw closes 100 pct (PASS, line 95); M2 the side agrees over
  the last 5 min 94.2 pct: FAIL by 0.8 point (CHANGE 97.5 pct pass; VOLATILITY 91.4 pct: in 1 of 12 wild fires the last 5 min already
  turned); M3 fast for that coin: median 4.3x its normal 15 min move, 83 pct above 1 (PASS, lines 2 and 75).
  So the claim is kept as measured, renamed precisely: "a fast run of at least 0.30 pct, unusual for the coin, that ended within the last
  hour; in 94 pct of fires (VOLATILITY 91) still moving that way over the last 5 min". The side is the run's, not a forecast (C1).
- D3 RATE (TRIGGERS_ALARM_CUHALF, DEV): 11,781 fires, 2.08 a coin-day (median coin 2.24; CRV 0.20, SEI 1.08 the least; LIT 3.2, AVAX
  3.0 the most); no coin above 2.8 pct of fires (PASS, line 5); 10 Oct holds 4.3 pct (FAIL, line 3). Without 10 Oct (J32654) the offer
  stands: 15 min x1.86 [1.82, 1.90] DEV, x1.88 Sep-Oct (x6.60 with it), x1.85 Nov-Dec: the day inflated Sep-Oct, it does not carry the pass.
## 6b. Status: DETECTION computed as defined (D1) and its meaning measured (D2: 2 of 3 lines, the miss named); rate even across coins,
   one crash day heavy but not carrying; OFFER PASS. Asks SCOUT's review to be PROVEN with the renamed claim.
- Noise ON OUR DAYS (J32713 cusum_noise_v1 6f264a1e; BED's shuffle as in his battery: the fed moves permuted within each UTC day, BED's
  driver and trigger imported): the real replay gives CU-HALF's scored fires exactly (11,781 of 11,781); shuffled 726: noise 6.2 pct
  (PASS, BED's line 10 pct; his 7.3 pct for this setting on 17 coins 2024-25).
## 6c. Status: PROVEN (SCOUT signed 17:51:50Z on c843168c and its 4b, with the renamed claim; his note, noise on our 52 coins, answered by J32713: 6.2 pct). To step 2 when the owner says go.
