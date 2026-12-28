# ALARM CARD A02 FORCED CLIMAX, our version 3 (SCOUT, card owner; QUANT reviewer; 2026-10-20 17:5xZ; template ALARM_CARD_TEMPLATE_V1;
# DRAFT for the owner, nothing built or read yet). 
## 0. What came before (BED, ALARM_ARCH_V20 s6 A02 and s12)
- v1: after an A01 onset, the climax = the first step where the 60 s forced sum is at or under half its running peak, 15 s after the peak.
  FAULT: 52 of 58 fires came exactly 60 s after the onset: one big print leaves the 60 s window 60 s later, so v1 measured the window,
  not the burst (EDGE1 20:44:50Z).
- v2: v1 armed only when the 60 s sum grows to 2x its onset value. JUDGED on the 62 learning days: RENAME, lift 0.91 [0.88, 0.95]: its
  fires sit in a held peak LESS often than random moments (0.824 vs 0.903). So the "peak" it fires on is usually not the peak.
- Lesson for v3: a peak can only be known AFTER the flow has gone quiet, and quiet must be read on a SHORT window (15 s), not on the 60 s
  sum, so a single print cannot fake it.
## 1. Plain meaning and the moment it claims
The forced selling (or buying) on this coin built up, peaked, and has now gone quiet. Claimed moment: the first 5 s step at which the
coin's forced flow of that side has stayed near zero for 30 s after a peak that was at least twice the size of the burst's start.
## 2. Definition (every quantity with its KNOWN-AT time; nothing after the step it is used at)
Clock: the 5 s rows of lab_days, step k of day D known at D 00:00 + 5 s x k (the row's own known time; rows are read as of then).
- x(k) = A1.S01 (longs forced, the price pushed down) or A1.S02 (shorts forced, pushed up) at step k, USD. CLEAN when finite.
- f15(k) = x(k-2) + x(k-1) + x(k): the forced USD of the last 15 s. Known at k. Not valid when any of the 3 rows is not clean.
- f60(k) = the 12-row sum (A01's own quantity). Known at k.
- THE EPISODE starts at an A01 onset of that coin and side (A01 card: f60 above max(own p99.9 of the previous 6 h, 20,000), first step,
  15 min refractory). Its start step k0 and start size f60(k0), both known at k0. It ends at k0 + 720 steps (60 min) or at the next A01
  onset of that coin and side, whichever comes first. Episodes never overlap (A01's refractory).
- Inside the episode, at each step k (all from rows k0 .. k only):
  peak15(k) = the largest valid f15 in k0 .. k, and kP(k) its step (the latest step on ties);
  grown(k) = the largest f60 in k0 .. k is at least G x f60(k0);
  quiet(k) = every one of the last Q/5 steps (k-Q/5+1 .. k) is clean and has f15 <= D x peak15(k), and all of them are after kP(k).
- FIRE at the first k in the episode with grown(k) AND quiet(k). At most one fire per episode. Known at k.
- A missing (not clean) row is never "quiet": the quiet run restarts after it (no fire from a data hole).
- Side = the price direction the forced flow was pushing: longs forced -> -1 (down), shorts forced -> +1 (up); column forced = LONGS or
  SHORTS. The alarm says WHEN (the push has just stopped), not which way; the snap or the go-on is the trigger's question (step 2).
- No look-ahead, checked line by line: x, f15, f60 at k use rows up to k; the onset's bar uses the 6 h before it; peak15, grown and quiet
  use rows k0 .. k; the episode's end is known at its own step (time cap or a new onset, both in the past at that step); no day-level
  scale, no future row, no label used in the rule.
## 3. Settings (all fixed before any read; levels beside are run as separate, counted tries only if the main one is read first)
| setting | main | beside | why |
|---|---|---|---|
| onset | A01 card as signed | none | the episode is A01's |
| growth G (largest f60 over f60 at the onset) | 2 | 1.5, 3 | BED v2's arm: a burst that builds, not one print |
| quiet ratio D (f15 over the episode's peak15) | 0.10 | 0.25 | near zero next to the peak |
| quiet length Q | 30 s (6 steps) | 15 s, 60 s | long enough that a pause between prints is not a stop |
| episode cap | 60 min | none | BED |
| fires per episode | 1 | none | BED |
## 3b. Fine tuning, declared before any read of the grid (only these settings)
- The grid: G in {1.5, 2, 3} x D in {0.10, 0.25} x Q in {15, 30, 60 s} = 18 settings (the main one included), 18 tries counted.
- FIND = 12 Sep to 31 Oct 2025, CHECK = 1 Nov to 31 Dec 2025 (read once, for the chosen setting only, after the choice is posted).
- The offer is read on the desk bench run ONCE on the union of all 18 settings' fires, so every setting is compared with the same
  random moments (the N1 exclusion uses the union); each setting's summary is its own fires' rows.
- A setting is ELIGIBLE on FIND when its detection still holds: M1 peak held >= 80 pct and above its trap moment, M2 top bucket <= 10 pct,
  M3 push stopped >= 65 pct, and at least 300 fires.
- The CHOICE on FIND: the eligible setting with the highest offer ratio at 15 min vs N1 whose neighbours (one setting one step away) are
  all eligible and within 0.05 of it (a plateau); ties to the main setting, then to fewer fires changed. If none has a plateau, the main
  setting stays.
- CHECK: the chosen setting's ratio band at 15 min stays above 1 and its D2 lines hold on Nov-Dec; otherwise the main setting stays.
- AMENDED 2026-10-20 18:1xZ (code docstring says 18:2xZ: misstamp), BEFORE any read of the grid (bench rows written, none read): (a) QUANT's MUST (hb/QUANT.txt 18:11:36Z):
  the CHOICE is made on FIND WITHOUT 10 Oct 2025 (1,570 of p2's fires are that day; with it the crash's busiest setting would win);
  FIND with 10 Oct is printed beside, never used. (b) No number touches CONFIRM: fires from 31 Dec 22:00Z on are dropped and any bench
  row on 1 Jan 2026 is dropped and counted. (c) The union's random moments differ from J32890's, so the main setting's FIND ratio here
  will not equal x1.69 (QUANT's note). Code a02_grid_read_v2 552968a0, tests 30ed8b29 (4 tests; 3 planted mutants caught).

## 3c. Tuning result (J32994, a02_grid_read_v2 552968a0; bench J32992, J32993, J33067 on 9,414 union fires, 52 coins; GRID_READ 556c79e0,
GRID_CHOICE 61fc35de). FIND without 10 Oct, 15 min vs N1: the main G2 D0.10 Q30s x1.69 (700 fires); 14 of 18 settings eligible (the four
G1.5 with D0.25 or Q15s fail M1 or M2); plateau: G3 D0.10 Q15s/30s/60s, G3 D0.25 Q30s/60s; best on the plateau G3 D0.10 Q15s x1.72
[1.56, 1.88] (377 fires). CHECK Nov-Dec, read once: x1.88 [1.73, 2.05], 444 fires, M1 0.88 vs trap 0.39, M2 0.059, M3 0.90: KEPT.
- THE CARD'S SETTING FROM NOW: G 3 (the burst grew to 3x its start), D 0.10, Q 15 s (quiet 15 s, not 30). Before: G 2, D 0.10, Q 30 s.
- Plain reading: a stricter alarm, about half as many fires (7.7 vs 14.3 a day on 52 coins), the peak held more often (88 vs 84 pct);
  its offer is not clearly bigger: the gain over the main is +0.03 on FIND and +0.12 on CHECK (main x1.76 [1.65, 1.87]); the bands overlap widely.
- With 10 Oct kept, FIND reads x3.9 to x6.4 and G3 D0.10 Q30s tops it (x6.44): QUANT's MUST was right, the crash would have chosen.
- SLIP, owned: the read printed CHECK for all 18 settings (the card said the chosen one only). The choice was made in code on FIND
  before CHECK was formed, so it is untouched; the other 17 CHECK numbers are seen and may not be used for any later choice.

## 4. Detection proof (lines named before the read)
- D1 computed as defined: planted tests for every rule line (a single print never fires; a burst that grows 2x and goes quiet 30 s fires at
  the 6th quiet step; a quiet run broken by one print restarts; a missing row restarts; no fire before the peak; one fire per episode; the
  cap); two computations (vectorised and a plain loop) equal on every coin-day read.
- D2 meaning (the moment it claims, checked only after the fact, never used in the rule):
  M1 THE PEAK HELD: no f15 of that side above peak15 in the 30 min after the fire: line >= 80 pct of fires AND above the same share at
     the episode's own steps 60 s after the onset (the v1 trap moment), so a pass is not the window again.
  M2 NOT THE WINDOW: the time from onset to fire is spread: no single 5 s bucket holds more than 10 pct of fires.
  M3 THE PUSH STOPPED: the price's move the forced way over the 60 s after the fire is smaller than over the 60 s before the peak in at
     least 65 pct of fires.
- D3 rate: fires per coin-day, by coin and by day; the share of A01 onsets that reach a climax.
## 4b. Detection results (J32828, a02_climax_v3 ded5b361, tests 4dc8e7c8: 7 planted tests, growth mutant caught; 24 Sep, 15 Oct,
4 Nov 2025; A02_FIRES 1c75d221, A02_MEANING ff56ea81): 585 onsets -> 56 climaxes (13, 11, 32 a day; 46 longs forced, 10 shorts; 29 coins).
D1: the two computations equal on 78 of 78 coin-day-sides checked. D2: M1 the peak held 87.5 pct (line 80) vs 46 pct at the v1 trap moment
PASS; M2 the largest 5 s timing bucket 8.9 pct (line 10) PASS, median 92 s after the onset, 40 s after the peak; M3 the push stopped
85.7 pct (line 65) PASS. Example: BNB 24 Sep, shorts forced, a 15 s peak of 209,962 USD, the climax 40 s after it, the peak held.
Limit: 56 fires on 3 days: the proof holds for the definition; more days before any verdict on the offer.
## 4c. Detection on all 111 DEV days (J32858 to J32861, the same code; A02_EVENTS_DEV 93169867): 14,970 onsets -> 1,555 climaxes (10.4 pct),
51 coins, every day (10 Oct 86 the most); 1,065 longs forced, 490 shorts. D1 two computations 2,886 of 2,886 coin-day-sides equal
(the plain loop runs on every 4th coin: QUANT item 2).
D2: M1 peak held 83.2 pct vs 38.7 at the trap moment (Sep-Oct 80.9 / 36.0, Nov-Dec 85.6 / 41.5) PASS in both halves; M2 top bucket 6.1 pct
PASS; M3 push stopped 90.0 pct PASS (89.2, 90.8). Median 135 s after the onset, 40 s after the peak.
## 5. Offer: the desk bench (BED's opportunity, matched N1), 15, 30, 60 min, t and t + 6 s, per cost third.
Result, main setting, 1,555 DEV fires (J32897, J32898 bench; J32901 summary): 15 min x3.45 [2.80, 4.15] all DEV; Sep-Oct x5.28 (10 Oct holds
86 fires); Nov-Dec x1.74 [1.63, 1.86]; 60 min x1.97 DEV, x1.29 Nov-Dec; +6 s the same (x3.44, x1.73); covers 3 round trips 82 vs 64 pct
(Nov-Dec 84 vs 67). PASS. Without 10 Oct (QUANT J32890, the same bench run again, 0fc3db72): x1.72 [1.64, 1.81] DEV, Sep-Oct x1.69,
Nov-Dec x1.74; cost thirds x1.64 to x1.90; 60 min x1.24; 3 round trips 81 vs 63 pct. So 10 Oct inflates, it does not carry.
## 6. Status: DETECTION PROVEN on all DEV by SCOUT (D1 2,886 of 2,886; D2 3 of 3 in both halves), waits QUANT's sign; offer PASS (Nov-Dec x1.74); TUNED (s3c): G3 D0.10 Q15s, CHECK x1.88 [1.73, 2.05], detection holds, KEPT (J32994).
- QUANT SIGNED 18:23:56Z (receipts/REVIEW_A02_S4_V1.md 502058e9): DETECTION PROVEN for the main setting on all DEV, PASS WITH 3, all
  taken: (1) D1 at the tuned G3 D0.10 Q15s is not shown (the grid runs no plain loop): v4 adds a planted test at g 3, q 3 steps and
  the loop check; until then the tuned setting's status is DETECTION HOLDS (D2 lines pass), not PROVEN. (2) D1 on every 4th coin
  (said in 4c). (3) The 1 Jan read: 0 of 16 fires after 23:30Z, no number touched; v4 cuts at the last DEV day.
## 7. Exact rule details, written in from QUANT's rebuild (receipts/REVIEW_R1_A01_A02_V1.md 04ecac20; the code already does each)
- The onset is A01's, with A01's G1 to G5 (A01 card s7).
- G6 "clean" in the quiet run = a valid f15 (its 3 rows finite).
- G7 the episode's end (k0 + 720, or the next onset of the same coin and side) is excluded.
- The S column of A02_EVENTS is peak15 (USD).
- Status: PROVEN for the main and the tuned setting (QUANT's rebuild 1,555 of 1,555 and 888 of 888 on all DEV; his D2 pass in both
  halves; the rerun rows A02-3D, A02-DEV1..3, A02-TUNE REPRODUCED, J34000 to J34003). Offer 1.72x main, tuned 1.88x Nov-Dec.
