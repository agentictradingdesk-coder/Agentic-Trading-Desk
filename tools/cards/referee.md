# Card: referee.py

- level: C

## Purpose
The desk's judge (book Part 5): judges a study's proposal with the owner's own count on the held-back months, once. A
fault lets luck or a leak through as a finding, or spends the held-back months, and the owner acts on a false yes.

## Requirements
- R1: The tool shall refuse to open a study that does not pass check_seal.
- R2: The tool shall refuse a proposal not in the template's shape, and a claim of yes that names no try.
- R3: The tool shall refuse a count of tries that is not the study's own, a yes whose try is not one of the study's tries, and a yes whose try's saved command names another kind than the one proposed, on the held-back path and with --forward.
- R4: The tool shall refuse a kind the question's facts cannot express.
- R5: The tool shall record nothing and open nothing on the working months (--working).
- R6: The tool shall count the proposed kind with the owner's count on the held-back months, on the question's own subjects only (its Data section), and pass it only above the sealed bar, compared at full precision, and under the chance line (an unknown chance, from too few cases, fails), and record the opening, also when the kind has no cases.
- R7: The tool shall take the study's one opening (docs/openings/the study's name.open, created only if absent) before the first read of a held-back month, and refuse a study already opened, also when the earlier opening ended without a verdict.
- R8: The tool shall open nothing for a proposal of none.
- R9: The tool shall, for a market question and before opening, fail a kind that does not stand on the working months (the question's own subjects and months only) once every kind looked at and the five best days are counted, and then never read the held-back months (a shop question is judged against its usual, book chapter 35).
- R10: The tool shall judge a forecast proposal by walking its try through the held-back months, on the question's own subjects only (trained on its own working months and the held-back months before each), and record it.

- R11: The tool shall write the held-back verdict before printing anything, through the book's one locked writer (final_test.record, which retries a failed write and keeps a verdict it cannot write beside its opening, published by the next verdict), with the held-back months listed before the opening, and record a FAIL if the count fails after the opening is taken.
- R12: The tool shall, with --forward (book chapter 61), judge the proposal's kind only on rows recorded after the study's seal (none before it, also as the hour before a drop), write one line in docs/FORWARD.md, and refuse a submission past docs/CHARTER.toml's max_submissions_per_month in the calendar month; the once and the cap checks and the line's append are one decision under docs/FORWARD.md.lock, so two runs at once cannot both be written.
- R13: The tool shall, with --forward (book chapter 60), judge a study forward once (refusing a second submission), and, while the rows after the seal hold fewer drops of the kind than the question's min_drops, print WAIT and write nothing.
- R14: The tool shall, for a market question and before the held-back walk, fail a forecast whose proposed try, walked again on the working months (the question's own subjects and months only: trained, floored, forecast and scored), does not stand once luck is counted (its outcomes shuffled within each month and scored by the same arithmetic as its own, so a shuffle that does as well, an exact tie included, counts against it; the chance charged for the study's tries as 1 - (1 - p)^N, and its skill without its five best days above 0), record that FAIL, and then never read the held-back months (the owner's call of 3 Dec 2026 on the review of book Part 5, L-9.2).
- R15: The tool shall open nothing and record nothing, a luck line included, and with --forward write no line in docs/FORWARD.md, while the study's recount (tools/recount.py) fails, and name its FAIL lines; --working prints them and counts on (the owner's call of 3 Dec 2026, L-11.2).

## Design
- inputs: the study folder: PROPOSAL.md, QUESTION.md, results/run_NNN.cmd; data/tables and data/hidden/tables; team.toml [referee]
- outputs: one line in docs/FINAL_TESTS.md per opening and the reservation docs/openings/ (one file per study); the verdict printed
- reads: the study, the tables, the held-back tables (the owner's program only)
- writes: docs/FINAL_TESTS.md and docs/openings/ only; with --forward, docs/FORWARD.md and its lock (docs/FORWARD.md.lock)
- clock: the held-back months are read once, after the seal, the tries, the recount and the luck check
- reuses: check_seal, recount, measures.count, luck.judge, luck.forecast_check, walk_forward (--held-back), final_test (the book of openings)

## Hazards
- H1: open the held-back months | done when it should not be | a second look turns them into working months | guard: R7
- H6: compare with the bar | done when it should not be | a value rounded onto the bar passes or fails by the rounding | guard: R6
- H2: open the held-back months | too early or too late | opened before the question and tries are fixed | guard: R1, R3
- H3: pass a proposal | done when it should not be | a lucky kind becomes a finding | guard: R9, R6
- H4: open the held-back months | done when it should not be | the one opening spent on nothing | guard: R8, R5
- H5: count the proposal | done when it should not be | the study's own program judges itself | guard: R6, R4, R2
- H7: judge forward | too early or too late | an hour from before the seal, planted or seen, reaches the forward count | guard: R12
- H8: judge forward | done when it should not be | a second look, or a verdict on a handful of drops, lets a kind with no edge through by chance | guard: R13
- H9: pass a forecast | done when it should not be | a forecast that is good on the working months by luck becomes a finding | guard: R14
- H10: open the held-back months | done when it should not be | a study whose saved results or report numbers do not recount is opened, and its verdict stands on numbers nobody can reproduce | guard: R15
- H11: judge forward | done when it should not be | a proposal naming no saved try, or a try that measured another kind, or whose numbers do not recount, is passed and the study goes to paper | guard: R3, R15
- H12: pass a proposal | done when it should not be | drops of a coin, or of a month, the question did not name turn the verdict (a kind's or a forecast's) | guard: R6, R9, R10, R14
- H13: judge forward | done when it should not be | two forward runs at once (the owner's hand run beside the weekly job) both pass the once and the cap checks and both write | guard: R12, R13

## Review
- 2026-12-03 | Skeptic, rounds 1-23; pass called by the owner | 84c8671cc8054674 | PASS | reviews/skeptic/2026-12-03_pilot-tool-cards-PASS.md
