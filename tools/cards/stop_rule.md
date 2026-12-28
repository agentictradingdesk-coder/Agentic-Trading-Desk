# Card: stop_rule.py

- level: C

## Purpose
Decides when a live decision rule stops (book chapter 47), from a line written before the first live trade. A
fault stops a rule that still works, or keeps one whose edge has ended and gives back its money.

## Requirements
- R1: The tool shall set the line from the promise's trades alone, before the live file is opened, and refuse a live file that is the promise or has a trade not later than every promise trade.
- R2: The tool shall treat the promise as a measurement: each resampled run is shifted by how far the truth may sit from the promise's average.
- R3: The tool shall stop at the first live trade where the running shortfall against half the promise passes the line, and name it with the hour its result is known (an hour after its entry).
- R4: The tool shall refuse a promise that does not make money, counted as its net percent summed over its trades.
- R5: The tool shall print the configured false-stop rate as a target, beside the rate in the runs the line was built from.
- R6: The tool shall save the line and its settings before the first live trade (--save-line, created only if absent, never rewritten), apply the saved line only to live trades dated after it was published (the time its log row records, after the file exists) (--line); the line, the money check and the fingerprint come from one snapshot of the promise, and say so when a line is computed after the fact instead.
- R7: The tool shall log each saved line's fingerprint and time in a log apart from the line file (docs/STOP_LINES.md), and refuse on --line a file whose fingerprint is not the one saved for that very file, or a link in its place or anywhere on its path (other than the system's own top-level links); a path through '..' or through a link is refused when saving and when applying.

## Design
- inputs: two trades files (when, net_pct, worst_known_pct): the promise (the paper months) and the live trades
- outputs: the line, then STOP with the trade and date, or KEEP; exit 1 on STOP
- reads: the two files; with --line, the line file and the saved-lines log
- writes: with --save-line, the line file (created only if absent) and one line in docs/STOP_LINES.md; otherwise nothing
- clock: the line from the promise only; the live sum result by result, in the order the results are known (an hour after each entry); results known at the same hour are taken lowest first (the order tools/lifecycle.py's sorted trades use), so the rows' order in the file never decides STOP or KEEP
- reuses: size.load (results in units of what each trade risked)

## Hazards
- H1: stop the rule | done when it should not be | a working rule stopped after a bad week | guard: R1, R2
- H2: stop the rule | not done when it should | an ended edge kept, months of profit given back | guard: R3
- H3: set the line | too early or too late | a line chosen during a fall, fitted to it | guard: R1
- H4: keep a rule | done when it should not be | a promise that never made money treated as one to keep | guard: R4
- H5: report the line | done when it should not be | a target shown as a measured rate | guard: R5
- H6: set the line | too early or too late | a line recomputed after live trades, presented as written before them | guard: R6

## Review
- 2026-12-03 | Skeptic, rounds 1-23; pass called by the owner | a3254094efc30b04 | PASS | reviews/skeptic/2026-12-03_pilot-tool-cards-PASS.md
