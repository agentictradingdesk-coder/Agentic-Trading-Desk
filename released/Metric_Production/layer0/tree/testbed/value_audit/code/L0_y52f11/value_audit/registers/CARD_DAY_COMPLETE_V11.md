# CARD_DAY_COMPLETE_V11 (HCK2 for the JUDGE, 7 Oct 2026, PAPER F258): code/day_complete_v24.py 0d48c6868900e780

Asked by: the JUDGE, FOR HCK2 03:47:50Z (day_complete_v23 failed all 14 closes of pool A r6 on 'rows laid out as EVENT; the card gives MINUTE', and on the producers outside the window's 38).

## What it is
v23 (37ec97a0080f19cd, loaded whole by sha16; card CARD_DAY_COMPLETE_V10.md) plus ONLY two changes:

(G) The grid form of each name from its in-force edition.
- Catalogue: registers/L0B_METRIC_CATALOGUE_V3.tsv fb01487b9e0b4317 (785 rows) = L0B_METRIC_CATALOGUE_V2.tsv cc46a73a1ea5a486 row for row, with each producer's in-force edition, settings file and their sha16 (the newest row of registers/PRODUCER_EDITIONS.tsv 4e5c176e94d25007), and two columns: step_s, step_source.
- step_s: the step in seconds of the name's setting (a variant: its base's) from the in-force settings file's step_s column, when the in-force card gives the own clock (it names step_s). Else 60.
- Below 60 s today: A1 7 names, A2 20, B1 1, C1 8, C12 4, C3 4, D1 18, D4 16 (78; the cards A1 V5, A2 V6, B1 V7, C1 V10, C12 V4, C3 V6, D1 V2, D4 V4).
- Made by: day_complete_v24.py --make-catalogue OUT (opened 'x').
- Rule: a name of step s < 60 is laid out as STEP_<s>S when every row sits on its step (as_of = D 00:00 + k s, inside D). Each coin of its scope holds 86,400 / s steps (17,280 at 5 s, 2,880 at 30 s): a missing step or a repeated step is a COVERAGE A3 FAULT. Any other layout (rows off the step, or the minute ends only) is a COVERAGE F FAULT 'rows laid out as X; the card gives STEP_<s>S'. A good layout is a NOTE.
- Every minute end is a step, so the minute-end rows are then checked as v17 checks a MINUTE name (A3 over the 1,440, midnight, holes, DAY TO DAY).
- A name of step 60, and every name outside the catalogue (the above producers), is v17's, line for line.

(P) Presence by the day's build plan.
- A producer of the register with no part on the day is a COVERAGE A1 FAULT only when the day's BUILD_PLAN.tsv plans it (members or reused). Outside the plan: a NOTE 'not in the day's build plan (<n> producers planned)'.
- 'STREAM_HEALTH not built on the day' likewise.
- No BUILD_PLAN.tsv: v23's rule. HEALTH reads the A1 verdict as before (outside the plan: 'not on the day').

## Call (unchanged)
day_complete_v24.py <D> --root <root> --for <roster root> --workers 2 [--cat FILE]. The catalogue V3 is the default when the file exists. Every mode of v23 runs.

## Tests
- Selftest: v20 FIFTHS, v20 HEALTH, v21 EDITION, v21 FOLD, v22 CLOCK, v23 E6, and 11 G+P cases (5 s and 30 s whole: quiet; 60 s: v17; a step missing; a row off the step; minute ends only for a 5 s name; a minute end missing; a coin without a row; outside the plan NOTE, inside FAULT, STREAM_HEALTH; no plan: v23; the plan read from members and reused). V24 SELFTEST PASS (job 8713).
- Real day: job 8713, the close's call on ${DATA_DRIVE}/volat_l0b/_r2roots/20260707_r6 (55 s). COVERAGE, STREAMS, STAMPS, LOOKAHEAD, IDENTITY, FIFTHS, EDITION, CLOCK PASS. The 78 names NOTE STEP_5S or STEP_30S, every step present. 20 producers and STREAM_HEALTH NOTE (outside the plan of 38). HEALTH FAIL on one row: A5 S01 RANGE 'values 0 to 2.81253 outside its unit share: 0 to 1' (unit from METRIC_CLOCK_FIFTHS_V2.tsv line 62). CARD_A5_V5.md gives a share over 1, never clipped (E6, E10, E27). Not v24's: asked FOR JUDGE.

## Open
- The A5 S01 share bound (above).
- LEVELS (an above producer) has step_s and the own clock in CARD_LEVELS_V14; it is not in the catalogue, so its forms stay FORMS_CARD's (MINUTE, DAY, EVENT).
