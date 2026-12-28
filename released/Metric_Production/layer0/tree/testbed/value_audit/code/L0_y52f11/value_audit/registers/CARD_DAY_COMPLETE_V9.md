# CARD_DAY_COMPLETE_V9: V8 plus CLOCK (every row on the one 5-second clock; rows at a fire's or a position's own moment listed apart as AT_FIRE; blocks a seal) and the VOLAT_FOR fallback (HCK2 for the JUDGE, 6 Oct 2026, PAPER F258; board item h22)

The tool: code/day_complete_v22.py 662e1a084d6995ff = code/day_complete_v21.py 0381db136adbf5d1 imported whole (its sha16 checked: another file stops the run) with CLOCK and the roster root fallback. Every check of V8 (registers/CARD_DAY_COMPLETE_V8.md 6d4f9203ce8be48f) runs as v21 runs it and gives the same rows (part 4). The full rules are the tool's docstring.

    python3 day_complete_v22.py <D> --root <l0b root> --for <roster root> [--workers 2] [--clock-known FILE]   (after each seal, the hook of code/day_build_v37.py; exit 0 SEAL PASS, 5 FAIL, 6 WAIT)
    python3 day_complete_v22.py <D-1> <D> --history <dirs> --for <roster root> --fifths-types <types> --registry <list of record>   (the pair, a runner job)
    python3 day_complete_v22.py --editions <day folder> | --selftest   (v21's)

## 0. In short (for the owner)

- Every row of a built day must sit on the one clock, a 5-second grid from 00:00:00 UTC. A row at a fire's own moment (fid=) or a position's (pid=) is listed apart as AT_FIRE; any other row off the clock is a FAULT and the seal fails.
- On today's finals (20260720_r4, 20260721_r6): 34 names a day off the clock, COIN_C5 18 and TRUTH_MINUTE 16: CLK's clock editions (cf: COIN_C5 edition 4 with pid=, TRUTH_MINUTE edition 3 on the grid) fix exactly these; Y1's 28 position names carry pid= and pass as AT_FIRE.

## 1. What changed from V8, each with its source

- CLOCK, per day, blocking: FOR HCK2 21:44:51Z ('the one-clock check lists rows that carry pid=<pid> (Y1 and COIN_C5 positions_off) apart as AT_FIRE, like fid= rows; TRUTH_MINUTE edition 3's rows sit on the 5 s grid with AT:<kv> in the flags'), FOR HCK2 21:52:59Z (YES, day_complete_v22), FOR CLK 17:09:32Z (2) (rows off the grid without an id: a KNOWN list when the editions are not ready).
- The roster root: --for, else VOLAT_FOR from the environment, else v17's default (FOR HCK2 21:46:21Z; v37's hook passes --for itself, FOR HCK2 21:52:59Z). --workers 2 by default (v21's).

## 2. What it reads

- code/day_complete_v21.py 0381db136adbf5d1 (and through it v20, v19, v17 by sha16); every part file <root>/<F>/<P>.tsv.gz, its banner and header lines skipped; the KNOWN list --clock-known FILE (producer and name columns; a producer alone: every name), none by default. The counts per part are cached in <cache>/<F>/CLOCK_<P>_<file sha16>_<tool sha16>.pkl.

## 3. The rules (CLOCK)

- K1: a row whose as_of_us is a multiple of 5,000,000 is on the clock.
- K2: a row off it carrying fid=<fid> or pid=<pid> is AT_FIRE: counted per part, a NOTE.
- K3: a row off it carrying neither: FAULT CLOCK_OFF_GRID, one row per producer and name, with its count, coins and first as_of; a producer and name of the KNOWN list: a NOTE KNOWN.
- K4: the rows carrying AT:<us> are counted.
- K0: one NOTE a part: rows, on the clock, AT_FIRE fid=, AT_FIRE pid=, off without either, with AT:, names.
- The verdict: FAIL with any FAULT; CLOCK is in the seal (V8's nine and CLOCK: ten blocking checks).

## 4. The proof (every file in work_HCK2)

- Selftest of the installed file (code/day_complete_v22.py 662e1a084d6995ff --selftest): v20 FIFTHS 26 and HEALTH 19, v21 EDITION 18 and FOLD, CLOCK 10 (a clean part with a banner quiet; a row off the clock without an id caught; the same row KNOWN by name and by producer quiet; a minute row 2.5 s late caught; 5 K1 values).
- Job 8643 (draft 2, the same bytes; work_HCK2/v22_r2): the pair 20260720_r4 20260721_r6, roster root from VOLAT_FOR (root_phase1), METRIC_REGISTRY_V2, E1R DRAFT_V7 as the editions register, 200 s, 2 workers: every row of v21's run (job 8588) kept but LOOKAHEAD census NOTE seconds and the EDITION rows of the other register (DRAFT_V7 against DRAFT_V6: 16 stale a day both); CLOCK 118 parts in 50.5 s: 34 FAULT a day (COIN_C5 18, TRUTH_MINUTE 16), Y1 positions 1,295 and 1,309 rows AT_FIRE pid=, TRUTH_PATH 305,729 and 242,850 rows AT_FIRE fid=; SEAL FAIL: MIDNIGHT FIFTHS HEALTH EDITION CLOCK; exit 5. Job 8632 (draft 1) stopped in CLOCK on the parts' banner line: fixed in draft 2.

## 5. Open points (the recommended choice first; v22 applies A until ruled)

- O14 A: CLOCK blocks a seal; the KNOWN list empty by default (the cf editions are due before the rebuild). B: COIN_C5 and TRUTH_MINUTE KNOWN until their editions are installed.
