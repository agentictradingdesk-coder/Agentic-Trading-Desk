# CARD_DAY_COMPLETE_V12 (HCK2 for the JUDGE, 7 Oct 2026, PAPER F258): code/day_complete_v25.py 0d6feba31d483667

Asked by: the JUDGE, FOR HCK2 03:59:57Z:

## Why a new edition
HEALTH's RANGE (day_complete_v20 lines 831 and 964) lifts a unit word's bound only through its fixed RANGE_CARD (C8 S02, C8 S05). It never reads the reasons register, so the row alone leaves the fault.

## What it is
v24 (0d48c6868900e780, loaded whole by sha16; card CARD_DAY_COMPLETE_V11.md) plus ONLY:
- HEALTH's RANGE reads the reasons register (--reasons, else the newest registers/DAY_COMPLETE_REASONS_V<n>.tsv).
- A row whose classes hold RANGE lifts the unit word's bound for its producer and each of its settings (';' joined), finite only, as RANGE_CARD does.
- The HEALTH row then says 'bounds: none, its card says so: <card> line <line>: "<quote>" (<register> <sha16>)'.
- v20's own two rows stay first; the first reasons row naming a (producer, setting) wins.

## The row
registers/DAY_COMPLETE_REASONS_V11.tsv 3aaadbd87e2cbd6e = V10 (24b967149cd7ed83) line for line plus 1 row: A5, S01;S02, RANGE, CARD_A5_V5.md b30d9b29d34e677d line 119 (rule 8, "Else the share, never clipped: it can pass 1"), quoted word for word. Line 23 and cases E6, E10, E27 say the same.

## Call
Unchanged: day_complete_v25.py <D> --root <root> --for <roster root> --workers 2. It prints 'V25 RANGE rows from <register>: <rows>'.

## Tests
- Selftest V25 PASS: v20 FIFTHS, v21 EDITION, v21 FOLD, v22 CLOCK, v23 E6, v24 G+P (11 cases), v25 RANGE (rows read and split, other classes left, v20's C8 kept, v20 HEALTH selftest).
- Real day: job 8717 on 20260707_r6, the close's call, 77 s: rc 0, every check PASS, 0 FAULT rows, V22 SEAL PASS. A5 S01 'OK: no fault ... max 2.81253 ... bounds: none, its card says so: CARD_A5_V5.md b30d9b29d34e677d line 119'.

## Open
- The builder: day_build_v42 lists v24 first; v25 runs in a close only when a builder lists it (E1R's choice, the JUDGE's line).
