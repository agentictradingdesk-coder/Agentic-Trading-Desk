# ALARM CARD A01 FORCED ONSET (SCOUT, card owner; QUANT reviewer; 2026-10-20 17:4xZ; template ALARM_CARD_TEMPLATE_V1; status DRAFT)
## 1. Plain meaning and claimed moment
Forced selling (or forced buying) on this coin has just started. Claimed moment: the first step at which liquidations of one side on the
coin jump above what is rare for that coin over the last 6 hours.
## 2. Definition
- Inputs (lab_days, BUILT 181 days from 20250910): A1.S01 = USD of LONG liquidations published on the coin in the last 5 s (forced
  selling); A1.S02 = the same for SHORTS (forced buying). 5 s clock: column k of day D is known at D 00:00 + 5 s x k. A row is clean
  when its value is finite. Read as AT LEAST: Binance publishes one print a coin a second (card MEANING_A1_V4).
- Rule, per coin and side: S(k) = the sum of the 12 rows k-11 .. k (all clean, else no sum); bar(k) = max(the 99.9th percentile of the
  coin's valid S over the previous 6 h, steps k-4,320 .. k-1, 20,000 USD); no bar when fewer than 90 pct of those 4,320 sums are valid;
  FIRE at the first step where S(k) > bar(k) and S(k-1) was not above bar(k-1).
- Refractory: no fire on the same coin (either side) within 180 steps (15 min) after its last fire, across midnight (fires are found
  from D-1).
- Side = the PRICE direction the forced flow pushes: longs forced -> side -1 (down); shorts forced -> +1 (up). Column forced = LONGS or
  SHORTS. Known at: the step's time.
## 3. Settings
| setting | value | from |
|---|---|---|
| window of the forced sum | 60 s (12 rows of 5 s) | BED ALARM_ARCH_V20 s6 A01 |
| bar percentile | 99.9 (levels beside: 99.5, 99.95) | BED |
| bar history | the previous 6 h, ending 5 s before the step (v1) | BED |
| floor | 20,000 USD | BED |
| cover | 90 pct of 4,320 sums valid | BED |
| refractory | 15 min per coin, both sides | BED (KILL 21:15:06Z) |
## 4. Detection proof (lines named before the read)
- D1 computed as defined: 8 planted tests (each rule line, the floor at exactly 20,000, the refractory across midnight, cover, the bar
  from the coin's own history; 2 mutants caught); two computations (vectorised, plain loop) equal on every coin checked (v1: 39 of 39
  coin-days, J32314). A planted test found a rounding bug in v1 (cumsum), fixed.
- D2 meaning: M1 ONSET: at least 70 pct of fires have, in the 5 min before the fire's 60 s window, under 25 pct of the fire's own 60 s
  sum (a start, not the middle of a burst). M2 PUSH: at least 60 pct of fires have the price moving the forced way (longs forced: down)
  over the 60 s ending at the fire. Results J32601 (v2 ffe90db2; A01_FIRES 8320ab6d, A01_MEANING 23588f27; 585 fires, the same as v1):
  M1 PASS 80 pct (longs 79, shorts 82; median 5 min before = 2.8 pct of the fire's sum); M2 PASS 97.6 pct (longs 98, shorts 96; median
  35 bp the forced way in that minute). Seen beside (no line): in the 60 s AFTER the fire the price moves the forced way 48.5 pct: a coin
  flip, so the push is at the fire, not after it (a question for step 2). P2 in v2: 39 of 39 coin-days equal.
- D3 rate: v1 on 3 days: 585 fires, 50 coins, 3.8 a coin-day; DOGE 30, BTC 27, ETH 27 the most.
## 5. Offer (the desk bench alarm_bench_v1, BED's opportunity and matched N1; QUANT J32497 on v1's fires)
15 min x1.48 [1.36, 1.59], 60 min x1.25; by day x1.16, x1.16, x1.70; +6 s the same; covers 3 round trips 85 pct vs N1 72 pct.
## 6. Status: DETECTION PROVEN by SCOUT (D1, D2, D3 on 3 days); OFFER PASS at 15 min (x1.48); waits QUANT's sign to be PROVEN.
## 7. Exact rule details, written in from QUANT's rebuild (receipts/REVIEW_R1_A01_A02_V1.md 04ecac20; the code already does each)
- G1 "S(k-1) was not above bar(k-1)": a missing S(k-1) or bar(k-1) counts as not above.
- G2 the refractory: a step exactly 180 steps after the last fire is still blocked; a fire needs MORE than 180 steps.
- G3 both sides crossing at one step: LONGS first (no case on DEV changed a fire).
- G4 the fire chain starts fresh at D - 1 00:00 (D - 1's fires count for D's refractory).
- G5 the percentile is numpy's default (linear).
- Status: PROVEN (all four proofs: tests and two computations; the moment in the prices; QUANT's rebuild 14,970 of 14,970 on all DEV;
  the rerun row A01-3D REPRODUCED, J34000). Offer 1.52x without 10 Oct.
